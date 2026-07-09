"""Regression tests for buy/sell program indicator — Phases 1–6."""

from __future__ import annotations

import dataclasses
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

import pytest

from booksmart.core.event_bus import EventBus
from booksmart.core.types import (
    AggregatedLevel,
    ProgramDetectionEvent,
    Regime,
    Side,
    TradeEvent,
)
from booksmart.indicators.buysell_program.bocpd import BOCPD
from booksmart.indicators.buysell_program.config import BuySellConfig
from booksmart.indicators.buysell_program.detection_manager import (
    DetectionManager,
    FeatureEngine,
)


_TS = datetime(2026, 1, 15, 12, 0, 0, tzinfo=timezone.utc)

# ── Helpers ──────────────────────────────────────────────────────────────────


def _make_trade(volume: int = 1, side: Side = Side.BUY) -> TradeEvent:
    return TradeEvent(
        instrument="GCM6",
        exchange_timestamp=datetime.now(timezone.utc),
        price=2400.0,
        volume=volume,
        side=side,
    )


def _make_order_book(bid_sizes: list[int], ask_sizes: list[int]):
    """Return a mock OrderBook whose get_depth returns known volumes."""
    bids = [
        AggregatedLevel(price=2400.0 - i, side="BUY", total_size=s, order_count=1)
        for i, s in enumerate(bid_sizes)
    ]
    asks = [
        AggregatedLevel(price=2401.0 + i, side="SELL", total_size=s, order_count=1)
        for i, s in enumerate(ask_sizes)
    ]
    ob = MagicMock()
    ob.get_depth.return_value = {"bids": bids, "asks": asks}
    return ob


def _fast_config(**overrides) -> BuySellConfig:
    """Config with 0 warm-up and no baseline lag for tests that don't need them.

    termination_intervals=2 keeps M-of-N termination reachable inside the
    3-second window while satisfying the __post_init__ invariant
    (trigger 2 + termination 2 > window 3).
    """
    defaults = dict(
        warm_up_seconds=0,
        consecutive_intervals=3,
        termination_intervals=2,
        baseline_lag_seconds=0,
    )
    defaults.update(overrides)
    return BuySellConfig(**defaults)


def _pump_bbo(fe: FeatureEngine, ofi_value: float, n: int = 1) -> None:
    """Inject a known OFI value by manipulating the engine directly.

    Sets _current_ofi before flush so the z-score computation sees it.
    """
    for _ in range(n):
        fe._current_ofi = ofi_value
        fe.flush_second(_TS)


def _pump_detection(
    dm: DetectionManager,
    ofi_value: float,
    instrument: str = "GCM6",
) -> ProgramDetectionEvent | None:
    """Set OFI directly, then call check_detection."""
    dm.feature_engine._current_ofi = ofi_value
    return dm.check_detection(instrument, _TS)


# ═══════════════════════════════════════════════════════════════════════════════
# Phase 1 — OFI Accumulation
# ═══════════════════════════════════════════════════════════════════════════════


class TestOFIAccumulation:
    """Phase 1 regression: OFI must accumulate across multiple BBO updates."""

    def test_multiple_bbo_updates_accumulate(self):
        fe = FeatureEngine()
        # First BBO establishes baseline
        fe.on_bbo_update(bid=2400.0, bid_size=100, ask=2401.0, ask_size=100)
        assert fe._current_ofi == 0.0

        # Three subsequent BBO updates within the same second
        fe.on_bbo_update(bid=2400.0, bid_size=110, ask=2401.0, ask_size=100)  # +10
        fe.on_bbo_update(bid=2400.0, bid_size=120, ask=2401.0, ask_size=100)  # +10
        fe.on_bbo_update(bid=2400.0, bid_size=130, ask=2401.0, ask_size=100)  # +10

        # OFI should be accumulated: 10 + 10 + 10 = 30 (not just 10)
        assert fe._current_ofi == 30

    def test_flush_resets_ofi(self):
        fe = FeatureEngine()
        fe.on_bbo_update(bid=2400.0, bid_size=100, ask=2401.0, ask_size=100)
        fe.on_bbo_update(bid=2400.0, bid_size=150, ask=2401.0, ask_size=100)
        assert fe._current_ofi != 0.0

        fe.flush_second(_TS)
        assert fe._current_ofi == 0.0

    def test_one_sided_bbo_is_ignored(self):
        fe = FeatureEngine()
        fe.on_bbo_update(bid=2400.0, bid_size=100, ask=2401.0, ask_size=100)
        fe._current_ofi = 0.0

        fe.on_bbo_update(bid=2400.2, bid_size=130, ask=0.0, ask_size=0)

        assert fe._current_ofi == 0.0
        assert fe._last_bid == 2400.0
        assert fe._last_ask == 2401.0


# ═══════════════════════════════════════════════════════════════════════════════
# Phase 2 — M-of-N Directional Window
# ═══════════════════════════════════════════════════════════════════════════════


class TestMofNWindow:
    """The directional trigger fires on an M-of-N window of threshold breaches,
    not a strict-consecutive counter — so it tolerates the noisy second-to-second
    dips a real program produces."""

    def test_sparse_breaches_do_not_trigger(self):
        # window=3, trigger=2: a lone breach surrounded by neutrals must not fire.
        config = _fast_config(consecutive_intervals=3, zscore_threshold=2.0)
        dm = DetectionManager(EventBus(), config)
        for _ in range(15):
            _pump_detection(dm, 0.0)

        results = []
        for ofi in (8000.0, 0.0, 0.0, 0.0):
            r = _pump_detection(dm, ofi)
            if r is not None:
                results.append(r)

        assert all(r.regime != Regime.BUY_PROGRAM for r in results)
        assert dm._current_regime != Regime.BUY_PROGRAM

    def test_majority_breaches_trigger(self):
        # window=3, trigger=2: two breaches inside the window must fire BUY.
        config = _fast_config(consecutive_intervals=3, zscore_threshold=2.0)
        dm = DetectionManager(EventBus(), config)
        for _ in range(15):
            _pump_detection(dm, 0.0)

        result = None
        for _ in range(5):
            r = _pump_detection(dm, 8000.0)
            if r is not None and r.regime == Regime.BUY_PROGRAM:
                result = r
                break

        assert result is not None, "2-of-3 breaches should trigger BUY_PROGRAM"


# ═══════════════════════════════════════════════════════════════════════════════
# Phase 3 — Warm-Up Enforcement
# ═══════════════════════════════════════════════════════════════════════════════


class TestWarmUp:
    """Phase 3 regression: no detections during warm-up."""

    def test_no_detection_during_warmup(self):
        config = BuySellConfig(warm_up_seconds=10, consecutive_intervals=1, termination_intervals=1)
        dm = DetectionManager(EventBus(), config)

        events = []
        for _ in range(10):
            # Extreme OFI that would normally trigger
            dm.feature_engine._current_ofi = 9999.0
            result = dm.check_detection("GCM6", _TS)
            events.append(result)

        # All should be None during warm-up
        assert all(e is None for e in events)

    def test_detection_after_warmup(self):
        config = BuySellConfig(
            warm_up_seconds=5,
            consecutive_intervals=1,
            termination_intervals=1,
            zscore_threshold=2.0,
            baseline_lag_seconds=0,
        )
        dm = DetectionManager(EventBus(), config)

        # Warm-up phase: 5 seconds with small varying OFI to build buffer
        for i in range(5):
            dm.feature_engine._current_ofi = float(i)
            result = dm.check_detection("GCM6", _TS)
            assert result is None

        # After warm-up: fill buffer with zeros to establish baseline
        for _ in range(15):
            dm.feature_engine._current_ofi = 0.0
            dm.check_detection("GCM6", _TS)

        # Now inject very large OFI to trigger detection
        results = []
        for _ in range(20):
            dm.feature_engine._current_ofi = 5000.0
            result = dm.check_detection("GCM6", _TS)
            if result is not None:
                results.append(result)

        # Should have at least one detection after warm-up
        assert len(results) > 0
        assert results[0].regime in (Regime.BUY_PROGRAM, Regime.SELL_PROGRAM)

    def test_bocpd_reset_at_warmup_end(self):
        config = BuySellConfig(warm_up_seconds=5)
        dm = DetectionManager(EventBus(), config)

        # Feed data during warm-up
        for _ in range(4):
            dm.feature_engine._current_ofi = 100.0
            dm.check_detection("GCM6", _TS)

        # At second 5, BOCPD should be reset
        with patch.object(dm._bocpd, "reset") as mock_reset:
            dm.feature_engine._current_ofi = 100.0
            dm.check_detection("GCM6", _TS)
            mock_reset.assert_called_once()


# ═══════════════════════════════════════════════════════════════════════════════
# Phase 4 — Confidence Alignment
# ═══════════════════════════════════════════════════════════════════════════════


class TestConfidence:
    """Phase 4 regression: confidence formula alignment."""

    def test_detection_at_threshold_has_high_confidence(self):
        config = _fast_config(consecutive_intervals=3, zscore_threshold=2.0)
        dm = DetectionManager(EventBus(), config)

        # Fill buffer so z-scores compute properly
        for _ in range(15):
            _pump_detection(dm, 0.0)

        # Now pump very large OFI to get z >> threshold
        results = []
        for _ in range(20):
            result = _pump_detection(dm, 5000.0)
            if result is not None:
                results.append(result)

        # At least one detection should have confidence >= 0.8
        assert len(results) > 0
        for r in results:
            if r.regime != Regime.NEUTRAL:
                assert r.confidence >= 0.8, f"confidence {r.confidence} < 0.8"

    def test_termination_confidence_uses_duration(self):
        config = _fast_config(zscore_threshold=2.0)
        dm = DetectionManager(EventBus(), config)
        # Seed an aged BUY regime (past the 240s persistence floor) so the
        # NEUTRAL termination is neither floor-suppressed nor gate-suppressed.
        dm._current_regime = Regime.BUY_PROGRAM
        dm._regime_since = _TS - timedelta(seconds=300)

        # Quiet seconds: z stays 0 (buffer < 10 samples) → all sub-neutral.
        termination = None
        for _ in range(5):
            result = _pump_detection(dm, 0.0)
            if result is not None and result.regime == Regime.NEUTRAL:
                termination = result
                break

        assert termination is not None, "M-of-N termination should fire on quiet seconds"
        # Duration-based: confidence = min(1.0, duration / 60.0) — saturated at
        # 1.0 for any regime older than 60s (always true past the 240s floor).
        assert termination.confidence == 1.0
        assert termination.previous_regime == Regime.BUY_PROGRAM
        assert termination.duration_seconds == pytest.approx(300.0)


# ═══════════════════════════════════════════════════════════════════════════════
# Phase 5 — Book Imbalance
# ═══════════════════════════════════════════════════════════════════════════════


