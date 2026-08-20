"""Integration tests for NatsFeed — mock NATS, publish NormalizedTick, verify events.

Tests the full deserialization pipeline: MessagePack NormalizedTick → TradeEvent/BBOEvent/OrderBookEvent.
Uses skipif msgpack to allow local dev without nats-py/msgpack installed.
"""

from __future__ import annotations

import asyncio
import json
import time
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock

import pytest

try:
    import msgpack  # noqa: F401
    import nats  # noqa: F401
    from nats.errors import SlowConsumerError

    from booksmart.core.types import BBOEvent, OrderBookEvent, OrderBookSnapshot, Side, TradeEvent
    from booksmart.feeds.nats_feed import (
        _AGGRESSOR_BUY,
        _K_AGGRESSOR,
        _K_ASK_PRICE,
        _K_ASK_SIZE,
        _K_BID_PRICE,
        _K_BID_SIZE,
        _K_MBO_ACTION,
        _K_MBO_PRICE,
        _K_MBO_SIDE,
        _K_MBO_SIZE,
        _K_MBP_ASK_PRICES,
        _K_MBP_ASK_SIZES,
        _K_MBP_BID_PRICES,
        _K_MBP_BID_SIZES,
        _K_MBP_UPDATE_TYPE,
        _K_ORDER_ID,
        _K_SSBOE,
        _K_SYMBOL,
        _K_TRADE_PRICE,
        _K_TRADE_SIZE,
        _K_TYPE,
        _K_USECS,
        _TICK_BBO,
        _TICK_MBO,
        _TICK_MBP,
        _TICK_PENDING_BYTES_LIMIT,
        _TICK_PENDING_MSGS_LIMIT,
        _TICK_TRADE,
        NatsFeed,
        NatsFeedConfig,
    )

    HAS_NATS = True
except ImportError:
    HAS_NATS = False

pytestmark = pytest.mark.skipif(not HAS_NATS, reason="nats-py / msgpack not installed")


# ── Helpers ────────────────────────────────────────────────────────────────────


def _make_tick_array(
    tick_type=0,
    symbol="",
    exchange="",
    ssboe=0,
    usecs=0,
    trade_price=0.0,
    trade_size=0,
    aggressor=0,
    trade_volume=0,
    bid_price=0.0,
    bid_size=0,
    ask_price=0.0,
    ask_size=0,
    order_id="",
    mbo_action=0,
    mbo_side=0,
    mbo_price=0.0,
    mbo_size=0,
    sequence_number=0,
) -> bytes:
    """Build a MessagePack-encoded NormalizedTick in array format.

    C# ``[MessagePackObject]`` with ``[Key(N)]`` serialises as an array,
    so this matches the actual wire format from the Rithmic bridge.
    """
    tick = [
        tick_type,
        symbol,
        exchange,
        ssboe,
        usecs,
        trade_price,
        trade_size,
        aggressor,
        trade_volume,
        bid_price,
        bid_size,
        ask_price,
        ask_size,
        order_id,
        mbo_action,
        mbo_side,
        mbo_price,
        mbo_size,
        sequence_number,
    ]
    return msgpack.packb(tick, use_bin_type=True)


def _make_trade_tick(
    symbol="GCM6",
    exchange="COMEX",
    price=3050.50,
    size=5,
    aggressor=1,
    volume=12500,
    ssboe=1744000000,
    usecs=500000,
) -> bytes:
    """Build a MessagePack-encoded NormalizedTick for a trade."""
    return _make_tick_array(
        tick_type=_TICK_TRADE,
        symbol=symbol,
        exchange=exchange,
        ssboe=ssboe,
        usecs=usecs,
        trade_price=price,
        trade_size=size,
        aggressor=aggressor,
        trade_volume=volume,
    )


def _make_bbo_tick(
    symbol="GCM6",
    exchange="COMEX",
    bid=3050.00,
    bid_size=10,
    ask=3050.50,
    ask_size=8,
    ssboe=1744000000,
    usecs=500000,
) -> bytes:
    """Build a MessagePack-encoded NormalizedTick for BBO."""
    return _make_tick_array(
        tick_type=_TICK_BBO,
        symbol=symbol,
        exchange=exchange,
        ssboe=ssboe,
        usecs=usecs,
        bid_price=bid,
        bid_size=bid_size,
        ask_price=ask,
        ask_size=ask_size,
    )


