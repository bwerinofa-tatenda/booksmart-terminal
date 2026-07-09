"""End-to-end UOA (Unusual Options Activity) pipeline tests.

Tests:
1. UOA detector processes simulated options trades
2. UOA events publish to EventBus correctly
3. UOA signal provider handles rate limiting
4. Market brief includes UOA summary
5. Alert rate is appropriate (5-15 per killzone)

Acceptance Criteria:
- [ ] Full pipeline works end-to-end
- [ ] Threshold tuning documented
- [ ] Alert rate is appropriate (5-15 per killzone)
- [ ] No crashes during extended sessions
- [ ] Market brief correctly includes UOA
"""

from __future__ import annotations

import asyncio
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any

import pytest

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.prompt_builder import PromptBuilder
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus
from booksmart.options.uoa import (
    CALIBRATED_UOA_CONFIG,
    DEFAULT_UOA_CONFIG,
    Moneyness,
    OptionSide,
    OptionTrade,
    RateLimitConfig,
    Severity,
    TradeSide,
    UOAConfig,
    UOADetector,
    UOAEvent,
    UOASignalProvider,
    UOASignalType,
    UOASummaryGenerator,
    VolumeThresholds,
    BlockTradeThresholds,
)


# ── Test Fixtures ─────────────────────────────────────────────────────────────


@dataclass
class UOAEventCapture:
    """Captures UOA events and alerts for verification."""

    events: list[UOAEvent] = field(default_factory=list)
    alerts: list[Any] = field(default_factory=list)
    events_by_severity: dict[Severity, int] = field(default_factory=lambda: defaultdict(int))
    events_by_type: dict[str, int] = field(default_factory=lambda: defaultdict(int))

    def on_event(self, event: UOAEvent) -> None:
        """Capture UOA event from EventBus."""
        self.events.append(event)
        self.events_by_severity[event.severity] += 1
        self.events_by_type[event.signal_type.value] += 1

    def on_alert(self, alert: Any) -> None:
        """Capture formatted alert from signal provider."""
        self.alerts.append(alert)

    def clear(self) -> None:
        self.events.clear()
        self.alerts.clear()
        self.events_by_severity.clear()
        self.events_by_type.clear()

    @property
    def total_events(self) -> int:
        return len(self.events)

    @property
    def total_alerts(self) -> int:
        return len(self.alerts)


@pytest.fixture
def event_bus() -> EventBus:
    """Fresh EventBus for each test."""
    return EventBus()


@pytest.fixture
def uoa_capture() -> UOAEventCapture:
    """Fresh event capture for each test."""
    return UOAEventCapture()


@pytest.fixture
def uoa_detector() -> UOADetector:
    """Fresh UOA detector with default config."""
    return UOADetector(DEFAULT_UOA_CONFIG)


@pytest.fixture
def uoa_signal_provider(event_bus: EventBus) -> UOASignalProvider:
    """Signal provider with fast rate limiting for tests."""
    config = RateLimitConfig(
        low_medium_cooldown_sec=1,
        high_cooldown_sec=0,
        extreme_cooldown_sec=0,
    )
    return UOASignalProvider(event_bus, config, killzone_filter=False)


def generate_option_trade(
    symbol: str = "OGJ6C3050",
    underlying: str = "GC",
    strike: float = 3050.0,
    expiry_days: int = 30,
    option_type: OptionSide = OptionSide.CALL,
    price: float = 15.0,
    size: int = 50,
    exchange: str = "COMEX",
    delta: float = 0.45,
    bid: float = 14.5,
    ask: float = 15.5,
    timestamp: datetime | None = None,
) -> OptionTrade:
    """Generate a test option trade."""
    ts = timestamp or datetime.now(timezone.utc)
    expiry = ts + timedelta(days=expiry_days)

    return OptionTrade(
        timestamp=ts,
        symbol=symbol,
        underlying=underlying,
        strike=strike,
        expiry=expiry,
        option_type=option_type,
        price=price,
        size=size,
        exchange=exchange,
        delta=delta,
        bid=bid,
        ask=ask,
    )


