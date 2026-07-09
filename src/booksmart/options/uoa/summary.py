"""UOA Summary Generator for AI briefing integration.

Transforms UOA events and summaries into formatted text for LLM prompt injection.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .types import (
    Moneyness,
    OptionSide,
    Severity,
    TradeSide,
    UOAEvent,
    UOASignalType,
    UOASummary,
)


class PositioningBias(str, Enum):
    """Net positioning bias derived from UOA."""

    BULLISH = "BULLISH"
    BEARISH = "BEARISH"
    NEUTRAL = "NEUTRAL"


@dataclass(slots=True)
class FormattedUOASummary:
    """Formatted UOA summary for prompt injection.

    Attributes:
        text: Human-readable summary text
        total_unusual_trades: Count of unusual activity events
        positioning_bias: Net directional bias
        notable_strikes: List of strikes with significant activity
        has_significant_activity: Whether any notable UOA exists
    """

    text: str
    total_unusual_trades: int
    positioning_bias: PositioningBias
    notable_strikes: list[float]
    has_significant_activity: bool


class UOASummaryGenerator:
    """Generates formatted UOA summaries for AI briefing prompts.

    Transforms raw UOA events and summaries into concise, actionable
    text that can be injected into market brief prompts.

    Usage:
        generator = UOASummaryGenerator()
        summary = detector.get_session_summary()
        formatted = generator.generate_summary(summary)
        prompt_text = generator.format_for_prompt(formatted)
    """

    def __init__(self, *, max_notable_events: int = 5) -> None:
        """Initialize the summary generator.

        Args:
            max_notable_events: Maximum events to include in summary
        """
        self._max_notable_events = max_notable_events

    def generate_summary(self, uoa_summary: UOASummary) -> FormattedUOASummary:
        """Aggregate UOA summary into formatted summary.

        Args:
            uoa_summary: Raw UOA summary from detector

        Returns:
            FormattedUOASummary with text and metadata
        """
        if uoa_summary.total_events == 0:
            return FormattedUOASummary(
                text="No significant unusual options activity detected.",
                total_unusual_trades=0,
                positioning_bias=PositioningBias.NEUTRAL,
                notable_strikes=[],
                has_significant_activity=False,
            )

        # Determine positioning bias
        bias = self._calculate_bias(uoa_summary)

        # Extract notable strikes
        notable_strikes = self._extract_notable_strikes(uoa_summary.top_events)

        # Build summary text
        text = self._build_summary_text(uoa_summary, bias)

        # Significant if HIGH/EXTREME events or large premium flow
        # TODO: $100k premium significance is static. For GC options, make this relative
        # to expiry liquidity, strike liquidity, and whether the event persisted beyond minutes.
        has_significant = (
            uoa_summary.events_by_severity.get(Severity.HIGH, 0) > 0
            or uoa_summary.events_by_severity.get(Severity.EXTREME, 0) > 0
            or abs(uoa_summary.net_call_premium) > 100_000
            or abs(uoa_summary.net_put_premium) > 100_000
        )

        return FormattedUOASummary(
            text=text,
            total_unusual_trades=uoa_summary.total_events,
            positioning_bias=bias,
            notable_strikes=notable_strikes,
            has_significant_activity=has_significant,
        )

    def generate_from_events(self, events: list[UOAEvent]) -> FormattedUOASummary:
        """Generate summary directly from a list of UOA events.

        Convenience method when you have events but not a full UOASummary.

        Args:
            events: List of UOA events to summarize

        Returns:
            FormattedUOASummary with text and metadata
        """
        if not events:
            return FormattedUOASummary(
                text="No significant unusual options activity detected.",
                total_unusual_trades=0,
                positioning_bias=PositioningBias.NEUTRAL,
                notable_strikes=[],
                has_significant_activity=False,
            )

        # Calculate aggregates manually
        net_call_premium = 0.0
        net_put_premium = 0.0
        events_by_severity: dict[Severity, int] = {}

        for event in events:
            events_by_severity[event.severity] = events_by_severity.get(event.severity, 0) + 1
            premium_sign = 1.0 if event.trade_side == TradeSide.BUY else -1.0
            if event.trade_side == TradeSide.UNKNOWN:
                premium_sign = 0.0

            if event.option_type == OptionSide.CALL:
                net_call_premium += event.premium * premium_sign
            else:
                net_put_premium += event.premium * premium_sign

        # Sort by severity then premium
        severity_order = {
            Severity.EXTREME: 0,
            Severity.HIGH: 1,
            Severity.MEDIUM: 2,
            Severity.LOW: 3,
        }
        sorted_events = sorted(
            events,
            key=lambda e: (severity_order[e.severity], -e.premium),
        )
        top_events = sorted_events[: self._max_notable_events]

        # Determine bias
        # TODO: $50k net premium threshold is hand-tuned and may be too short-term/noisy.
        # Consider using premium, OI, DTE, and repeated strikes over the whole session.
        net_premium = net_call_premium - net_put_premium
        if net_premium > 50_000:
            bias = PositioningBias.BULLISH
        elif net_premium < -50_000:
            bias = PositioningBias.BEARISH
        else:
            bias = PositioningBias.NEUTRAL

        # Build text
        lines = [f"**{len(events)} unusual options events detected:**"]
        for event in top_events:
            lines.append(self._format_event_line(event))

        if net_call_premium != 0 or net_put_premium != 0:
            lines.append(
                f"- Net flow: calls ${net_call_premium:+,.0f}, puts ${net_put_premium:+,.0f}"
            )

        notable_strikes = self._extract_notable_strikes(top_events)
        has_significant = (
            events_by_severity.get(Severity.HIGH, 0) > 0
            or events_by_severity.get(Severity.EXTREME, 0) > 0
        )

        return FormattedUOASummary(
            text="\n".join(lines),
            total_unusual_trades=len(events),
            positioning_bias=bias,
            notable_strikes=notable_strikes,
            has_significant_activity=has_significant,
        )

    def format_for_prompt(self, summary: FormattedUOASummary) -> str:
        """Format summary for LLM prompt injection.

        Args:
            summary: Formatted UOA summary

        Returns:
            Markdown-formatted string for prompt injection
        """
        if not summary.has_significant_activity:
            return """### Unusual Options Activity
