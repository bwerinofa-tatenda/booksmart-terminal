from __future__ import annotations

import importlib.util
from unittest.mock import MagicMock

import pytest

pytestmark = pytest.mark.skipif(
    not (importlib.util.find_spec("msgpack") and importlib.util.find_spec("nats")),
    reason="nats-py / msgpack not installed",
)


class TestNatsOptionsStatus:
    def _make_feed(self):
        from booksmart.options.feeds.nats_options_feed import NatsOptionsFeed

        return NatsOptionsFeed()

    def _make_connected_feed(self):
        feed = self._make_feed()
        feed._connected = True
        feed._shared_nc = MagicMock()
        feed._shared_nc.is_connected = True
        return feed

    def test_initial_status_is_disconnected(self):
        feed = self._make_feed()

        assert feed.current_options_status() == (False, "Options feed not connected")

    def test_status_moves_from_discovery_to_first_quote_to_connected(self):
        feed = self._make_connected_feed()
        feed._subscribe_requested_underlying = "GC"

        feed._discovery_in_progress = True
        assert feed.current_options_status() == (False, "Discovering live options instruments")

        feed._discovery_in_progress = False
        feed._last_discovered_count = 32
        feed._last_matched_count = 18
        feed._subscribed_symbols = {"OGJ6C2800"}
        feed._awaiting_first_quote = True
        assert feed.current_options_status() == (False, "Waiting for first live options quote")

        feed._awaiting_first_quote = False
        feed._quotes["OGJ6C2800"] = MagicMock()
        assert feed.current_options_status() == (True, "")

    def test_status_reports_no_listed_options_discovered(self):
        feed = self._make_connected_feed()
        feed._subscribe_requested_underlying = "GC"
        feed._last_discovered_count = 0

        assert feed.current_options_status() == (False, "No listed options discovered")

    def test_status_callback_publishes_distinct_transitions_only(self):
        transitions: list[tuple[bool, str]] = []
        feed = self._make_connected_feed()

        feed.set_status_callback(lambda connected, message: transitions.append((connected, message)))
        feed._publish_status()

        feed._subscribe_requested_underlying = "GC"
        feed._discovery_in_progress = True
        feed._publish_status()

        feed._discovery_in_progress = False
        feed._last_discovered_count = 8
        feed._last_matched_count = 4
        feed._subscribed_symbols = {"OGJ6C2800"}
        feed._awaiting_first_quote = True
        feed._publish_status()

        feed._awaiting_first_quote = False
        feed._quotes["OGJ6C2800"] = MagicMock()
        feed._publish_status()
        feed._publish_status()

        assert transitions == [
            (False, "Options feed connected — chain not subscribed"),
            (False, "Discovering live options instruments"),
            (False, "Waiting for first live options quote"),
            (True, ""),
        ]

    def test_replacing_status_callback_replays_current_status_to_new_callback(self):
        first_callback_events: list[tuple[bool, str]] = []
        second_callback_events: list[tuple[bool, str]] = []
        feed = self._make_connected_feed()

        feed._subscribe_requested_underlying = "GC"
        feed._last_discovered_count = 8
        feed._last_matched_count = 4
        feed._subscribed_symbols = {"OGJ6C2800"}
        feed._awaiting_first_quote = True

        feed.set_status_callback(
            lambda connected, message: first_callback_events.append((connected, message))
        )
        feed.set_status_callback(
            lambda connected, message: second_callback_events.append((connected, message))
        )

        assert first_callback_events == [(False, "Waiting for first live options quote")]
        assert second_callback_events == [(False, "Waiting for first live options quote")]


_SYMBOL = "OGJ6C2800"


class _Msg:
    def __init__(self, data: bytes) -> None:
        self.data = data


def _pack_trade(symbol: str = _SYMBOL):
    """An option trade exactly as the bridge publishes it, integer-keyed."""
    import msgpack

    return msgpack.packb(
        {
            0: 1,  # _K_TYPE, trade
            1: symbol,  # _K_SYMBOL
            2: "COMEX",  # _K_EXCHANGE
            3: 1_787_000_000,  # _K_SSBOE
            4: 0,  # _K_USECS
            5: 12.5,  # _K_TRADE_PRICE
            6: 3,  # _K_TRADE_SIZE
            7: 1,  # _K_AGGRESSOR, buy
            8: 41,  # _K_TRADE_VOLUME
            24: 1_200,  # _K_OPEN_INTEREST
        },
        use_bin_type=True,
    )


