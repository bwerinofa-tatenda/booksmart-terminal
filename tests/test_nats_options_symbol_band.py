"""Per-symbol option subscriptions for the in-band strikes.

The chain (template 105) drops to trades and open interest, so BBO for the
strikes the analytics actually use is asked for one symbol at a time
(template 100, bits 2). This module pins the state that decides which symbols
those are: the first subscribe, the drift diff either way, the replay after a
bridge restart, and the teardown on a contract roll.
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

_EXPIRY = datetime(2026, 6, 26, tzinfo=timezone.utc)


def _make_feed(*, trade_only: bool = False) -> tuple[NatsOptionsFeed, MagicMock]:
    feed = NatsOptionsFeed(config=RithmicOptionsConfig(), trade_only=trade_only)
    feed._connected = True
    nc = MagicMock()
    nc.is_connected = True
    nc.subscribe = AsyncMock(return_value=MagicMock())
    nc.publish = AsyncMock()
    feed._own_nc = nc
    feed._expiry_by_root["OGM6"] = _EXPIRY
    return feed, nc


def _commands(nc: MagicMock, action: str) -> list[dict]:
    return [
        cmd
        for call in nc.publish.call_args_list
        if call.args and call.args[0] == "rithmic.command"
        for cmd in [json.loads(call.args[1].decode())]
        if cmd.get("action") == action
    ]


async def _subscribe_band(feed, monkeypatch, symbols: list[str]) -> None:
    """Drive _do_subscribe_chain with a fixed in-band result."""

    async def fake_discover(contract, exchange, spot):
        return [{"symbol": s} for s in symbols]

    monkeypatch.setattr(feed, "_discover_listed_options", fake_discover)
    monkeypatch.setattr(
        feed, "_filter_discovered_options", lambda discovered, spot: list(symbols)
    )
    await feed._do_subscribe_chain("GC", 3060.0)


class TestFirstSubscribe:
    async def test_sends_the_whole_band_as_one_command(self, monkeypatch):
        feed, nc = _make_feed()

        await _subscribe_band(feed, monkeypatch, ["OGM6 C3060", "OGM6 C3070"])

        cmd = _commands(nc, "subscribe_options_symbols")
        assert len(cmd) == 1
        assert sorted(cmd[0]["symbols"]) == ["OGM6 C3060", "OGM6 C3070"]
        assert cmd[0]["exchange"] == "COMEX"
        # BBO alone. The chain already carries trades and open interest, so
        # asking for either here would double the trade stream on these strikes.
        assert cmd[0]["update_bits"] == 2

class TestDrift:
    async def test_subscribes_joiners_and_unsubscribes_leavers(self, monkeypatch):
        feed, nc = _make_feed()
        await _subscribe_band(feed, monkeypatch, ["OGM6 C3060", "OGM6 C3070"])
        nc.publish.reset_mock()

        await _subscribe_band(feed, monkeypatch, ["OGM6 C3070", "OGM6 C3080"])

        subscribed = _commands(nc, "subscribe_options_symbols")
        unsubscribed = _commands(nc, "unsubscribe_options_symbols")
        assert len(subscribed) == 1 and subscribed[0]["symbols"] == ["OGM6 C3080"]
        assert len(unsubscribed) == 1 and unsubscribed[0]["symbols"] == ["OGM6 C3060"]

    async def test_an_unchanged_band_sends_nothing(self, monkeypatch):
        """The recalibration loop ticks every 60s; a no-op must stay a no-op."""
        feed, nc = _make_feed()
        await _subscribe_band(feed, monkeypatch, ["OGM6 C3060"])
        nc.publish.reset_mock()

        await _subscribe_band(feed, monkeypatch, ["OGM6 C3060"])

        assert _commands(nc, "subscribe_options_symbols") == []
        assert _commands(nc, "unsubscribe_options_symbols") == []

    async def test_a_leaver_loses_its_cached_quote(self, monkeypatch):
        """Nothing else evicts it.

        _evict_expired_quotes drops a quote at its expiry instant and nowhere
        else, so a strike that leaves the band keeps serving its last BBO into
        greeks and GEX for as long as the contract lives, with the feed
        reporting healthy throughout.
        """
        feed, _ = _make_feed()
        await _subscribe_band(feed, monkeypatch, ["OGM6 C3060", "OGM6 C3070"])
        feed._quotes["OGM6 C3060"] = MagicMock(symbol="OGM6 C3060")
        feed._quotes["OGM6 C3070"] = MagicMock(symbol="OGM6 C3070")

        await _subscribe_band(feed, monkeypatch, ["OGM6 C3070"])

        snapshot = await feed.fetch_chain("GC")
        assert {q.symbol for q in snapshot.quotes} == {"OGM6 C3070"}

    async def test_a_rejoining_symbol_is_asked_for_again(self, monkeypatch):
        feed, nc = _make_feed()
        await _subscribe_band(feed, monkeypatch, ["OGM6 C3060"])
        await _subscribe_band(feed, monkeypatch, ["OGM6 C3070"])
        nc.publish.reset_mock()

        await _subscribe_band(feed, monkeypatch, ["OGM6 C3060"])

        subscribed = _commands(nc, "subscribe_options_symbols")
        assert len(subscribed) == 1 and subscribed[0]["symbols"] == ["OGM6 C3060"]


class TestBridgeRestart:
    async def test_replays_the_symbol_layer_too(self):
        """Both layers or neither.

        The chain replay alone would come back as trades and open interest with
        no BBO on any strike, which every liveness check reads as healthy.
        """
        feed, nc = _make_feed()
        feed._subscribed_symbols = {"OGM6 C3060"}
        feed._bridge_symbol_subs = {"OGM6 C3060", "OGM6 C3070"}

        await feed.resubscribe_after_bridge_restart()

        cmd = _commands(nc, "subscribe_options_symbols")
        assert len(cmd) == 1
        assert sorted(cmd[0]["symbols"]) == ["OGM6 C3060", "OGM6 C3070"]
        assert cmd[0]["update_bits"] == 2

    async def test_sends_no_symbol_command_when_none_are_held(self):
        feed, nc = _make_feed()
        feed._subscribed_symbols = {"OGM6 C3060"}

        await feed.resubscribe_after_bridge_restart()

        assert _commands(nc, "subscribe_options_symbols") == []


class TestContractRoll:
    async def test_drops_the_symbol_subscriptions(self):
        feed, nc = _make_feed()
        feed._subscribed_symbols = {"OGM6 C3060"}
        feed._bridge_symbol_subs = {"OGM6 C3060", "OGM6 C3070"}

        await feed._unsubscribe_active_roots()

        cmd = _commands(nc, "unsubscribe_options_symbols")
        assert len(cmd) == 1
        assert sorted(cmd[0]["symbols"]) == ["OGM6 C3060", "OGM6 C3070"]

    async def test_leaves_nothing_for_a_later_restart_to_replay(self):
        """The teardown has to forget, not only send.

        A registry that survives the roll replays strikes on the expired
        contract at the next bridge restart, and every one of them comes back
        as a rejection nobody reads.
        """
        feed, nc = _make_feed()
        feed._subscribed_symbols = {"OGM6 C3060"}
        feed._bridge_symbol_subs = {"OGM6 C3060", "OGM6 C3070"}
        await feed._unsubscribe_active_roots()
        nc.publish.reset_mock()

        await feed.resubscribe_after_bridge_restart()

        assert _commands(nc, "subscribe_options_symbols") == []


class TestTradeOnlyTap:
    async def test_a_trade_only_tap_asks_for_no_per_symbol_quotes(self, monkeypatch):
        feed, nc = _make_feed(trade_only=True)

        await _subscribe_band(feed, monkeypatch, ["OGM6 C3060", "OGM6 C3070"])

        assert _commands(nc, "subscribe_options_symbols") == [], (
            "a trade-only tap subscribed per-symbol BBO; the ES/NQ UOA taps quoting "
            "every strike is the flood the strike trim was meant to remove"
        )
        assert _commands(nc, "subscribe_options_underlying"), (
            "the chain subscribe (trades and open interest) must still go out"
        )

