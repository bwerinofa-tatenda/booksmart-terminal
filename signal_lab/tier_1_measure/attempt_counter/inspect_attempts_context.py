"""Walk ``signal_attempts.context_payload`` blobs and audit horizon coverage.

For each sampled attempt, decompress the gzipped JSON context that the
orchestrator persisted and tabulate, per indicator, whether the data
exposes ``signal_horizon`` / ``window_fill_pct`` — the precondition the
``trader_expert`` skill's GATE 2 (Persistence Audit) and GATE 3
(Framework Count) rely on.

Default behaviour walks the most recent NO_SIGNAL attempts whose
``failed_gate`` mentions GATE_2 or GATE_3 — directly answering the
question that motivated the audit: *does the context dict actually
contain the horizon labels the skill is asked to read?*

``--check`` mode exits non-zero if any of the four core indicators
(delta, svi, program, absorption) failed to expose ``signal_horizon``
in at least one sampled attempt. Useful as a post-deploy verification
gate after the ``lift-emission-rate`` work (see the related plan).

Run from anywhere on the host::

    python signal_lab/tier_1_measure/attempt_counter/inspect_attempts_context.py
    python ... inspect_attempts_context.py --outcome ALL --days 1
    python ... inspect_attempts_context.py --gate GATE_3 --limit 5
    python ... inspect_attempts_context.py --check                # CI-friendly
"""
from __future__ import annotations

import argparse
import os
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Connection

try:
    from booksmart.signals.attempts import decompress_context
except ImportError as exc:  # pragma: no cover — host-only diagnostic
    print(
        "ERROR: cannot import booksmart.signals.attempts.decompress_context. "
        "Install the package in editable mode first: pip install -e .",
        file=sys.stderr,
    )
    raise SystemExit(2) from exc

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

# The four indicator sections the skill's GATE 2 / GATE 3 explicitly
# read for `signal_horizon`. Coverage across these is what the audit
# (and the `--check` gate) cares about.
CORE_INDICATORS: tuple[str, ...] = ("delta", "svi", "program", "absorption")

# Event-list indicators: an empty list means "no events occurred", not
# "horizon contract broken". --check treats these as neutral when empty.
EVENT_LIST_INDICATORS: frozenset[str] = frozenset({"absorption"})

# Other context sections that may carry horizon information; surfaced
# in the aggregate view but not gated on.
EXTENDED_INDICATORS: tuple[str, ...] = (
    "absorption_at_levels",
    "heatmap_key_levels",
    "heatmap_dynamics",
    "large_trades",
    "options",
    "hedging_pressure",
)

SESSION_LIKE: frozenset[str] = frozenset({"SESSION", "STRUCTURAL"})
QUALIFYING_FILL_FLOOR: float = 0.20


# ── Pure walker (module-level for future test coverage) ────────────────


@dataclass(frozen=True)
class FrameRecord:
    """One occurrence of a ``signal_horizon`` somewhere in a context dict."""

    indicator: str
    path: str
    horizon: str
    window_fill_pct: float | None
    window_seconds: float | None
    label: str


def walk_context(ctx: dict | None) -> list[FrameRecord]:
    """Recursively scan ``ctx`` for nodes carrying ``signal_horizon``.

    Returns one :class:`FrameRecord` per occurrence. The ``indicator``
    field is the top-level context key whose subtree contains the node
    (e.g. ``"delta"`` for ``ctx["delta"]["timeframes"]["5m"]``). Nodes
    found directly at the root, or under an unrecognised key, get
    ``indicator="<root>"``.
    """
    records: list[FrameRecord] = []
    if not isinstance(ctx, dict):
        return records

    def descend(node: Any, path: str, indicator: str) -> None:
        if isinstance(node, dict):
            horizon = node.get("signal_horizon")
            if isinstance(horizon, str):
                fill = node.get("window_fill_pct")
                fill_f: float | None
                if isinstance(fill, (int, float)):
                    fill_f = float(fill)
                else:
                    fill_f = None
                wsec = node.get("window_seconds")
                wsec_f: float | None
                if isinstance(wsec, (int, float)):
                    wsec_f = float(wsec)
                else:
                    wsec_f = None
                label = (
                    node.get("label")
                    or node.get("timeframe")
                    or node.get("name")
                    or ""
                )
                records.append(
                    FrameRecord(
                        indicator=indicator,
                        path=path,
                        horizon=horizon,
                        window_fill_pct=fill_f,
                        window_seconds=wsec_f,
                        label=str(label),
                    )
                )
            for key, value in node.items():
                descend(value, f"{path}.{key}", indicator)
        elif isinstance(node, list):
            for idx, value in enumerate(node):
                descend(value, f"{path}[{idx}]", indicator)

    # Walk each top-level key independently so we can attribute records
    # to the indicator section they came from.
    for key, value in ctx.items():
        descend(value, f"ctx.{key}", key)

    return records


