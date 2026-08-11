"""One-time ETL: legacy SQLite ``options.db`` -> Postgres ``booksmart_data``.

Reads a **copy** of the retired SQLite app-state store offline (prod down) and
writes every migrated table into the ``booksmart_data`` schema, preserving
primary-key ids verbatim. Implements the sprint plan's Phase 3 exactly:

* Preconditions (hard-fail): ``--source`` exists, ``--prod-is-down`` passed, and
  no ``booksmart`` app container is running.
* The original ``options.db`` is **never opened**: it is copied to the temp dir
  and read read-only (``file:...?mode=ro``); the copy is deleted at the end.
* Approved age filters (locked): pure ``staging_*`` rows older than 90d are
  skipped; ``signal_attempts`` / ``staging_signal_attempts`` rows older than
  180d migrate as skeletons (``context_payload=NULL``, size kept).
* Type-validation quarantine (locked): any row whose value cannot be coerced to
  its target column type is quarantined (NOT inserted) and appended to
  ``docs/archive/booksmart-data-etl-quarantine.md`` with every source value + the
  failing column/reason. JSON-parse failures degrade to ``{"_raw": text}`` and
  are counted (not quarantined).
* After each table, the identity sequence is advanced with ``setval``.
* The parity gate (``verify_booksmart_data_parity.verify_parity``) runs against
  the still-present copy before it is deleted; a mismatch exits non-zero.

Run (host, prod down)::

    set DATABASE_URL=postgresql+asyncpg://booksmart:...@localhost:5432/booksmart
    venv\\Scripts\\python.exe scripts\\etl_options_db.py \\
        --source D:\\booksmart-data\\options.db --prod-is-down
"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

# Allow ``import``-ing the sibling parity module when run as a script.
sys.path.insert(0, str(Path(__file__).resolve().parent))
# Ensure the project package is importable when run from the repo root.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from booksmart.core import booksmart_data as bd  # noqa: E402
from booksmart.core.booksmart_data_models import (  # noqa: E402
    BdSignalModel,
    BriefFailureModel,
    LevelReactionModel,
    MarketBriefModel,
    OptionsSnapshotModel,
    OptionsStrikeDataModel,
    SignalAttemptModel,
    StagingFusionPanelModel,
    StagingMarketBriefModel,
    StagingSignalAttemptModel,
    StagingSignalModel,
    StagingSpecialistFindingModel,
)

logger = logging.getLogger("etl_options_db")

REPO_ROOT = Path(__file__).resolve().parent.parent
QUARANTINE_DOC = REPO_ROOT / "docs" / "archive" / "booksmart-data-etl-quarantine.md"
PARITY_DOC = REPO_ROOT / "docs" / "archive" / "booksmart-data-etl-parity.md"

DEFAULT_SOURCE = r"D:\booksmart-data\options.db"

_INSERT_BATCH = 5000
_NO_DEFAULT = object()


# ── Table specs (source table -> target model + locked filters) ──────────────


@dataclass(frozen=True)
class TableSpec:
    source: str
    model: type
    ts_column: str | None = None
    age_days: int | None = None  # pure-staging skip cutoff
    skeleton_days: int | None = None  # attempt blob-strip cutoff


# Order is FK-safe: options_snapshots precedes options_strike_data so the
# child's ``fetched_at`` backfill map is populated first.
TABLE_SPECS: tuple[TableSpec, ...] = (
    TableSpec("signals", BdSignalModel),
    TableSpec("staging_signals", StagingSignalModel, "generated_at", age_days=90),
    TableSpec("signal_attempts", SignalAttemptModel, "created_at", skeleton_days=180),
    TableSpec(
        "staging_signal_attempts",
        StagingSignalAttemptModel,
        "created_at",
        age_days=90,
        skeleton_days=180,
    ),
    TableSpec(
        "staging_specialist_findings",
        StagingSpecialistFindingModel,
        "generated_at",
        age_days=90,
    ),
    TableSpec(
        "staging_fusion_panels", StagingFusionPanelModel, "generated_at", age_days=90
    ),
    TableSpec(
        "staging_market_briefs", StagingMarketBriefModel, "generated_at", age_days=90
    ),
    TableSpec("market_briefs", MarketBriefModel),
    TableSpec("brief_failures", BriefFailureModel),
    TableSpec("level_reactions", LevelReactionModel),
    TableSpec("options_snapshots", OptionsSnapshotModel),
    TableSpec("options_strike_data", OptionsStrikeDataModel),
)

# Tables NOT migrated (recorded for parity accounting completeness).
NOT_MIGRATED = ("options_daily_reference",)


class QuarantineError(Exception):
    """Raised when a source value cannot be coerced to its target column type."""

    def __init__(self, column: str, reason: str) -> None:
        super().__init__(f"{column}: {reason}")
        self.column = column
        self.reason = reason


# ── Per-type coercion / validation ───────────────────────────────────────────


def _coerce_ts(value: Any) -> datetime:
    """Coerce a source value to an aware UTC datetime (naive source == UTC)."""
    if isinstance(value, datetime):
        dt = value
    elif isinstance(value, str):
        s = value.strip()
        if s.endswith("Z"):
            s = s[:-1] + "+00:00"
        dt = datetime.fromisoformat(s)  # raises ValueError on 'call'/'put'/...
    else:
        raise ValueError(f"non-timestamp {type(value).__name__}: {value!r}")
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _coerce_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        if value in (0, 1):
            return bool(value)
        raise ValueError(f"out-of-range boolean int: {value!r}")
    if isinstance(value, str):
        v = value.strip().lower()
        if v in ("0", "false", "f", "no"):
            return False
        if v in ("1", "true", "t", "yes"):
            return True
    raise ValueError(f"not a boolean: {value!r}")


def _coerce_int(value: Any) -> int:
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if value.is_integer():
            return int(value)
        raise ValueError(f"non-integer float: {value!r}")
    if isinstance(value, str):
        s = value.strip()
        try:
            return int(s)
        except ValueError:
            f = float(s)  # raises ValueError if non-numeric
            if f.is_integer():
                return int(f)
            # `from None`: the caught int() failure is expected here (that is why
            # we tried float), so chaining it would bury the real reason.
            raise ValueError(f"non-integer string: {value!r}") from None
    raise ValueError(f"not an int: {value!r}")


def _coerce_float(value: Any) -> float:
    if isinstance(value, bool):
        raise ValueError(f"boolean in float column: {value!r}")
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        return float(value.strip())  # raises ValueError on non-numeric
    raise ValueError(f"not a float: {value!r}")


def _coerce_value(col: sa.Column, value: Any, raw_wrap: list[int]) -> Any:
    """Coerce ``value`` to ``col``'s Python type; raise ValueError on failure."""
    t = col.type
    if isinstance(t, JSONB):
        if isinstance(value, (dict, list)):
            return value
        s = value if isinstance(value, str) else str(value)
        try:
            return json.loads(s)
        except (ValueError, TypeError):
            raw_wrap[0] += 1
            return {"_raw": s}
    if isinstance(t, sa.DateTime):
        return _coerce_ts(value)
    if isinstance(t, sa.Boolean):
        return _coerce_bool(value)
    if isinstance(t, sa.LargeBinary):
        if isinstance(value, (bytes, bytearray, memoryview)):
            return bytes(value)
        raise ValueError(f"non-bytes for BYTEA: {type(value).__name__}")
    if isinstance(t, sa.Float):  # DOUBLE_PRECISION is a Float subclass
        return _coerce_float(value)
    if isinstance(t, sa.Numeric):  # non-Float Numeric
        return _coerce_float(value)
    if isinstance(t, sa.Integer):  # BigInteger is an Integer subclass
        return _coerce_int(value)
    # Text / String / everything else -> string.
    return value if isinstance(value, str) else str(value)


