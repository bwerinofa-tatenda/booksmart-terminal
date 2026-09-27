"""Mechanical price geometry: averaged true range and the trade plan.

Phase 3 of the mechanization sprint (D3), and the sole source of a
directional signal's ``stop_loss`` and ``targets``.

``average_true_range`` / ``atr_from_minute_bars`` aggregate minute bars
to 15-minute buckets and average ``ATR_PERIOD`` true ranges; thin history
returns ``None``, never a partial average. ``plan_trade_geometry`` walks a
strict stop ladder and derives targets as R-multiples of the ACTUAL stop
distance; its LOW tier cap is PREFERRED rather than enforced, being a
level-proximity quantum and not a risk budget (D447).

Pure, mirroring ``signals.construction``: no I/O, clock reads, config
imports or caller mutation. :class:`MinuteBarATR` is the only edge.
"""

from __future__ import annotations

import logging
import math
import time
from dataclasses import dataclass
from typing import Collection, Protocol, Sequence

from .construction import ConstructionParams, _away

logger = logging.getLogger(__name__)

# 14 true ranges over 15-minute buckets is ~3.5h of lookback, and with
# exactly ``ATR_PERIOD + 1`` buckets the simple mean below equals Wilder's
# seed value. Decision C, docs/mech-sprint-implementation-plan.md.
ATR_PERIOD = 14
ATR_BUCKET_MINUTES = 15
# A 15-minute bucket is accepted with at least this many of its 15 bars.
# Measured over 3 days of live tape (2026-08-04): 144 of 145 buckets per
# product carry >= 12, so a strict 15/15 would discard near-complete ones.
ATR_MIN_BUCKET_BARS = 12
# Stop distance when the ATR fallback is used, in ATR multiples. Deliberately
# NOT per product: the ATR is per product already, so one multiple travels
# correctly across GC/ES/NQ.
ATR_STOP_MULTIPLE = 1.5

# Minimum stop distance any candidate must clear, in ATR multiples. 0.5 sits
# between the 0.42 ATR median of stopped-out signals and the 0.75 of T3
# winners, and can never make a plan unproducible. D324.
ATR_STOP_FLOOR_MULTIPLE = 0.5

# Target ladder, in R (multiples of the ACTUAL stop distance).
TARGET_R_MULTIPLES: tuple[float, ...] = (1.0, 2.0, 3.0)

# Stop-source labels, persisted on the signal payload as ``stop_source``.
STOP_SOURCE_RECIPE = "recipe"
STOP_SOURCE_STRUCTURE = "structure"
STOP_SOURCE_ATR = "atr"
STOP_SOURCE_MIN_SIZE = "min_size"

# Why an ATR read produced no number, persisted on the attempt row as
# ``atr_reason``. A closed vocabulary with one home, so a count over the
# column keeps its meaning. D520.
ATR_NO_SERIES = "NO_SERIES"
ATR_NO_BARS = "NO_BARS"
ATR_STALE = "STALE"
ATR_THIN = "THIN"
ATR_GAP = "GAP"
ATR_DEGENERATE = "DEGENERATE"
ATR_ERROR = "ERROR"
ATR_NO_PROVIDER = "NO_PROVIDER"
ATR_UNATTRIBUTED = "UNATTRIBUTED"
ATR_REASONS: frozenset[str] = frozenset(
    {
        ATR_NO_SERIES,
        ATR_NO_BARS,
        ATR_STALE,
        ATR_THIN,
        ATR_GAP,
        ATR_DEGENERATE,
        ATR_ERROR,
        ATR_NO_PROVIDER,
        ATR_UNATTRIBUTED,
    }
)

_TIER_CAPPED = "LOW"
# Tick-count comparisons are made on values already rounded to the persisted
# precision, so this only absorbs binary-float dust, never a real tick.
_EPS = 1e-6


class _MinuteBar(Protocol):
    """The subset of ``feeds.bars.series.Bar`` this module reads."""

    epoch: int
    high: float
    low: float
    close: float


@dataclass(frozen=True)
class RangeBar:
    """One aggregated bucket. ``epoch`` is the bucket's opening edge, so the
    bucket covers ``[epoch, epoch + bucket_seconds)``."""

    epoch: int
    high: float
    low: float
    close: float


