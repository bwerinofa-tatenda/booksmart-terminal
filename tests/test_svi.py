"""Tests for Signed Volume Imbalance tracker."""

from __future__ import annotations

import os
import random
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.event_bus import EventBus
from booksmart.core.types import Side, SignalHorizon, SVIAlert, SVIUpdate, TradeEvent
from booksmart.indicators.svi.config import SVIConfig
from booksmart.indicators.svi.tracker import FLOW_REGIMES, SVITracker


def _config(**overrides) -> SVIConfig:
    values = {
        "bucket_volume": 10,
        "short_window": 3,
        "long_window": 6,
        "snr_window": 4,
        "warm_up_buckets": 4,
        "directional_min_buckets": 3,
        "k_persistence": 2,
        "k_lead": 2,
        "cooldown_seconds": 120,
    }
    values.update(overrides)
    return SVIConfig(**values)


def _trade(
    *,
    side: Side,
    volume: int = 10,
    price: float = 100.0,
    ts: datetime | None = None,
) -> TradeEvent:
    return TradeEvent(
        instrument="GCM5",
        exchange_timestamp=ts or datetime.now(timezone.utc),
        price=price,
        volume=volume,
        side=side,
    )


async def _feed_buckets(tracker: SVITracker, sides: list[Side], prices: list[float] | None = None) -> None:
    start = datetime(2026, 5, 11, tzinfo=timezone.utc)
    prices = prices or [100.0 + index for index in range(len(sides))]
    for index, side in enumerate(sides):
        await tracker.on_trade(
            _trade(side=side, price=prices[index], ts=start + timedelta(seconds=index))
        )


async def _feed_split_buckets(
    tracker: SVITracker, splits: list[tuple[int, int]], prices: list[float] | None = None
) -> None:
    """Feed buckets with explicit (buy_volume, sell_volume) composition.

    Each split should sum to bucket_volume so exactly one bucket closes per entry.
    """
    start = datetime(2026, 5, 11, tzinfo=timezone.utc)
    prices = prices or [100.0 + index for index in range(len(splits))]
    second = 0
    for index, (buy_volume, sell_volume) in enumerate(splits):
        price = prices[index]
        if buy_volume > 0:
            await tracker.on_trade(
                _trade(side=Side.BUY, volume=buy_volume, price=price,
                       ts=start + timedelta(seconds=second))
            )
            second += 1
        if sell_volume > 0:
            await tracker.on_trade(
                _trade(side=Side.SELL, volume=sell_volume, price=price,
                       ts=start + timedelta(seconds=second))
            )
            second += 1


class TestSVIConfig:
    def test_default_ema_is_on_with_a_legal_span(self) -> None:
        """The pressure EMA is computed by default (T8), at a span that validates.

        The two assertions belong in one test. ``__post_init__`` rejects a span
        below 2 only once the flag is on, so the default flag and the default span
        are a pair: flipping one without checking the other would make the bare
        ``SVIConfig()`` constructor raise. This replaces the old
        ``test_default_ema_disabled``, which pinned the superseded default.

        No config surface carries this value. ``SVITemplate`` has no
        ``ema_enabled`` field and ``_section`` rejects unknown template keys, and
        ``SVISettings`` has no ``SVI_EMA_ENABLED``, so the dataclass default *is*
        the shipped value on every product. That is what makes this assertion the
        production one rather than a statement about a fallback nobody reaches.
        """
        assert SVIConfig().ema_enabled is True
        assert SVIConfig().ema_span == 12

    def test_ema_span_guard_binds_only_when_the_ema_is_on(self) -> None:
        """A span below 2 is rejected, and the rejection is conditioned on the flag.

        The second assertion is the control and it moves exactly one variable. The
        raising arm alone would pass just as well against a guard that rejected
        every span below 2 unconditionally, which is a different rule from the one
        in the code. Before T8 neither arm existed: ``test_validation`` never
        covered the EMA guard, so deleting it survived every mutation.
        """
        with pytest.raises(ValueError):
            SVIConfig(ema_enabled=True, ema_span=1)
        assert SVIConfig(ema_enabled=False, ema_span=1).ema_span == 1

    def test_validation(self) -> None:
        with pytest.raises(ValueError):
            SVIConfig(bucket_volume=0)
        with pytest.raises(ValueError):
            SVIConfig(short_window=50, long_window=10)
        with pytest.raises(ValueError):
            SVIConfig(warm_up_buckets=2, k_persistence=2)

    def test_cross_field_validations(self) -> None:
        # short_window positivity
        with pytest.raises(ValueError):
            SVIConfig(short_window=0)
        # snr_window must be <= long_window
        with pytest.raises(ValueError):
            SVIConfig(snr_window=60)
        # directional_min_buckets must be in (0, warm_up_buckets]
        with pytest.raises(ValueError):
            SVIConfig(directional_min_buckets=0)
        with pytest.raises(ValueError):
            SVIConfig(directional_min_buckets=25)
        assert SVIConfig(directional_min_buckets=5).directional_min_buckets == 5
        with pytest.raises(ValueError):
            SVIConfig(snr_drift_threshold=0.0)
        # divergence_vol_scale must be non-negative
        with pytest.raises(ValueError):
            SVIConfig(divergence_vol_scale=-0.1)
        # confirmation buckets ordering
        with pytest.raises(ValueError):
            SVIConfig(confirmation_buckets_escalation=0)
        with pytest.raises(ValueError):
            SVIConfig(confirmation_buckets_escalation=4, confirmation_buckets_default=3)
        # cooldown non-negative
        with pytest.raises(ValueError):
            SVIConfig(cooldown_seconds=-1)

    def test_neutral_must_be_below_pressure_threshold(self) -> None:
        """G1: neutral_threshold >= regime_pressure_threshold inverts the band."""
        with pytest.raises(ValueError):
            SVIConfig(neutral_threshold=0.15)


class TestSVIHelpers:
    def test_autocorr_returns_zero_on_zero_variance(self, event_bus: EventBus) -> None:
        tracker = SVITracker(event_bus, _config())
        assert tracker._autocorr([1.0, 1.0, 1.0, 1.0], 1) == 0.0

    def test_classify_regime_returns_defined_string(self, event_bus: EventBus) -> None:
        tracker = SVITracker(event_bus, _config())
        metrics = {
            "buckets_completed": 10,
            "signed_pressure_short": 0.3,
            "signed_pressure_long": 0.25,
            "snr": 1.0,
            "sign_flip_rate": 0.0,
            "persistence_lag1": 0.5,
            "pressure_price_divergence": False,
            "signed_pressure_ema": -1.0,
        }
        assert tracker._classify_regime(metrics, tracker.config) in FLOW_REGIMES

    def test_classifier_ignores_ema(self, event_bus: EventBus) -> None:
        tracker = SVITracker(event_bus, _config())
        metrics = {
            "buckets_completed": 10,
            "signed_pressure_short": 0.3,
            "signed_pressure_long": 0.25,
            "snr": 1.0,
            "sign_flip_rate": 0.0,
            "persistence_lag1": 0.5,
            "pressure_price_divergence": False,
        }
        left = tracker._classify_regime({**metrics, "signed_pressure_ema": -1.0}, tracker.config)
        right = tracker._classify_regime({**metrics, "signed_pressure_ema": 1.0}, tracker.config)
        assert left == right

    def test_trending_requires_snr(self, event_bus: EventBus) -> None:
        tracker = SVITracker(event_bus, _config())
        metrics = {
            "buckets_completed": 10,
            "signed_pressure_short": 0.3,
            "signed_pressure_long": 0.25,
            "snr": 1.0,
            "sign_flip_rate": 0.0,
            "persistence_lag1": 0.5,
            "pressure_price_divergence": False,
        }
        assert tracker._classify_regime(metrics, tracker.config) == "TRENDING_LONG"
        # lag-1 no longer gates TRENDING (D1): the same strong pressure/snr with
        # weak persistence is still TRENDING_LONG.
        assert (
            tracker._classify_regime({**metrics, "persistence_lag1": 0.05}, tracker.config)
            == "TRENDING_LONG"
        )
        # snr below the threshold drops it to DRIFT despite the strong pressure.
        assert (
            tracker._classify_regime({**metrics, "snr": 0.1}, tracker.config) == "DRIFT_LONG"
        )

    def test_stale_long_pressure_does_not_trigger_absorbing(self, event_bus: EventBus) -> None:
        tracker = SVITracker(event_bus, _config())
        metrics = {
            "buckets_completed": 10,
            "signed_pressure_short": 0.02,
            "signed_pressure_long": 0.30,
            "snr": 0.0,
            "sign_flip_rate": 0.3,
            "persistence_lag1": 0.1,
            "pressure_price_divergence": True,
        }
        assert tracker._classify_regime(metrics, tracker.config) != "ABSORBING"

    def test_active_divergence_triggers_absorbing(self, event_bus: EventBus) -> None:
        tracker = SVITracker(event_bus, _config())
        metrics = {
            "buckets_completed": 10,
            "signed_pressure_short": 0.30,
            "signed_pressure_long": 0.35,
            "snr": 1.0,
            "sign_flip_rate": 0.1,
            "persistence_lag1": 0.5,
            "pressure_price_divergence": True,
        }
        assert tracker._classify_regime(metrics, tracker.config) == "ABSORBING"

    def test_reversed_short_pressure_does_not_trigger_absorbing(self, event_bus: EventBus) -> None:
        tracker = SVITracker(event_bus, _config())
        metrics = {
            "buckets_completed": 10,
            "signed_pressure_short": -0.20,
            "signed_pressure_long": 0.30,
            "snr": 0.0,
            "sign_flip_rate": 0.3,
            "persistence_lag1": 0.1,
            "pressure_price_divergence": True,
        }
        assert tracker._classify_regime(metrics, tracker.config) != "ABSORBING"

    def test_directional_pressure_never_choppy(self, event_bus: EventBus) -> None:
        """A noisy uptrend (|short| >= neutral, high flip, negative lag1) is DRIFT, not CHOPPY."""
        tracker = SVITracker(event_bus, _config())
        metrics = {
            "buckets_completed": 10,
            "signed_pressure_short": 0.10,
            "signed_pressure_long": 0.10,
            "snr": 0.1,
            "sign_flip_rate": 0.7,
            "persistence_lag1": -0.30,
            "pressure_price_divergence": False,
        }
        regime = tracker._classify_regime(metrics, tracker.config)
        assert regime != "CHOPPY"
        assert regime == "DRIFT_LONG"

    def test_snr_consistency_detects_low_pressure_drift(self, event_bus: EventBus) -> None:
        tracker = SVITracker(event_bus, _config())
        metrics = {
            "buckets_completed": 10,
            "signed_pressure_short": 0.04,
            "signed_pressure_long": 0.04,
            "weighted_short": 0.04,
            "snr": 3.0,
            "sign_flip_rate": 0.1,
            "persistence_lag1": 0.0,
            "pressure_price_divergence": False,
        }

        assert tracker._classify_regime(metrics, tracker.config) == "DRIFT_LONG"
        assert (
            tracker._classify_regime(
                {**metrics, "weighted_short": -0.04, "snr": -3.0},
                tracker.config,
            )
            == "DRIFT_SHORT"
        )

    def test_equal_magnitude_alternation_is_choppy(self, event_bus: EventBus) -> None:
        """Strict alternation drives short to ~0 and high flips, landing CHOPPY."""
        tracker = SVITracker(event_bus, _config())
        metrics = {
            "buckets_completed": 10,
            "signed_pressure_short": 0.0,
            "signed_pressure_long": 0.0,
            "snr": 0.0,
            "sign_flip_rate": 1.0,
            "persistence_lag1": -1.0,
            "pressure_price_divergence": False,
        }
        assert tracker._classify_regime(metrics, tracker.config) == "CHOPPY"