def qualifying_frames(records: list[FrameRecord]) -> list[FrameRecord]:
    """Frames satisfying GATE 2/3's SESSION-or-STRUCTURAL + fill >= 0.20 precondition."""
    return [
        r
        for r in records
        if r.horizon in SESSION_LIKE
        and r.window_fill_pct is not None
        and r.window_fill_pct >= QUALIFYING_FILL_FLOOR
    ]


# ── CLI ────────────────────────────────────────────────────────────────


def _build_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Audit signal_horizon / window_fill_pct coverage inside "
            "signal_attempts.context_payload blobs."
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
        "--outcome",
        default="NO_SIGNAL",
        help=(
            "Filter attempts by outcome (EMITTED|NO_SIGNAL|VETOED|PIPELINE_ERROR|ALL). "
            "Default: NO_SIGNAL."
        ),
    )
    parser.add_argument(
        "--gate",
        default="GATE_2,GATE_3",
        help=(
            "Comma-separated failed_gate tokens to match via LIKE %%TOKEN%%. "
            "Pass empty string to disable. Default: GATE_2,GATE_3."
        ),
    )
    parser.add_argument("--killzone", default=None, help="Restrict to this killzone (e.g. NY1).")
    parser.add_argument("--instrument", default=None, help="Restrict to this instrument (e.g. GC).")
    parser.add_argument(
        "--days",
        type=int,
        default=7,
        help="Only consider attempts created within the last N days. Default: 7.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=10,
        help="Maximum number of attempts to sample. Default: 10.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help=(
            "Exit 1 if any of the four core indicators (delta, svi, program, "
            "absorption) fails to expose signal_horizon in any sampled attempt. "
            "Use as a post-deploy verification gate."
        ),
    )
    return parser.parse_args()


def _select_attempts(conn: Connection, args: argparse.Namespace) -> list:
    clauses: list[str] = ["context_payload IS NOT NULL"]
    params: dict[str, Any] = {}

    if args.outcome and args.outcome.upper() != "ALL":
        clauses.append("outcome = :outcome")
        params["outcome"] = args.outcome.upper()

    gate_tokens = [t.strip() for t in (args.gate or "").split(",") if t.strip()]
    if gate_tokens:
        likes: list[str] = []
        for i, tkn in enumerate(gate_tokens):
            key = f"gate{i}"
            likes.append(f"failed_gate LIKE :{key}")
            params[key] = f"%{tkn}%"
        clauses.append("(" + " OR ".join(likes) + ")")

    if args.killzone:
        clauses.append("killzone = :killzone")
        params["killzone"] = args.killzone

    if args.instrument:
        clauses.append("instrument = :instrument")
        params["instrument"] = args.instrument

    if args.days and args.days > 0:
        params["cutoff"] = (
            datetime.now(timezone.utc) - timedelta(days=args.days)
        ).isoformat()
        clauses.append("created_at >= :cutoff")

    where = " AND ".join(clauses)
    sql = (
        "SELECT id, created_at, instrument, killzone, outcome, failed_gate, "
        f"context_payload FROM {_bd(conn, 'signal_attempts')} "
        f"WHERE {where} ORDER BY created_at DESC LIMIT :limit"
    )
    params["limit"] = args.limit
    return conn.execute(text(sql), params).mappings().all()


def _format_filter_summary(args: argparse.Namespace) -> str:
    parts = [f"outcome={args.outcome}"]
    if args.gate:
        parts.append(f"gate~{args.gate}")
    if args.killzone:
        parts.append(f"killzone={args.killzone}")
    if args.instrument:
        parts.append(f"instrument={args.instrument}")
    parts.append(f"days={args.days}")
    parts.append(f"limit={args.limit}")
    return " ".join(parts)


def _is_empty_event_list(ctx: dict, indicator: str) -> bool:
    """True if ``ctx[indicator]`` is an empty list (no events occurred)."""
    section = ctx.get(indicator)
    return isinstance(section, list) and len(section) == 0