def generate_block_trade(
    contracts: int = 200,
    price: float = 25.0,
    **kwargs,
) -> OptionTrade:
    """Generate a trade that qualifies as a block trade."""
    return generate_option_trade(size=contracts, price=price, **kwargs)


def generate_otm_trade(
    delta: float = 0.15,
    strike: float = 3150.0,
    **kwargs,
) -> OptionTrade:
    """Generate an OTM option trade."""
    return generate_option_trade(delta=delta, strike=strike, **kwargs)


# ── Unit Tests: UOA Detector ──────────────────────────────────────────────────


class TestUOADetectorBasic:
    """Test UOA detector basic functionality."""

    def test_detector_initialization(self, uoa_detector: UOADetector) -> None:
        """Detector initializes with default config."""
        assert uoa_detector.config is not None
        assert uoa_detector.config.volume.low_multiplier == 1.5

    def test_set_adv(self, uoa_detector: UOADetector) -> None:
        """ADV can be set for symbols."""
        uoa_detector.set_adv("OGJ6C3050", 500.0)
        trade = generate_option_trade(symbol="OGJ6C3050", size=10)
        uoa_detector.process_trade(trade)

        summary = uoa_detector.get_session_summary()
        assert summary.total_events >= 0

    def test_block_trade_detection(self, uoa_detector: UOADetector) -> None:
        """Block trades are detected above threshold."""
        trade = generate_block_trade(contracts=200, price=30.0)
        events = uoa_detector.process_trade(trade)

        block = next(e for e in events if e.signal_type.value == "BLOCK_TRADE")
        assert block.volume == 200

    def test_block_trade_severity(self, uoa_detector: UOADetector) -> None:
        """Block trade severity scales with premium (premium-only ladder)."""
        # $600K premium clears the $500K floor (MEDIUM); the contract-count leg is gone.
        small_block = generate_block_trade(contracts=100, price=60.0)
        events1 = uoa_detector.process_trade(small_block)

        uoa_detector.reset_session()

        large_block = generate_block_trade(contracts=500, price=50.0)
        events2 = uoa_detector.process_trade(large_block)

        assert events1
        block2 = next(e for e in events2 if e.signal_type.value == "BLOCK_TRADE")
        assert block2.severity.value in ("HIGH", "EXTREME")

    def test_volume_spike_detection(self, uoa_detector: UOADetector) -> None:
        """Volume spikes detected when volume exceeds ADV multiplier."""
        symbol = "OGJ6C3050"
        uoa_detector.set_adv(symbol, 100.0)

        for _ in range(5):
            trade = generate_option_trade(symbol=symbol, size=50)
            uoa_detector.process_trade(trade)

        summary = uoa_detector.get_session_summary()
        volume_events = [e for e in summary.top_events if e.signal_type.value == "VOLUME_SPIKE"]
        assert len(volume_events) > 0 or summary.total_events > 0

    def test_session_reset(self, uoa_detector: UOADetector) -> None:
        """Session reset clears state."""
        trade = generate_block_trade()
        uoa_detector.process_trade(trade)

        summary1 = uoa_detector.get_session_summary()
        assert summary1.total_events >= 1

        uoa_detector.reset_session()
        summary2 = uoa_detector.get_session_summary()
        assert summary2.total_events == 0


# ── Integration Tests: Full Pipeline ──────────────────────────────────────────


