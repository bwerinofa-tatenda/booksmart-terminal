"""Absorption and sweep detection algorithm (candidate-lifecycle model).

A burst of aggressive volume at a price level opens a PENDING candidate when it
crosses the trigger floor. The candidate anchors the mid-price and the passive
resting volume, then is held open for ``confirmation_window_ms``. It resolves by
outcome rather than emitting instantly:

- HELD      — one-sided flow RETURNED to within ``hold_band_ticks`` of the anchor by
              the deadline with the level refilling; emitted as an AbsorptionEvent on
              finalise. Transient excursions within (``hold_band_ticks``,
              ``break_band_ticks``] are tolerated and exposed via
              ``peak_displacement_ticks``.
- BROKEN     — price displaced beyond ``break_band_ticks`` (IMPACT sweep) or one-sided
              flow overwhelmed the level (RATIO sweep); emitted as a SweepEvent
              immediately (single large prints stay timely).
- REJECTED   — one-sided flow displaced the mid ADVERSELY beyond ``break_band_ticks``
              (the level pushed price back against the aggressor); emitted as an
              AbsorptionEvent with outcome="REJECTED".
- (fizzle)   — balanced or sub-band bursts emit nothing and re-arm.

The trigger floor is the unified manual/adaptive formula:
``effective_trigger = max(trigger_volume, mean + sd_multiplier * std)`` once the
volume history is warm (>= ``volume_history_warm`` bursts), else ``trigger_volume``.
A cooldown is applied only on EMISSION, never on a fizzle.
"""

from __future__ import annotations

import logging
from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import TYPE_CHECKING

import numpy as np

from ...core.active_instrument import contract_symbol
from ...core.event_bus import EventBus
from ...core.types import AbsorptionEvent, Side, SweepEvent, TradeEvent, classify_horizon
from .config import AbsorptionConfig

if TYPE_CHECKING:
    from ...feeds.rithmic.order_book import OrderBook

logger = logging.getLogger(__name__)

# Fraction of the manual trigger below which a retired pre-candidate
# accumulation is too small to say anything about burst size.
_ACCUMULATOR_HISTORY_MIN_FRACTION = 0.10


@dataclass
class _PriceLevelAccumulator:
    """Pre-candidate volume accumulation at a single price level."""

    price: float
    first_trade_time: datetime | None = None
    last_trade_time: datetime | None = None
    buy_volume: int = 0
    sell_volume: int = 0
    trade_count: int = 0

    @property
    def total_volume(self) -> int:
        return self.buy_volume + self.sell_volume

    @property
    def dominant_side(self) -> Side:
        return Side.BUY if self.buy_volume >= self.sell_volume else Side.SELL


@dataclass
class _Candidate:
    """A PENDING absorption candidate held open until its deadline."""

    instrument: str
    price: float
    first_trade_time: datetime
    last_trade_time: datetime
    promoted_at: datetime
    deadline: datetime
    anchor_mid: float | None
    anchor_bid_volume: int | None
    anchor_ask_volume: int | None
    buy_volume: int
    sell_volume: int
    trade_count: int
    threshold_used: int
    peak_displacement_ticks: float = 0.0

    def anchor_volume(self, side: Side) -> int | None:
        return self.anchor_bid_volume if side == Side.BUY else self.anchor_ask_volume

    @property
    def total_volume(self) -> int:
        return self.buy_volume + self.sell_volume

    @property
    def dominant_side(self) -> Side:
        return Side.BUY if self.buy_volume >= self.sell_volume else Side.SELL

    def window_ms(self) -> int:
        return int((self.last_trade_time - self.first_trade_time).total_seconds() * 1000)


