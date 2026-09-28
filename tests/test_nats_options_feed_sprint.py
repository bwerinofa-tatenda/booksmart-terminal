"""Sprint P5 tests for NatsOptionsFeed: discovery retry + wildcard UOA tap."""

from __future__ import annotations

import asyncio
import importlib.util
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

pytestmark = pytest.mark.skipif(
    not (importlib.util.find_spec("msgpack") and importlib.util.find_spec("nats")),
    reason="nats-py / msgpack not installed",
)

import msgpack  # noqa: E402
from nats.errors import SlowConsumerError  # noqa: E402

from booksmart.options.feeds import nats_options_feed as feed_mod  # noqa: E402
from booksmart.options.feeds.config import RithmicOptionsConfig  # noqa: E402
from booksmart.options.feeds.nats_options_feed import (  # noqa: E402
    _K_IS_SNAPSHOT,
    _K_SYMBOL,
    _K_TRADE_PRICE,
    _K_TRADE_SIZE,
    _OPTIONS_PENDING_BYTES_LIMIT,
    _OPTIONS_PENDING_MSGS_LIMIT,
    NatsOptionsFeed,
)
from booksmart.options.uoa.types import OptionSide, OptionTrade  # noqa: E402


class _FakeMsg:
    """Minimal NATS message stub carrying a msgpack-encoded tick."""

    def __init__(self, tick: dict, subject: str = "") -> None:
        self.data = msgpack.packb(tick, use_bin_type=True)
        self.subject = subject


def _make_feed() -> NatsOptionsFeed:
    feed = NatsOptionsFeed(config=RithmicOptionsConfig())
    feed._connected = True
    return feed


class TestDiscoveryRetryLoop:
    async def test_retry_backoff_then_success_stops_loop(self, monkeypatch):
        """Empty discovery retries on 60s, 120s, 300s and stops once subscribed."""
        feed = _make_feed()

        delays: list[float] = []

        async def fake_sleep(seconds, *args, **kwargs):
            delays.append(seconds)

        monkeypatch.setattr(feed_mod.asyncio, "sleep", fake_sleep)
        feed._market_hours = SimpleNamespace(is_open=lambda: True)

        calls = {"n": 0}

        async def fake_subscribe(underlying, spot):
            calls["n"] += 1
            if calls["n"] < 3:
                # Discovery keeps coming back empty (nothing matched/subscribed).
                feed._last_discovered_count = 0
                feed._subscribed_symbols = set()
            else:
                feed._last_discovered_count = 5
                feed._subscribed_symbols = {"OGM6C3060"}

        monkeypatch.setattr(feed, "_do_subscribe_chain", fake_subscribe)
        # A live, FRESH spot is required before the retry loop subscribes
        # (P9.6 defer); provenance timestamp is always set alongside the price.
        feed._spot_price = 3300.0
        feed._spot_price_ts = datetime.now(timezone.utc)

        await feed._discovery_retry_loop("GC")

        assert delays == [60, 120, 300]
        assert calls["n"] == 3
        assert feed._subscribed_symbols == {"OGM6C3060"}

    async def test_retry_skips_when_market_closed(self, monkeypatch):
        """A retry tick must not run discovery while the GC market is closed."""
        feed = _make_feed()

        delays: list[float] = []

        async def fake_sleep(seconds, *args, **kwargs):
            delays.append(seconds)
            if len(delays) >= 3:
                # Break the otherwise-infinite closed-market loop.
                raise asyncio.CancelledError

        monkeypatch.setattr(feed_mod.asyncio, "sleep", fake_sleep)
        feed._market_hours = SimpleNamespace(is_open=lambda: False)

        calls = {"n": 0}

        async def fake_subscribe(underlying, spot):
            calls["n"] += 1

        monkeypatch.setattr(feed, "_do_subscribe_chain", fake_subscribe)

        await feed._discovery_retry_loop("GC")

        assert calls["n"] == 0
        assert delays == [60, 120, 300]

    async def test_retry_defers_on_stale_spot(self, monkeypatch):
        """A spot that aged past the staleness window must not drive a
        subscription — the retry loop defers exactly as when no spot exists,
        and the stale cached spot is invalidated."""
        feed = _make_feed()

        delays: list[float] = []

        async def fake_sleep(seconds, *args, **kwargs):
            delays.append(seconds)
            if len(delays) >= 3:
                raise asyncio.CancelledError

        monkeypatch.setattr(feed_mod.asyncio, "sleep", fake_sleep)
        feed._market_hours = SimpleNamespace(is_open=lambda: True)

        calls = {"n": 0}

        async def fake_subscribe(underlying, spot):
            calls["n"] += 1

        monkeypatch.setattr(feed, "_do_subscribe_chain", fake_subscribe)
        # A spot arrived but aged past the staleness window before the retry ran.
        feed._spot_price = 3300.0
        feed._spot_price_ts = datetime.now(timezone.utc) - timedelta(
            seconds=feed._config.spot_stale_seconds + 10
        )

        await feed._discovery_retry_loop("GC")

        assert calls["n"] == 0
        assert feed._spot_price is None