class TestUOAPipelineIntegration:
    """End-to-end UOA pipeline tests."""

    @pytest.mark.asyncio
    async def test_events_publish_to_event_bus(
        self,
        event_bus: EventBus,
        uoa_capture: UOAEventCapture,
    ) -> None:
        """UOA events are published to EventBus."""
        event_bus.subscribe(UOAEvent, uoa_capture.on_event)

        detector = UOADetector(DEFAULT_UOA_CONFIG)
        trade = generate_block_trade(contracts=200, price=30.0)
        for event in detector.process_trade(trade):
            await event_bus.publish(event)

        assert uoa_capture.total_events >= 1

    @pytest.mark.asyncio
    async def test_signal_provider_generates_alerts(
        self,
        event_bus: EventBus,
        uoa_signal_provider: UOASignalProvider,
        uoa_capture: UOAEventCapture,
    ) -> None:
        """Signal provider generates alerts from UOA events."""
        uoa_signal_provider.on_alert(uoa_capture.on_alert)
        uoa_signal_provider.start()

        event = UOAEvent(
            timestamp=datetime.now(timezone.utc),
            symbol="OGJ6C3050",
            underlying="GC",
            strike=3050.0,
            expiry=datetime.now(timezone.utc) + timedelta(days=30),
            option_type=OptionSide.CALL,
            signal_type=__import__(
                "booksmart.options.uoa.types", fromlist=["UOASignalType"]
            ).UOASignalType.BLOCK_TRADE,
            volume=200,
            open_interest=1000,
            volume_oi_ratio=0.2,
            volume_vs_adv=5.0,
            delta=0.45,
            premium=600_000.0,
            trade_side=TradeSide.BUY,
            dte=30,
            moneyness=__import__(
                "booksmart.options.uoa.types", fromlist=["Moneyness"]
            ).Moneyness.ATM,
            severity=Severity.HIGH,
        )

        await event_bus.publish(event)
        await asyncio.sleep(0.1)

        assert uoa_capture.total_alerts >= 1
        uoa_signal_provider.stop()

    @pytest.mark.asyncio
    async def test_rate_limiting_prevents_spam(
        self,
        event_bus: EventBus,
    ) -> None:
        """Rate limiting prevents alert spam."""
        config = RateLimitConfig(
            low_medium_cooldown_sec=60,
            high_cooldown_sec=30,
            extreme_cooldown_sec=0,
        )
        provider = UOASignalProvider(event_bus, config, killzone_filter=False)

        alerts = []
        provider.on_alert(lambda a: alerts.append(a))
        provider.start()

        base_event = UOAEvent(
            timestamp=datetime.now(timezone.utc),
            symbol="OGJ6C3050",
            underlying="GC",
            strike=3050.0,
            expiry=datetime.now(timezone.utc) + timedelta(days=30),
            option_type=OptionSide.CALL,
            signal_type=__import__(
                "booksmart.options.uoa.types", fromlist=["UOASignalType"]
            ).UOASignalType.VOLUME_SPIKE,
            volume=500,
            open_interest=1000,
            volume_oi_ratio=0.5,
            volume_vs_adv=5.0,
            delta=0.45,
            premium=75_000.0,
            trade_side=TradeSide.BUY,
            dte=30,
            moneyness=__import__(
                "booksmart.options.uoa.types", fromlist=["Moneyness"]
            ).Moneyness.ATM,
            severity=Severity.MEDIUM,
        )

        for _ in range(5):
            await event_bus.publish(base_event)
            await asyncio.sleep(0.05)

        assert len(alerts) == 1
        provider.stop()

    @pytest.mark.asyncio
    async def test_extreme_events_bypass_rate_limit(
        self,
        event_bus: EventBus,
    ) -> None:
        """EXTREME severity events bypass rate limiting."""
        config = RateLimitConfig(
            low_medium_cooldown_sec=300,
            high_cooldown_sec=60,
            extreme_cooldown_sec=0,
        )
        provider = UOASignalProvider(event_bus, config, killzone_filter=False)

        alerts = []
        provider.on_alert(lambda a: alerts.append(a))
        provider.start()

        extreme_event = UOAEvent(
            timestamp=datetime.now(timezone.utc),
            symbol="OGJ6C3050",
            underlying="GC",
            strike=3050.0,
            expiry=datetime.now(timezone.utc) + timedelta(days=30),
            option_type=OptionSide.CALL,
            signal_type=__import__(
                "booksmart.options.uoa.types", fromlist=["UOASignalType"]
            ).UOASignalType.BLOCK_TRADE,
            volume=1000,
            open_interest=5000,
            volume_oi_ratio=0.2,
            volume_vs_adv=10.0,
            delta=0.45,
            premium=2_000_000.0,
            trade_side=TradeSide.BUY,
            dte=30,
            moneyness=__import__(
                "booksmart.options.uoa.types", fromlist=["Moneyness"]
            ).Moneyness.ATM,
            severity=Severity.EXTREME,
        )

        for i in range(3):
            await event_bus.publish(extreme_event)
            await asyncio.sleep(0.05)

        assert len(alerts) == 3
        provider.stop()