No significant unusual options activity detected in the prior session."""

        strikes_str = (
            ", ".join(f"${s:.2f}" for s in summary.notable_strikes[:5])
            if summary.notable_strikes
            else "None"
        )

        return f"""### Unusual Options Activity
{summary.text}

- **Total Unusual Trades:** {summary.total_unusual_trades}
- **Net Positioning Bias:** {summary.positioning_bias.value}
- **Notable Strikes:** {strikes_str}"""

    def _calculate_bias(self, summary: UOASummary) -> PositioningBias:
        """Calculate net positioning bias from premium flow."""
        net_premium = summary.net_call_premium - summary.net_put_premium

        # Use call/put ratio as secondary signal
        ratio = summary.call_put_ratio

        # Strong directional flow
        if net_premium > 100_000 or (net_premium > 50_000 and ratio > 1.5):
            return PositioningBias.BULLISH
        elif net_premium < -100_000 or (net_premium < -50_000 and ratio < 0.67):
            return PositioningBias.BEARISH

        # Moderate flow
        if net_premium > 25_000 and ratio > 1.2:
            return PositioningBias.BULLISH
        elif net_premium < -25_000 and ratio < 0.83:
            return PositioningBias.BEARISH

        return PositioningBias.NEUTRAL

    def _extract_notable_strikes(self, events: list[UOAEvent]) -> list[float]:
        """Extract unique notable strikes from top events."""
        strikes: list[float] = []
        seen: set[float] = set()

        for event in events:
            if event.strike not in seen:
                strikes.append(event.strike)
                seen.add(event.strike)

        return strikes[:10]

    def _build_summary_text(self, summary: UOASummary, bias: PositioningBias) -> str:
        """Build human-readable summary text."""
        lines: list[str] = []

        # Header with event count
        high_count = summary.events_by_severity.get(Severity.HIGH, 0)
        extreme_count = summary.events_by_severity.get(Severity.EXTREME, 0)

        if extreme_count > 0:
            lines.append(
                f"**{summary.total_events} unusual events ({extreme_count} EXTREME, {high_count} HIGH):**"
            )
        elif high_count > 0:
            lines.append(f"**{summary.total_events} unusual events ({high_count} HIGH):**")
        else:
            lines.append(f"**{summary.total_events} unusual events detected:**")

        # Top events
        for event in summary.top_events[: self._max_notable_events]:
            lines.append(self._format_event_line(event))

        # Largest block if significant
        if summary.largest_block and summary.largest_block.premium >= 50_000:
            block = summary.largest_block
            lines.append(
                f"- **Largest block:** {block.volume} contracts "
                f"{block.option_type.value} ${block.strike:.2f} "
                f"(${block.premium:,.0f} premium)"
            )

        # Net flow summary
        if summary.net_call_premium != 0 or summary.net_put_premium != 0:
            lines.append(
                f"- **Net flow:** calls ${summary.net_call_premium:+,.0f}, "
                f"puts ${summary.net_put_premium:+,.0f}"
            )

        # Call/put ratio
        if summary.call_put_ratio != 1.0:
            ratio_desc = (
                "bullish"
                if summary.call_put_ratio > 1.2
                else ("bearish" if summary.call_put_ratio < 0.83 else "neutral")
            )
            lines.append(f"- **Call/Put ratio:** {summary.call_put_ratio:.2f} ({ratio_desc})")

        return "\n".join(lines)

    def _format_event_line(self, event: UOAEvent) -> str:
        """Format a single UOA event as a bullet point."""
        # Signal type description
        type_desc = {
            UOASignalType.VOLUME_SPIKE: "volume spike",
            UOASignalType.BLOCK_TRADE: "block trade",
            UOASignalType.SHORT_DATED_OTM: "short-dated OTM",
            UOASignalType.SKEW_SHIFT: "skew shift",
        }.get(event.signal_type, str(event.signal_type))

        # Side description
        side_desc = ""
        if event.trade_side == TradeSide.BUY:
            side_desc = "bought"
        elif event.trade_side == TradeSide.SELL:
            side_desc = "sold"

        # Moneyness
        money_desc = {
            Moneyness.ITM: "ITM",
            Moneyness.ATM: "ATM",
            Moneyness.OTM: "OTM",
        }.get(event.moneyness, "")

        # Volume vs ADV
        adv_desc = ""
        if event.volume_vs_adv >= 2.0:
            adv_desc = f" ({event.volume_vs_adv:.1f}x ADV)"

        # Build line
        parts = [f"- {event.severity.value}:"]

        if side_desc:
            parts.append(
                f"{event.volume} {event.option_type.value}s {side_desc} @ ${event.strike:.2f}"
            )
        else:
            parts.append(f"{event.volume} {event.option_type.value}s @ ${event.strike:.2f}")

        if money_desc:
            parts.append(f"({money_desc})")

        parts.append(f"— {type_desc}")

        if event.premium > 0:
            parts.append(f"(${event.premium:,.0f})")

        if adv_desc:
            parts.append(adv_desc)

        if event.dte <= 7:
            parts.append(f"[{event.dte}DTE]")

        return " ".join(parts)
