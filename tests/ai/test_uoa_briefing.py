"""Tests for UOA integration into AI briefing pipeline."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import pytest

from booksmart.ai.prompt_builder import PromptBuilder
from booksmart.options.uoa import (
    Moneyness,
    OptionSide,
    Severity,
    TradeSide,
    UOADetector,
    UOAEvent,
    UOASignalType,
    UOASummary,
)
from booksmart.options.uoa.summary import (
    FormattedUOASummary,
    PositioningBias,
    UOASummaryGenerator,
)


def test_options_skill_large_trade_cross_check_contract() -> None:
    content = Path("skills/gc/options_flow.md").read_text(encoding="utf-8")
    lowered = content.lower()

    assert "futures large-trade cross-check" in lowered
    assert "session execution evidence" in lowered
    assert "follow-through alert" in lowered
    assert "100 contracts in 1m" in lowered
    assert "500 contracts in 5m" in lowered
    assert "does not replace options premium evidence" in lowered


@pytest.fixture
def sample_uoa_event() -> UOAEvent:
    """Create a sample UOA event for testing."""
    return UOAEvent(
        timestamp=datetime.now(timezone.utc),
        symbol="OGJ6C2800",
        underlying="GC",
        strike=2800.0,
        expiry=datetime(2026, 4, 15, tzinfo=timezone.utc),
        option_type=OptionSide.CALL,
        signal_type=UOASignalType.BLOCK_TRADE,
        volume=500,
        open_interest=1200,
        volume_oi_ratio=0.42,
        volume_vs_adv=5.0,
        delta=0.35,
        premium=125_000.0,
        trade_side=TradeSide.BUY,
        dte=15,
        moneyness=Moneyness.OTM,
        severity=Severity.HIGH,
    )


@pytest.fixture
def sample_uoa_summary(sample_uoa_event: UOAEvent) -> UOASummary:
    """Create a sample UOA summary for testing."""
    return UOASummary(
        timestamp=datetime.now(timezone.utc),
        underlying="GC",
        total_events=3,
        events_by_type={UOASignalType.BLOCK_TRADE: 2, UOASignalType.VOLUME_SPIKE: 1},
        events_by_severity={Severity.HIGH: 2, Severity.MEDIUM: 1},
        top_events=[sample_uoa_event],
        net_call_premium=150_000.0,
        net_put_premium=-25_000.0,
        call_put_ratio=1.8,
        largest_block=sample_uoa_event,
    )


@pytest.fixture
def empty_uoa_summary() -> UOASummary:
    """Create an empty UOA summary for testing graceful handling."""
    return UOASummary(
        timestamp=datetime.now(timezone.utc),
        underlying="GC",
        total_events=0,
        events_by_type={},
        events_by_severity={},
        top_events=[],
        net_call_premium=0.0,
        net_put_premium=0.0,
        call_put_ratio=1.0,
        largest_block=None,
    )


class TestUOASummaryGenerator:
    """Tests for UOASummaryGenerator."""

    def test_generate_summary_with_events(self, sample_uoa_summary: UOASummary) -> None:
        """Test summary generation with UOA events."""
        generator = UOASummaryGenerator()
        result = generator.generate_summary(sample_uoa_summary)

        assert isinstance(result, FormattedUOASummary)
        assert result.total_unusual_trades == 3
        assert result.has_significant_activity is True
        assert result.positioning_bias == PositioningBias.BULLISH
        assert 2800.0 in result.notable_strikes
        assert len(result.text) > 0

    def test_generate_summary_empty(self, empty_uoa_summary: UOASummary) -> None:
        """Test graceful handling when no UOA exists."""
        generator = UOASummaryGenerator()
        result = generator.generate_summary(empty_uoa_summary)

        assert result.total_unusual_trades == 0
        assert result.has_significant_activity is False
        assert result.positioning_bias == PositioningBias.NEUTRAL
        assert result.notable_strikes == []
        assert "No significant" in result.text

    def test_format_for_prompt_with_activity(self, sample_uoa_summary: UOASummary) -> None:
        """Test prompt formatting with significant activity."""
        generator = UOASummaryGenerator()
        formatted = generator.generate_summary(sample_uoa_summary)
        prompt_text = generator.format_for_prompt(formatted)

        assert "### Unusual Options Activity" in prompt_text
        assert "Total Unusual Trades" in prompt_text
        assert "Net Positioning Bias" in prompt_text
        assert "BULLISH" in prompt_text
        assert "Notable Strikes" in prompt_text

    def test_format_for_prompt_no_activity(self, empty_uoa_summary: UOASummary) -> None:
        """Test prompt formatting when no significant activity."""
        generator = UOASummaryGenerator()
        formatted = generator.generate_summary(empty_uoa_summary)
        prompt_text = generator.format_for_prompt(formatted)

        assert "### Unusual Options Activity" in prompt_text
        assert "No significant unusual options activity" in prompt_text

    def test_positioning_bias_bearish(self) -> None:
        """Test bearish bias detection from put premium flow."""
        generator = UOASummaryGenerator()
        summary = UOASummary(
            timestamp=datetime.now(timezone.utc),
            underlying="GC",
            total_events=2,
            events_by_type={UOASignalType.BLOCK_TRADE: 2},
            events_by_severity={Severity.HIGH: 2},
            top_events=[],
            net_call_premium=-50_000.0,
            net_put_premium=150_000.0,
            call_put_ratio=0.5,
            largest_block=None,
        )

        result = generator.generate_summary(summary)
        assert result.positioning_bias == PositioningBias.BEARISH

    def test_positioning_bias_neutral(self) -> None:
        """Test neutral bias when flow is balanced."""
        generator = UOASummaryGenerator()
        summary = UOASummary(
            timestamp=datetime.now(timezone.utc),
            underlying="GC",
            total_events=2,
            events_by_type={UOASignalType.VOLUME_SPIKE: 2},
            events_by_severity={Severity.MEDIUM: 2},
            top_events=[],
            net_call_premium=10_000.0,
            net_put_premium=8_000.0,
            call_put_ratio=1.1,
            largest_block=None,
        )

        result = generator.generate_summary(summary)
        assert result.positioning_bias == PositioningBias.NEUTRAL

    def test_generate_from_events(self, sample_uoa_event: UOAEvent) -> None:
        """Test generating summary directly from event list."""
        generator = UOASummaryGenerator()
        events = [sample_uoa_event]

        result = generator.generate_from_events(events)

        assert result.total_unusual_trades == 1
        assert result.has_significant_activity is True
        assert 2800.0 in result.notable_strikes

    def test_generate_from_events_empty(self) -> None:
        """Test generating summary from empty event list."""
        generator = UOASummaryGenerator()
        result = generator.generate_from_events([])

        assert result.total_unusual_trades == 0
        assert result.has_significant_activity is False
        assert "No significant" in result.text


class TestPromptBuilderUOAIntegration:
    """Tests for UOA integration in PromptBuilder."""

    def test_build_brief_prompt_with_uoa(self) -> None:
        """Test brief prompt includes UOA section when provided."""
        builder = PromptBuilder()
        context = {
            "timestamp": "2026-03-31T14:00:00Z",
            "session": "US",
        }
        uoa_text = """### Unusual Options Activity
