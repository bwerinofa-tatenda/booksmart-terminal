"""UOA Signal Provider — real-time UOA event routing and rate limiting.

Subscribes to UOAEvent from EventBus, filters by severity, and formats
alerts for signal generation.
"""

from __future__ import annotations

import logging
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Callable

from .types import Severity, UOAEvent, UOASignalType, OptionSide, TradeSide

if TYPE_CHECKING:
    from ...core.event_bus import EventBus

logger = logging.getLogger(__name__)


@dataclass
class RateLimitConfig:
    """Rate limiting configuration per severity level."""

    # TODO: 5-minute alert memory may be too short for options flow that matters over
    # a whole session. Decide whether cooldown should be symbol/strike aware.
    low_medium_cooldown_sec: int = 300  # 5 minutes
    high_cooldown_sec: int = 60  # 1 minute
    # Defense in depth: even EXTREME options prints get a short cooldown so a
    # single storming strike cannot fire an unbounded alert burst.
    extreme_cooldown_sec: int = 60  # 1 minute


@dataclass
class UOAAlert:
    """Formatted UOA alert for AI consumption or Telegram broadcast."""

    timestamp: datetime
    symbol: str
    underlying: str
    signal_type: UOASignalType
    severity: Severity
    headline: str
    details: str
    directional_bias: str  # "BULLISH", "BEARISH", "NEUTRAL"
    conviction_weight: float  # 0.0 - 1.0
    raw_event: UOAEvent


@dataclass
class UOASignalProviderState:
    """Internal state for tracking recent UOA events."""

    recent_events: list[UOAEvent] = field(default_factory=list)
    last_alert_time: dict[str, datetime] = field(default_factory=dict)
    event_counts: dict[str, int] = field(default_factory=lambda: defaultdict(int))