class TestSVITieredAvailability:
    """D5: directional reads from directional_min_buckets, CHOPPY/TRENDING from
    warm_up_buckets, ABSORBING from snr_window."""

    def _tiered_config(self) -> SVIConfig:
        return _config(
            directional_min_buckets=3, warm_up_buckets=4, snr_window=5, long_window=6
        )

    @pytest.mark.asyncio
    async def test_warming_up_below_directional_min(self, event_bus: EventBus) -> None:
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, self._tiered_config())

        await _feed_split_buckets(tracker, [(8, 2), (8, 2)])

        assert updates[-1].buckets_completed == 2
        assert updates[-1].flow_regime == "WARMING_UP"

    @pytest.mark.asyncio
    async def test_directional_read_at_min_buckets(self, event_bus: EventBus) -> None:
        """At bucket 3 a buy lean is DRIFT_LONG: directional reads are live, but
        chop_trend_ok is not, so TRENDING is impossible yet."""
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, self._tiered_config())

        await _feed_split_buckets(tracker, [(8, 2), (8, 2), (8, 2)])

        assert updates[-1].buckets_completed == 3
        assert updates[-1].flow_regime == "DRIFT_LONG"

    @pytest.mark.asyncio
    async def test_neutral_read_at_min_buckets(self, event_bus: EventBus) -> None:
        """Balanced flow at bucket 3 is NEUTRAL (CHOPPY needs warm_up_buckets)."""
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, self._tiered_config())

        await _feed_split_buckets(tracker, [(5, 5), (5, 5), (5, 5)])

        assert updates[-1].buckets_completed == 3
        assert updates[-1].flow_regime == "NEUTRAL"

    def test_trending_impossible_before_warm_up(self, event_bus: EventBus) -> None:
        """Strong pressure + snr at total=3 (< warm_up 4) is DRIFT, not TRENDING."""
        tracker = SVITracker(event_bus, self._tiered_config())
        metrics = {
            "buckets_completed": 3,
            "signed_pressure_short": 0.5,
            "signed_pressure_long": 0.4,
            "snr": 5.0,
            "sign_flip_rate": 0.0,
            "persistence_lag1": 0.5,
            "pressure_price_divergence": False,
        }
        assert tracker._classify_regime(metrics, tracker.config) == "DRIFT_LONG"

    def test_choppy_impossible_before_warm_up(self, event_bus: EventBus) -> None:
        """Anti-persistent balanced flow at total=3 (< warm_up 4) is NEUTRAL."""
        tracker = SVITracker(event_bus, self._tiered_config())
        metrics = {
            "buckets_completed": 3,
            "signed_pressure_short": 0.0,
            "signed_pressure_long": 0.0,
            "snr": 0.0,
            "sign_flip_rate": 1.0,
            "persistence_lag1": -1.0,
            "pressure_price_divergence": False,
        }
        assert tracker._classify_regime(metrics, tracker.config) == "NEUTRAL"

    @pytest.mark.asyncio
    async def test_absorbing_impossible_before_snr_window(self, event_bus: EventBus) -> None:
        """At bucket 4 (< snr_window 5) divergent buy flow is NOT ABSORBING, even
        though the divergence flag is set."""
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, self._tiered_config())

        await _feed_buckets(tracker, [Side.BUY] * 4, [100.0, 99.0, 98.0, 97.0])

        assert updates[-1].buckets_completed == 4
        assert updates[-1].pressure_price_divergence is True
        assert updates[-1].flow_regime != "ABSORBING"

    @pytest.mark.asyncio
    async def test_absorbing_fires_at_snr_window(self, event_bus: EventBus) -> None:
        """At bucket 5 (= snr_window) the same divergent buy flow classifies ABSORBING.

        Tiered availability is an instant-classifier property; the confirmation
        machine still lags the published flow_regime, so assert instant_regime.
        """
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, self._tiered_config())

        await _feed_buckets(tracker, [Side.BUY] * 5, [100.0, 99.0, 98.0, 97.0, 96.0])

        assert updates[-1].buckets_completed == 5
        assert updates[-1].pressure_price_divergence is True
        assert updates[-1].instant_regime == "ABSORBING"


