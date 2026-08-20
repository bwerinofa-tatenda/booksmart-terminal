"""Mechanical price geometry: averaged true range and the trade plan.

Phase 3 of the mechanization sprint (D3). This module is the SOLE source of a
directional signal's ``stop_loss`` and ``targets``; the LLM regex that used to
scrape them out of micro prose is retired.

Two independent halves, both pure:

``average_true_range`` / ``atr_from_minute_bars``
    A genuine averaged true range. True range is
    ``max(high-low, |high-prev_close|, |low-prev_close|)`` — NOT ``high-low``,
    which is what the retired ``_fill_mechanical_trade_plan`` placeholder used
    (one window's travel, averaged over nothing). Minute bars are aggregated to
    15-minute buckets first, then 14 true ranges are averaged (~3.5h of
    lookback). Insufficient history returns ``None``, never a partial average.

``plan_trade_geometry``
    Chooses the stop from a strict priority ladder and derives the targets as
    R-multiples of the ACTUAL stop distance. The tier cap
    (``low_risk_cap_ticks`` for a LOW-tier signal) is PREFERRED, not enforced:
    a cap-compliant candidate wins when one exists, and when none does the plan
    is still returned with ``cap_exceeded=True`` rather than declined. It never
    widens a stop to reach the cap and never invents one tighter than the
    structure it is anchored to.

    Why preferred and not enforced — ``low_risk_cap_ticks`` (5/2/12 for
    GC/ES/NQ) is a verbatim copy of each template's
    ``bias_tracker.price_tolerance_ticks``, which is a LEVEL-PROXIMITY quantum
    ("is price at this level?", about one spread — NQ's own config comment reads
    ``[0.42% ATR = 3.1 pts]``). It is not a risk budget, and using it as one is a
    units error. Measured 2026-08-04 over the full ``booksmart_data.signals``
    history: 2 of 54 LOW signals sit inside it (GC 1/44 at a 39.4-tick mean, ES
    1/7, NQ 0/3), so enforcing it would decline ~96% of LOW — about a third of
    all emissions. The LLM path never enforced it either: ``construction.py``
    scores ``low_stop_too_wide`` as a penalty, and it only becomes an H11 FAIL
    under ``enforce_construction``, which no product runs. Enforcement waits on a
    re-calibrated LOW risk budget; until then the breach is recorded so it stays
    visible on the live path.

Purity contract, mirroring ``signals.construction``: no I/O, no DB, no clock
reads (``now_epoch`` is passed in), no config imports, no mutation of caller
inputs. The only edge is :class:`MinuteBarATR`, a thin reader over the warm
in-memory ``BarSeries`` that main.py already keeps for the returns/range
providers — it holds no state of its own.
"""

from __future__ import annotations

import logging
import math
import time
from dataclasses import dataclass
from typing import Collection, Protocol, Sequence

from .construction import ConstructionParams, _away

logger = logging.getLogger(__name__)

# ── ATR definition (Decision C, as amended) ──────────────────────────────────
# 14 true ranges over 15-minute buckets == ~3.5h of lookback. The 15 minutes
# preserves the placeholder's intent (it read the live 15m window) while
# actually averaging; 14 is the conventional ATR period. With exactly
# ``ATR_PERIOD + 1`` buckets the simple mean below equals Wilder's seed value.
ATR_PERIOD = 14
ATR_BUCKET_MINUTES = 15
# A 15-minute bucket is accepted with at least this many of its 15 minute bars.
# Measured over 3 days of live data (2026-08-04): 144 of 145 buckets per product
# carry >= 12 bars, 142 carry all 15 — so 12 keeps the near-complete buckets a
# strict 15/15 would discard without admitting a stub.
ATR_MIN_BUCKET_BARS = 12
# Stop distance when the ATR fallback is used, in ATR multiples. Deliberately
# NOT per product: the ATR is per product already, so one multiple travels
# correctly across GC/ES/NQ.
ATR_STOP_MULTIPLE = 1.5

