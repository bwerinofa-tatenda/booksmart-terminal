"""July-8 regime-transition replay (Plan 2 Commit D.6 — report, NOT a gate).

Reads ``public.minute_bars`` for one UTC day (default 2026-07-08, GCQ6) from
the prod DB in a READ-ONLY transaction, reconstructs the 15m/30m/1h ladder
minute-by-minute (real ``classify_price_regime`` / ``classify_vol_regime``
thresholds — the live GC module defaults), drives the real
``RegimeTransitionDetector`` offline with a fake clock (bar timestamps), and
appends the confirmed-transition timeline to ``tasks/regime-replay-jul8.md``.

Limitations (stated in the report): C3 (SVI flow) and C4 (brief bias) are not
reconstructable from minute bars — the offline getters return None, so both
checks fail and every ONSET/REVERSAL grades MUTE by construction. The
kind/label/vol columns are the evidence; grades go live-only. The operator
expectation (§D.6): a PRICE REVERSAL whose new label points UP (direction
LONG) with ELEVATED+ vol SHOULD appear in the 15:45–17:15 UTC span; its
absence is a planning finding, not an implementer failure.

Usage:
    PYTHONPATH=src python scripts/replay_regime_transitions.py [--dry-run]
        [--date 2026-07-08] [--instrument GCQ6]
        [--dsn postgresql://booksmart:booksmart_dev@localhost:5432/booksmart]
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import asyncpg

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from booksmart.indicators.delta.price_regime import classify_price_regime  # noqa: E402
from booksmart.indicators.delta.vol_regime import classify_vol_regime  # noqa: E402
from booksmart.signals.regime_transitions import (  # noqa: E402
    MONITORED_WINDOWS,
    RegimeTransitionDetector,
)

_WINDOW_SECONDS = {"15m": 900, "30m": 1800, "1h": 3600}
_ANCHOR_TOLERANCE_S = 300  # anchor bar may sit up to 5 min behind the window edge
_REPORT = Path(__file__).resolve().parent.parent / "tasks" / "regime-replay-jul8.md"

_QUERY = """
SELECT timestamp, open, high, low, close
FROM public.minute_bars
WHERE instrument = $1
  AND timestamp >= $2
  AND timestamp < $3