class TestWildcardOptionTradeTap:
    async def test_wildcard_dedupes_subscribed_symbol(self):
        """A trade for an already-subscribed symbol is dropped by the wildcard tap."""
        feed = _make_feed()
        feed._subscribed_symbols = {"OGM6C3060"}

        captured: list[OptionTrade] = []

        async def on_trade(trade: OptionTrade) -> None:
            captured.append(trade)

        feed.set_trade_callback(on_trade)

        await feed._on_wildcard_option_trade(
            _FakeMsg(
                {
                    _K_SYMBOL: "OGM6C3060",
                    _K_TRADE_PRICE: 12.5,
                    _K_TRADE_SIZE: 25,
                }
            )
        )

        assert captured == []

    async def test_wildcard_forwards_unsubscribed_weekly_without_caching(self):
        """An unsubscribed weekly print reaches the callback and never caches a quote."""
        feed = _make_feed()
        feed._subscribed_symbols = {"OGM6C3060"}

        captured: list[OptionTrade] = []

        async def on_trade(trade: OptionTrade) -> None:
            captured.append(trade)

        feed.set_trade_callback(on_trade)

        await feed._on_wildcard_option_trade(
            _FakeMsg(
                {
                    _K_SYMBOL: "G1RM6 C3250",
                    _K_TRADE_PRICE: 3.4,
                    _K_TRADE_SIZE: 40,
                }
            )
        )

        assert len(captured) == 1
        trade = captured[0]
        assert trade.symbol == "G1RM6 C3250"
        assert trade.strike == 3250.0
        assert trade.option_type == OptionSide.CALL
        assert trade.size == 40
        assert trade.price == 3.4
        # The unsubscribed strike must not pollute the chain snapshot cache.
        assert feed._quotes == {}

    async def test_wildcard_never_hands_a_snapshot_frame_to_uoa(self):
        feed = _make_feed()
        captured: list[OptionTrade] = []

        async def on_trade(trade: OptionTrade) -> None:
            captured.append(trade)

        feed.set_trade_callback(on_trade)

        await feed._on_wildcard_option_trade(
            _FakeMsg(
                {
                    _K_SYMBOL: "G1RM6 C3250",
                    _K_TRADE_PRICE: 3.4,
                    _K_TRADE_SIZE: 40,
                    _K_IS_SNAPSHOT: True,
                }
            )
        )

        assert captured == []

    async def test_wildcard_unparseable_symbol_is_silent(self):
        """An unparseable symbol on the wildcard tap logs no WARNING and does
        not grow the unsupported-symbol set."""
        feed = _make_feed()

        captured: list[OptionTrade] = []

        async def on_trade(trade: OptionTrade) -> None:
            captured.append(trade)

        feed.set_trade_callback(on_trade)

        # "GCM6" is a futures contract that leaks onto the option-trade wildcard
        # subject; it never parses as an option.
        await feed._on_wildcard_option_trade(
            _FakeMsg(
                {_K_SYMBOL: "GCM6", _K_TRADE_PRICE: 1.0, _K_TRADE_SIZE: 1},
                subject="rithmic.options.trade.GCM6.COMEX",
            )
        )

        assert captured == []
        assert feed._unsupported_symbols_logged == set()
        assert feed._unsupported_cap_hit is False

    async def test_wildcard_subscribed_symbol_skips_unpack(self, monkeypatch):
        """A subscribed-symbol wildcard print is dropped off msg.subject with
        zero msgpack.unpackb calls."""
        feed = _make_feed()
        feed._subscribed_symbols = {"OGM6 C3060"}
        feed._subscribed_tokens = {"OGM6_C3060"}

        unpack_calls = {"n": 0}
        real_unpackb = feed_mod.msgpack.unpackb

        def counting_unpackb(*args, **kwargs):
            unpack_calls["n"] += 1
            return real_unpackb(*args, **kwargs)

        monkeypatch.setattr(feed_mod.msgpack, "unpackb", counting_unpackb)

        captured: list[OptionTrade] = []

        async def on_trade(trade: OptionTrade) -> None:
            captured.append(trade)

        feed.set_trade_callback(on_trade)

        await feed._on_wildcard_option_trade(
            _FakeMsg(
                {_K_SYMBOL: "OGM6 C3060", _K_TRADE_PRICE: 12.5, _K_TRADE_SIZE: 25},
                subject="rithmic.options.trade.OGM6_C3060.COMEX",
            )
        )

        assert captured == []
        assert unpack_calls["n"] == 0