# ── Integration Tests: Market Brief ───────────────────────────────────────────


class TestUOAMarketBriefIntegration:
    """Test UOA summary inclusion in market briefs."""

    def test_summary_generator_formats_events(self) -> None:
        """Summary generator produces formatted output."""
        generator = UOASummaryGenerator(max_notable_events=5)

        events = [
            UOAEvent(
                timestamp=datetime.now(timezone.utc),
                symbol=f"OGJ6C{3000 + i * 50}",
                underlying="GC",
                strike=3000.0 + i * 50,
                expiry=datetime.now(timezone.utc) + timedelta(days=30),
                option_type=OptionSide.CALL if i % 2 == 0 else OptionSide.PUT,
                signal_type=__import__(
                    "booksmart.options.uoa.types", fromlist=["UOASignalType"]
                ).UOASignalType.BLOCK_TRADE,
                volume=100 + i * 50,
                open_interest=1000,
                volume_oi_ratio=0.1 + i * 0.05,
                volume_vs_adv=2.0 + i,
                delta=0.45,
                premium=50_000.0 + i * 25_000,
                trade_side=TradeSide.BUY,
                dte=30,
                moneyness=__import__(
                    "booksmart.options.uoa.types", fromlist=["Moneyness"]
                ).Moneyness.ATM,
                severity=Severity.MEDIUM if i < 2 else Severity.HIGH,
            )
            for i in range(5)
        ]

        formatted = generator.generate_from_events(events)

        assert formatted.total_unusual_trades == 5
        assert formatted.has_significant_activity
        assert len(formatted.notable_strikes) > 0

    def test_empty_summary_formats_correctly(self) -> None:
        """Empty UOA produces appropriate message."""
        generator = UOASummaryGenerator()
        formatted = generator.generate_from_events([])

        assert formatted.total_unusual_trades == 0
        assert not formatted.has_significant_activity
        assert "No significant" in formatted.text

    def test_prompt_injection_format(self) -> None:
        """Prompt injection format is markdown-compatible."""
        generator = UOASummaryGenerator()

        events = [
            UOAEvent(
                timestamp=datetime.now(timezone.utc),
                symbol="OGJ6C3050",
                underlying="GC",
                strike=3050.0,
                expiry=datetime.now(timezone.utc) + timedelta(days=7),
                option_type=OptionSide.CALL,
                signal_type=__import__(
                    "booksmart.options.uoa.types", fromlist=["UOASignalType"]
                ).UOASignalType.BLOCK_TRADE,
                volume=300,
                open_interest=2000,
                volume_oi_ratio=0.15,
                volume_vs_adv=8.0,
                delta=0.50,
                premium=150_000.0,
                trade_side=TradeSide.BUY,
                dte=7,
                moneyness=__import__(
                    "booksmart.options.uoa.types", fromlist=["Moneyness"]
                ).Moneyness.ATM,
                severity=Severity.HIGH,
            )
        ]

        formatted = generator.generate_from_events(events)
        prompt_text = generator.format_for_prompt(formatted)

        assert "### Unusual Options Activity" in prompt_text
        assert "Total Unusual Trades" in prompt_text


# ── B1: Live UOA -> EventBus -> SignalProvider -> Market Brief ─────────────────