ORDER BY timestamp
"""


class _Bus:
    def __init__(self) -> None:
        self.events: list = []

    async def publish(self, event) -> None:  # EventBus.publish is async
        self.events.append(event)


async def _none_svi():
    return None


def _ladder_at(bars: list, idx: int) -> dict:
    """Reconstruct the 15m/30m/1h ladder rows at bar index ``idx``.

    returns_points = close(t) - close(anchor) with the anchor being the newest
    bar at or before t-W (within a 5-minute tolerance, else None — mirrors the
    returns provider's unavailability semantics). range_points = max(high) -
    min(low) over (t-W, t]. window_fill_pct = observed/expected minutes.
    """
    now_ts = bars[idx]["timestamp"]
    ladder: dict[str, dict] = {}
    for window in MONITORED_WINDOWS:
        seconds = _WINDOW_SECONDS[window]
        edge = now_ts - timedelta(seconds=seconds)

        anchor_close = None
        for j in range(idx, -1, -1):
            ts = bars[j]["timestamp"]
            if ts <= edge:
                if (edge - ts).total_seconds() <= _ANCHOR_TOLERANCE_S:
                    anchor_close = bars[j]["close"]
                break

        highs: list[float] = []
        lows: list[float] = []
        count = 0
        for j in range(idx, -1, -1):
            ts = bars[j]["timestamp"]
            if ts <= edge:
                break
            highs.append(bars[j]["high"])
            lows.append(bars[j]["low"])
            count += 1

        returns_points = (
            round(bars[idx]["close"] - anchor_close, 4)
            if anchor_close is not None
            else None
        )
        range_points = round(max(highs) - min(lows), 4) if highs else None
        ladder[window] = {
            "price_regime": classify_price_regime(returns_points, window),
            "vol_regime": classify_vol_regime(range_points, window),
            "returns_points": returns_points,
            "range_points": range_points,
            "window_fill_pct": round(count / (seconds / 60.0), 4),
        }
    return ladder


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", default="2026-07-08")
    parser.add_argument("--instrument", default="GCQ6")
    parser.add_argument(
        "--dsn",
        default="postgresql://booksmart:booksmart_dev@localhost:5432/booksmart",
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    day = datetime.fromisoformat(args.date).replace(tzinfo=timezone.utc)
    # 90-minute pre-day lookback warms the 1h window + anchor tolerance so the
    # day's first hour isn't artificially cold (council finding 5); lookback
    # bars feed ladder computation only, never evaluation.
    lookback_start = day - timedelta(minutes=90)
    conn = await asyncpg.connect(args.dsn)
    try:
        async with conn.transaction(readonly=True):
            rows = await conn.fetch(
                _QUERY, args.instrument, lookback_start, day + timedelta(days=1)
            )
    finally:
        await conn.close()

    # minute_bars prices are NUMERIC → asyncpg yields Decimal; the detector's
    # magnitude guard (isinstance int/float) and the live ladder both speak
    # float, so normalize here (the live path is float-native already).
    bars = [
        {
            "timestamp": r["timestamp"],
            "open": float(r["open"]),
            "high": float(r["high"]),
            "low": float(r["low"]),
            "close": float(r["close"]),
        }
        for r in rows
    ]
    print(f"{args.instrument} {args.date}: {len(bars)} minute bars")
    if args.dry_run or not bars:
        return

    current_ladder: dict = {}
    bus = _Bus()
    detector = RegimeTransitionDetector(
        ladder_getter=lambda: current_ladder,
        svi_getter=_none_svi,  # C3 not reconstructable offline
        snapshot_getter=lambda: None,  # C4 not reconstructable offline
        event_bus=bus,
        instrument=args.instrument,
        confirm_minutes=3,
        cooldown_seconds=600,
    )

    for idx in range(len(bars)):
        if bars[idx]["timestamp"] < day:
            continue  # lookback bars warm the windows; only the day evaluates
        current_ladder = _ladder_at(bars, idx)
        await detector.evaluate_minute(bars[idx]["timestamp"])

    lines = [
        "",
        f"# Regime-transition replay — {args.date} ({args.instrument})",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        f"Source (READ-ONLY): public.minute_bars — {len(bars)} bars; detector "
        "K=3, cooldown 600s, real GC thresholds.",
        "",
        "## Limitations (read first)",
        "",
        "- **C3/C4 are not reconstructable from minute bars** (no SVI stream, "
        "no brief snapshots offline): every ONSET/REVERSAL grades **MUTE by "
        "construction**. Kind / labels / vol / magnitude are the evidence "
        "here; grades are live-only telemetry.",
        "- Bar-derived returns/range approximate the live providers "
        "(close-to-close vs anchor bar within 5-min tolerance; high-low over "
        "the window). Label flips at rung boundaries may differ by a minute "
        "vs live.",
        "- Evaluation runs on every bar minute (no market-hours gate offline).",
        "",
        "## §D.6 expectation (operator judges at checkpoint)",
        "",
        "A PRICE `REVERSAL` whose new label points UP (direction LONG), with "
        "ELEVATED+ vol, SHOULD appear in the **15:45–17:15 UTC** span (the "
        "machine-visible July-8 reversal window from the dissection). Its "
        "absence is a planning finding, not an implementer failure.",
        "",
        "## Confirmed-transition timeline",
        "",
        "| time (UTC) | axis | window | transition | kind | direction | vol | magnitude | grade |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    hits = []
    for evt in bus.events:
        grade = (evt.conjunction or {}).get("grade") if evt.conjunction else None
        lines.append(
            f"| {evt.timestamp.strftime('%H:%M')} | {evt.axis} | {evt.window} "
            f"| {evt.previous_label} → {evt.new_label} | {evt.kind} "
            f"| {evt.direction or '—'} | {evt.vol_regime or '—'} "
            f"| {evt.magnitude if evt.magnitude is not None else '—'} "
            f"| {grade or '—'} |"
        )
        in_span = (
            evt.timestamp.replace(tzinfo=timezone.utc)
            >= day.replace(hour=15, minute=45)
            and evt.timestamp.replace(tzinfo=timezone.utc)
            <= day.replace(hour=17, minute=15)
        )
        if (
            evt.axis == "PRICE"
            and evt.kind == "REVERSAL"
            and evt.direction == "LONG"
            and evt.vol_regime in ("ELEVATED", "EXPANDED")  # §D.6: ELEVATED+ vol
            and in_span
        ):
            hits.append(evt)

    lines += [
        "",
        "## §D.6 expectation check",
        "",
        (
            f"**{len(hits)} PRICE REVERSAL→LONG event(s) inside 15:45–17:15 UTC**"
            + (
                " — the machine-visible reversal IS in the timeline."
                if hits
                else " — ABSENT. Per the sheet this is a planning finding, "
                "not an implementer failure; take it to the checkpoint."
            )
        ),
        "",
    ]

    with _REPORT.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print(f"{len(bus.events)} confirmed transitions; report appended to {_REPORT}")
    # Windows consoles may be cp1252 — echo encoding-safe (the report file
    # itself is written UTF-8 above).
    for line in lines[lines.index("## Confirmed-transition timeline") :]:
        print(
            line.encode(sys.stdout.encoding or "utf-8", errors="replace").decode(
                sys.stdout.encoding or "utf-8"
            )
        )


if __name__ == "__main__":
    asyncio.run(main())