# ── Phase C: transport defense-in-depth ────────────────────────────────────────


class TestOptionsFeedPendingLimits:
    """Options BBO / trade / wildcard subjects get explicit finite pending limits."""

    def test_pending_limits_are_finite_and_generous(self):
        assert 100_000 <= _OPTIONS_PENDING_MSGS_LIMIT < 10_000_000
        assert 16 * 1024 * 1024 <= _OPTIONS_PENDING_BYTES_LIMIT <= 512 * 1024 * 1024

    async def test_do_subscribe_chain_sets_bbo_and_trade_limits(self, monkeypatch):
        """Per-symbol BBO + trade subscriptions carry the options pending limits."""
        from datetime import datetime, timezone

        feed = _make_feed()
        nc = MagicMock()
        nc.is_connected = True
        nc.subscribe = AsyncMock(return_value=MagicMock())
        nc.publish = AsyncMock()
        feed._own_nc = nc

        async def fake_discover(contract, exchange, spot):
            return [{"symbol": "OGM6 C3060"}]

        # Bypass the discovery + filter internals; we only exercise subscribe.
        monkeypatch.setattr(feed, "_discover_listed_options", fake_discover)
        monkeypatch.setattr(
            feed, "_filter_discovered_options", lambda discovered, spot: ["OGM6 C3060"]
        )
        feed._expiry_by_root["OGM6"] = datetime(2026, 6, 26, tzinfo=timezone.utc)

        await feed._do_subscribe_chain("GC", 3060.0)

        bbo_calls = [
            c for c in nc.subscribe.call_args_list
            if c.args and c.args[0].startswith("rithmic.options.bbo.")
        ]
        trade_calls = [
            c for c in nc.subscribe.call_args_list
            if c.args and c.args[0].startswith("rithmic.options.trade.")
        ]
        assert bbo_calls and trade_calls
        for call in bbo_calls + trade_calls:
            assert call.kwargs["pending_msgs_limit"] == _OPTIONS_PENDING_MSGS_LIMIT
            assert call.kwargs["pending_bytes_limit"] == _OPTIONS_PENDING_BYTES_LIMIT

    async def test_wildcard_subscription_sets_limits(self, monkeypatch):
        """The wildcard rithmic.options.trade.> subscription carries the limits."""
        feed = _make_feed()
        nc = MagicMock()
        nc.is_connected = True
        nc.subscribe = AsyncMock(return_value=MagicMock())
        nc.publish = AsyncMock()
        feed._own_nc = nc

        # Pre-seed a fresh spot so the 15s poll short-circuits; stub the heavy
        # chain work and the background loops so only the wildcard subscribe path
        # runs. Provenance timestamp is always set alongside the price.
        feed._spot_price = 3060.0
        feed._spot_price_ts = datetime.now(timezone.utc)

        async def noop_subscribe_chain(underlying, spot):
            return None

        async def noop_spot(underlying):
            return None

        async def noop_loop(underlying):
            return None

        monkeypatch.setattr(feed, "_do_subscribe_chain", noop_subscribe_chain)
        monkeypatch.setattr(feed, "_subscribe_spot", noop_spot)
        monkeypatch.setattr(feed, "_spot_recalibration_loop", noop_loop)
        monkeypatch.setattr(feed, "_discovery_retry_loop", noop_loop)
        # Pretend a chain is already subscribed so no discovery-retry task spawns.
        feed._subscribed_symbols = {"OGM6 C3060"}
        feed._last_discovered_count = 1

        await feed.subscribe_chain("GC")

        wildcard_calls = [
            c for c in nc.subscribe.call_args_list
            if c.args and c.args[0] == "rithmic.options.trade.*.COMEX"
        ]
        assert len(wildcard_calls) == 1
        call = wildcard_calls[0]
        assert call.kwargs["pending_msgs_limit"] == _OPTIONS_PENDING_MSGS_LIMIT
        assert call.kwargs["pending_bytes_limit"] == _OPTIONS_PENDING_BYTES_LIMIT

        # Cancel any background task the path may have created.
        for task in (feed._spot_recalibration_task, feed._discovery_retry_task):
            if task is not None:
                task.cancel()


