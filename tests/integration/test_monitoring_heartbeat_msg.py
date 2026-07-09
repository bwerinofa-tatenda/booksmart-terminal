"""Integration tests for MonitoringService heartbeat Telegram message.

Verifies that the 5-minute Telegram heartbeat includes bridge state + RTT
when a NatsFeed with bridge data is connected.
"""

from __future__ import annotations

from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock

import pytest

from booksmart.monitoring.registry import MetricsRegistry
from booksmart.monitoring.service import MonitoringService


def _make_service(*, feed=None):
    bot = AsyncMock()
    bot.broadcast_monitoring = AsyncMock()
    registry = MetricsRegistry()
    svc = MonitoringService(bot=bot, registry=registry, feed=feed)
    return svc, bot, registry


def _make_bridge_feed(*, bridge_state="STREAMING", rtt_ms=12.0, connected=True):
    feed = MagicMock()
    type(feed).__name__ = "NatsFeed"
    feed.is_connected = MagicMock(return_value=connected)
    feed.get_status = MagicMock(
        return_value={
            "nats_connected": connected,
            "connected": connected,
            "bridge.state": bridge_state,
            "bridge.heartbeat_rtt_ms": rtt_ms,
            "bridge.reconnects": 0,
            "bridge.trade_count": 5000,
            "bridge.mbo_count": 25000,
            "warming_up": False,
        }
    )
    return feed


class TestHeartbeatMessageWithBridge:
    """Verify Telegram heartbeat includes bridge state and RTT."""

    @pytest.mark.asyncio
    async def test_heartbeat_includes_bridge_state(self):
        feed = _make_bridge_feed(bridge_state="STREAMING", rtt_ms=12.0)
        svc, bot, _ = _make_service(feed=feed)

        now = datetime.now(timezone.utc)
        snapshot = {
            "feed.connected": 1.0,
            "process.memory_mb": 450.0,
            "db.healthy": 1.0,
            "bridge.connected": 1.0,
            "bridge.heartbeat_rtt_ms": 12.0,
        }

        await svc._send_heartbeat(now, snapshot)

        bot.broadcast_monitoring.assert_called_once()
        msg = bot.broadcast_monitoring.call_args[0][0]
        assert "Bridge: STREAMING" in msg
        assert "HB RTT: 12ms" in msg

    @pytest.mark.asyncio
    async def test_heartbeat_includes_feed_connected(self):
        feed = _make_bridge_feed()
        svc, bot, _ = _make_service(feed=feed)

        now = datetime.now(timezone.utc)
        snapshot = {
            "feed.connected": 1.0,
            "process.memory_mb": 300.0,
            "db.healthy": 1.0,
            "bridge.connected": 1.0,
            "bridge.heartbeat_rtt_ms": 8.0,
        }

        await svc._send_heartbeat(now, snapshot)
        msg = bot.broadcast_monitoring.call_args[0][0]
        assert "Feed: connected" in msg

    @pytest.mark.asyncio
    async def test_heartbeat_shows_disconnected_feed(self):
        feed = _make_bridge_feed(connected=False)
        svc, bot, _ = _make_service(feed=feed)

        now = datetime.now(timezone.utc)
        snapshot = {
            "feed.connected": 0.0,
            "process.memory_mb": 300.0,
            "db.healthy": 1.0,
            "bridge.connected": 0.0,
            "bridge.heartbeat_rtt_ms": 0.0,
        }

        await svc._send_heartbeat(now, snapshot)
        msg = bot.broadcast_monitoring.call_args[0][0]
        assert "Feed: disconnected" in msg

    @pytest.mark.asyncio
    async def test_heartbeat_includes_memory_and_db(self):
        feed = _make_bridge_feed()
        svc, bot, _ = _make_service(feed=feed)

        now = datetime.now(timezone.utc)
        snapshot = {
            "feed.connected": 1.0,
            "process.memory_mb": 512.0,
            "db.healthy": 1.0,
            "bridge.connected": 1.0,
            "bridge.heartbeat_rtt_ms": 10.0,
        }

        await svc._send_heartbeat(now, snapshot)
        msg = bot.broadcast_monitoring.call_args[0][0]
        assert "Memory: 512 MB" in msg
        assert "DB: healthy" in msg

    @pytest.mark.asyncio
    async def test_heartbeat_shows_db_unreachable(self):
        feed = _make_bridge_feed()
        svc, bot, _ = _make_service(feed=feed)

        now = datetime.now(timezone.utc)
        snapshot = {
            "feed.connected": 1.0,
            "process.memory_mb": 300.0,
            "db.healthy": 0.0,
            "bridge.connected": 1.0,
            "bridge.heartbeat_rtt_ms": 10.0,
        }

        await svc._send_heartbeat(now, snapshot)
        msg = bot.broadcast_monitoring.call_args[0][0]
        assert "DB: unreachable" in msg

    @pytest.mark.asyncio
    async def test_heartbeat_includes_cat_time(self):
        feed = _make_bridge_feed()
        svc, bot, _ = _make_service(feed=feed)

        now = datetime.now(timezone.utc)
        snapshot = {
            "feed.connected": 1.0,
            "process.memory_mb": 300.0,
            "db.healthy": 1.0,
            "bridge.connected": 1.0,
            "bridge.heartbeat_rtt_ms": 10.0,
        }

        await svc._send_heartbeat(now, snapshot)
        msg = bot.broadcast_monitoring.call_args[0][0]
        assert "BookSmart alive" in msg
        assert "CAT" in msg