class TestSVITracker:
    @pytest.mark.asyncio
    async def test_pure_buy_stream(self, event_bus: EventBus) -> None:
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config())

        await _feed_buckets(tracker, [Side.BUY] * 5)

        assert updates[-1].signed_imbalance == pytest.approx(1.0)
        assert updates[-1].signed_pressure_short == pytest.approx(1.0)
        assert updates[-1].run_length == 5
        # The toy config leaves ``ema_enabled`` alone, so it inherits the shipped
        # default, which T8 turned on. Every bucket here is a pure buy, so the EMA
        # seeds at 1.0 on the first one and no later bucket moves it.
        assert updates[-1].signed_pressure_ema == pytest.approx(1.0)
        # Pure one-sided flow: snr saturates and pressure clears the gate, so the
        # post-warm-up label is TRENDING_LONG (no lag-1 conjunct, D1).
        assert updates[-1].flow_regime == "TRENDING_LONG"

    @pytest.mark.asyncio
    async def test_pure_sell_stream(self, event_bus: EventBus) -> None:
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config())

        await _feed_buckets(tracker, [Side.SELL] * 5, [100.0, 99.0, 98.0, 97.0, 96.0])

        assert updates[-1].signed_imbalance == pytest.approx(-1.0)
        assert updates[-1].signed_pressure_short == pytest.approx(-1.0)
        assert updates[-1].run_length == 5
        # Mirror of the pure-buy stream: snr saturates negative and pressure clears
        # the gate, so the post-warm-up confirmed label is TRENDING_SHORT (this is
        # the SHORT-side snr gate's (snr < -threshold) only positive assertion).
        assert updates[-1].flow_regime == "TRENDING_SHORT"

    @pytest.mark.asyncio
    async def test_alternating_buckets_are_choppy(self, event_bus: EventBus) -> None:
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config(short_window=4, directional_min_buckets=4))

        await _feed_buckets(tracker, [Side.BUY, Side.SELL, Side.BUY, Side.SELL])

        assert updates[-1].persistence_lag1 == pytest.approx(-1.0)
        assert updates[-1].sign_flip_rate == pytest.approx(1.0)
        assert updates[-1].flow_regime == "CHOPPY"

    @pytest.mark.asyncio
    async def test_divergence_regime(self, event_bus: EventBus) -> None:
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config())

        await _feed_buckets(tracker, [Side.BUY] * 4, [100.0, 99.0, 98.0, 97.0])

        assert updates[-1].pressure_price_divergence is True
        # The raw classifier flags ABSORBING at bucket 4; confirmation lags by
        # design (escalation needs 2 closes), so assert the instant label here.
        assert updates[-1].instant_regime == "ABSORBING"

    @pytest.mark.asyncio
    async def test_drift_long_fires(self, event_bus: EventBus) -> None:
        """A mild buy lean above the neutral floor but below the pressure gate is
        DRIFT_LONG post-warmup (snr-independent: never reaches the TRENDING branch)."""
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        # bucket_volume 100 gives a 0.10 lean (neutral 0.05 < 0.10 < pressure 0.13).
        tracker = SVITracker(event_bus, _config(bucket_volume=100))

        await _feed_split_buckets(tracker, [(55, 45)] * 8)

        regimes = [update.flow_regime for update in updates]
        assert "DRIFT_LONG" in regimes
        assert updates[-1].flow_regime == "DRIFT_LONG"

    @pytest.mark.asyncio
    async def test_trending_requires_snr_integration(self, event_bus: EventBus) -> None:
        """Strong coherent one-sided pressure trends; a high-mean but high-dispersion
        mixed-side flow has snr below the gate and stays DRIFT (D1: snr, not lag-1).

        The subject is the snr gate. The first (coherent) tape settles long enough
        for the confirmation machine to publish TRENDING_LONG, so assert flow_regime.
        The second (oscillating) tape never lets the machine settle on one label, so
        there assert instant_regime instead.
        """
        trending: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, trending.append)
        tracker = SVITracker(event_bus, _config())
        await _feed_split_buckets(
            tracker, [(6, 4), (7, 3), (8, 2), (9, 1), (10, 0), (10, 0), (10, 0), (10, 0)]
        )
        assert trending[-1].flow_regime == "TRENDING_LONG"

        # Mixed-side alternation: sell-lean (3,7) and buy-lean (9,1) buckets whose
        # net mean still clears the pressure gate, but the side-flipping blows up the
        # snr-window dispersion so snr < threshold.
        # Mixed-side is REQUIRED here: for same-side balanced alternation {a,b>0},
        # snr = (a+b)/|a-b| > 1 > 0.40, so a same-side tape can never fail the snr
        # gate while keeping short pressure above the threshold.
        drift: list[SVIUpdate] = []
        bus2 = EventBus()
        bus2.subscribe(SVIUpdate, drift.append)
        tracker2 = SVITracker(bus2, _config())
        await _feed_split_buckets(
            tracker2,
            [(3, 7), (9, 1), (3, 7), (9, 1), (3, 7), (9, 1), (3, 7), (9, 1)],
        )
        assert drift[-1].signed_pressure_short > tracker2.config.regime_pressure_threshold
        assert drift[-1].instant_regime == "DRIFT_LONG"

    @pytest.mark.asyncio
    async def test_weighted_short_crosses_gate_before_flat_mean(
        self, event_bus: EventBus
    ) -> None:
        """The EMA-weighted short pressure reaches the gate while the flat mean
        is still below it.

        The gate is pinned here rather than inherited. This tape is built to sit
        in the window BETWEEN the two statistics, so the gate is part of the
        fixture: inheriting gold's calibration made a mechanism test fail the
        moment gold was recalibrated (0.13 -> 0.145), reporting DRIFT_LONG for a
        weighting behaviour that had not changed at all.
        """
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(
            event_bus,
            _config(
                bucket_volume=100,
                short_window=10,
                long_window=12,
                directional_min_buckets=3,
                regime_pressure_threshold=0.13,
            ),
        )

        await _feed_split_buckets(
            tracker,
            [(50, 50)] * 8 + [(70, 30), (70, 30)],
        )

        assert updates[-1].signed_pressure_short == pytest.approx(0.08)
        assert updates[-1].signed_pressure_short < tracker.config.regime_pressure_threshold
        assert updates[-1].instant_regime == "TRENDING_LONG"

    @pytest.mark.asyncio
    async def test_choppy_on_alternation(self, event_bus: EventBus) -> None:
        """Strict buy/sell alternation is anti-persistent and classifies CHOPPY.

        Uses an even short_window so the alternation nets to zero short pressure;
        an odd window leaves a residual directional lean that is now DRIFT (#8).
        """
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config(short_window=4, directional_min_buckets=4))

        await _feed_buckets(
            tracker, [Side.BUY, Side.SELL, Side.BUY, Side.SELL, Side.BUY, Side.SELL]
        )

        assert updates[-1].persistence_lag1 < tracker.config.persistence_chop_threshold
        assert updates[-1].sign_flip_rate > tracker.config.chop_threshold
        assert updates[-1].flow_regime == "CHOPPY"

    @pytest.mark.asyncio
    async def test_absorbing_on_divergence(self, event_bus: EventBus) -> None:
        """Aligned positive pressure with falling prices classifies ABSORBING."""
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config())

        await _feed_buckets(
            tracker, [Side.BUY] * 5, [100.0, 99.0, 98.0, 97.0, 96.0]
        )

        assert updates[-1].pressure_price_divergence is True
        assert updates[-1].flow_regime == "ABSORBING"

    @pytest.mark.asyncio
    async def test_flat_price_lean_not_absorbing(self, event_bus: EventBus) -> None:
        """A one-sided lean on flat price (no counter-move) must not classify ABSORBING."""
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config())

        await _feed_buckets(tracker, [Side.BUY] * 5, [100.0] * 5)

        assert updates[-1].pressure_price_divergence is False
        assert updates[-1].flow_regime != "ABSORBING"

    @pytest.mark.asyncio
    async def test_lean_with_counter_move_is_absorbing(self, event_bus: EventBus) -> None:
        """The same lean with a genuine >= 1-tick decline still fires ABSORBING."""
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config())

        await _feed_buckets(tracker, [Side.BUY] * 5, [100.0, 99.9, 99.8, 99.7, 99.6])

        assert updates[-1].pressure_price_divergence is True
        assert updates[-1].flow_regime == "ABSORBING"

    @pytest.mark.asyncio
    async def test_single_counter_spike_does_not_absorb(self, event_bus: EventBus) -> None:
        """One large adverse spike in an otherwise rewarded window scales the floor
        up past the small net counter-move, so ABSORBING does NOT fire (D2).

        Net window span is -0.5 (would clear the fixed 0.10 floor) but the spike
        blows up the realized span sd, lifting the vol-scaled floor above it.
        """
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config())

        await _feed_buckets(
            tracker, [Side.BUY] * 6, [100.0, 101.0, 102.0, 103.0, 108.0, 101.5]
        )

        assert updates[-1].pressure_price_divergence is False
        assert updates[-1].flow_regime != "ABSORBING"

    @pytest.mark.asyncio
    async def test_neutral_below_drift_floor(self, event_bus: EventBus) -> None:
        """Balanced flow (5:5 splits) sits below the drift floor and is NEUTRAL."""
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config())

        await _feed_split_buckets(tracker, [(5, 5)] * 6)

        assert updates[-1].flow_regime == "NEUTRAL"

    @pytest.mark.asyncio
    async def test_env_override_threshold(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """SVI_* env vars override the recalibrated threshold defaults."""
        from booksmart.config import load_svi_config

        monkeypatch.setenv("SVI_REGIME_PRESSURE_THRESHOLD", "0.5")
        config = load_svi_config()

        assert config.regime_pressure_threshold == 0.5

    @pytest.mark.asyncio
    async def test_env_override_new_fields(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """SVISettings exposes the new window/scale fields via SVI_* env vars."""
        from booksmart.config import load_svi_config

        monkeypatch.setenv("SVI_SNR_WINDOW", "25")
        monkeypatch.setenv("SVI_DIVERGENCE_VOL_SCALE", "0.5")
        monkeypatch.setenv("SVI_SNR_DRIFT_THRESHOLD", "2.0")
        config = load_svi_config()

        assert config.snr_window == 25
        assert config.divergence_vol_scale == 0.5
        assert config.snr_drift_threshold == 2.0

    @pytest.mark.asyncio
    async def test_env_removed_persistence_trend_threshold_ignored(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The deleted SVI_PERSISTENCE_TREND_THRESHOLD field is ignored, not an error."""
        from booksmart.config import load_svi_config

        monkeypatch.setenv("SVI_PERSISTENCE_TREND_THRESHOLD", "0.9")
        config = load_svi_config()

        assert not hasattr(config, "persistence_trend_threshold")

    @pytest.mark.asyncio
    async def test_volume_overflow_split(self, event_bus: EventBus) -> None:
        tracker = SVITracker(event_bus, _config())

        await tracker.on_trade(_trade(side=Side.BUY, volume=15))

        assert tracker._total_buckets_completed == 1
        assert tracker._completed_buckets[-1].buy_volume == 10
        assert tracker._current_bucket.buy_volume == 5

    @pytest.mark.asyncio
    async def test_warmup_gate(self, event_bus: EventBus) -> None:
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config())

        # directional_min_buckets is 3 in the toy config, so 2 buckets warm up.
        await _feed_buckets(tracker, [Side.BUY] * 2)

        assert updates[-1].flow_regime == "WARMING_UP"

    @pytest.mark.asyncio
    async def test_ema_gate(self, event_bus: EventBus) -> None:
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config(ema_enabled=False))

        await _feed_buckets(tracker, [Side.BUY, Side.SELL, Side.BUY, Side.BUY])

        assert all(update.signed_pressure_ema is None for update in updates)

    @pytest.mark.asyncio
    async def test_each_product_template_resolves_a_live_pressure_ema(
        self, event_bus: EventBus, monkeypatch: pytest.MonkeyPatch, tmp_path
    ) -> None:
        """Buckets closed under a *resolved* product config carry a real EMA.

        This is T8's success criterion end to end, and it deliberately goes through
        ``load_template`` and ``load_svi_config`` instead of a hand-built config.
        The arithmetic is already pinned by the hand-computed test below; what was
        missing is that the value each product actually runs with resolves to
        ``True``. That is the thing that was False in production on 1,503 buckets
        out of 1,503.

        The value comes from the ``SVIConfig`` default, because no template can
        carry it: ``SVITemplate`` has no such field and ``_section`` raises on an
        unknown key. Resolving through the loader anyway is the point, since that
        is the path production takes and the only one that would catch a template
        or an env override putting the flag back.

        ``chdir`` plus the ``SVI_`` scrub stop ``SVISettings`` reading a developer
        ``.env``: an ``SVI_``-prefixed override wins over both template and default,
        so without this the test would measure the machine rather than the product.
        """
        from booksmart.config import load_svi_config
        from booksmart.products.templates import TEMPLATES_DIR, load_template

        monkeypatch.chdir(tmp_path)
        for key in list(os.environ):
            if key.startswith("SVI_"):
                monkeypatch.delenv(key, raising=False)

        templates = sorted(TEMPLATES_DIR.glob("*.yaml"))
        # Three, not the five this once found. ``es-default.yaml`` and
        # ``nq-default.yaml`` were WP2-era generated copies that no profile ever
        # named; they served only the bare ``PromptBuilder()``, which resolved
        # ``{product_id}-default.yaml`` unconditionally until 12c2939 made it read
        # the profile's template. Deleted once that shipped. Pinned as ``==`` so a
        # sixth template appearing is a decision someone has to make here, not a
        # file that silently joins the sweep.
        assert len(templates) == 3, (
            f"expected gc-default, es-draft, nq-draft; got {templates}"
        )

        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        start = datetime(2026, 5, 11, tzinfo=timezone.utc)

        for path in templates:
            config = load_svi_config(load_template(path))
            assert config.ema_enabled is True, path.name
            assert config.ema_span == 12, path.name

            updates.clear()
            tracker = SVITracker(event_bus, config)
            for index in range(3):
                await tracker.on_trade(
                    _trade(
                        side=Side.BUY,
                        volume=config.bucket_volume,
                        price=100.0 + index,
                        ts=start + timedelta(seconds=index),
                    )
                )

            assert updates, f"{path.name} closed no bucket"
            assert updates[-1].signed_pressure_ema is not None, path.name

    @pytest.mark.asyncio
    async def test_ema_enabled_matches_hand_computed_value(self, event_bus: EventBus) -> None:
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config(ema_enabled=True, ema_span=3))

        await _feed_buckets(tracker, [Side.BUY, Side.SELL, Side.BUY])

        assert updates[-1].signed_pressure_ema == pytest.approx(0.5)

    @pytest.mark.asyncio
    async def test_get_current_state_contract(self, event_bus: EventBus) -> None:
        tracker = SVITracker(event_bus, _config())
        await _feed_buckets(tracker, [Side.BUY] * 4)

        state = await tracker.get_current_state("GCM5")

        assert set(state) == {
            "instrument",
            "bucket_volume",
            # T11: consumers grade warm-up against the product's own threshold
            # rather than carrying a copy of it. Added deliberately; this guard
            # is what forced the addition to be declared rather than to arrive.
            "warm_up_buckets",
            "buckets_completed",
            "current_bucket_fill_pct",
            "bucket_duration_seconds",
            "signed_imbalance",
            "signed_pressure_short",
            "signed_pressure_long",
            "signed_pressure_ema",
            # The 3-bucket buy share the panel's third gauge now reads. Declared
            # here on both state branches, like warm_up_buckets above: this guard
            # is what forced the addition to be declared rather than to arrive.
            "composition_buy_pct",
            "cum_signed_volume",
            "persistence_lag1",
            "persistence_lag_k",
            "run_length",
            "sign_flip_rate",
            "imbalance_dispersion",
            "lead_corr_k",
            "pressure_price_divergence",
            "flow_regime",
            "signal_horizon",
            "window_seconds",
            "window_fill_pct",
            "snr",
            "instant_regime",
            "regime_age_seconds",
            "last_update_timestamp",
        }

    @pytest.mark.asyncio
    async def test_mixed_buy_sell_bucket(self, event_bus: EventBus) -> None:
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config(bucket_volume=10))
        ts = datetime(2026, 5, 11, tzinfo=timezone.utc)

        await tracker.on_trade(_trade(side=Side.BUY, volume=7, price=100.0, ts=ts))
        await tracker.on_trade(
            _trade(side=Side.SELL, volume=3, price=101.0, ts=ts + timedelta(seconds=5))
        )

        assert len(updates) == 1
        assert updates[0].signed_imbalance == pytest.approx(0.4)

    @pytest.mark.asyncio
    async def test_overflow_carryover_preserves_metadata(self, event_bus: EventBus) -> None:
        tracker = SVITracker(event_bus, _config(bucket_volume=10))
        ts = datetime(2026, 5, 11, tzinfo=timezone.utc)

        await tracker.on_trade(_trade(side=Side.BUY, volume=15, price=100.0, ts=ts))

        assert tracker._current_bucket.start_time == ts
        assert tracker._current_bucket.start_price == 100.0
        assert tracker._current_bucket.buy_volume == 5

    @pytest.mark.asyncio
    async def test_multi_overflow_buckets_have_metadata(self, event_bus: EventBus) -> None:
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config(bucket_volume=10))
        ts = datetime(2026, 5, 11, tzinfo=timezone.utc)

        await tracker.on_trade(_trade(side=Side.BUY, volume=25, price=100.0, ts=ts))

        assert tracker._total_buckets_completed == 2
        assert tracker._current_bucket.buy_volume == 5
        assert tracker._current_bucket.start_time == ts
        assert tracker._current_bucket.start_price == 100.0
        for bucket in tracker._completed_buckets:
            assert bucket.start_price > 0.0

    @pytest.mark.asyncio
    async def test_reset_session_clears_state(self, event_bus: EventBus) -> None:
        tracker = SVITracker(event_bus, _config(ema_enabled=True))
        await _feed_buckets(tracker, [Side.BUY] * 4)
        generation_before = tracker._reset_generation

        tracker.reset_session()

        assert tracker._total_buckets_completed == 0
        assert tracker._ema is None
        assert tracker._weighted_short is None
        assert tracker._cum_signed_volume == 0
        assert tracker._confirmed_regime == "WARMING_UP"
        assert tracker._pending_regime is None
        assert tracker._pending_count == 0
        assert tracker._confirmed_started_at is None
        assert tracker._last_alert_ts is None
        assert tracker._last_update is None
        assert tracker._reset_generation == generation_before + 1
        assert len(tracker._completed_buckets) == 0


    @pytest.mark.asyncio
    async def test_get_current_state_warming_up_horizon(self, event_bus: EventBus) -> None:
        """Warming-up branch must emit TACTICAL horizon with zero fill."""
        tracker = SVITracker(event_bus, _config())
        state = await tracker.get_current_state("GCM5")

        assert state["signal_horizon"] == "TACTICAL"
        assert state["window_seconds"] == 0.0
        assert state["window_fill_pct"] == 0.0

    @pytest.mark.asyncio
    async def test_get_current_state_post_update_horizon(self, event_bus: EventBus) -> None:
        """After buckets complete, get_current_state must expose the update's horizon."""
        tracker = SVITracker(event_bus, _config())
        await _feed_buckets(tracker, [Side.BUY] * 5)

        state = await tracker.get_current_state("GCM5")

        assert state["signal_horizon"] in {"TACTICAL", "SESSION", "STRUCTURAL"}
        assert state["window_seconds"] >= 0.0
        assert state["window_fill_pct"] >= 0.0


class TestSVIConfirmationMachine:
    """The published flow_regime is confirmed; directional evidence accumulates
    by LONG/SHORT family before TRENDING escalation."""

    def _advance(self, tracker: SVITracker, instant: str, ts: datetime) -> SVIAlert | None:
        return tracker._advance_regime_machine(instant, ts, "GCM5", 0.3, 0.2, 1.0)

    def test_warmup_adopts_first_label_silently(self, event_bus: EventBus) -> None:
        tracker = SVITracker(event_bus, _config())
        ts = datetime(2026, 5, 11, tzinfo=timezone.utc)

        alert = self._advance(tracker, "NEUTRAL", ts)

        assert tracker._confirmed_regime == "NEUTRAL"
        assert alert is None  # silent: warm-up -> rank-0 regime

    def test_flicker_does_not_confirm(self, event_bus: EventBus) -> None:
        """NEUTRAL confirmed, one DRIFT then back to NEUTRAL: stays NEUTRAL, no alert."""
        tracker = SVITracker(event_bus, _config())
        ts = datetime(2026, 5, 11, tzinfo=timezone.utc)
        self._advance(tracker, "NEUTRAL", ts)  # adopt NEUTRAL out of warm-up

        a1 = self._advance(tracker, "DRIFT_LONG", ts + timedelta(seconds=1))
        a2 = self._advance(tracker, "NEUTRAL", ts + timedelta(seconds=2))

        assert tracker._confirmed_regime == "NEUTRAL"
        assert a1 is None and a2 is None

    def test_default_count_confirms_on_three(self, event_bus: EventBus) -> None:
        tracker = SVITracker(event_bus, _config())
        ts = datetime(2026, 5, 11, tzinfo=timezone.utc)
        self._advance(tracker, "NEUTRAL", ts)

        a1 = self._advance(tracker, "DRIFT_LONG", ts + timedelta(seconds=1))
        a2 = self._advance(tracker, "DRIFT_LONG", ts + timedelta(seconds=2))
        a3 = self._advance(tracker, "DRIFT_LONG", ts + timedelta(seconds=3))

        assert a1 is None and a2 is None
        assert tracker._confirmed_regime == "DRIFT_LONG"
        assert a3 is not None
        assert a3.previous_regime == "NEUTRAL"
        assert a3.flow_regime == "DRIFT_LONG"

    def test_direction_family_survives_drift_trending_oscillation(
        self, event_bus: EventBus
    ) -> None:
        tracker = SVITracker(event_bus, _config())
        ts = datetime(2026, 5, 11, tzinfo=timezone.utc)
        self._advance(tracker, "NEUTRAL", ts)

        self._advance(tracker, "DRIFT_LONG", ts + timedelta(seconds=1))
        self._advance(tracker, "TRENDING_LONG", ts + timedelta(seconds=2))
        alert = self._advance(tracker, "DRIFT_LONG", ts + timedelta(seconds=3))

        assert tracker._confirmed_regime == "DRIFT_LONG"
        assert alert is not None

    def test_a_drift_survives_two_quiet_closes_and_dies_on_the_third(
        self, event_bus: EventBus
    ) -> None:
        """The release path is the ordinary confirmation count, nothing else.

        Pins the count from the DRIFT side, which is the direction the release
        travels; `test_default_count_confirms_on_three` pins it from the NEUTRAL
        side. Both are needed: a change to `confirmation_buckets_default` has to
        break something on the path it actually alters.
        """
        tracker = SVITracker(event_bus, _config())
        ts = datetime(2026, 5, 11, tzinfo=timezone.utc)
        self._advance(tracker, "DRIFT_LONG", ts)

        for offset in (1, 2):
            tracker._advance_regime_machine(
                "NEUTRAL", ts + timedelta(seconds=offset), "GCM5", 0.0, 0.0, 0.0
            )
        assert tracker._confirmed_regime == "DRIFT_LONG"

        alert = tracker._advance_regime_machine(
            "NEUTRAL", ts + timedelta(seconds=3), "GCM5", 0.0, 0.0, 0.0
        )

        assert tracker._confirmed_regime == "NEUTRAL"
        assert alert is not None
        assert alert.previous_regime == "DRIFT_LONG"

    def test_a_quiet_close_between_drift_closes_does_not_end_the_drift(
        self, event_bus: EventBus
    ) -> None:
        """The hysteresis that survives: an isolated quiet close resets nothing,
        because the next DRIFT close clears the pending counter.

        This is what the deleted slow-window branch was reaching for, and the
        confirmation counter already provides it without consulting a statistic.
        """
        tracker = SVITracker(event_bus, _config())
        ts = datetime(2026, 5, 11, tzinfo=timezone.utc)
        self._advance(tracker, "DRIFT_LONG", ts)

        for offset, instant in enumerate(
            ["NEUTRAL", "DRIFT_LONG", "NEUTRAL", "DRIFT_LONG", "NEUTRAL"], start=1
        ):
            tracker._advance_regime_machine(
                instant, ts + timedelta(seconds=offset), "GCM5", 0.0, 0.0, 0.0
            )

        assert tracker._confirmed_regime == "DRIFT_LONG"

    def test_escalation_confirms_on_two(self, event_bus: EventBus) -> None:
        """DRIFT -> TRENDING outranks the confirmed regime, so it confirms in 2."""
        tracker = SVITracker(event_bus, _config())
        ts = datetime(2026, 5, 11, tzinfo=timezone.utc)
        self._advance(tracker, "NEUTRAL", ts)
        # Confirm DRIFT_LONG first (default 3).
        for offset in (1, 2, 3):
            self._advance(tracker, "DRIFT_LONG", ts + timedelta(seconds=offset))
        assert tracker._confirmed_regime == "DRIFT_LONG"

        a1 = self._advance(tracker, "TRENDING_LONG", ts + timedelta(seconds=4))
        a2 = self._advance(tracker, "TRENDING_LONG", ts + timedelta(seconds=5))

        assert a1 is None
        assert tracker._confirmed_regime == "TRENDING_LONG"
        assert a2 is not None
        assert a2.previous_regime == "DRIFT_LONG"
        assert a2.flow_regime == "TRENDING_LONG"

    def test_cooldown_backstop_suppresses_nonescalation(self, event_bus: EventBus) -> None:
        """A non-escalating confirmation within the cooldown updates state but
        suppresses its alert; the NEXT alert's previous_regime is the suppressed
        regime (state stayed truthful)."""
        tracker = SVITracker(event_bus, _config(cooldown_seconds=120))
        ts = datetime(2026, 5, 11, tzinfo=timezone.utc)
        self._advance(tracker, "NEUTRAL", ts)
        # Confirm the LONG family as DRIFT, then escalate to TRENDING_LONG.
        for offset in (1, 2, 3):
            self._advance(tracker, "TRENDING_LONG", ts + timedelta(seconds=offset))
        self._advance(tracker, "TRENDING_LONG", ts + timedelta(seconds=4))
        first = self._advance(tracker, "TRENDING_LONG", ts + timedelta(seconds=5))
        assert first is not None  # escalation over NEUTRAL

        # DRIFT_SHORT (rank 0 <= TRENDING rank 3) confirmed 1s later, within cooldown:
        # state updates to DRIFT_SHORT but the alert is suppressed.
        for offset in (6, 7, 8):
            suppressed = self._advance(tracker, "DRIFT_SHORT", ts + timedelta(seconds=offset))
        assert tracker._confirmed_regime == "DRIFT_SHORT"
        assert suppressed is None

        # Reversing family first confirms DRIFT_LONG, then escalates to TRENDING_LONG.
        for offset in (9, 10, 11, 12):
            self._advance(tracker, "TRENDING_LONG", ts + timedelta(seconds=offset))
        resumed = self._advance(tracker, "TRENDING_LONG", ts + timedelta(seconds=13))
        assert resumed is not None
        assert resumed.previous_regime == "DRIFT_LONG"

    def test_alert_message_carries_snr_and_count(self, event_bus: EventBus) -> None:
        tracker = SVITracker(event_bus, _config())
        ts = datetime(2026, 5, 11, tzinfo=timezone.utc)
        self._advance(tracker, "NEUTRAL", ts)
        for offset in (1, 2):
            tracker._advance_regime_machine(
                "DRIFT_LONG", ts + timedelta(seconds=offset), "GCM5", 0.3, 0.2, 1.5
            )
        alert = tracker._advance_regime_machine(
            "DRIFT_LONG", ts + timedelta(seconds=3), "GCM5", 0.3, 0.2, 1.5
        )

        assert alert is not None
        assert "snr=+1.500" in alert.message
        assert "confirmed over 3 buckets" in alert.message


class TestSVIConfirmationIntegration:
    """End-to-end: real buckets prove the published flow_regime is confirmed."""

    @pytest.mark.asyncio
    async def test_single_flip_does_not_change_confirmed_regime(
        self, event_bus: EventBus
    ) -> None:
        """A neutral tape with a single DRIFT bucket keeps flow_regime NEUTRAL and
        publishes no alert (a single instant flip cannot meet the default count)."""
        updates: list[SVIUpdate] = []
        alerts: list[SVIAlert] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        event_bus.subscribe(SVIAlert, alerts.append)
        # short_window=1 keeps the single 55:45 lean from lingering in the window,
        # so it produces exactly one DRIFT_LONG instant (0.05 < 0.10 < 0.13).
        tracker = SVITracker(event_bus, _config(bucket_volume=100, short_window=1))

        await _feed_split_buckets(
            tracker,
            [(50, 50), (50, 50), (50, 50), (50, 50), (55, 45), (50, 50), (50, 50)],
        )

        # The confirmed regime never leaves WARMING_UP -> NEUTRAL despite transient
        # instant flips (the single DRIFT_LONG never meets the default count of 3).
        assert updates[-1].flow_regime == "NEUTRAL"
        assert all(u.flow_regime in {"WARMING_UP", "NEUTRAL"} for u in updates)
        assert [u.instant_regime for u in updates].count("DRIFT_LONG") == 1
        assert alerts == []


class TestSVIHorizon:
    """D4: signal_horizon = classify_horizon(confirmed regime age)."""

    @pytest.mark.asyncio
    async def test_warming_up_is_tactical(self, event_bus: EventBus) -> None:
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config())

        await _feed_buckets(tracker, [Side.BUY] * 2)  # below directional_min

        assert updates[-1].flow_regime == "WARMING_UP"
        assert updates[-1].signal_horizon == SignalHorizon.TACTICAL
        assert updates[-1].regime_age_seconds == 0.0

    @pytest.mark.asyncio
    async def test_fresh_confirmed_regime_is_tactical(self, event_bus: EventBus) -> None:
        """A regime just confirmed at 1s bucket spacing has age < 60s -> TACTICAL."""
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config())

        await _feed_buckets(tracker, [Side.BUY] * 5)  # confirms TRENDING_LONG

        assert updates[-1].flow_regime == "TRENDING_LONG"
        assert updates[-1].regime_age_seconds < 60.0
        assert updates[-1].signal_horizon == SignalHorizon.TACTICAL

    @pytest.mark.asyncio
    async def test_long_held_regime_is_structural(self, event_bus: EventBus) -> None:
        """A confirmed regime whose run spans 31+ min of bucket time -> STRUCTURAL."""
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config())
        # 600 s between buckets; 8 buckets => the DRIFT/TRENDING run is well over
        # 1800 s old by the final bucket.
        prices = [100.0 + index for index in range(8)]
        start = datetime(2026, 5, 11, tzinfo=timezone.utc)
        for index in range(8):
            await tracker.on_trade(
                _trade(side=Side.BUY, price=prices[index], ts=start + timedelta(seconds=600 * index))
            )

        assert updates[-1].regime_age_seconds > 1800.0
        assert updates[-1].signal_horizon == SignalHorizon.STRUCTURAL