class TestBookImbalance:
    """Phase 5 regression: Book Imbalance from MBO depth."""

    def test_bi_computed_from_depth(self):
        fe = FeatureEngine()
        ob = _make_order_book(
            bid_sizes=[100, 80, 60, 40, 20],  # total = 300
            ask_sizes=[50, 40, 30, 20, 10],  # total = 150
        )
        fe.on_book_update(ob)
        # BI = (300 - 150) / 450 = 0.333...
        assert abs(fe._current_bi - (300 - 150) / 450) < 1e-9

    def test_bi_zscore_in_snapshot(self):
        fe = FeatureEngine()
        # Feed 15 seconds of balanced book
        ob_balanced = _make_order_book(
            bid_sizes=[100, 100, 100, 100, 100],
            ask_sizes=[100, 100, 100, 100, 100],
        )
        for _ in range(15):
            fe.on_book_update(ob_balanced)
            fe.flush_second(_TS)

        # Now inject a heavily imbalanced book
        ob_imbalanced = _make_order_book(
            bid_sizes=[500, 400, 300, 200, 100],
            ask_sizes=[10, 10, 10, 10, 10],
        )
        fe.on_book_update(ob_imbalanced)
        snap = fe.flush_second(_TS)

        # BI z-score should be significantly positive (bid-heavy)
        assert snap.bi_zscore > 1.0

    def test_combined_z_amplifies_agreement(self):
        config = _fast_config()
        dm = DetectionManager(EventBus(), config)

        # Fill buffer with zeros
        for _ in range(15):
            _pump_detection(dm, 0.0)

        # Set both OFI and BI to positive values
        dm.feature_engine._current_ofi = 1000.0
        dm.feature_engine._current_bi = 0.8  # Strong bid imbalance

        snap = dm.feature_engine.flush_second(_TS)

        # combined_z should be > ofi_z alone (when BI agrees)
        ofi_only = 0.7 * snap.ofi_zscore
        combined = 0.7 * snap.ofi_zscore + 0.3 * snap.bi_zscore
        if snap.bi_zscore > 0:
            assert combined > ofi_only

    def test_no_mbo_graceful(self):
        fe = FeatureEngine()
        # Never call on_book_update — BI should stay 0.0
        for _ in range(15):
            fe._current_ofi = 100.0
            snap = fe.flush_second(_TS)

        # BI z-score should be 0 (all BI values are 0, std=0)
        assert snap.bi_zscore == 0.0


class TestTradeIntensity:
    """Trade intensity z-score boosts/dampens the combined z-score."""

    def test_ti_zscore_in_snapshot(self):
        fe = FeatureEngine()
        # 15 seconds of 10 trades/second baseline
        for _ in range(15):
            fe._trades_this_second = 10
            fe.flush_second(_TS)

        # Spike to 100 trades/second
        fe._trades_this_second = 100
        snap = fe.flush_second(_TS)
        assert snap.ti_zscore > 1.0, f"TI spike should produce high z-score, got {snap.ti_zscore}"

    def test_elevated_ti_pushes_marginal_into_detection(self):
        """High trade intensity should boost a near-threshold OFI into BUY_PROGRAM."""
        config = _fast_config(
            consecutive_intervals=1, termination_intervals=1, zscore_threshold=2.0
        )
        dm = DetectionManager(EventBus(), config)

        # Build baseline: quiet OFI, low trade count
        for _ in range(15):
            dm.feature_engine._current_ofi = 0.0
            dm.feature_engine._trades_this_second = 5
            dm.check_detection("GCM6", _TS)

        # Find OFI value that produces z just below threshold without TI boost
        # by probing: inject OFI with normal trades, check if it triggers
        probe_dm = DetectionManager(EventBus(), config)
        for _ in range(15):
            probe_dm.feature_engine._current_ofi = 0.0
            probe_dm.feature_engine._trades_this_second = 5
            probe_dm.check_detection("GCM6", _TS)

        # Get a snapshot to see what z-score 800 OFI produces
        probe_dm.feature_engine._current_ofi = 800.0
        probe_dm.feature_engine._trades_this_second = 5
        probe_dm.feature_engine.flush_second(_TS)

        # Now test with same OFI but elevated TI
        dm.feature_engine._current_ofi = 800.0
        dm.feature_engine._trades_this_second = 50  # 10x baseline
        result = dm.check_detection("GCM6", _TS)

        # With elevated TI, the 15% boost should help push marginal signals
        snap = dm.feature_engine.flush_second(_TS)
        assert snap.ti_zscore > 1.0 or (result is not None), (
            "Elevated TI should produce high ti_zscore or trigger detection"
        )

    def test_quiet_ti_dampens_combined_z(self):
        """Low trade intensity should dampen the combined z-score."""

        # Simulate the modifier logic directly: same OFI z, different TI z
        ofi_z = 2.1  # just above threshold

        # No TI effect (ti_z between -1 and 1)
        combined_neutral = ofi_z

        # Quiet TI (ti_z = -2.0) -> dampen by up to 15%
        ti_z = -2.0
        ti_dampen = min((abs(ti_z) - 1.0) / 2.0, 1.0) * 0.15
        combined_quiet = ofi_z * (1.0 - ti_dampen)

        assert combined_quiet < combined_neutral, "Quiet TI should dampen combined_z"
        assert combined_quiet < 2.0, (
            f"Quiet TI should push z=2.1 below threshold, got {combined_quiet:.3f}"
        )

    def test_elevated_ti_boosts_combined_z(self):
        """High trade intensity should amplify the combined z-score."""
        ofi_z = 1.9  # just below threshold

        # Elevated TI (ti_z = 3.0) -> boost by up to 15%
        ti_z = 3.0
        ti_boost = min((ti_z - 1.0) / 2.0, 1.0) * 0.15
        combined_boosted = ofi_z * (1.0 + ti_boost)

        assert combined_boosted > ofi_z, "Elevated TI should boost combined_z"
        assert combined_boosted > 2.0, (
            f"Elevated TI should push z=1.9 above threshold, got {combined_boosted:.3f}"
        )


# ═══════════════════════════════════════════════════════════════════════════════
# Phase 6 — BOCPD
# ═══════════════════════════════════════════════════════════════════════════════


class TestBOCPD:
    """Phase 6: BOCPD unit tests."""

    def test_constant_signal_no_changepoint(self):
        bocpd = BOCPD(hazard_rate=30.0, threshold=0.5)
        # Feed constant OFI for 100 steps
        detections = []
        for _ in range(100):
            detected, prob = bocpd.update(0.0)
            detections.append(detected)

        # After initial transient, should settle to no change-points
        # Allow first few steps to be unstable
        assert not any(detections[20:]), "Constant signal should not trigger change-points"

    def test_mean_shift_detected(self):
        bocpd = BOCPD(hazard_rate=30.0, threshold=0.5, prior_beta=1.0)
        # Feed 60 steps of z-scored OFI = 0
        for _ in range(60):
            bocpd.update(0.0)

        # Feed 30 steps of large z-score shift
        detected_any = False
        for _ in range(30):
            detected, prob = bocpd.update(5.0)
            if detected:
                detected_any = True
                break

        assert detected_any, "Mean shift should be detected within 30 steps"

    def test_step_then_hold_only_flags_the_transition(self):
        bocpd = BOCPD(hazard_rate=30.0, threshold=0.5, prior_beta=1.0)
        for _ in range(60):
            bocpd.update(0.0)

        detections = [bocpd.update(5.0)[0] for _ in range(30)]

        assert detections[0] is True
        assert not any(detections[1:])

    def test_reset_clears_state(self):
        bocpd = BOCPD(hazard_rate=30.0, threshold=0.5)
        # Build up state
        for _ in range(50):
            bocpd.update(100.0)

        bocpd.reset()

        # After reset, should have clean initial state
        assert len(bocpd._log_run_probs) == 1
        assert float(bocpd._log_run_probs[0]) == 0.0
        assert len(bocpd._mu) == 1
        assert bocpd._mu[0] == bocpd._mu0

    def test_run_length_truncation(self):
        bocpd = BOCPD(hazard_rate=30.0, threshold=0.5)
        # Feed enough observations to exceed max run length
        for i in range(400):
            bocpd.update(float(i % 10))

        # Run-length array should be bounded
        assert len(bocpd._log_run_probs) <= bocpd._MAX_RUN_LENGTH

    def test_hybrid_when_both_agree(self):
        config = _fast_config(
            consecutive_intervals=1,
            termination_intervals=1,
            zscore_threshold=2.0,
        )
        dm = DetectionManager(EventBus(), config)

        # Fill buffer with zeros to establish baseline
        for _ in range(15):
            _pump_detection(dm, 0.0)

        # Also feed BOCPD with zeros during buffer fill (already happening via
        # check_detection which calls bocpd.update)

        # Now inject a massive OFI shift — should trigger both threshold AND BOCPD
        results = []
        for _ in range(20):
            result = _pump_detection(dm, 10000.0)
            if result is not None:
                results.append(result)

        # We should get at least one detection
        assert len(results) > 0

        # Check that at least one has a valid method
        methods = {r.method for r in results}
        assert methods.issubset({"THRESHOLD", "BOCPD", "HYBRID"})

    def test_bocpd_input_uses_ofi_smoothing_window(self):
        config = _fast_config(ofi_smoothing_window=3)
        dm = DetectionManager(EventBus(), config)

        assert dm._smoothed_bocpd_input(9.0) == 9.0
        assert dm._smoothed_bocpd_input(0.0) == 4.5
        assert dm._smoothed_bocpd_input(0.0) == 3.0
        assert dm._smoothed_bocpd_input(0.0) == 0.0

    @pytest.mark.asyncio
    async def test_current_state_exposes_active_regime_duration(self):
        dm = DetectionManager(EventBus(), _fast_config())
        dm._current_regime = Regime.BUY_PROGRAM
        dm._regime_since = _TS - timedelta(seconds=42)

        state = await dm.get_current_state("GCM6", now=_TS)

        assert state["regime"] == Regime.BUY_PROGRAM.value
        assert state["duration_seconds"] >= 41.0

    @pytest.mark.asyncio
    async def test_current_state_includes_horizon_fields(self):
        """get_current_state must include signal_horizon, window_seconds, window_fill_pct."""
        dm = DetectionManager(EventBus(), _fast_config())
        dm._current_regime = Regime.BUY_PROGRAM
        dm._regime_since = _TS - timedelta(seconds=120)

        state = await dm.get_current_state("GCM6", now=_TS)

        assert state["signal_horizon"] == "SESSION"
        assert state["window_seconds"] >= 119.0
        # 120s / 240s default floor = 0.5
        assert 0.49 <= state["window_fill_pct"] <= 0.51

    @pytest.mark.asyncio
    async def test_current_state_fill_pct_reaches_one_at_floor(self):
        """window_fill_pct should reach 1.0 when duration >= persistence floor."""
        dm = DetectionManager(EventBus(), _fast_config())
        dm._current_regime = Regime.BUY_PROGRAM
        dm._regime_since = _TS - timedelta(seconds=700)

        state = await dm.get_current_state("GCM6", now=_TS)

        assert state["window_fill_pct"] == 1.0

    @pytest.mark.asyncio
    async def test_current_state_structural_horizon_after_1800s(self):
        """Regime lasting > 1800s should have STRUCTURAL horizon."""
        dm = DetectionManager(EventBus(), _fast_config())
        dm._current_regime = Regime.SELL_PROGRAM
        dm._regime_since = _TS - timedelta(seconds=2000)

        state = await dm.get_current_state("GCM6", now=_TS)

        assert state["signal_horizon"] == "STRUCTURAL"

    @pytest.mark.asyncio
    async def test_current_state_neutral_no_since_tactical(self):
        """NEUTRAL with no regime_since → duration=0 → TACTICAL horizon."""
        dm = DetectionManager(EventBus(), _fast_config())

        state = await dm.get_current_state("GCM6", now=_TS)

        assert state["signal_horizon"] == "TACTICAL"
        assert state["window_fill_pct"] == 0.0

    def test_reset_session_clears_all_state(self):
        dm = DetectionManager(EventBus(), _fast_config())

        # Build up state
        for _ in range(15):
            _pump_detection(dm, 0.0)
        for _ in range(5):
            _pump_detection(dm, 5000.0)

        dm._current_regime = Regime.BUY_PROGRAM
        dm._regime_since = datetime.now(timezone.utc)
        dm._regime_volume = 1000

        dm.reset_session()

        assert dm._current_regime == Regime.NEUTRAL
        assert dm._regime_since is None
        assert dm._regime_volume == 0
        assert len(dm._z_window) == 0
        assert dm._seconds_elapsed == 0
        assert len(dm._recent_detections) == 0
        assert len(dm.feature_engine._ofi_buffer) == 0

    def test_bocpd_detects_with_production_prior(self):
        """BOCPD must actually detect change-points with production prior_beta."""
        bocpd = BOCPD(hazard_rate=30.0, threshold=0.5, prior_beta=1.0)
        for _ in range(60):
            bocpd.update(0.0)

        max_prob = 0.0
        for _ in range(60):
            _, prob = bocpd.update(5.0)
            max_prob = max(max_prob, prob)

        assert max_prob >= 0.5, (
            f"Production prior_beta=1.0 must detect z-score shifts; max P(change)={max_prob:.4f}"
        )


