"""Integration tests for MonitoringService bridge metric collection.

Verifies that bridge.* gauges are registered in MetricsRegistry when
the feed exposes get_status() with bridge data (NatsFeed).
"""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from booksmart.monitoring.registry import MetricsRegistry
from booksmart.monitoring.service import MonitoringService


def _make_bridge_feed(
    *,
    connected=True,
    bridge_state="STREAMING",
    rtt_ms=12.0,
    reconnects=0,
    trade_count=5000,
    mbo_count=25000,
):
    """Create a mock NatsFeed that returns bridge status data."""
    feed = MagicMock()
    type(feed).__name__ = "NatsFeed"
    feed.is_connected = MagicMock(return_value=connected)
    feed.get_status = MagicMock(
        return_value={
            "nats_connected": connected,
            "connected": connected,
            "bridge.state": bridge_state,
            "bridge.heartbeat_rtt_ms": rtt_ms,
            "bridge.reconnects": reconnects,
            "bridge.trade_count": trade_count,
            "bridge.mbo_count": mbo_count,
            "warming_up": False,
        }
    )
    return feed


def _make_service(*, feed=None):
    bot = AsyncMock()
    bot.broadcast_monitoring = AsyncMock()
    registry = MetricsRegistry()
    svc = MonitoringService(bot=bot, registry=registry, feed=feed)
    return svc, bot, registry


class TestMonitoringBridgeGauges:
    """Verify bridge.* gauges are registered in MetricsRegistry."""

    @pytest.mark.asyncio
    async def test_bridge_connected_gauge_set(self):
        feed = _make_bridge_feed(connected=True)
        svc, _, registry = _make_service(feed=feed)

        await svc._collect_feed_metric()
        points = registry.flush()

        bridge_connected = [
            p for p in points if p.component == "bridge" and p.metric_name == "connected"
        ]
        assert len(bridge_connected) == 1
        assert bridge_connected[0].value == 1.0

    @pytest.mark.asyncio
    async def test_bridge_connected_zero_when_disconnected(self):
        feed = _make_bridge_feed(connected=False)
        svc, _, registry = _make_service(feed=feed)

        await svc._collect_feed_metric()
        points = registry.flush()

        bridge_connected = [
            p for p in points if p.component == "bridge" and p.metric_name == "connected"
        ]
        assert len(bridge_connected) == 1
        assert bridge_connected[0].value == 0.0

    @pytest.mark.asyncio
    async def test_bridge_heartbeat_rtt_gauge(self):
        feed = _make_bridge_feed(rtt_ms=15.3)
        svc, _, registry = _make_service(feed=feed)

        await svc._collect_feed_metric()
        points = registry.flush()

        rtt_points = [
            p for p in points if p.component == "bridge" and p.metric_name == "heartbeat_rtt_ms"
        ]
        assert len(rtt_points) == 1
        assert rtt_points[0].value == 15.3

    @pytest.mark.asyncio
    async def test_bridge_reconnects_gauge(self):
        feed = _make_bridge_feed(reconnects=3)
        svc, _, registry = _make_service(feed=feed)

        await svc._collect_feed_metric()
        points = registry.flush()

        reconnect_points = [
            p for p in points if p.component == "bridge" and p.metric_name == "reconnects"
        ]
        assert len(reconnect_points) == 1
        assert reconnect_points[0].value == 3.0

    @pytest.mark.asyncio
    async def test_bridge_trade_count_gauge(self):
        feed = _make_bridge_feed(trade_count=12500)
        svc, _, registry = _make_service(feed=feed)

        await svc._collect_feed_metric()
        points = registry.flush()

        trade_points = [
            p for p in points if p.component == "bridge" and p.metric_name == "trade_count"
        ]
        assert len(trade_points) == 1
        assert trade_points[0].value == 12500.0

    @pytest.mark.asyncio
    async def test_bridge_mbo_count_gauge(self):
        feed = _make_bridge_feed(mbo_count=98000)
        svc, _, registry = _make_service(feed=feed)

        await svc._collect_feed_metric()
        points = registry.flush()

        mbo_points = [p for p in points if p.component == "bridge" and p.metric_name == "mbo_count"]
        assert len(mbo_points) == 1
        assert mbo_points[0].value == 98000.0

    @pytest.mark.asyncio
    async def test_no_bridge_gauges_for_non_nats_feed(self):
        """Feed without bridge.state in get_status() should not set bridge gauges."""
        feed = MagicMock()
        type(feed).__name__ = "SyntheticFeed"
        feed.is_connected = MagicMock(return_value=True)
        feed.get_status = MagicMock(return_value={"connected": True})

        svc, _, registry = _make_service(feed=feed)
        await svc._collect_feed_metric()
        points = registry.flush()

        bridge_points = [p for p in points if p.component == "bridge"]
        assert len(bridge_points) == 0

    @pytest.mark.asyncio
    async def test_bridge_gauges_persist_across_flushes(self):
        """Bridge gauges should persist (they're set_gauge, not record)."""
        feed = _make_bridge_feed(connected=True, rtt_ms=10.0)
        svc, _, registry = _make_service(feed=feed)

        await svc._collect_feed_metric()
        points1 = registry.flush()
        bridge_p1 = [p for p in points1 if p.component == "bridge"]
        assert len(bridge_p1) > 0

        # Second flush — gauges persist
        points2 = registry.flush()
        bridge_p2 = [p for p in points2 if p.component == "bridge"]
        assert len(bridge_p2) == len(bridge_p1)

    @pytest.mark.asyncio
    async def test_get_status_exception_does_not_crash(self):
        """If get_status() raises, metric collection should continue."""
        feed = MagicMock()
        type(feed).__name__ = "NatsFeed"
        feed.is_connected = MagicMock(return_value=True)
        feed.get_status = MagicMock(side_effect=Exception("status error"))

        svc, _, registry = _make_service(feed=feed)
        # Should not raise
        await svc._collect_feed_metric()
        points = registry.flush()
        # Feed connected gauge should still be set
        feed_points = [p for p in points if p.component == "feed" and p.metric_name == "connected"]
        assert len(feed_points) == 1
        assert feed_points[0].value == 1.0