def _materialize_default(col: sa.Column) -> Any:
    """Resolve a NOT-NULL column's default for a row that omits it."""
    d = col.default
    if d is not None:
        if getattr(d, "is_scalar", False):
            return d.arg
        if getattr(d, "is_callable", False):
            try:
                return d.arg(None)
            except TypeError:
                return d.arg()
    sd = col.server_default
    if sd is not None:
        arg = sd.arg
        txt = getattr(arg, "text", None) or str(arg)
        low = txt.strip().lower().strip("()")
        if "now" in low or "current_timestamp" in low:
            return datetime.now(timezone.utc)
        return txt.strip().strip("'")
    return _NO_DEFAULT


def _build_row(
    model: type, source_row: dict[str, Any], snapshot_map: dict[Any, datetime], raw_wrap: list[int]
) -> dict[str, Any]:
    """Build a target-column dict; raise QuarantineError on any type failure."""
    table = model.__tablename__
    out: dict[str, Any] = {}
    for col in model.__table__.columns:
        name = col.name
        if table == "options_strike_data" and name == "fetched_at":
            sid = source_row.get("snapshot_id")
            dt = snapshot_map.get(sid)
            if dt is None:
                raise QuarantineError(
                    "snapshot_id", f"orphan snapshot_id {sid!r}: no parent fetched_at"
                )
            out[name] = dt
            continue
        present = name in source_row
        val = source_row.get(name)
        if present and val is not None:
            try:
                out[name] = _coerce_value(col, val, raw_wrap)
            except (ValueError, TypeError) as exc:
                raise QuarantineError(name, str(exc)) from exc
        elif col.nullable:
            out[name] = None
        else:
            resolved = _materialize_default(col)
            if resolved is _NO_DEFAULT:
                raise QuarantineError(
                    name, "null/absent in non-nullable column without default"
                )
            out[name] = resolved
    return out