class TestHeartbeatMessageWithoutBridge:
    """Verify heartbeat works normally without bridge data."""

    @pytest.mark.asyncio
    async def test_heartbeat_no_bridge_line_without_bridge_metrics(self):
        feed = MagicMock()
        type(feed).__name__ = "SyntheticFeed"
        feed.is_connected = MagicMock(return_value=True)
        feed.get_status = MagicMock(return_value={"connected": True})

        svc, bot, _ = _make_service(feed=feed)
        now = datetime.now(timezone.utc)
        snapshot = {
            "feed.connected": 1.0,
            "process.memory_mb": 300.0,
            "db.healthy": 1.0,
        }

        await svc._send_heartbeat(now, snapshot)
        msg = bot.broadcast_monitoring.call_args[0][0]
        assert "Bridge:" not in msg
        assert "HB RTT:" not in msg
        assert "Feed: connected" in msg

    @pytest.mark.asyncio
    async def test_heartbeat_no_feed(self):
        svc, bot, _ = _make_service(feed=None)
        now = datetime.now(timezone.utc)
        snapshot = {
            "feed.connected": 1.0,
            "process.memory_mb": 300.0,
            "db.healthy": 1.0,
        }

        await svc._send_heartbeat(now, snapshot)
        msg = bot.broadcast_monitoring.call_args[0][0]
        assert "BookSmart alive" in msg
        assert "Bridge:" not in msg


class TestHeartbeatWithHighRtt:
    """Verify heartbeat message formats RTT correctly."""

    @pytest.mark.asyncio
    async def test_rtt_formatted_as_integer(self):
        feed = _make_bridge_feed(rtt_ms=123.456)
        svc, bot, _ = _make_service(feed=feed)

        now = datetime.now(timezone.utc)
        snapshot = {
            "feed.connected": 1.0,
            "process.memory_mb": 300.0,
            "db.healthy": 1.0,
            "bridge.connected": 1.0,
            "bridge.heartbeat_rtt_ms": 123.456,
        }

        await svc._send_heartbeat(now, snapshot)
        msg = bot.broadcast_monitoring.call_args[0][0]
        # RTT should be formatted with :.0f (no decimals)
        assert "HB RTT: 123ms" in msg

    @pytest.mark.asyncio
    async def test_bridge_state_uppercased(self):
        feed = _make_bridge_feed(bridge_state="streaming")
        svc, bot, _ = _make_service(feed=feed)

        now = datetime.now(timezone.utc)
        snapshot = {
            "feed.connected": 1.0,
            "process.memory_mb": 300.0,
            "db.healthy": 1.0,
            "bridge.connected": 1.0,
            "bridge.heartbeat_rtt_ms": 10.0,
        }

        await svc._send_heartbeat(now, snapshot)
        msg = bot.broadcast_monitoring.call_args[0][0]
        assert "Bridge: STREAMING" in msg