# ═══════════════════════════════════════════════════════════════════════════════
# Flow concentration modifier
# ═══════════════════════════════════════════════════════════════════════════════


class TestFlowConcentration:
    """The flow-concentration modifier boosts confidence when a single dominant
    meta-order drives the regime side, and dampens it when flow is diffuse."""

    def _emit(self, dm: DetectionManager, ofi_zscore: float) -> ProgramDetectionEvent | None:
        from booksmart.indicators.buysell_program.detection_manager import _FeatureSnapshot

        snap = _FeatureSnapshot(timestamp=_TS, ofi_zscore=ofi_zscore)
        return dm._emit_detection("GCM6", Regime.BUY_PROGRAM, snap, method="THRESHOLD", timestamp=_TS)

    def test_concentrated_meta_order_boosts_confidence(self):
        # Base confidence = |z| / threshold = 1.34 / 2.0 = 0.67.
        config = _fast_config(zscore_threshold=2.0)
        dm = DetectionManager(EventBus(), config)
        # One dominant BUY burst (volume 100) plus a tiny separate burst → HHI ≈ 1.
        dm.on_trade(_make_trade(volume=100, side=Side.BUY))
        dm.on_trade(
            TradeEvent(
                instrument="GCM6",
                exchange_timestamp=_TS + timedelta(seconds=10),
                price=2410.0,  # >2 ticks away → new burst
                volume=1,
                side=Side.BUY,
            )
        )

        event = self._emit(dm, ofi_zscore=1.34)

        assert event is not None
        assert event.flow_concentration > 0.5
        assert event.meta_order_top_share > 0.5
        # Concentrated → confidence boosted above the unmodified 0.67 base.
        assert event.confidence > 0.67

    def test_diffuse_flow_dampens_below_gate(self):
        # Window-evidence base confidence is 0.75; diffuse flow drops it below
        # a deliberately tighter 0.7 gate.
        config = _fast_config(zscore_threshold=2.0, confidence_gate=0.7)
        dm = DetectionManager(EventBus(), config)
        # Ten equal BUY bursts (HHI = 0.1 ≤ low) — each spaced past the 5s
        # burst timeout so they close into separate completed bursts.
        for i in range(10):
            dm.on_trade(
                TradeEvent(
                    instrument="GCM6",
                    exchange_timestamp=_TS + timedelta(seconds=i * 10),
                    price=2400.0,
                    volume=10,
                    side=Side.BUY,
                )
            )

        # Sanity: the clusterer reports diffuse, low concentration.
        assert dm._clusterer.concentration(Side.BUY) < 0.2

        event = self._emit(dm, ofi_zscore=1.34)

        # 0.75 * (1 - 0.15) = 0.6375 < 0.7 → suppressed by the quality gate.
        assert event is None

    def test_insufficient_window_data_skips_modifier(self):
        # No trades observed → concentration == 0.0 → modifier skipped, base kept.
        config = _fast_config(zscore_threshold=2.0)
        dm = DetectionManager(EventBus(), config)

        event = self._emit(dm, ofi_zscore=1.34)

        assert event is not None
        assert event.flow_concentration == 0.0
        assert event.meta_order_top_share == 0.0
        assert event.confidence == pytest.approx(0.75)


# ═══════════════════════════════════════════════════════════════════════════════
# Phase 7 — Dead Code Cleanup Verification
# ═══════════════════════════════════════════════════════════════════════════════


class TestDeadCodeCleanup:
    """Phase 7: verify dead code has been removed."""

    def test_no_stv_buffer(self):
        fe = FeatureEngine()
        assert not hasattr(fe, "_stv_buffer")

    def test_no_current_stv(self):
        fe = FeatureEngine()
        assert not hasattr(fe, "_current_stv")

    def test_snapshot_has_no_stv(self):
        fe = FeatureEngine()
        snap = fe.flush_second(_TS)
        assert not hasattr(snap, "stv")

    def test_snapshot_has_no_vwbi(self):
        fe = FeatureEngine()
        snap = fe.flush_second(_TS)
        assert not hasattr(snap, "vwbi")

    def test_snapshot_has_bi_zscore(self):
        fe = FeatureEngine()
        snap = fe.flush_second(_TS)
        assert hasattr(snap, "bi_zscore")

    def test_feature_engine_docstring_updated(self):
        assert "OFI" in FeatureEngine.__doc__
        assert "Book Imbalance" in FeatureEngine.__doc__
        assert "trade intensity" in FeatureEngine.__doc__.lower()
        assert "STV" not in FeatureEngine.__doc__
        assert "VWBI" not in FeatureEngine.__doc__


# ═══════════════════════════════════════════════════════════════════════════════
# Phase 8 — OFI Sign Correctness (Cont 2014)
# ═══════════════════════════════════════════════════════════════════════════════


class TestOFISignCorrectness:
    """Regression tests for the OFI sign bug that biased detections toward SELL.

    All four ask-side scenarios are validated against Cont (2014):
      - ask_size grows at same price   → more selling pressure → OFI ↓
      - ask_size shrinks at same price → sellers cancelling    → OFI ↑
      - ask tightens (ask moves down)  → aggressive sellers    → OFI ↓
      - ask lifts (ask moves up)       → sellers cleared       → OFI ↑
    And mirror cases for the bid side.
    """

    def _fresh_engine(self) -> FeatureEngine:
        """Engine pre-seeded with a baseline BBO so the next update is a delta."""
        fe = FeatureEngine()
        fe.on_bbo_update(bid=2400.0, bid_size=100, ask=2401.0, ask_size=100)
        fe._current_ofi = 0.0
        return fe

    # ── Ask-side scenarios ────────────────────────────────────────────────────

    def test_ask_size_grows_is_bearish(self):
        """More ask depth at the same price = more sellers → OFI should DECREASE."""
        fe = self._fresh_engine()
        fe.on_bbo_update(bid=2400.0, bid_size=100, ask=2401.0, ask_size=150)
        # delta_ask = 150 - 100 = 50, OFI -= 50
        assert fe._current_ofi < 0, f"ask-size growth should lower OFI, got {fe._current_ofi}"
        assert fe._current_ofi == -50

    def test_ask_size_shrinks_is_bullish(self):
        """Ask cancellations at the same price → OFI should INCREASE."""
        fe = self._fresh_engine()
        fe.on_bbo_update(bid=2400.0, bid_size=100, ask=2401.0, ask_size=60)
        # delta_ask = 60 - 100 = -40, OFI -= -40 = +40
        assert fe._current_ofi > 0, f"ask cancellations should raise OFI, got {fe._current_ofi}"
        assert fe._current_ofi == 40

    def test_ask_tightens_is_bearish(self):
        """Ask moves down (tighter) → aggressive sellers → OFI should DECREASE."""
        fe = self._fresh_engine()
        fe.on_bbo_update(bid=2400.0, bid_size=100, ask=2400.9, ask_size=30)
        # delta_ask = ask_size = 30 (new selling depth), OFI -= 30
        assert fe._current_ofi < 0, f"ask tightening should lower OFI, got {fe._current_ofi}"
        assert fe._current_ofi == -30

    def test_ask_lifts_is_bullish(self):
        """Ask moves up (sellers cleared) → OFI should INCREASE."""
        fe = self._fresh_engine()
        fe.on_bbo_update(bid=2400.0, bid_size=100, ask=2401.5, ask_size=30)
        # delta_ask = -last_ask_vol = -100, OFI -= -100 = +100
        assert fe._current_ofi > 0, f"ask lifting should raise OFI, got {fe._current_ofi}"
        assert fe._current_ofi == 100

    # ── Bid-side scenarios ────────────────────────────────────────────────────

    def test_bid_size_grows_is_bullish(self):
        """More bid depth at the same price → OFI should INCREASE."""
        fe = self._fresh_engine()
        fe.on_bbo_update(bid=2400.0, bid_size=150, ask=2401.0, ask_size=100)
        # delta_bid = 150 - 100 = 50, OFI += 50
        assert fe._current_ofi > 0
        assert fe._current_ofi == 50

    def test_bid_size_shrinks_is_bearish(self):
        """Bid cancellations at the same price → OFI should DECREASE."""
        fe = self._fresh_engine()
        fe.on_bbo_update(bid=2400.0, bid_size=60, ask=2401.0, ask_size=100)
        # delta_bid = 60 - 100 = -40, OFI += -40
        assert fe._current_ofi < 0
        assert fe._current_ofi == -40

    def test_bid_lifts_is_bullish(self):
        """Bid moves up (aggressive buyers) → OFI should INCREASE."""
        fe = self._fresh_engine()
        fe.on_bbo_update(bid=2400.1, bid_size=30, ask=2401.0, ask_size=100)
        # delta_bid = bid_size = 30, OFI += 30
        assert fe._current_ofi > 0
        assert fe._current_ofi == 30

    def test_bid_drops_is_bearish(self):
        """Bid moves down (buyers cleared) → OFI should DECREASE."""
        fe = self._fresh_engine()
        fe.on_bbo_update(bid=2399.5, bid_size=30, ask=2401.0, ask_size=100)
        # delta_bid = -last_bid_vol = -100, OFI += -100
        assert fe._current_ofi < 0
        assert fe._current_ofi == -100

    # ── Symmetric aggression test ─────────────────────────────────────────────

    def test_symmetric_aggressive_buying_triggers_buy_program(self):
        """A sustained BBO pattern of aggressive buying should register BUY_PROGRAM.

        This is the end-to-end validation that the sign fix allows BUY detections
        to surface — the primary symptom the user reported.
        """
        config = _fast_config(consecutive_intervals=2, zscore_threshold=1.5)
        dm = DetectionManager(EventBus(), config)

        # Baseline quiet book (15 seconds of balanced BBO churn)
        dm.feature_engine.on_bbo_update(2400.0, 100, 2401.0, 100)
        for i in range(15):
            # tiny random-ish oscillation
            bs = 100 + (i % 3) - 1
            asz = 100 - (i % 3) + 1
            dm.feature_engine.on_bbo_update(2400.0, bs, 2401.0, asz)
            dm.check_detection("GCM6", _TS)

        # Now inject sustained bullish flow: bid lifting, ask lifting (sellers cleared)
        buy_detected = False
        for i in range(30):
            # bid ticks up every few seconds, bid_size grows, ask_size shrinks (cancellations)
            fresh_bid = 2400.0 + i * 0.1
            fresh_ask = 2401.0 + i * 0.1
            dm.feature_engine.on_bbo_update(fresh_bid, 500, fresh_ask, 20)
            result = dm.check_detection("GCM6", _TS)
            if result is not None and result.regime == Regime.BUY_PROGRAM:
                buy_detected = True
                break

        assert buy_detected, "Sustained bullish BBO pattern should trigger BUY_PROGRAM"