class TestSVIResetGuard:
    """D8: reset_session during a bucket close abandons the post-await tail."""

    @pytest.mark.asyncio
    async def test_reset_during_publish_abandons_carry(self, event_bus: EventBus) -> None:
        alerts: list[SVIAlert] = []
        event_bus.subscribe(SVIAlert, alerts.append)
        tracker = SVITracker(event_bus, _config(bucket_volume=10))

        def reset_on_update(_update: SVIUpdate) -> None:
            tracker.reset_session()

        event_bus.subscribe(SVIUpdate, reset_on_update)
        ts = datetime(2026, 5, 11, tzinfo=timezone.utc)

        # One trade overflows the bucket (10 of 15): the closing bucket carries a
        # 5-lot overflow. The reset fires during the SVIUpdate publish, so the
        # carry swap (which would restore 5 lots) must be abandoned.
        await tracker.on_trade(_trade(side=Side.BUY, volume=15, price=100.0, ts=ts))

        assert tracker._current_bucket.total_volume == 0  # carry NOT restored
        assert tracker._total_buckets_completed == 0  # reset wiped the count
        assert alerts == []


# ---------------------------------------------------------------------------
# D9 — production-config behavioral suite (TestGoldConfigEmission analog).
#
# The toy-config tests above use tiny windows and extreme imbalances; they
# never exercise SVIConfig() (500-lot buckets, 10/50/30 windows,
# 0.13/0.40/0.05 thresholds) end-to-end. That is the same blind spot that hid
# the dead buy/sell production path before TestGoldConfigEmission. These
# scenarios drive the *real* gold config with deterministic random.Random
# generators (documented seeds) and assert both semantic regime bounds and the
# exact seeded counts they produce.
#
# Bucket construction (per the sprint spec): 500-lot buckets, two prints each
# (one BUY of ``buy`` lots, one SELL of ``500 - buy``), closes spaced 750 s
# apart, ``buy = round(500 * (1 + imb) / 2)`` for a per-bucket signed imbalance
# ``imb`` in [-1, 1]. A single price per bucket means each bucket's within-span
# return is zero and the inter-bucket (close-to-close) moves carry the trend.
# ---------------------------------------------------------------------------

