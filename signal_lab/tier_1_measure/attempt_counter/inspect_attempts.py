"""Host-only, read-only inspector for the ``booksmart_data.signal_attempts`` table.

Canonical tier-1 attempt-counter inspection tool. Produces the outcome /
gate / veto / error histograms and a recent-attempts tail used to monitor
the signal-emission rate. See the companion README.md in this directory
and the lab plan at ``signal_lab/IMPLEMENTATION_PLAN.md`` for context.

Reads over the read-only ``booksmart_ro`` Postgres role (see
``scripts/sql/booksmart_ro.sql``); a bare filesystem ``--db`` is read as a
local SQLite copy instead.

Run from the repo root (or anywhere on the host)::

    python signal_lab/tier_1_measure/attempt_counter/inspect_attempts.py
    python signal_lab/tier_1_measure/attempt_counter/inspect_attempts.py --days 1 --limit 5
    python signal_lab/tier_1_measure/attempt_counter/inspect_attempts.py --instrument GC
"""
from __future__ import annotations

import argparse
import os
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Connection

_DEFAULT_RO_URL = "postgresql+psycopg2://booksmart_ro@localhost:5432/booksmart"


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


def _build_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Inspect signal_attempts: outcome / gate / veto / error histograms.",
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
        default=7,
        help="Rolling window (days) for the recent-window summary block. Default: 7.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=20,
        help="Row count for the most-recent-attempts tail. Default: 20.",
    )
    parser.add_argument(
        "--instrument",
        default=None,
        help="If set, restrict every query to this instrument (e.g. GC).",
    )
    return parser.parse_args()


def _instrument_clause(args: argparse.Namespace, prefix: str = "WHERE") -> str:
    """Return an optional ``instrument`` filter fragment (bind name ``:instrument``)."""
    if not args.instrument:
        return ""
    return f" {prefix} instrument = :instrument"


def _and_instrument(args: argparse.Namespace) -> str:
    if not args.instrument:
        return ""
    return " AND instrument = :instrument"


def _params(args: argparse.Namespace, **extra: object) -> dict[str, object]:
    """Bind-param dict carrying ``instrument`` when set plus any extras."""
    params: dict[str, object] = dict(extra)
    if args.instrument:
        params["instrument"] = args.instrument
    return params


