#!/usr/bin/env python3
"""Offline price-regime threshold calibration (DP2 go-live gate).

Reads recorded one-minute bars (from PostgreSQL ``minute_bars`` or a CSV export),
computes the rolling net displacement ``close[t] - close[t - window]`` for every
ladder window in :data:`PRICE_REGIME_THRESHOLDS`, and prints the ``|return|``
percentile distribution (overall and bucketed by session) alongside the current
ladder and a suggested ``drift = p60 / trend = p80`` re-cut.  It is an OFFLINE
analysis tool: it never runs in prod, writes nothing anywhere, and always exits 0.

DB access mirrors ``scripts/backfill_minute_bars.py`` (``--dsn`` defaults to
``DATABASE_URL``; the async ``postgresql+asyncpg://`` scheme is required).  Pass
``--csv PATH`` (columns ``ts,open,high,low,close``) to run against an export when
the DB is unreachable.

GO-LIVE GATE (DP2): do NOT flip ``AI_PRICE_REGIME_ENABLED`` until this script has
been run over >=2 weeks of recorded ``minute_bars`` and the ladder in
``booksmart.indicators.delta.price_regime`` is either validated or re-cut from its
output (values edited there as a separate, trivially-reviewed commit).  Also honor
the co-requisite ``BARS_LOOKBACK_HOURS=25`` at flip.

Usage:
    python scripts/calibrate_price_regime.py --start 2026-06-01 --end 2026-06-15 \
        --instrument GC [--dsn postgresql+asyncpg://...]
    python scripts/calibrate_price_regime.py --csv export.csv
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import math
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).parent.parent
# scripts/ are run from repo root; put src/ on the path so booksmart imports work
# (mirrors scripts/backfill_minute_bars.py).
sys.path.insert(0, str(ROOT / "src"))

from booksmart.indicators.delta.price_regime import (  # noqa: E402
    PRICE_REGIME_THRESHOLDS,
)

# Window name -> seconds for the price-regime ladder (mirrors the delta suite's
# TIMEFRAMES / RETURNS_ONLY_TIMEFRAMES so every PRICE_REGIME_THRESHOLDS key
# resolves to a duration without importing the tracker).
_WINDOW_SECONDS: dict[str, int] = {
    "5m": 300,
    "10m": 600,
    "15m": 900,
    "30m": 1800,
    "1h": 3600,
    "4h": 14400,
    "8h": 28800,
    "12h": 43200,
    "24h": 86400,
}

# Session buckets by the window END stamp's UTC hour (half-open ranges). Hours
# 21-23 UTC fall outside all three named sessions and count only in the overall.
_PERCENTILES: tuple[int, ...] = (50, 60, 70, 80, 90)


def _load_env() -> None:
    """Load operator env for the DB path (.env, then .env.prod fallback).

    Called from :func:`main` (not import time) so unit tests importing this module
    for its pure helpers do not pull the developer's .env into ``os.environ``.
    """
    load_dotenv(ROOT / ".env")
    if not os.getenv("DATABASE_URL"):
        load_dotenv(ROOT / ".env.prod", override=True)


def _parse_ts(raw: str) -> int:
    """Parse a CSV ``ts`` cell into unix seconds (epoch int or ISO datetime)."""
    raw = raw.strip()
    try:
        return int(float(raw))
    except ValueError:
        dt = datetime.fromisoformat(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return int(dt.timestamp())


def _day_epoch(date_str: str, *, end_of_day: bool = False) -> int:
    """Convert a ``YYYY-MM-DD`` string to a UTC unix-second boundary."""
    dt = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    if end_of_day:
        dt = dt.replace(hour=23, minute=59, second=59)
    return int(dt.timestamp())


def load_csv_bars(path: str) -> list[tuple[int, float]]:
    """Load ``(epoch, close)`` pairs from a ``ts,open,high,low,close`` CSV."""
    bars: list[tuple[int, float]] = []
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            bars.append((_parse_ts(row["ts"]), float(row["close"])))
    return bars


async def _load_db_bars(
    dsn: str, instrument: str, start_epoch: int, end_epoch: int
) -> list[tuple[int, float]]:
    """Load front-month ``(epoch, close)`` pairs from ``minute_bars``."""
    from booksmart.core.database import get_pg_session, init_postgres
    from booksmart.feeds.bars.repository import BarRepository

    await init_postgres(dsn)
    repo = BarRepository(session_factory=get_pg_session)
    bars = await repo.load_front_month_range(instrument, start_epoch, end_epoch)
    return [(bar.epoch, float(bar.close)) for bar in bars]


def _session(end_epoch: int) -> str | None:
    """Session bucket (ASIA/LONDON/NY) from a stamp's UTC hour, else None."""
    hour = datetime.fromtimestamp(end_epoch, tz=timezone.utc).hour
    if 0 <= hour < 6:
        return "ASIA"
    if 6 <= hour < 12:
        return "LONDON"
    if 12 <= hour < 21:
        return "NY"
    return None