_GOLD_SEED = 20260611
_GOLD_START_PRICE = 2000.0
_GOLD_BUCKET = SVIConfig().bucket_volume
"""Lots per generated slug, taken FROM the config rather than from a literal.

Every generator below emits one slug per intended bucket and the scenario feeds
each slug at its own timestamp, so the tape is only faithful while one slug
closes exactly one bucket. It was written as a literal 500, which silently
stopped being true when D234's follow-on moved gold to 400: the tracker then
re-partitioned each 500-lot slug across bucket boundaries, so a bucket carried
the tail of one slug and the head of the next. That does not weaken the
scenarios evenly, it changes what they are. The anti-persistent tape lost CHOPPY
outright, because an AR(1) sign sequence smears when its terms are resampled
across boundaries, and the moderate grind's peak |signed_pressure_short| rose
from 0.08 to 0.157 out of blended buckets rather than out of any pressure the
generator produced.

The imbalance per slug is unchanged by this, so the regimes are unchanged: only
the lot COUNT carrying each imbalance moves, and signed pressure is a ratio.
"""


def _clip_imb(value: float) -> float:
    """Clamp a signed imbalance into the physical [-1, 1] range."""
    return max(-1.0, min(1.0, value))


def _buy_lots(imb: float) -> int:
    return round(_GOLD_BUCKET * (1.0 + imb) / 2.0)