# ── Source (SQLite copy) helpers ─────────────────────────────────────────────


def _source_columns(conn: sqlite3.Connection, table: str) -> list[str]:
    cur = conn.execute(f"PRAGMA table_info({table})")
    return [r[1] for r in cur.fetchall()]


def _source_count(conn: sqlite3.Connection, table: str) -> int:
    return int(conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])


def _validate_schema(conn: sqlite3.Connection) -> None:
    """Hard-fail if any source column has no target column (silent-loss guard)."""
    problems: list[str] = []
    for spec in TABLE_SPECS:
        src_cols = set(_source_columns(conn, spec.source))
        if not src_cols:
            problems.append(f"{spec.source}: source table missing/empty schema")
            continue
        tgt_cols = {c.name for c in spec.model.__table__.columns}
        unknown = src_cols - tgt_cols
        if unknown:
            problems.append(
                f"{spec.source}: source columns absent from target model: "
                f"{sorted(unknown)}"
            )
        logger.info(
            "schema %s: %d source cols -> %d target cols (extra target: %s)",
            spec.source,
            len(src_cols),
            len(tgt_cols),
            sorted(tgt_cols - src_cols),
        )
    if problems:
        raise SystemExit(
            "SCHEMA DRIFT (blocker) — refusing to migrate:\n  " + "\n  ".join(problems)
        )


# ── Stats + quarantine bookkeeping ───────────────────────────────────────────


@dataclass
class TableStats:
    raw: int = 0
    migrated: int = 0
    age_filtered: int = 0
    quarantined: int = 0
    skeletons: int = 0
    json_wrapped: int = 0
    quarantine_rows: list[dict[str, Any]] = field(default_factory=list)


# ── Migration ────────────────────────────────────────────────────────────────


async def _insert_batch(engine, model: type, batch: list[dict[str, Any]]) -> None:
    if not batch:
        return
    async with engine.begin() as conn:
        await conn.execute(sa.insert(model.__table__), batch)


async def _setval(engine, table: str) -> None:
    async with engine.begin() as conn:
        await conn.execute(
            sa.text(
                "SELECT setval(pg_get_serial_sequence("
                f"'booksmart_data.{table}', 'id'), "
                f"(SELECT max(id) FROM booksmart_data.{table}))"
            )
        )