@dataclass(frozen=True)
class TradePlan:
    """A complete mechanical trade plan.

    ``cap_exceeded`` is the recorded tier-cap breach: ``True`` means no candidate
    could serve the tier's cap and the plan carries the highest-priority stop
    instead. It is a flag, not a refusal — see the module docstring for why.
    ``cap_ticks`` is the cap that was applied, or ``None`` for an uncapped tier.

    ``floor_ticks`` is the floor every candidate had to clear: the larger of
    ``ATR_STOP_FLOOR_MULTIPLE`` ATRs and ``min_t1_ticks``, so it is set even
    when no ATR was available. ``None`` is the dataclass default only (D603).
    It is recorded so a plan can be audited against the stop it did NOT take.
    """

    stop_loss: float
    targets: tuple[float, ...]
    stop_source: str
    stop_reference: float | None
    risk_ticks: float
    atr_points: float | None
    cap_ticks: int | None = None
    cap_exceeded: bool = False
    floor_ticks: float | None = None


# ── averaged true range ──────────────────────────────────────────────────────


@dataclass(frozen=True, slots=True)
class ATRReading:
    """An ATR in points, or ``None`` with the reason it is absent.

    Invariant, pinned by a test rather than by a ``__post_init__`` raise:
    ``points is None`` if and only if ``reason is not None``. A raise here
    would be swallowed by the edge below into ``ATR_ERROR`` and hide itself.
    """

    points: float | None
    reason: str | None


def aggregate_minute_bars(
    bars: Sequence[_MinuteBar],
    *,
    bucket_seconds: int,
    min_bucket_bars: int,
    now_epoch: int,
) -> list[RangeBar]:
    """Fold minute bars into closed ``bucket_seconds`` buckets.

    A minute bar keyed ``e`` covers ``[e, e+60)``, so it belongs to the bucket
    whose start label is ``floor(e / bucket_seconds) * bucket_seconds``, and the
    returned bucket carries that same start label. Only buckets that are CLOSED
    (their whole span has elapsed, ``start + bucket_seconds <= now_epoch``) and
    carry at least ``min_bucket_bars`` minute bars are returned — an in-progress
    bucket would understate its own range and drag the average down. Ascending
    by bucket label.
    """
    if bucket_seconds <= 0:
        return []
    grouped: dict[int, list[_MinuteBar]] = {}
    for bar in bars:
        epoch = getattr(bar, "epoch", None)
        if not isinstance(epoch, int):
            continue
        start = math.floor(epoch / bucket_seconds) * bucket_seconds
        if start + bucket_seconds > now_epoch:
            continue
        grouped.setdefault(start, []).append(bar)

    out: list[RangeBar] = []
    for start in sorted(grouped):
        members = grouped[start]
        if len(members) < min_bucket_bars:
            continue
        members.sort(key=lambda b: b.epoch)
        out.append(
            RangeBar(
                epoch=start,
                high=max(float(b.high) for b in members),
                low=min(float(b.low) for b in members),
                close=float(members[-1].close),
            )
        )
    return out


def _trailing_contiguous(bars: Sequence[RangeBar], *, step: int, count: int) -> list[RangeBar]:
    """The newest ``count`` buckets, only if they are contiguous at ``step``.

    A session gap (the daily break, a weekend) puts an overnight jump into the
    true range of the first bucket after it and inflates the average for the
    next 14 buckets. Rather than smuggle that into a stop distance, the run must
    be unbroken; a gap yields fewer than ``count`` bars and the caller returns
    ``None``.
    """
    if count <= 0 or len(bars) < count:
        return []
    window = list(bars[-count:])
    for prev, cur in zip(window, window[1:], strict=False):
        if cur.epoch - prev.epoch != step:
            return []
    return window


def average_true_range(bars: Sequence[RangeBar], period: int) -> float | None:
    """Mean true range over the last ``period`` bars, or ``None``.

    True range is ``max(high-low, |high-prev_close|, |low-prev_close|)``. The
    first bar supplies only ``prev_close``, so ``period + 1`` bars are required;
    fewer returns ``None`` rather than a partial average.
    """
    if period <= 0 or len(bars) < period + 1:
        return None
    window = list(bars[-(period + 1) :])
    total = 0.0
    for prev, cur in zip(window, window[1:], strict=False):
        prev_close = float(prev.close)
        true_range = max(
            float(cur.high) - float(cur.low),
            abs(float(cur.high) - prev_close),
            abs(float(cur.low) - prev_close),
        )
        total += true_range
    atr = total / period
    if not math.isfinite(atr) or atr <= 0:
        return None
    return atr


