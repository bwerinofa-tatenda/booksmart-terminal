"""Buy/sell program detection manager — hybrid orchestrator.

Combines threshold-based and BOCPD detection for high-confidence signals.
"""

from __future__ import annotations

import logging
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from statistics import median
from typing import TYPE_CHECKING

from ...core.event_bus import EventBus
from ...core.types import ProgramDetectionEvent, Regime, Side, TradeEvent, classify_horizon
from ...indicators.concentration import ConcentrationConfig, MetaOrderClusterer
from .config import BuySellConfig

if TYPE_CHECKING:
    from ...feeds.rithmic.order_book import OrderBook

logger = logging.getLogger(__name__)


@dataclass
class _FeatureSnapshot:
    """A snapshot of computed features at a point in time."""

    timestamp: datetime
    ofi: float = 0.0
    ofi_zscore: float = 0.0
    bi_zscore: float = 0.0
    ti_zscore: float = 0.0
    trade_intensity: float = 0.0


class FeatureEngine:
    """Computes OFI, Book Imbalance, and trade intensity in real-time.

    1. OFI (Order Flow Imbalance) — z-score over configurable baseline window
    2. Book Imbalance (BI) — (bid_vol - ask_vol) / total, top 50 levels
    3. Trade Intensity (TI) — trades per second z-score, ±15% modifier on combined z
    """

    def __init__(self, config: BuySellConfig | None = None) -> None:
        self.config = config or BuySellConfig()
        baseline = max(10, self.config.ofi_baseline_seconds)
        self._baseline_lag = max(0, self.config.baseline_lag_seconds)
        self._ofi_buffer: deque[float] = deque(maxlen=baseline + self._baseline_lag)
        self._trade_count_buffer: deque[int] = deque(maxlen=baseline)
        self._current_ofi: float = 0.0
        self._current_bi: float = 0.0
        self._bi_buffer: deque[float] = deque(maxlen=baseline)
        self._last_bid: float = 0.0
        self._last_bid_vol: int = 0
        self._last_ask: float = 0.0
        self._last_ask_vol: int = 0
        self._trades_this_second: int = 0
        self._initialized = False

    def on_trade(self, trade: TradeEvent) -> None:
        self._trades_this_second += 1

    def on_book_update(self, order_book: "OrderBook") -> None:
        """Compute Book Imbalance from MBO depth."""
        depth = order_book.get_depth(n_levels=50)
        bid_vol = sum(lv.total_size for lv in depth["bids"])
        ask_vol = sum(lv.total_size for lv in depth["asks"])
        total = bid_vol + ask_vol
        self._current_bi = (bid_vol - ask_vol) / total if total > 0 else 0.0

    def on_bbo_update(self, bid: float, bid_size: int, ask: float, ask_size: int) -> None:
        """Compute OFI from BBO changes (Cont et al. 2014).

        Bid-side contribution (bullish when positive):
            - bid lifted (bid > last_bid):   e = bid_size               (new depth at tighter bid)
            - bid unchanged (bid == last):   e = bid_size - last_bid_vol (net size change)
            - bid dropped (bid < last_bid):  e = -last_bid_vol          (old depth evaporated)

        Ask-side contribution (bearish when positive — represents selling pressure):
            - ask tightened (ask < last):    f = ask_size               (new selling depth)
            - ask unchanged:                 f = ask_size - last_ask_vol
            - ask lifted (ask > last):       f = -last_ask_vol          (old selling depth cleared)

        OFI = e - f  (bullish minus bearish).
        """
        if bid <= 0 or ask <= 0:
            return
        if not self._initialized:
            self._last_bid = bid
            self._last_bid_vol = bid_size
            self._last_ask = ask
            self._last_ask_vol = ask_size
            self._initialized = True
            return

        if bid > self._last_bid:
            delta_bid = bid_size
        elif bid == self._last_bid:
            delta_bid = bid_size - self._last_bid_vol
        else:
            delta_bid = -self._last_bid_vol

        if ask < self._last_ask:
            delta_ask = ask_size
        elif ask == self._last_ask:
            delta_ask = ask_size - self._last_ask_vol
        else:
            delta_ask = -self._last_ask_vol

        self._current_ofi += delta_bid - delta_ask

        self._last_bid = bid
        self._last_bid_vol = bid_size
        self._last_ask = ask
        self._last_ask_vol = ask_size

    def flush_second(self, timestamp: datetime) -> _FeatureSnapshot:
        """Flush the current second and compute features."""
        import numpy as np

        self._ofi_buffer.append(self._current_ofi)
        self._trade_count_buffer.append(self._trades_this_second)

        # OFI z-score against a *lagged* baseline — exclude the most recent
        # baseline_lag_seconds so a sustained program cannot inflate its own
        # baseline. Without the lag the z-score peaks at program onset and
        # decays back toward zero within ~25s, blinding the detector to exactly
        # the sustained regimes it exists to catch.
        # While the lagged slice has < 10 samples (post-reset), fall back to
        # the un-lagged buffer — otherwise the lag pins z at 0.0 for roughly
        # baseline_lag_seconds after every reset, and BOCPD learns a tight zero
        # distribution then sees real z (a manufactured change-point).
        # Self-contamination is irrelevant that early.
        ofi_zscore = 0.0
        baseline = list(self._ofi_buffer)
        if self._baseline_lag > 0:
            lagged = baseline[: -self._baseline_lag]
            if len(lagged) >= 10:
                baseline = lagged
        if len(baseline) >= 10:
            mean = float(np.mean(baseline))
            std = float(np.std(baseline))
            if std > 0:
                ofi_zscore = (self._current_ofi - mean) / std

        # BI z-score
        self._bi_buffer.append(self._current_bi)
        bi_zscore = 0.0
        if len(self._bi_buffer) >= 10:
            arr = list(self._bi_buffer)
            mean = float(np.mean(arr))
            std = float(np.std(arr))
            if std > 0:
                bi_zscore = (self._current_bi - mean) / std

        # Trade intensity z-score
        ti = float(self._trades_this_second)
        ti_zscore = 0.0
        if len(self._trade_count_buffer) >= 10:
            arr = list(self._trade_count_buffer)
            mean = float(np.mean(arr))
            std = float(np.std(arr))
            if std > 0:
                ti_zscore = (self._trades_this_second - mean) / std

        snap = _FeatureSnapshot(
            timestamp=timestamp,
            ofi=self._current_ofi,
            ofi_zscore=ofi_zscore,
            bi_zscore=bi_zscore,
            ti_zscore=ti_zscore,
            trade_intensity=ti,
        )

        # Reset second accumulators
        self._current_ofi = 0.0
        self._trades_this_second = 0

        return snap