async def _target_nonempty(engine) -> list[str]:
    nonempty: list[str] = []
    async with engine.begin() as conn:
        for spec in TABLE_SPECS:
            n = (
                await conn.execute(
                    sa.text(f"SELECT count(*) FROM booksmart_data.{spec.source}")
                )
            ).scalar_one()
            if n:
                nonempty.append(f"{spec.source} ({n})")
    return nonempty


async def _truncate_targets(engine) -> None:
    tables = ", ".join(f"booksmart_data.{s.source}" for s in TABLE_SPECS)
    async with engine.begin() as conn:
        await conn.execute(sa.text(f"TRUNCATE {tables} RESTART IDENTITY CASCADE"))
    logger.info("truncated %d target tables", len(TABLE_SPECS))


async def _migrate_table(
    engine, conn: sqlite3.Connection, spec: TableSpec, now: datetime,
    snapshot_map: dict[Any, datetime],
) -> TableStats:
    stats = TableStats(raw=_source_count(conn, spec.source))
    model = spec.model
    raw_wrap = [0]
    age_cutoff = now - timedelta(days=spec.age_days) if spec.age_days else None
    skel_cutoff = now - timedelta(days=spec.skeleton_days) if spec.skeleton_days else None

    batch: list[dict[str, Any]] = []
    cur = conn.execute(f"SELECT * FROM {spec.source}")
    col_names = [d[0] for d in cur.description]

    while True:
        rows = cur.fetchmany(_INSERT_BATCH)
        if not rows:
            break
        for raw_row in rows:
            source_row = dict(zip(col_names, raw_row, strict=True))
            try:
                target = _build_row(model, source_row, snapshot_map, raw_wrap)
            except QuarantineError as qe:
                stats.quarantined += 1
                stats.quarantine_rows.append(
                    {
                        "table": spec.source,
                        "id": source_row.get("id"),
                        "failing_column": qe.column,
                        "reason": qe.reason,
                        "source_values": {
                            k: _jsonable(v) for k, v in source_row.items()
                        },
                    }
                )
                continue

            ts = target.get(spec.ts_column) if spec.ts_column else None
            if age_cutoff is not None and ts is not None and ts < age_cutoff:
                stats.age_filtered += 1
                continue
            if skel_cutoff is not None and ts is not None and ts < skel_cutoff:
                target["context_payload"] = None
                stats.skeletons += 1

            if spec.source == "options_snapshots":
                snapshot_map[source_row["id"]] = target["fetched_at"]

            batch.append(target)
            stats.migrated += 1
            if len(batch) >= _INSERT_BATCH:
                await _insert_batch(engine, model, batch)
                batch = []
        if batch:
            await _insert_batch(engine, model, batch)
            batch = []

    stats.json_wrapped = raw_wrap[0]
    if stats.migrated:
        await _setval(engine, spec.source)
    print(
        f"  {spec.source}: raw={stats.raw} migrated={stats.migrated} "
        f"age_filtered={stats.age_filtered} quarantined={stats.quarantined} "
        f"skeletons={stats.skeletons} json_wrapped={stats.json_wrapped}"
    )
    return stats


def _jsonable(value: Any) -> Any:
    if isinstance(value, (bytes, bytearray, memoryview)):
        return f"<{len(bytes(value))} bytes>"
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)