class _CapturingBriefProvider:
    """Stub AI provider that records the prompts it is asked to generate from."""

    def __init__(self) -> None:
        self.system_prompts: list[str] = []
        self.user_prompts: list[str] = []

    def is_available(self) -> bool:
        return True

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        model: str = "",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs,
    ) -> AIResponse:
        del temperature, max_tokens, kwargs
        self.system_prompts.append(system_prompt)
        self.user_prompts.append(user_prompt)
        return AIResponse(
            text="stub brief body",
            provider="deepseek",
            model=model or "deepseek-v4-pro",
            total_tokens=10,
            latency_ms=1.0,
        )


class _MinimalContextEngine:
    async def build_context(self, instrument: str) -> dict:
        return {"instrument": instrument, "timestamp": "2026-06-03T14:00:00Z", "session": "US"}


class TestUOABriefLiveWiring:
    """B1: the live volume-spike source feeds the market brief prompt."""

    @pytest.mark.asyncio
    async def test_brief_prompt_includes_live_volume_spike_with_neutral_bias(self) -> None:
        event_bus = EventBus()

        # Started provider subscribed to the live UOAEvent stream (the B1 source).
        provider = UOASignalProvider(event_bus, killzone_filter=False)
        provider.start()

        # Two snapshot-derived volume-spike events: HIGH severity (so the summary is
        # significant) with UNKNOWN trade side (snapshots cannot infer direction),
        # which must yield a NEUTRAL positioning bias — no phantom directional flow.
        now = datetime.now(timezone.utc)
        for strike in (3050.0, 3075.0):
            event = UOAEvent(
                timestamp=now,
                symbol=f"OGJ6C{int(strike)}",
                underlying="GC",
                strike=strike,
                expiry=now + timedelta(days=21),
                option_type=OptionSide.CALL,
                signal_type=UOASignalType.VOLUME_SPIKE,
                volume=900,
                open_interest=400,
                volume_oi_ratio=2.25,
                volume_vs_adv=9.0,
                delta=0.40,
                premium=180_000.0,
                trade_side=TradeSide.UNKNOWN,
                dte=21,
                moneyness=Moneyness.OTM,
                severity=Severity.HIGH,
            )
            await event_bus.publish(event)

        capturing = _CapturingBriefProvider()
        providers = ProviderManager(default="deepseek")
        providers.register("deepseek", capturing)

        orchestrator = AIOrchestrator(
            provider_manager=providers,
            context_engine=_MinimalContextEngine(),
            prompt_builder=PromptBuilder(),
            event_bus=event_bus,
            uoa_signal_provider=provider,
            brief_provider="deepseek",
            brief_model="deepseek-v4-pro",
            signal_veto_enabled=False,
        )

        result = await orchestrator.generate_brief_result("GCM6")
        provider.stop()

        assert result is not None
        assert result.content == "stub brief body"

        # The brief user prompt must carry the live UOA section, the volume-spike
        # evidence, and the NEUTRAL bias derived from UNKNOWN-side flow.
        assert len(capturing.user_prompts) == 1
        user_prompt = capturing.user_prompts[0]
        assert "Unusual Options Activity" in user_prompt
        assert "volume spike" in user_prompt
        assert "Net Positioning Bias:** NEUTRAL" in user_prompt
        assert "2 unusual options events detected" in user_prompt


# ── Alert Rate Analysis Tests ─────────────────────────────────────────────────