def _steady_trend_buckets(seed: int, n: int = 120) -> list[tuple[int, int, float]]:
    """Steady one-sided buy lean comfortably above the TRENDING gate, with a
    rewarded up-trend: price += 3.0*imb + N(0, 2.0). Drives TRENDING_LONG (D1).

    The lean is expressed as a multiple of ``regime_pressure_threshold`` rather
    than as an absolute imbalance. It was written as 0.15 against a gate of 0.13,
    which is the same 1.15x, and the comment beside it read "above prod p95" --
    the gate IS that p95, so the intent was always relative and only the spelling
    was absolute. Written absolutely it decays with every recalibration: at the
    0.145 gate a fixed 0.15 lean sits 3% above the gate instead of 15% above it,
    the short-window mean straddles it, and the scenario silently stops being a
    steady trend at all. The noise term is left absolute because it is sampling
    dispersion, not flow structure.
    """
    rng = random.Random(seed)
    price = _GOLD_START_PRICE
    lean = 1.15 * SVIConfig().regime_pressure_threshold
    out: list[tuple[int, int, float]] = []
    for _ in range(n):
        imb = _clip_imb(lean + rng.gauss(0.0, 0.13))
        buy = _buy_lots(imb)
        price += 3.0 * imb + rng.gauss(0.0, 2.0)
        out.append((buy, _GOLD_BUCKET - buy, price))
    return out


def _moderate_grind_buckets(
    direction: int, n: int = 40, imbalance: float = 0.08
) -> list[tuple[int, int, float]]:
    """Deterministic sub-pressure directional grind that never clears 0.13."""
    price = _GOLD_START_PRICE
    out: list[tuple[int, int, float]] = []
    signed_imbalance = direction * imbalance
    for _ in range(n):
        buy = _buy_lots(signed_imbalance)
        price += direction * 0.25
        out.append((buy, _GOLD_BUCKET - buy, price))
    return out


def _neutral_tape_buckets(seed: int, n: int = 120) -> list[tuple[int, int, float]]:
    """Balanced flow (mu=0) on a pure price random walk: no directional edge,
    no systematic divergence."""
    rng = random.Random(seed)
    price = _GOLD_START_PRICE
    out: list[tuple[int, int, float]] = []
    for _ in range(n):
        imb = _clip_imb(rng.gauss(0.0, 0.15))
        buy = _buy_lots(imb)
        price += rng.gauss(0.0, 2.0)
        out.append((buy, _GOLD_BUCKET - buy, price))
    return out


def _absorption_buckets(seed: int, n: int = 120) -> list[tuple[int, int, float]]:
    """Persistent buy lean (mu=0.12) into an adverse grind: price -= 2.0*imb -
    N(0, 2.0) (i.e. price += -2.0*imb + noise). Buy pressure with falling price
    is the ABSORBING divergence."""
    rng = random.Random(seed)
    price = _GOLD_START_PRICE
    out: list[tuple[int, int, float]] = []
    for _ in range(n):
        imb = _clip_imb(0.12 + rng.gauss(0.0, 0.13))
        buy = _buy_lots(imb)
        price += -2.0 * imb + rng.gauss(0.0, 2.0)
        out.append((buy, _GOLD_BUCKET - buy, price))
    return out


def _anti_persistent_buckets(seed: int, n: int = 120) -> list[tuple[int, int, float]]:
    """Mean-reverting flow: imb_t = -0.3*imb_{t-1} + N(0, 0.15) (AR(1), phi=-0.3)
    on a price random walk. Negative lag-1 autocorrelation with near-zero mean
    drives CHOPPY."""
    rng = random.Random(seed)
    price = _GOLD_START_PRICE
    prev = 0.0
    out: list[tuple[int, int, float]] = []
    for _ in range(n):
        imb = _clip_imb(-0.3 * prev + rng.gauss(0.0, 0.15))
        prev = imb
        buy = _buy_lots(imb)
        price += rng.gauss(0.0, 2.0)
        out.append((buy, _GOLD_BUCKET - buy, price))
    return out