def atr_reading_from_minute_bars(
    bars: Sequence[_MinuteBar],
    *,
    now_epoch: int,
    period: int = ATR_PERIOD,
    bucket_minutes: int = ATR_BUCKET_MINUTES,
    min_bucket_bars: int = ATR_MIN_BUCKET_BARS,
) -> ATRReading:
    """ATR in points from raw minute bars, with the reason when there is none.

    A window that will not form is ``ATR_THIN`` when the buckets are too few and
    ``ATR_GAP`` when there are enough of them but the newest run is broken.
    """
    step = bucket_minutes * 60
    buckets = aggregate_minute_bars(
        bars,
        bucket_seconds=step,
        min_bucket_bars=min_bucket_bars,
        now_epoch=now_epoch,
    )
    window = _trailing_contiguous(buckets, step=step, count=period + 1)
    if not window:
        return ATRReading(None, ATR_GAP if len(buckets) >= period + 1 else ATR_THIN)
    atr = average_true_range(window, period)
    return ATRReading(atr, None) if atr is not None else ATRReading(None, ATR_DEGENERATE)


def atr_from_minute_bars(
    bars: Sequence[_MinuteBar],
    *,
    now_epoch: int,
    period: int = ATR_PERIOD,
    bucket_minutes: int = ATR_BUCKET_MINUTES,
    min_bucket_bars: int = ATR_MIN_BUCKET_BARS,
) -> float | None:
    """ATR in points from raw minute bars, or ``None`` on thin/gapped history."""
    return atr_reading_from_minute_bars(
        bars,
        now_epoch=now_epoch,
        period=period,
        bucket_minutes=bucket_minutes,
        min_bucket_bars=min_bucket_bars,
    ).points


class MinuteBarATR:
    """Reads the warm in-memory minute-bar series and returns an ATR in points.

    The only impure member of this module: it reads a clock (for staleness and
    the closed-bucket boundary) and a mutable series. Everything it decides is
    delegated to the pure functions above.

    ``sources`` names the tape to compute over and is required. The series
    pools live frames with healed history-replay bars, silently until ``Bar``
    gained provenance in #153. Measured 2026-08-10: NQ's pooled series gave an
    ATR of 41.77 where its live tape alone could give none, so the healed bars
    were the reason a number existed rather than an adjustment to one. ES and
    GC, pure live at ~330 bars, were identical either way.
    """

    def __init__(
        self,
        series,
        *,
        sources: Collection[str],
        period: int = ATR_PERIOD,
        bucket_minutes: int = ATR_BUCKET_MINUTES,
        min_bucket_bars: int = ATR_MIN_BUCKET_BARS,
        staleness_s: float = 180.0,
    ) -> None:
        if not sources:
            raise ValueError(
                "sources must name at least one tape; an empty ask returns None "
                "forever, which is indistinguishable from a thin feed"
            )
        self._series = series
        self._sources = frozenset(sources)
        self._period = period
        self._bucket_minutes = bucket_minutes
        self._min_bucket_bars = min_bucket_bars
        self._staleness_s = staleness_s

    def atr_reading(self, *, now_epoch: int | None = None) -> ATRReading:
        """ATR in points, or ``None`` with why it is absent. Never raises."""
        try:
            now = int(time.time()) if now_epoch is None else now_epoch
            latest = self._series.latest()
            if latest is None:
                return ATRReading(None, ATR_NO_SERIES)
            step = self._bucket_minutes * 60
            # Two extra buckets of slack so the oldest needed bucket is whole
            # even when the window boundary lands mid-bucket.
            span = (self._period + 3) * step
            bars = [
                bar
                for bar in self._series.bars_between(now - span, latest.epoch)
                if bar.source in self._sources
            ]
            if not bars:
                return ATRReading(None, ATR_NO_BARS)
            # Staleness is measured on the tape being computed over, not on
            # the series as a whole, so a heal writing at ``now`` cannot
            # certify a stale live tape. A bar keyed ``e`` covers ``[e, e+60)``.
            if now - (bars[-1].epoch + 60) > self._staleness_s:
                return ATRReading(None, ATR_STALE)
            return atr_reading_from_minute_bars(
                bars,
                now_epoch=now,
                period=self._period,
                bucket_minutes=self._bucket_minutes,
                min_bucket_bars=self._min_bucket_bars,
            )
        except Exception:  # pragma: no cover — must never break the signal path
            logger.warning("geometry.atr_read_failed", exc_info=True)
            return ATRReading(None, ATR_ERROR)

    def atr_points(self, *, now_epoch: int | None = None) -> float | None:
        """ATR in points, or ``None`` when the feed is stale/thin. Never raises."""
        return self.atr_reading(now_epoch=now_epoch).points