async def _backfill_brief_type(engine) -> tuple[int, int]:
    """Re-derive ``market_briefs.brief_type`` after load (legacy parity).

    The source ``market_briefs`` table predates the ``brief_type`` column
    (prod runs 36bd8ed, before b047db7 added it), so every migrated row lands
    with the model's ``server_default`` ``'market'``. The retired runtime's own
    lazy migration (``briefs/repository.ensure_market_brief_columns``) would
    have set ``'weekly'`` for weekly rows and ``'daily'`` for ``killzone``
    ``'DAILY'`` rows; mirror that here so historical weeklies/dailies keep their
    true type instead of being permanently mislabeled ``'market'``.
    """
    async with engine.begin() as conn:
        weekly = (
            await conn.execute(
                sa.text(
                    "UPDATE booksmart_data.market_briefs SET brief_type = 'weekly' "
                    "WHERE is_weekly IS TRUE"
                )
            )
        ).rowcount
        daily = (
            await conn.execute(
                sa.text(
                    "UPDATE booksmart_data.market_briefs SET brief_type = 'daily' "
                    "WHERE is_weekly IS NOT TRUE "
                    "AND upper(coalesce(killzone, '')) = 'DAILY'"
                )
            )
        ).rowcount
    logger.info(
        "market_briefs brief_type backfill (legacy parity): weekly=%d daily=%d",
        weekly,
        daily,
    )
    print(f"  market_briefs brief_type backfill: weekly={weekly} daily={daily}")
    return weekly, daily


# ── Quarantine doc ───────────────────────────────────────────────────────────


def _write_quarantine_doc(stats_by_table: dict[str, TableStats], now: datetime) -> None:
    counts = {t: s.quarantined for t, s in stats_by_table.items() if s.quarantined}
    age_filtered = {
        t: s.age_filtered for t, s in stats_by_table.items() if s.age_filtered
    }
    # The ETL's authoritative dispositions + its clock, persisted so a standalone
    # parity re-run reads them back verbatim instead of re-deriving age_filtered
    # against a fresh clock (which drifts across the 90d boundary and can
    # double-count rows that are both age-eligible and quarantined).
    meta = {
        "quarantine_counts": counts,
        "age_filtered_counts": age_filtered,
        "run_timestamp": now.isoformat(),
    }
    lines: list[str] = [
        "# booksmart-data ETL — quarantined rows",
        "",
        f"Generated by `scripts/etl_options_db.py` on "
        f"{now.strftime('%Y-%m-%d %H:%M')} UTC.",
        "",
        "Rows whose values cannot be coerced to their target column type are a "
        "do-not-migrate 'quarantine' category (locked ruling): excluded from the "
        "migration, never re-filed into another table. JSON-parse failures are "
        "NOT quarantined (they degrade to `{\"_raw\": text}`).",
        "",
        "## ETL dispositions (per-table counts + run timestamp)",
        "",
        "```json",
        json.dumps(meta, indent=2, sort_keys=True),
        "```",
        "",
    ]
    total = sum(counts.values())
    if not total:
        lines.append("No rows quarantined.")
    for spec in TABLE_SPECS:
        st = stats_by_table.get(spec.source)
        if not st or not st.quarantine_rows:
            continue
        lines.append(f"## {spec.source} ({st.quarantined} quarantined)")
        lines.append("")
        for row in st.quarantine_rows:
            lines.append(
                f"- **id {row['id']}** — failing column `{row['failing_column']}`: "
                f"{row['reason']}"
            )
            lines.append(f"  - `{json.dumps(row['source_values'], sort_keys=True)}`")
        lines.append("")
    QUARANTINE_DOC.write_text("\n".join(lines) + "\n", encoding="utf-8")
    logger.info("wrote %s (%d quarantined total)", QUARANTINE_DOC, total)


# ── Preconditions ────────────────────────────────────────────────────────────