def _pack_bbo(symbol: str = _SYMBOL):
    import msgpack

    return msgpack.packb(
        {
            0: 2,  # _K_TYPE, BBO
            1: symbol,
            2: "COMEX",
            3: 1_787_000_000,
            4: 0,
            9: 12.0,  # _K_BID_PRICE
            10: 20,  # _K_BID_SIZE
            11: 13.0,  # _K_ASK_PRICE
            12: 25,  # _K_ASK_SIZE
        },
        use_bin_type=True,
    )


class TestTradeOnlyTapReportsHealthyOnTradesAlone:
    """A tap that gets trades and no quotes must not report itself dark.

    Fix A drops the BBO bit for the ES and NQ trade-only taps, so those feeds
    will see option TRADES and no quotes at all. Today that would strand them:
    ``_on_option_bbo`` is the only path that clears ``_awaiting_first_quote``
    (``nats_options_feed.py:1604-1606``), while ``_on_option_trade`` populates
    ``_quotes`` and ``_last_update`` and leaves the flag standing (``:1687-1688``).
    The health check reads that flag first (``:491``), so the feed would answer
    "Waiting for first live options quote" for as long as it ran, with UOA
    working perfectly off the trades underneath it.

    That is a dark-feed report on a feed that is not dark, which is the same
    failure this task started from, so it is pinned before Fix A goes near it.
    """

    def _make_trade_only_feed(self):
        from booksmart.options.feeds.nats_options_feed import NatsOptionsFeed

        feed = NatsOptionsFeed(trade_only=True)
        feed._connected = True
        feed._shared_nc = MagicMock()
        feed._shared_nc.is_connected = True
        feed._subscribe_requested_underlying = "GC"
        feed._last_discovered_count = 32
        feed._last_matched_count = 18
        feed._subscribed_symbols = {_SYMBOL}
        # Exactly the state _do_subscribe_chain leaves behind at :967-968.
        feed._awaiting_first_quote = True
        return feed

    async def test_a_trade_alone_clears_the_first_quote_gate(self):
        feed = self._make_trade_only_feed()
        assert feed.current_options_status() == (
            False,
            "Waiting for first live options quote",
        )

        await feed._on_option_trade(_Msg(_pack_trade()))

        assert feed._quotes, "the trade must have been accepted into the quote map"
        assert feed.current_options_status() == (True, "")

    async def test_an_unparseable_trade_does_not_clear_it(self):
        """The gate still means something: garbage must not flip it healthy.

        Without this, clearing the flag in the trade path could be done before
        the parse check and nothing would notice.
        """
        feed = self._make_trade_only_feed()

        await feed._on_option_trade(_Msg(_pack_trade("ESU6")))

        assert not feed._quotes
        assert feed.current_options_status() == (
            False,
            "Waiting for first live options quote",
        )

    async def test_the_transition_is_announced_not_just_recorded(self):
        """Clearing the flag silently is not enough.

        ``_publish_status`` is how everything downstream learns the feed came
        up; the flag alone is internal. Dropping the publish from the fix and
        keeping the assignment left every other test in this file green, so
        this is the arm that pins it.
        """
        feed = self._make_trade_only_feed()
        transitions: list[tuple[bool, str]] = []
        feed.set_status_callback(
            lambda connected, message: transitions.append((connected, message))
        )
        assert transitions == [(False, "Waiting for first live options quote")]

        await feed._on_option_trade(_Msg(_pack_trade()))

        assert transitions[-1] == (True, "")

    async def test_the_bbo_path_still_clears_it(self):
        """The control. The quoted tap is the configuration that works today,
        and it has to keep working: this is the arm that would stay green if the
        fix were written into the wrong handler.
        """
        feed = self._make_trade_only_feed()

        await feed._on_option_bbo(_Msg(_pack_bbo()))

        assert feed.current_options_status() == (True, "")