# ── trade plan ───────────────────────────────────────────────────────────────


def tier_cap_ticks(tier: str | None, params: ConstructionParams) -> int | None:
    """The risk cap in ticks for ``tier``, or ``None`` when the tier is uncapped.

    Only the LOW tier is capped (``LOCKED_PRODUCT_PARAMS.low_risk_cap_ticks``);
    MEDIUM/HIGH carry no locked cap. An absent/blank tier is treated as LOW,
    matching the parser default every other consumer reads.
    """
    label = str(tier or _TIER_CAPPED).upper()
    return params.low_risk_cap_ticks if label == _TIER_CAPPED else None


def _beyond(direction: str, price: float, entry: float) -> bool:
    """True when ``price`` sits on the losing side of ``entry``."""
    return price < entry if direction == "LONG" else price > entry


def _finite(value) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    number = float(value)
    return number if math.isfinite(number) else None


def _stop_candidates(
    direction: str,
    entry: float,
    params: ConstructionParams,
    structural_levels: Sequence[float],
    recipe_stops: Sequence[float],
    atr_points: float | None,
) -> list[tuple[str, float, float | None]]:
    """``(source, stop, reference)`` triples in strict priority order.

    1. ``recipe`` — a construction-menu candidate's ``required_stop``, already
       offset by ``stop_buffer_ticks``. The only trigger-invalidation stop in
       ``ctx``, which is what the LOW-tier doctrine names.
    2. ``structure`` — the nearest opposing canonical level, offset through
       ``construction._away`` with the params ``_finalize_candidate`` uses.
    3. ``atr`` — ``ATR_STOP_MULTIPLE`` ATRs from entry.
    4. ``min_size`` — ``min_t1_ticks`` from entry. Last resort only (D603).

    Within 1 and 2 the nearest to entry comes first, so a caller taking the
    first entry that serves the cap gets the tightest stop still beyond real
    structure. ``plan_trade_geometry`` drops candidates under its floor before
    that walk.
    """
    out: list[tuple[str, float, float | None]] = []

    recipe: list[tuple[float, float]] = []
    for raw in recipe_stops:
        stop = _finite(raw)
        if stop is None or not _beyond(direction, stop, entry):
            continue
        recipe.append((abs(entry - stop), stop))
    recipe.sort()
    out.extend((STOP_SOURCE_RECIPE, stop, None) for _, stop in recipe)

    structural: list[tuple[float, float, float]] = []
    for raw in structural_levels:
        level = _finite(raw)
        if level is None or not _beyond(direction, level, entry):
            continue
        stop = _away(direction, level, params.stop_buffer_ticks, params.tick)
        if not _beyond(direction, stop, entry):
            continue
        structural.append((abs(entry - stop), stop, level))
    structural.sort()
    out.extend((STOP_SOURCE_STRUCTURE, stop, level) for _, stop, level in structural)

    atr = _finite(atr_points)
    if atr is not None and atr > 0 and params.tick > 0:
        stop = _away(direction, entry, ATR_STOP_MULTIPLE * atr / params.tick, params.tick)
        if _beyond(direction, stop, entry):
            out.append((STOP_SOURCE_ATR, stop, None))

    # Only beside a candidate at least a tick from entry: this widens a plan
    # to a tradeable size, it never manufactures one out of nothing (D603).
    if params.min_t1_ticks > 0 and params.tick > 0 and any(
        abs(entry - round(placed, 2)) / params.tick >= 1.0 - _EPS for _, placed, _ in out
    ):
        stop = _away(direction, entry, float(params.min_t1_ticks), params.tick)
        if _beyond(direction, stop, entry):
            out.append((STOP_SOURCE_MIN_SIZE, stop, None))

    return out


