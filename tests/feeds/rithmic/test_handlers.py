"""Tests for Rithmic event normalization handlers.

Tests TradeHandler and MBOHandler with mock protobuf payloads.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

import pytest

from booksmart.core.event_bus import EventBus
from booksmart.core.types import BBOEvent, OrderBookEvent, Side, TradeEvent
from booksmart.feeds.rithmic.mbo_handler import MBOHandler
from booksmart.feeds.rithmic.order_book import OrderBook
from booksmart.feeds.rithmic.trade_handler import TradeHandler


# ── Mock Protobuf Payloads ───────────────────────────────────────────────────


@dataclass
class MockLastTrade:
    """Mock Rithmic LastTrade protobuf message."""

    ssboe: int = 0
    usecs: int = 0
    trade_price: float = 0.0
    trade_size: int = 0
    aggressor: str = ""
    exchange_order_id: str = ""
    aggressor_exchange_order_id: str = ""


@dataclass
class MockDepthByOrder:
    """Mock Rithmic DepthByOrder protobuf message."""

    ssboe: int = 0
    usecs: int = 0
    update_type: int = 0  # 1=NEW, 2=CHANGE, 3=DELETE
    transaction_type: int = 0  # 1=BUY, 2=SELL
    exchange_order_id: str = ""
    depth_price: float = 0.0
    depth_size: int = 0


@dataclass
class MockBestBidOffer:
    """Mock Rithmic BestBidOffer protobuf message."""

    ssboe: int = 0
    usecs: int = 0
    bid_price: float = 0.0
    bid_size: int = 0
    ask_price: float = 0.0
    ask_size: int = 0


def current_ssboe() -> int:
    """Return current time as seconds since epoch."""
    return int(datetime.now(timezone.utc).timestamp())


# ── TradeHandler Tests ───────────────────────────────────────────────────────


class TestTradeHandler:
    """Tests for TradeHandler normalization and validation."""

    @pytest.fixture
    def event_bus(self) -> EventBus:
        return EventBus()

    @pytest.fixture
    def handler(self, event_bus: EventBus) -> TradeHandler:
        return TradeHandler(instrument="GCM5", event_bus=event_bus)

    def test_process_valid_trade(self, handler: TradeHandler) -> None:
        """Valid trade should be normalized to TradeEvent."""
        payload = MockLastTrade(
            ssboe=current_ssboe(),
            usecs=500_000,
            trade_price=2345.60,
            trade_size=5,
            aggressor="B",
            aggressor_exchange_order_id="ORD123",
        )

        event = handler.process(payload)

        assert event is not None
        assert isinstance(event, TradeEvent)
        assert event.instrument == "GCM5"
        assert event.price == 2345.60
        assert event.volume == 5
        assert event.side == Side.BUY
        assert event.trade_id == "ORD123"
        assert handler.events_yielded == 1
        assert handler.events_received == 1

    def test_process_sell_trade(self, handler: TradeHandler) -> None:
        """Sell aggressor should map to Side.SELL."""
        payload = MockLastTrade(
            ssboe=current_ssboe(),
            usecs=0,
            trade_price=2345.60,
            trade_size=10,
            aggressor="S",
            exchange_order_id="ORD456",
        )

        event = handler.process(payload)

        assert event is not None
        assert event.side == Side.SELL
        assert event.trade_id == "ORD456"

    def test_reject_stale_trade(self, handler: TradeHandler) -> None:
        """Trades older than 5 minutes should be dropped."""
        stale_time = current_ssboe() - 6 * 60  # 6 minutes ago
        payload = MockLastTrade(
            ssboe=stale_time,
            usecs=0,
            trade_price=2345.60,
            trade_size=5,
            aggressor="B",
        )

        event = handler.process(payload)

        assert event is None
        assert handler.events_dropped_stale == 1
        assert handler.events_yielded == 0

    def test_reject_invalid_price(self, handler: TradeHandler) -> None:
        """Trades with price <= 0 should be dropped."""
        payload = MockLastTrade(
            ssboe=current_ssboe(),
            usecs=0,
            trade_price=0.0,
            trade_size=5,
            aggressor="B",
        )

        event = handler.process(payload)

        assert event is None
        assert handler.events_dropped_invalid == 1

    def test_reject_negative_price(self, handler: TradeHandler) -> None:
        """Trades with negative price should be dropped."""
        payload = MockLastTrade(
            ssboe=current_ssboe(),
            usecs=0,
            trade_price=-100.0,
            trade_size=5,
            aggressor="B",
        )

        event = handler.process(payload)

        assert event is None
        assert handler.events_dropped_invalid == 1

    def test_reject_invalid_volume(self, handler: TradeHandler) -> None:
        """Trades with volume <= 0 should be dropped."""
        payload = MockLastTrade(
            ssboe=current_ssboe(),
            usecs=0,
            trade_price=2345.60,
            trade_size=0,
            aggressor="B",
        )

        event = handler.process(payload)

        assert event is None
        assert handler.events_dropped_invalid == 1

    def test_reject_duplicate_trade_id(self, handler: TradeHandler) -> None:
        """Duplicate trade IDs should be dropped."""
        payload1 = MockLastTrade(
            ssboe=current_ssboe(),
            usecs=0,
            trade_price=2345.60,
            trade_size=5,
            aggressor="B",
            aggressor_exchange_order_id="DUP001",
        )
        payload2 = MockLastTrade(
            ssboe=current_ssboe(),
            usecs=100_000,
            trade_price=2346.00,
            trade_size=3,
            aggressor="S",
            aggressor_exchange_order_id="DUP001",  # Same ID
        )

        event1 = handler.process(payload1)
        event2 = handler.process(payload2)

        assert event1 is not None
        assert event2 is None
        assert handler.events_dropped_duplicate == 1
        assert handler.events_yielded == 1

    def test_generate_trade_id_fallback(self, handler: TradeHandler) -> None:
        """Trade ID should be generated if not provided by exchange."""
        payload = MockLastTrade(
            ssboe=current_ssboe(),
            usecs=0,
            trade_price=2345.60,
            trade_size=5,
            aggressor="B",
            exchange_order_id="",
            aggressor_exchange_order_id="",
        )

        event = handler.process(payload)

        assert event is not None
        assert event.trade_id != ""
        assert event.trade_id.startswith("GCM5:")

    def test_exchange_timestamp_used(self, handler: TradeHandler) -> None:
        """Exchange timestamp (ssboe+usecs) should be used, not receive time."""
        known_ssboe = current_ssboe() - 30  # 30 seconds ago
        payload = MockLastTrade(
            ssboe=known_ssboe,
            usecs=123_456,
            trade_price=2345.60,
            trade_size=5,
            aggressor="B",
            aggressor_exchange_order_id="TS001",
        )

        event = handler.process(payload)

        assert event is not None
        expected_ts = datetime.fromtimestamp(known_ssboe + 123_456 / 1_000_000, tz=timezone.utc)
        assert event.exchange_timestamp == expected_ts

    def test_validation_stats(self, handler: TradeHandler) -> None:
        """Validation stats should track received vs yielded."""
        # Process mix of valid and invalid
        valid = MockLastTrade(
            ssboe=current_ssboe(),
            usecs=0,
            trade_price=100.0,
            trade_size=1,
            aggressor="B",
            aggressor_exchange_order_id="V1",
        )
        invalid_price = MockLastTrade(
            ssboe=current_ssboe(), usecs=0, trade_price=0.0, trade_size=1, aggressor="B"
        )
        stale = MockLastTrade(
            ssboe=current_ssboe() - 400, usecs=0, trade_price=100.0, trade_size=1, aggressor="B"
        )

        handler.process(valid)
        handler.process(invalid_price)
        handler.process(stale)

        stats = handler.get_validation_stats()
        assert stats["events_received"] == 3
        assert stats["events_yielded"] == 1
        assert stats["events_dropped_invalid"] == 1
        assert stats["events_dropped_stale"] == 1
        assert stats["validation_ratio"] == pytest.approx(1 / 3)

    def test_process_raw_valid(self, handler: TradeHandler) -> None:
        """process_raw should work for manual injection."""
        ts = datetime.now(timezone.utc)
        event = handler.process_raw(
            timestamp=ts,
            price=2345.60,
            volume=5,
            aggressor_side="BUY",
            trade_id="RAW001",
        )

        assert event is not None
        assert event.price == 2345.60
        assert event.side == Side.BUY


# ── MBOHandler Tests ─────────────────────────────────────────────────────────


class TestMBOHandler:
    """Tests for MBOHandler normalization and validation."""

    @pytest.fixture
    def event_bus(self) -> EventBus:
        return EventBus()

    @pytest.fixture
    def order_book(self) -> OrderBook:
        return OrderBook()

    @pytest.fixture
    def handler(self, order_book: OrderBook, event_bus: EventBus) -> MBOHandler:
        return MBOHandler(instrument="GCM5", order_book=order_book, event_bus=event_bus)

    def test_process_add_order(self, handler: MBOHandler) -> None:
        """ADD order should be normalized to OrderBookEvent."""
        payload = MockDepthByOrder(
            ssboe=current_ssboe(),
            usecs=0,
            update_type=1,  # NEW
            transaction_type=1,  # BUY
            exchange_order_id="MBO001",
            depth_price=2345.50,
            depth_size=10,
        )

        event = handler.process(payload)

        assert event is not None
        assert isinstance(event, OrderBookEvent)
        assert event.instrument == "GCM5"
        assert event.action == "ADD"
        assert event.side == "BUY"
        assert event.order_id == "MBO001"
        assert event.price == 2345.50
        assert event.size == 10

    def test_process_modify_order(self, handler: MBOHandler) -> None:
        """MODIFY order should map to MODIFY action."""
        payload = MockDepthByOrder(
            ssboe=current_ssboe(),
            usecs=0,
            update_type=2,  # CHANGE
            transaction_type=2,  # SELL
            exchange_order_id="MBO002",
            depth_price=2346.00,
            depth_size=5,
        )

        event = handler.process(payload)

        assert event is not None
        assert event.action == "MODIFY"
        assert event.side == "SELL"

    def test_process_delete_order(self, handler: MBOHandler) -> None:
        """DELETE order should map to DELETE action with size=0 allowed."""
        payload = MockDepthByOrder(
            ssboe=current_ssboe(),
            usecs=0,
            update_type=3,  # DELETE
            transaction_type=1,  # BUY
            exchange_order_id="MBO003",
            depth_price=2345.50,
            depth_size=0,  # Size 0 is valid for DELETE
        )

        event = handler.process(payload)

        assert event is not None
        assert event.action == "DELETE"
        assert event.size == 0

    def test_reject_stale_mbo(self, handler: MBOHandler) -> None:
        """MBO events older than 5 minutes should be dropped."""
        stale_time = current_ssboe() - 6 * 60
        payload = MockDepthByOrder(
            ssboe=stale_time,
            usecs=0,
            update_type=1,
            transaction_type=1,
            exchange_order_id="STALE001",
            depth_price=2345.50,
            depth_size=10,
        )

        event = handler.process(payload)

        assert event is None
        assert handler.events_dropped_stale == 1

    def test_reject_invalid_price(self, handler: MBOHandler) -> None:
        """MBO with price <= 0 should be dropped."""
        payload = MockDepthByOrder(
            ssboe=current_ssboe(),
            usecs=0,
            update_type=1,
            transaction_type=1,
            exchange_order_id="INV001",
            depth_price=0.0,
            depth_size=10,
        )

        event = handler.process(payload)

        assert event is None
        assert handler.events_dropped_invalid == 1

    def test_reject_negative_size(self, handler: MBOHandler) -> None:
        """MBO with size < 0 should be dropped."""
        payload = MockDepthByOrder(
            ssboe=current_ssboe(),
            usecs=0,
            update_type=1,
            transaction_type=1,
            exchange_order_id="INV002",
            depth_price=2345.50,
            depth_size=-5,
        )

        event = handler.process(payload)

        assert event is None
        assert handler.events_dropped_invalid == 1

    def test_reject_missing_order_id(self, handler: MBOHandler) -> None:
        """MBO without order_id should be dropped."""
        payload = MockDepthByOrder(
            ssboe=current_ssboe(),
            usecs=0,
            update_type=1,
            transaction_type=1,
            exchange_order_id="",  # Missing
            depth_price=2345.50,
            depth_size=10,
        )

        event = handler.process(payload)

        assert event is None
        assert handler.events_dropped_invalid == 1

    def test_reject_unknown_update_type(self, handler: MBOHandler) -> None:
        """Unknown update_type should be dropped."""
        payload = MockDepthByOrder(
            ssboe=current_ssboe(),
            usecs=0,
            update_type=99,  # Unknown
            transaction_type=1,
            exchange_order_id="UNK001",
            depth_price=2345.50,
            depth_size=10,
        )

        event = handler.process(payload)

        assert event is None
        assert handler.events_dropped_invalid == 1

    def test_bbo_emitted_on_change(self, handler: MBOHandler, order_book: OrderBook) -> None:
        """BBO should be derived from order book when best bid/ask changes."""
        # Add a bid
        bid_payload = MockDepthByOrder(
            ssboe=current_ssboe(),
            usecs=0,
            update_type=1,
            transaction_type=1,  # BUY
            exchange_order_id="BID001",
            depth_price=2345.50,
            depth_size=10,
        )
        handler.process(bid_payload)

        # Add an ask
        ask_payload = MockDepthByOrder(
            ssboe=current_ssboe(),
            usecs=1000,
            update_type=1,
            transaction_type=2,  # SELL
            exchange_order_id="ASK001",
            depth_price=2346.00,
            depth_size=5,
        )
        handler.process(ask_payload)

        # BBO should have been emitted (tracked by counter)
        assert handler.bbo_events_emitted >= 1
        # Order book should have the BBO cached
        bbo = order_book.get_bbo()
        assert bbo is not None
        assert bbo.bid == 2345.50
        assert bbo.bid_size == 10
        assert bbo.ask == 2346.00
        assert bbo.ask_size == 5

    def test_process_explicit_bbo(self, handler: MBOHandler) -> None:
        """Explicit BBO message should be processed."""
        payload = MockBestBidOffer(
            ssboe=current_ssboe(),
            usecs=0,
            bid_price=2345.50,
            bid_size=100,
            ask_price=2346.00,
            ask_size=50,
        )

        event = handler.process_bbo(payload)

        assert event is not None
        assert isinstance(event, BBOEvent)
        assert event.bid == 2345.50
        assert event.bid_size == 100
        assert event.ask == 2346.00
        assert event.ask_size == 50
        assert handler.bbo_events_emitted == 1

    def test_reject_stale_bbo(self, handler: MBOHandler) -> None:
        """Stale BBO should be dropped."""
        stale_time = current_ssboe() - 6 * 60
        payload = MockBestBidOffer(
            ssboe=stale_time,
            usecs=0,
            bid_price=2345.50,
            bid_size=100,
            ask_price=2346.00,
            ask_size=50,
        )

        event = handler.process_bbo(payload)

        assert event is None
        assert handler.events_dropped_stale == 1

    def test_reject_invalid_bbo_prices(self, handler: MBOHandler) -> None:
        """BBO with invalid prices should be dropped."""
        payload = MockBestBidOffer(
            ssboe=current_ssboe(),
            usecs=0,
            bid_price=0.0,  # Invalid
            bid_size=100,
            ask_price=2346.00,
            ask_size=50,
        )

        event = handler.process_bbo(payload)

        assert event is None
        assert handler.events_dropped_invalid == 1

    def test_order_book_updated(self, handler: MBOHandler, order_book: OrderBook) -> None:
        """Order book should be updated on valid MBO events."""
        payload = MockDepthByOrder(
            ssboe=current_ssboe(),
            usecs=0,
            update_type=1,
            transaction_type=1,
            exchange_order_id="OB001",
            depth_price=2345.50,
            depth_size=10,
        )

        handler.process(payload)

        # Verify order book was updated
        assert order_book.order_count() == 1
        assert order_book.get_level_volume(2345.50, "BUY") == 10

    def test_validation_stats(self, handler: MBOHandler) -> None:
        """Validation stats should track all metrics."""
        valid = MockDepthByOrder(
            ssboe=current_ssboe(),
            usecs=0,
            update_type=1,
            transaction_type=1,
            exchange_order_id="V1",
            depth_price=100.0,
            depth_size=10,
        )
        invalid = MockDepthByOrder(
            ssboe=current_ssboe(),
            usecs=0,
            update_type=1,
            transaction_type=1,
            exchange_order_id="",
            depth_price=100.0,
            depth_size=10,  # Missing order_id
        )

        handler.process(valid)
        handler.process(invalid)

        stats = handler.get_validation_stats()
        assert stats["events_received"] == 2
        assert stats["events_yielded"] == 1
        assert stats["events_dropped_invalid"] == 1
        assert stats["validation_ratio"] == 0.5

    def test_process_raw_valid(self, handler: MBOHandler) -> None:
        """process_raw should work for manual injection."""
        event = handler.process_raw(
            order_id="RAW001",
            action="ADD",
            side="BUY",
            price=2345.50,
            size=10,
        )

        assert event is not None
        assert event.action == "ADD"
        assert event.side == "BUY"

    def test_process_raw_invalid_action(self, handler: MBOHandler) -> None:
        """process_raw should reject invalid action."""
        event = handler.process_raw(
            order_id="RAW002",
            action="INVALID",
            side="BUY",
            price=2345.50,
            size=10,
        )

        assert event is None
        assert handler.events_dropped_invalid == 1


# ── Integration Tests ────────────────────────────────────────────────────────


class TestHandlerIntegration:
    """Integration tests for handlers working together."""

    def test_handlers_process_events_correctly(self) -> None:
        """Handlers should process events and update state correctly."""
        event_bus = EventBus()
        order_book = OrderBook()
        trade_handler = TradeHandler(instrument="GCM5", event_bus=event_bus)
        mbo_handler = MBOHandler(instrument="GCM5", order_book=order_book, event_bus=event_bus)

        # Process a trade
        trade_payload = MockLastTrade(
            ssboe=current_ssboe(),
            usecs=0,
            trade_price=2345.60,
            trade_size=5,
            aggressor="B",
            aggressor_exchange_order_id="T001",
        )
        trade_event = trade_handler.process(trade_payload)

        # Process MBO events to build order book
        bid_payload = MockDepthByOrder(
            ssboe=current_ssboe(),
            usecs=0,
            update_type=1,
            transaction_type=1,
            exchange_order_id="B001",
            depth_price=2345.50,
            depth_size=10,
        )
        ask_payload = MockDepthByOrder(
            ssboe=current_ssboe(),
            usecs=0,
            update_type=1,
            transaction_type=2,
            exchange_order_id="A001",
            depth_price=2346.00,
            depth_size=5,
        )
        mbo_event1 = mbo_handler.process(bid_payload)
        mbo_event2 = mbo_handler.process(ask_payload)

        # Verify events were created
        assert trade_event is not None
        assert mbo_event1 is not None
        assert mbo_event2 is not None

        # Verify handler state
        assert trade_handler.events_yielded == 1
        assert mbo_handler.events_yielded == 2
        assert mbo_handler.bbo_events_emitted >= 1

        # Verify order book state
        assert order_book.order_count() == 2
        bbo = order_book.get_bbo()
        assert bbo is not None

    def test_fields_match_core_types(self) -> None:
        """Output events should match core/types.py exactly."""
        event_bus = EventBus()
        order_book = OrderBook()
        trade_handler = TradeHandler(instrument="GCM5", event_bus=event_bus)
        mbo_handler = MBOHandler(instrument="GCM5", order_book=order_book, event_bus=event_bus)

        # TradeEvent fields
        trade = trade_handler.process(
            MockLastTrade(
                ssboe=current_ssboe(),
                usecs=0,
                trade_price=2345.60,
                trade_size=5,
                aggressor="B",
                aggressor_exchange_order_id="T001",
            )
        )
        assert hasattr(trade, "instrument")
        assert hasattr(trade, "exchange_timestamp")
        assert hasattr(trade, "price")
        assert hasattr(trade, "volume")
        assert hasattr(trade, "side")
        assert hasattr(trade, "trade_id")
        assert isinstance(trade.side, Side)

        # OrderBookEvent fields
        mbo = mbo_handler.process(
            MockDepthByOrder(
                ssboe=current_ssboe(),
                usecs=0,
                update_type=1,
                transaction_type=1,
                exchange_order_id="M001",
                depth_price=2345.50,
                depth_size=10,
            )
        )
        assert hasattr(mbo, "instrument")
        assert hasattr(mbo, "timestamp")
        assert hasattr(mbo, "order_id")
        assert hasattr(mbo, "action")
        assert hasattr(mbo, "side")
        assert hasattr(mbo, "price")
        assert hasattr(mbo, "size")
