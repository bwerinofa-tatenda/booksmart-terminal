"""The feed queue keeps room that quotes can't use.

Past 50,000 queued events one quote in 16 enters; trades and book updates have
the queue's whole bound of 200,000. These drive the real feed with its real limits, read events from
the consumer's stream, and read counts from `get_status`.
"""

from __future__ import annotations

from contextlib import aclosing
from datetime import datetime, timezone

import pytest

try:
    import msgpack  # noqa: F401
    import nats  # noqa: F401

    from booksmart.core.types import BBOEvent, OrderBookSnapshot, Side, TradeEvent
    from booksmart.feeds.idle_ticks import stream_with_idle_ticks
    from booksmart.feeds.nats_feed import NatsFeed, NatsFeedConfig
    from booksmart.feeds.rithmic.order_book import OrderBook

    HAS_NATS = True
except ImportError:
    HAS_NATS = False

pytestmark = pytest.mark.skipif(not HAS_NATS, reason="nats-py / msgpack not installed")

_TS = datetime(2026, 10, 5, 19, 59, 59, tzinfo=timezone.utc)
_QUOTE_LIMIT = 50_000
_BOUND = 200_000
# Arrivals at a full queue in the ES cash close of 2026-10-05.
_CLOSE_BOOK_UPDATES = 61_972
_CLOSE_TRADES = 15_150


def _trade(number: int) -> TradeEvent:
    return TradeEvent(
        instrument="ESZ6",
        exchange_timestamp=_TS,
        price=6000.0,
        volume=1,
        side=Side.BUY,
        trade_id=f"ESZ6:1:{number}",
    )


def _quote() -> BBOEvent:
    return BBOEvent(
        instrument="ESZ6", timestamp=_TS, bid=5999.75, bid_size=4, ask=6000.0, ask_size=5
    )


def _book_update() -> OrderBookSnapshot:
    return OrderBookSnapshot(
        instrument="ESZ6", timestamp=_TS, bids=[(5999.75, 4)], asks=[], update_type=4
    )


def _feed(book: OrderBook | None = None) -> NatsFeed:
    feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"), order_book=book)
    feed._connected = True
    return feed


def _queue_quotes(feed: NatsFeed, count: int) -> None:
    for _ in range(count):
        feed._enqueue_event(_quote())


async def test_a_queue_at_the_quote_limit_still_takes_trades_and_book_updates() -> None:
    book = OrderBook()
    book.replace_mbp_levels([(5999.75, 4)], [(6000.0, 5)], update_type=3)
    feed = _feed(book)
    first_trade = _trade(0)
    feed._enqueue_event(first_trade)
    _queue_quotes(feed, _QUOTE_LIMIT - 1)

    for _ in range(1000):
        feed._enqueue_event(_book_update())
    feed._enqueue_event(_trade(1))

    evicted = feed.get_status()["dropped_from_queue_by_type"]
    assert evicted == {}, (
        f"with {_QUOTE_LIMIT} events queued, 1,000 book updates and a trade arrived and "
        f"the queue evicted {evicted} to take them; it must hold them in its reserve"
    )
    assert book.is_seeded() is True, "the book lost its seed with no book update evicted"
    async with aclosing(stream_with_idle_ticks(feed)) as stream:
        head = await anext(stream)
    assert head is first_trade, (
        "the trade queued before the surge must be the first event the consumer gets; "
        f"it got {type(head).__name__} {getattr(head, 'trade_id', '')}"
    )


def test_quotes_are_shed_while_the_reserve_is_in_use() -> None:
    feed = _feed()
    _queue_quotes(feed, _QUOTE_LIMIT)

    feed._enqueue_event(_quote())
    for number in range(10):
        feed._enqueue_event(_trade(number))
    feed._enqueue_event(_quote())

    status = feed.get_status()
    seen = (status["event_queue_depth"], status["queue_overflow_drops_by_type"])
    assert seen == (_QUOTE_LIMIT + 10, {"bbo": 2}), (
        f"{_QUOTE_LIMIT} quotes were queued, then a quote, 10 trades and a quote arrived; "
        f"the queue must hold {_QUOTE_LIMIT + 10} and count 2 shed quotes and nothing else, "
        f"and it holds {seen[0]} and counts {seen[1]}"
    )


def test_one_quote_in_16_still_enters_past_the_quote_limit() -> None:
    feed = _feed()
    _queue_quotes(feed, _QUOTE_LIMIT)

    _queue_quotes(feed, 160)

    status = feed.get_status()
    seen = (status["event_queue_depth"], status["queue_overflow_drops_by_type"])
    assert seen == (_QUOTE_LIMIT + 10, {"bbo": 150}), (
        f"160 quotes arrived at a queue holding {_QUOTE_LIMIT}; 10 must enter, so the "
        "consumer doesn't work through a backlog against a frozen quote, and 150 must be "
        f"shed; the queue holds {seen[0]} and counts {seen[1]}"
    )


def test_at_the_bound_a_trade_evicts_the_head_and_a_quote_is_shed() -> None:
    feed = _feed()
    _queue_quotes(feed, _QUOTE_LIMIT)
    for _ in range(_BOUND - _QUOTE_LIMIT):
        feed._enqueue_event(_book_update())

    feed._enqueue_event(_trade(0))
    _queue_quotes(feed, 32)

    status = feed.get_status()
    seen = (
        status["event_queue_depth"],
        status["dropped_from_queue_by_type"],
        status["queue_overflow_drops_by_type"],
    )
    assert seen == (_BOUND, {"bbo": 1}, {"trade": 1, "bbo": 32}), (
        f"a trade and 32 quotes arrived at a queue holding its bound of {_BOUND}; the trade "
        "must evict the one event at the head and every quote must be shed; the queue holds "
        f"{seen[0]}, evicted {seen[1]} and counts {seen[2]} arrivals past their limit"
    )


def test_the_reserve_holds_the_es_close_of_2026_10_05() -> None:
    feed = _feed()
    _queue_quotes(feed, _QUOTE_LIMIT)

    for _ in range(_CLOSE_BOOK_UPDATES):
        feed._enqueue_event(_book_update())
    for number in range(_CLOSE_TRADES):
        feed._enqueue_event(_trade(number))

    status = feed.get_status()
    seen = (status["event_queue_depth"], status["dropped_from_queue_by_type"])
    arrived = _CLOSE_BOOK_UPDATES + _CLOSE_TRADES
    assert seen == (_QUOTE_LIMIT + arrived, {}), (
        f"{arrived} trades and book updates arrived at a queue holding {_QUOTE_LIMIT}, as at "
        f"the ES close of 2026-10-05; the queue must hold all of them and evict nothing, "
        f"and it holds {seen[0]} and evicted {seen[1]}"
    )