# Minimum stop distance any candidate must clear, in ATR multiples, and per
# product for the same reason as above: the ATR already carries the product.
#
# Measured 2026-08-20 over 27 emitted signals reconstructed against T3
# (tasks/signal-stop-geometry-2026-08-20.md). 74% stopped out, at a median of 7
# minutes from emission, and ten of the twenty stop-outs went on to reach T3
# anyway - the direction was right and the stop could not survive the wait. Stop
# distance in ATR units separates the populations: median 0.42 for the losses
# against 0.75 for the wins. A floor of 0.5 sits between them, refusing ten of
# the twenty losing stops and two of the seven winning ones.
#
# Two properties make the floor safe to apply before the priority ladder. It can
# never leave a plan unproducible while an ATR exists, because it is strictly
# below ATR_STOP_MULTIPLE and so the ATR candidate always clears it. And
# refusing a candidate does not refuse the signal - the walk falls through to
# the next structural level and then to the ATR stop - so a winner whose tight
# stop is refused is widened rather than lost.
ATR_STOP_FLOOR_MULTIPLE = 0.5

# Target ladder, in R (multiples of the ACTUAL stop distance).
TARGET_R_MULTIPLES: tuple[float, ...] = (1.0, 2.0, 3.0)

# Stop-source labels, persisted on the signal payload as ``stop_source``.
STOP_SOURCE_RECIPE = "recipe"
STOP_SOURCE_STRUCTURE = "structure"
STOP_SOURCE_ATR = "atr"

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

    ``floor_ticks`` is the volatility floor every candidate had to clear, or
    ``None`` when no ATR was available and the floor failed open. It is recorded
    so a plan can be audited against the stop it did NOT take, and so the
    fail-open case is legible rather than indistinguishable from a floor that
    happened to bind on nothing.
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


def atr_from_minute_bars(
    bars: Sequence[_MinuteBar],
    *,
    now_epoch: int,
    period: int = ATR_PERIOD,
    bucket_minutes: int = ATR_BUCKET_MINUTES,
    min_bucket_bars: int = ATR_MIN_BUCKET_BARS,
) -> float | None:
    """ATR in points from raw minute bars, or ``None`` on thin/gapped history."""
    step = bucket_minutes * 60
    buckets = aggregate_minute_bars(
        bars,
        bucket_seconds=step,
        min_bucket_bars=min_bucket_bars,
        now_epoch=now_epoch,
    )
    window = _trailing_contiguous(buckets, step=step, count=period + 1)
    if not window:
        return None
    return average_true_range(window, period)


