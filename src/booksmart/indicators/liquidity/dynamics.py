"""Liquidity marker detection and regime classification.

Analyses consecutive depth frames to detect:
- Liquidity markers: significant volume changes at price levels over a configurable window
- Regime: RANGE / UPTREND / DOWNTREND / TRANSITIONAL / BREAKOUT_IMMINENT from
  mid-relative liquidity skew shifts. Regime labels are historical; they now
  describe book pressure relative to the live mid, not absolute price drift.
"""

from __future__ import annotations

import logging
import time
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from ...core.event_bus import EventBus
from ...core.types import (
    LiquidityMarkerEvent,
    LiquidityRegimeEvent,
    LiquidityStateTransitionEvent,
    classify_horizon,
)
from .config import HeatmapConfig
from .refill import RefillTracker

logger = logging.getLogger(__name__)

_BBO_NEAR_TICKS = 10

# bid_com, bid_vol, ask_com, ask_vol, mid, feed_ts. The feed epoch is last so
# the two positional unpacks in _detect_regime cost one `, _` each (D490).
_RegimeScalar = tuple[float, float, float, float, float, float]

# F16's five states, ruled 2026-08-13. Names describe the READING, not the
# mechanism, because the doctrine files and the LLM prompt teach the reading.
#
# The state is emitted alongside ``implication`` rather than replacing it,
# because the two answer different questions and one cannot be recovered from
# the other. Two states publish NEUTRAL and they are not the same event: a far
# stack is a magnet naming a target at its own price, a far pull is interest
# leaving. A consumer that saw only NEUTRAL could not separate "no opinion" from
# "an opinion of a kind this column cannot hold", which is the same aliasing the
# specialist DEFER states were caught in.
MAGNET_TARGET = "MAGNET_TARGET"
DEFENDED_LEVEL = "DEFENDED_LEVEL"
INTEREST_FADING = "INTEREST_FADING"
PULL_UNFILLED = "PULL_UNFILLED"
ABSORPTION = "ABSORPTION"


@dataclass
class _PriceAccumulator:
    net_impact: int = 0
    order_count: int = 0
    stacking_count: int = 0
    pulling_count: int = 0
    volume_at_window_start: int = 0
    volume_at_window_end: int = 0


