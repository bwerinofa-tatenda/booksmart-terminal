"""Host-only, read-only horizon calibration report over ``level_reactions``.

The level-reaction monitor records one row per terminal touch outcome of a
high-resting-order or naked hi/lo level (S1 hold / S2 break / S3 trap /
S4 balance / S5 grind / S6 phantom / NAKED_HOLD / NAKED_BREAK), with hi/lo
provenance (``horizon`` + ``level_age_days``) when the level carried a
historical hi/lo source tag. This report buckets those rows by horizon, level
age, tier, and role and prints the per-bucket hold/break/trap/phantom rates —
the prior calibration that answers *"how often does a 7-day-old daily high
actually hold versus break?"*.

It is a sibling of ``attempt_counter/inspect_attempts.py``: argparse, stdout
only, no file writes, reading ``booksmart_data.level_reactions`` over the
read-only ``booksmart_ro`` Postgres role (see ``scripts/sql/booksmart_ro.sql``).
A bare filesystem ``--db`` is read as a local SQLite copy instead.

Until the naked-tracking + provenance feature has been deployed and soaked, the
store is near-empty; below ``--min-rows`` (default 30) the report prints raw
counts only and suppresses the rates (they would be noise).

Run from the repo root (or anywhere on the host)::

    python signal_lab/tier_1_measure/reaction_calibration/reaction_calibration.py
    python signal_lab/tier_1_measure/reaction_calibration/reaction_calibration.py --days 30
    python signal_lab/tier_1_measure/reaction_calibration/reaction_calibration.py --instrument GC
"""
from __future__ import annotations

import argparse
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Connection, make_url

_DEFAULT_RO_URL = "postgresql+psycopg2://booksmart_ro@localhost:5432/booksmart"
MIN_ROWS_FOR_CALIBRATION = 30


def _resolve_url(target: str | None) -> str:
    """Resolve a SQLAlchemy URL for the read-only ``booksmart_data`` store."""
    if target:
        if "://" in target:
            return target
        return f"sqlite:///{target}"
    env = os.environ.get("BOOKSMART_RO_URL")
    if env:
        return env
    dsn = os.environ.get("DATABASE_URL", "")
    if dsn:
        return dsn.replace("+asyncpg", "+psycopg2")
    return _DEFAULT_RO_URL


def _connect_readonly(target: str | None = None) -> Connection:
    """Open a read-only SQLAlchemy Connection to the ``booksmart_data`` store."""
    return create_engine(_resolve_url(target)).connect()


def _bd(conn: Connection, table: str) -> str:
    """Schema-qualify a ``booksmart_data`` table (folded to default on SQLite)."""
    return table if conn.dialect.name == "sqlite" else f"booksmart_data.{table}"


def _display_url(target: str) -> str:
    """Human-readable connection label with any password masked."""
    try:
        return make_url(_resolve_url(target)).render_as_string(hide_password=True)
    except Exception:
        return target

# scenario -> rate-column label (primary outcomes that get a per-bucket rate).
_RATE_SCENARIOS: dict[str, str] = {
    "S1_CONFIRMED": "hold",
    "S2_CONFIRMED": "break",
    "S3_CONFIRMED": "trap",
    "S6_PHANTOM": "phantom",
    "NAKED_HOLD": "naked_hold",
    "NAKED_BREAK": "naked_break",
}
# Raw secondary counts (no rate; balance/grind are not directional outcomes).
_SECONDARY_SCENARIOS = ("S4_BALANCE", "S5_WATCH")

_RATE_COLUMNS = ("hold", "break", "trap", "phantom", "naked_hold", "naked_break")

# (lo_inclusive, hi_exclusive, label) — None hi = unbounded.
_AGE_BANDS: tuple[tuple[float, float | None, str], ...] = (
    (0.0, 1.0, "[0-1)"),
    (1.0, 3.0, "[1-3)"),
    (3.0, 7.0, "[3-7)"),
    (7.0, 30.0, "[7-30)"),
    (30.0, None, "[30+)"),
)
_NULL_AGE_LABEL = "null"
_AGE_ORDER = [b[2] for b in _AGE_BANDS] + [_NULL_AGE_LABEL]


def _age_band(level_age_days: float | None) -> str:
    if level_age_days is None:
        return _NULL_AGE_LABEL
    for lo, hi, label in _AGE_BANDS:
        if level_age_days >= lo and (hi is None or level_age_days < hi):
            return label
    return _NULL_AGE_LABEL


def _horizon_label(horizon: str | None) -> str:
    return horizon if horizon else "structure"