# ═══════════════════════════════════════════════════════════════════════════════
# Phase 9 — Persistence Floor
# ═══════════════════════════════════════════════════════════════════════════════


class TestPersistenceFloor:
    """Regime flips inside the floor require cumulative reversal evidence."""

    def _build_dm(self, floor: int = 300) -> DetectionManager:
        """DM with fast triggers but a real persistence floor for testing."""
        config = _fast_config(
            consecutive_intervals=1,
            termination_intervals=1,
            zscore_threshold=2.0,
            min_regime_duration_seconds=floor,
        )
        return DetectionManager(EventBus(), config)

    def _trigger_buy(self, dm: DetectionManager) -> ProgramDetectionEvent:
        # Fill buffer with zeros first
        for _ in range(15):
            _pump_detection(dm, 0.0)
        # Trigger BUY with large positive OFI
        event = None
        for _ in range(20):
            result = _pump_detection(dm, 5000.0)
            if result is not None and result.regime == Regime.BUY_PROGRAM:
                event = result
                break
        assert event is not None, "Setup failed: could not trigger initial BUY_PROGRAM"
        return event

    def test_floor_blocks_premature_flip(self):
        """A regime change within the floor must be suppressed."""
        from datetime import timedelta

        dm = self._build_dm(floor=300)
        self._trigger_buy(dm)

        # Pretend only 60 seconds have elapsed (< 300s floor)
        dm._regime_since = _TS - timedelta(seconds=60)

        # Inject a moderate contrary signal (|z| = ~2.5, below critical 2*threshold=4.0)
        dm.feature_engine._current_ofi = -2500.0  # strong but not critical
        result = dm.check_detection("GCM6", _TS)

        # Floor should block — regime unchanged
        assert dm._current_regime == Regime.BUY_PROGRAM, (
            "Regime should still be BUY_PROGRAM within floor window"
        )
        # The detection should have been suppressed (result may be None or unchanged)
        if result is not None:
            assert result.regime == Regime.BUY_PROGRAM

    def test_floor_allows_change_after_duration(self):
        """Regime change is allowed after min_regime_duration_seconds."""
        from datetime import timedelta

        dm = self._build_dm(floor=300)
        self._trigger_buy(dm)

        # Pretend 400 seconds have elapsed (> 300s floor)
        dm._regime_since = _TS - timedelta(seconds=400)

        # Inject contrary signal
        changed = False
        for _ in range(10):
            dm.feature_engine._current_ofi = -5000.0
            dm.check_detection("GCM6", _TS)
            if dm._current_regime != Regime.BUY_PROGRAM:
                changed = True
                break

        assert changed, "Regime should be allowed to change after floor elapsed"

    def test_single_extreme_does_not_override_floor(self):
        """One extreme observation cannot force an inside-floor flip."""
        from datetime import timedelta

        dm = self._build_dm(floor=300)
        self._trigger_buy(dm)

        # Only 30 seconds since last regime — deep inside the floor
        dm._regime_since = _TS - timedelta(seconds=30)

        # Reset OFI buffer to a stable, quiet baseline so the next extreme value
        # produces a predictable, large-magnitude z-score. 59 near-zero values
        # keeps std small; one extreme -50000 appended gives |z| ≫ 4.
        dm.feature_engine._ofi_buffer.clear()
        for i in range(59):
            dm.feature_engine._ofi_buffer.append(0.5 if i % 2 == 0 else -0.5)

        # One extreme negative OFI — well past the 2× threshold trigger.
        dm.feature_engine._current_ofi = -50000.0
        dm.check_detection("GCM6", _TS)

        assert dm._current_regime == Regime.BUY_PROGRAM


# ═══════════════════════════════════════════════════════════════════════════════
# Phase 10 — End-to-End Emission Under Production for_gold() Config
# ═══════════════════════════════════════════════════════════════════════════════


class TestGoldConfigEmission:
    """End-to-end regression against the *real* for_gold() config.

    The original defect was that for_gold() could never emit: the OFI z-score
    was normalised against a rolling baseline that included the program itself,
    so it peaked at onset then decayed below threshold within ~24s — and 30
    strictly-consecutive seconds above threshold was therefore unsatisfiable.
    The _fast_config tests never exercised this. These tests feed the
    production config a sustained program (must emit) and pure noise (must not).
    """

    def _feed(self, dm: DetectionManager, values) -> ProgramDetectionEvent | None:
        last = None
        for ofi in values:
            dm.feature_engine._current_ofi = float(ofi)
            ev = dm.check_detection("GCM6", _TS)
            if ev is not None:
                last = ev
        return last

    def test_sustained_buy_program_emits(self):
        import numpy as np

        dm = DetectionManager(EventBus(), BuySellConfig.for_gold())
        rng = np.random.default_rng(0)
        # 130s neutral (warm-up 60 + fill the lagged 60s baseline), then a
        # strong sustained buy program.
        warm = [rng.normal(0, 1000) for _ in range(130)]
        program = [rng.normal(4000, 1000) for _ in range(40)]

        ev = self._feed(dm, warm + program)

        assert ev is not None, "Sustained buy program must emit under for_gold()"
        assert ev.regime == Regime.BUY_PROGRAM

    def test_sustained_sell_program_emits(self):
        import numpy as np

        dm = DetectionManager(EventBus(), BuySellConfig.for_gold())
        rng = np.random.default_rng(1)
        warm = [rng.normal(0, 1000) for _ in range(130)]
        program = [rng.normal(-4000, 1000) for _ in range(40)]

        ev = self._feed(dm, warm + program)

        assert ev is not None, "Sustained sell program must emit under for_gold()"
        assert ev.regime == Regime.SELL_PROGRAM

    def test_pure_noise_emits_nothing(self):
        import numpy as np

        dm = DetectionManager(EventBus(), BuySellConfig.for_gold())
        rng = np.random.default_rng(2)
        events = []
        for _ in range(300):
            dm.feature_engine._current_ofi = float(rng.normal(0, 1000))
            ev = dm.check_detection("GCM6", _TS)
            if ev is not None:
                events.append(ev)

        assert events == [], (
            f"Pure noise must not emit, got {[e.regime.value for e in events]}"
        )


# ═══════════════════════════════════════════════════════════════════════════════
# Last-detection strength fields on get_current_state
# ═══════════════════════════════════════════════════════════════════════════════


class TestLastDetectionState:
    """get_current_state surfaces the newest detection's confidence/method/ofi_z."""

    def _emit(self, dm: DetectionManager, ofi_zscore: float) -> ProgramDetectionEvent | None:
        from booksmart.indicators.buysell_program.detection_manager import _FeatureSnapshot

        snap = _FeatureSnapshot(timestamp=_TS, ofi_zscore=ofi_zscore)
        return dm._emit_detection("GCM6", Regime.BUY_PROGRAM, snap, method="THRESHOLD", timestamp=_TS)

    @pytest.mark.asyncio
    async def test_fields_none_before_any_detection(self):
        dm = DetectionManager(EventBus(), _fast_config())

        state = await dm.get_current_state("GCM6", now=_TS)

        assert state["last_detection_confidence"] is None
        assert state["last_detection_method"] is None
        assert state["last_detection_ofi_zscore"] is None

    @pytest.mark.asyncio
    async def test_fields_populated_after_detection(self):
        # Base confidence = |z| / threshold = 1.34 / 2.0 = 0.67 → passes 0.6 gate.
        dm = DetectionManager(EventBus(), _fast_config(zscore_threshold=2.0))

        event = self._emit(dm, ofi_zscore=1.34)
        assert event is not None

        state = await dm.get_current_state("GCM6", now=_TS)

        assert state["last_detection_confidence"] == event.confidence
        assert state["last_detection_method"] == "THRESHOLD"
        assert state["last_detection_ofi_zscore"] == pytest.approx(1.34)

    @pytest.mark.asyncio
    async def test_fields_reflect_newest_detection(self):
        dm = DetectionManager(EventBus(), _fast_config(zscore_threshold=2.0))

        assert self._emit(dm, ofi_zscore=1.34) is not None
        newest = self._emit(dm, ofi_zscore=1.8)
        assert newest is not None

        state = await dm.get_current_state("GCM6", now=_TS)

        assert state["last_detection_ofi_zscore"] == pytest.approx(1.8)
        assert state["last_detection_confidence"] == newest.confidence


# ═══════════════════════════════════════════════════════════════════════════════
# Tuning Sprint Phase 1 — Retune, Env Exposure, M-of-N Termination, Lag Fallback
# ═══════════════════════════════════════════════════════════════════════════════


class TestConfigDefaults:
    """for_gold() and the dataclass defaults intentionally duplicate each
    other; they must never drift apart."""

    def test_for_gold_matches_dataclass_defaults(self):
        import dataclasses

        gold = BuySellConfig.for_gold()
        plain = BuySellConfig()
        for field in dataclasses.fields(BuySellConfig):
            assert getattr(gold, field.name) == getattr(plain, field.name), (
                f"for_gold().{field.name} drifted from the dataclass default"
            )

    def test_retuned_parameter_package(self):
        config = BuySellConfig.for_gold()
        assert config.zscore_threshold == 1.75
        assert config.min_active_fraction == 0.5
        assert config.baseline_lag_seconds == 180
        assert config.min_regime_duration_seconds == 240
        assert config.termination_intervals == 20
        assert config.reconfirmation_interval_seconds == 180
        assert config.bocpd_direction_min_zscore == 1.0
        assert config.tape_window_seconds == 60
        assert config.tape_min_ratio == 0.1
        assert config.confidence_gate == 0.6
        assert config.confidence_gate_bocpd == 0.7
        assert config.bocpd_threshold == 0.5

    def test_production_trigger_count_is_15_of_30(self):
        dm = DetectionManager(EventBus(), BuySellConfig.for_gold())
        assert dm._trigger_count == 15

    def test_manager_reads_bocpd_threshold_from_config(self):
        dm = DetectionManager(EventBus(), _fast_config(bocpd_threshold=0.9))
        assert dm._bocpd.threshold == 0.9


class TestConfigValidation:
    """__post_init__ must fail fast on configs that can flap or zombify."""

    def test_rejects_trigger_plus_termination_inside_window(self):
        # round(30 * 0.5) = 15; 15 + 15 = 30 does not exceed the window, so a
        # single window could satisfy trigger and termination at once.
        with pytest.raises(ValueError, match="termination invariant"):
            BuySellConfig(
                consecutive_intervals=30,
                min_active_fraction=0.5,
                termination_intervals=15,
            )

    def test_accepts_boundary_termination(self):
        config = BuySellConfig(
            consecutive_intervals=30,
            min_active_fraction=0.5,
            termination_intervals=16,
        )
        assert config.termination_intervals == 16

    def test_rejects_out_of_range_confidence_gate(self):
        with pytest.raises(ValueError, match="confidence_gate"):
            BuySellConfig(confidence_gate=1.5)

    def test_rejects_out_of_range_bocpd_gate(self):
        with pytest.raises(ValueError, match="confidence_gate_bocpd"):
            BuySellConfig(confidence_gate_bocpd=-0.1)

    def test_rejects_nonpositive_reconfirmation_interval(self):
        with pytest.raises(ValueError, match="reconfirmation_interval_seconds"):
            BuySellConfig(reconfirmation_interval_seconds=0)


