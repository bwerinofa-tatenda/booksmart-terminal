r"""Replay stored trades and BBO quotes through the real AbsorptionDetector.

Answers DE-26: the break bands were derived from the ambient 1-minute bar range,
but the gate they land on (detector.py:321) compares ONE candidate's mid
displacement from its OWN anchor over a 45-second window. If the second
statistic is much smaller than the first, a band can exceed everything the tape
achieves and the product's sweep channel is dark by construction.

What this returns is the distribution of peak_displacement_ticks over every
RESOLVED candidate, which is the population a break band is a threshold on. The
emitted half of that population is censored by the very threshold being
calibrated, so it cannot answer the question on its own.

This drives the real detector. It never re-implements candidate formation in
SQL, for the same reason scripts/replay_emission_decision.py does not: a
re-implementation measures itself.

Run it on the HOST, against the current tree. The image is behind and src/ is
COPY'd rather than mounted, so an in-container run replays a stale detector.

Limits, which are properties of the stored data and not of this script:

  1. public.trades has permanent RTH holes, so candidate FORMATION is
     incomplete. The shape of the distribution survives that; a COUNT does not.
     Do not report "N sweeps per day" from this.
  2. bbo_quotes holds top-of-book sizes only, not depth at the candidate's
     price, so refill_ratio stays None on every replayed candidate and the
     refill half of the HELD gate is not exercised. IMPACT, REJECTED and RATIO
     replay faithfully.
  3. This is a counterfactual over stored inputs: what the detector WOULD have
     seen, not what it did see.

Extraction. timescaledb publishes no host port (the caddy overlay clears it by
design), so psql has to run inside compose. This is the exact form that was run
and verified; two details in it are load-bearing:

  -q      without it psql echoes "SET" onto stdout as the CSV's first line and
          the real header becomes row 1. Verified: it does.
  COPY    server-side, streaming to stdout, rather than the \\copy meta-command.
          Nothing here names a container-side path, so the extraction is not
          exposed to the MSYS path rewrite and runs from either shell.

    docker compose --env-file .env.prod -p booksmart exec -T timescaledb \\
      psql -q -U booksmart -d booksmart -v ON_ERROR_STOP=1 \\
      -c "SET statement_timeout='120s'" \\
      -c "COPY (SELECT ts, price, volume, side FROM public.trades
                WHERE instrument='GCZ6' AND source='live'
                AND ts >= '2026-08-25 13:30:00+00'
                AND ts <  '2026-08-25 14:00:00+00'
                ORDER BY ts) TO STDOUT WITH CSV HEADER" > gc_trades.csv

Same again against public.bbo_quotes selecting (ts, bid, ask) for bbo.csv; that
table has no source column and needs no filter.

Bind statement_timeout in the launching call. The cleanup path can itself be
refused, so the bound is prevention rather than something to rely on undoing.
Expect roughly 7k trades and 150k quotes per 30 RTH minutes on GC.
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import statistics
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

# The editable install on this host points at the sibling repo, so an import of
# booksmart would resolve to the wrong tree. Pin it to this one.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from booksmart.config import load_absorption_config  # noqa: E402
from booksmart.core.event_bus import EventBus  # noqa: E402
from booksmart.core.types import Side, TradeEvent  # noqa: E402
from booksmart.indicators.absorption.detector import AbsorptionDetector  # noqa: E402
from booksmart.products import ES, GC, NQ  # noqa: E402
from booksmart.products.templates import load_template  # noqa: E402

_PRODUCTS = {
    "gc": (GC, "config/templates/gc-default.yaml"),
    "es": (ES, "config/templates/es-draft.yaml"),
    "nq": (NQ, "config/templates/nq-draft.yaml"),
}

# trades.side is a smallint, not the Side string enum. nats_feed.py:103-104.
# Verified on GCZ6 over 2 days of live rows: only 1 and 2 occur, 141164/145829.
_SIDES = {1: Side.BUY, 2: Side.SELL}


@dataclass(frozen=True)
class _Bbo:
    bid: float
    ask: float


class _ReplayBook:
    """Duck-typed stand-in for OrderBook.

    Two methods, because two is all the detector ever calls: get_bbo
    (detector.py:145) and get_level_volume (:153). The real OrderBook is
    imported under `if TYPE_CHECKING` (:42-43), so nothing checks the type at
    runtime and no subclassing is needed.

    get_level_volume returns 0 the way the real book does for a level it cannot
    see (order_book.py:409-411). bbo_quotes carries top-of-book sizes only, so
    depth at an arbitrary candidate price is genuinely unavailable here, and 0
    is how _retry_anchor already spells that (:272-289). Returning a fabricated
    size would be the lie; returning 0 is not.
    """

    def __init__(self) -> None:
        self._bbo: _Bbo | None = None

    def set_bbo(self, bid: float, ask: float) -> None:
        self._bbo = _Bbo(bid, ask)

    def get_bbo(self) -> _Bbo | None:
        return self._bbo

    def get_level_volume(self, price: float, side: str) -> int:
        return 0


@dataclass
class _Resolution:
    """One candidate leaving _candidates, by whichever of the four routes."""

    outcome: str
    price: float
    peak_ticks: float
    disp_ticks: float | None
    # True when the candidate resolved BEFORE its deadline, so peak_ticks is a
    # lower bound on the peak the full confirmation window would have recorded.
    early: bool = False


def _instrument_detector(detector: AbsorptionDetector, out: list[_Resolution]) -> None:
    """Capture every resolution.

    A candidate leaves _candidates exactly once, by one of four routes:
    _emit_sweep pops at :619, _emit_rejected at :679, and _scan_deadlines at
    :421 for the HELD and fizzle paths. Hooking all four therefore partitions
    the population with nothing double counted and nothing lost.

    The fizzle REASON is not re-derived here. _record_fizzle already keeps that
    histogram in _fizzle_counts, and duplicating the branch logic is how a
    report comes to disagree with the code it is reporting on.

    Each resolution also records whether it arrived EARLY, meaning before the
    candidate's deadline. An early resolution ends the observation, so its peak
    is whatever the displacement was on the tick that resolved it rather than
    the maximum over the confirmation window. The outcome label cannot carry
    this: the deadline safety net at detector.py:467 emits under the same
    "IMPACT" as the early break at :333. HELD and every fizzle are deadline
    resolutions by construction, since _emit_absorption is reached only from
    :531 and _record_fizzle only from :496, both inside _finalize.
    """
    emit_sweep = detector._emit_sweep
    emit_rejected = detector._emit_rejected
    emit_absorption = detector._emit_absorption
    record_fizzle = detector._record_fizzle

    async def sweep(candidate, instrument, exchange_ts, method, **kw):
        out.append(
            _Resolution(method, candidate.price, candidate.peak_displacement_ticks,
                        kw.get("displacement_ticks"),
                        early=exchange_ts < candidate.deadline)
        )
        return await emit_sweep(candidate, instrument, exchange_ts, method, **kw)

    async def rejected(candidate, ts, **kw):
        out.append(
            _Resolution("REJECTED", candidate.price, candidate.peak_displacement_ticks,
                        kw.get("disp_ticks"), early=ts < candidate.deadline)
        )
        return await emit_rejected(candidate, ts, **kw)

    async def absorption(event):
        # The HELD event carries the peak itself (detector.py:528).
        out.append(
            _Resolution("HELD", event.price_level, event.peak_displacement_ticks,
                        event.displacement_ticks)
        )
        return await emit_absorption(event)

    def fizzle(candidate, final_disp, one_sided, refill_ratio):
        out.append(
            _Resolution("FIZZLE", candidate.price, candidate.peak_displacement_ticks,
                        final_disp)
        )
        return record_fizzle(candidate, final_disp, one_sided, refill_ratio)

    detector._emit_sweep = sweep
    detector._emit_rejected = rejected
    detector._emit_absorption = absorption
    detector._record_fizzle = fizzle


def _parse_ts(raw: str) -> datetime:
    """psql renders a whole-hour offset as +00, which fromisoformat rejects."""
    s = raw.strip()
    if len(s) >= 3 and s[-3] in "+-" and s[-2:].isdigit():
        s = f"{s}:00"
    return datetime.fromisoformat(s)


def _load_trades(path: Path, instrument: str) -> list[TradeEvent]:
    rows: list[TradeEvent] = []
    with path.open(newline="", encoding="utf-8") as fh:
        for i, row in enumerate(csv.DictReader(fh)):
            side = _SIDES.get(int(row["side"]))
            if side is None:
                raise ValueError(f"{path}:{i + 2}: unmapped trades.side {row['side']!r}")
            rows.append(
                TradeEvent(
                    instrument=instrument,
                    exchange_timestamp=_parse_ts(row["ts"]),
                    price=float(row["price"]),
                    volume=int(row["volume"]),
                    side=side,
                    trade_id=f"replay:{i}",
                )
            )
    return rows


def _load_bbo(path: Path) -> list[tuple[datetime, float, float]]:
    out: list[tuple[datetime, float, float]] = []
    with path.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if not row["bid"] or not row["ask"]:
                continue
            out.append((_parse_ts(row["ts"]), float(row["bid"]), float(row["ask"])))
    return out


async def replay(
    trades: list[TradeEvent],
    quotes: list[tuple[datetime, float, float]],
    detector: AbsorptionDetector,
    book: _ReplayBook,
    drain_ms: int,
) -> list[_Resolution]:
    """Walk trades in order, advancing the quote cursor to the newest quote at
    or before each trade.

    A trade earlier than the first quote leaves the book empty, so
    _get_mid_price returns None and the candidate is skipped rather than
    anchored on a quote from its future (detector.py:315). That is the correct
    outcome and not a gap to paper over.
    """
    out: list[_Resolution] = []
    _instrument_detector(detector, out)

    cursor = 0
    for trade in trades:
        while cursor < len(quotes) and quotes[cursor][0] <= trade.exchange_timestamp:
            book.set_bbo(quotes[cursor][1], quotes[cursor][2])
            cursor += 1
        await detector.on_trade(trade)

    # Candidates still pending at the tail would otherwise be dropped, which
    # truncates the distribution systematically at one end of the window.
    if trades:
        await detector.finalize_overdue(
            trades[-1].exchange_timestamp + timedelta(milliseconds=drain_ms)
        )
    return out


def _percentiles(values: list[float]) -> dict[str, float]:
    ordered = sorted(values)
    def at(q: float) -> float:
        if not ordered:
            return float("nan")
        idx = min(int(q * len(ordered)), len(ordered) - 1)
        return ordered[idx]
    return {
        "p50": at(0.50), "p75": at(0.75), "p90": at(0.90),
        "p95": at(0.95), "p99": at(0.99), "max": ordered[-1] if ordered else float("nan"),
    }


def _report(product: str, band: float, resolutions: list[_Resolution],
            fizzle_counts: dict[str, int]) -> None:
    peaks = [r.peak_ticks for r in resolutions]
    print(f"\n=== {product.upper()}  break_band_ticks = {band:g} ===")
    print(f"resolved candidates: {len(resolutions)}")
    if not resolutions:
        print("nothing resolved; widen the window or check the extraction")
        return

    by_outcome = Counter(r.outcome for r in resolutions)
    print("\noutcome            count    share")
    for name, n in by_outcome.most_common():
        print(f"  {name:<16} {n:>6}  {n / len(resolutions):>6.1%}")

    if fizzle_counts:
        print("\nfizzle reason      count")
        for name, n in Counter(fizzle_counts).most_common():
            print(f"  {name:<16} {n:>6}")

    pct = _percentiles(peaks)
    print("\npeak displacement from anchor, ticks")
    for label, value in pct.items():
        marker = "  <-- band" if value <= band else ""
        print(f"  {label:<5} {value:>8.2f}{marker}")
    print(f"  mean  {statistics.fmean(peaks):>8.2f}")

    clears = sum(1 for p in peaks if p > band)
    print(f"\nresolved candidates whose PEAK cleared the band: "
          f"{clears}/{len(peaks)} ({clears / len(peaks):.2%})")
    if clears == 0:
        print("  every candidate peaked inside the band: this channel cannot emit "
              "a break at the current setting")

    _report_truncation(resolutions, peaks, pct["p90"])


def _report_truncation(resolutions: list[_Resolution], peaks: list[float],
                       p90_measured: float) -> None:
    """Bracket the true p90, because the band truncates its own measurement.

    A candidate popped before its deadline stops accumulating peak, so its
    recorded value is a lower bound and the measured tail is thin. The
    deadline resolutions are exact, which brackets the answer: the measured
    p90 is the floor, and the ceiling is where p90 lands if every early peak
    is assumed to sit above it. Setting the band from the floor alone reads a
    truncated tail as the real one.

    This is also why --break-band must not be used to widen the band and then
    read the resulting distribution as the unbiased one. A pending candidate
    blocks promotion at its own price (detector.py:190-193) and an emission
    sets a cooldown that suppresses new ones (:186), so changing the band
    changes which candidates exist at all. That makes a band-X run a faithful
    simulation of SHIPPING band X, and an invalid measurement of the tail at
    any other band. Counterfactual yes, calibration no.
    """
    n_early = sum(1 for r in resolutions if r.early)
    if not n_early:
        print("\nno candidate resolved early: every peak is a full-window peak")
        return

    exact = sorted(r.peak_ticks for r in resolutions if not r.early)
    idx = int(0.90 * len(peaks))
    print("\npeak truncation (an early resolution ends the observation)")
    print(f"  early / resolved  {n_early:>6}/{len(peaks)} "
          f"({n_early / len(peaks):.2%})")
    print(f"  p90 floor       {p90_measured:>8.2f}   as measured")
    if idx < len(exact):
        print(f"  p90 ceiling     {exact[idx]:>8.2f}   every early peak assumed above it")
    else:
        print("  p90 ceiling         none   over a tenth resolved early, so the "
              "top decile can be entirely truncated")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--product", required=True, choices=sorted(_PRODUCTS))
    ap.add_argument("--instrument", required=True, help="e.g. GCZ6")
    ap.add_argument("--trades", required=True, type=Path)
    ap.add_argument("--bbo", required=True, type=Path)
    ap.add_argument(
        "--break-band", type=float, default=None,
        help="override break_band_ticks to simulate a PROPOSED setting. Use "
             "this for the counterfactual (what would ship at band X) and "
             "never for calibration: see the note on _report_truncation.",
    )
    args = ap.parse_args()

    spec, template_path = _PRODUCTS[args.product]
    template = load_template(Path(template_path))
    config = load_absorption_config(template, tick_size=spec.tick_size)
    if args.break_band is not None:
        config.break_band_ticks = args.break_band

    # tick_size is an instrument fact injected from the ProductSpec and is never
    # template-fed; omitting it silently keeps GC's 0.10 (config.py:778-795),
    # which would inflate every ES/NQ displacement 2.5x. That is the direction
    # that would make DE-26 look refuted, so assert rather than trust.
    if config.tick_size != spec.tick_size:
        raise SystemExit(
            f"tick_size did not bind: config has {config.tick_size}, "
            f"{args.product.upper()} spec has {spec.tick_size}"
        )

    trades = _load_trades(args.trades, args.instrument)
    quotes = _load_bbo(args.bbo)
    print(f"{args.instrument}: {len(trades)} trades, {len(quotes)} quotes, "
          f"tick_size {config.tick_size:g}")
    if args.break_band is not None:
        print(f"  COUNTERFACTUAL: break_band_ticks overridden to "
              f"{args.break_band:g}, not the shipped setting")
    if trades:
        print(f"  trades  {trades[0].exchange_timestamp} .. "
              f"{trades[-1].exchange_timestamp}")
    if quotes:
        print(f"  quotes  {quotes[0][0]} .. {quotes[-1][0]}")
    if not trades or not quotes:
        raise SystemExit("empty input; check the extraction window and source='live'")

    book = _ReplayBook()
    detector = AbsorptionDetector(EventBus(), config=config, order_book=book)
    resolutions = asyncio.run(
        replay(trades, quotes, detector, book, config.confirmation_window_ms + 1000)
    )
    _report(args.product, config.break_band_ticks, resolutions,
            dict(detector._fizzle_counts))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