class LiquidityMarker:
    """Detects liquidity marker events and regime from depth frame stream.

    Uses a two-level comparison scheme:
    - Sub-comparisons every ``sub_comparison_seconds`` detect per-price deltas
    - Window flushes every ``comparison_window_seconds`` aggregate sub-events
      and emit ``LiquidityMarkerEvent`` for active price levels
    """

    def __init__(self, config: HeatmapConfig, event_bus: EventBus) -> None:
        self.config = config
        self.event_bus = event_bus

        # ── Marker Detection ─────────────────────────────────────────────
        self._sub_bid: dict[float, int] = {}
        self._sub_ask: dict[float, int] = {}
        self._window_bid: dict[float, int] = {}
        self._window_ask: dict[float, int] = {}
        self._last_sub_comparison_mono: float | None = None
        self._window_start_mono: float | None = None
        self._accumulators: dict[float, _PriceAccumulator] = {}
        self._last_mid_price: float = 0.0

        # Trades that printed inside the live window, keyed on the tick grid.
        # Kept OUT of _PriceAccumulator on purpose: that dataclass is the book
        # delta, and a price can trade without its resting size changing at all.
        # Folding trades in would also inflate `accumulator_count`, which the
        # flush log publishes as a census of levels the book moved at (#121).
        self._window_trade_count: dict[float, int] = {}
        self._window_trade_volume: dict[float, int] = {}

        # Last F16 state published per level, keyed on the tick grid so the
        # lookup cannot disagree with the trade counters above about which
        # prices are the same price. This is what turns the marker stream into
        # transitions; it is cleared by reset_session, or the first level seen
        # in a new session reports a change from the previous session's label.
        self._last_marker_state: dict[float, tuple[str, str]] = {}

        memory_cap = max(
            50,
            int(config.marker_window_minutes * 60.0
                / max(config.comparison_window_seconds, 1.0)),
        )
        self._recent_stacking: deque[dict] = deque(maxlen=memory_cap)
        self._recent_pulling: deque[dict] = deque(maxlen=memory_cap)

        self._magnitude_history: deque[float] = deque(
            maxlen=max(20, config.marker_percentile_samples)
        )

        self._mbo_add_count: int = 0
        self._mbo_delete_count: int = 0
        self._mbo_modify_count: int = 0

        # D358. Reads the same window the marker path reads and answers a
        # different question: not which way the book leans, but whether a level
        # keeps absorbing without going anywhere.
        self._refill = RefillTracker(config, event_bus)

        self._comparison_window_seconds = float(config.comparison_window_seconds)
        self._sub_comparison_seconds = float(config.sub_comparison_seconds)
        self._marker_horizon = classify_horizon(self._comparison_window_seconds)

        # ── Regime Detection ─────────────────────────────────────────────
        self._regime_frames: deque[_RegimeScalar] = deque(
            maxlen=config.trend_shift_lookback_frames
        )
        self._current_regime: str = "UNKNOWN"
        self._regime_confidence: float = 0.0
        # None rather than 0.0: a 0.0-tick shift is a real reading (D490).
        self._regime_shift_ticks: float | None = None
        self._regime_shift_basis: str | None = None
        self._regime_since: datetime | None = None
        self._last_regime_check_mono: float = 0.0
        self._regime_eval_count: int = 0
        self._last_frame_timestamp: datetime | None = None
        # None until an evaluation has run. Both C8 council legs rejected the
        # configured look-back here: it is an expression, not an observation,
        # and the five sibling regime fields already say they do not know.
        self._last_window_seconds: float | None = None

        # ── Imbalance Cache ──────────────────────────────────────────────
        self._last_imbalance: dict = {
            "bid_total": 0,
            "ask_total": 0,
            "resting_depth_ratio": 1.0,
            "near_bid": 0,
            "near_ask": 0,
            "near_resting_depth_ratio": 1.0,
        }

    # ── Main entry point ─────────────────────────────────────────────────────

    def on_frame(
        self,
        bid_levels: dict[float, int],
        ask_levels: dict[float, int],
        mid_price: float,
        timestamp: datetime,
        key_levels: list[dict],
        instrument: str,
    ) -> None:
        now_mono = time.monotonic()
        self._last_frame_timestamp = timestamp
        self._last_mid_price = mid_price
        feed_ts = timestamp.timestamp()
        if self._regime_frames and feed_ts < self._regime_frames[0][5]:
            # A looping replay restarts the recorded clock, so the deque would
            # otherwise straddle two epochs and report their whole separation
            # as one window. Reordering inside the retained span is not this.
            self._regime_frames.clear()
        self._regime_frames.append(
            self._regime_scalar(bid_levels, ask_levels, mid_price, feed_ts)
        )

        if self._last_sub_comparison_mono is None:
            self._sub_bid = dict(bid_levels)
            self._sub_ask = dict(ask_levels)
            self._window_bid = dict(bid_levels)
            self._window_ask = dict(ask_levels)
            self._last_sub_comparison_mono = now_mono
            self._window_start_mono = now_mono
        else:
            if now_mono - self._last_sub_comparison_mono >= self._sub_comparison_seconds:
                self._run_sub_comparison(bid_levels, ask_levels)
                self._sub_bid = dict(bid_levels)
                self._sub_ask = dict(ask_levels)
                self._last_sub_comparison_mono = now_mono

            if (
                self._window_start_mono is not None
                and now_mono - self._window_start_mono >= self._comparison_window_seconds
            ):
                window_seconds = round(now_mono - self._window_start_mono, 2)
                self._flush_window(
                    bid_levels, ask_levels, timestamp, key_levels, instrument, window_seconds
                )
                self._window_start_mono = now_mono

        self._update_imbalance(bid_levels, ask_levels, mid_price)

        if now_mono - self._last_regime_check_mono >= self.config.regime_check_interval_seconds:
            self._detect_regime(timestamp, instrument)
            self._last_regime_check_mono = now_mono

    def _regime_scalar(
        self,
        bid_levels: dict[float, int],
        ask_levels: dict[float, int],
        mid_price: float,
        feed_ts: float,
    ) -> _RegimeScalar:
        bid_vol = float(sum(bid_levels.values()))
        ask_vol = float(sum(ask_levels.values()))
        bid_com = (
            sum(price * vol for price, vol in bid_levels.items()) / bid_vol
            if bid_vol > 0
            else 0.0
        )
        ask_com = (
            sum(price * vol for price, vol in ask_levels.items()) / ask_vol
            if ask_vol > 0
            else 0.0
        )
        return (bid_com, bid_vol, ask_com, ask_vol, mid_price, feed_ts)

    # ── MBO Counting ─────────────────────────────────────────────────────────

    def _tick_key(self, price: float) -> float:
        """Snap a price onto the tick grid so book and tape can be compared.

        Book levels and trade prints reach this class down different decoders,
        so the same nominal level can arrive as two different floats. An exact
        dict lookup would then miss silently: every marker would read zero
        trades, the discrimination would be inert, and nothing would raise.
        """
        tick = self.config.tick_size or 0.01
        return round(round(price / tick) * tick, 6)

    def _snap_levels(
        self, bids: dict[float, int], asks: dict[float, int]
    ) -> dict[float, int]:
        """Both books onto the tick grid, so a level can be joined to its tape.

        Summed across the two sides at one price, matching the `vol_before` and
        `vol_after` idiom the flush already uses: at any one price only one side
        rests, and a crossed book is not this class's problem to arbitrate.
        """
        snapped: dict[float, int] = {}
        for levels in (bids, asks):
            for price, volume in levels.items():
                key = self._tick_key(price)
                snapped[key] = snapped.get(key, 0) + volume
        return snapped

    def _distance_ticks(self, price: float) -> int:
        """How far this level sits from the mid, in ticks.

        Same measurement ``clustering.py:865`` already makes for key levels, so
        a marker and a key level at one price report one distance.
        """
        tick = self.config.tick_size or 0.01
        return round(abs(price - self._last_mid_price) / tick)

    def _classify_marker_state(
        self,
        *,
        dominant: str,
        distance_ticks: int,
        above_mid: bool,
        traded: bool,
    ) -> tuple[str, str]:
        """F16's five states, and the direction each one publishes.

        This replaces a four-way sign flip that read one input, the side of the
        mid, and so encoded the OBSTACLE model on every arm. Two inputs are added
        and the order they are tested in is the ruling:

        1. **Distance first.** Doctrine 6: far depth is "noisy, frequently
           spoofed, and cannot be delete-checked. Do not act on it until price
           approaches." A far level publishes no direction whatever else is true
           of it, so a print 200 ticks away can never be read as absorption.
        2. **Then fill versus cancel, on the pulling arm only.** The question is
           about a level that went AWAY: was it eaten or withdrawn? A level that
           grew has not gone anywhere, so the stacking arm never reaches it.

        The two NEUTRAL states are distinct and both are returned, because a far
        stack carries real information of a kind ``implication`` cannot hold: it
        names a target at its own price. Only the state separates that from a far
        pull, which carries nothing.

        The near/far cut is ``config.near_max_ticks``, exclusive, matching
        ``clustering.py:866`` so the two surfaces agree about one level. Its
        "medium" band goes with far here: the doctrine's test is whether price
        has approached, and medium is by construction not approached. That is the
        conservative direction, and it is a decision recorded in the F16 register
        rather than one the ruling made.
        """
        near = distance_ticks < self.config.near_max_ticks

        if dominant == "STACKING":
            if not near:
                return MAGNET_TARGET, "NEUTRAL"
            return DEFENDED_LEVEL, ("BEARISH" if above_mid else "BULLISH")

        if not near:
            return INTEREST_FADING, "NEUTRAL"
        if traded:
            # Absorption. A bid eaten near price means buyers took the other
            # side of real selling and price is still here, which is the
            # opposite of what the four-way flip called the same event.
            return ABSORPTION, ("BEARISH" if above_mid else "BULLISH")
        # Never real: the level went away untouched. Same direction the flip
        # gave, now reached having checked rather than assumed.
        return PULL_UNFILLED, ("BULLISH" if above_mid else "BEARISH")

    def on_trade(self, ev) -> None:
        """Record that a price actually traded inside the live window.

        F16 splits PULLING-near on this: a level that went away with prints
        against it was consumed (absorption), one that went away with none was
        cancelled. The two carry OPPOSITE directions, so the counter below is
        what makes that branch decidable at all.

        Defensive like ``level_reaction.on_trade``, its sibling on the same tape:
        this runs inside the feed loop, and a marker input must never be able to
        take the loop down.
        """
        try:
            price = getattr(ev, "price", None)
            volume = int(getattr(ev, "volume", 0) or 0)
            if price is None or volume <= 0:
                return
            key = self._tick_key(float(price))
            self._window_trade_count[key] = self._window_trade_count.get(key, 0) + 1
            self._window_trade_volume[key] = (
                self._window_trade_volume.get(key, 0) + volume
            )
            # Already snapped, so the sensor never runs a second tick grid.
            self._refill.on_trade(key, volume)
        except Exception:
            logger.debug("liquidity.on_trade failed", exc_info=True)

    def on_mbo_event(self, action: str) -> None:
        if not action:
            return
        norm = action.upper()
        if norm == "ADD":
            self._mbo_add_count += 1
        elif norm == "DELETE":
            self._mbo_delete_count += 1
        elif norm == "MODIFY":
            self._mbo_modify_count += 1

    def _run_sub_comparison(
        self,
        bid_levels: dict[float, int],
        ask_levels: dict[float, int],
    ) -> None:
        self._compare_levels(bid_levels, self._sub_bid)
        self._compare_levels(ask_levels, self._sub_ask)

    def _compare_levels(
        self,
        current: dict[float, int],
        previous: dict[float, int],
    ) -> None:
        all_prices = set(current) | set(previous)
        for price in all_prices:
            vol_now = current.get(price, 0)
            vol_old = previous.get(price, 0)
            delta = vol_now - vol_old
            if delta == 0:
                continue

            acc = self._accumulators.get(price)
            if acc is None:
                acc = _PriceAccumulator(volume_at_window_start=vol_old)
                self._accumulators[price] = acc

            acc.net_impact += delta
            acc.order_count += 1
            acc.volume_at_window_end = vol_now
            if delta > 0:
                acc.stacking_count += 1
            else:
                acc.pulling_count += 1

    def _flush_window(
        self,
        bid_levels: dict[float, int],
        ask_levels: dict[float, int],
        timestamp: datetime,
        key_levels: list[dict],
        instrument: str,
        window_seconds: float,
    ) -> None:
        mbo_add = self._mbo_add_count
        mbo_del = self._mbo_delete_count
        mbo_mod = self._mbo_modify_count
        self._mbo_add_count = 0
        self._mbo_delete_count = 0
        self._mbo_modify_count = 0

        threshold = self.config.marker_threshold

        # #121 census. The loop below `continue`s past every sub-threshold level
        # and leaves no trace, so a silent window is indistinguishable from an
        # empty one from outside the process. Recording the accumulator count,
        # the gross and net impact and the emitted/suppressed split separates
        # "no depth reached the book" from "depth arrived but sat under the
        # threshold" — which is the question #121 is stuck on, with ES running
        # marker_threshold 500 against GC's 10.
        accumulator_count = len(self._accumulators)
        gross_impact = sum(abs(acc.net_impact) for acc in self._accumulators.values())
        net_impact = sum(acc.net_impact for acc in self._accumulators.values())
        # The gross bounds the threshold from above but cannot say how far under
        # it a window fell — and firing tests ONE level, so this is the number a
        # re-calibration needs. D149 had to estimate ES's from a cross-product
        # ratio for want of it; with this the next one is measured (#121/D149).
        max_abs_impact = max(
            (abs(acc.net_impact) for acc in self._accumulators.values()), default=0
        )
        markers_emitted = 0

        # D358, and it runs BEFORE the threshold gate below on purpose. That
        # gate skips every level whose net book change is small, which is what a
        # refilling level is by construction. The sensor is also driven by the
        # TRADE map rather than by the accumulators, because a level restored
        # between two sub-comparisons produces no delta and so appears in
        # `_accumulators` not at all.
        self._refill.observe_window(
            instrument=instrument,
            timestamp=timestamp,
            mid_price=self._last_mid_price,
            size_start=self._snap_levels(self._window_bid, self._window_ask),
            size_now=self._snap_levels(bid_levels, ask_levels),
            traded_volume=dict(self._window_trade_volume),
            oscillation={
                self._tick_key(price): (acc.stacking_count, acc.pulling_count)
                for price, acc in self._accumulators.items()
            },
            key_levels=key_levels,
            window_seconds=window_seconds,
        )

        for price, acc in self._accumulators.items():
            if abs(acc.net_impact) < threshold:
                continue
            markers_emitted += 1

            vol_before = self._window_bid.get(price, 0) + self._window_ask.get(price, 0)
            vol_after = bid_levels.get(price, 0) + ask_levels.get(price, 0)
            if vol_before == 0:
                vol_before = acc.volume_at_window_start
            if vol_after == 0:
                vol_after = acc.volume_at_window_end

            dominant = "STACKING" if acc.net_impact > 0 else "PULLING"
            side = "SELL" if price > self._last_mid_price else "BUY"

            matched_kl = next(
                (kl for kl in key_levels
                 if kl.get("bucket_start", 0) <= price <= kl.get("bucket_end", 0)),
                None,
            )
            at_key = matched_kl is not None
            bucket_start = matched_kl["bucket_start"] if matched_kl else None
            bucket_end = matched_kl["bucket_end"] if matched_kl else None

            size_bucket = self._classify_size(abs(acc.net_impact))
            self._magnitude_history.append(float(abs(acc.net_impact)))

            # Snapped through the same helper the tape was recorded with, so
            # the two sides of the lookup cannot disagree about the grid.
            trade_key = self._tick_key(price)
            trade_count = self._window_trade_count.get(trade_key, 0)
            traded_volume = self._window_trade_volume.get(trade_key, 0)

            distance_ticks = self._distance_ticks(price)
            marker_state, implication = self._classify_marker_state(
                dominant=dominant,
                distance_ticks=distance_ticks,
                above_mid=price > self._last_mid_price,
                traded=trade_count > 0,
            )

            entry = {
                "price": price,
                "delta": acc.net_impact,
                "volume_before": vol_before,
                "volume_after": vol_after,
                "at_key_level": at_key,
                "timestamp": timestamp.isoformat(),
                "timestamp_raw": timestamp,
                "size_bucket": size_bucket,
                "order_count": acc.order_count,
                "dominant": dominant,
                "side": side,
                "implication": implication,
                "window_seconds": window_seconds,
                "trade_count": trade_count,
                "traded_volume": traded_volume,
                "marker_state": marker_state,
                "distance_ticks": distance_ticks,
            }
            if dominant == "STACKING":
                self._recent_stacking.append(entry)
            else:
                self._recent_pulling.append(entry)

            self.event_bus.publish_sync(
                LiquidityMarkerEvent(
                    instrument=instrument,
                    timestamp=timestamp,
                    price_level=price,
                    event_type=dominant,
                    side=side,
                    # The same value `side` was tested against two lines above,
                    # read from the same attribute, so the stored mid and the
                    # stored label cannot disagree.
                    mid_price=self._last_mid_price,
                    volume_delta=acc.net_impact,
                    volume_before=vol_before,
                    volume_after=vol_after,
                    at_key_level=at_key,
                    order_count=acc.order_count,
                    stacking_count=acc.stacking_count,
                    pulling_count=acc.pulling_count,
                    dominant=dominant,
                    implication=implication,
                    bucket_start=bucket_start,
                    bucket_end=bucket_end,
                    mbo_add_count=mbo_add,
                    mbo_delete_count=mbo_del,
                    mbo_modify_count=mbo_mod,
                    size_bucket=size_bucket,
                    signal_horizon=self._marker_horizon,
                    window_seconds=window_seconds,
                    trade_count=trade_count,
                    traded_volume=traded_volume,
                    marker_state=marker_state,
                    distance_ticks=distance_ticks,
                    near_max_ticks=self.config.near_max_ticks,
                )
            )

            # Published after the marker, never instead of it: a transition is
            # an annotation on a marker that was already emitted, so a consumer
            # subscribed to both sees the reading before the note about it.
            previous = self._last_marker_state.get(trade_key)
            self._last_marker_state[trade_key] = (marker_state, implication)
            if previous is not None and previous[0] != marker_state:
                self.event_bus.publish_sync(
                    LiquidityStateTransitionEvent(
                        instrument=instrument,
                        timestamp=timestamp,
                        price_level=price,
                        state=marker_state,
                        previous_state=previous[0],
                        implication=implication,
                        previous_implication=previous[1],
                        dominant=dominant,
                        distance_ticks=distance_ticks,
                        near_max_ticks=self.config.near_max_ticks,
                        mid_price=self._last_mid_price,
                        signal_horizon=self._marker_horizon,
                        window_seconds=window_seconds,
                    )
                )

        logger.info(
            "liquidity.window_flush",
            extra={
                "instrument": instrument,
                "accumulator_count": accumulator_count,
                "gross_impact": gross_impact,
                "net_impact": net_impact,
                "max_abs_impact": max_abs_impact,
                "markers_emitted": markers_emitted,
                "suppressed_by_threshold": accumulator_count - markers_emitted,
                "marker_threshold": threshold,
                "window_seconds": window_seconds,
                "mbo_add_count": mbo_add,
                "mbo_delete_count": mbo_del,
                "mbo_modify_count": mbo_mod,
            },
        )

        self._accumulators.clear()
        # Per window, like the MBO counters above. A trade that outlived its own
        # window would make every later marker at that price read as filled.
        self._window_trade_count.clear()
        self._window_trade_volume.clear()
        self._window_bid = dict(bid_levels)
        self._window_ask = dict(ask_levels)

    # ── Magnitude Classification ─────────────────────────────────────────────

    def _classify_size(self, magnitude: float) -> str:
        if len(self._magnitude_history) < 20:
            return "MEDIUM"
        ordered = sorted(self._magnitude_history)
        n = len(ordered)
        p50 = ordered[n // 2]
        p90 = ordered[max(0, min(n - 1, int(n * 0.9)))]
        if magnitude >= p90:
            return "LARGE"
        if magnitude >= p50:
            return "MEDIUM"
        return "SMALL"

    # ── Resting Depth Metrics ────────────────────────────────────────────────

    def _update_imbalance(
        self,
        bid_levels: dict[float, int],
        ask_levels: dict[float, int],
        mid_price: float,
    ) -> None:
        bid_total = sum(bid_levels.values())
        ask_total = sum(ask_levels.values())

        near_band = _BBO_NEAR_TICKS * self.config.tick_size
        near_bid = sum(v for p, v in bid_levels.items() if p >= mid_price - near_band)
        near_ask = sum(v for p, v in ask_levels.items() if p <= mid_price + near_band)

        self._last_imbalance = {
            "bid_total": bid_total,
            "ask_total": ask_total,
            "resting_depth_ratio": round(bid_total / ask_total, 4) if ask_total > 0 else (
                99.0 if bid_total > 0 else 1.0
            ),
            "near_bid": near_bid,
            "near_ask": near_ask,
            "near_resting_depth_ratio": round(near_bid / near_ask, 4) if near_ask > 0 else (
                99.0 if near_bid > 0 else 1.0
            ),
        }

    # ── Regime Detection ─────────────────────────────────────────────────────

    def _detect_regime(self, timestamp: datetime, instrument: str) -> None:
        frames = list(self._regime_frames)
        n = len(frames)
        # The floor of 2 is what the span needs, and it replaces an `else 0.0`
        # fallback that contradicted the cold state (D490). No SHIPPED look-back
        # reaches it; test_a_single_frame_publishes_no_window_at_a_short_look_back does.
        if n < max(2, self.config.trend_shift_lookback_frames // 4):
            return

        half = n // 2

        tick = self.config.tick_size

        def bid_skew(frame_slice: list[_RegimeScalar]) -> float:
            total_vol = skew_sum = 0.0
            for bid_com, bid_vol, _, _, mid, _ in frame_slice:
                if bid_vol <= 0:
                    continue
                skew_sum += ((bid_com - mid) / tick) * bid_vol
                total_vol += bid_vol
            return skew_sum / total_vol if total_vol > 0 else 0.0

        def ask_skew(frame_slice: list[_RegimeScalar]) -> float:
            total_vol = skew_sum = 0.0
            for _, _, ask_com, ask_vol, mid, _ in frame_slice:
                if ask_vol <= 0:
                    continue
                skew_sum += ((ask_com - mid) / tick) * ask_vol
                total_vol += ask_vol
            return skew_sum / total_vol if total_vol > 0 else 0.0

        recent_bid_skew = bid_skew(frames[half:])
        older_bid_skew = bid_skew(frames[:half])
        recent_ask_skew = ask_skew(frames[half:])
        older_ask_skew = ask_skew(frames[:half])

        bid_shift = recent_bid_skew - older_bid_skew
        ask_shift = recent_ask_skew - older_ask_skew

        max_shift = max(abs(bid_shift), abs(ask_shift))
        avg_shift = (bid_shift + ask_shift) / 2.0

        range_max = self.config.regime_range_max_shift
        breakout_shift = self.config.regime_breakout_shift
        trend_shift = self.config.regime_trend_shift

        # The shift published beside each label is the statistic that label's
        # own confidence formula consumes, so the two never disagree (D490).
        if max_shift < range_max:
            new_regime = "RANGE"
            confidence = max(0.3, 1.0 - max_shift / (range_max * 2))
            shift_ticks, shift_basis = max_shift, "max"
        elif bid_shift > trend_shift and ask_shift > trend_shift:
            new_regime = "UPTREND"
            confidence = min(1.0, avg_shift / (trend_shift + 2))
            shift_ticks, shift_basis = avg_shift, "avg"
        elif bid_shift < -trend_shift and ask_shift < -trend_shift:
            new_regime = "DOWNTREND"
            confidence = min(1.0, -avg_shift / (trend_shift + 2))
            shift_ticks, shift_basis = avg_shift, "avg"
        elif abs(bid_shift) > breakout_shift or abs(ask_shift) > breakout_shift:
            new_regime = "BREAKOUT_IMMINENT"
            confidence = min(1.0, max_shift / (breakout_shift * 2))
            shift_ticks, shift_basis = max_shift, "max"
        elif avg_shift > trend_shift / 2:
            new_regime = "TRANSITIONAL"
            confidence = min(0.7, avg_shift / (trend_shift + 2))
            shift_ticks, shift_basis = avg_shift, "avg"
        elif avg_shift < -trend_shift / 2:
            new_regime = "TRANSITIONAL"
            confidence = min(0.7, -avg_shift / (trend_shift + 2))
            shift_ticks, shift_basis = avg_shift, "avg"
        else:
            new_regime = "RANGE"
            confidence = 0.4
            shift_ticks, shift_basis = max_shift, "max"

        confidence = round(max(0.1, min(1.0, confidence)), 3)
        self._regime_eval_count += 1

        # D490. Written on every evaluation, not only at a transition: latching
        # it made a 56-minute-old magnitude read as current on the card and in
        # the specialist prompt.
        self._regime_confidence = confidence
        self._regime_shift_ticks = round(shift_ticks, 2)
        self._regime_shift_basis = shift_basis

        # The market time these frames cover, on the feed clock rather than the
        # host's, so one recording published at 1x and at 10x reads the same.
        # Unpacked rather than indexed so a widened tuple fails loudly (D490).
        _, _, _, _, _, first_ts = frames[0]
        _, _, _, _, _, last_ts = frames[-1]
        window_seconds = round(last_ts - first_ts, 2)
        self._last_window_seconds = window_seconds

        if new_regime != self._current_regime:
            prev = self._current_regime
            self._current_regime = new_regime
            # Transition-scoped, unlike the two above: this one IS the dwell.
            self._regime_since = timestamp
            logger.info(
                "Liquidity regime change: %s -> %s (confidence=%.2f bid_shift=%.2f "
                "ask_shift=%.2f)",
                prev, new_regime, confidence, bid_shift, ask_shift,
            )
            sample_count = len(self._regime_frames)
            fill_pct = (
                min(1.0, sample_count / float(self.config.trend_shift_lookback_frames))
                if self.config.trend_shift_lookback_frames > 0
                else 1.0
            )
            self.event_bus.publish_sync(
                LiquidityRegimeEvent(
                    instrument=instrument,
                    timestamp=timestamp,
                    regime=new_regime,
                    previous_regime=prev,
                    bid_imbalance_ratio=self._last_imbalance.get("resting_depth_ratio", 1.0),
                    near_imbalance_ratio=self._last_imbalance.get("near_resting_depth_ratio", 1.0),
                    confidence=confidence,
                    signal_horizon=classify_horizon(window_seconds),
                    window_seconds=window_seconds,
                    sample_count=sample_count,
                    window_fill_pct=round(fill_pct, 4),
                )
            )

        if self._regime_eval_count % 12 == 0:
            logger.info(
                "Liquidity regime evaluation: regime=%s confidence=%.2f bid_shift=%.2f "
                "ask_shift=%.2f",
                new_regime, confidence, bid_shift, ask_shift,
            )

    def _reset_regime_state(self) -> None:
        """Drop the regime frames and every value derived from them.

        The two move together or not at all. Clearing the deque alone leaves a
        confident label, its confidence, its shift and its dwell standing on
        evidence that no longer exists (D505 C5).
        """
        self._regime_frames.clear()
        self._current_regime = "UNKNOWN"
        self._regime_confidence = 0.0
        self._regime_shift_ticks = None
        self._regime_shift_basis = None
        self._regime_since = None
        self._last_regime_check_mono = 0.0
        self._regime_eval_count = 0
        self._last_window_seconds = None

    def reset_session(self) -> None:
        self._sub_bid.clear()
        self._sub_ask.clear()
        self._window_bid.clear()
        self._window_ask.clear()
        self._last_sub_comparison_mono = None
        self._window_start_mono = None
        self._accumulators.clear()
        self._window_trade_count.clear()
        self._window_trade_volume.clear()
        self._last_marker_state.clear()
        self._refill.reset()
        self._recent_stacking.clear()
        self._recent_pulling.clear()
        self._magnitude_history.clear()
        self._mbo_add_count = 0
        self._mbo_delete_count = 0
        self._mbo_modify_count = 0
        self._reset_regime_state()
        self._last_imbalance = {
            "bid_total": 0,
            "ask_total": 0,
            "resting_depth_ratio": 1.0,
            "near_bid": 0,
            "near_ask": 0,
            "near_resting_depth_ratio": 1.0,
        }

    # ── ContextEngine API ────────────────────────────────────────────────────

    def _filter_recent(self, entries: deque[dict]) -> list[dict]:
        window = timedelta(minutes=self.config.marker_window_minutes)
        ref = self._last_frame_timestamp or datetime.now(timezone.utc)
        cutoff = ref - window
        out: list[dict] = []
        for entry in entries:
            ts = entry.get("timestamp_raw")
            if isinstance(ts, datetime) and ts < cutoff:
                continue
            sanitised = {k: v for k, v in entry.items() if k != "timestamp_raw"}
            out.append(sanitised)
        return out[-10:]

    def _dwell_seconds(self) -> float | None:
        # A duration and not the epoch, because both operands come off the feed
        # clock here and the only instant a reader could pair the epoch with is
        # on the server wall clock (D501 F2).
        if self._regime_since is None or self._last_frame_timestamp is None:
            return None
        elapsed = (self._last_frame_timestamp - self._regime_since).total_seconds()
        # None and not 0.0 on a frame stamped behind the transition: zero is a
        # real dwell and reads brand new at the moment the label has been held
        # longest. Reachable from a looping replay (leg 2 V1).
        return round(elapsed, 1) if elapsed >= 0 else None

    def get_summary(self) -> dict:
        return {
            "regime": self._current_regime,
            "regime_confidence": self._regime_confidence,
            "regime_shift_ticks": self._regime_shift_ticks,
            "regime_shift_basis": self._regime_shift_basis,
            "regime_dwell_seconds": self._dwell_seconds(),
            "signal_horizon": (
                classify_horizon(self._last_window_seconds).value
                if self._last_window_seconds is not None
                else None
            ),
            # Prefixed because the marker entries spread in below carry their own
            # window_seconds, meaning the flush window, at a ~60x scale (F2).
            "regime_window_seconds": self._last_window_seconds,
            **self._last_imbalance,
            "active_stacking": self._filter_recent(self._recent_stacking),
            "active_pulling": self._filter_recent(self._recent_pulling),
        }
