"""`NatsFeed.latest_bbo_mid` — the own-futures basis leg consumed by
`CboeOptionsFeed.set_futures_price_source` (main.py wires them at boot)."""

from datetime import datetime, timezone

from booksmart.core.types import BBOEvent
from booksmart.feeds.nats_feed import NatsFeed

_TS = datetime(2026, 3, 18, 19, 49, tzinfo=timezone.utc)


def _bbo(bid: float, ask: float) -> BBOEvent:
    return BBOEvent(
        instrument="ESU6",
        timestamp=_TS,
        bid=bid,
        bid_size=1,
        ask=ask,
        ask_size=1,
    )


def test_none_before_first_two_sided_quote():
    feed = NatsFeed()
    assert feed.latest_bbo_mid() is None


def test_mid_and_timestamp_after_bbo():
    feed = NatsFeed()
    event = _bbo(5009.5, 5010.5)
    # Mirror the _on_tick_message BBO branch (bid/ask guarded > 0, ts always).
    feed._last_bbo_bid = event.bid
    feed._last_bbo_ask = event.ask
    feed._last_bbo_at = event.timestamp
    assert feed.latest_bbo_mid() == (5010.0, _TS)


def test_one_sided_book_stays_none():
    feed = NatsFeed()
    feed._last_bbo_bid = 5009.5
    feed._last_bbo_at = _TS
    assert feed.latest_bbo_mid() is None
