"""Bridge-restart resubscribe tests for NatsOptionsFeed.

After a bridge container restart the bridge's in-memory subscription registry
is empty while the Python-side state (subscribed symbols, NATS subjects,
quotes) is intact, so resubscribe_after_bridge_restart only re-sends the
subscribe_options_underlying commands.
"""

from __future__ import annotations

import importlib.util
import json
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock

import pytest

pytestmark = pytest.mark.skipif(
    not (importlib.util.find_spec("msgpack") and importlib.util.find_spec("nats")),
    reason="nats-py / msgpack not installed",
)

from booksmart.options.feeds.config import RithmicOptionsConfig  # noqa: E402
from booksmart.options.feeds.nats_options_feed import NatsOptionsFeed  # noqa: E402


def _make_feed() -> NatsOptionsFeed:
    feed = NatsOptionsFeed(config=RithmicOptionsConfig())
    feed._connected = True
    return feed


def _attach_nc(feed: NatsOptionsFeed) -> MagicMock:
    nc = MagicMock()
    nc.is_connected = True
    nc.publish = AsyncMock()
    feed._own_nc = nc
    return nc


def _published_commands(nc: MagicMock) -> list[dict]:
    return [json.loads(c.args[1].decode()) for c in nc.publish.call_args_list]


class TestResubscribeAfterBridgeRestart:
    async def test_resends_one_command_per_root(self):
        """Two roots with known expiries yield two commands and return 2."""
        feed = _make_feed()
        nc = _attach_nc(feed)
        feed._subscribed_symbols = {"OGQ6 C2650", "OGQ6 P2650", "G1RM6 C3250"}
        feed._expiry_by_root = {
            "OGQ6": datetime(2026, 7, 28, tzinfo=timezone.utc),
            "G1RM6": datetime(2026, 6, 12, tzinfo=timezone.utc),
        }

        sent = await feed.resubscribe_after_bridge_restart()

        assert sent == 2
        for call in nc.publish.call_args_list:
            assert call.args[0] == "rithmic.command"
        cmds = _published_commands(nc)
        assert all(c["action"] == "subscribe_options_underlying" for c in cmds)
        assert all(c["exchange"] == "COMEX" for c in cmds)
        # Roots are visited in sorted order: G1RM6 then OGQ6. The weekly
        # anchors to the first monthly expiry on/after its own (GCQ6 here).
        assert cmds[0]["underlying"] == "GCQ6"
        assert cmds[0]["expiration_date"] == "20260612"
        assert cmds[1]["underlying"] == "GCQ6"
        assert cmds[1]["expiration_date"] == "20260728"

    async def test_root_without_expiry_is_skipped(self):
        """A root missing from _expiry_by_root is skipped; the rest still send."""
        feed = _make_feed()
        nc = _attach_nc(feed)
        feed._subscribed_symbols = {"OGQ6 C2650", "OGN6 C2600"}
        feed._expiry_by_root = {"OGQ6": datetime(2026, 7, 28, tzinfo=timezone.utc)}

        sent = await feed.resubscribe_after_bridge_restart()

        assert sent == 1
        cmds = _published_commands(nc)
        assert len(cmds) == 1
        assert cmds[0]["underlying"] == "GCQ6"
        assert cmds[0]["expiration_date"] == "20260728"

    async def test_returns_zero_without_subscribed_symbols(self):
        feed = _make_feed()
        nc = _attach_nc(feed)

        sent = await feed.resubscribe_after_bridge_restart()

        assert sent == 0
        nc.publish.assert_not_called()

    async def test_returns_zero_without_nats_connection(self):
        feed = _make_feed()
        feed._subscribed_symbols = {"OGQ6 C2650"}
        feed._expiry_by_root = {"OGQ6": datetime(2026, 7, 28, tzinfo=timezone.utc)}

        assert await feed.resubscribe_after_bridge_restart() == 0

        nc = _attach_nc(feed)
        nc.is_connected = False

        assert await feed.resubscribe_after_bridge_restart() == 0
        nc.publish.assert_not_called()

    async def test_publish_error_is_swallowed(self):
        """A failing publish never propagates; the count sent so far returns."""
        feed = _make_feed()
        nc = _attach_nc(feed)
        nc.publish = AsyncMock(side_effect=[None, RuntimeError("kaboom")])
        feed._subscribed_symbols = {"OGN6 C2600", "OGQ6 C2650"}
        feed._expiry_by_root = {
            "OGN6": datetime(2026, 6, 25, tzinfo=timezone.utc),
            "OGQ6": datetime(2026, 7, 28, tzinfo=timezone.utc),
        }

        sent = await feed.resubscribe_after_bridge_restart()

        assert sent == 1