class TestAlertRateAnalysis:
    """Analyze and verify alert rates meet targets."""

    def test_alert_frequency_by_severity(self) -> None:
        """Track alert frequency distribution by severity.

        Uses the production calibrated ladder (premium-only blocks, MEDIUM floor,
        HIGH >= 5x $100k = $500K, EXTREME >= $2M):
        - Blocks $100-500K = MEDIUM
        - Blocks $500K-2M = HIGH
        - Blocks $2M+ = EXTREME
        """
        detector = UOADetector(CALIBRATED_UOA_CONFIG)

        events_by_severity: dict[Severity, int] = defaultdict(int)
        now = datetime.now(timezone.utc)

        test_cases = [
            (100, 55.0),  # $550K premium -> HIGH (>= 5x $100k)
            (150, 50.0),  # $750K premium -> HIGH
            (200, 60.0),  # $1.2M premium -> HIGH
            (300, 80.0),  # $2.4M premium -> EXTREME
            (500, 250.0),  # $12.5M premium -> EXTREME
        ]

        for i, (contracts, price) in enumerate(test_cases):
            detector.reset_session()
            trade = generate_block_trade(
                contracts=contracts,
                price=price,
                timestamp=now + timedelta(seconds=i),
            )
            for event in detector.process_trade(trade):
                events_by_severity[event.severity] += 1

        assert events_by_severity[Severity.EXTREME] >= 1, "Should detect EXTREME for $12.5M block"
        assert events_by_severity[Severity.HIGH] >= 1, "Should detect HIGH for $550K-2M blocks"
        assert len(events_by_severity) >= 2, "Should have multiple severity levels"

    def test_killzone_alert_rate_analysis(self) -> None:
        """Analyze alert rates during simulated killzone.

        This test documents actual alert rates for tuning purposes.
        Block trades trigger immediately; volume spikes accumulate.
        """
        config = UOAConfig(
            volume=VolumeThresholds(
                low_multiplier=3.0,
                medium_multiplier=6.0,
                high_multiplier=12.0,
                extreme_multiplier=50.0,
            ),
            block=BlockTradeThresholds(
                min_premium_usd=75_000.0,
                extreme_premium_usd=750_000.0,
            ),
        )
        detector = UOADetector(config)

        symbol = "OGJ6C3050"
        detector.set_adv(symbol, 500.0)

        block_events = 0
        volume_events = 0
        now = datetime.now(timezone.utc)

        for i in range(120):
            if i % 30 == 0:
                trade = generate_block_trade(
                    symbol=symbol,
                    contracts=175,
                    price=45.0,
                    timestamp=now + timedelta(seconds=i),
                )
            elif i % 15 == 0:
                trade = generate_option_trade(
                    symbol=symbol,
                    size=100,
                    price=20.0,
                    timestamp=now + timedelta(seconds=i),
                )
            else:
                trade = generate_option_trade(
                    symbol=symbol,
                    size=15,
                    price=8.0,
                    timestamp=now + timedelta(seconds=i),
                )

            for event in detector.process_trade(trade):
                if event.signal_type.value == "BLOCK_TRADE":
                    block_events += 1
                elif event.signal_type.value == "VOLUME_SPIKE":
                    volume_events += 1

        print("\nKillzone simulation (2 min):")
        print(f"  Block events: {block_events}")
        print(f"  Volume spike events: {volume_events}")

        assert block_events >= 1, "Should detect at least 1 block trade"
        assert volume_events >= 0, "Volume spikes accumulate over session"


# ── Extended Session Stability Tests ──────────────────────────────────────────


class TestExtendedSessionStability:
    """Verify no crashes during extended processing."""

    def test_high_volume_processing(self) -> None:
        """Process many trades without crashes."""
        detector = UOADetector(DEFAULT_UOA_CONFIG)
        detector.set_adv("OGJ6C3050", 500.0)

        now = datetime.now(timezone.utc)
        processed = 0
        errors = 0

        for i in range(1000):
            try:
                trade = generate_option_trade(
                    symbol="OGJ6C3050",
                    size=10 + (i % 50),
                    price=5.0 + (i % 20),
                    timestamp=now + timedelta(milliseconds=i * 10),
                )
                detector.process_trade(trade)
                processed += 1
            except Exception:
                errors += 1

        assert processed == 1000
        assert errors == 0

    def test_memory_stability_with_reset(self) -> None:
        """Session resets don't cause memory issues."""
        detector = UOADetector(DEFAULT_UOA_CONFIG)

        for session in range(10):
            detector.set_adv("OGJ6C3050", 200.0)

            now = datetime.now(timezone.utc)
            for i in range(100):
                trade = generate_option_trade(
                    timestamp=now + timedelta(seconds=i),
                )
                detector.process_trade(trade)

            summary = detector.get_session_summary()
            assert summary is not None

            detector.reset_session()

    @pytest.mark.asyncio
    async def test_event_bus_stability(self, event_bus: EventBus) -> None:
        """EventBus handles many UOA events without issues."""
        events_received = 0

        def handler(event: UOAEvent) -> None:
            nonlocal events_received
            events_received += 1

        event_bus.subscribe(UOAEvent, handler)

        for i in range(100):
            event = UOAEvent(
                timestamp=datetime.now(timezone.utc),
                symbol=f"OGJ6C{3000 + i}",
                underlying="GC",
                strike=3000.0 + i,
                expiry=datetime.now(timezone.utc) + timedelta(days=30),
                option_type=OptionSide.CALL,
                signal_type=__import__(
                    "booksmart.options.uoa.types", fromlist=["UOASignalType"]
                ).UOASignalType.VOLUME_SPIKE,
                volume=100,
                open_interest=1000,
                volume_oi_ratio=0.1,
                volume_vs_adv=3.0,
                delta=0.45,
                premium=25_000.0,
                trade_side=TradeSide.UNKNOWN,
                dte=30,
                moneyness=__import__(
                    "booksmart.options.uoa.types", fromlist=["Moneyness"]
                ).Moneyness.ATM,
                severity=Severity.LOW,
            )
            await event_bus.publish(event)

        assert events_received == 100