def _dedup_sorted(bars: list[tuple[int, float]]) -> list[tuple[int, float]]:
    """Deduplicate by epoch (last wins) and return ascending by epoch."""
    by_epoch: dict[int, float] = {}
    for epoch, close in bars:
        by_epoch[int(epoch)] = float(close)
    return sorted(by_epoch.items())


def _window_abs_returns(
    bars: list[tuple[int, float]], window_seconds: int
) -> list[tuple[int, float]]:
    """``(end_epoch, |close[t] - close[t - window]|)`` for fully-spanned stamps.

    A stamp ``t`` is included only when a bar exists at BOTH ``t`` and
    ``t - window_seconds`` — i.e. the full window is spanned by data. Bars sit on
    exact minute epochs (opening edges), so the anchor is an exact lookup. The
    axis cancels out of a difference, so this measure is unchanged by it.
    """
    close_by_epoch = dict(bars)
    out: list[tuple[int, float]] = []
    for epoch, close in bars:
        anchor = close_by_epoch.get(epoch - window_seconds)
        if anchor is None:
            continue
        out.append((epoch, abs(close - anchor)))
    return out


def _percentile(sorted_values: list[float], pct: int) -> float:
    """Linear-interpolated percentile over a pre-sorted list (numpy 'linear')."""
    if len(sorted_values) == 1:
        return sorted_values[0]
    rank = (pct / 100.0) * (len(sorted_values) - 1)
    lo = math.floor(rank)
    hi = math.ceil(rank)
    if lo == hi:
        return sorted_values[lo]
    return sorted_values[lo] + (sorted_values[hi] - sorted_values[lo]) * (rank - lo)


def _pctl_block(values: list[float]) -> dict[str, float] | None:
    """``{"n": .., "p50": .., ...}`` for ``values``, or None when empty."""
    if not values:
        return None
    ordered = sorted(values)
    block: dict[str, float] = {"n": len(ordered)}
    for pct in _PERCENTILES:
        block[f"p{pct}"] = _percentile(ordered, pct)
    return block


def analyze(bars: list[tuple[int, float]]) -> dict:
    """Compute per-window percentile stats + suggested ladder from minute bars."""
    ordered = _dedup_sorted(bars)
    windows: dict[str, dict] = {}
    for name in PRICE_REGIME_THRESHOLDS:
        seconds = _WINDOW_SECONDS[name]
        rets = _window_abs_returns(ordered, seconds)
        overall = _pctl_block([value for _, value in rets])
        sessions: dict[str, dict | None] = {}
        for sess in ("ASIA", "LONDON", "NY"):
            sessions[sess] = _pctl_block(
                [value for stamp, value in rets if _session(stamp) == sess]
            )
        suggested = (
            {"drift": overall["p60"], "trend": overall["p80"]} if overall else None
        )
        p60s = [block["p60"] for block in sessions.values() if block]
        spread = max(p60s) / min(p60s) if p60s and min(p60s) > 0 else None
        windows[name] = {
            "seconds": seconds,
            "overall": overall,
            "sessions": sessions,
            "current": dict(PRICE_REGIME_THRESHOLDS[name]),
            "suggested": suggested,
            "session_spread": spread,
        }
    return {"bar_count": len(ordered), "windows": windows}