def _make_mbo_tick(
    symbol="GCM6",
    exchange="COMEX",
    order_id="ORD123",
    action=1,
    side=1,
    price=3050.00,
    size=10,
    seq=42,
    ssboe=1744000000,
    usecs=500000,
) -> bytes:
    """Build a MessagePack-encoded NormalizedTick for MBO."""
    return _make_tick_array(
        tick_type=_TICK_MBO,
        symbol=symbol,
        exchange=exchange,
        ssboe=ssboe,
        usecs=usecs,
        order_id=order_id,
        mbo_action=action,
        mbo_side=side,
        mbo_price=price,
        mbo_size=size,
        sequence_number=seq,
    )


def _make_mbp_tick(
    symbol="GCM6",
    exchange="COMEX",
    bid_prices: list[float] | None = None,
    bid_sizes: list[int] | None = None,
    ask_prices: list[float] | None = None,
    ask_sizes: list[int] | None = None,
    update_type: int = 7,
    ssboe=1744000000,
    usecs=500000,
) -> bytes:
    tick = [
        _TICK_MBP,
        symbol,
        exchange,
        ssboe,
        usecs,
        0.0,
        0,
        0,
        0,
        0.0,
        0,
        0.0,
        0,
        "",
        0,
        0,
        0.0,
        0,
        0,
        bid_prices or [],
        bid_sizes or [],
        ask_prices or [],
        ask_sizes or [],
        update_type,
    ]
    return msgpack.packb(tick, use_bin_type=True)


class FakeMsg:
    """Simulates a NATS message with .data attribute."""

    def __init__(self, data: bytes):
        self.data = data
        self.subject = ""


# ── Deserialization Tests ──────────────────────────────────────────────────────


class TestNatsFeedDeserializeTrade:
    """Verify NatsFeed._deserialize_tick produces correct TradeEvent."""

    def test_trade_buy(self):
        raw = msgpack.unpackb(_make_trade_tick(aggressor=1), raw=False)
        event = NatsFeed._deserialize_tick(raw)
        assert isinstance(event, TradeEvent)
        assert event.instrument == "GCM6"
        assert event.price == 3050.50
        assert event.volume == 5
        assert event.side == Side.BUY

    def test_trade_sell(self):
        raw = msgpack.unpackb(_make_trade_tick(aggressor=2), raw=False)
        event = NatsFeed._deserialize_tick(raw)
        assert isinstance(event, TradeEvent)
        assert event.side == Side.SELL

    def test_trade_timestamp(self):
        raw = msgpack.unpackb(_make_trade_tick(ssboe=1744000000, usecs=500000), raw=False)
        event = NatsFeed._deserialize_tick(raw)
        assert isinstance(event, TradeEvent)
        expected_ts = datetime.fromtimestamp(1744000000 + 500000 / 1_000_000, tz=timezone.utc)
        assert event.exchange_timestamp == expected_ts

    def test_trade_zero_ssboe_uses_now(self):
        raw = msgpack.unpackb(_make_trade_tick(ssboe=0), raw=False)
        before = datetime.now(timezone.utc)
        event = NatsFeed._deserialize_tick(raw)
        after = datetime.now(timezone.utc)
        assert isinstance(event, TradeEvent)
        assert before <= event.exchange_timestamp <= after

    def test_trade_unknown_aggressor_uses_uptick_rule(self):
        raw = msgpack.unpackb(
            _make_trade_tick(price=3050.60, aggressor=0),
            raw=False,
        )
        event = NatsFeed._deserialize_tick(
            raw,
            last_trade_price=3050.50,
            last_trade_side=Side.SELL,
        )
        assert isinstance(event, TradeEvent)
        assert event.side == Side.BUY

    def test_trade_unknown_aggressor_uses_downtick_rule(self):
        raw = msgpack.unpackb(
            _make_trade_tick(price=3050.40, aggressor=0),
            raw=False,
        )
        event = NatsFeed._deserialize_tick(
            raw,
            last_trade_price=3050.50,
            last_trade_side=Side.BUY,
        )
        assert isinstance(event, TradeEvent)
        assert event.side == Side.SELL

    def test_trade_unknown_aggressor_zero_tick_reuses_last_side(self):
        raw = msgpack.unpackb(
            _make_trade_tick(price=3050.50, aggressor=0),
            raw=False,
        )
        event = NatsFeed._deserialize_tick(
            raw,
            last_trade_price=3050.50,
            last_trade_side=Side.SELL,
        )
        assert isinstance(event, TradeEvent)
        assert event.side == Side.SELL

    def test_trade_unknown_aggressor_uses_bbo_midpoint_without_trade_context(self):
        raw = msgpack.unpackb(
            _make_trade_tick(price=3050.20, aggressor=0),
            raw=False,
        )
        event = NatsFeed._deserialize_tick(
            raw,
            bbo_bid=3050.00,
            bbo_ask=3050.30,
        )
        assert isinstance(event, TradeEvent)
        assert event.side == Side.BUY

    def test_trade_unknown_aggressor_defaults_to_buy_without_context(self):
        raw = msgpack.unpackb(
            _make_trade_tick(price=3050.20, aggressor=0),
            raw=False,
        )
        event = NatsFeed._deserialize_tick(raw)
        assert isinstance(event, TradeEvent)
        assert event.side == Side.BUY