class DetectionManager:
    """Hybrid detection manager: threshold + BOCPD confirmation.

    - Threshold: fast trigger based on z-score persistence
    - BOCPD: probabilistic change-point detection
    - Combined: high confidence when both agree
    """

    def __init__(self, event_bus: EventBus, config: BuySellConfig | None = None) -> None:
        self.event_bus = event_bus
        self.config = config or BuySellConfig()
        self.feature_engine = FeatureEngine(self.config)
        # Meta-order concentration on the live trade path. Defaults carry the
        # GC tick (0.10); concentration is a confidence modifier only, so its
        # parameters intentionally do not live in BuySellConfig.
        self._clusterer = MetaOrderClusterer(
            ConcentrationConfig(
                window_seconds=self.config.tape_window_seconds,
                price_anchor="last",
                close_on_opposite=False,
            )
        )

        self._current_regime: Regime = Regime.NEUTRAL
        self._regime_since: datetime | None = None
        self._regime_volume: int = 0
        # Most recent instrument passed to check_detection. reset_session has no
        # instrument argument (its three call sites are session-boundary hooks),
        # so the terminal RESET event reports the live contract via this.
        self._last_instrument: str = ""
        # Wall-clock of the last emitted event for the active regime (initial
        # detection included). Gates the re-confirmation refractory so a
        # persistent program re-emits no closer than reconfirmation_interval_s.
        self._last_emit_ts: datetime | None = None
        # Directional trigger uses an M-of-N rule over a sliding window of
        # combined_z values, rather than a strict-consecutive counter — a real
        # program is noisy second-to-second, so strict-consecutive is far too
        # fragile. Termination is M-of-N over the same window (a single
        # flicker second must not keep a dead regime alive, nor reset the
        # count); the BuySellConfig invariant guarantees trigger and
        # termination counts cannot both be satisfied by one window.
        self._window_size = max(1, self.config.consecutive_intervals)
        self._trigger_count = max(
            1, round(self._window_size * self.config.min_active_fraction)
        )
        self._z_window: deque[float] = deque(maxlen=self._window_size)

        self._recent_detections: deque[ProgramDetectionEvent] = deque(maxlen=50)
        self._seconds_elapsed: int = 0
        self._bocpd_ofi_buffer: deque[float] = deque(
            maxlen=max(1, self.config.ofi_smoothing_window)
        )
        # Signed trade tape over the last tape_window_seconds: +volume for
        # BUY-side trades, -volume for SELL. OFI is book-pressure (BBO
        # deltas), so a mere pause in selling can z-spike positive in a
        # downtrend; the tape is the executed-flow corroboration for any
        # directional detection.
        self._tape_window: deque[tuple[datetime, int]] = deque()
        self._cusum_buy = 0.0
        self._cusum_sell = 0.0
        self._cusum_seconds = 0

        from .bocpd import BOCPD
        self._bocpd = BOCPD(
            hazard_rate=self.config.lambda_hazard,
            threshold=self.config.bocpd_threshold,
            prior_beta=self.config.bocpd_prior_beta,
            max_run_length=self.config.bocpd_max_run_length_seconds,
        )

    def on_trade(self, trade: TradeEvent) -> None:
        self.feature_engine.on_trade(trade)
        self._regime_volume += trade.volume
        signed = trade.volume if trade.side == Side.BUY else -trade.volume
        self._tape_window.append((trade.exchange_timestamp, signed))
        self._clusterer.observe(
            side=trade.side,
            price=trade.price,
            volume=trade.volume,
            timestamp=trade.exchange_timestamp,
        )

    def on_bbo_update(self, bid: float, bid_size: int, ask: float, ask_size: int) -> None:
        self.feature_engine.on_bbo_update(bid, bid_size, ask, ask_size)

    def on_book_update(self, order_book: "OrderBook") -> None:
        self.feature_engine.on_book_update(order_book)

    def check_detection(
        self, instrument: str, timestamp: datetime,
    ) -> ProgramDetectionEvent | None:
        """Called every second. Flushes features and checks for regime change."""
        ts = timestamp
        self._last_instrument = instrument
        self._prune_tape(ts)
        self._seconds_elapsed += 1
        if self._seconds_elapsed <= self.config.warm_up_seconds:
            self.feature_engine.flush_second(ts)  # Keep buffering features
            if self._seconds_elapsed == self.config.warm_up_seconds:
                self._bocpd.reset()  # Fresh start with calibrated baseline
            return None  # Suppress detection during warm-up

        snap = self.feature_engine.flush_second(ts)

        # Threshold detection — OFI drives direction; BI confirms it.
        #
        # Rationale: an additive formula (0.7*ofi_z + 0.3*bi_z) creates a
        # structural negative bias in gold futures because resting ask liquidity
        # typically exceeds bid liquidity, making BI persistently negative.
        # That negative drag makes the combined_z breach -2.0 (SELL) far more
        # easily than +2.0 (BUY), which causes the algorithm to only output
        # SELL_PROGRAM and NEUTRAL.
        #
        # Fix: OFI z-score sets the direction and magnitude.  BI acts as a
        # symmetric confidence modifier — same-sign agreement boosts confidence
        # by up to 30%; opposite-sign disagreement dampens it by up to 30%.
        # BI is capped at ±3σ to prevent outlier book prints from dominating.
        z = snap.ofi_zscore
        bi_z = snap.bi_zscore
        ti_z = snap.ti_zscore
        if z != 0.0 and bi_z != 0.0:
            bi_agreement = (z > 0) == (bi_z > 0)
            bi_magnitude = min(abs(bi_z), 3.0) / 3.0
            modifier = 1.0 + 0.3 * bi_magnitude * (1 if bi_agreement else -1)
            combined_z = z * max(0.7, modifier)
        else:
            combined_z = z
        # Trade intensity: elevated activity boosts, quiet dampens (up to ±15%)
        if ti_z > 1.0:
            ti_boost = min((ti_z - 1.0) / 2.0, 1.0) * 0.15
            combined_z *= 1.0 + ti_boost
        elif ti_z < -1.0:
            ti_dampen = min((abs(ti_z) - 1.0) / 2.0, 1.0) * 0.15
            combined_z *= 1.0 - ti_dampen
        # M-of-N directional trigger: count how many of the last
        # ``consecutive_intervals`` seconds breached ±threshold and fire when
        # that count reaches ``_trigger_count``. This tolerates the noisy dips
        # a real program produces, which a strict-consecutive counter cannot.
        self._z_window.append(combined_z)
        clipped_z = max(
            -self.config.cusum_z_clip,
            min(self.config.cusum_z_clip, combined_z),
        )
        self._cusum_buy = max(
            0.0,
            self._cusum_buy + clipped_z - self.config.cusum_drift_k,
        )
        self._cusum_sell = max(
            0.0,
            self._cusum_sell - clipped_z - self.config.cusum_drift_k,
        )
        if combined_z < 0:
            self._cusum_buy = 0.0
        elif combined_z > 0:
            self._cusum_sell = 0.0
        self._cusum_seconds += 1

        cusum_regime = Regime.NEUTRAL
        if self._cusum_seconds >= self.config.cusum_min_seconds:
            if (
                self._cusum_buy >= self.config.cusum_trigger_h
                and self._cusum_buy > self._cusum_sell
            ):
                cusum_regime = Regime.BUY_PROGRAM
            elif (
                self._cusum_sell >= self.config.cusum_trigger_h
                and self._cusum_sell > self._cusum_buy
            ):
                cusum_regime = Regime.SELL_PROGRAM

        zt = self.config.zscore_threshold
        buy_count = sum(1 for v in self._z_window if v > zt)
        sell_count = sum(1 for v in self._z_window if v < -zt)
        neutral_count = sum(
            1 for v in self._z_window if abs(v) < self.config.neutral_threshold
        )

        new_regime = self._current_regime

        # BUY program detection
        if (
            buy_count >= self._trigger_count
            and buy_count > sell_count
            and self._current_regime != Regime.BUY_PROGRAM
        ):
            new_regime = Regime.BUY_PROGRAM

        # SELL program detection
        elif (
            sell_count >= self._trigger_count
            and sell_count > buy_count
            and self._current_regime != Regime.SELL_PROGRAM
        ):
            new_regime = Regime.SELL_PROGRAM

        # Termination — M-of-N over the same window: a dead regime goes mostly
        # quiet, but interleaved flicker seconds must not reset the count the
        # way a consecutive counter would (zombie-regime risk)
        elif (
            neutral_count >= self.config.termination_intervals
            and self._current_regime != Regime.NEUTRAL
        ):
            new_regime = Regime.NEUTRAL

        threshold_triggered = new_regime != self._current_regime

        # BOCPD confirms transitions/turning points. CUSUM above owns sustained
        # sub-threshold directional pressure during a developing grind.
        bocpd_input = self._smoothed_bocpd_input(snap.ofi_zscore)
        change_detected, change_prob = self._bocpd.update(bocpd_input)
        # Direction magnitude floor: a change-point whose |smoothed z| is
        # below bocpd_direction_min_zscore has an indeterminate direction.
        # Leaving bocpd_regime NEUTRAL here degrades a coincident threshold
        # trigger from HYBRID to THRESHOLD (threshold evidence alone) instead
        # of asserting hybrid confirmation off a bare sign.
        bocpd_regime = Regime.NEUTRAL
        if change_detected and abs(bocpd_input) >= self.config.bocpd_direction_min_zscore:
            if bocpd_input > 0:
                bocpd_regime = Regime.BUY_PROGRAM
            elif bocpd_input < 0:
                bocpd_regime = Regime.SELL_PROGRAM

        bocpd_triggered = (
            bocpd_regime != Regime.NEUTRAL
            and bocpd_regime != self._current_regime
        )
        cusum_triggered = (
            cusum_regime != Regime.NEUTRAL
            and cusum_regime != self._current_regime
        )

        # Determine method and final regime. Threshold and cumulative evidence
        # outrank a stale BOCPD label; exact M-of-N ties are ineligible.
        if threshold_triggered and bocpd_triggered and new_regime == bocpd_regime:
            method = "HYBRID"
            final_regime = new_regime
        elif threshold_triggered and cusum_triggered and new_regime == cusum_regime:
            method = "HYBRID"
            final_regime = new_regime
        elif threshold_triggered:
            method = "THRESHOLD"
            final_regime = new_regime
        elif cusum_triggered:
            method = "CUMULATIVE"
            final_regime = cusum_regime
        elif bocpd_triggered:
            method = "BOCPD"
            final_regime = bocpd_regime
        else:
            return self._maybe_reconfirm(instrument, snap, buy_count, sell_count, timestamp=ts)

        opposite_agreement = (
            threshold_triggered
            and cusum_triggered
            and final_regime == new_regime == cusum_regime
            and final_regime != Regime.NEUTRAL
        )
        return self._emit_detection(
            instrument,
            final_regime,
            snap,
            method,
            change_prob,
            timestamp=ts,
            opposite_agreement=opposite_agreement,
        )

    def _maybe_reconfirm(
        self,
        instrument: str,
        snap: _FeatureSnapshot,
        buy_count: int,
        sell_count: int,
        *,
        timestamp: datetime,
    ) -> ProgramDetectionEvent | None:
        """Emit a CONTINUING detection while an active regime keeps confirming.

        Fires only when the active regime is non-NEUTRAL, its own side still
        breaches at >= trigger_count this window, and the refractory has
        elapsed. The emission preserves regime state (duration/volume keep
        accumulating); a gate-rejected attempt leaves _last_emit_ts unchanged
        so the next second retries, biasing messages toward strong seconds.
        """
        if self._current_regime == Regime.BUY_PROGRAM:
            side_count = buy_count
            opposite_count = sell_count
        elif self._current_regime == Regime.SELL_PROGRAM:
            side_count = sell_count
            opposite_count = buy_count
        else:
            return None
        if side_count < self._trigger_count or side_count <= opposite_count:
            return None
        if self._last_emit_ts is not None:
            elapsed = (timestamp - self._last_emit_ts).total_seconds()
            if elapsed < self.config.reconfirmation_interval_seconds:
                return None
        return self._emit_detection(
            instrument,
            self._current_regime,
            snap,
            method="THRESHOLD",
            reconfirmation=True,
            sample_count_override=side_count,
            timestamp=timestamp,
        )

    def _smoothed_bocpd_input(self, ofi_zscore: float) -> float:
        self._bocpd_ofi_buffer.append(ofi_zscore)
        return sum(self._bocpd_ofi_buffer) / len(self._bocpd_ofi_buffer)

    def _prune_tape(self, now: datetime) -> None:
        """Drop tape entries older than tape_window_seconds (trade clock)."""
        cutoff = now - timedelta(seconds=self.config.tape_window_seconds)
        while self._tape_window and self._tape_window[0][0] < cutoff:
            self._tape_window.popleft()

    def _tape_dominance(self) -> tuple[int, float]:
        """Net signed tape volume and dominance ratio |net|/gross.

        Ratio is 0.0 when the window holds no volume (gross == 0).
        """
        net = 0
        gross = 0
        for _, signed in self._tape_window:
            net += signed
            gross += abs(signed)
        ratio = abs(net) / gross if gross > 0 else 0.0
        return net, ratio

    def _emit_detection(
        self,
        instrument: str,
        regime: Regime,
        snap: _FeatureSnapshot,
        method: str = "THRESHOLD",
        change_prob: float = 0.0,
        *,
        timestamp: datetime,
        reconfirmation: bool = False,
        sample_count_override: int | None = None,
        opposite_agreement: bool = False,
    ) -> ProgramDetectionEvent | None:
        now = timestamp
        duration = 0.0
        if self._regime_since:
            duration = max(0.0, (now - self._regime_since).total_seconds())

        # Persistence floor — a dead regime may terminate immediately, while
        # an inside-floor directional flip needs multi-second CUSUM evidence.
        if (
            self._current_regime != Regime.NEUTRAL
            and regime != Regime.NEUTRAL
            and regime != self._current_regime
            and self._regime_since is not None
            and duration < self.config.min_regime_duration_seconds
        ):
            reversal_score = (
                self._cusum_buy
                if regime == Regime.BUY_PROGRAM
                else self._cusum_sell
            )
            strong_cumulative_reversal = (
                reversal_score >= 1.25 * self.config.cusum_trigger_h
            )
            if not strong_cumulative_reversal and not opposite_agreement:
                logger.debug(
                    "Regime change suppressed: %s→%s after %.0fs "
                    "(floor=%ds, cusum=%.2f)",
                    self._current_regime.value,
                    regime.value,
                    duration,
                    self.config.min_regime_duration_seconds,
                    reversal_score,
                )
                return None

        # Confidence modifier chain, in order:
        #   base confidence -> HYBRID x1.2 -> tape dampen/veto -> HHI
        #   concentration -> method-specific quality gate.
        if regime == Regime.NEUTRAL:
            confidence = min(1.0, duration / 60.0)
        elif method == "BOCPD":
            confidence = min(1.0, change_prob)
        elif method == "CUMULATIVE":
            score = (
                self._cusum_buy
                if regime == Regime.BUY_PROGRAM
                else self._cusum_sell
            )
            confidence = min(
                1.0,
                0.75 * score / self.config.cusum_trigger_h,
            )
        else:
            if regime == Regime.BUY_PROGRAM:
                breaches = [v for v in self._z_window if v > self.config.zscore_threshold]
            else:
                breaches = [-v for v in self._z_window if v < -self.config.zscore_threshold]
            extra_slots = max(1, self._window_size - self._trigger_count)
            coverage = max(
                0.0,
                min(1.0, (len(breaches) - self._trigger_count) / extra_slots),
            )
            clipped_median = (
                median(min(v, self.config.cusum_z_clip) for v in breaches)
                if breaches
                else 0.0
            )
            magnitude = min(
                1.0,
                clipped_median
                / max(self.config.zscore_threshold, self.config.cusum_z_clip),
            )
            confidence = min(1.0, 0.75 + 0.15 * coverage + 0.10 * magnitude)

        # Apply HYBRID boost
        if method == "HYBRID":
            confidence = min(1.0, confidence * 1.2)

        # Trade-tape corroboration — directional regimes only; NEUTRAL
        # terminations must never reach this gate.
        if regime != Regime.NEUTRAL:
            net, ratio = self._tape_dominance()
            indeterminate = ratio < self.config.tape_min_ratio
            disagrees = not indeterminate and (
                net < 0 if regime == Regime.BUY_PROGRAM else net > 0
            )
            if method in {"BOCPD", "CUMULATIVE"}:
                # An evidence-poor method needs corroborating tape: hard-veto
                # on disagreement or indeterminate tape.
                if disagrees or indeterminate:
                    logger.debug(
                        "%s-only %s vetoed by tape (net=%d, ratio=%.3f)",
                        method,
                        regime.value,
                        net,
                        ratio,
                    )
                    return None
            elif disagrees:
                # THRESHOLD/HYBRID: dampen on disagreement only — absence of
                # tape evidence is not disagreement.
                confidence *= 0.7

        # Flow-concentration modifier — a single dominant meta-order on the
        # regime side (high HHI) corroborates a real program and boosts
        # confidence; diffuse flow (low HHI) dampens it. HHI == 0.0 means the
        # window lacks enough directional volume to judge, so skip the modifier.
        flow_concentration = 0.0
        meta_order_top_share = 0.0
        if regime in (Regime.BUY_PROGRAM, Regime.SELL_PROGRAM):
            side = Side.BUY if regime == Regime.BUY_PROGRAM else Side.SELL
            flow_concentration = self._clusterer.concentration(side, now=now)
            if flow_concentration != 0.0:
                meta_order_top_share = self._clusterer.top_share(side, now=now)
                low = self.config.concentration_low
                high = self.config.concentration_high
                weight = self.config.concentration_weight
                norm = max(-1.0, min(1.0, (flow_concentration - low) / (high - low) * 2 - 1))
                confidence = min(1.0, confidence * (1 + weight * norm))

        # Method-specific quality gate — BOCPD-only detections lack threshold
        # corroboration and must clear a higher bar.
        gate = (
            self.config.confidence_gate_bocpd
            if method == "BOCPD"
            else self.config.confidence_gate
        )
        if confidence < gate:
            return None

        # Window heuristic: until the regime persistence floor is met,
        # treat the detection as a 2-minute tactical/session read; after the
        # floor passes, escalate to the configured floor as the structural
        # confirmation window. ``classify_horizon`` maps these to
        # TACTICAL/SESSION/STRUCTURAL automatically.
        #
        # ``duration`` is measured from the PREVIOUS regime's ``_regime_since``,
        # so an INITIAL non-NEUTRAL detection (a flip or a fresh onset after
        # NEUTRAL) must NOT inherit the prior regime's age — a brand-new program
        # is a single detection window, not a 3600s structural read. Pin its
        # window to the detection window. Re-confirmations keep accumulating
        # against the live regime (horizon escalates as it persists), and
        # NEUTRAL terminations keep the duration so the window reads as "the
        # program ran N seconds".
        detection_window_s = float(self.config.consecutive_intervals)
        confirmation_window_s = max(
            detection_window_s, float(self.config.min_regime_duration_seconds)
        )
        initial_detection = (
            regime != Regime.NEUTRAL and not reconfirmation and regime != self._current_regime
        )
        if initial_detection:
            effective_window_s = detection_window_s
        else:
            effective_window_s = max(detection_window_s, duration)
            if duration >= self.config.min_regime_duration_seconds:
                effective_window_s = max(effective_window_s, confirmation_window_s)
        # An initial detection is a brand-new program; ``duration`` here is the
        # PREVIOUS regime's age, so reporting it (or a fill_pct derived from it)
        # would contradict the detection-window horizon pinned just above. Zero
        # both. Re-confirmations and NEUTRAL terminations keep the accumulated
        # age, which is the program's real run length.
        if initial_detection:
            reported_duration = 0.0
            fill_pct = 0.0
        else:
            reported_duration = duration
            fill_pct = (
                min(1.0, duration / confirmation_window_s)
                if confirmation_window_s > 0
                else 1.0
            )
        if sample_count_override is not None:
            sample_count = sample_count_override
        else:
            zt = self.config.zscore_threshold
            sample_count = max(
                sum(1 for v in self._z_window if v > zt),
                sum(1 for v in self._z_window if v < -zt),
                sum(1 for v in self._z_window if abs(v) < self.config.neutral_threshold),
            )
        # Re-confirmations carry previous_regime == regime as their marker, so a
        # consumer can distinguish a CONTINUING event from a regime change.
        previous_regime = regime if reconfirmation else self._current_regime
        event = ProgramDetectionEvent(
            instrument=instrument,
            timestamp=now,
            regime=regime,
            confidence=confidence,
            method=method,
            cumulative_volume=self._regime_volume,
            duration_seconds=reported_duration,
            ofi_zscore=snap.ofi_zscore,
            previous_regime=previous_regime,
            signal_horizon=classify_horizon(effective_window_s),
            window_seconds=round(effective_window_s, 2),
            sample_count=sample_count,
            age_seconds=0.0,
            window_fill_pct=round(fill_pct, 4),
            flow_concentration=flow_concentration,
            meta_order_top_share=meta_order_top_share,
        )

        # Re-confirmations preserve regime state — duration and cumulative
        # volume keep accumulating against the live regime. Only an initial
        # detection or a termination resets these. The persistence floor is
        # bypassed structurally (regime == current_regime for a re-confirmation),
        # so no explicit floor exception is needed.
        if not reconfirmation:
            self._current_regime = regime
            self._regime_since = now
            self._regime_volume = 0
            if regime == Regime.NEUTRAL:
                self._cusum_buy = 0.0
                self._cusum_sell = 0.0
        # Updated on EVERY successful emission for the active regime (initial
        # detection included) so the re-confirmation refractory measures from
        # the most recent message, not regime onset.
        self._last_emit_ts = now
        self._recent_detections.append(event)
        self.event_bus.publish_sync(event)

        logger.info(
            "Program detection: %s %s (confidence=%.2f, z=%.2f)",
            regime.value,
            instrument,
            event.confidence,
            snap.ofi_zscore,
        )
        return event

    def mark_warm(self) -> None:
        """Bypass the remaining warm-up gate after successful replay seeding."""
        self._seconds_elapsed = max(self._seconds_elapsed, self.config.warm_up_seconds)

    def reset_session(self, now: datetime | None = None) -> None:
        """Reset all state for session boundary, reconnect, or contract roll.

        When a non-NEUTRAL regime is active at reset, emit a terminal NEUTRAL
        event BEFORE clearing state so an active program never vanishes
        silently (contract roll, daily 21:00 reset, feed reconnect). The event
        is built directly — it bypasses _emit_detection's persistence floor,
        confidence/tape gates and state-reset entirely — with confidence 1.0
        because we KNOW the program ended (we ended it), which also keeps it
        above main.py's 0.6 broadcast gate for young regimes.
        """
        if now is None:
            now = datetime.now(timezone.utc)
        if self._current_regime != Regime.NEUTRAL:
            duration = 0.0
            if self._regime_since is not None:
                duration = max(0.0, (now - self._regime_since).total_seconds())
            event = ProgramDetectionEvent(
                instrument=self._last_instrument,
                timestamp=now,
                regime=Regime.NEUTRAL,
                confidence=1.0,
                method="RESET",
                cumulative_volume=self._regime_volume,
                duration_seconds=duration,
                ofi_zscore=0.0,
                previous_regime=self._current_regime,
                signal_horizon=classify_horizon(duration),
                window_seconds=round(duration, 2),
                sample_count=0,
                age_seconds=0.0,
                window_fill_pct=1.0,
            )
            self.event_bus.publish_sync(event)
            logger.info(
                "Program terminated by reset: %s after %.0fs",
                self._current_regime.value,
                duration,
            )
        self.feature_engine = FeatureEngine(self.config)
        self._current_regime = Regime.NEUTRAL
        self._regime_since = None
        self._regime_volume = 0
        self._last_emit_ts = None
        self._z_window.clear()
        self._recent_detections.clear()
        self._seconds_elapsed = 0
        self._bocpd_ofi_buffer.clear()
        self._tape_window.clear()
        self._cusum_buy = 0.0
        self._cusum_sell = 0.0
        self._cusum_seconds = 0
        self._bocpd.reset()
        self._clusterer.reset()
        logger.info("Buy/sell program detection reset")

    async def get_current_state(self, instrument: str, now: datetime) -> dict:
        """Get current program regime state for context engine."""
        ts = now
        duration = 0.0
        if self._regime_since is not None:
            duration = (ts - self._regime_since).total_seconds()
        duration = max(0.0, duration)
        floor = max(1.0, float(self.config.min_regime_duration_seconds))
        flow_concentration = 0.0
        meta_order_top_share = 0.0
        if self._current_regime in (Regime.BUY_PROGRAM, Regime.SELL_PROGRAM):
            side = Side.BUY if self._current_regime == Regime.BUY_PROGRAM else Side.SELL
            flow_concentration = self._clusterer.concentration(side, now=ts)
            meta_order_top_share = self._clusterer.top_share(side, now=ts)
        last = self._recent_detections[-1] if self._recent_detections else None
        return {
            "instrument": instrument,
            "regime": self._current_regime.value,
            "since": self._regime_since.isoformat() if self._regime_since else None,
            "cumulative_volume": self._regime_volume,
            "duration_seconds": round(duration, 2),
            "signal_horizon": classify_horizon(duration).value,
            "window_seconds": round(duration, 2),
            "window_fill_pct": round(min(1.0, duration / floor), 4),
            "flow_concentration": flow_concentration,
            "meta_order_top_share": meta_order_top_share,
            "last_detection_confidence": last.confidence if last else None,
            "last_detection_method": last.method if last else None,
            "last_detection_ofi_zscore": last.ofi_zscore if last else None,
        }