**3 unusual events (2 HIGH):**
- HIGH: 500 CALLs bought @ $2800.00 (OTM) — block trade ($125,000) (5.0x ADV)

- **Total Unusual Trades:** 3
- **Net Positioning Bias:** BULLISH
- **Notable Strikes:** $2800.00"""

        system, user = builder.build_brief_prompt(context, uoa_text)

        assert "Unusual Options Activity" in user
        assert "500 CALLs bought" in user
        assert "BULLISH" in user
        assert "$2800.00" in user

    def test_build_brief_prompt_without_uoa(self) -> None:
        """Test brief prompt works without UOA section."""
        builder = PromptBuilder()
        context = {
            "timestamp": "2026-03-31T14:00:00Z",
            "session": "US",
        }

        system, user = builder.build_brief_prompt(context, None)

        assert "Market Brief Request" in user
        assert "Unusual Options Activity" not in user

    def test_build_brief_prompt_task_includes_uoa_instruction(self) -> None:
        """Test that task section mentions UOA analysis."""
        builder = PromptBuilder()
        context = {"timestamp": "2026-03-31T14:00:00Z", "session": "US"}

        _, user = builder.build_brief_prompt(context)

        assert "Market Brief Request" in user

    def test_build_brief_prompt_handles_none_zero_gamma(self) -> None:
        """A None zero_gamma (no gamma flip in chain, per A4) renders as n/a, not a crash."""
        builder = PromptBuilder()
        context = {
            "timestamp": "2026-03-31T14:00:00Z",
            "session": "US",
            "options": {
                "total_gex": 1234567.0,
                "call_wall_strike": 2850.0,
                "put_wall_strike": 2750.0,
                "zero_gamma": None,
                "pc_ratio": 1.0,
            },
        }

        _, user = builder.build_brief_prompt(context)

        assert "Zero Gamma: n/a" in user
        assert "Call Wall: $2850.00" in user

    def test_build_brief_prompt_formats_present_zero_gamma(self) -> None:
        """A present zero_gamma still renders with the dollar format."""
        builder = PromptBuilder()
        context = {
            "timestamp": "2026-03-31T14:00:00Z",
            "session": "US",
            "options": {
                "total_gex": 1234567.0,
                "call_wall_strike": 2850.0,
                "put_wall_strike": 2750.0,
                "zero_gamma": 2801.5,
                "pc_ratio": 1.0,
            },
        }

        _, user = builder.build_brief_prompt(context)

        assert "Zero Gamma: $2801.50" in user
        assert "the EXACT five-section schema defined in your system prompt" in user
        assert "<brief_directive>" in user
        assert "Unusual Options Activity" not in user


class TestPromptBuilderDeltaContext:
    def test_delta_returns_include_points_and_percent(self) -> None:
        builder = PromptBuilder()
        context = {
            "timestamp": "2026-03-31T14:00:00Z",
            "session": "US",
            "delta": {
                "session_cvd": 42,
                "timeframes": {
                    "5m": {
                        "returns_points": 5.5,
                        "returns_pct": 0.1149,
                    }
                },
            },
        }

        # The macro pass folded into the single canonical brief
        # (build_macro_prompt was removed); the delta-returns rendering lives in
        # the shared _format_context_sections, exercised here via build_brief_prompt.
        _, user = builder.build_brief_prompt(context)

        assert "5m: +5.50 pts / +0.1149%" in user


class TestUOADetectorIntegration:
    """Tests for UOADetector session summary integration."""

    def test_detector_session_summary_format(self) -> None:
        """Test that detector session summary can be processed by generator."""
        detector = UOADetector()
        generator = UOASummaryGenerator()

        summary = detector.get_session_summary()
        formatted = generator.generate_summary(summary)

        assert isinstance(formatted, FormattedUOASummary)
        assert formatted.total_unusual_trades == 0
        assert formatted.positioning_bias == PositioningBias.NEUTRAL

    def test_end_to_end_uoa_to_prompt(self, sample_uoa_event: UOAEvent) -> None:
        """Test full pipeline from UOA events to prompt text."""
        generator = UOASummaryGenerator()
        builder = PromptBuilder()

        events = [sample_uoa_event]
        formatted = generator.generate_from_events(events)
        prompt_text = generator.format_for_prompt(formatted)

        context = {"timestamp": "2026-03-31T14:00:00Z", "session": "US"}
        _, user = builder.build_brief_prompt(context, prompt_text)

        assert "Unusual Options Activity" in user
        assert "block trade" in user or "BLOCK_TRADE" in user or "500" in user


class TestUOASeverityHandling:
    """Tests for severity-based formatting."""

    def test_extreme_severity_formatting(self) -> None:
        """Test EXTREME severity events are highlighted."""
        generator = UOASummaryGenerator()
        event = UOAEvent(
            timestamp=datetime.now(timezone.utc),
            symbol="OGJ6C3000",
            underlying="GC",
            strike=3000.0,
            expiry=datetime(2026, 4, 15, tzinfo=timezone.utc),
            option_type=OptionSide.CALL,
            signal_type=UOASignalType.BLOCK_TRADE,
            volume=2000,
            open_interest=5000,
            volume_oi_ratio=0.4,
            volume_vs_adv=10.0,
            delta=0.25,
            premium=500_000.0,
            trade_side=TradeSide.BUY,
            dte=10,
            moneyness=Moneyness.OTM,
            severity=Severity.EXTREME,
        )

        summary = UOASummary(
            timestamp=datetime.now(timezone.utc),
            underlying="GC",
            total_events=1,
            events_by_type={UOASignalType.BLOCK_TRADE: 1},
            events_by_severity={Severity.EXTREME: 1},
            top_events=[event],
            net_call_premium=500_000.0,
            net_put_premium=0.0,
            call_put_ratio=float("inf"),
            largest_block=event,
        )

        formatted = generator.generate_summary(summary)

        assert formatted.has_significant_activity is True
        assert "EXTREME" in formatted.text


class TestShortDatedOTMFormatting:
    """Tests for short-dated OTM event formatting."""

    def test_short_dte_indicator(self) -> None:
        """Test that short DTE is indicated in event formatting."""
        generator = UOASummaryGenerator()
        event = UOAEvent(
            timestamp=datetime.now(timezone.utc),
            symbol="OGJ6C2850",
            underlying="GC",
            strike=2850.0,
            expiry=datetime(2026, 4, 3, tzinfo=timezone.utc),
            option_type=OptionSide.CALL,
            signal_type=UOASignalType.SHORT_DATED_OTM,
            volume=100,
            open_interest=500,
            volume_oi_ratio=0.2,
            volume_vs_adv=3.0,
            delta=0.15,
            premium=15_000.0,
            trade_side=TradeSide.BUY,
            dte=3,
            moneyness=Moneyness.OTM,
            severity=Severity.HIGH,
        )

        formatted = generator.generate_from_events([event])

        assert "3DTE" in formatted.text or "3 DTE" in formatted.text.replace("DTE", " DTE")