def _assert_prod_down() -> None:
    """Hard-fail unless ``docker compose ps`` confirms no ``booksmart`` app running.

    Plan Phase 3 step 1 lists the container-state check among the hard-fail
    preconditions, so an unrunnable / failed ``docker compose ps`` is itself a
    hard failure (never a warn-through) — the precondition would otherwise be
    silently unverified.
    """
    try:
        out = subprocess.run(
            ["docker", "compose", "ps", "--services", "--filter", "status=running"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise SystemExit(
            "PRECONDITION FAILED: could not run 'docker compose ps' to verify prod "
            f"is down ({exc}). The container-state precondition is mandatory."
        ) from exc
    if out.returncode != 0:
        raise SystemExit(
            "PRECONDITION FAILED: 'docker compose ps' exited "
            f"{out.returncode} ({out.stderr.strip()}); cannot verify prod is down."
        )
    running = {s.strip() for s in out.stdout.splitlines() if s.strip()}
    if "booksmart" in running:
        raise SystemExit(
            "PRECONDITION FAILED: the 'booksmart' app container is running. "
            "Stop it before running the cutover ETL."
        )
    logger.info("prod app container is down (running services: %s)", sorted(running))


# ── Orchestration ────────────────────────────────────────────────────────────


async def run_etl(
    source: Path, database_url: str, truncate_target: bool
) -> int:
    now = datetime.now(timezone.utc)

    copy_path = Path(tempfile.gettempdir()) / "etl-options-copy.db"
    logger.info("copying %s -> %s (original never opened)", source, copy_path)
    shutil.copy2(source, copy_path)

    engine = None
    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(f"file:{copy_path}?mode=ro", uri=True)

        _validate_schema(conn)

        await bd.init_booksmart_data(database_url)
        engine = bd.get_bd_engine()

        nonempty = await _target_nonempty(engine)
        if nonempty:
            if not truncate_target:
                raise SystemExit(
                    "PRECONDITION FAILED: target booksmart_data tables are not "
                    "empty: " + ", ".join(nonempty) + ". Re-run with "
                    "--truncate-target for a clean cutover."
                )
            await _truncate_targets(engine)

        snapshot_map: dict[Any, datetime] = {}
        stats_by_table: dict[str, TableStats] = {}
        print("Migrating options.db -> booksmart_data:")
        for spec in TABLE_SPECS:
            stats_by_table[spec.source] = await _migrate_table(
                engine, conn, spec, now, snapshot_map
            )

        # Post-load: re-derive market_briefs.brief_type (source predates the
        # column, so all rows loaded as the 'market' default) — legacy parity.
        await _backfill_brief_type(engine)

        _write_quarantine_doc(stats_by_table, now)

        # Parity gate (reads the still-present copy + PG); non-zero on mismatch.
        import verify_booksmart_data_parity as parity

        age_filtered = {t: s.age_filtered for t, s in stats_by_table.items()}
        quarantined = {t: s.quarantined for t, s in stats_by_table.items()}
        ok = await parity.verify_parity(
            engine, conn, age_filtered, quarantined, now, out_doc=PARITY_DOC
        )
        return 0 if ok else 1
    finally:
        if engine is not None:
            await bd.close_booksmart_data()
        if conn is not None:
            conn.close()
        try:
            copy_path.unlink(missing_ok=True)
            logger.info("deleted temp copy %s", copy_path)
        except OSError as exc:
            logger.warning("could not delete temp copy %s: %s", copy_path, exc)


def main() -> int:
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    ap = argparse.ArgumentParser(description="options.db -> booksmart_data ETL")
    ap.add_argument("--source", default=DEFAULT_SOURCE, help="path to options.db")
    ap.add_argument(
        "--database-url",
        default=os.environ.get("DATABASE_URL", ""),
        help="target Postgres URL (async); defaults to $DATABASE_URL",
    )
    ap.add_argument(
        "--prod-is-down",
        action="store_true",
        help="operator assertion that the prod app is stopped (required)",
    )
    ap.add_argument(
        "--truncate-target",
        action="store_true",
        help="TRUNCATE booksmart_data target tables first (clean re-run)",
    )
    args = ap.parse_args()

    source = Path(args.source)
    if not source.exists():
        raise SystemExit(f"PRECONDITION FAILED: --source does not exist: {source}")
    if not args.prod_is_down:
        raise SystemExit("PRECONDITION FAILED: pass --prod-is-down to confirm cutover.")
    if not args.database_url:
        raise SystemExit("PRECONDITION FAILED: no --database-url / $DATABASE_URL set.")
    _assert_prod_down()

    return asyncio.run(run_etl(source, args.database_url, args.truncate_target))


if __name__ == "__main__":
    raise SystemExit(main())