def _build_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Horizon calibration over level_reactions: per-bucket hold/break/"
            "trap/phantom rates by horizon x level-age x tier x role."
        ),
    )
    parser.add_argument(
        "--db",
        default=None,
        help=(
            "booksmart_data connection URL (or a local SQLite copy). "
            "Defaults to $BOOKSMART_RO_URL."
        ),
    )
    parser.add_argument(
        "--days",
        type=int,
        default=0,
        help="Rolling window (days). 0 = all rows (default).",
    )
    parser.add_argument(
        "--instrument",
        default=None,
        help="If set, restrict the report to this instrument (e.g. GC).",
    )
    parser.add_argument(
        "--min-rows",
        type=int,
        default=MIN_ROWS_FOR_CALIBRATION,
        help=(
            "Below this total row count the report prints raw counts only and "
            f"suppresses rates. Default: {MIN_ROWS_FOR_CALIBRATION}."
        ),
    )
    return parser.parse_args()


def _fetch_groups(
    conn: Connection,
    *,
    days: int,
    instrument: str | None,
) -> list:
    """Single GROUP BY over the bucket dimensions + scenario; bucket in Python."""
    where: list[str] = ["scenario IS NOT NULL"]
    params: dict[str, object] = {}
    if days and days > 0:
        params["cutoff"] = (
            datetime.now(timezone.utc) - timedelta(days=days)
        ).isoformat()
        where.append("created_at >= :cutoff")
    if instrument:
        params["instrument"] = instrument
        where.append("instrument = :instrument")
    sql = (
        "SELECT horizon, level_age_days, tier, role, scenario, COUNT(*) AS n "
        f"FROM {_bd(conn, 'level_reactions')} WHERE " + " AND ".join(where) + " "
        "GROUP BY horizon, level_age_days, tier, role, scenario"
    )
    return conn.execute(text(sql), params).mappings().all()


def _empty_bucket() -> dict:
    bucket = {"n": 0}
    for col in _RATE_COLUMNS:
        bucket[col] = 0
    for sc in _SECONDARY_SCENARIOS:
        bucket[sc] = 0
    return bucket


def _accumulate(rows: list) -> tuple[dict, dict, int]:
    """Fold the GROUP BY rows into bucket aggregates.

    Returns (buckets, naked_rollup, total). ``buckets`` is keyed by
    (horizon, age_band, tier, role); ``naked_rollup`` by (horizon, age_band)
    carrying only the naked hold/break split.
    """
    buckets: dict[tuple, dict] = {}
    naked_rollup: dict[tuple, dict] = {}
    total = 0
    for row in rows:
        n = int(row["n"])
        total += n
        horizon = _horizon_label(row["horizon"])
        band = _age_band(row["level_age_days"])
        tier = row["tier"] or "?"
        role = row["role"] or "?"
        scenario = row["scenario"]

        key = (horizon, band, tier, role)
        bucket = buckets.setdefault(key, _empty_bucket())
        bucket["n"] += n
        if scenario in _RATE_SCENARIOS:
            bucket[_RATE_SCENARIOS[scenario]] += n
        elif scenario in _SECONDARY_SCENARIOS:
            bucket[scenario] += n

        if scenario in ("NAKED_HOLD", "NAKED_BREAK"):
            roll = naked_rollup.setdefault(
                (horizon, band), {"n": 0, "naked_hold": 0, "naked_break": 0}
            )
            roll["n"] += n
            roll["naked_hold" if scenario == "NAKED_HOLD" else "naked_break"] += n

    return buckets, naked_rollup, total


def _rate(num: int, denom: int) -> str:
    return f"{(100.0 * num / denom):5.1f}%" if denom else "  n/a"


def _sort_key(key: tuple) -> tuple:
    horizon, band, tier, role = key
    age_idx = _AGE_ORDER.index(band) if band in _AGE_ORDER else len(_AGE_ORDER)
    return (horizon, age_idx, tier, role)