class TestOptionsFeedConnectionCallbacks:
    """The options feed wires disconnect/reconnect/error callbacks on its own
    connection (it previously had none) and identifies slow consumers."""

    async def test_own_connection_passes_callbacks(self, monkeypatch):
        feed = NatsOptionsFeed(config=RithmicOptionsConfig())

        captured = {}

        async def fake_connect(url, **kwargs):
            captured.update(kwargs)
            client = MagicMock()
            client.is_connected = True
            return client

        monkeypatch.setattr(feed_mod.nats, "connect", fake_connect)

        await feed.connect()

        assert captured.get("disconnected_cb") == feed._on_disconnected
        assert captured.get("reconnected_cb") == feed._on_reconnected
        assert captured.get("error_cb") == feed._on_error

        # Stop the status loop the connect path started.
        feed._connected = False
        if feed._status_task is not None:
            feed._status_task.cancel()

    async def test_slow_consumer_logs_distinct_warning(self, caplog):
        feed = _make_feed()
        sub = MagicMock()
        sub.pending_msgs = 400_000
        sub.pending_bytes = 99_000
        err = SlowConsumerError(
            subject="rithmic.options.bbo.OGM6_C3060.COMEX", reply="", sid=11, sub=sub
        )

        with caplog.at_level("WARNING"):
            await feed._on_error(err)

        text = caplog.text
        assert "slow consumer" in text.lower()
        assert "rithmic.options.bbo.OGM6_C3060.COMEX" in text
        assert "pending_msgs=400000" in text

    async def test_generic_error_logs_warning(self, caplog):
        feed = _make_feed()
        with caplog.at_level("WARNING"):
            await feed._on_error(RuntimeError("kaboom"))
        assert "NatsOptionsFeed NATS error: kaboom" in caplog.text


