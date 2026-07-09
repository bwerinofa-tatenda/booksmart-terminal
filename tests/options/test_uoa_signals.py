"""Tests for UOA signal provider and real-time alert generation."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock

import pytest

from booksmart.core.event_bus import EventBus
from booksmart.options.uoa import (
    CALIBRATED_UOA_CONFIG,
    Moneyness,
    OptionSide,
    OptionTrade,
    RateLimitConfig,
    Severity,
    TradeSide,
    UOAAlert,
    UOADetector,
    UOAEvent,
    UOASignalProvider,
    UOASignalType,
)


@pytest.fixture
def event_bus() -> EventBus:
    """Create a fresh event bus for each test."""
    return EventBus()


@pytest.fixture
def signal_provider(event_bus: EventBus) -> UOASignalProvider:
    """Create a signal provider with default config."""
    return UOASignalProvider(event_bus)


@pytest.fixture
def sample_uoa_event() -> UOAEvent:
    """Create a sample UOA event for testing."""
    return UOAEvent(
        timestamp=datetime.now(timezone.utc),
        symbol="OGJ6C2800",
        underlying="GC",
        strike=2800.0,
        expiry=datetime.now(timezone.utc) + timedelta(days=30),
        option_type=OptionSide.CALL,
        signal_type=UOASignalType.BLOCK_TRADE,
        volume=500,
        open_interest=1000,
        volume_oi_ratio=0.5,
        volume_vs_adv=3.5,
        delta=0.45,
        premium=250000.0,
        trade_side=TradeSide.BUY,
        dte=30,
        moneyness=Moneyness.ATM,
        severity=Severity.HIGH,
    )


class TestUOASignalProviderInit:
    """Test UOASignalProvider initialization."""

    def test_init_default_config(self, event_bus: EventBus):
        provider = UOASignalProvider(event_bus)
        assert provider._rate_config.low_medium_cooldown_sec == 300
        assert provider._rate_config.high_cooldown_sec == 60
        assert provider._rate_config.extreme_cooldown_sec == 60

    def test_init_custom_config(self, event_bus: EventBus):
        config = RateLimitConfig(
            low_medium_cooldown_sec=600,
            high_cooldown_sec=120,
            extreme_cooldown_sec=30,
        )
        provider = UOASignalProvider(event_bus, rate_config=config)
        assert provider._rate_config.low_medium_cooldown_sec == 600
        assert provider._rate_config.high_cooldown_sec == 120

    def test_start_subscribes_to_event_bus(self, event_bus: EventBus):
        provider = UOASignalProvider(event_bus)
        assert event_bus.subscriber_count(UOAEvent) == 0
        provider.start()
        assert event_bus.subscriber_count(UOAEvent) == 1

    def test_stop_unsubscribes_from_event_bus(self, event_bus: EventBus):
        provider = UOASignalProvider(event_bus)
        provider.start()
        assert event_bus.subscriber_count(UOAEvent) == 1
        provider.stop()
        assert event_bus.subscriber_count(UOAEvent) == 0


class TestSeverityFiltering:
    """Test severity-based alert filtering."""

    def test_extreme_always_alerts(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.severity = Severity.EXTREME
        assert signal_provider._should_alert(sample_uoa_event) is True

    def test_high_always_alerts(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.severity = Severity.HIGH
        assert signal_provider._should_alert(sample_uoa_event) is True

    def test_medium_alerts_during_killzone(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.severity = Severity.MEDIUM
        signal_provider.set_killzone_active(True, "NY2")
        assert signal_provider._should_alert(sample_uoa_event) is True

    def test_medium_blocked_outside_killzone(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.severity = Severity.MEDIUM
        signal_provider.set_killzone_active(False)
        assert signal_provider._should_alert(sample_uoa_event) is False

    def test_low_never_alerts(self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent):
        sample_uoa_event.severity = Severity.LOW
        signal_provider.set_killzone_active(True, "NY2")
        assert signal_provider._should_alert(sample_uoa_event) is False


class TestCalibratedBlockAlerting:
    """End-to-end: a calibrated MEDIUM block alerts only during killzones."""

    def _medium_block_event(self) -> UOAEvent:
        # 80 contracts * $15 * 100 = $120,000 -> MEDIUM block under the calibration.
        detector = UOADetector(CALIBRATED_UOA_CONFIG)
        trade = OptionTrade(
            timestamp=datetime.now(timezone.utc),
            symbol="OGJ6C2800",
            underlying="GC",
            strike=2800.0,
            expiry=datetime.now(timezone.utc) + timedelta(days=30),
            option_type=OptionSide.CALL,
            price=15.0,
            size=80,
            exchange="COMEX",
        )
        events = detector.process_trade(trade)
        event = next(e for e in events if e.signal_type == UOASignalType.BLOCK_TRADE)
        assert event.severity == Severity.MEDIUM
        return event

    def test_calibrated_medium_block_alerts_in_killzone(
        self, signal_provider: UOASignalProvider
    ):
        event = self._medium_block_event()
        signal_provider.set_killzone_active(True, "NY2")
        assert signal_provider._should_alert(event) is True

    def test_calibrated_medium_block_blocked_outside_killzone(
        self, signal_provider: UOASignalProvider
    ):
        event = self._medium_block_event()
        signal_provider.set_killzone_active(False)
        assert signal_provider._should_alert(event) is False


class TestRateLimiting:
    """Test rate limiting behavior."""

    def test_first_alert_passes(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        assert signal_provider._passes_rate_limit(sample_uoa_event) is True

    def test_extreme_rate_limited_within_cooldown(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.severity = Severity.EXTREME
        # Simulate previous alert
        signal_provider._update_rate_limit(sample_uoa_event)
        # EXTREME now has a 60s cooldown (defense in depth) — no longer exempt.
        assert signal_provider._passes_rate_limit(sample_uoa_event) is False

    def test_extreme_passes_after_cooldown(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.severity = Severity.EXTREME
        key = f"{sample_uoa_event.symbol}:{sample_uoa_event.severity.value}"
        signal_provider._state.last_alert_time[key] = datetime.now(timezone.utc) - timedelta(
            seconds=120
        )
        assert signal_provider._passes_rate_limit(sample_uoa_event) is True

    def test_high_rate_limited_within_cooldown(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.severity = Severity.HIGH
        signal_provider._update_rate_limit(sample_uoa_event)
        # Immediately after, should be rate limited
        assert signal_provider._passes_rate_limit(sample_uoa_event) is False

    def test_high_passes_after_cooldown(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.severity = Severity.HIGH
        # Set last alert time to 2 minutes ago (> 60s cooldown)
        key = f"{sample_uoa_event.symbol}:{sample_uoa_event.severity.value}"
        signal_provider._state.last_alert_time[key] = datetime.now(timezone.utc) - timedelta(
            seconds=120
        )
        assert signal_provider._passes_rate_limit(sample_uoa_event) is True

    def test_medium_rate_limited_within_cooldown(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.severity = Severity.MEDIUM
        signal_provider._update_rate_limit(sample_uoa_event)
        assert signal_provider._passes_rate_limit(sample_uoa_event) is False

    def test_medium_passes_after_cooldown(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.severity = Severity.MEDIUM
        # Set last alert time to 6 minutes ago (> 300s cooldown)
        key = f"{sample_uoa_event.symbol}:{sample_uoa_event.severity.value}"
        signal_provider._state.last_alert_time[key] = datetime.now(timezone.utc) - timedelta(
            seconds=360
        )
        assert signal_provider._passes_rate_limit(sample_uoa_event) is True


class TestDirectionalBias:
    """Test directional bias inference."""

    def test_call_buy_is_bullish(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.option_type = OptionSide.CALL
        sample_uoa_event.trade_side = TradeSide.BUY
        assert signal_provider._infer_directional_bias(sample_uoa_event) == "BULLISH"

    def test_call_sell_is_bearish(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.option_type = OptionSide.CALL
        sample_uoa_event.trade_side = TradeSide.SELL
        assert signal_provider._infer_directional_bias(sample_uoa_event) == "BEARISH"

    def test_put_buy_is_bearish(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.option_type = OptionSide.PUT
        sample_uoa_event.trade_side = TradeSide.BUY
        assert signal_provider._infer_directional_bias(sample_uoa_event) == "BEARISH"

    def test_put_sell_is_bullish(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.option_type = OptionSide.PUT
        sample_uoa_event.trade_side = TradeSide.SELL
        assert signal_provider._infer_directional_bias(sample_uoa_event) == "BULLISH"

    def test_unknown_side_is_neutral(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.trade_side = TradeSide.UNKNOWN
        assert signal_provider._infer_directional_bias(sample_uoa_event) == "NEUTRAL"


class TestConvictionCalculation:
    """Test conviction weight calculation."""

    def test_extreme_severity_high_conviction(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.severity = Severity.EXTREME
        sample_uoa_event.volume_vs_adv = 1.0
        sample_uoa_event.dte = 60
        conviction = signal_provider._calculate_conviction(sample_uoa_event)
        assert conviction >= 0.9

    def test_low_severity_low_conviction(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.severity = Severity.LOW
        sample_uoa_event.volume_vs_adv = 1.0
        sample_uoa_event.dte = 60
        conviction = signal_provider._calculate_conviction(sample_uoa_event)
        assert conviction <= 0.2

    def test_high_volume_adds_conviction(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.severity = Severity.MEDIUM
        sample_uoa_event.volume_vs_adv = 1.0
        base_conviction = signal_provider._calculate_conviction(sample_uoa_event)

        sample_uoa_event.volume_vs_adv = 6.0
        high_vol_conviction = signal_provider._calculate_conviction(sample_uoa_event)

        assert high_vol_conviction > base_conviction

    def test_short_dte_adds_conviction(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.severity = Severity.MEDIUM
        sample_uoa_event.dte = 60
        base_conviction = signal_provider._calculate_conviction(sample_uoa_event)

        sample_uoa_event.dte = 5
        short_dte_conviction = signal_provider._calculate_conviction(sample_uoa_event)

        assert short_dte_conviction > base_conviction


class TestAlertFormatting:
    """Test alert formatting."""

    def test_format_alert_creates_valid_alert(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        alert = signal_provider._format_alert(sample_uoa_event)

        assert isinstance(alert, UOAAlert)
        assert alert.symbol == sample_uoa_event.symbol
        assert alert.underlying == sample_uoa_event.underlying
        assert alert.severity == sample_uoa_event.severity
        assert alert.raw_event == sample_uoa_event

    def test_headline_includes_severity(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.severity = Severity.HIGH
        alert = signal_provider._format_alert(sample_uoa_event)
        assert "HIGH" in alert.headline

    def test_headline_includes_signal_type(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.signal_type = UOASignalType.VOLUME_SPIKE
        alert = signal_provider._format_alert(sample_uoa_event)
        assert "Volume Spike" in alert.headline

    def test_details_includes_premium(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.premium = 500000.0
        alert = signal_provider._format_alert(sample_uoa_event)
        assert "500" in alert.details or "0.5M" in alert.details


class TestRecentEventsTracking:
    """Test recent events tracking and retrieval."""

    def test_get_recent_events_empty(self, signal_provider: UOASignalProvider):
        events = signal_provider.get_recent_events(minutes=5)
        assert events == []

    def test_get_recent_events_filters_by_time(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        # Add recent event
        recent = sample_uoa_event
        recent.timestamp = datetime.now(timezone.utc)
        signal_provider._state.recent_events.append(recent)

        # Add old event
        old = UOAEvent(
            timestamp=datetime.now(timezone.utc) - timedelta(minutes=10),
            symbol="OLD",
            underlying="GC",
            strike=2800.0,
            expiry=datetime.now(timezone.utc) + timedelta(days=30),
            option_type=OptionSide.CALL,
            signal_type=UOASignalType.BLOCK_TRADE,
            volume=100,
            open_interest=1000,
            volume_oi_ratio=0.1,
            volume_vs_adv=1.0,
            delta=0.5,
            premium=10000.0,
            trade_side=TradeSide.BUY,
            dte=30,
            moneyness=Moneyness.ATM,
            severity=Severity.LOW,
        )
        signal_provider._state.recent_events.append(old)

        events = signal_provider.get_recent_events(minutes=5)
        assert len(events) == 1
        assert events[0].symbol == "OGJ6C2800"

    def test_get_recent_by_underlying(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.timestamp = datetime.now(timezone.utc)
        signal_provider._state.recent_events.append(sample_uoa_event)

        gc_events = signal_provider.get_recent_by_underlying("GC", minutes=5)
        assert len(gc_events) == 1

        es_events = signal_provider.get_recent_by_underlying("ES", minutes=5)
        assert len(es_events) == 0


class TestAIContextFormatting:
    """Test AI context formatting."""

    def test_format_for_ai_context_empty(self, signal_provider: UOASignalProvider):
        context = signal_provider.format_for_ai_context()
        assert context == ""

    def test_format_for_ai_context_with_events(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.timestamp = datetime.now(timezone.utc)
        signal_provider._state.recent_events.append(sample_uoa_event)

        context = signal_provider.format_for_ai_context()

        assert "## Recent Unusual Options Activity" in context
        assert "BLOCK_TRADE" in context
        assert "BULLISH" in context

    def test_format_for_ai_context_includes_summary(
        self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent
    ):
        sample_uoa_event.timestamp = datetime.now(timezone.utc)
        signal_provider._state.recent_events.append(sample_uoa_event)

        context = signal_provider.format_for_ai_context()

        assert "**Summary**" in context
        assert "call" in context.lower()


class TestDirectionalSummary:
    """Test directional summary generation."""

    def test_empty_summary(self, signal_provider: UOASignalProvider):
        summary = signal_provider.get_directional_summary(minutes=5)
        assert summary["bullish_count"] == 0
        assert summary["bearish_count"] == 0
        assert summary["net_bias"] == "NEUTRAL"
        assert summary["confidence"] == 0.0

    def test_bullish_summary(self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent):
        # Add bullish event (call buy)
        sample_uoa_event.timestamp = datetime.now(timezone.utc)
        sample_uoa_event.option_type = OptionSide.CALL
        sample_uoa_event.trade_side = TradeSide.BUY
        sample_uoa_event.premium = 100000.0
        signal_provider._state.recent_events.append(sample_uoa_event)

        summary = signal_provider.get_directional_summary(minutes=5)
        assert summary["bullish_count"] == 1
        assert summary["bearish_count"] == 0
        assert summary["net_bias"] == "BULLISH"
        assert summary["bullish_premium"] == 100000.0

    def test_mixed_summary(self, signal_provider: UOASignalProvider):
        now = datetime.now(timezone.utc)

        # Add bullish event
        bullish = UOAEvent(
            timestamp=now,
            symbol="BULL",
            underlying="GC",
            strike=2800.0,
            expiry=now + timedelta(days=30),
            option_type=OptionSide.CALL,
            signal_type=UOASignalType.BLOCK_TRADE,
            volume=100,
            open_interest=1000,
            volume_oi_ratio=0.1,
            volume_vs_adv=1.0,
            delta=0.5,
            premium=100000.0,
            trade_side=TradeSide.BUY,
            dte=30,
            moneyness=Moneyness.ATM,
            severity=Severity.HIGH,
        )
        signal_provider._state.recent_events.append(bullish)

        # Add bearish event
        bearish = UOAEvent(
            timestamp=now,
            symbol="BEAR",
            underlying="GC",
            strike=2700.0,
            expiry=now + timedelta(days=30),
            option_type=OptionSide.PUT,
            signal_type=UOASignalType.BLOCK_TRADE,
            volume=100,
            open_interest=1000,
            volume_oi_ratio=0.1,
            volume_vs_adv=1.0,
            delta=0.3,
            premium=100000.0,
            trade_side=TradeSide.BUY,
            dte=30,
            moneyness=Moneyness.OTM,
            severity=Severity.HIGH,
        )
        signal_provider._state.recent_events.append(bearish)

        summary = signal_provider.get_directional_summary(minutes=5)
        assert summary["bullish_count"] == 1
        assert summary["bearish_count"] == 1
        # Equal counts and premium = NEUTRAL
        assert summary["net_bias"] == "NEUTRAL"


class TestKillzoneState:
    """Test killzone state management."""

    def test_set_killzone_active(self, signal_provider: UOASignalProvider):
        signal_provider.set_killzone_active(True, "NY2")
        assert signal_provider._is_killzone_active is True
        assert signal_provider._current_killzone == "NY2"

    def test_set_killzone_inactive(self, signal_provider: UOASignalProvider):
        signal_provider.set_killzone_active(True, "NY2")
        signal_provider.set_killzone_active(False)
        assert signal_provider._is_killzone_active is False
        assert signal_provider._current_killzone is None


class TestAlertHandlers:
    """Test alert handler registration and invocation."""

    def test_register_handler(self, signal_provider: UOASignalProvider):
        handler = MagicMock()
        signal_provider.on_alert(handler)
        assert handler in signal_provider._alert_handlers

    def test_handler_called_on_alert(self, event_bus: EventBus, sample_uoa_event: UOAEvent):
        provider = UOASignalProvider(event_bus, killzone_filter=False)
        provider.start()

        handler = MagicMock()
        provider.on_alert(handler)

        # Trigger event
        sample_uoa_event.severity = Severity.HIGH
        provider._handle_uoa_event(sample_uoa_event)

        handler.assert_called_once()
        call_args = handler.call_args[0][0]
        assert isinstance(call_args, UOAAlert)


class TestStateClear:
    """Test state clearing."""

    def test_clear_state(self, signal_provider: UOASignalProvider, sample_uoa_event: UOAEvent):
        # Add some state
        signal_provider._state.recent_events.append(sample_uoa_event)
        signal_provider._state.last_alert_time["test"] = datetime.now(timezone.utc)
        signal_provider._state.event_counts["GC"] = 5

        signal_provider.clear_state()

        assert len(signal_provider._state.recent_events) == 0
        assert len(signal_provider._state.last_alert_time) == 0
        assert len(signal_provider._state.event_counts) == 0