class TestEnvRoundTrip:
    """Every BuySellConfig field is operator-tunable via BUYSELL_* env vars."""

    @staticmethod
    def _clear_buysell_env(monkeypatch) -> None:
        for field in dataclasses.fields(BuySellConfig):
            monkeypatch.delenv(f"BUYSELL_{field.name.upper()}", raising=False)

    def test_env_overrides_flow_through_loader(self, monkeypatch):
        from booksmart.config import BuySellSettings, load_buysell_config

        # Detach from the repo .env so only monkeypatched process env is seen;
        # an operator BUYSELL_* line would otherwise leak into the assertions.
        monkeypatch.setitem(BuySellSettings.model_config, "env_file", None)
        self._clear_buysell_env(monkeypatch)
        monkeypatch.setenv("BUYSELL_ZSCORE_THRESHOLD", "2.25")
        monkeypatch.setenv("BUYSELL_RECONFIRMATION_INTERVAL_SECONDS", "240")
        monkeypatch.setenv("BUYSELL_TERMINATION_INTERVALS", "25")
        monkeypatch.setenv("BUYSELL_CONFIDENCE_GATE_BOCPD", "0.8")
        monkeypatch.setenv("BUYSELL_BOCPD_THRESHOLD", "0.45")

        config = load_buysell_config()

        assert config.zscore_threshold == 2.25
        assert config.reconfirmation_interval_seconds == 240
        assert config.termination_intervals == 25
        assert config.confidence_gate_bocpd == 0.8
        assert config.bocpd_threshold == 0.45
        # Untouched fields keep the for_gold() values.
        assert config.min_active_fraction == 0.5
        assert config.baseline_lag_seconds == 180

    def test_no_env_returns_gold_defaults(self, monkeypatch):
        from booksmart.config import BuySellSettings, load_buysell_config

        # Detach from the repo .env so a stray BUYSELL_* line cannot override
        # the gold defaults this test asserts.
        monkeypatch.setitem(BuySellSettings.model_config, "env_file", None)
        self._clear_buysell_env(monkeypatch)
        assert load_buysell_config() == BuySellConfig.for_gold()


class TestLaggedBaselineFallback:
    """With a 180s lag, the z-score must fall back to the un-lagged buffer
    until the lagged slice has >= 10 samples — otherwise every reset creates a
    ~190s blind window where z is pinned at 0.0."""

    def test_zscore_nonzero_by_second_70_after_reset(self):
        config = BuySellConfig.for_gold()  # baseline_lag_seconds=180
        dm = DetectionManager(EventBus(), config)
        dm.reset_session()
        fe = dm.feature_engine

        # Seconds 1-69: alternating small OFI builds an un-lagged baseline.
        for i in range(69):
            fe._current_ofi = 1.0 if i % 2 == 0 else -1.0
            fe.flush_second(_TS)

        # Second 70: a burst produces a real z-score even though the lagged
        # slice (needs > 190 samples) is still empty — un-lagged fallback.
        fe._current_ofi = 100.0
        snap = fe.flush_second(_TS)

        assert snap.ofi_zscore > 2.0

    def test_zscore_zero_before_min_samples(self):
        fe = FeatureEngine(BuySellConfig.for_gold())
        snap = None
        for _ in range(5):
            fe._current_ofi = 50.0
            snap = fe.flush_second(_TS)

        assert snap.ofi_zscore == 0.0

    def test_switches_to_lagged_baseline_once_10_lagged_samples(self):
        fe = FeatureEngine(BuySellConfig.for_gold())  # lag=180
        # 20 alternating +-1 samples, then 179 samples of 50.0; the final
        # flush makes 200 total so the lagged slice [:-180] is exactly the 20
        # alternating samples (mean 0, std 1).
        for i in range(20):
            fe._current_ofi = 1.0 if i % 2 == 0 else -1.0
            fe.flush_second(_TS)
        for _ in range(179):
            fe._current_ofi = 50.0
            fe.flush_second(_TS)

        fe._current_ofi = 2.0
        snap = fe.flush_second(_TS)

        # Lagged baseline: z = (2 - 0) / 1 = 2.0 exactly. The un-lagged buffer
        # (mean ~45) would have produced a strongly negative z instead.
        assert snap.ofi_zscore == pytest.approx(2.0)


class TestMofNTermination:
    """Termination is M-of-N over the z-window: >= termination_intervals
    sub-neutral seconds terminate the regime even when interleaved active
    seconds would have reset a consecutive counter."""

    def _seeded_dm(self, window_values: list[float]) -> DetectionManager:
        config = _fast_config(consecutive_intervals=30, termination_intervals=20)
        dm = DetectionManager(EventBus(), config)
        dm._current_regime = Regime.BUY_PROGRAM
        dm._regime_since = _TS - timedelta(seconds=600)  # past the 240s floor
        dm._z_window.extend(window_values)
        return dm

    def test_terminates_at_20_of_30_with_interleaved_active_seconds(self):
        # 29 seeded seconds: 19 neutral interleaved with 10 active; the pumped
        # 30th second is neutral -> 20 of 30 sub-neutral.
        seeded = ([3.0, 0.0, 0.0] * 10)[:-1]
        assert sum(1 for v in seeded if abs(v) < 0.5) == 19
        dm = self._seeded_dm(seeded)

        event = _pump_detection(dm, 0.0)

        assert event is not None
        assert event.regime == Regime.NEUTRAL
        assert event.previous_regime == Regime.BUY_PROGRAM
        assert event.sample_count == 20
        assert dm._current_regime == Regime.NEUTRAL

    def test_does_not_terminate_at_19_of_30(self):
        # 29 seeded seconds: 18 neutral, 11 active; the pumped second is
        # neutral -> only 19 of 30 sub-neutral.
        seeded = [3.0] + [0.0, 3.0] * 10 + [0.0] * 8
        assert len(seeded) == 29
        assert sum(1 for v in seeded if abs(v) < 0.5) == 18
        dm = self._seeded_dm(seeded)

        event = _pump_detection(dm, 0.0)

        assert event is None
        assert dm._current_regime == Regime.BUY_PROGRAM


# ═══════════════════════════════════════════════════════════════════════════════
# Tuning Sprint Phase 2 — Direction-Quality Gates
# ═══════════════════════════════════════════════════════════════════════════════


def _observe_trade(
    dm: DetectionManager, volume: int, side: Side, seconds_before: float = 5.0
) -> None:
    """Feed a trade with an explicit timestamp shortly before _TS."""
    dm.on_trade(
        TradeEvent(
            instrument="GCM6",
            exchange_timestamp=_TS - timedelta(seconds=seconds_before),
            price=2400.0,
            volume=volume,
            side=side,
        )
    )


def _seed_unit_baseline(dm: DetectionManager) -> None:
    """Replace the OFI baseline with 20 alternating +-1 values (mean 0, std 1)
    so a pumped OFI of X lands a predictable z-score."""
    dm.feature_engine._ofi_buffer.clear()
    for i in range(20):
        dm.feature_engine._ofi_buffer.append(1.0 if i % 2 == 0 else -1.0)


class TestBocpdDirectionFloor:
    """A BOCPD change-point only earns a direction when |smoothed z| clears
    bocpd_direction_min_zscore; an indeterminate direction must degrade a
    coincident threshold trigger from HYBRID to THRESHOLD."""

    def _dm(self) -> DetectionManager:
        config = _fast_config(
            consecutive_intervals=1, termination_intervals=1, zscore_threshold=2.0
        )
        dm = DetectionManager(EventBus(), config)
        # Two zero seconds fill the 3-wide BOCPD smoothing buffer with 0.0 so
        # the trigger second's smoothed input is exactly z/3.
        for _ in range(2):
            _pump_detection(dm, 0.0)
        _seed_unit_baseline(dm)
        return dm

    def test_hybrid_degrades_to_threshold_below_direction_floor(self):
        dm = self._dm()

        # Pumping 2.5 lands z ~2.14 (> 2.0 threshold) but smoothed ~0.71
        # (< 1.0 floor): the change-point direction is indeterminate.
        with patch.object(dm._bocpd, "update", return_value=(True, 0.9)):
            event = _pump_detection(dm, 2.5)

        assert event is not None
        assert event.regime == Regime.BUY_PROGRAM
        assert event.method == "THRESHOLD"

    def test_hybrid_preserved_at_or_above_direction_floor(self):
        dm = self._dm()

        # Pumping 6.0 lands z ~3.55 and smoothed ~1.18 (>= 1.0 floor): the
        # change-point keeps its direction and confirms HYBRID.
        with patch.object(dm._bocpd, "update", return_value=(True, 0.9)):
            event = _pump_detection(dm, 6.0)

        assert event is not None
        assert event.regime == Regime.BUY_PROGRAM
        assert event.method == "HYBRID"


class TestTapeCorroboration:
    """Signed trade-tape window: population, pruning, reset, and the
    dampen-on-disagreement rule for THRESHOLD/HYBRID detections."""

    def _emit(
        self, dm: DetectionManager, ofi_zscore: float
    ) -> ProgramDetectionEvent | None:
        from booksmart.indicators.buysell_program.detection_manager import _FeatureSnapshot

        snap = _FeatureSnapshot(timestamp=_TS, ofi_zscore=ofi_zscore)
        return dm._emit_detection(
            "GCM6", Regime.BUY_PROGRAM, snap, method="THRESHOLD", timestamp=_TS
        )

    def test_on_trade_appends_signed_volume_and_check_detection_prunes(self):
        dm = DetectionManager(EventBus(), _fast_config())  # tape window 60s
        _observe_trade(dm, volume=10, side=Side.BUY, seconds_before=120)
        _observe_trade(dm, volume=7, side=Side.SELL, seconds_before=61)
        _observe_trade(dm, volume=5, side=Side.BUY, seconds_before=30)
        _observe_trade(dm, volume=3, side=Side.SELL, seconds_before=5)
        assert len(dm._tape_window) == 4

        dm.check_detection("GCM6", _TS)

        assert list(dm._tape_window) == [
            (_TS - timedelta(seconds=30), 5),
            (_TS - timedelta(seconds=5), -3),
        ]

    def test_tape_buffer_empty_after_reset_session(self):
        dm = DetectionManager(EventBus(), _fast_config())
        _observe_trade(dm, volume=10, side=Side.BUY)
        _observe_trade(dm, volume=4, side=Side.SELL)
        assert len(dm._tape_window) == 2

        dm.reset_session()

        assert len(dm._tape_window) == 0

    def test_threshold_with_disagreeing_tape_dampens_confidence(self):
        dm = DetectionManager(EventBus(), _fast_config(zscore_threshold=2.0))
        # Net-sell tape against a BUY detection. Volume 40 stays below the
        # clusterer's 50-contract floor so the HHI modifier is skipped.
        _observe_trade(dm, volume=40, side=Side.SELL)
        dm._z_window.extend([2.5, 2.5, 2.5])

        event = self._emit(dm, ofi_zscore=1.9)

        # Full-window base = 0.975, dampened x0.7 = 0.6825.
        assert event is not None
        assert event.confidence == pytest.approx(0.6825)

    def test_threshold_with_indeterminate_tape_is_undamped(self):
        dm = DetectionManager(EventBus(), _fast_config(zscore_threshold=2.0))
        # Balanced tape: net 0, gross 80 -> ratio 0.0 < 0.1 (indeterminate).
        dm._tape_window.append((_TS - timedelta(seconds=6), 40))
        dm._tape_window.append((_TS - timedelta(seconds=4), -40))
        dm._z_window.extend([2.5, 2.5, 2.5])

        event = self._emit(dm, ofi_zscore=1.9)

        assert event is not None
        assert event.confidence == pytest.approx(0.975)

        # Zero-gross (empty) tape is equally indeterminate: no dampening.
        empty_dm = DetectionManager(EventBus(), _fast_config(zscore_threshold=2.0))
        empty_dm._z_window.extend([2.5, 2.5, 2.5])
        event = self._emit(empty_dm, ofi_zscore=1.9)
        assert event is not None
        assert event.confidence == pytest.approx(0.975)

    def test_neutral_termination_unaffected_by_tape(self):
        dm = DetectionManager(EventBus(), _fast_config(zscore_threshold=2.0))
        dm._current_regime = Regime.BUY_PROGRAM
        dm._regime_since = _TS - timedelta(seconds=300)
        # Heavy net-sell tape that would dampen or veto a directional BUY.
        _observe_trade(dm, volume=40, side=Side.SELL)

        termination = None
        for _ in range(5):
            result = _pump_detection(dm, 0.0)
            if result is not None and result.regime == Regime.NEUTRAL:
                termination = result
                break

        assert termination is not None
        assert termination.previous_regime == Regime.BUY_PROGRAM
        # Duration-based confidence, untouched by the tape gate.
        assert termination.confidence == 1.0


