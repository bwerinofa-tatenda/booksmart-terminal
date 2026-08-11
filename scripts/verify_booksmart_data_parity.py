"""Parity gate for the ``options.db`` -> ``booksmart_data`` ETL.

Independently re-counts every migrated table from the offline SQLite copy and
from Postgres, then asserts, per table:

* ``raw_source_count == migrated (pg_count) + age_filtered + quarantined``
  (nothing silently lost), and equivalently
* ``sqlite_count_after_filters_and_quarantine == pg_count``.

``age_filtered`` and ``quarantined`` are the ETL's authoritative dispositions;
this gate independently re-derives ``raw`` (from the copy) and ``pg_count``
(from Postgres) — the two counts that actually detect silent loss — and
cross-checks its own age recount against the ETL's. It also spot-checks the
latest ``options_snapshots`` GEX values byte-for-byte and the presence of the
latest three ``signals.signal_code`` values. Writes
``docs/archive/booksmart-data-etl-parity.md`` and exits non-zero on any mismatch.

Primary use: invoked in-process by ``scripts/etl_options_db.py`` (step 6) while
the copy still exists. Standalone re-run::

    venv\\Scripts\\python.exe scripts\\verify_booksmart_data_parity.py \\
        --source-copy %TEMP%\\etl-options-copy.db \\
        --database-url postgresql+asyncpg://booksmart:...@localhost:5432/booksmart \\
        --quarantine-doc docs\\archive\\booksmart-data-etl-quarantine.md
"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
import re
import sqlite3
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import sqlalchemy as sa

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from etl_options_db import TABLE_SPECS, _coerce_ts  # noqa: E402

logger = logging.getLogger("verify_parity")

REPO_ROOT = Path(__file__).resolve().parent.parent
PARITY_DOC = REPO_ROOT / "docs" / "archive" / "booksmart-data-etl-parity.md"
QUARANTINE_DOC = REPO_ROOT / "docs" / "archive" / "booksmart-data-etl-quarantine.md"


def _count_age_filtered(conn: sqlite3.Connection, spec, now: datetime) -> int:
    """Independently count rows the age filter would skip (best-effort)."""
    if not spec.age_days or not spec.ts_column:
        return 0
    cutoff = now - timedelta(days=spec.age_days)
    n = 0
    cur = conn.execute(f"SELECT {spec.ts_column} FROM {spec.source}")
    for (val,) in cur:
        if val is None:
            continue
        try:
            ts = _coerce_ts(val)
        except (ValueError, TypeError):
            continue  # unparseable -> quarantine candidate, not age
        if ts < cutoff:
            n += 1
    return n


async def _pg_count(engine, table: str) -> int:
    async with engine.begin() as conn:
        return int(
            (
                await conn.execute(
                    sa.text(f"SELECT count(*) FROM booksmart_data.{table}")
                )
            ).scalar_one()
        )


def _floats_equal(a: Any, b: Any) -> bool:
    if a is None or b is None:
        return a is None and b is None
    return float(a) == float(b)


async def _spot_checks(engine, conn: sqlite3.Connection) -> list[str]:
    failures: list[str] = []

    # options_snapshots latest row GEX values byte-equal.
    src = conn.execute(
        "SELECT id, total_gex_vol, zero_gamma_strike, call_wall_strike "
        "FROM options_snapshots ORDER BY id DESC LIMIT 1"
    ).fetchone()
    if src:
        sid, s_vol, s_zg, s_cw = src
        async with engine.begin() as c:
            pg = (
                await c.execute(
                    sa.text(
                        "SELECT total_gex_vol, zero_gamma_strike, call_wall_strike "
                        "FROM booksmart_data.options_snapshots WHERE id = :id"
                    ),
                    {"id": sid},
                )
            ).fetchone()
        if pg is None:
            failures.append(f"options_snapshots id={sid} missing in PG")
        else:
            for name, sv, pv in (
                ("total_gex_vol", s_vol, pg[0]),
                ("zero_gamma_strike", s_zg, pg[1]),
                ("call_wall_strike", s_cw, pg[2]),
            ):
                if not _floats_equal(sv, pv):
                    failures.append(
                        f"options_snapshots id={sid} {name}: source {sv!r} != pg {pv!r}"
                    )

    # latest 3 signals.signal_code present with matching value.
    src_sigs = conn.execute(
        "SELECT id, signal_code FROM signals ORDER BY id DESC LIMIT 3"
    ).fetchall()
    for sid, code in src_sigs:
        async with engine.begin() as c:
            pv = (
                await c.execute(
                    sa.text(
                        "SELECT signal_code FROM booksmart_data.signals WHERE id = :id"
                    ),
                    {"id": sid},
                )
            ).fetchone()
        if pv is None:
            failures.append(f"signals id={sid} (code={code!r}) missing in PG")
        elif pv[0] != code:
            failures.append(
                f"signals id={sid} signal_code: source {code!r} != pg {pv[0]!r}"
            )
    return failures


async def verify_parity(
    engine,
    conn: sqlite3.Connection,
    age_filtered: dict[str, int],
    quarantined: dict[str, int],
    now: datetime,
    out_doc: Path = PARITY_DOC,
) -> bool:
    rows: list[dict[str, Any]] = []
    ok = True

    for spec in TABLE_SPECS:
        raw = int(conn.execute(f"SELECT COUNT(*) FROM {spec.source}").fetchone()[0])
        age = int(age_filtered.get(spec.source, 0))
        quar = int(quarantined.get(spec.source, 0))
        pg = await _pg_count(engine, spec.source)

        expected_pg = raw - age - quar
        table_ok = expected_pg == pg and raw == pg + age + quar

        # Independent age cross-check (warn-only; ETL disposition is authoritative).
        indep_age = _count_age_filtered(conn, spec, now)
        age_note = "" if indep_age == age else f" (indep age recount={indep_age})"

        if not table_ok:
            ok = False
        rows.append(
            {
                "table": spec.source,
                "raw": raw,
                "migrated_pg": pg,
                "age_filtered": age,
                "quarantined": quar,
                "expected_pg": expected_pg,
                "ok": table_ok,
                "note": age_note,
            }
        )

    spot_failures = await _spot_checks(engine, conn)
    if spot_failures:
        ok = False

    _write_parity_doc(rows, spot_failures, ok, now, out_doc)
    if ok:
        logger.info("PARITY OK — all tables reconcile; spot-checks passed")
    else:
        logger.error("PARITY FAILED — see %s", out_doc)
    return ok


def _write_parity_doc(
    rows: list[dict[str, Any]],
    spot_failures: list[str],
    ok: bool,
    now: datetime,
    out_doc: Path,
) -> None:
    lines: list[str] = [
        "# booksmart-data ETL — parity verification",
        "",
        f"Generated by `scripts/verify_booksmart_data_parity.py` on "
        f"{now.strftime('%Y-%m-%d %H:%M')} UTC.",
        "",
        f"**Result: {'PASS' if ok else 'FAIL'}**",
        "",
        "Per table: `raw == migrated(pg) + age_filtered + quarantined`. "
        "`migrated(pg)` is a live Postgres `COUNT(*)`; `raw` is re-counted from "
        "the offline SQLite copy. `age_filtered`/`quarantined` are the ETL's "
        "locked dispositions.",
        "",
        "| table | raw | migrated (pg) | age_filtered | quarantined | expected pg | ok |",
        "| --- | ---: | ---: | ---: | ---: | ---: | :---: |",
    ]
    for r in rows:
        mark = "OK" if r["ok"] else "**MISMATCH**"
        lines.append(
            f"| {r['table']} | {r['raw']} | {r['migrated_pg']}{r['note']} | "
            f"{r['age_filtered']} | {r['quarantined']} | {r['expected_pg']} | {mark} |"
        )
    lines.append("")
    lines.append("## Spot checks")
    lines.append("")
    if spot_failures:
        lines.append("**FAILED:**")
        for f in spot_failures:
            lines.append(f"- {f}")
    else:
        lines.append(
            "- latest `options_snapshots` `total_gex_vol` / `zero_gamma_strike` / "
            "`call_wall_strike` byte-equal source vs PG"
        )
        lines.append("- latest 3 `signals.signal_code` present with matching value")
    lines.append("")
    out_doc.write_text("\n".join(lines) + "\n", encoding="utf-8")
    logger.info("wrote %s", out_doc)


def _load_etl_meta(doc_path: Path) -> dict[str, Any]:
    """Parse the ETL's authoritative dispositions from the quarantine doc's JSON
    block: ``quarantine_counts``, ``age_filtered_counts`` and ``run_timestamp``.

    Returns only the keys actually present (``{}`` when the doc/block is absent).
    """
    if not doc_path.exists():
        return {}
    text = doc_path.read_text(encoding="utf-8")
    m = re.search(r"```json\s*(\{.*?\})\s*```", text, re.DOTALL)
    if not m:
        return {}
    data = json.loads(m.group(1))
    meta: dict[str, Any] = {}
    for key in ("quarantine_counts", "age_filtered_counts"):
        if key in data:
            meta[key] = {str(k): int(v) for k, v in data[key].items()}
    if "run_timestamp" in data:
        meta["run_timestamp"] = str(data["run_timestamp"])
    return meta


async def _standalone(source_copy: Path, database_url: str, doc: Path) -> int:
    from booksmart.core import booksmart_data as bd

    meta = _load_etl_meta(doc)
    quarantined = meta.get("quarantine_counts", {})
    age_filtered = meta.get("age_filtered_counts")
    run_ts = meta.get("run_timestamp")

    conn = sqlite3.connect(f"file:{source_copy}?mode=ro", uri=True)
    try:
        await bd.init_booksmart_data(database_url)
        engine = bd.get_bd_engine()
        if age_filtered is not None and run_ts is not None:
            # Authoritative ETL dispositions + clock — no boundary drift, no
            # double-count of age-eligible-and-quarantined rows.
            now = datetime.fromisoformat(run_ts)
        else:
            # Pre-disposition doc: fall back to a fresh-clock recount. This is
            # APPROXIMATE (may false-FAIL on 90d-boundary drift or on rows that
            # are both age-eligible and quarantined); warned, never silent.
            logger.warning(
                "quarantine doc %s lacks age_filtered_counts/run_timestamp; "
                "standalone parity is APPROXIMATE (fresh-clock age recount)",
                doc,
            )
            now = datetime.now(timezone.utc)
            age_filtered = {
                spec.source: _count_age_filtered(conn, spec, now)
                for spec in TABLE_SPECS
            }
        ok = await verify_parity(engine, conn, age_filtered, quarantined, now)
        await bd.close_booksmart_data()
        return 0 if ok else 1
    finally:
        conn.close()


def main() -> int:
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    ap = argparse.ArgumentParser(description="booksmart_data ETL parity gate")
    ap.add_argument("--source-copy", required=True, help="path to the SQLite copy")
    ap.add_argument(
        "--database-url", default=os.environ.get("DATABASE_URL", ""),
        help="Postgres URL (async); defaults to $DATABASE_URL",
    )
    ap.add_argument(
        "--quarantine-doc", default=str(QUARANTINE_DOC),
        help="quarantine doc to read per-table counts from",
    )
    args = ap.parse_args()
    if not args.database_url:
        raise SystemExit("no --database-url / $DATABASE_URL set")
    return asyncio.run(
        _standalone(Path(args.source_copy), args.database_url, Path(args.quarantine_doc))
    )


if __name__ == "__main__":
    raise SystemExit(main())