class TestNatsFeedDeserializeBbo:
    """Verify NatsFeed._deserialize_tick produces correct BBOEvent."""

    def test_bbo_fields(self):
        raw = msgpack.unpackb(
            _make_bbo_tick(bid=3049.90, bid_size=12, ask=3050.10, ask_size=7),
            raw=False,
        )
        event = NatsFeed._deserialize_tick(raw)
        assert isinstance(event, BBOEvent)
        assert event.instrument == "GCM6"
        assert event.bid == 3049.90
        assert event.bid_size == 12
        assert event.ask == 3050.10
        assert event.ask_size == 7


class TestNatsFeedDeserializeMbo:
    """Verify NatsFeed._deserialize_tick produces correct OrderBookEvent."""

    def test_mbo_add_buy(self):
        raw = msgpack.unpackb(
            _make_mbo_tick(order_id="ORD99", action=1, side=1, price=3050.0, size=15),
            raw=False,
        )
        event = NatsFeed._deserialize_tick(raw)
        assert isinstance(event, OrderBookEvent)
        assert event.order_id == "ORD99"
        assert event.action == "ADD"
        assert event.side == "BUY"
        assert event.price == 3050.0
        assert event.size == 15

    def test_mbo_change_sell(self):
        raw = msgpack.unpackb(
            _make_mbo_tick(action=2, side=2),
            raw=False,
        )
        event = NatsFeed._deserialize_tick(raw)
        assert isinstance(event, OrderBookEvent)
        assert event.action == "MODIFY"
        assert event.side == "SELL"

    def test_mbo_delete(self):
        raw = msgpack.unpackb(
            _make_mbo_tick(action=3),
            raw=False,
        )
        event = NatsFeed._deserialize_tick(raw)
        assert isinstance(event, OrderBookEvent)
        assert event.action == "DELETE"

    def test_unknown_type_returns_none(self):
        tick = {_K_TYPE: 99, _K_SYMBOL: "X", _K_SSBOE: 0, _K_USECS: 0}
        event = NatsFeed._deserialize_tick(tick)
        assert event is None


class TestNatsFeedDeserializeMbp:
    """Verify NatsFeed._deserialize_tick produces correct OrderBookSnapshot."""

    def test_mbp_keeps_zero_size_levels_for_deletes(self):
        raw = msgpack.unpackb(
            _make_mbp_tick(
                bid_prices=[3049.9],
                bid_sizes=[0],
                ask_prices=[3050.1],
                ask_sizes=[5],
                update_type=7,
            ),
            raw=False,
        )
        event = NatsFeed._deserialize_tick(raw)
        assert isinstance(event, OrderBookSnapshot)
        assert event.bids == [(3049.9, 0)]
        assert event.asks == [(3050.1, 5)]
        assert event.update_type == 7

    def test_mbp_clear_without_levels_is_not_dropped(self):
        raw = msgpack.unpackb(_make_mbp_tick(update_type=1), raw=False)
        event = NatsFeed._deserialize_tick(raw)
        assert isinstance(event, OrderBookSnapshot)
        assert event.bids == []
        assert event.asks == []
        assert event.update_type == 1

    def test_mbp_non_clear_empty_levels_returns_none(self):
        raw = msgpack.unpackb(_make_mbp_tick(update_type=7), raw=False)
        event = NatsFeed._deserialize_tick(raw)
        assert event is None