class UOASignalProvider:
    """Provides real-time UOA signals.

    Responsibilities:
    - Subscribe to UOAEvent from EventBus
    - Filter by severity (MEDIUM+)
    - Apply rate limiting to prevent alert fatigue
    - Format alerts for signal generation
    - Track recent UOA for pattern detection

    Usage:
        provider = UOASignalProvider(event_bus, rate_config)
        provider.on_alert = my_alert_handler
        provider.start()

        # During signal generation
        recent_uoa = provider.get_recent_events(minutes=5)
        context = provider.format_for_ai_context(recent_uoa)
    """

    def __init__(
        self,
        event_bus: EventBus,
        rate_config: RateLimitConfig | None = None,
        *,
        max_recent_events: int = 100,
    ) -> None:
        self._event_bus = event_bus
        self._rate_config = rate_config or RateLimitConfig()
        self._max_recent = max_recent_events
        self._state = UOASignalProviderState()
        self._alert_handlers: list[Callable[[UOAAlert], None]] = []
        self._started = False

    def start(self) -> None:
        """Subscribe to EventBus events."""
        if self._started:
            return
        self._event_bus.subscribe(UOAEvent, self._handle_uoa_event)
        self._started = True
        logger.info("UOASignalProvider started")

    def stop(self) -> None:
        """Unsubscribe from EventBus events."""
        if not self._started:
            return
        self._event_bus.unsubscribe(UOAEvent, self._handle_uoa_event)
        self._started = False
        logger.info("UOASignalProvider stopped")

    def on_alert(self, handler: Callable[[UOAAlert], None]) -> None:
        """Register an alert handler."""
        self._alert_handlers.append(handler)

    def _handle_uoa_event(self, event: UOAEvent) -> None:
        """Process incoming UOA event from EventBus."""
        # Always store for pattern detection
        self._state.recent_events.append(event)
        self._prune_recent_events()
        self._state.event_counts[event.underlying] += 1

        # Check if we should generate an alert
        if not self._should_alert(event):
            return

        # Check rate limiting
        if not self._passes_rate_limit(event):
            logger.debug(
                "UOA alert rate-limited: %s %s (%s)",
                event.symbol,
                event.signal_type.value,
                event.severity.value,
            )
            return

        # Generate and dispatch alert
        alert = self._format_alert(event)
        self._update_rate_limit(event)

        logger.info(
            "UOA alert generated: %s %s — %s (%s)",
            event.underlying,
            event.signal_type.value,
            event.severity.value,
            alert.headline,
        )

        for handler in self._alert_handlers:
            try:
                handler(alert)
            except Exception:
                logger.exception("Error in UOA alert handler")

    def _should_alert(self, event: UOAEvent) -> bool:
        """Determine if event warrants an alert."""
        # EXTREME always alerts
        if event.severity == Severity.EXTREME:
            return True

        # HIGH always alerts
        if event.severity == Severity.HIGH:
            return True

        # MEDIUM always alerts (MEDIUM+ severity passes unconditionally).
        if event.severity == Severity.MEDIUM:
            return True

        # LOW never alerts
        return False

    def _passes_rate_limit(self, event: UOAEvent) -> bool:
        """Check if event passes rate limiting."""
        # Build rate limit key: symbol + severity
        key = f"{event.symbol}:{event.severity.value}"
        last_alert = self._state.last_alert_time.get(key)

        if last_alert is None:
            return True

        now = datetime.now(timezone.utc)
        elapsed = (now - last_alert).total_seconds()

        if event.severity == Severity.EXTREME:
            return elapsed >= self._rate_config.extreme_cooldown_sec
        if event.severity == Severity.HIGH:
            return elapsed >= self._rate_config.high_cooldown_sec
        else:  # MEDIUM or LOW
            return elapsed >= self._rate_config.low_medium_cooldown_sec

    def _update_rate_limit(self, event: UOAEvent) -> None:
        """Update rate limit tracking after alert."""
        key = f"{event.symbol}:{event.severity.value}"
        self._state.last_alert_time[key] = datetime.now(timezone.utc)

    def _format_alert(self, event: UOAEvent) -> UOAAlert:
        """Format UOAEvent into human-readable alert."""
        # Determine directional bias
        bias = self._infer_directional_bias(event)

        # Calculate conviction weight based on severity and signal type
        conviction = self._calculate_conviction(event)

        # Build headline
        headline = self._build_headline(event)

        # Build details
        details = self._build_details(event)

        return UOAAlert(
            timestamp=event.timestamp,
            symbol=event.symbol,
            underlying=event.underlying,
            signal_type=event.signal_type,
            severity=event.severity,
            headline=headline,
            details=details,
            directional_bias=bias,
            conviction_weight=conviction,
            raw_event=event,
        )

    def _infer_directional_bias(self, event: UOAEvent) -> str:
        """Infer directional bias from UOA event."""
        # Call buying = bullish, Put buying = bearish
        # Call selling = bearish, Put selling = bullish
        is_call = event.option_type == OptionSide.CALL
        is_buy = event.trade_side == TradeSide.BUY
        is_sell = event.trade_side == TradeSide.SELL

        if is_call:
            if is_buy:
                return "BULLISH"
            elif is_sell:
                return "BEARISH"
        else:  # PUT
            if is_buy:
                return "BEARISH"
            elif is_sell:
                return "BULLISH"

        return "NEUTRAL"

    def _calculate_conviction(self, event: UOAEvent) -> float:
        """Calculate conviction weight (0.0 - 1.0) from event characteristics."""
        base = 0.0

        # Severity contribution
        severity_weights = {
            Severity.LOW: 0.1,
            Severity.MEDIUM: 0.3,
            Severity.HIGH: 0.6,
            Severity.EXTREME: 0.9,
        }
        base = severity_weights.get(event.severity, 0.3)

        # Volume vs ADV adds conviction
        # TODO: conviction weights are hand-tuned and short-term. They should be
        # calibrated against whether UOA actually improved signal outcomes.
        if event.volume_vs_adv >= 5.0:
            base += 0.1
        elif event.volume_vs_adv >= 3.0:
            base += 0.05

        # Short DTE adds conviction (urgency)
        # TODO: short DTE is urgency, not necessarily higher quality. For this project
        # we may need a separate day-ahead/weekly options-flow score.
        if event.dte <= 7:
            base += 0.1
        elif event.dte <= 14:
            base += 0.05

        return min(1.0, base)

    def _build_headline(self, event: UOAEvent) -> str:
        """Build alert headline."""
        type_map = {
            UOASignalType.BLOCK_TRADE: "Block Trade",
            UOASignalType.VOLUME_SPIKE: "Volume Spike",
            UOASignalType.SHORT_DATED_OTM: "Short-Dated OTM",
            UOASignalType.SKEW_SHIFT: "IV Skew Shift",
        }
        signal_name = type_map.get(event.signal_type, event.signal_type.value)

        side_str = ""
        if event.trade_side == TradeSide.BUY:
            side_str = "buying"
        elif event.trade_side == TradeSide.SELL:
            side_str = "selling"

        option_type = "Call" if event.option_type == OptionSide.CALL else "Put"

        if side_str:
            return f"{event.severity.value} {signal_name}: {option_type} {side_str} on {event.underlying}"
        return f"{event.severity.value} {signal_name}: {option_type} activity on {event.underlying}"

    def _build_details(self, event: UOAEvent) -> str:
        """Build detailed alert text."""
        lines = []

        # Strike and expiry
        lines.append(
            f"Strike: ${event.strike:.2f} | Expiry: {event.expiry.strftime('%Y-%m-%d')} ({event.dte}d)"
        )

        # Volume metrics
        if event.volume_vs_adv > 0:
            lines.append(f"Volume: {event.volume:,} ({event.volume_vs_adv:.1f}x ADV)")
        else:
            lines.append(f"Volume: {event.volume:,}")

        # Premium
        if event.premium >= 1_000_000:
            lines.append(f"Premium: ${event.premium / 1_000_000:.2f}M")
        elif event.premium >= 1_000:
            lines.append(f"Premium: ${event.premium / 1_000:.1f}K")
        else:
            lines.append(f"Premium: ${event.premium:.0f}")

        # Delta and moneyness
        lines.append(f"Delta: {event.delta:.2f} | {event.moneyness.value}")

        return " | ".join(lines)

    def _prune_recent_events(self) -> None:
        """Keep only the most recent events."""
        if len(self._state.recent_events) > self._max_recent:
            self._state.recent_events = self._state.recent_events[-self._max_recent :]

    def get_recent_events(self, minutes: int = 5) -> list[UOAEvent]:
        """Get UOA events from the last N minutes."""
        # TODO: 5 minutes is likely too short for options positioning context. Consider
        # separate windows for signal prompts, market briefs, and weekly recaps.
        cutoff = datetime.now(timezone.utc).timestamp() - (minutes * 60)
        return [e for e in self._state.recent_events if e.timestamp.timestamp() >= cutoff]

    def get_recent_by_underlying(self, underlying: str, minutes: int = 5) -> list[UOAEvent]:
        """Get UOA events for a specific underlying from the last N minutes."""
        return [e for e in self.get_recent_events(minutes) if e.underlying == underlying]

    def format_for_ai_context(self, events: list[UOAEvent] | None = None) -> str:
        """Format recent UOA events for AI prompt context.

        Args:
            events: Events to format, or None to use last 5 minutes

        Returns:
            Formatted string for AI context injection
        """
        if events is None:
            events = self.get_recent_events(minutes=5)

        if not events:
            return ""

        # Sort by severity (most severe first) then by timestamp
        severity_order = {
            Severity.EXTREME: 0,
            Severity.HIGH: 1,
            Severity.MEDIUM: 2,
            Severity.LOW: 3,
        }
        sorted_events = sorted(
            events,
            key=lambda e: (severity_order[e.severity], -e.timestamp.timestamp()),
        )

        lines = ["## Recent Unusual Options Activity"]

        for event in sorted_events[:10]:  # Limit to top 10
            bias = self._infer_directional_bias(event)
            option_type = "Call" if event.option_type == OptionSide.CALL else "Put"
            side = (
                event.trade_side.value.lower()
                if event.trade_side != TradeSide.UNKNOWN
                else "activity"
            )

            premium_str = (
                f"${event.premium / 1000:.0f}K"
                if event.premium >= 1000
                else f"${event.premium:.0f}"
            )

            line = (
                f"- [{event.severity.value}] {event.signal_type.value}: "
                f"{option_type} {side} ${event.strike:.0f} {event.dte}d "
                f"({premium_str}, {event.volume_vs_adv:.1f}x ADV) → {bias}"
            )
            lines.append(line)

        # Add summary
        call_events = [e for e in events if e.option_type == OptionSide.CALL]
        put_events = [e for e in events if e.option_type == OptionSide.PUT]
        call_premium = sum(e.premium for e in call_events)
        put_premium = sum(e.premium for e in put_events)

        if call_premium > 0 or put_premium > 0:
            ratio = call_premium / put_premium if put_premium > 0 else float("inf")
            lines.append("")
            lines.append(
                f"**Summary**: {len(call_events)} call / {len(put_events)} put events | "
                f"Call/Put premium ratio: {ratio:.2f}"
            )

        return "\n".join(lines)

    def get_directional_summary(self, minutes: int = 5) -> dict:
        """Get summary of directional bias from recent UOA.

        Returns:
            Dict with bullish_count, bearish_count, neutral_count,
            net_bias ("BULLISH", "BEARISH", "NEUTRAL"), and confidence (0-1)
        """
        events = self.get_recent_events(minutes)

        bullish = 0
        bearish = 0
        neutral = 0
        bullish_premium = 0.0
        bearish_premium = 0.0

        for event in events:
            bias = self._infer_directional_bias(event)
            if bias == "BULLISH":
                bullish += 1
                bullish_premium += event.premium
            elif bias == "BEARISH":
                bearish += 1
                bearish_premium += event.premium
            else:
                neutral += 1

        total = bullish + bearish + neutral
        if total == 0:
            return {
                "bullish_count": 0,
                "bearish_count": 0,
                "neutral_count": 0,
                "net_bias": "NEUTRAL",
                "confidence": 0.0,
                "bullish_premium": 0.0,
                "bearish_premium": 0.0,
            }

        # Determine net bias
        if bullish > bearish and bullish_premium > bearish_premium:
            net_bias = "BULLISH"
            confidence = min(
                1.0,
                (bullish - bearish) / total
                + (bullish_premium - bearish_premium) / max(bullish_premium + bearish_premium, 1),
            )
        elif bearish > bullish and bearish_premium > bullish_premium:
            net_bias = "BEARISH"
            confidence = min(
                1.0,
                (bearish - bullish) / total
                + (bearish_premium - bullish_premium) / max(bullish_premium + bearish_premium, 1),
            )
        else:
            net_bias = "NEUTRAL"
            confidence = 0.0

        return {
            "bullish_count": bullish,
            "bearish_count": bearish,
            "neutral_count": neutral,
            "net_bias": net_bias,
            "confidence": min(1.0, abs(confidence)),
            "bullish_premium": bullish_premium,
            "bearish_premium": bearish_premium,
        }

    def clear_state(self) -> None:
        """Clear all tracked state. Useful for session reset."""
        self._state = UOASignalProviderState()
        logger.debug("UOASignalProvider state cleared")