def build_report(
    db_path: str,
    *,
    days: int = 0,
    instrument: str | None = None,
    min_rows: int = MIN_ROWS_FOR_CALIBRATION,
) -> str:
    """Build the calibration report as a string (no side effects, read-only).

    Opens ``db_path`` read-only via ``mode=ro`` so the live app may write
    concurrently. Returns a header + per-horizon scenario summary + the
    horizon x age x tier x role table + the naked roll-up. Below ``min_rows``
    the rate columns are suppressed and the table degrades to raw counts.
    """
    lines: list[str] = []
    conn = _connect_readonly(db_path)
    try:
        rows = _fetch_groups(conn, days=days, instrument=instrument)
    finally:
        conn.close()

    buckets, naked_rollup, total = _accumulate(rows)
    sufficient = total >= min_rows

    window = "all rows" if not days or days <= 0 else f"last {days} days"
    inst_label = instrument or "ALL"
    lines.append("# Level-Reaction Horizon Calibration")
    lines.append("")
    lines.append(f"db:         {_display_url(db_path)}")
    lines.append(f"instrument: {inst_label}")
    lines.append(f"window:     {window}")
    lines.append(f"total rows: {total}  (min-rows guard: {min_rows})")
    if not sufficient:
        lines.append("")
        lines.append(
            f"INSUFFICIENT FOR CALIBRATION ({total} < {min_rows}) — raw counts "
            "only, rates suppressed. The store fills after deploy + soak."
        )

    # Per-horizon scenario summary.
    lines.append("")
    lines.append("## Per-horizon scenario counts")
    lines.append("")
    by_horizon: dict[str, dict] = {}
    for (horizon, _band, _tier, _role), bucket in buckets.items():
        agg = by_horizon.setdefault(horizon, _empty_bucket())
        agg["n"] += bucket["n"]
        for col in _RATE_COLUMNS:
            agg[col] += bucket[col]
        for sc in _SECONDARY_SCENARIOS:
            agg[sc] += bucket[sc]
    if by_horizon:
        for horizon in sorted(by_horizon):
            agg = by_horizon[horizon]
            parts = [f"{col}={agg[col]}" for col in _RATE_COLUMNS]
            parts += [f"{sc}={agg[sc]}" for sc in _SECONDARY_SCENARIOS]
            lines.append(f"  {horizon:<10} n={agg['n']:<5} " + " ".join(parts))
    else:
        lines.append("  (no rows)")

    # Horizon x age x tier x role table.
    lines.append("")
    lines.append("## Horizon x age x tier x role")
    lines.append("")
    if sufficient:
        header = (
            f"  {'horizon':<10} {'age':<7} {'tier':<4} {'role':<11} {'n':>5} "
            f"{'hold':>6} {'break':>6} {'trap':>6} {'phantom':>7} "
            f"{'n_hold':>7} {'n_break':>7}  bal/grind"
        )
    else:
        header = (
            f"  {'horizon':<10} {'age':<7} {'tier':<4} {'role':<11} {'n':>5} "
            f"{'hold':>6} {'break':>6} {'trap':>6} {'phantom':>7} "
            f"{'n_hold':>7} {'n_break':>7}  bal/grind  (raw counts)"
        )
    lines.append(header)
    if buckets:
        for key in sorted(buckets, key=_sort_key):
            horizon, band, tier, role = key
            b = buckets[key]
            n = b["n"]
            if sufficient:
                cells = (
                    _rate(b["hold"], n),
                    _rate(b["break"], n),
                    _rate(b["trap"], n),
                    _rate(b["phantom"], n),
                    _rate(b["naked_hold"], n),
                    _rate(b["naked_break"], n),
                )
            else:
                cells = (
                    f"{b['hold']:>6}",
                    f"{b['break']:>6}",
                    f"{b['trap']:>6}",
                    f"{b['phantom']:>7}",
                    f"{b['naked_hold']:>7}",
                    f"{b['naked_break']:>7}",
                )
            bal_grind = f"{b['S4_BALANCE']}/{b['S5_WATCH']}"
            lines.append(
                f"  {horizon:<10} {band:<7} {tier:<4} {role:<11} {n:>5} "
                f"{cells[0]} {cells[1]} {cells[2]} {cells[3]} "
                f"{cells[4]} {cells[5]}  {bal_grind}"
            )
    else:
        lines.append("  (no rows)")

    # Naked roll-up.
    lines.append("")
    lines.append("## Naked hi/lo roll-up (horizon x age)")
    lines.append("")
    if naked_rollup:
        lines.append(
            f"  {'horizon':<10} {'age':<7} {'n':>5} {'hold':>6} {'break':>6}"
        )
        for key in sorted(
            naked_rollup,
            key=lambda k: (
                k[0],
                _AGE_ORDER.index(k[1]) if k[1] in _AGE_ORDER else len(_AGE_ORDER),
            ),
        ):
            horizon, band = key
            r = naked_rollup[key]
            n = r["n"]
            if sufficient:
                hold_c = _rate(r["naked_hold"], n)
                break_c = _rate(r["naked_break"], n)
            else:
                hold_c = f"{r['naked_hold']:>6}"
                break_c = f"{r['naked_break']:>6}"
            lines.append(
                f"  {horizon:<10} {band:<7} {n:>5} {hold_c} {break_c}"
            )
    else:
        lines.append("  (no naked rows)")

    lines.append("")
    return "\n".join(lines)


def main() -> None:
    # Load .env at CLI time (NOT import time): importing this module for its
    # helpers in tests must not leak host/prod env into the test session.
    load_dotenv(Path(__file__).resolve().parents[3] / ".env")
    args = _build_args()
    print(
        build_report(
            args.db,
            days=args.days,
            instrument=args.instrument,
            min_rows=args.min_rows,
        )
    )


if __name__ == "__main__":
    main()