class TestNatsFeedDeserializeArrayFormat:
    """C# MessagePackObject with [Key(N)] serialises as an array.

    These tests verify deserialization of the *actual* wire format
    produced by the Rithmic bridge (array, not map).
    """

    @staticmethod
    def _make_array_tick() -> list:
        """Build an array matching C# NormalizedTick layout."""
        return [
            0,  # 0  Type
            "",  # 1  Symbol
            "",  # 2  Exchange
            0,  # 3  Ssboe
            0,  # 4  Usecs
            0.0,  # 5  TradePrice
            0,  # 6  TradeSize
            0,  # 7  Aggressor
            0,  # 8  TradeVolume
            0.0,  # 9  BidPrice
            0,  # 10 BidSize
            0.0,  # 11 AskPrice
            0,  # 12 AskSize
            "",  # 13 OrderId
            0,  # 14 MboAction
            0,  # 15 MboSide
            0.0,  # 16 MboPrice
            0,  # 17 MboSize
            0,  # 18 SequenceNumber
            [],  # 19 MbpBidPrices
            [],  # 20 MbpBidSizes
            [],  # 21 MbpAskPrices
            [],  # 22 MbpAskSizes
            0,  # 23 MbpUpdateType
        ]

    def test_mbp_array(self):
        tick = self._make_array_tick()
        tick[_K_TYPE] = _TICK_MBP
        tick[_K_SYMBOL] = "GCM6"
        tick[_K_SSBOE] = 1744000000
        tick[_K_USECS] = 0
        tick[_K_MBP_BID_PRICES] = [3049.9]
        tick[_K_MBP_BID_SIZES] = [0]
        tick[_K_MBP_ASK_PRICES] = [3050.1]
        tick[_K_MBP_ASK_SIZES] = [8]
        tick[_K_MBP_UPDATE_TYPE] = 7

        event = NatsFeed._deserialize_tick(tick)
        assert isinstance(event, OrderBookSnapshot)
        assert event.bids == [(3049.9, 0)]
        assert event.asks == [(3050.1, 8)]
        assert event.update_type == 7

    def _empty_mbp(self, update_type: int, symbol: str = "GCM6"):
        tick = self._make_array_tick()
        tick[_K_TYPE] = _TICK_MBP
        tick[_K_SYMBOL] = symbol
        tick[_K_SSBOE] = 1744000000
        tick[_K_USECS] = 0
        tick[_K_MBP_UPDATE_TYPE] = update_type
        return tick

    def test_a_discarded_empty_snapshot_is_counted(self):
        """D1: the discard is silent today, so its occurrence is unknowable.

        The bridge publishes an empty MBP frame unconditionally
        (``MessageRouter.cs:253-298`` has no empty-array guard), so this filter
        is reachable. Seven instruments have never been seen to trigger it, and
        a bounded negative from seven probes is not the same as never. Counting
        the discard is what turns "not observed" into a question production can
        answer.
        """
        from booksmart.feeds import nats_feed as nf

        nf.reset_empty_mbp_discards()
        assert NatsFeed._deserialize_tick(self._empty_mbp(3)) is None
        assert nf.empty_mbp_discards() == {("GCM6", 3): 1}

    def test_the_discard_counter_separates_symbol_and_update_type(self):
        """A global count could not tell a SOLO delta from a lost snapshot.

        Only update type 3 loses a whole book. Type 7 losing an empty delta is
        harmless, so a single number that mixed them would answer the wrong
        question.
        """
        from booksmart.feeds import nats_feed as nf

        nf.reset_empty_mbp_discards()
        NatsFeed._deserialize_tick(self._empty_mbp(3))
        NatsFeed._deserialize_tick(self._empty_mbp(3))
        NatsFeed._deserialize_tick(self._empty_mbp(7))
        NatsFeed._deserialize_tick(self._empty_mbp(7, symbol="ESU6"))
        assert nf.empty_mbp_discards() == {
            ("GCM6", 3): 2,
            ("GCM6", 7): 1,
            ("ESU6", 7): 1,
        }

    def test_clear_and_no_book_are_propagated_and_never_counted(self):
        """The control, and the reason the filter has an exemption at all.

        CLEAR (1) and NO_BOOK (2) are legitimately empty. They must still reach
        the order book so it can reset, and counting them would bury a real
        snapshot loss under ordinary resets.
        """
        from booksmart.feeds import nats_feed as nf

        nf.reset_empty_mbp_discards()
        for update_type in (1, 2):
            event = NatsFeed._deserialize_tick(self._empty_mbp(update_type))
            assert event is not None, f"update type {update_type} must propagate"
            assert event.bids == [] and event.asks == []
            assert event.update_type == update_type
        assert nf.empty_mbp_discards() == {}

    def test_a_snapshot_carrying_levels_is_never_counted(self):
        """The second control: the counter must fire on emptiness, not on type 3."""
        from booksmart.feeds import nats_feed as nf

        nf.reset_empty_mbp_discards()
        tick = self._empty_mbp(3)
        tick[_K_MBP_BID_PRICES] = [3049.9]
        tick[_K_MBP_BID_SIZES] = [4]
        event = NatsFeed._deserialize_tick(tick)
        assert event is not None
        assert event.bids == [(3049.9, 4)]
        assert nf.empty_mbp_discards() == {}

    def test_trade_array(self):
        tick = self._make_array_tick()
        tick[_K_TYPE] = _TICK_TRADE
        tick[_K_SYMBOL] = "GCM6"
        tick[_K_SSBOE] = 1744000000
        tick[_K_USECS] = 500000
        tick[_K_TRADE_PRICE] = 3050.50
        tick[_K_TRADE_SIZE] = 5
        tick[_K_AGGRESSOR] = _AGGRESSOR_BUY

        event = NatsFeed._deserialize_tick(tick)
        assert isinstance(event, TradeEvent)
        assert event.instrument == "GCM6"
        assert event.price == 3050.50
        assert event.volume == 5
        assert event.side == Side.BUY

    def test_bbo_array(self):
        tick = self._make_array_tick()
        tick[_K_TYPE] = _TICK_BBO
        tick[_K_SYMBOL] = "GCM6"
        tick[_K_SSBOE] = 1744000000
        tick[_K_USECS] = 0
        tick[_K_BID_PRICE] = 3049.90
        tick[_K_BID_SIZE] = 12
        tick[_K_ASK_PRICE] = 3050.10
        tick[_K_ASK_SIZE] = 7

        event = NatsFeed._deserialize_tick(tick)
        assert isinstance(event, BBOEvent)
        assert event.bid == 3049.90
        assert event.ask == 3050.10

    def test_mbo_array(self):
        tick = self._make_array_tick()
        tick[_K_TYPE] = _TICK_MBO
        tick[_K_SYMBOL] = "GCM6"
        tick[_K_SSBOE] = 1744000000
        tick[_K_USECS] = 0
        tick[_K_ORDER_ID] = "ORD99"
        tick[_K_MBO_ACTION] = 1
        tick[_K_MBO_SIDE] = 1
        tick[_K_MBO_PRICE] = 3050.0
        tick[_K_MBO_SIZE] = 15

        event = NatsFeed._deserialize_tick(tick)
        assert isinstance(event, OrderBookEvent)
        assert event.order_id == "ORD99"
        assert event.action == "ADD"
        assert event.side == "BUY"

    def test_unknown_type_array_returns_none(self):
        tick = self._make_array_tick()
        tick[_K_TYPE] = 99
        assert NatsFeed._deserialize_tick(tick) is None

    def test_ragged_mbp_arrays_raise_instead_of_truncating(self):
        """A missing size must not decode to a shorter, plausible-looking book.

        The MBP zip is ``strict=True``: unequal parallel arrays mean a malformed
        frame, and truncating to the shorter one would feed a book with a level
        missing into the order-book state — silent corruption with no trace. The
        raise is contained by ``_on_tick_message`` (asserted separately).
        """
        tick = self._make_array_tick()
        tick[_K_TYPE] = _TICK_MBP
        tick[_K_SYMBOL] = "GCM6"
        tick[_K_SSBOE] = 1744000000
        tick[_K_MBP_BID_PRICES] = [3049.9, 3049.8]
        tick[_K_MBP_BID_SIZES] = [4]  # bridge dropped the second size
        tick[_K_MBP_ASK_PRICES] = [3050.1]
        tick[_K_MBP_ASK_SIZES] = [8]
        tick[_K_MBP_UPDATE_TYPE] = 7

        with pytest.raises(ValueError):
            NatsFeed._deserialize_tick(tick)