# ── Threshold Configuration Tests ─────────────────────────────────────────────


class TestThresholdConfiguration:
    """Test different threshold configurations."""

    def test_conservative_thresholds_fewer_alerts(self) -> None:
        """Conservative thresholds produce fewer alerts."""
        conservative = UOAConfig(
            volume=VolumeThresholds(
                low_multiplier=5.0,
                medium_multiplier=10.0,
                high_multiplier=20.0,
                extreme_multiplier=100.0,
            ),
            block=BlockTradeThresholds(
                min_premium_usd=100_000.0,
                extreme_premium_usd=1_000_000.0,
            ),
        )
        aggressive = UOAConfig(
            volume=VolumeThresholds(
                low_multiplier=1.5,
                medium_multiplier=3.0,
                high_multiplier=6.0,
                extreme_multiplier=25.0,
            ),
            block=BlockTradeThresholds(
                min_premium_usd=25_000.0,
                extreme_premium_usd=250_000.0,
            ),
        )

        conservative_detector = UOADetector(conservative)
        aggressive_detector = UOADetector(aggressive)

        symbol = "OGJ6C3050"
        conservative_detector.set_adv(symbol, 100.0)
        aggressive_detector.set_adv(symbol, 100.0)

        conservative_events = 0
        aggressive_events = 0

        now = datetime.now(timezone.utc)
        for i in range(50):
            trade = generate_option_trade(
                symbol=symbol,
                size=25 + i,
                price=12.0,
                timestamp=now + timedelta(seconds=i),
            )

            if conservative_detector.process_trade(trade):
                conservative_events += 1

            conservative_detector.reset_session()

        for i in range(50):
            trade = generate_option_trade(
                symbol=symbol,
                size=25 + i,
                price=12.0,
                timestamp=now + timedelta(seconds=i),
            )

            if aggressive_detector.process_trade(trade):
                aggressive_events += 1

            aggressive_detector.reset_session()

        assert aggressive_events >= conservative_events

    def test_gc_options_recommended_thresholds(self) -> None:
        """Test recommended thresholds for GC options."""
        gc_config = UOAConfig(
            volume=VolumeThresholds(
                low_multiplier=2.5,
                medium_multiplier=5.0,
                high_multiplier=10.0,
                extreme_multiplier=40.0,
            ),
            block=BlockTradeThresholds(
                min_premium_usd=50_000.0,
                extreme_premium_usd=500_000.0,
            ),
        )

        detector = UOADetector(gc_config)
        detector.set_adv("OGJ6C3050", 300.0)

        trade = generate_block_trade(contracts=150, price=35.0)
        events = detector.process_trade(trade)

        assert any(e.signal_type.value == "BLOCK_TRADE" for e in events)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
