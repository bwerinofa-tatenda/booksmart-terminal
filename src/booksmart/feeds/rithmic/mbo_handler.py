"""MBO data normalisation handler.

Processes raw MBO protobuf messages and updates the order book.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

from ...core.event_bus import EventBus
from ...core.types import BBOEvent, OrderBookEvent
from .order_book import OrderBook

logger = logging.getLogger(__name__)

STALE_THRESHOLD = timedelta(minutes=5)

# Rithmic update_type enum values
UPDATE_TYPE_NEW = 1
UPDATE_TYPE_CHANGE = 2
UPDATE_TYPE_DELETE = 3

# Rithmic transaction_type enum values
TRANSACTION_TYPE_BUY = 1
TRANSACTION_TYPE_SELL = 2


class MBOHandler:
    """Normalises raw MBO data and updates the order book.

    Processes ADD/MODIFY/DELETE events from Rithmic and feeds them
    into the OrderBook for aggregated level tracking.

    Also derives BBO from order book state after each update.
    """

    def __init__(self, instrument: str, order_book: OrderBook, event_bus: EventBus) -> None:
        self.instrument = instrument
        self.order_book = order_book
        self.event_bus = event_bus
        self.event_count: int = 0
        self._last_bbo: tuple[float, int, float, int] | None = None
        # Validation metrics
        self.events_received: int = 0
        self.events_yielded: int = 0
        self.events_dropped_stale: int = 0
        self.events_dropped_invalid: int = 0
        self.bbo_events_emitted: int = 0

    def process(self, payload: object) -> OrderBookEvent | None:
        """Process a Rithmic DepthByOrder protobuf payload.

        Returns OrderBookEvent if valid, None if dropped.
        Also emits BBOEvent if BBO changed.
        """
        self.events_received += 1

        # Extract exchange timestamp from ssboe + usecs
        try:
            exchange_ts = datetime.fromtimestamp(
                payload.ssboe + payload.usecs / 1_000_000, tz=timezone.utc
            )
        except (ValueError, OSError) as e:
            logger.warning(
                "Invalid timestamp in MBO: ssboe=%s, usecs=%s: %s", payload.ssboe, payload.usecs, e
            )
            self.events_dropped_invalid += 1
            return None

        # Validate: not stale
        now = datetime.now(timezone.utc)
        if now - exchange_ts > STALE_THRESHOLD:
            logger.warning(
                "Dropping stale MBO event: timestamp=%s (%.1f min old)",
                exchange_ts.isoformat(),
                (now - exchange_ts).total_seconds() / 60,
            )
            self.events_dropped_stale += 1
            return None

        # Map update_type to action string
        update_type = payload.update_type
        if update_type == UPDATE_TYPE_NEW:
            action = "ADD"
        elif update_type == UPDATE_TYPE_CHANGE:
            action = "MODIFY"
        elif update_type == UPDATE_TYPE_DELETE:
            action = "DELETE"
        else:
            logger.warning("Unknown MBO update_type: %s", update_type)
            self.events_dropped_invalid += 1
            return None

        # Map transaction_type to side string
        transaction_type = payload.transaction_type
        if transaction_type == TRANSACTION_TYPE_BUY:
            side = "BUY"
        elif transaction_type == TRANSACTION_TYPE_SELL:
            side = "SELL"
        else:
            logger.warning("Unknown MBO transaction_type: %s", transaction_type)
            self.events_dropped_invalid += 1
            return None

        # Extract order_id
        order_id = payload.exchange_order_id
        if not order_id:
            logger.warning("MBO event missing order_id")
            self.events_dropped_invalid += 1
            return None

        price = payload.depth_price
        size = payload.depth_size

        # Validate: price > 0
        if price <= 0:
            logger.warning("Dropping MBO with invalid price: %s", price)
            self.events_dropped_invalid += 1
            return None

        # Validate: size >= 0 (0 is valid for DELETE)
        if size < 0:
            logger.warning("Dropping MBO with invalid size: %s", size)
            self.events_dropped_invalid += 1
            return None

        event = OrderBookEvent(
            instrument=self.instrument,
            timestamp=exchange_ts,
            order_id=order_id,
            action=action,
            side=side,
            price=price,
            size=size,
        )

        # Update order book
        self.order_book.process_mbo_event(event)
        self.event_count += 1
        self.events_yielded += 1
        self.event_bus.publish_sync(event)

        # Derive and emit BBO if changed
        self._emit_bbo_if_changed(exchange_ts)

        return event

    def process_bbo(self, payload: object) -> BBOEvent | None:
        """Process explicit BBO message from Rithmic.

        Returns BBOEvent if valid, None if dropped.
        """
        self.events_received += 1

        # Extract timestamp
        try:
            exchange_ts = datetime.fromtimestamp(
                payload.ssboe + payload.usecs / 1_000_000, tz=timezone.utc
            )
        except (ValueError, OSError) as e:
            logger.warning(
                "Invalid timestamp in BBO: ssboe=%s, usecs=%s: %s", payload.ssboe, payload.usecs, e
            )
            self.events_dropped_invalid += 1
            return None

        # Validate: not stale
        now = datetime.now(timezone.utc)
        if now - exchange_ts > STALE_THRESHOLD:
            logger.warning(
                "Dropping stale BBO: timestamp=%s (%.1f min old)",
                exchange_ts.isoformat(),
                (now - exchange_ts).total_seconds() / 60,
            )
            self.events_dropped_stale += 1
            return None

        bid = payload.bid_price
        bid_size = payload.bid_size
        ask = payload.ask_price
        ask_size = payload.ask_size

        # Validate prices
        if bid <= 0 or ask <= 0:
            logger.warning("Dropping BBO with invalid prices: bid=%s, ask=%s", bid, ask)
            self.events_dropped_invalid += 1
            return None

        bbo_event = BBOEvent(
            instrument=self.instrument,
            timestamp=exchange_ts,
            bid=bid,
            bid_size=bid_size,
            ask=ask,
            ask_size=ask_size,
        )

        # Update order book's BBO cache
        self.order_book.update_bbo(bbo_event)
        self._last_bbo = (bid, bid_size, ask, ask_size)
        self.bbo_events_emitted += 1
        self.events_yielded += 1
        self.event_bus.publish_sync(bbo_event)

        return bbo_event

    def _emit_bbo_if_changed(self, timestamp: datetime) -> None:
        """Derive BBO from order book and emit if changed."""
        depth = self.order_book.get_depth(n_levels=1)
        bids = depth.get("bids", [])
        asks = depth.get("asks", [])

        if not bids or not asks:
            return

        best_bid = bids[0]
        best_ask = asks[0]

        current_bbo = (
            best_bid.price,
            best_bid.total_size,
            best_ask.price,
            best_ask.total_size,
        )

        if current_bbo != self._last_bbo:
            self._last_bbo = current_bbo
            bbo_event = BBOEvent(
                instrument=self.instrument,
                timestamp=timestamp,
                bid=best_bid.price,
                bid_size=best_bid.total_size,
                ask=best_ask.price,
                ask_size=best_ask.total_size,
            )
            self.order_book.update_bbo(bbo_event)
            self.bbo_events_emitted += 1
            self.event_bus.publish_sync(bbo_event)

    def process_raw(
        self,
        order_id: str,
        action: str,
        side: str,
        price: float,
        size: int,
        timestamp: datetime | None = None,
    ) -> OrderBookEvent | None:
        """Process raw MBO data (for testing or manual injection)."""
        self.events_received += 1
        ts = timestamp or datetime.now(timezone.utc)

        # Validate: not stale
        now = datetime.now(timezone.utc)
        if now - ts > STALE_THRESHOLD:
            logger.warning(
                "Dropping stale MBO: timestamp=%s (%.1f min old)",
                ts.isoformat(),
                (now - ts).total_seconds() / 60,
            )
            self.events_dropped_stale += 1
            return None

        # Validate order_id
        if not order_id:
            logger.warning("MBO event missing order_id")
            self.events_dropped_invalid += 1
            return None

        # Validate action
        if action not in ("ADD", "MODIFY", "DELETE"):
            logger.warning("Invalid MBO action: %s", action)
            self.events_dropped_invalid += 1
            return None

        # Validate side
        if side not in ("BUY", "SELL"):
            logger.warning("Invalid MBO side: %s", side)
            self.events_dropped_invalid += 1
            return None

        # Validate: price > 0
        if price <= 0:
            logger.warning("Dropping MBO with invalid price: %s", price)
            self.events_dropped_invalid += 1
            return None

        # Validate: size >= 0
        if size < 0:
            logger.warning("Dropping MBO with invalid size: %s", size)
            self.events_dropped_invalid += 1
            return None

        event = OrderBookEvent(
            instrument=self.instrument,
            timestamp=ts,
            order_id=order_id,
            action=action,
            side=side,
            price=price,
            size=size,
        )

        self.order_book.process_mbo_event(event)
        self.event_count += 1
        self.events_yielded += 1
        self.event_bus.publish_sync(event)

        # Derive and emit BBO if changed
        self._emit_bbo_if_changed(ts)

        return event

    def get_validation_stats(self) -> dict:
        """Return validation metrics for monitoring."""
        ratio = self.events_yielded / self.events_received if self.events_received else 1.0
        return {
            "events_received": self.events_received,
            "events_yielded": self.events_yielded,
            "events_dropped_stale": self.events_dropped_stale,
            "events_dropped_invalid": self.events_dropped_invalid,
            "bbo_events_emitted": self.bbo_events_emitted,
            "validation_ratio": ratio,
        }

    def clear(self) -> None:
        """Clear state on reconnection."""
        self.event_count = 0
        self._last_bbo = None
        logger.info("MBOHandler cleared (reconnection)")