async def _run_gold_scenario(
    buckets: list[tuple[int, int, float]],
) -> tuple[list[SVIUpdate], list[SVIAlert]]:
    """Feed a bucket list through the real for_gold() tracker at 750 s close
    spacing and return the per-bucket updates and the emitted alerts."""
    bus = EventBus()
    updates: list[SVIUpdate] = []
    alerts: list[SVIAlert] = []
    bus.subscribe(SVIUpdate, updates.append)
    bus.subscribe(SVIAlert, alerts.append)
    tracker = SVITracker(bus, SVIConfig())
    start = datetime(2026, 5, 11, tzinfo=timezone.utc)
    for index, (buy, sell, price) in enumerate(buckets):
        ts = start + timedelta(seconds=750 * index)
        if buy > 0:
            await tracker.on_trade(_trade(side=Side.BUY, volume=buy, price=price, ts=ts))
        if sell > 0:
            await tracker.on_trade(_trade(side=Side.SELL, volume=sell, price=price, ts=ts))
    return updates, alerts


def _confirmed_run_lengths(confirmed: list[str]) -> list[int]:
    """Run-length encode a confirmed-regime sequence."""
    runs: list[int] = []
    current: str | None = None
    for regime in confirmed:
        if regime == current:
            runs[-1] += 1
        else:
            runs.append(1)
            current = regime
    return runs


# Pinned seeded observations at _GOLD_SEED = 20260611 (captured once from the
# generators at implementation time; regenerate only if a generator changes).
# Steady trend: 62 of the 81 buckets 40..120 confirm TRENDING_LONG; 11 alerts.
_PIN_STEADY_TL_TAIL = 62
_PIN_STEADY_ALERTS = 11
# Neutral tape: zero ABSORBING among 111 classified buckets; 7 confirmed changes.
_PIN_NEUTRAL_ABSORBING = 0
_PIN_NEUTRAL_CHANGES = 7
# Absorption grind: first ABSORBING confirms at bucket 31; 40 of the 91 buckets
# 30..120 are ABSORBING.
_PIN_ABSORB_FIRST = 31
_PIN_ABSORB_COUNT_TAIL = 40
# Anti-persistent: 99 of the 101 buckets 20..120 confirm CHOPPY.
_PIN_CHOPPY_TAIL = 99


class TestGoldConfigRegimes:
    """D9: end-to-end regime behaviour under the real SVIConfig().

    Seed is pinned (``_GOLD_SEED``); the exact counts below were captured once
    at implementation time from the values printed by the generators and are
    pinned alongside the semantic bounds. Never weaken a bound to make flaky
    logic pass — a missed bound is an implementation defect.
    """

    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        ("direction", "expected"),
        [(1, "DRIFT_LONG"), (-1, "DRIFT_SHORT")],
    )
    async def test_moderate_grind_confirms_direction(
        self, direction: int, expected: str
    ) -> None:
        updates, _alerts = await _run_gold_scenario(_moderate_grind_buckets(direction))

        classified = [u for u in updates if u.buckets_completed >= 5]
        directional = [u for u in classified if u.flow_regime == expected]
        assert max(abs(u.signed_pressure_short) for u in classified) < 0.13
        assert len(directional) >= 0.90 * len(classified)
        assert classified[-1].flow_regime == expected
        assert all(u.flow_regime != "NEUTRAL" for u in classified)

    @pytest.mark.asyncio
    async def test_directional_pause_does_not_confirm_neutral(self) -> None:
        buckets = (
            _moderate_grind_buckets(1, n=25)
            + _moderate_grind_buckets(1, n=4, imbalance=0.0)
            + _moderate_grind_buckets(1, n=10)
        )
        updates, _alerts = await _run_gold_scenario(buckets)

        pause = [u.flow_regime for u in updates[25:29]]
        longest_neutral = 0
        current_neutral = 0
        for regime in pause:
            current_neutral = current_neutral + 1 if regime == "NEUTRAL" else 0
            longest_neutral = max(longest_neutral, current_neutral)
        assert longest_neutral <= 2
        assert updates[-1].flow_regime == "DRIFT_LONG"

    @pytest.mark.asyncio
    async def test_reversal_confirms_trending_short_within_two_qualifying_buckets(
        self,
    ) -> None:
        buckets = _moderate_grind_buckets(
            1, n=40, imbalance=0.128
        ) + _moderate_grind_buckets(
            -1, n=20, imbalance=0.20
        )
        updates, _alerts = await _run_gold_scenario(buckets)

        reversal = updates[40:]
        first_instant = next(
            index for index, update in enumerate(reversal) if update.instant_regime == "TRENDING_SHORT"
        )
        first_confirmed = next(
            index for index, update in enumerate(reversal) if update.flow_regime == "TRENDING_SHORT"
        )
        assert first_confirmed - first_instant <= 1
        assert reversal[first_confirmed].signed_pressure_long > 0.0

    @pytest.mark.asyncio
    async def test_post_reset_directional_read_is_live_at_five_buckets(self) -> None:
        updates, _alerts = await _run_gold_scenario(_moderate_grind_buckets(1, n=5))

        assert updates[-1].buckets_completed == 5
        assert updates[-1].instant_regime == "DRIFT_LONG"
        assert updates[-1].flow_regime == "DRIFT_LONG"

    @pytest.mark.asyncio
    async def test_steady_trend_is_trending_long(self) -> None:
        updates, alerts = await _run_gold_scenario(_steady_trend_buckets(_GOLD_SEED))

        confirmed = [u.flow_regime for u in updates]
        # Buckets 40..120 (0-indexed 39..119) are well past every warm-up gate.
        tail = confirmed[39:]
        counts = {regime: tail.count(regime) for regime in set(tail)}
        plurality = max(counts, key=counts.get)

        # Semantic bounds (must hold for ANY faithful steady-trend tape):
        assert "TRENDING_LONG" in confirmed
        assert plurality == "TRENDING_LONG"
        assert "TRENDING_SHORT" not in confirmed

        # Exact seeded values (pinned from the probe):
        assert counts["TRENDING_LONG"] == _PIN_STEADY_TL_TAIL
        assert len(alerts) == _PIN_STEADY_ALERTS

    @pytest.mark.asyncio
    async def test_neutral_tape_is_stable_and_directionless(self) -> None:
        updates, _alerts = await _run_gold_scenario(_neutral_tape_buckets(_GOLD_SEED))

        confirmed = [u.flow_regime for u in updates]
        # Classified buckets = those past directional_min_buckets (5).
        classified = [u for u in updates if u.buckets_completed >= 5]
        absorbing = sum(1 for u in classified if u.flow_regime == "ABSORBING")
        changes = sum(1 for a, b in zip(confirmed, confirmed[1:], strict=False) if a != b)
        run_lengths = _confirmed_run_lengths(confirmed)

        # Semantic bounds:
        assert not any(r in {"TRENDING_LONG", "TRENDING_SHORT"} for r in confirmed)
        assert absorbing <= 0.02 * len(classified)
        # Every confirmed run holds for at least 2 buckets (stability invariant).
        assert min(run_lengths) >= 2

        # Exact seeded values (pinned from the probe):
        assert absorbing == _PIN_NEUTRAL_ABSORBING
        assert changes == _PIN_NEUTRAL_CHANGES

    @pytest.mark.asyncio
    async def test_absorption_grind_fires_absorbing(self) -> None:
        updates, _alerts = await _run_gold_scenario(_absorption_buckets(_GOLD_SEED))

        confirmed = [u.flow_regime for u in updates]
        # Buckets 30..120 (0-indexed 29..119): snr window full, ABSORBING live.
        window = confirmed[29:]
        absorbing_share = window.count("ABSORBING") / len(window)
        # First confirmed ABSORBING must land by bucket 60 (index 59).
        first_absorbing = next(
            (i + 1 for i, r in enumerate(confirmed) if r == "ABSORBING"), None
        )

        # Semantic bounds:
        assert first_absorbing is not None and first_absorbing <= 60
        assert absorbing_share >= 0.30

        # Exact seeded values (pinned from the probe):
        assert first_absorbing == _PIN_ABSORB_FIRST
        assert window.count("ABSORBING") == _PIN_ABSORB_COUNT_TAIL

    @pytest.mark.asyncio
    async def test_anti_persistent_is_choppy(self) -> None:
        updates, _alerts = await _run_gold_scenario(_anti_persistent_buckets(_GOLD_SEED))

        confirmed = [u.flow_regime for u in updates]
        tail = confirmed[19:]  # past warm_up_buckets (20), where CHOPPY is live
        counts = {regime: tail.count(regime) for regime in set(tail)}
        plurality = max(counts, key=counts.get)

        # Semantic bounds:
        assert "CHOPPY" in confirmed
        assert plurality == "CHOPPY"

        # Exact seeded values (pinned from the probe):
        assert counts["CHOPPY"] == _PIN_CHOPPY_TAIL