def format_report(analysis: dict, *, source_desc: str) -> str:
    """Render the calibration report as a pure-stdout string."""
    bar = "=" * 72
    lines = [bar, "PRICE-REGIME THRESHOLD CALIBRATION", bar]
    lines.append(f"  input: {source_desc}")
    lines.append(f"  bars:  {analysis['bar_count']} minute bars")
    lines.append("")
    lines.append("  Overall |return| percentiles (points) per ladder window:")
    header = (
        f"  {'window':<7}{'n':>6}{'p50':>9}{'p60':>9}{'p70':>9}{'p80':>9}"
        f"{'p90':>9}  {'cur d/t':>10}{'sug d/t':>13}{'sess-spread':>13}"
    )
    lines.append(header)
    lines.append("  " + "-" * (len(header) - 2))
    for name, win in analysis["windows"].items():
        overall = win["overall"]
        cur = win["current"]
        cur_s = f"{cur['drift']:.0f}/{cur['trend']:.0f}"
        if overall:
            body = (
                f"  {name:<7}{overall['n']:>6}{overall['p50']:>9.2f}"
                f"{overall['p60']:>9.2f}{overall['p70']:>9.2f}"
                f"{overall['p80']:>9.2f}{overall['p90']:>9.2f}"
            )
            sug = win["suggested"]
            sug_s = f"{sug['drift']:.2f}/{sug['trend']:.2f}"
        else:
            body = f"  {name:<7}{0:>6}{'-':>9}{'-':>9}{'-':>9}{'-':>9}{'-':>9}"
            sug_s = "-/-"
        spread = win["session_spread"]
        spread_s = f"{spread:.2f}" if spread is not None else "n/a"
        lines.append(f"{body}  {cur_s:>10}{sug_s:>13}{spread_s:>13}")
    lines.append("")
    lines.append("  Per-session |return| p60 (points), by window END stamp:")
    sess_header = f"  {'window':<7}{'ASIA':>12}{'LONDON':>12}{'NY':>12}"
    lines.append(sess_header)
    lines.append("  " + "-" * (len(sess_header) - 2))
    for name, win in analysis["windows"].items():
        cells = []
        for sess in ("ASIA", "LONDON", "NY"):
            block = win["sessions"][sess]
            cells.append(f"{block['p60']:.2f}" if block else "-")
        lines.append(f"  {name:<7}{cells[0]:>12}{cells[1]:>12}{cells[2]:>12}")
    lines.append("")
    lines.append(
        "  Suggested ladder = drift:p60 / trend:p80 (overall). GATE: run over >=2 "
        "weeks of recorded"
    )
    lines.append(
        "  minute_bars before flipping AI_PRICE_REGIME_ENABLED; validate or re-cut "
        "price_regime.py"
    )
    lines.append("  thresholds from this output, and set BARS_LOOKBACK_HOURS=25 at flip.")
    lines.append(bar)
    return "\n".join(lines)


def parse_args(argv=None):
    ap = argparse.ArgumentParser(
        description="Offline price-regime threshold calibration (DP2 go-live gate)."
    )
    ap.add_argument("--start", help="inclusive start date YYYY-MM-DD UTC (DB path)")
    ap.add_argument("--end", help="inclusive end date YYYY-MM-DD UTC (DB path)")
    ap.add_argument("--instrument", default="GC", help="contract root (default GC)")
    ap.add_argument(
        "--dsn",
        default=os.environ.get("DATABASE_URL"),
        help="async PostgreSQL URL (default: DATABASE_URL env)",
    )
    ap.add_argument(
        "--csv",
        help="minute-bar CSV (columns ts,open,high,low,close); DB alternative",
    )
    return ap.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)

    if args.csv:
        bars = load_csv_bars(args.csv)
        source_desc = f"csv {args.csv}"
    else:
        _load_env()
        dsn = args.dsn or os.environ.get("DATABASE_URL")
        if not (args.start and args.end):
            print("ERROR: --start and --end are required (or use --csv)")
            return 0
        if not dsn:
            print("ERROR: --dsn or DATABASE_URL required (or use --csv)")
            return 0
        if not dsn.startswith("postgresql+asyncpg://"):
            print(
                "ERROR: --dsn must use the async driver scheme "
                "'postgresql+asyncpg://' (got a different/sync scheme)"
            )
            return 0
        start_epoch = _day_epoch(args.start)
        end_epoch = _day_epoch(args.end, end_of_day=True)
        try:
            bars = asyncio.run(
                _load_db_bars(dsn, args.instrument, start_epoch, end_epoch)
            )
        except Exception as exc:  # DB unreachable: point the operator at --csv
            print(
                f"ERROR: DB load failed ({type(exc).__name__}: {exc}); "
                "try a --csv export instead"
            )
            return 0
        source_desc = f"db {args.instrument} {args.start}..{args.end} UTC"

    print(format_report(analyze(bars), source_desc=source_desc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