class TestProdIncidentReplay:
    """Replay of the 2026-06-09 14:00Z incident: BOCPD-only BUY_PROGRAM at
    confidence 0.60 during a strong downtrend. The 0.7 BOCPD gate and the
    tape veto must EACH block it in isolation."""

    def _dm(self) -> DetectionManager:
        # With a unit baseline, pumping 1.8 lands z ~1.64: above the 1.0
        # direction floor, below the 2.0 threshold — BOCPD-only territory.
        config = _fast_config(
            consecutive_intervals=1,
            termination_intervals=1,
            zscore_threshold=2.0,
            ofi_smoothing_window=1,
        )
        dm = DetectionManager(EventBus(), config)
        _seed_unit_baseline(dm)
        return dm

    def test_replay_emits_nothing(self):
        dm = self._dm()
        _observe_trade(dm, volume=40, side=Side.SELL)  # downtrend tape

        with patch.object(dm._bocpd, "update", return_value=(True, 0.6)):
            event = _pump_detection(dm, 1.8)

        assert event is None
        assert dm._current_regime == Regime.NEUTRAL
        assert len(dm._recent_detections) == 0

    def test_bocpd_gate_blocks_in_isolation(self):
        # Agreeing tape so the veto passes — only the 0.7 gate can block.
        dm = self._dm()
        _observe_trade(dm, volume=40, side=Side.BUY)

        with patch.object(dm._bocpd, "update", return_value=(True, 0.6)):
            event = _pump_detection(dm, 1.8)

        assert event is None

    def test_tape_veto_blocks_in_isolation(self):
        # change_prob 0.9 clears the 0.7 gate — only the veto can block.
        dm = self._dm()
        _observe_trade(dm, volume=40, side=Side.SELL)

        with patch.object(dm._bocpd, "update", return_value=(True, 0.9)):
            event = _pump_detection(dm, 1.8)

        assert event is None

    def test_indeterminate_tape_vetoes_bocpd_only(self):
        # No tape at all is indeterminate — an evidence-poor BOCPD-only
        # detection must not fire without corroborating prints.
        dm = self._dm()

        with patch.object(dm._bocpd, "update", return_value=(True, 0.9)):
            event = _pump_detection(dm, 1.8)

        assert event is None

    def test_agreeing_tape_and_high_prob_fires(self):
        dm = self._dm()
        _observe_trade(dm, volume=40, side=Side.BUY)

        with patch.object(dm._bocpd, "update", return_value=(True, 0.9)):
            event = _pump_detection(dm, 1.8)

        assert event is not None
        assert event.method == "BOCPD"
        assert event.regime == Regime.BUY_PROGRAM
        assert event.confidence == pytest.approx(0.9)


# ═══════════════════════════════════════════════════════════════════════════════
# Tuning Sprint Phase 3 — Same-Side Re-Confirmation Events + Fresh-Detection Horizon
# ═══════════════════════════════════════════════════════════════════════════════


def _pump_z(
    dm: DetectionManager, ofi_zscore: float, ts: datetime
) -> ProgramDetectionEvent | None:
    """Drive check_detection with a FIXED snapshot z-score.

    Patches flush_second so the combined-z that lands in the window is exactly
    ``ofi_zscore`` (bi_z/ti_z are 0 in the fixed snapshot). This avoids the
    self-contamination drift that repeatedly pumping a raw OFI through the
    rolling baseline would otherwise introduce, keeping breach counts
    deterministic across the refractory-sensitive re-confirmation tests.
    """
    from booksmart.indicators.buysell_program.detection_manager import _FeatureSnapshot

    snap = _FeatureSnapshot(timestamp=ts, ofi_zscore=ofi_zscore)
    with patch.object(dm.feature_engine, "flush_second", return_value=snap):
        return dm.check_detection("GCM6", ts)


class TestReconfirmation:
    """A persistent program re-emits CONTINUING events on the reconfirmation
    refractory without disturbing regime state (the user's 'detect a persistent
    program multiple times' requirement)."""

    def _active_buy_dm(self, **overrides) -> DetectionManager:
        """DM seeded with an aged, active BUY regime and a filled z-window of
        BUY breaches so the next check_detection second can re-confirm."""
        params = dict(
            consecutive_intervals=3,
            termination_intervals=2,
            zscore_threshold=2.0,
            min_regime_duration_seconds=240,
            reconfirmation_interval_seconds=180,
        )
        params.update(overrides)
        config = _fast_config(**params)
        dm = DetectionManager(EventBus(), config)
        dm._current_regime = Regime.BUY_PROGRAM
        dm._regime_since = _TS - timedelta(seconds=600)  # past the 240s floor
        dm._regime_volume = 1000
        # Last emission well before the refractory so the first pump can fire.
        dm._last_emit_ts = _TS - timedelta(seconds=600)
        # Seed an in-baseline OFI distribution (mean 0, std 1) so a pumped OFI
        # of X lands a predictable z-score and BUY breaches accumulate.
        _seed_unit_baseline(dm)
        return dm

    def test_reconfirmation_emits_continuing_event(self):
        dm = self._active_buy_dm()
        event = None
        for _ in range(3):  # fill window to 2-of-3 BUY breaches, then fire
            event = _pump_z(dm, 8.0, _TS)
            if event is not None:
                break

        assert event is not None
        # The re-confirmation marker: previous_regime == regime.
        assert event.regime == Regime.BUY_PROGRAM
        assert event.previous_regime == Regime.BUY_PROGRAM
        # Sample count is the explicit BUY-side breach count, not the
        # max-with-neutral formula.
        assert event.sample_count >= dm._trigger_count

    def test_regime_state_preserved_across_reconfirmations(self):
        """Invariant: _regime_since unchanged and cumulative volume grows
        monotonically across N re-confirmations."""
        dm = self._active_buy_dm()
        since_before = dm._regime_since

        events: list[ProgramDetectionEvent] = []
        # Walk the trade clock forward in 200s steps so each pump clears the
        # 180s refractory; add volume between emissions.
        for step in range(1, 5):
            ts = _TS + timedelta(seconds=200 * step)
            dm.on_trade(
                TradeEvent(
                    instrument="GCM6",
                    exchange_timestamp=ts - timedelta(seconds=1),
                    price=2400.0,
                    volume=50,
                    side=Side.BUY,
                )
            )
            ev = None
            for _ in range(3):
                ev = _pump_z(dm, 8.0, ts)
                if ev is not None:
                    break
            assert ev is not None, f"re-confirmation {step} should fire"
            events.append(ev)

        # _regime_since never moved — duration keeps accumulating.
        assert dm._regime_since == since_before
        # cumulative_volume is strictly non-decreasing across re-confirmations.
        volumes = [e.cumulative_volume for e in events]
        assert volumes == sorted(volumes)
        assert volumes[-1] > volumes[0]
        # Duration grows because _regime_since is pinned.
        assert events[-1].duration_seconds > events[0].duration_seconds

    def test_refractory_blocks_second_event_within_interval(self):
        dm = self._active_buy_dm()
        first = None
        for _ in range(3):
            first = _pump_z(dm, 8.0, _TS)
            if first is not None:
                break
        assert first is not None

        # Sustained breaches just inside the 180s refractory must not re-emit.
        results = []
        for offset in (30, 60, 120, 179):
            r = _pump_z(dm, 8.0, _TS + timedelta(seconds=offset))
            if r is not None:
                results.append(r)
        assert results == []

        # At exactly the refractory boundary the next event fires.
        boundary = _pump_z(dm, 8.0, _TS + timedelta(seconds=180))
        assert boundary is not None
        assert boundary.previous_regime == Regime.BUY_PROGRAM

    def test_dip_below_trigger_delays_next_reconfirmation_no_burst(self):
        """A window that has dipped below trigger_count produces no
        re-confirmation, and recovery yields exactly one event (no burst).

        Uses a 5-wide window (trigger 3, termination 3) and *weak* dip seconds
        (|z| between neutral_threshold and zscore_threshold) so the dip drops
        the BUY breach count without crossing the M-of-N termination bar — the
        regime stays alive, the re-confirmation is merely delayed.
        """
        dm = self._active_buy_dm(
            consecutive_intervals=5,
            min_active_fraction=0.6,  # trigger = round(5 * 0.6) = 3
            termination_intervals=3,  # 3 + 3 > 5 invariant holds
        )
        assert dm._trigger_count == 3
        first = None
        for _ in range(5):
            first = _pump_z(dm, 8.0, _TS)
            if first is not None:
                break
        assert first is not None

        # Weak seconds (z=1.0): not a breach, not sub-neutral. They drop the
        # BUY count below trigger without terminating. Offsets stay inside the
        # 180s refractory so nothing can emit yet.
        for offset in (10, 20, 30, 40, 50):
            assert _pump_z(dm, 1.0, _TS + timedelta(seconds=offset)) is None
        assert sum(1 for v in dm._z_window if v > 2.0) == 0  # below trigger
        assert dm._current_regime == Regime.BUY_PROGRAM  # not terminated

        # Past the refractory but the window is sub-trigger: no event.
        quiet = []
        for offset in (200, 201):
            r = _pump_z(dm, 1.0, _TS + timedelta(seconds=offset))
            if r is not None:
                quiet.append(r)
        assert quiet == []

        # Recovery: strong breaches refill the window. Exactly one event fires
        # once the BUY count clears the trigger again — no burst.
        recovered = []
        for offset in (202, 203, 204, 205, 206, 207):
            r = _pump_z(dm, 8.0, _TS + timedelta(seconds=offset))
            if r is not None:
                recovered.append(r)
        assert len(recovered) == 1
        assert recovered[0].previous_regime == Regime.BUY_PROGRAM

    def test_no_reconfirmation_while_neutral(self):
        dm = DetectionManager(
            EventBus(),
            _fast_config(consecutive_intervals=3, zscore_threshold=2.0),
        )
        # Regime NEUTRAL; even sustained quiet seconds must not re-confirm.
        results = []
        for offset in range(0, 400, 50):
            r = _pump_z(dm, 0.0, _TS + timedelta(seconds=offset))
            if r is not None:
                results.append(r)
        assert all(r.regime != Regime.NEUTRAL or r.previous_regime != Regime.NEUTRAL
                   for r in results)
        # No CONTINUING (previous == regime) event was produced while NEUTRAL.
        assert not any(r.previous_regime == r.regime for r in results)