def main() -> None:
    # Load .env at CLI time (NOT import time): importing this module for its
    # helpers in tests must not leak host/prod env into the test session.
    load_dotenv(Path(__file__).resolve().parents[3] / ".env")
    args = _build_args()

    conn = _connect_readonly(args.db)
    tbl = _bd(conn, "signal_attempts")

    inst_label = f" (instrument={args.instrument})" if args.instrument else ""

    where_inst = _instrument_clause(args)
    total = conn.execute(
        text(f"SELECT COUNT(*) FROM {tbl}{where_inst}"), _params(args)
    ).scalar()
    earliest = conn.execute(
        text(f"SELECT MIN(created_at) FROM {tbl}{where_inst}"), _params(args)
    ).scalar()
    latest = conn.execute(
        text(f"SELECT MAX(created_at) FROM {tbl}{where_inst}"), _params(args)
    ).scalar()
    print(f"\nTotal attempts{inst_label}: {total}")
    print(f"Earliest: {earliest}")
    print(f"Latest:   {latest}")

    print(f"\n=== Outcome breakdown (ALL TIME{inst_label}) ===")
    for r in conn.execute(
        text(
            f"SELECT outcome, COUNT(*) FROM {tbl}{where_inst} "
            "GROUP BY outcome ORDER BY 2 DESC"
        ),
        _params(args),
    ).fetchall():
        pct = 100.0 * r[1] / max(total, 1)
        print(f"  {r[0]:<16} {r[1]:>6} ({pct:5.1f}%)")

    print(f"\n=== Failed gate histogram (ALL TIME{inst_label}) ===")
    base = f"SELECT failed_gate, COUNT(*) FROM {tbl} WHERE failed_gate IS NOT NULL"
    inst_and = _and_instrument(args)
    for r in conn.execute(
        text(f"{base}{inst_and} GROUP BY failed_gate ORDER BY 2 DESC"),
        _params(args),
    ).fetchall():
        print(f"  {r[0]:<40} {r[1]}")

    print(f"\n=== Veto reasons (ALL TIME{inst_label}) ===")
    base = f"SELECT veto_reason, COUNT(*) FROM {tbl} WHERE veto_reason IS NOT NULL"
    for r in conn.execute(
        text(f"{base}{inst_and} GROUP BY veto_reason ORDER BY 2 DESC LIMIT 20"),
        _params(args),
    ).fetchall():
        print(f"  {(r[0] or '')[:80]:<80} {r[1]}")

    print(f"\n=== Error class (ALL TIME{inst_label}) ===")
    base = f"SELECT error_class, COUNT(*) FROM {tbl} WHERE error_class IS NOT NULL"
    for r in conn.execute(
        text(f"{base}{inst_and} GROUP BY error_class ORDER BY 2 DESC"),
        _params(args),
    ).fetchall():
        print(f"  {r[0]:<40} {r[1]}")

    print(f"\n=== Per-killzone outcome (ALL TIME{inst_label}) ===")
    for r in conn.execute(
        text(
            f"""
            SELECT killzone, outcome, COUNT(*)
            FROM {tbl}{where_inst}
            GROUP BY killzone, outcome
            ORDER BY killzone, 3 DESC
            """
        ),
        _params(args),
    ).fetchall():
        print(f"  {(r[0] or 'NULL'):<10} {r[1]:<16} {r[2]}")

    # Recent window
    cutoff = (
        datetime.now(timezone.utc) - timedelta(days=args.days)
    ).isoformat()
    print(f"\n=== Last {args.days} days{inst_label} (since {cutoff}) ===")
    inst_and_window = _and_instrument(args)
    rows = conn.execute(
        text(
            f"SELECT outcome, failed_gate, veto_reason, error_class, "
            f"macro_brief_failed FROM {tbl} "
            f"WHERE created_at >= :cutoff{inst_and_window}"
        ),
        _params(args, cutoff=cutoff),
    ).mappings().all()
    print(f"  Total: {len(rows)}")
    if rows:
        oc = Counter(r["outcome"] for r in rows)
        for o, n in oc.most_common():
            print(f"    {o:<16} {n} ({100.0 * n / len(rows):5.1f}%)")
        gates = Counter(r["failed_gate"] for r in rows if r["failed_gate"])
        if gates:
            print("  Failed gates:")
            for g, n in gates.most_common(20):
                print(f"    {g:<40} {n}")
        macro_fail = sum(1 for r in rows if r["macro_brief_failed"])
        if macro_fail:
            print(f"  Macro brief failed: {macro_fail}")

    # Recent N tail
    print(f"\n=== Last {args.limit} attempts{inst_label} ===")
    tail_inst = _instrument_clause(args)
    for r in conn.execute(
        text(
            f"""
            SELECT created_at, killzone, outcome, signal_type, confidence,
                   failed_gate, veto_reason, error_class, macro_brief_failed
            FROM {tbl}{tail_inst}
            ORDER BY created_at DESC
            LIMIT :limit
            """
        ),
        _params(args, limit=args.limit),
    ).mappings().all():
        mfail = r["macro_brief_failed"]
        print(
            f"  {r['created_at']}  kz={r['killzone'] or '-':<8} "
            f"{r['outcome']:<16} type={r['signal_type'] or '-':<10} "
            f"conf={r['confidence'] or '-':<6} gate={r['failed_gate'] or '-'} "
            f"err={r['error_class'] or '-'} mfail={mfail}"
        )

    conn.close()


if __name__ == "__main__":
    main()