class MinuteBarATR:
    """Reads the warm in-memory minute-bar series and returns an ATR in points.

    The only impure member of this module: it reads a clock (for staleness and
    the closed-bucket boundary) and a mutable series. Everything it decides is
    delegated to the pure functions above.

    ``sources`` names the tape to compute over and is required. The series is fed
    from two of them: live frames minute by minute, and history replay upserting
    healed bars straight into it to close a tail gap. Pooling them was silent,
    because ``Bar`` carried no provenance until #153. Measured in production on
    2026-08-10, NQ's live tape held 138 bars against 195 healed ones, and the
    pooled series produced an ATR of 41.77 where the live tape alone could
    produce none — so the healed bars were not adjusting the number, they were
    the reason a number existed. ES and GC, pure live at ~330 bars, were
    identical either way.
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

    def atr_points(self, *, now_epoch: int | None = None) -> float | None:
        """ATR in points, or ``None`` when the feed is stale/thin. Never raises."""
        try:
            now = int(time.time()) if now_epoch is None else now_epoch
            latest = self._series.latest()
            if latest is None:
                return None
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
                return None
            # Staleness is measured on the tape being computed over, not on the
            # series as a whole. A heal writing a bar at ``now`` would otherwise
            # certify a live tape whose own newest bar is an hour old, and the
            # ATR would then be built from stale prices. ``bars_between``
            # returns ascending, so the last element is the newest of the tape.
            # A bar keyed ``e`` covers ``[e, e+60)``, so its freshest tick is at
            # ``e + 60``. Measuring the age from the key itself would make
            # ``staleness_s`` mean a minute less than it says, because the newest
            # bar a healthy feed holds is always the minute before this one. The
            # arithmetic is spelled out rather than imported from
            # ``feeds.bars.series``: this module reads its series through a
            # Protocol and has no other dependency on the feed package.
            if now - (bars[-1].epoch + 60) > self._staleness_s:
                return None
            return atr_from_minute_bars(
                bars,
                now_epoch=now,
                period=self._period,
                bucket_minutes=self._bucket_minutes,
                min_bucket_bars=self._min_bucket_bars,
            )
        except Exception:  # pragma: no cover — must never break the signal path
            logger.warning("geometry.atr_read_failed", exc_info=True)
            return None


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

    1. ``recipe`` — a construction-menu candidate's ``required_stop``: the fresh
       machine event's own invalidation geometry, already offset by
       ``stop_buffer_ticks``. This is the trigger-invalidation stop the LOW-tier
       doctrine names; it is the only price in ``ctx`` that represents one.
    2. ``structure`` — the nearest opposing canonical level, offset by
       ``stop_buffer_ticks`` through ``construction._away`` (the same helper and
       the same params ``_finalize_candidate`` uses).
    3. ``atr`` — ``ATR_STOP_MULTIPLE`` ATRs away from entry. Last resort only.

    Within 1 and 2 the nearest to entry comes first, so a caller walking the
    list and taking the first entry that serves the cap gets the tightest stop
    that still sits beyond real structure. ``plan_trade_geometry`` drops
    candidates under ``ATR_STOP_FLOOR_MULTIPLE`` ATRs before that walk, so
    "tightest" means tightest among stops wide enough to survive the noise.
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
    source could be placed beyond real structure at least one tick from entry
    AND clear of the volatility floor. A tier-cap breach is NOT a cause — it is
    recorded on the returned plan as ``cap_exceeded`` (module docstring for the
    measurement behind that). Neither is the floor on its own: whenever an ATR
    exists the ATR candidate clears it by construction, so the floor can only
    change WHICH stop is chosen, never whether one is.

    Selection is two-pass over the same priority ladder: the highest-priority
    candidate that serves the cap wins, and only if none does is the
    highest-priority candidate taken regardless. So whenever the cap CAN be met
    the choice is identical to enforcing it — the passes differ only where
    enforcement used to return nothing.

    The cap is still never satisfied by widening a stop, and never by tightening
    one inside the structure it is anchored to: a 5-tick GC stop invented to fit
    the cap sits inside a single minute bar's average range and would be a
    guaranteed loss, which is worse than either alternative. That hazard is no
    longer only documented — ``ATR_STOP_FLOOR_MULTIPLE`` refuses a candidate
    that arrives at the same place because structure genuinely sits that close.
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

    # The volatility floor, in ticks, or ``None`` when no ATR is available. An
    # absent ATR is a data-quality state rather than a reason to stop emitting,
    # so the floor fails open and the pre-floor behaviour stands.
    atr = _finite(atr_points)
    floor_ticks: float | None = None
    if atr is not None and atr > 0:
        floor_ticks = ATR_STOP_FLOOR_MULTIPLE * atr / params.tick

    # Ticks are measured on the ROUNDED prices — the same two values that get
    # persisted and that construction._assess_construction re-measures. A
    # sub-tick stop is unemittable (``emission._geometry_fails`` rejects
    # ``abs(entry - stop) < tick``), so it is dropped here rather than chosen.
    viable: list[tuple[str, float, float | None, float]] = []
    for source, raw_stop, reference in _stop_candidates(
        direction, entry_price, params, structural_levels, recipe_stops, atr_points
    ):
        stop = round(raw_stop, 2)
        risk_ticks = abs(entry_price - stop) / params.tick
        if risk_ticks < 1.0 - _EPS:
            continue
        if floor_ticks is not None and risk_ticks < floor_ticks - _EPS:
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
