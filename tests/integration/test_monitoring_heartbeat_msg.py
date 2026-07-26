"""Integration tests for MonitoringService heartbeat Telegram message.

Verifies that the 5-minute Telegram heartbeat includes bridge state + RTT
when a NatsFeed with bridge data is connected.

The heartbeat is rendered by ``format_monitoring_heartbeat`` (wired 2026-07-26),
so these assert on the parsed table rather than on the old one-line text. What is
verified is unchanged: that ``_send_heartbeat`` maps the snapshot onto the right
metrics, and that the Bridge rows appear only when the feed reports them.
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


def _metric_rows(msg_text: str) -> dict[str, str]:
    """Parse the heartbeat's rendered ``Metric | Value`` table into a dict.

    ``render_table`` pads every column to its widest cell, so the padding in any
    given row depends on which other rows are present in that same message —
    which is why these are parsed rather than substring-matched. Parsing also
    makes the assertions equality (``rows["DB"] == "healthy"``) rather than
    containment, and lets an absent Bridge row be asserted as a missing KEY
    instead of as the absence of a string that could appear elsewhere.
    """
    body = msg_text.split("<pre>", 1)[1].split("</pre>", 1)[0]
    rows: dict[str, str] = {}
    for line in body.splitlines()[2:]:  # skip the header row and the separator
        label, _, value = line.partition("|")
        rows[label.strip()] = value.strip()
    return rows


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
        rows = _metric_rows(bot.broadcast_monitoring.call_args[0][0].text)
        assert rows["Bridge"] == "STREAMING"
        assert rows["Bridge RTT"] == "12ms"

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
        rows = _metric_rows(bot.broadcast_monitoring.call_args[0][0].text)
        assert rows["Feed"] == "connected"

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
        rows = _metric_rows(bot.broadcast_monitoring.call_args[0][0].text)
        assert rows["Feed"] == "disconnected"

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
        rows = _metric_rows(bot.broadcast_monitoring.call_args[0][0].text)
        assert rows["Memory"] == "512 MB"
        assert rows["DB"] == "healthy"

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
        rows = _metric_rows(bot.broadcast_monitoring.call_args[0][0].text)
        assert rows["DB"] == "unreachable"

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
        msg = bot.broadcast_monitoring.call_args[0][0].text
        assert "BOOKSMART ALIVE" in msg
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
        rows = _metric_rows(bot.broadcast_monitoring.call_args[0][0].text)
        assert "Bridge" not in rows
        assert "Bridge RTT" not in rows
        assert rows["Feed"] == "connected"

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
        msg = bot.broadcast_monitoring.call_args[0][0].text
        assert "BOOKSMART ALIVE" in msg
        assert "Bridge" not in _metric_rows(msg)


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
        rows = _metric_rows(bot.broadcast_monitoring.call_args[0][0].text)
        # RTT should be formatted with :.0f (no decimals)
        assert rows["Bridge RTT"] == "123ms"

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
        rows = _metric_rows(bot.broadcast_monitoring.call_args[0][0].text)
        assert rows["Bridge"] == "STREAMING"