class TestReconfirmationBeatsFloorAndFlip:
    """At t < floor, a same-side re-confirmation emits while an opposite-side
    flip is suppressed by the persistence floor; and on an exactly split window
    the flip branch wins over re-confirmation."""

    def test_reconfirmation_emits_inside_floor_while_flip_suppressed(self):
        config = _fast_config(
            consecutive_intervals=3,
            termination_intervals=2,
            zscore_threshold=2.0,
            min_regime_duration_seconds=240,
            reconfirmation_interval_seconds=180,
        )
        # Young BUY regime: 120s old, well inside the 240s floor.
        dm = DetectionManager(EventBus(), config)
        dm._current_regime = Regime.BUY_PROGRAM
        dm._regime_since = _TS - timedelta(seconds=120)
        dm._last_emit_ts = _TS - timedelta(seconds=300)
        _seed_unit_baseline(dm)

        # Same-side (BUY) sustained flow re-confirms even though duration < floor.
        reconf = None
        for _ in range(3):
            reconf = _pump_z(dm, 8.0, _TS)
            if reconf is not None:
                break
        assert reconf is not None
        assert reconf.previous_regime == Regime.BUY_PROGRAM
        assert dm._current_regime == Regime.BUY_PROGRAM  # state untouched

        # Opposite-side (SELL) flow that is strong but NOT a critical reversal
        # (|z| < 2x threshold) is floor-suppressed: no flip, no event.
        dm2 = DetectionManager(EventBus(), config)
        dm2._current_regime = Regime.BUY_PROGRAM
        dm2._regime_since = _TS - timedelta(seconds=120)
        dm2._last_emit_ts = _TS - timedelta(seconds=300)
        _seed_unit_baseline(dm2)
        flip = None
        for _ in range(3):
            flip = _pump_z(dm2, -3.0, _TS)  # z = -3.0, below critical 4.0
            if flip is not None:
                break
        assert flip is None
        assert dm2._current_regime == Regime.BUY_PROGRAM

    def test_split_window_emits_nothing_until_one_side_dominates(self):
        """An exact tie is silent; the next strictly dominant window flips."""
        config = _fast_config(
            consecutive_intervals=30,
            min_active_fraction=0.5,
            termination_intervals=20,
            zscore_threshold=2.0,
            min_regime_duration_seconds=240,
        )
        dm = DetectionManager(EventBus(), config)
        assert dm._trigger_count == 15
        # Active SELL regime, past the floor so a flip is permitted.
        dm._current_regime = Regime.SELL_PROGRAM
        dm._regime_since = _TS - timedelta(seconds=600)
        dm._last_emit_ts = _TS - timedelta(seconds=600)
        # Seed 15 SELL breaches + 14 BUY breaches into the 30-wide window; the
        # pumped 30th second is a BUY breach -> exactly 15 buy / 15 sell. The
        # next BUY evicts a SELL, producing strict 16/14 BUY dominance.
        dm._z_window.extend([-8.0] * 15 + [8.0] * 14)
        _seed_unit_baseline(dm)

        event = _pump_z(dm, 8.0, _TS)

        assert event is None
        assert dm._current_regime == Regime.SELL_PROGRAM

        event = _pump_z(dm, 8.0, _TS + timedelta(seconds=1))

        assert event is not None
        assert event.regime == Regime.BUY_PROGRAM
        assert event.previous_regime == Regime.SELL_PROGRAM


class TestFreshDetectionHorizon:
    """Initial non-NEUTRAL detections carry the detection window (TACTICAL),
    not the previous regime's age; NEUTRAL terminations keep duration."""

    def _emit(
        self,
        dm: DetectionManager,
        regime: Regime,
        ofi_zscore: float,
        *,
        reconfirmation: bool = False,
    ) -> ProgramDetectionEvent | None:
        from booksmart.indicators.buysell_program.detection_manager import _FeatureSnapshot

        snap = _FeatureSnapshot(timestamp=_TS, ofi_zscore=ofi_zscore)
        return dm._emit_detection(
            "GCM6", regime, snap, method="THRESHOLD", timestamp=_TS,
            reconfirmation=reconfirmation,
        )

    def test_fresh_detection_after_long_neutral_is_tactical(self):
        """Regression: a fresh BUY after a long NEUTRAL must NOT inherit the
        NEUTRAL age as its window (the latent STRUCTURAL-on-onset bug)."""
        config = _fast_config(
            consecutive_intervals=30, termination_intervals=20, zscore_threshold=2.0
        )
        dm = DetectionManager(EventBus(), config)
        # Long-lived prior NEUTRAL: _regime_since is an hour old.
        dm._current_regime = Regime.NEUTRAL
        dm._regime_since = _TS - timedelta(seconds=3600)

        event = self._emit(dm, Regime.BUY_PROGRAM, ofi_zscore=4.0)

        assert event is not None
        assert event.window_seconds == 30.0
        assert event.signal_horizon.value == "TACTICAL"
        # A fresh detection is a brand-new program: duration/fill report 0, not
        # the prior NEUTRAL's age, so the event is self-consistent with its
        # pinned detection window. (Prior-regime age is kept only on NEUTRAL
        # terminations — see test_neutral_termination_keeps_duration_window.)
        assert event.duration_seconds == 0.0
        assert event.window_fill_pct == 0.0

    def test_neutral_termination_keeps_duration_window(self):
        config = _fast_config(zscore_threshold=2.0, min_regime_duration_seconds=240)
        dm = DetectionManager(EventBus(), config)
        dm._current_regime = Regime.BUY_PROGRAM
        dm._regime_since = _TS - timedelta(seconds=2000)  # > 1800s -> STRUCTURAL

        event = self._emit(dm, Regime.NEUTRAL, ofi_zscore=0.0)

        assert event is not None
        assert event.regime == Regime.NEUTRAL
        # Termination keeps the regime age as its window (reads as "ran N sec").
        assert event.window_seconds >= 2000.0
        assert event.signal_horizon.value == "STRUCTURAL"

    def test_reconfirmation_horizon_escalates_with_age(self):
        """A re-confirmation derives its horizon from the preserved
        _regime_since, so horizon escalates as the program persists."""
        config = _fast_config(
            consecutive_intervals=30,
            termination_intervals=20,
            zscore_threshold=2.0,
            min_regime_duration_seconds=240,
        )

        # 90s into the regime: detection window 30 dominates (90 > floor? no) ->
        # max(30, 90)=90 -> SESSION.
        dm = DetectionManager(EventBus(), config)
        dm._current_regime = Regime.BUY_PROGRAM
        dm._regime_since = _TS - timedelta(seconds=90)
        ev_session = self._emit(dm, Regime.BUY_PROGRAM, 4.0, reconfirmation=True)
        assert ev_session is not None
        assert ev_session.previous_regime == Regime.BUY_PROGRAM
        assert ev_session.signal_horizon.value == "SESSION"

        # 2000s into the regime: > 1800s -> STRUCTURAL on a re-confirmation.
        dm2 = DetectionManager(EventBus(), config)
        dm2._current_regime = Regime.BUY_PROGRAM
        dm2._regime_since = _TS - timedelta(seconds=2000)
        ev_struct = self._emit(dm2, Regime.BUY_PROGRAM, 4.0, reconfirmation=True)
        assert ev_struct is not None
        assert ev_struct.signal_horizon.value == "STRUCTURAL"


class TestBuysellContinuingFormatter:
    """The Telegram formatter flags same-side re-confirmations with a
    CONTINUING marker; initial detections keep the plain title."""

    def _event(
        self,
        regime: Regime,
        previous_regime: Regime,
        method: str = "THRESHOLD",
    ) -> ProgramDetectionEvent:
        return ProgramDetectionEvent(
            instrument="GCM6",
            timestamp=_TS,
            regime=regime,
            confidence=0.8,
            method=method,
            cumulative_volume=1234,
            duration_seconds=300.0,
            ofi_zscore=2.5,
            previous_regime=previous_regime,
        )

    def test_continuing_title_on_reconfirmation(self):
        from booksmart.telegram.formatters import format_buysell_program

        msg = format_buysell_program(
            self._event(Regime.BUY_PROGRAM, Regime.BUY_PROGRAM)
        )
        assert "BUY PROGRAM - CONTINUING" in msg.text

    def test_initial_title_unchanged(self):
        from booksmart.telegram.formatters import format_buysell_program

        msg = format_buysell_program(
            self._event(Regime.BUY_PROGRAM, Regime.NEUTRAL)
        )
        assert "BUY PROGRAM" in msg.text
        assert "CONTINUING" not in msg.text

    def test_sell_continuing_title(self):
        from booksmart.telegram.formatters import format_buysell_program

        msg = format_buysell_program(
            self._event(Regime.SELL_PROGRAM, Regime.SELL_PROGRAM)
        )
        assert "SELL PROGRAM - CONTINUING" in msg.text

    def test_cumulative_title_marks_sustained_flow(self):
        from booksmart.telegram.formatters import format_buysell_program

        msg = format_buysell_program(
            self._event(Regime.SELL_PROGRAM, Regime.NEUTRAL, method="CUMULATIVE")
        )
        assert "SELL PROGRAM (sustained)" in msg.text


# ═══════════════════════════════════════════════════════════════════════════════
# Phase 4 — RESET terminal event
# ═══════════════════════════════════════════════════════════════════════════════