class TestTradeOnlyTapDropsTheQuoteBit:
    """A tap that reads prints must not ask the bridge for quotes.

    Template 105 subscribes a whole chain per underlying and expiration, so the
    update bits are the only lever that changes the traffic; the strike band is
    a Python-side filter downstream of the bottleneck and moves nothing.
    Measured 2026-08-21 over 90s on the live stream: 745,552 option BBO messages
    against 74 option trades.

    2049 is LAST_TRADE | OPEN_INTEREST. Open interest is kept on purpose -
    session_volume / open_interest is the core UOA ratio - and the exchange
    aggressor rides on the trade itself, so side classification is untouched.
    """

    @staticmethod
    def _subscribe_commands(nc) -> list[dict]:
        import json

        return [
            cmd
            for call in nc.publish.call_args_list
            if call.args and call.args[0] == "rithmic.command"
            for cmd in [json.loads(call.args[1].decode())]
            if cmd.get("action") == "subscribe_options_underlying"
        ]

    async def _chain_commands(self, monkeypatch, *, trade_only: bool) -> list[dict]:
        feed = NatsOptionsFeed(config=RithmicOptionsConfig(), trade_only=trade_only)
        feed._connected = True
        nc = MagicMock()
        nc.is_connected = True
        nc.subscribe = AsyncMock(return_value=MagicMock())
        nc.publish = AsyncMock()
        feed._own_nc = nc

        async def fake_discover(contract, exchange, spot):
            return [{"symbol": "OGM6 C3060"}]

        monkeypatch.setattr(feed, "_discover_listed_options", fake_discover)
        monkeypatch.setattr(
            feed, "_filter_discovered_options", lambda discovered, spot: ["OGM6 C3060"]
        )
        feed._expiry_by_root["OGM6"] = datetime(2026, 6, 26, tzinfo=timezone.utc)

        await feed._do_subscribe_chain("GC", 3060.0)
        return self._subscribe_commands(nc)

    async def test_a_trade_only_tap_asks_for_trades_and_open_interest(self, monkeypatch):
        commands = await self._chain_commands(monkeypatch, trade_only=True)

        assert commands, "the chain must have published a subscribe"
        for cmd in commands:
            assert cmd["update_bits"] == 2049

    async def test_a_quoted_feed_drops_chain_bbo_as_well(self, monkeypatch):
        """The arm that inverts with the strike trim.

        This used to assert that a quoted feed sends NO update_bits, so an
        older bridge resolved the full default and a rollback was a Python
        redeploy. GC's analytics feed still needs quotes for greeks and GEX,
        but it now gets them per strike over template 100 for the in-band band
        only, rather than for every strike on the chain. Rollback moved to
        deploy ordering with it: the bridge ships first and Python second.
        """
        commands = await self._chain_commands(monkeypatch, trade_only=False)

        assert commands, "the chain must have published a subscribe"
        for cmd in commands:
            assert cmd["update_bits"] == 2049

    async def test_the_bridge_restart_resubscribe_carries_the_same_bits(self):
        """The second publisher has to agree with the first.

        A restarted bridge loses its subscription registry and rebuilds it from
        these commands, so bits carried only on the initial subscribe would come
        back as full quote traffic at the next bridge restart - the moment
        nobody is watching for it, because the feed looks like it recovered.
        """
        feed = NatsOptionsFeed(config=RithmicOptionsConfig(), trade_only=True)
        feed._connected = True
        nc = MagicMock()
        nc.is_connected = True
        nc.publish = AsyncMock()
        feed._own_nc = nc
        feed._subscribed_symbols = {"OGM6 C3060"}
        feed._expiry_by_root["OGM6"] = datetime(2026, 6, 26, tzinfo=timezone.utc)

        sent = await feed.resubscribe_after_bridge_restart()

        assert sent == 1
        commands = self._subscribe_commands(nc)
        assert commands
        for cmd in commands:
            assert cmd["update_bits"] == 2049