class AbsorptionDetector:
    """Detects absorption and sweep events from trade stream."""

    def __init__(self, event_bus: EventBus, config: AbsorptionConfig | None = None,
                 order_book: "OrderBook | None" = None) -> None:
        self.event_bus = event_bus
        self.config = config or AbsorptionConfig()
        self._order_book = order_book

        self._accumulators: dict[float, _PriceLevelAccumulator] = defaultdict(
            lambda: _PriceLevelAccumulator(price=0.0)
        )
        self._candidates: dict[float, _Candidate] = {}

        self._volume_history: deque[float] = deque(maxlen=600)
        self._last_cleanup_ts: datetime | None = None

        self._cooldowns: dict[float, datetime] = {}

        self._recent_events: deque[AbsorptionEvent] = deque(maxlen=100)
        self._recent_sweeps: deque[SweepEvent] = deque(maxlen=100)

        self._fizzle_counts: dict[str, int] = defaultdict(int)

        # Per-level base rate, keyed by the same rounded price as _candidates.
        # Distinct from _fizzle_counts, which is keyed by reason and pooled over
        # the whole book, so it cannot answer a question about one level.
        #
        # Counts only what is otherwise INVISIBLE: one-sided bursts that died at
        # the level without emitting anything. Sweeps and rejections are already
        # events the reader sees, so counting them here would double them up. A
        # balanced burst was never an absorption attempt and a burst that lost
        # the BBO is our own blindness, so neither belongs in the denominator.
        # Read with .get so an emission never creates an entry for a quiet level.
        self._level_fizzles: dict[float, int] = defaultdict(int)

    def _get_mid_price(self) -> float | None:
        if self._order_book is None:
            return None
        bbo = self._order_book.get_bbo()
        if bbo is None or bbo.bid <= 0 or bbo.ask <= 0:
            return None
        return (bbo.bid + bbo.ask) / 2.0

    def _get_level_volume(self, price: float, side: Side) -> int | None:
        if self._order_book is None:
            return None
        return self._order_book.get_level_volume(price, side.value)

    def _effective_trigger(self) -> float:
        if len(self._volume_history) >= self.config.volume_history_warm:
            arr = np.array(self._volume_history)
            mean = float(np.mean(arr))
            std = float(np.std(arr))
            return max(self.config.trigger_volume, mean + self.config.sd_multiplier * std)
        return float(self.config.trigger_volume)

    async def on_trade(self, trade: TradeEvent) -> AbsorptionEvent | SweepEvent | None:
        """Process a trade and check for absorption or sweep."""
        ts = trade.exchange_timestamp
        price = self._round_price(trade.price)

        # Read the mid once per trade; reuse it for the deadline scan, the
        # all-candidates IMPACT check (prints that walk AWAY from a level still
        # break it) and the same-price RATIO check.
        current_mid = self._get_mid_price()

        # Deadline scan runs on every trade (any price) before per-level work.
        finalize_event = await self._scan_deadlines(ts)

        # Per-level accumulation/promotion, then unified early-exit checks
        # across every pending candidate.
        #
        # The cooldown suppresses NEW candidates near a level that just emitted;
        # it must not starve one that is already open. A mixed break leaves its
        # candidate pending precisely so that flow turning one-sided later can
        # still resolve it (see _scan_impact), and the band lands on the
        # neighbours of every emission, so gating accumulation on it withdrew
        # that promise for exactly those levels: the candidate stopped taking
        # volume, stopped retrying its anchor, and could only fizzle.
        cooling = price in self._cooldowns and ts < self._cooldowns[price]
        if price in self._cooldowns and not cooling:
            del self._cooldowns[price]

        if price in self._candidates:
            self._accumulate_candidate(self._candidates[price], trade, current_mid)
        elif not cooling:
            self._promote_if_triggered(trade, price, ts, current_mid)

        # IMPACT/REJECTED first (across all candidates), then RATIO on the price.
        event: AbsorptionEvent | SweepEvent | None = await self._scan_impact(current_mid, ts)
        if event is None and not cooling and price in self._candidates:
            event = await self._check_ratio_exit(
                self._candidates[price], trade.instrument, current_mid, ts
            )

        self._maybe_cleanup(ts)
        return event or finalize_event

    def _maybe_cleanup(self, ts: datetime) -> None:
        if self._last_cleanup_ts is None or (ts - self._last_cleanup_ts).total_seconds() > 5:
            self._cleanup(ts)
            self._last_cleanup_ts = ts

    def _promote_if_triggered(
        self, trade: TradeEvent, price: float, ts: datetime, current_mid: float | None
    ) -> None:
        acc = self._accumulators[price]
        # Age cap: a slow drip cannot accumulate toward the trigger indefinitely.
        # An over-aged pre-candidate window is retired to the volume history and
        # restarted from the current trade.
        if (
            acc.first_trade_time is not None
            and (ts - acc.first_trade_time).total_seconds() * 1000
            > self.config.accumulation_max_age_ms
        ):
            self._record_accumulator_volume(acc.total_volume)
            acc = _PriceLevelAccumulator(price=price)
            self._accumulators[price] = acc
        acc.price = price
        if acc.first_trade_time is None:
            acc.first_trade_time = ts
        acc.last_trade_time = max(acc.last_trade_time, ts) if acc.last_trade_time else ts

        if trade.side == Side.BUY:
            acc.buy_volume += trade.volume
        else:
            acc.sell_volume += trade.volume
        acc.trade_count += 1

        if acc.total_volume < self._effective_trigger():
            return

        # Crossed the trigger floor: promote to a PENDING candidate. Capture both
        # resting sides so the refill ratio can be computed against whichever side
        # ends up absorbing (dominance may flip after open).
        threshold_used = int(self._effective_trigger())
        candidate = _Candidate(
            instrument=trade.instrument,
            price=price,
            first_trade_time=acc.first_trade_time,
            last_trade_time=acc.last_trade_time,
            promoted_at=ts,
            deadline=ts + timedelta(milliseconds=self.config.confirmation_window_ms),
            anchor_mid=current_mid,
            anchor_bid_volume=self._get_level_volume(price, Side.BUY),
            anchor_ask_volume=self._get_level_volume(price, Side.SELL),
            buy_volume=acc.buy_volume,
            sell_volume=acc.sell_volume,
            trade_count=acc.trade_count,
            threshold_used=threshold_used,
        )
        self._candidates[price] = candidate
        del self._accumulators[price]

    def _accumulate_candidate(
        self, candidate: _Candidate, trade: TradeEvent, current_mid: float | None
    ) -> None:
        candidate.last_trade_time = max(candidate.last_trade_time, trade.exchange_timestamp)
        if trade.side == Side.BUY:
            candidate.buy_volume += trade.volume
        else:
            candidate.sell_volume += trade.volume
        candidate.trade_count += 1
        self._retry_anchor(candidate, current_mid)

    def _retry_anchor(self, candidate: _Candidate, current_mid: float | None) -> None:
        """Capture anchor mid/level volumes that were unavailable at open.

        A level volume of 0 counts as unavailable, not as a measured empty
        level. ``OrderBook.get_level_volume`` returns 0 for a level it cannot
        see, and the aggressive burst that opened the candidate has usually
        just consumed the absorbing side, so the read at promotion is 0 far
        more often than the level is truly empty. Testing ``is None`` here made
        the retry unreachable whenever a book was attached, which left
        refill_ratio NULL on most emissions; NULL passes the HELD gate by
        default, so the refill half of HELD went unverified.
        """
        if candidate.anchor_mid is None and current_mid is not None:
            candidate.anchor_mid = current_mid
        if not candidate.anchor_bid_volume:
            candidate.anchor_bid_volume = self._get_level_volume(candidate.price, Side.BUY)
        if not candidate.anchor_ask_volume:
            candidate.anchor_ask_volume = self._get_level_volume(candidate.price, Side.SELL)

    @staticmethod
    def _aggressor_sign(candidate: _Candidate) -> int:
        """+1 when the dominant aggressor is BUY, -1 when SELL.

        ``directional = disp_ticks * aggressor_sign`` is the displacement signed
        in the aggressor's favour: positive = price moved WITH the aggressor.
        """
        return 1 if candidate.dominant_side == Side.BUY else -1

    async def _scan_impact(
        self, current_mid: float | None, ts: datetime
    ) -> AbsorptionEvent | SweepEvent | None:
        """IMPACT/REJECTED check across ALL pending candidates (any trade price).

        Updates each candidate's peak displacement. A favourable break (mid moved
        WITH the aggressor) emits an IMPACT sweep; an adverse break by one-sided
        flow (the level pushed price back against the aggressor) emits a REJECTED
        absorption; an adverse break by mixed flow stays a legacy IMPACT sweep.
        """
        if current_mid is None:
            return None
        last_event: AbsorptionEvent | SweepEvent | None = None
        for price in list(self._candidates.keys()):
            candidate = self._candidates.get(price)
            if candidate is None or candidate.anchor_mid is None:
                continue
            disp_ticks = (current_mid - candidate.anchor_mid) / self.config.tick_size
            candidate.peak_displacement_ticks = max(
                candidate.peak_displacement_ticks, abs(disp_ticks)
            )
            if abs(disp_ticks) > self.config.break_band_ticks:
                # Both outcomes below are claims about ONE-SIDED flow: a sweep is
                # flow overwhelming a level, a rejection is a level pushing that
                # flow back. Balanced two-way volume that drifts past the band is
                # neither, so it emits nothing and stays pending; if the flow
                # later turns one-sided the candidate can still resolve, and if
                # it does not the deadline records a "mixed-break" fizzle.
                if not self._is_one_sided(candidate):
                    continue
                directional = disp_ticks * self._aggressor_sign(candidate)
                window_s = max((ts - candidate.first_trade_time).total_seconds(), 0.0)
                if directional > self.config.break_band_ticks:
                    last_event = await self._emit_sweep(
                        candidate, candidate.instrument, ts, "IMPACT",
                        displacement_ticks=disp_ticks,
                        confirmation_window_s=window_s,
                    )
                else:  # adverse break, one-sided -> level rejected the flow
                    last_event = await self._emit_rejected(
                        candidate, ts, disp_ticks=disp_ticks
                    )
        return last_event

    def _is_one_sided(self, candidate: _Candidate) -> bool:
        """Aggressor share over the candidate's WHOLE LIFE, not the break window.

        Stated because the choice is not neutral and both directions are real
        (O14). A candidate that churned 30/30, broke, then took 200 one-sided
        lots and broke again reports 0.77, which is neither the churn that
        opened it (0.0) nor the flow that broke it (1.0). And a clean 100%
        one-sided burst that later takes equal opposite flow at the same level
        emits nothing, so late flow retroactively erases an earlier genuine
        sweep.

        This matches the published ``volume_delta_ratio``, which is
        life-cumulative too, so the label and the statistic a consumer reads
        agree. Whether a windowed share (volume since the last band crossing)
        answers "was this break one-sided" better is DE-30, and it is a
        measurement rather than a rewrite.
        """
        return candidate.total_volume > 0 and (
            max(candidate.buy_volume, candidate.sell_volume)
            / float(candidate.total_volume)
            >= self.config.min_one_sided_ratio
        )

    async def _check_ratio_exit(
        self, candidate: _Candidate, instrument: str,
        current_mid: float | None, ts: datetime,
    ) -> SweepEvent | None:
        """RATIO sweep: one-sided flow overwhelmed the level AND price moved WITH it.

        A pinned one-sided accumulation that does NOT displace the mid beyond the
        break band IN THE AGGRESSOR'S FAVOUR is NOT a sweep — it stays PENDING
        toward a HELD absorption. Adverse displacement never produces a RATIO
        sweep (an adverse break is handled as REJECTED/IMPACT in the scans).

        The threshold is the BREAK band, the same evidence IMPACT demands. It
        was the hold band until 2026-08-25, which coupled it to a statistic
        describing where held absorptions settle rather than what counts as a
        break: the Phase 3 recalibration then moved it as a side effect and left
        GC emitting a sweep at 7 ticks while IMPACT needed 41. Completion
        criterion 2 requires every sweep to displace past the break band.

        Note the consequence, which is deliberate and is why this path now
        appears silent: _scan_impact runs across every candidate before this
        check, and sweep_ratio_threshold of 0.70 implies a dominant share above
        0.85, well past the 0.60 one-sidedness gate. Any input that satisfies
        this method has therefore already satisfied IMPACT. Whether to keep the
        path is DE-29's to answer on measured counts.
        """
        disp_ticks = None
        if candidate.anchor_mid is not None and current_mid is not None:
            disp_ticks = (current_mid - candidate.anchor_mid) / self.config.tick_size

        volume_delta_ratio = self._volume_delta_ratio(candidate)
        directional = (
            disp_ticks * self._aggressor_sign(candidate) if disp_ticks is not None else None
        )
        if (
            candidate.total_volume >= self.config.sweep_min_volume
            and volume_delta_ratio > self.config.sweep_ratio_threshold
            and directional is not None
            and directional > self.config.break_band_ticks
        ):
            return await self._emit_sweep(
                candidate, instrument, ts, "RATIO",
                displacement_ticks=disp_ticks,
                confirmation_window_s=max(
                    (ts - candidate.first_trade_time).total_seconds(), 0.0
                ),
            )

        return None

    async def _scan_deadlines(self, ts: datetime) -> AbsorptionEvent | SweepEvent | None:
        """Finalise every candidate whose deadline has passed."""
        due = [p for p, c in self._candidates.items() if ts >= c.deadline]
        last_event: AbsorptionEvent | SweepEvent | None = None
        for price in due:
            candidate = self._candidates.pop(price)
            event = await self._finalize(candidate, ts)
            if event is not None:
                last_event = event
        return last_event

    async def finalize_overdue(self, now: datetime) -> None:
        """Finalise candidates whose deadline has passed without any new trade.

        Driven by a periodic loop so a quiet tape cannot strand a pending
        candidate indefinitely (BBO keeps updating during lulls, so the
        finalise-time mid is live).
        """
        await self._scan_deadlines(now)

    async def _finalize(
        self, candidate: _Candidate, ts: datetime
    ) -> AbsorptionEvent | SweepEvent | None:
        total = candidate.total_volume
        if total <= 0:
            # Degenerate, and it never reaches the safety net below, so this
            # append cannot be the double count O9 is about.
            self._volume_history.append(float(total))
            return None

        one_sided = self._is_one_sided(candidate)
        aggressor = candidate.dominant_side
        absorbing = Side.SELL if aggressor == Side.BUY else Side.BUY

        end_mid = self._get_mid_price()
        final_disp = None
        if candidate.anchor_mid is not None and end_mid is not None:
            final_disp = (end_mid - candidate.anchor_mid) / self.config.tick_size

        # Safety net (mirrors _scan_impact): a clean break that arrived only via a
        # quiet drift (no trade ever re-crossed the break band) still resolves by
        # direction — favourable -> IMPACT sweep, adverse -> REJECTED. A mixed
        # break falls through to the fizzle path, same as in _scan_impact.
        if (
            final_disp is not None
            and abs(final_disp) > self.config.break_band_ticks
            and one_sided
        ):
            directional = final_disp * self._aggressor_sign(candidate)
            window_s = max((ts - candidate.first_trade_time).total_seconds(), 0.0)
            if directional > self.config.break_band_ticks:
                return await self._emit_sweep(
                    candidate, candidate.instrument, ts, "IMPACT",
                    displacement_ticks=final_disp,
                    confirmation_window_s=window_s,
                )
            return await self._emit_rejected(candidate, ts, disp_ticks=final_disp)

        # Past the safety net, so this candidate resolves inside _finalize as
        # HELD or as a fizzle and no emit path will append for it. Above this
        # line the two safety-net returns record their own totals; appending
        # before them counted those candidates twice (O9).
        self._volume_history.append(float(total))

        # Refill against the FINAL absorbing side's own anchor (dominance may have
        # flipped after open, so the opening passive side can differ).
        refill_ratio = None
        anchor_vol = candidate.anchor_volume(absorbing)
        end_level_volume = self._get_level_volume(candidate.price, absorbing)
        if anchor_vol is not None and anchor_vol > 0 and end_level_volume is not None:
            refill_ratio = min(end_level_volume / float(anchor_vol), 9999.0)

        held = (
            one_sided
            and final_disp is not None
            and abs(final_disp) <= self.config.hold_band_ticks
            and candidate.peak_displacement_ticks <= self.config.break_band_ticks
            and (refill_ratio is None or refill_ratio >= 0.5)
        )
        if not held:
            self._record_fizzle(candidate, final_disp, one_sided, refill_ratio)
            return None  # fizzle — no cooldown, the level may re-arm

        window = candidate.window_ms()
        window_s = window / 1000.0
        event = AbsorptionEvent(
            instrument=candidate.instrument,
            timestamp=ts,
            price_level=candidate.price,
            volume=total,
            side=aggressor,
            time_window_ms=window,
            aggressor_trades=candidate.trade_count,
            first_trade_time=candidate.first_trade_time,
            last_trade_time=candidate.last_trade_time,
            detection_method="ABSORPTION",
            threshold_used=candidate.threshold_used,
            price_impact=abs(final_disp) * self.config.tick_size,
            signal_horizon=classify_horizon(window_s),
            window_seconds=window_s,
            sample_count=candidate.trade_count,
            age_seconds=0.0,
            window_fill_pct=1.0,
            volume_delta_ratio=round(self._volume_delta_ratio(candidate), 4),
            measurement_windows_minutes=self.config.measurement_windows_minutes,
            outcome="HELD",
            displacement_ticks=final_disp,
            confirmation_window_s=max((ts - candidate.promoted_at).total_seconds(), 0.0),
            one_sided=True,
            refill_ratio=refill_ratio,
            aggressor_side=aggressor,
            absorbing_side=absorbing,
            peak_displacement_ticks=candidate.peak_displacement_ticks,
            prior_fizzles_at_level=self._level_fizzles.get(candidate.price, 0),
        )
        await self._emit_absorption(event)
        return event

    def _record_fizzle(
        self, candidate: _Candidate, final_disp: float | None,
        one_sided: bool, refill_ratio: float | None,
    ) -> None:
        """Log and count a non-emission so silent drops are observable."""
        if final_disp is None:
            self._fizzle_counts["no_mid"] += 1
            logger.info(
                "absorption candidate dropped: BBO unavailable @ %.2f", candidate.price
            )
            return
        if not one_sided:
            # Separated from plain "mixed" so the volume that used to be emitted
            # as a sweep by the legacy adverse-mixed branch stays countable.
            reason = (
                "mixed-break"
                if abs(final_disp) > self.config.break_band_ticks
                else "mixed"
            )
        elif abs(final_disp) > self.config.hold_band_ticks:
            reason = "in-band-no-hold"
        elif candidate.peak_displacement_ticks > self.config.break_band_ticks:
            # Came back in band, but only after leaving the break band on the
            # way. Kept apart from refill-fail so each bucket means one thing.
            reason = "peak-excursion"
        else:
            reason = "refill-fail"
        self._fizzle_counts[reason] += 1
        if one_sided:
            self._level_fizzles[candidate.price] += 1
        # INFO rather than DEBUG, and carrying the peak, because this line is
        # the only record a non-emitting candidate leaves. _fizzle_counts is
        # read by nothing outside the tests, so at DEBUG the whole population
        # that travelled and emitted nothing is invisible in production. That
        # is the half a break band has to be calibrated against: the emitted
        # half is censored by the very threshold being calibrated. The peak,
        # not final_disp, is the excursion the band is a threshold on.
        logger.info(
            "absorption candidate fizzled [%s] @ %.2f: "
            "disp=%.1ft peak=%.1ft refill=%s",
            reason, candidate.price, final_disp,
            candidate.peak_displacement_ticks,
            f"{refill_ratio:.2f}" if refill_ratio is not None else "N/A",
        )

    async def _emit_sweep(
        self,
        candidate: _Candidate,
        instrument: str,
        exchange_ts: datetime,
        method: str,
        *,
        displacement_ticks: float,
        confirmation_window_s: float = 0.0,
    ) -> SweepEvent:
        """Publish a BROKEN sweep.

        There is no ``one_sided`` parameter: since the one-sidedness gate went
        in, every caller reaches here having already passed ``_is_one_sided``,
        so the field is set True here rather than passed. ``_eval_sweep``
        depends on it being present and true, and a parameter every call site
        fills with the same literal is one a later call site can fill wrongly.
        """
        price_impact = abs(displacement_ticks) * self.config.tick_size
        event = SweepEvent(
            instrument=instrument,
            timestamp=exchange_ts,
            price_level=candidate.price,
            volume=candidate.total_volume,
            side=candidate.dominant_side,
            time_window_ms=candidate.window_ms(),
            aggressor_trades=candidate.trade_count,
            first_trade_time=candidate.first_trade_time,
            last_trade_time=candidate.last_trade_time,
            detection_method=method,
            price_impact=price_impact,
            volume_delta_ratio=round(self._volume_delta_ratio(candidate), 4),
            threshold_used=candidate.threshold_used,
            displacement_ticks=displacement_ticks,
            outcome="BROKEN",
            one_sided=True,
            confirmation_window_s=confirmation_window_s,
        )
        self._recent_sweeps.append(event)
        self._volume_history.append(float(candidate.total_volume))
        self._candidates.pop(candidate.price, None)
        await self.event_bus.publish(event)
        cooldown_until = exchange_ts + timedelta(milliseconds=self.config.cooldown_ms)
        self._apply_cooldown(event.price_level, cooldown_until)
        logger.info(
            "Sweep detected [%s]: %s %s @ %.2f, vol=%d, window=%dms, disp=%.1ft",
            method, event.side.value, event.instrument, event.price_level,
            event.volume, event.time_window_ms, displacement_ticks,
        )
        return event

    async def _emit_rejected(
        self, candidate: _Candidate, ts: datetime, *, disp_ticks: float
    ) -> AbsorptionEvent:
        """One-sided flow rejected by the level (adverse break) -> REJECTED.

        Bookkeeping mirrors ``_emit_sweep`` (history append, candidate pop,
        cooldown) but publishes an AbsorptionEvent with outcome="REJECTED".
        """
        aggressor = candidate.dominant_side
        absorbing = Side.SELL if aggressor == Side.BUY else Side.BUY
        refill_ratio = None
        anchor_vol = candidate.anchor_volume(absorbing)
        end_level_volume = self._get_level_volume(candidate.price, absorbing)
        if anchor_vol is not None and anchor_vol > 0 and end_level_volume is not None:
            refill_ratio = min(end_level_volume / float(anchor_vol), 9999.0)

        window_s = max((ts - candidate.first_trade_time).total_seconds(), 0.0)
        event = AbsorptionEvent(
            instrument=candidate.instrument,
            timestamp=ts,
            price_level=candidate.price,
            volume=candidate.total_volume,
            side=aggressor,
            time_window_ms=candidate.window_ms(),
            aggressor_trades=candidate.trade_count,
            first_trade_time=candidate.first_trade_time,
            last_trade_time=candidate.last_trade_time,
            detection_method="ABSORPTION",
            threshold_used=candidate.threshold_used,
            price_impact=abs(disp_ticks) * self.config.tick_size,
            signal_horizon=classify_horizon(window_s),
            window_seconds=window_s,
            sample_count=candidate.trade_count,
            age_seconds=0.0,
            window_fill_pct=1.0,
            volume_delta_ratio=round(self._volume_delta_ratio(candidate), 4),
            measurement_windows_minutes=self.config.measurement_windows_minutes,
            outcome="REJECTED",
            displacement_ticks=disp_ticks,
            confirmation_window_s=max((ts - candidate.promoted_at).total_seconds(), 0.0),
            one_sided=True,
            refill_ratio=refill_ratio,
            aggressor_side=aggressor,
            absorbing_side=absorbing,
            peak_displacement_ticks=candidate.peak_displacement_ticks,
            prior_fizzles_at_level=self._level_fizzles.get(candidate.price, 0),
        )
        self._recent_events.append(event)
        self._volume_history.append(float(candidate.total_volume))
        self._candidates.pop(candidate.price, None)
        await self.event_bus.publish(event)
        cooldown_until = ts + timedelta(milliseconds=self.config.cooldown_ms)
        self._apply_cooldown(event.price_level, cooldown_until)
        logger.info(
            "Absorption REJECTED: %s %s @ %.2f, vol=%d, window=%dms, disp=%.1ft, refill=%s",
            event.side.value, event.instrument, event.price_level, event.volume,
            event.time_window_ms, disp_ticks,
            f"{refill_ratio:.2f}" if refill_ratio is not None else "N/A",
        )
        return event

    async def _emit_absorption(self, event: AbsorptionEvent) -> None:
        self._recent_events.append(event)
        await self.event_bus.publish(event)
        cooldown_until = event.timestamp + timedelta(milliseconds=self.config.cooldown_ms)
        self._apply_cooldown(event.price_level, cooldown_until)
        logger.info(
            "Absorption detected [%s]: %s %s @ %.2f, vol=%d, window=%dms, disp=%.1ft, refill=%s",
            event.detection_method, event.side.value, event.instrument,
            event.price_level, event.volume, event.time_window_ms,
            event.displacement_ticks,
            f"{event.refill_ratio:.2f}" if event.refill_ratio is not None else "N/A",
        )

    def _apply_cooldown(self, price: float, until: datetime) -> None:
        """Cool every level within the hold band, not the single emitted price.

        One push breaks every candidate the mid moved away from, so a
        price-keyed cooldown let the same event re-emit at each adjacent level
        (measured 2026-08-25: 34% of NQ sweeps arrived within 5s of the prior
        one). The hold band is already this detector's definition of "the same
        level", so it sets the width. An existing later expiry is never
        shortened.
        """
        # round(), not int(): the band is a float the P0.2 derivation produces
        # by rounding a percentile, and int() would silently narrow it.
        band = round(self.config.hold_band_ticks)
        for offset in range(-band, band + 1):
            level = self._round_price(price + offset * self.config.tick_size)
            existing = self._cooldowns.get(level)
            if existing is None or until > existing:
                self._cooldowns[level] = until

    def _record_accumulator_volume(self, total: int) -> None:
        """Feed the adaptive floor only with accumulations that were real attempts.

        The floor is mean+sd_multiplier*sd of BURST sizes. A level grazed by a
        couple of lots is not evidence about burst size, and admitting every
        such level flooded the history with near-zero entries, holding the
        adaptive floor below the manual trigger so it never engaged (measured
        2026-08-25: GC threshold_used was exactly 50 on every emission).
        Promoted candidates are recorded unconditionally by their emit paths.
        """
        if total >= self.config.trigger_volume * _ACCUMULATOR_HISTORY_MIN_FRACTION:
            self._volume_history.append(float(total))

    def _volume_delta_ratio(self, candidate: _Candidate) -> float:
        if candidate.total_volume <= 0:
            return 0.0
        return abs(candidate.buy_volume - candidate.sell_volume) / float(candidate.total_volume)

    def _cleanup(self, now: datetime) -> None:
        cutoff = now - timedelta(milliseconds=self.config.confirmation_window_ms * 2)
        stale = [
            p
            for p, acc in self._accumulators.items()
            if acc.last_trade_time and acc.last_trade_time < cutoff
        ]
        for p in stale:
            self._record_accumulator_volume(self._accumulators[p].total_volume)
            del self._accumulators[p]
        # Candidates are finalised by the deadline scan at the top of on_trade
        # (same ts), so no overdue candidate survives to here; only stale
        # pre-candidate accumulators and expired cooldowns need sweeping.
        expired_cooldowns = [
            p for p, until in self._cooldowns.items()
            if now >= until
        ]
        for p in expired_cooldowns:
            del self._cooldowns[p]

    def _round_price(self, price: float) -> float:
        tick = self.config.tick_size
        return round(round(price / tick) * tick, 4)

    async def get_recent(self, instrument: str, minutes: int = 30, *, now: datetime) -> list[dict]:
        cutoff = now - timedelta(minutes=minutes)
        return [
            {
                "instrument": e.instrument,
                "timestamp": e.timestamp.isoformat(),
                "price_level": float(e.price_level),
                "volume": e.volume,
                "side": e.side.value,
                "time_window_ms": e.time_window_ms,
                "aggressor_trades": e.aggressor_trades,
                "detection_method": e.detection_method,
                "volume_delta_ratio": e.volume_delta_ratio,
                "measurement_windows_minutes": e.measurement_windows_minutes,
                "signal_horizon": e.signal_horizon.value,
                "window_seconds": e.window_seconds,
                "window_fill_pct": e.window_fill_pct,
                "outcome": e.outcome,
                "displacement_ticks": e.displacement_ticks,
                "refill_ratio": e.refill_ratio,
                "one_sided": e.one_sided,
                "confirmation_window_s": e.confirmation_window_s,
                "aggressor_side": e.aggressor_side.value,
                "absorbing_side": e.absorbing_side.value if e.absorbing_side else None,
                "peak_displacement_ticks": e.peak_displacement_ticks,
                "prior_fizzles_at_level": e.prior_fizzles_at_level,
            }
            for e in self._recent_events
            if contract_symbol(e.instrument) == contract_symbol(instrument)
            and e.timestamp >= cutoff
        ]

    async def get_recent_sweeps(self, instrument: str, minutes: int = 30, *, now: datetime) -> list[dict]:
        cutoff = now - timedelta(minutes=minutes)
        return [
            {
                "instrument": e.instrument,
                "timestamp": e.timestamp.isoformat(),
                "price_level": float(e.price_level),
                "volume": e.volume,
                "side": e.side.value,
                "time_window_ms": e.time_window_ms,
                "aggressor_trades": e.aggressor_trades,
                "detection_method": e.detection_method,
                "price_impact": e.price_impact,
                "volume_delta_ratio": e.volume_delta_ratio,
                "displacement_ticks": e.displacement_ticks,
                "outcome": e.outcome,
                "one_sided": e.one_sided,
            }
            for e in self._recent_sweeps
            if contract_symbol(e.instrument) == contract_symbol(instrument)
            and e.timestamp >= cutoff
        ]

    def reset_session(self) -> None:
        self._accumulators.clear()
        self._candidates.clear()
        self._volume_history.clear()
        self._cooldowns.clear()
        self._recent_events.clear()
        self._recent_sweeps.clear()
        self._fizzle_counts.clear()
        self._level_fizzles.clear()
        self._last_cleanup_ts = None
        logger.info("Absorption detector reset")