def main() -> None:
    # Load .env at CLI time (NOT import time): importing this module for its
    # helpers in tests must not leak host/prod env into the test session.
    load_dotenv(Path(__file__).resolve().parents[3] / ".env")
    args = _build_args()

    c = _connect_readonly(args.db)

    rows = _select_attempts(c, args)
    print(f"Filter: {_format_filter_summary(args)}")
    print(f"Sampled attempts: {len(rows)}\n")

    if not rows:
        print("No attempts matched the filter — try widening --days or --outcome.")
        c.close()
        sys.exit(0)

    # Per-indicator coverage aggregates across the sample.
    indicator_attempts_with_horizon: Counter[str] = Counter()
    indicator_frame_count: Counter[str] = Counter()
    indicator_qualifying_count: Counter[str] = Counter()
    indicator_empty_event_count: Counter[str] = Counter()
    attempts_with_qualifying_frame: int = 0
    # For --check: which CORE indicators were MISSING in at least one attempt
    core_missing_in: dict[str, list[int]] = {ind: [] for ind in CORE_INDICATORS}

    for row in rows:
        ctx = decompress_context(row["context_payload"])
        if ctx is None:
            print(f"--- id={row['id']} {row['created_at']} :: payload unreadable, skipping ---")
            continue

        records = walk_context(ctx)
        by_indicator: dict[str, list[FrameRecord]] = {}
        for rec in records:
            by_indicator.setdefault(rec.indicator, []).append(rec)

        qualifying = qualifying_frames(records)
        if qualifying:
            attempts_with_qualifying_frame += 1

        # Per-attempt printout
        print(
            f"--- id={row['id']} {row['created_at']} kz={row['killzone'] or '-'} "
            f"outcome={row['outcome']} failed_gate={row['failed_gate'] or '-'} ---"
        )
        for indicator in CORE_INDICATORS:
            frames = by_indicator.get(indicator, [])
            if frames:
                indicator_attempts_with_horizon[indicator] += 1
                indicator_frame_count[indicator] += len(frames)
                q = sum(1 for f in frames if f in qualifying)
                indicator_qualifying_count[indicator] += q
                horizons = Counter(f.horizon for f in frames)
                horizon_str = ", ".join(f"{h}:{n}" for h, n in horizons.most_common())
                print(f"  {indicator:<12} OK     frames={len(frames):<3} {{{horizon_str}}} qualifying={q}")
            elif indicator in EVENT_LIST_INDICATORS and _is_empty_event_list(ctx, indicator):
                indicator_empty_event_count[indicator] += 1
                print(f"  {indicator:<12} EMPTY  no recent events; not checked")
            else:
                core_missing_in[indicator].append(row["id"])
                print(f"  {indicator:<12} MISSING (no signal_horizon found in ctx['{indicator}'])")

        # Brief mention of extended indicators that exposed horizon, if any
        ext_hits = [ind for ind in EXTENDED_INDICATORS if by_indicator.get(ind)]
        if ext_hits:
            ext_summary = ", ".join(
                f"{ind}({len(by_indicator[ind])})" for ind in ext_hits
            )
            print(f"  extended    : {ext_summary}")

        if qualifying:
            sample = qualifying[:3]
            sample_str = ", ".join(
                f"{f.indicator}/{f.label or '?'} {f.horizon}@{f.window_fill_pct:.2f}"
                for f in sample
            )
            more = f" (+{len(qualifying) - 3} more)" if len(qualifying) > 3 else ""
            print(f"  qualifying  : {len(qualifying)} frames — {sample_str}{more}")
        else:
            print("  qualifying  : 0 — no SESSION/STRUCTURAL frame with fill >= 0.20")
        print()

    # Aggregate summary
    n = len(rows)
    print("=" * 64)
    print("Aggregate coverage across sample")
    print("=" * 64)
    print(f"Attempts sampled: {n}")
    print(
        f"Attempts with at least one SESSION/STRUCTURAL frame "
        f"@ fill >= {QUALIFYING_FILL_FLOOR:.2f}: "
        f"{attempts_with_qualifying_frame}/{n}"
    )
    print("\nPer-indicator coverage (CORE):")
    for indicator in CORE_INDICATORS:
        present = indicator_attempts_with_horizon[indicator]
        frames = indicator_frame_count[indicator]
        qual = indicator_qualifying_count[indicator]
        empty = indicator_empty_event_count[indicator]
        suffix = f" | {empty:>3} empty (no events)" if empty else ""
        print(
            f"  {indicator:<12} present in {present:>3}/{n} attempts | "
            f"{frames:>4} frames total | "
            f"{qual:>4} qualifying (SESSION/STRUCTURAL @ fill >= {QUALIFYING_FILL_FLOOR:.2f})"
            f"{suffix}"
        )

    # --check mode verdict
    if args.check:
        failing = {
            ind: ids for ind, ids in core_missing_in.items() if ids
        }
        if not failing:
            print("\nCHECK PASS: all four core indicators exposed signal_horizon in every sampled attempt.")
            c.close()
            sys.exit(0)
        print("\nCHECK FAIL: the following core indicators failed to expose signal_horizon")
        for ind, ids in failing.items():
            sample = ", ".join(str(i) for i in ids[:5])
            extra = f" (+{len(ids) - 5} more)" if len(ids) > 5 else ""
            print(f"  {ind:<12} MISSING in {len(ids)}/{n} attempts — ids: {sample}{extra}")
        c.close()
        sys.exit(1)

    c.close()


if __name__ == "__main__":
    main()