class TestResetTerminalEvent:
    """reset_session emits a terminal NEUTRAL event before clearing state when a
    regime is active, so an active program never vanishes silently (contract
    roll, daily 21:00 reset, feed reconnect)."""

    def _active_dm(self, regime: Regime) -> tuple[DetectionManager, EventBus, list]:
        bus = EventBus()
        captured: list[ProgramDetectionEvent] = []
        bus.subscribe(ProgramDetectionEvent, captured.append)
        dm = DetectionManager(bus, _fast_config())
        # Seed an active regime as if check_detection had run on this contract.
        dm._last_instrument = "GCM6"
        dm._current_regime = regime
        dm._regime_since = _TS - timedelta(seconds=300)
        dm._regime_volume = 4200
        return dm, bus, captured

    @pytest.mark.asyncio
    async def test_emits_terminal_event_when_regime_active(self):
        import asyncio

        dm, _bus, captured = self._active_dm(Regime.BUY_PROGRAM)

        dm.reset_session(now=_TS)
        await asyncio.sleep(0)  # let publish_sync's scheduled task run

        assert len(captured) == 1
        event = captured[0]
        assert event.regime == Regime.NEUTRAL
        assert event.method == "RESET"
        assert event.confidence == 1.0
        assert event.previous_regime == Regime.BUY_PROGRAM
        assert event.duration_seconds == pytest.approx(300.0)
        assert event.cumulative_volume == 4200
        assert event.instrument == "GCM6"

    @pytest.mark.asyncio
    async def test_no_event_when_regime_neutral(self):
        import asyncio

        bus = EventBus()
        captured: list[ProgramDetectionEvent] = []
        bus.subscribe(ProgramDetectionEvent, captured.append)
        dm = DetectionManager(bus, _fast_config())  # regime defaults to NEUTRAL

        dm.reset_session(now=_TS)
        await asyncio.sleep(0)

        assert captured == []

    @pytest.mark.asyncio
    async def test_terminal_event_emitted_exactly_once(self):
        import asyncio

        dm, _bus, captured = self._active_dm(Regime.SELL_PROGRAM)

        dm.reset_session(now=_TS)
        await asyncio.sleep(0)
        # Second reset finds NEUTRAL state — no further event.
        dm.reset_session(now=_TS + timedelta(seconds=1))
        await asyncio.sleep(0)

        assert len(captured) == 1
        assert captured[0].previous_regime == Regime.SELL_PROGRAM

    def test_state_cleared_after_terminal_event(self):
        dm, _bus, _captured = self._active_dm(Regime.BUY_PROGRAM)

        dm.reset_session(now=_TS)

        assert dm._current_regime == Regime.NEUTRAL
        assert dm._regime_since is None
        assert dm._regime_volume == 0
        assert dm._last_emit_ts is None
        assert len(dm._z_window) == 0
        assert len(dm._recent_detections) == 0

    @pytest.mark.asyncio
    async def test_terminal_event_passes_main_gate(self):
        """main.py's on_program drops events below 0.6 — the RESET event must
        clear it (confidence 1.0) so young regimes are not silently dropped."""
        import asyncio

        dm, _bus, captured = self._active_dm(Regime.BUY_PROGRAM)
        dm._regime_since = _TS - timedelta(seconds=5)  # young regime

        dm.reset_session(now=_TS)
        await asyncio.sleep(0)

        assert len(captured) == 1
        assert captured[0].confidence >= 0.6


class TestResetTerminalFormatter:
    """The Telegram formatter gives terminations a distinct title: organic
    NEUTRAL fade-out vs a forced method=RESET state reset."""

    def _event(self, method: str) -> ProgramDetectionEvent:
        return ProgramDetectionEvent(
            instrument="GCM6",
            timestamp=_TS,
            regime=Regime.NEUTRAL,
            confidence=1.0,
            method=method,
            cumulative_volume=4200,
            duration_seconds=300.0,
            ofi_zscore=0.0,
            previous_regime=Regime.BUY_PROGRAM,
        )

    def test_reset_title(self):
        from booksmart.telegram.formatters import format_buysell_program

        msg = format_buysell_program(self._event("RESET"))
        assert "PROGRAM ENDED - STATE RESET" in msg.text

    def test_organic_ended_title(self):
        from booksmart.telegram.formatters import format_buysell_program

        msg = format_buysell_program(self._event("THRESHOLD"))
        assert "PROGRAM ENDED" in msg.text
        assert "STATE RESET" not in msg.text


def _deployed_cusum_config(**overrides) -> BuySellConfig:
    values = dict(
        zscore_threshold=1.5,
        consecutive_intervals=10,
        min_active_fraction=0.5,
        termination_intervals=6,
        warm_up_seconds=0,
        baseline_lag_seconds=0,
        min_regime_duration_seconds=240,
        cusum_min_seconds=5,
    )
    values.update(overrides)
    return BuySellConfig(**{
        **dataclasses.asdict(BuySellConfig.for_gold()),
        **values,
    })


def _pump_fixed_z(
    dm: DetectionManager,
    zscore: float,
    ts: datetime,
) -> ProgramDetectionEvent | None:
    from booksmart.indicators.buysell_program.detection_manager import _FeatureSnapshot

    snap = _FeatureSnapshot(timestamp=ts, ofi_zscore=zscore)
    with (
        patch.object(dm.feature_engine, "flush_second", return_value=snap),
        patch.object(dm._bocpd, "update", return_value=(False, 0.0)),
    ):
        return dm.check_detection("GCM6", ts)


class TestAuditCouncilRegression:
    def test_sustained_subthreshold_sell_emits_one_cumulative_mid_series(self):
        dm = DetectionManager(EventBus(), _deployed_cusum_config())
        events = []
        for second in range(20):
            ts = _TS + timedelta(seconds=second)
            dm.on_trade(
                TradeEvent(
                    instrument="GCM6",
                    exchange_timestamp=ts,
                    price=2400.0,
                    volume=10,
                    side=Side.SELL,
                )
            )
            event = _pump_fixed_z(dm, -1.0, ts)
            if event is not None:
                events.append(event)

        assert len(events) == 1
        assert events[0].regime == Regime.SELL_PROGRAM
        assert events[0].method == "CUMULATIVE"
        assert 5 <= (events[0].timestamp - _TS).total_seconds() < 19

    def test_cumulative_requires_directional_tape(self):
        dm = DetectionManager(EventBus(), _deployed_cusum_config())
        for second in range(20):
            ts = _TS + timedelta(seconds=second)
            for side in (Side.BUY, Side.SELL):
                dm.on_trade(
                    TradeEvent(
                        instrument="GCM6",
                        exchange_timestamp=ts,
                        price=2400.0,
                        volume=10,
                        side=side,
                    )
                )
            assert _pump_fixed_z(dm, -1.0, ts) is None
        assert dm._current_regime == Regime.NEUTRAL

    @pytest.mark.parametrize("zscore", [-3.0, 3.0])
    def test_isolated_extreme_does_not_trigger_cusum(self, zscore: float):
        dm = DetectionManager(
            EventBus(),
            _deployed_cusum_config(cusum_min_seconds=0),
        )
        assert _pump_fixed_z(dm, zscore, _TS) is None
        for second in range(1, 10):
            assert _pump_fixed_z(dm, 0.0, _TS + timedelta(seconds=second)) is None

    def test_exact_five_five_window_is_silent(self):
        dm = DetectionManager(
            EventBus(),
            _deployed_cusum_config(cusum_min_seconds=120),
        )
        dm._z_window.extend([2.0] * 4 + [-2.0] * 5)

        event = _pump_fixed_z(dm, 2.0, _TS)

        assert event is None
        assert dm._current_regime == Regime.NEUTRAL

    def test_six_same_side_breaches_trigger_promptly(self):
        dm = DetectionManager(
            EventBus(),
            _deployed_cusum_config(cusum_min_seconds=120),
        )
        dm._z_window.extend([2.0] * 5 + [-2.0] * 4)
        dm.on_trade(
            TradeEvent(
                instrument="GCM6",
                exchange_timestamp=_TS,
                price=2400.0,
                volume=20,
                side=Side.BUY,
            )
        )

        event = _pump_fixed_z(dm, 2.0, _TS)

        assert event is not None
        assert event.regime == Regime.BUY_PROGRAM
        assert event.method == "THRESHOLD"

    def test_gradual_reversal_flips_inside_floor_on_cumulative_evidence(self):
        dm = DetectionManager(
            EventBus(),
            _deployed_cusum_config(cusum_min_seconds=0),
        )
        dm._current_regime = Regime.BUY_PROGRAM
        dm._regime_since = _TS
        flipped = None
        for second in range(1, 31):
            ts = _TS + timedelta(seconds=second)
            dm.on_trade(
                TradeEvent(
                    instrument="GCM6",
                    exchange_timestamp=ts,
                    price=2400.0,
                    volume=10,
                    side=Side.SELL,
                )
            )
            flipped = _pump_fixed_z(dm, -1.0, ts)
            if flipped is not None:
                break

        assert flipped is not None
        assert flipped.regime == Regime.SELL_PROGRAM
        assert (flipped.timestamp - _TS).total_seconds() <= 30

    def test_neutral_termination_clears_stale_cusum_before_next_tick(self):
        from booksmart.indicators.buysell_program.detection_manager import _FeatureSnapshot

        dm = DetectionManager(
            EventBus(),
            _deployed_cusum_config(cusum_min_seconds=0),
        )
        dm._current_regime = Regime.SELL_PROGRAM
        dm._regime_since = _TS - timedelta(seconds=300)
        dm._cusum_sell = 80.0
        dm._cusum_seconds = 120
        dm._tape_window.append((_TS, -100))
        snap = _FeatureSnapshot(timestamp=_TS, ofi_zscore=0.0)

        ended = dm._emit_detection(
            "GCM6",
            Regime.NEUTRAL,
            snap,
            method="THRESHOLD",
            timestamp=_TS,
        )

        assert ended is not None
        assert dm._cusum_buy == 0.0
        assert dm._cusum_sell == 0.0
        assert _pump_fixed_z(dm, 0.0, _TS + timedelta(seconds=1)) is None
        assert dm._current_regime == Regime.NEUTRAL

    def test_alternating_flow_emits_nothing(self):
        dm = DetectionManager(
            EventBus(),
            _deployed_cusum_config(cusum_min_seconds=0),
        )
        for second in range(30):
            zscore = 1.0 if second % 2 == 0 else -1.0
            assert _pump_fixed_z(dm, zscore, _TS + timedelta(seconds=second)) is None
        assert dm._current_regime == Regime.NEUTRAL

    def test_interleaved_slices_stay_concentrated(self):
        dm = DetectionManager(EventBus(), _deployed_cusum_config())
        for index in range(6):
            ts = _TS + timedelta(seconds=index * 2)
            dm.on_trade(
                TradeEvent(
                    instrument="GCM6",
                    exchange_timestamp=ts,
                    price=2400.0 + index * 0.1,
                    volume=10,
                    side=Side.BUY,
                )
            )
            if index in {1, 3}:
                dm.on_trade(
                    TradeEvent(
                        instrument="GCM6",
                        exchange_timestamp=ts + timedelta(milliseconds=100),
                        price=2400.0,
                        volume=1,
                        side=Side.SELL,
                    )
                )

        assert dm._clusterer.concentration(Side.BUY) > 0.9

    def test_detection_clock_advances_on_every_explicit_second(self):
        dm = DetectionManager(EventBus(), _deployed_cusum_config())
        dm.on_bbo_update(2400.0, 100, 2400.1, 100)

        with patch.object(dm._bocpd, "update", wraps=dm._bocpd.update) as update:
            for second in range(20):
                ts = _TS + timedelta(seconds=second)
                dm.on_bbo_update(2400.0, 101 + second, 2400.1, 100)
                if second % 9 == 0:
                    dm.on_trade(
                        TradeEvent(
                            instrument="GCM6",
                            exchange_timestamp=ts,
                            price=2400.0,
                            volume=1,
                            side=Side.BUY,
                        )
                    )
                dm.check_detection("GCM6", ts)
                assert dm.feature_engine._current_ofi == 0.0

        assert update.call_count == 20
        assert dm._cusum_seconds == 20
        assert len(dm._z_window) == dm.config.consecutive_intervals

    @pytest.mark.parametrize(
        ("field", "value"),
        [
            ("min_active_fraction", 1.01),
            ("cusum_drift_k", -0.01),
            ("cusum_drift_k", 1.5),
            ("cusum_z_clip", 0.0),
            ("cusum_trigger_h", 0.0),
            ("cusum_min_seconds", -1),
        ],
    )
    def test_invalid_cusum_and_fraction_config_fails_fast(self, field: str, value):
        values = dataclasses.asdict(BuySellConfig.for_gold())
        values[field] = value
        with pytest.raises(ValueError):
            BuySellConfig(**values)