# ── Message Handler Tests ──────────────────────────────────────────────────────


class TestNatsFeedOnTickMessage:
    """Verify _on_tick_message enqueues events correctly."""

    @pytest.mark.asyncio
    async def test_trade_enqueued(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        msg = FakeMsg(_make_trade_tick())
        await feed._on_tick_message(msg)
        assert feed._event_queue.qsize() == 1
        event = feed._event_queue.get_nowait()
        assert isinstance(event, TradeEvent)

    @pytest.mark.asyncio
    async def test_bbo_enqueued(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        msg = FakeMsg(_make_bbo_tick())
        await feed._on_tick_message(msg)
        assert feed._event_queue.qsize() == 1
        event = feed._event_queue.get_nowait()
        assert isinstance(event, BBOEvent)

    @pytest.mark.asyncio
    async def test_mbo_enqueued(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        msg = FakeMsg(_make_mbo_tick())
        await feed._on_tick_message(msg)
        assert feed._event_queue.qsize() == 1
        event = feed._event_queue.get_nowait()
        assert isinstance(event, OrderBookEvent)

    @pytest.mark.asyncio
    async def test_invalid_msgpack_does_not_crash(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        msg = FakeMsg(b"\x00\x01\x02invalid")
        await feed._on_tick_message(msg)
        assert feed._event_queue.qsize() == 0
        status = feed.get_status()
        assert status["deserialize_errors"] == 1
        assert status["deserialize_drops_by_type"] == {"unknown": 1}

    @pytest.mark.asyncio
    async def test_ragged_mbp_frame_is_counted_not_crashed(self):
        """The strict-zip raise reaches this handler and becomes a counted drop.

        This is what makes ``strict=True`` safe on the live tick path: one
        malformed MBP frame is lost either way, but it is now lost VISIBLY
        (``deserialize_errors`` + the per-type counter, both on ``get_status()``)
        instead of arriving as a book with a level quietly missing.
        """
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        msg = FakeMsg(
            _make_mbp_tick(
                bid_prices=[3049.9, 3049.8],
                bid_sizes=[4],  # bridge dropped the second size
                ask_prices=[3050.1],
                ask_sizes=[8],
            )
        )

        await feed._on_tick_message(msg)

        status = feed.get_status()
        assert feed._event_queue.qsize() == 0
        assert status["deserialize_errors"] == 1
        assert status["deserialize_drops_by_type"] == {"mbp": 1}

    @pytest.mark.asyncio
    async def test_invalid_trade_drop_is_counted_by_type(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        msg = FakeMsg(_make_trade_tick(price=0.0, size=25))

        await feed._on_tick_message(msg)

        status = feed.get_status()
        assert feed._event_queue.qsize() == 0
        assert status["deserialize_drops_by_type"] == {"trade": 1}

    @pytest.mark.asyncio
    async def test_queue_full_drops_message(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        feed._event_queue = asyncio.Queue(maxsize=1)
        # Fill queue
        msg = FakeMsg(_make_trade_tick())
        await feed._on_tick_message(msg)
        assert feed._event_queue.qsize() == 1
        # Second message should be dropped silently
        await feed._on_tick_message(msg)
        assert feed._event_queue.qsize() == 1
        status = feed.get_status()
        assert status["queue_overflow_drops"] == 1
        assert status["queue_overflow_drops_by_type"] == {"trade": 1}
        assert status["dropped_from_queue_by_type"] == {"trade": 1}

    @pytest.mark.asyncio
    async def test_unknown_aggressor_uses_feed_context_from_prior_trade(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))

        first_msg = FakeMsg(_make_trade_tick(price=3050.50, aggressor=1))
        second_msg = FakeMsg(_make_trade_tick(price=3050.50, aggressor=0))

        await feed._on_tick_message(first_msg)
        await feed._on_tick_message(second_msg)

        first_event = feed._event_queue.get_nowait()
        second_event = feed._event_queue.get_nowait()
        assert isinstance(first_event, TradeEvent)
        assert isinstance(second_event, TradeEvent)
        assert first_event.side == Side.BUY
        assert second_event.side == Side.BUY

    @pytest.mark.asyncio
    async def test_unknown_aggressor_uses_feed_context_from_bbo_midpoint(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))

        bbo_msg = FakeMsg(_make_bbo_tick(bid=3050.00, ask=3050.20))
        trade_msg = FakeMsg(_make_trade_tick(price=3050.15, aggressor=0))

        await feed._on_tick_message(bbo_msg)
        await feed._on_tick_message(trade_msg)

        _ = feed._event_queue.get_nowait()  # BBOEvent
        trade_event = feed._event_queue.get_nowait()
        assert isinstance(trade_event, TradeEvent)
        assert trade_event.side == Side.BUY

    @pytest.mark.asyncio
    async def test_trade_events_get_unique_trade_ids(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))

        msg1 = FakeMsg(_make_trade_tick(ssboe=1744000000, usecs=100000))
        msg2 = FakeMsg(_make_trade_tick(ssboe=1744000000, usecs=200000))
        await feed._on_tick_message(msg1)
        await feed._on_tick_message(msg2)

        event1 = feed._event_queue.get_nowait()
        event2 = feed._event_queue.get_nowait()
        assert isinstance(event1, TradeEvent)
        assert isinstance(event2, TradeEvent)
        assert event1.trade_id != ""
        assert event2.trade_id != ""
        assert event1.trade_id != event2.trade_id


# ── Status Message Handler Tests ───────────────────────────────────────────────


class TestNatsFeedOnStatusMessage:
    """Verify _on_status_message parses bridge status."""

    @pytest.mark.asyncio
    async def test_parses_valid_status(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        status = {
            "state": "STREAMING",
            "heartbeat_rtt_ms": 12.5,
            "trade_count": 5000,
            "reconnects": 0,
        }
        msg = FakeMsg(json.dumps(status).encode())
        await feed._on_status_message(msg)
        assert feed._last_status is not None
        assert feed._last_status["state"] == "STREAMING"
        assert feed._last_status["heartbeat_rtt_ms"] == 12.5
        assert feed._last_status_time > 0

    @pytest.mark.asyncio
    async def test_invalid_json_does_not_crash(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        msg = FakeMsg(b"not json at all")
        await feed._on_status_message(msg)
        assert feed._last_status is None

    @pytest.mark.asyncio
    async def test_updates_last_status_time(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        before = time.monotonic()
        msg = FakeMsg(json.dumps({"state": "STREAMING"}).encode())
        await feed._on_status_message(msg)
        after = time.monotonic()
        assert before <= feed._last_status_time <= after


# ── Config Tests ───────────────────────────────────────────────────────────────


class TestNatsFeedConfig:
    def test_defaults(self):
        config = NatsFeedConfig(url="nats://test:4222")
        assert config.url == "nats://test:4222"
        assert config.status_timeout == 30.0
        assert config.warm_up_seconds == 60.0

    def test_instrument_list_parsing(self):
        config = NatsFeedConfig(instruments="GCM6:COMEX, GCQ6:COMEX")
        assert config.instrument_list == ["GCM6:COMEX", "GCQ6:COMEX"]

    def test_instrument_list_empty(self):
        config = NatsFeedConfig(instruments="")
        assert config.instrument_list == []

    def test_instrument_list_single(self):
        config = NatsFeedConfig(instruments="GCM6:COMEX")
        assert config.instrument_list == ["GCM6:COMEX"]


# ── Subscribe / Command Publishing Tests ───────────────────────────────────────


class TestNatsFeedSubscribe:
    """Verify subscribe sends correct JSON commands to rithmic.command."""

    @pytest.mark.asyncio
    async def test_subscribe_publishes_command(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        feed._nc = MagicMock()
        feed._nc.is_connected = True
        feed._nc.subscribe = AsyncMock(return_value=MagicMock())
        feed._nc.publish = AsyncMock()

        await feed.subscribe(["GCM6:COMEX"])

        # Should have 3 NATS subscriptions (trade, bbo, mbp) + 1 command publish.
        # F14 removed mbo; process_mbo_event skips the level view on any feed
        # carrying MBP, so the subject was decoded and discarded.
        assert feed._nc.subscribe.call_count == 3
        feed._nc.publish.assert_called_once()

        # Verify command payload
        call_args = feed._nc.publish.call_args
        subject = call_args[0][0]
        payload = json.loads(call_args[0][1].decode())
        assert subject == "rithmic.command"
        assert payload["action"] == "subscribe"
        assert payload["symbol"] == "GCM6"
        assert payload["exchange"] == "COMEX"
        assert "trade" in payload["data_types"]
        assert "bbo" in payload["data_types"]
        assert "mbp" in payload["data_types"]
        # F14: the Python book is MBP-only, so the bridge is never asked for
        # MBO. The three assertions above are what stops this passing on an
        # empty data_types list.
        assert "mbo" not in payload["data_types"]

    @pytest.mark.asyncio
    async def test_subscribe_idempotent(self):
        """Re-subscribing to same instrument should be no-op."""
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        feed._nc = MagicMock()
        feed._nc.is_connected = True
        feed._nc.subscribe = AsyncMock(return_value=MagicMock())
        feed._nc.publish = AsyncMock()

        await feed.subscribe(["GCM6:COMEX"])
        await feed.subscribe(["GCM6:COMEX"])

        # Only 3 subscriptions + 1 command (not doubled)
        assert feed._nc.subscribe.call_count == 3
        assert feed._nc.publish.call_count == 1

    @pytest.mark.asyncio
    async def test_subscribe_without_exchange_defaults_comex(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        feed._nc = MagicMock()
        feed._nc.is_connected = True
        feed._nc.subscribe = AsyncMock(return_value=MagicMock())
        feed._nc.publish = AsyncMock()

        await feed.subscribe(["GCM6"])

        call_args = feed._nc.publish.call_args
        payload = json.loads(call_args[0][1].decode())
        assert payload["exchange"] == "COMEX"

    @pytest.mark.asyncio
    async def test_subscribe_raises_when_not_connected(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        with pytest.raises(RuntimeError, match="Not connected"):
            await feed.subscribe(["GCM6:COMEX"])


# ── Roll Contract Tests ────────────────────────────────────────────────────────


class TestNatsFeedRollContract:
    @pytest.mark.asyncio
    async def test_roll_publishes_command(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        feed._nc = MagicMock()
        feed._nc.is_connected = True
        feed._nc.publish = AsyncMock()
        feed._nc.subscribe = AsyncMock()

        await feed.roll_contract("GCJ6", "GCM6", "COMEX")

        publish_calls = feed._nc.publish.call_args_list
        roll_call = [c for c in publish_calls if b"roll" in c[0][1]]
        assert len(roll_call) == 1
        payload = json.loads(roll_call[0][0][1].decode())
        assert payload["action"] == "roll"
        assert payload["old_symbol"] == "GCJ6"
        assert payload["new_symbol"] == "GCM6"
        assert payload["exchange"] == "COMEX"

        assert "GCM6:COMEX" in feed._subscribed_instruments
        assert "GCJ6:COMEX" not in feed._subscribed_instruments

    @pytest.mark.asyncio
    async def test_roll_raises_when_disconnected(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        with pytest.raises(RuntimeError, match="Not connected"):
            await feed.roll_contract("GCJ6", "GCM6")


# ── Nats Client Property Tests ────────────────────────────────────────────────


class TestNatsFeedProperties:
    def test_nats_client_property(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        assert feed.nats_client is None
        feed._nc = MagicMock()
        assert feed.nats_client is not None

    def test_last_bridge_status_property(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        assert feed.last_bridge_status is None
        feed._last_status = {"state": "STREAMING"}
        assert feed.last_bridge_status == {"state": "STREAMING"}


# ── Phase C: transport defense-in-depth ────────────────────────────────────────


class TestNatsFeedPendingLimits:
    """subscribe/roll set explicit, finite pending limits on tick subjects."""

    @pytest.mark.asyncio
    async def test_subscribe_sets_pending_limits(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        feed._nc = MagicMock()
        feed._nc.is_connected = True
        feed._nc.subscribe = AsyncMock(return_value=MagicMock())
        feed._nc.publish = AsyncMock()

        await feed.subscribe(["GCM6:COMEX"])

        assert feed._nc.subscribe.call_count == 3
        for call in feed._nc.subscribe.call_args_list:
            assert call.kwargs["pending_msgs_limit"] == _TICK_PENDING_MSGS_LIMIT
            assert call.kwargs["pending_bytes_limit"] == _TICK_PENDING_BYTES_LIMIT

    @pytest.mark.asyncio
    async def test_roll_sets_pending_limits(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        feed._nc = MagicMock()
        feed._nc.is_connected = True
        feed._nc.subscribe = AsyncMock(return_value=MagicMock())
        feed._nc.publish = AsyncMock()

        await feed.roll_contract("GCJ6", "GCM6", "COMEX")

        assert feed._nc.subscribe.call_count == 3
        for call in feed._nc.subscribe.call_args_list:
            assert call.kwargs["pending_msgs_limit"] == _TICK_PENDING_MSGS_LIMIT
            assert call.kwargs["pending_bytes_limit"] == _TICK_PENDING_BYTES_LIMIT

    def test_pending_limits_are_finite_and_generous(self):
        # Generous but bounded: hundreds of thousands of msgs, not unlimited.
        assert 100_000 <= _TICK_PENDING_MSGS_LIMIT < 10_000_000
        assert 16 * 1024 * 1024 <= _TICK_PENDING_BYTES_LIMIT <= 512 * 1024 * 1024


class TestNatsFeedErrorCallback:
    """_on_error distinguishes slow-consumer overflow from generic errors."""

    @pytest.mark.asyncio
    async def test_slow_consumer_logs_distinct_warning_with_subject(self, caplog):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        sub = MagicMock()
        sub.pending_msgs = 500_000
        sub.pending_bytes = 12_345
        err = SlowConsumerError(
            subject="rithmic.trade.GCM6.COMEX", reply="", sid=7, sub=sub
        )

        with caplog.at_level("WARNING"):
            await feed._on_error(err)

        text = caplog.text
        assert "slow consumer" in text.lower()
        assert "rithmic.trade.GCM6.COMEX" in text
        assert "pending_msgs=500000" in text
        # Not logged as a generic NATS error.
        assert "NATS error:" not in text

    @pytest.mark.asyncio
    async def test_generic_error_uses_error_path(self, caplog):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        with caplog.at_level("ERROR"):
            await feed._on_error(RuntimeError("boom"))
        assert "NATS error: boom" in caplog.text
