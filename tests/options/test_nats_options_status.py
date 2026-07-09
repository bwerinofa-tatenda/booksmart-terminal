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
