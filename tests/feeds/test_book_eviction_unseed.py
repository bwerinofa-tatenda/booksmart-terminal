"""An evicted book update leaves the book unseeded.

`NatsFeed._enqueue_event` evicts the queue head to admit a non-quote event, and
an evicted MBP message is a level change the book never sees. These drive the
real feed and a real book, and read the book through its public seed API.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

try:
    import msgpack  # noqa: F401
    import nats  # noqa: F401

    from booksmart.core.types import BBOEvent, OrderBookSnapshot, Side, TradeEvent
    from booksmart.feeds.nats_feed import NatsFeed, NatsFeedConfig
    from booksmart.feeds.rithmic import order_book as order_book_module
    from booksmart.feeds.rithmic.order_book import OrderBook, SeedState

    HAS_NATS = True
except ImportError:
    HAS_NATS = False

pytestmark = pytest.mark.skipif(not HAS_NATS, reason="nats-py / msgpack not installed")

_TS = datetime(2026, 9, 29, 14, 30, tzinfo=timezone.utc)


def _trade():
    return TradeEvent(
        instrument="NQZ6",
        exchange_timestamp=_TS,
        price=21000.0,
        volume=3,
        side=Side.BUY,
        trade_id="NQZ6:1:21000.0",
    )


def _bbo():
    return BBOEvent(
        instrument="NQZ6", timestamp=_TS, bid=20999.75, bid_size=4, ask=21000.0, ask_size=5
    )


def _mbp(update_type: int):
    return OrderBookSnapshot(
        instrument="NQZ6",
        timestamp=_TS,
        bids=[(20999.75, 4)],
        asks=[(21000.0, 5)],
        update_type=update_type,
    )


def _seeded_book() -> OrderBook:
    book = OrderBook()
    book.replace_mbp_levels([(20999.75, 4)], [(21000.0, 5)], update_type=3)
    return book


def _full_feed(book: OrderBook, head) -> NatsFeed:
    feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"), order_book=book)
    feed._event_queue = asyncio.Queue(maxsize=1)
    feed._event_queue.put_nowait(head)
    return feed


def test_an_evicted_book_delta_unseeds_the_book() -> None:
    book = _seeded_book()
    feed = _full_feed(book, _mbp(4))

    feed._enqueue_event(_trade())

    assert book.is_seeded() is False, "an MBP delta was evicted and the book still reads seeded"


def test_an_evicted_book_image_unseeds_the_book() -> None:
    book = _seeded_book()
    feed = _full_feed(book, _mbp(3))

    feed._enqueue_event(_trade())

    assert book.is_seeded() is False, "an MBP image was evicted and the book still reads seeded"


def test_an_evicted_trade_leaves_the_book_seeded() -> None:
    book = _seeded_book()
    feed = _full_feed(book, _trade())

    feed._enqueue_event(_mbp(4))

    assert book.is_seeded() is True, "a trade was evicted and the book lost its seed"


def test_an_evicted_quote_leaves_the_book_seeded() -> None:
    book = _seeded_book()
    feed = _full_feed(book, _bbo())

    feed._enqueue_event(_mbp(4))

    assert book.is_seeded() is True, "a quote was evicted and the book lost its seed"


def test_a_second_eviction_does_not_restart_the_seed_clock(monkeypatch) -> None:
    """The clock runs from the first loss; a restamp per eviction keeps it blank."""
    now = [0.0]
    monkeypatch.setattr(order_book_module, "time", SimpleNamespace(monotonic=lambda: now[0]))
    book = _seeded_book()
    feed = _full_feed(book, _mbp(4))

    now[0] = 100.0
    feed._enqueue_event(_mbp(5))
    now[0] = 125.0
    feed._enqueue_event(_mbp(6))

    assert book.is_seeded() is False, "two MBP evictions and the book still reads seeded"
    state = book.seed_state(now_mono=131.0)
    assert state is SeedState.UNCONFIRMED, (
        f"31 s after the first eviction the book reads {state}; the second eviction "
        "restarted the 30 s clock"
    )