def _target_prices(direction: str, entry: float, risk: float, params: ConstructionParams) -> tuple[float, ...]:
    """R-multiples of the ACTUAL stop distance, floored at ``min_t1_ticks``.

    T1 must clear the product's minimum-T1 distance (§1.10) even when 1R is
    shorter than it; the later targets are then pushed out by at least 1R each
    so the ladder stays strictly monotone in the trade direction, which is what
    ``emission._geometry_fails`` requires.
    """
    floor = params.min_t1_ticks * params.tick
    distances: list[float] = []
    for multiple in TARGET_R_MULTIPLES:
        distance = multiple * risk
        if not distances:
            distance = max(distance, floor)
        else:
            distance = max(distance, distances[-1] + risk)
        distances.append(distance)
    sign = 1.0 if direction == "LONG" else -1.0
    return tuple(round(entry + sign * distance, 2) for distance in distances)


def plan_trade_geometry(
    *,
    direction: str,
    entry: float,
    tier: str | None,
    params: ConstructionParams,
    structural_levels: Sequence[float] = (),
    recipe_stops: Sequence[float] = (),
    atr_points: float | None = None,
) -> TradePlan | None:
    """The mechanical plan for one directional signal, or ``None``.

    ``None`` means **no directional signal**, and it has one cause: no stop
    source could be placed beyond real structure at least one tick from entry.
    A tier-cap breach is not a cause, and neither is the floor: the ATR or the
    minimum-size candidate sits at or past whichever half of it is larger, so
    the floor changes WHICH stop is chosen and never whether one is (D603).

    Selection is two-pass over the same ladder, the highest-priority
    candidate that serves the cap winning and the highest-priority candidate
    otherwise, so wherever the cap CAN be met the choice is identical to
    enforcing it. The cap is never satisfied by widening a stop or by
    tightening one inside the structure it is anchored to. D447.
    """
    if direction not in ("LONG", "SHORT"):
        return None
    entry_price = _finite(entry)
    if entry_price is None or entry_price <= 0:
        return None
    if params is None or not params.tick or params.tick <= 0:
        return None

    entry_price = round(entry_price, 2)
    cap = tier_cap_ticks(tier, params)

    # The floor never fails open: its minimum-size half needs no market data,
    # so an absent ATR costs the noise half only (D603).
    atr = _finite(atr_points)
    floor_ticks = float(params.min_t1_ticks)
    if atr is not None and atr > 0:
        floor_ticks = max(floor_ticks, ATR_STOP_FLOOR_MULTIPLE * atr / params.tick)

    # Ticks are measured on the ROUNDED prices, the two values that get
    # persisted and that ``construction._assess_construction`` re-measures. A
    # sub-tick stop is unemittable, so it is dropped here rather than chosen.
    viable: list[tuple[str, float, float | None, float]] = []
    for source, raw_stop, reference in _stop_candidates(
        direction, entry_price, params, structural_levels, recipe_stops, atr_points
    ):
        stop = round(raw_stop, 2)
        risk_ticks = abs(entry_price - stop) / params.tick
        if risk_ticks < 1.0 - _EPS:
            continue
        if risk_ticks < floor_ticks - _EPS:
            continue
        viable.append((source, stop, reference, risk_ticks))

    if not viable:
        return None

    chosen = None
    if cap is not None:
        chosen = next(
            (item for item in viable if item[3] <= cap + _EPS),
            None,
        )
    if chosen is None:
        chosen = viable[0]

    source, stop, reference, risk_ticks = chosen
    cap_exceeded = cap is not None and risk_ticks > cap + _EPS
    return TradePlan(
        stop_loss=stop,
        targets=_target_prices(direction, entry_price, abs(entry_price - stop), params),
        stop_source=source,
        stop_reference=reference,
        risk_ticks=risk_ticks,
        atr_points=atr,
        cap_ticks=cap,
        cap_exceeded=cap_exceeded,
        floor_ticks=floor_ticks,
    )