class TestSVIGapCoverage:
    """G6: previously-untested paths — mixed-composition overflow split,
    _lead_corr arithmetic, and get_recent_buckets shape/order/slicing."""

    @pytest.mark.asyncio
    async def test_mixed_composition_overflow_split(self, event_bus: EventBus) -> None:
        """BUY 450 then SELL 120 closes a 500-lot bucket: the closed bucket is
        450/50 (signed_imbalance 0.8) and the 70-lot SELL overflow carries."""
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config(bucket_volume=500))
        ts = datetime(2026, 5, 11, tzinfo=timezone.utc)

        await tracker.on_trade(_trade(side=Side.BUY, volume=450, price=100.0, ts=ts))
        await tracker.on_trade(
            _trade(side=Side.SELL, volume=120, price=100.0, ts=ts + timedelta(seconds=1))
        )

        assert tracker._total_buckets_completed == 1
        closed = tracker._completed_buckets[-1]
        assert closed.buy_volume == 450
        assert closed.sell_volume == 50
        assert closed.signed_imbalance == pytest.approx(0.8)
        # The 70-lot SELL overflow becomes the carry bucket.
        assert tracker._current_bucket.buy_volume == 0
        assert tracker._current_bucket.sell_volume == 70
        assert updates[-1].signed_imbalance == pytest.approx(0.8)

    def test_lead_corr_three_bucket_oracle(self, event_bus: EventBus) -> None:
        """Hand-computed _lead_corr over a 3-bucket window with k_lead=1.

        future_returns are next-bucket returns: for index 0..len-k_lead-1,
        sum(rets[index+1 : index+2]). With rets=[0.0, -1.0, 2.0] this is
        [rets[1], rets[2]] = [-1.0, 2.0], aligned against imbs[:2]=[0.5, -0.3].
        Pearson over the two pairs (0.5,-1.0) and (-0.3,2.0):
          dx=[0.4,-0.4], dy=[-1.5,1.5]; cov=-1.2; var_x=0.32, var_y=4.5;
          corr = -1.2 / sqrt(0.32*4.5) = -1.2 / 1.2 = -1.0.
        """
        tracker = SVITracker(event_bus, _config())

        result = tracker._lead_corr([0.5, -0.3, 0.1], [0.0, -1.0, 2.0], 1)
        assert result == pytest.approx(-1.0)

        # Degenerate guards: k_lead >= len -> 0.0; mismatched lengths -> 0.0.
        assert tracker._lead_corr([0.5, -0.3], [0.0, -1.0], 2) == 0.0
        assert tracker._lead_corr([0.5, -0.3, 0.1], [0.0, -1.0], 1) == 0.0

    @pytest.mark.asyncio
    async def test_get_recent_buckets_shape_order_and_slicing(
        self, event_bus: EventBus
    ) -> None:
        """get_recent_buckets returns the last n completed buckets, newest last,
        each a fully-keyed dict; n larger than available returns all."""
        tracker = SVITracker(event_bus, _config(bucket_volume=10))
        # Five buckets at increasing prices so order is verifiable.
        await _feed_buckets(
            tracker, [Side.BUY] * 5, [100.0, 101.0, 102.0, 103.0, 104.0]
        )

        recent = await tracker.get_recent_buckets("GCM5", n=3)
        assert len(recent) == 3
        # Newest-last ordering: end prices ascend across the slice.
        assert [b["end_price"] for b in recent] == [102.0, 103.0, 104.0]
        assert set(recent[0]) == {
            "instrument",
            "start_time",
            "end_time",
            "buy_volume",
            "sell_volume",
            "signed_imbalance",
            "duration_seconds",
            "trade_count",
            "start_price",
            "end_price",
        }
        assert recent[0]["instrument"] == "GCM5"

        # n larger than the number of completed buckets returns them all.
        all_recent = await tracker.get_recent_buckets("GCM5", n=50)
        assert len(all_recent) == 5
        assert [b["end_price"] for b in all_recent] == [100.0, 101.0, 102.0, 103.0, 104.0]


class TestSVICompositionBuyPct:
    """The 3-bucket buy/sell composition that replaces PRESSURE · SLOW on the panel.

    Definition, in one place: ``sum(buy_volume) / sum(total_volume)`` over the last
    three CLOSED buckets.

    An earlier version of this docstring claimed the sum-over-sum form made it
    volume-weighted and therefore different from the mean of the three buckets'
    buy shares. That is false here and was measured to be false: ``_close_bucket``
    trims overflow back to ``bucket_volume``, so every closed bucket carries the
    same volume and the two forms are the same number. It is in fact exactly
    ``(1 + signed_pressure(3)) / 2``. What is distinct is the WINDOW and the
    render, not the arithmetic, so the tests below pin the window and the
    closed-only rule and do NOT pretend to discriminate a weighting that has no
    effect.
    """

    @pytest.mark.asyncio
    async def test_window_is_the_last_three_buckets(self, event_bus: EventBus) -> None:
        """Five buckets whose 1-, 2-, 3- and 5-bucket ratios are all different.

        buy/sell per bucket: (10,0) (0,10) (2,8) (8,2) (7,3), bucket_volume 10.
          last 1 bucket   ->  7/10 = 0.70
          last 2 buckets  -> 15/20 = 0.75
          last 3 buckets  -> 17/30 = 0.5667   <- the only correct answer
          all 5 buckets   -> 27/50 = 0.54
        Any other window therefore fails this assertion rather than passing by
        coincidence, which is the whole reason the splits are shaped this way.
        """
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config())

        await _feed_split_buckets(tracker, [(10, 0), (0, 10), (2, 8), (8, 2), (7, 3)])

        assert updates[-1].composition_buy_pct == pytest.approx(17 / 30)

    @pytest.mark.asyncio
    async def test_the_bucket_still_filling_is_excluded(
        self, event_bus: EventBus
    ) -> None:
        """Only closed buckets count, so a fresh print cannot move the gauge.

        (2,8) then (8,2) closes two buckets at 10/20 = 0.50. A further 9-lot BUY
        does not close a third, and if it were counted the reading would be
        19/29 = 0.655, so the two answers are far apart. This is the property
        that makes the bar deliberately a few minutes stale rather than jumpy,
        and it is what the volume-clock buys.

        Asserted on the last PUBLISHED update because the open bucket produces
        no update of its own: the check is that the reading did not change, and
        that no third bucket closed. Then one more lot DOES close the third
        bucket, which is what makes the ``get_current_state`` assertions worth
        keeping: the warm branch carries the published value rather than
        recomputing it, so a single reading there pins the wiring and nothing
        else. Two readings either side of a close pin that it tracks.
        """
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config())

        await _feed_split_buckets(tracker, [(2, 8), (8, 2)])
        await tracker.on_trade(_trade(side=Side.BUY, volume=9, price=100.0))

        assert tracker._total_buckets_completed == 2
        assert tracker._current_bucket.buy_volume == 9
        assert updates[-1].composition_buy_pct == pytest.approx(0.5)
        state = await tracker.get_current_state("GCM5")
        assert state["composition_buy_pct"] == pytest.approx(0.5)

        # One more lot fills that bucket to 10 and closes it, giving three closed
        # buckets of (2,8), (8,2), (10,0) = 20 buying of 30. The reading moves ONLY
        # here, which is what separates "the open bucket is excluded" from "the
        # state is frozen": a warm branch returning a constant would pass the
        # assertion above and fail this one.
        await tracker.on_trade(_trade(side=Side.BUY, volume=1, price=100.0))

        assert tracker._total_buckets_completed == 3
        state = await tracker.get_current_state("GCM5")
        assert state["composition_buy_pct"] == pytest.approx(20 / 30)

    @pytest.mark.asyncio
    async def test_partial_window_uses_the_buckets_that_exist(
        self, event_bus: EventBus
    ) -> None:
        """Fewer than three closed buckets reports over what closed, not None.

        This matches _signed_pressure, which also slices ``[-window:]`` and does
        not wait for a full window. (3,7) then (8,2) is 11/20 = 0.55.
        """
        updates: list[SVIUpdate] = []
        event_bus.subscribe(SVIUpdate, updates.append)
        tracker = SVITracker(event_bus, _config())

        await _feed_split_buckets(tracker, [(3, 7), (8, 2)])

        assert updates[0].composition_buy_pct == pytest.approx(0.3)
        assert updates[-1].composition_buy_pct == pytest.approx(0.55)

    @pytest.mark.asyncio
    async def test_is_none_before_any_bucket_closes(self, event_bus: EventBus) -> None:
        """The cold get_current_state branch reports None, not 0.0 and not 0.5.

        Zero is a real reading (an all-sell window) and 0.5 is a real reading
        (a balanced one), so neither can double as "no data yet". The panel
        needs to render an empty gauge rather than a full bearish or a
        half-full one on a tracker that has seen nothing.
        """
        tracker = SVITracker(event_bus, _config())

        state = await tracker.get_current_state("GCM5")
        assert state["composition_buy_pct"] is None

        # And it is populated on the warm branch once a bucket has closed.
        await _feed_split_buckets(tracker, [(6, 4)])
        warm = await tracker.get_current_state("GCM5")
        assert warm["composition_buy_pct"] == pytest.approx(0.6)
