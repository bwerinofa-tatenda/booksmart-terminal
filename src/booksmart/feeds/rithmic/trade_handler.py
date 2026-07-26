"""Trade handler: normalises trade messages into TradeEvent dataclass.

Also maintains a rolling trade buffer for indicators and warm-up.
"""

from __future__ import annotations

import logging
from collections import deque
from datetime import datetime, timedelta, timezone

from ...core.event_bus import EventBus
from ...core.types import Side, TradeEvent

logger = logging.getLogger(__name__)

STALE_THRESHOLD = timedelta(minutes=5)


class TradeHandler:
    """Normalises raw trade data and publishes TradeEvent to the event bus.

    Key advantage of Rithmic MBO: the exchange provides the aggressor side
    directly. We do NOT need Lee-Ready inference for trade classification.

    Also maintains a rolling buffer for:
    - Indicator warm-up after reconnection
    - Debug/audit trail
    - Volume profile calculations
    """

    def __init__(self, instrument: str, event_bus: EventBus, buffer_size: int = 10_000) -> None:
        self.instrument = instrument
        self.event_bus = event_bus
        self.buffer: deque[TradeEvent] = deque(maxlen=buffer_size)
        self.trade_count: int = 0
        self.last_trade_time: datetime | None = None
        self._seen_trade_ids: set[str] = set()
        self._sequence: int = 0
        # Validation metrics
        self.events_received: int = 0
        self.events_yielded: int = 0
        self.events_dropped_stale: int = 0
        self.events_dropped_invalid: int = 0
        self.events_dropped_duplicate: int = 0

    def process(self, payload: object) -> TradeEvent | None:
        """Process a Rithmic LastTrade protobuf payload.

        Returns TradeEvent if valid, None if dropped.
        """
        self.events_received += 1

        # Extract exchange timestamp from ssboe (seconds since beginning of epoch) + usecs
        try:
            exchange_ts = datetime.fromtimestamp(
                payload.ssboe + payload.usecs / 1_000_000, tz=timezone.utc
            )
        except (ValueError, OSError) as e:
            logger.warning(
                "Invalid timestamp in trade: ssboe=%s, usecs=%s: %s",
                payload.ssboe,
                payload.usecs,
                e,
            )
            self.events_dropped_invalid += 1
            return None

        # Validate: not stale
        now = datetime.now(timezone.utc)
        if now - exchange_ts > STALE_THRESHOLD:
            logger.warning(
                "Dropping stale trade: timestamp=%s (%.1f min old)",
                exchange_ts.isoformat(),
                (now - exchange_ts).total_seconds() / 60,
            )
            self.events_dropped_stale += 1
            return None

        price = payload.trade_price
        volume = payload.trade_size

        # Validate: price > 0, volume > 0
        if price <= 0:
            logger.warning("Dropping trade with invalid price: %s", price)
            self.events_dropped_invalid += 1
            return None
        if volume <= 0:
            logger.warning("Dropping trade with invalid volume: %s", volume)
            self.events_dropped_invalid += 1
            return None

        # Generate unique trade_id
        # Rithmic provides exchange_order_id for the aggressor; use it if available
        if payload.aggressor_exchange_order_id:
            trade_id = payload.aggressor_exchange_order_id
        elif payload.exchange_order_id:
            trade_id = payload.exchange_order_id
        else:
            # Fallback: generate from sequence
            self._sequence += 1
            trade_id = f"{self.instrument}:{payload.ssboe}:{self._sequence}"

        # Validate: no duplicates
        if trade_id in self._seen_trade_ids:
            logger.debug("Dropping duplicate trade_id: %s", trade_id)
            self.events_dropped_duplicate += 1
            return None
        self._seen_trade_ids.add(trade_id)
        # Prevent unbounded growth: keep last 100k trade IDs
        if len(self._seen_trade_ids) > 100_000:
            # Remove oldest ~10% (approximation via set pop)
            for _ in range(10_000):
                self._seen_trade_ids.pop()

        # Map aggressor side
        # Rithmic aggressor: "B" or "S" (or full "BUY"/"SELL")
        aggressor = payload.aggressor.upper() if payload.aggressor else ""
        if aggressor in ("B", "BUY"):
            side = Side.BUY
        elif aggressor in ("S", "SELL"):
            side = Side.SELL
        else:
            # Default to SELL if unknown (conservative)
            logger.debug("Unknown aggressor side '%s', defaulting to SELL", aggressor)
            side = Side.SELL

        event = TradeEvent(
            instrument=self.instrument,
            exchange_timestamp=exchange_ts,
            price=price,
            volume=volume,
            side=side,
            trade_id=trade_id,
        )

        # Buffer and publish
        self.buffer.append(event)
        self.trade_count += 1
        self.last_trade_time = event.exchange_timestamp
        self.events_yielded += 1
        self.event_bus.publish_sync(event)
        return event

    def process_raw(
        self,
        timestamp: datetime,
        price: float,
        volume: int,
        aggressor_side: str,
        trade_id: str = "",
    ) -> TradeEvent | None:
        """Process a raw trade (for testing or manual injection)."""
        self.events_received += 1

        # Validate: not stale
        now = datetime.now(timezone.utc)
        if now - timestamp > STALE_THRESHOLD:
            logger.warning(
                "Dropping stale trade: timestamp=%s (%.1f min old)",
                timestamp.isoformat(),
                (now - timestamp).total_seconds() / 60,
            )
            self.events_dropped_stale += 1
            return None

        # Validate: price > 0, volume > 0
        if price <= 0:
            logger.warning("Dropping trade with invalid price: %s", price)
            self.events_dropped_invalid += 1
            return None
        if volume <= 0:
            logger.warning("Dropping trade with invalid volume: %s", volume)
            self.events_dropped_invalid += 1
            return None

        # Generate trade_id if not provided
        if not trade_id:
            self._sequence += 1
            trade_id = f"{self.instrument}:{int(timestamp.timestamp())}:{self._sequence}"

        # Validate: no duplicates
        if trade_id in self._seen_trade_ids:
            logger.debug("Dropping duplicate trade_id: %s", trade_id)
            self.events_dropped_duplicate += 1
            return None
        self._seen_trade_ids.add(trade_id)

        side = Side.BUY if aggressor_side.upper() in ("B", "BUY") else Side.SELL

        event = TradeEvent(
            instrument=self.instrument,
            exchange_timestamp=timestamp,
            price=price,
            volume=volume,
            side=side,
            trade_id=trade_id,
        )

        self.buffer.append(event)
        self.trade_count += 1
        self.last_trade_time = event.exchange_timestamp
        self.events_yielded += 1
        self.event_bus.publish_sync(event)
        return event

    def get_recent(self, n: int = 100) -> list[TradeEvent]:
        """Return the last N trades from the buffer."""
        return list(self.buffer)[-n:]

    def get_volume_since(self, since: datetime) -> tuple[int, int]:
        """Return (buy_volume, sell_volume) since the given timestamp."""
        buy_vol = 0
        sell_vol = 0
        for trade in reversed(self.buffer):
            if trade.exchange_timestamp < since:
                break
            if trade.side == Side.BUY:
                buy_vol += trade.volume
            else:
                sell_vol += trade.volume
        return buy_vol, sell_vol

    def get_validation_stats(self) -> dict:
        """Return validation metrics for monitoring."""
        ratio = self.events_yielded / self.events_received if self.events_received else 1.0
        return {
            "events_received": self.events_received,
            "events_yielded": self.events_yielded,
            "events_dropped_stale": self.events_dropped_stale,
            "events_dropped_invalid": self.events_dropped_invalid,
            "events_dropped_duplicate": self.events_dropped_duplicate,
            "validation_ratio": ratio,
        }

    def clear(self) -> None:
        """Clear state on reconnection."""
        self.buffer.clear()
        self._seen_trade_ids.clear()
        self._sequence = 0
        self.trade_count = 0
        self.last_trade_time = None
        logger.info("TradeHandler cleared (reconnection)")
