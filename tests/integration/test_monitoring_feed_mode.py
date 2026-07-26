"""Integration tests for MonitoringService._resolve_feed_mode() and watchdog chain.

Verifies:
- _resolve_feed_mode() returns "nats" for NatsFeed
- Watchdog chain: heartbeat.alive gauge is set during collection cycle
- Startup message includes correct feed mode
"""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from booksmart.monitoring.registry import MetricsRegistry
from booksmart.monitoring.service import MonitoringService
from booksmart.telegram.rendering import field


def _make_service(*, feed=None):
    bot = AsyncMock()
    bot.broadcast_monitoring = AsyncMock()
    registry = MetricsRegistry()
    svc = MonitoringService(bot=bot, registry=registry, feed=feed)
    return svc, bot, registry


# ── _resolve_feed_mode() Tests ─────────────────────────────────────────────────


class TestResolveFeedMode:
    """Verify _resolve_feed_mode() detects NatsFeed correctly."""

    def test_nats_feed(self):
        feed = MagicMock()
        type(feed).__name__ = "NatsFeed"
        svc, _, _ = _make_service(feed=feed)
        assert svc._resolve_feed_mode() == "nats"

    def test_synthetic_feed(self):
        feed = MagicMock()
        type(feed).__name__ = "SyntheticFeed"
        svc, _, _ = _make_service(feed=feed)
        assert svc._resolve_feed_mode() == "synthetic"

    def test_replay_feed(self):
        feed = MagicMock()
        type(feed).__name__ = "ReplayFeed"
        svc, _, _ = _make_service(feed=feed)
        assert svc._resolve_feed_mode() == "replay"

    def test_unknown_feed(self):
        feed = MagicMock()
        type(feed).__name__ = "SomeFeed"
        svc, _, _ = _make_service(feed=feed)
        assert svc._resolve_feed_mode() == "rithmic"

    def test_none_feed(self):
        svc, _, _ = _make_service(feed=None)
        assert svc._resolve_feed_mode() == "unknown"

    def test_case_insensitive(self):
        """Class name matching should be case-insensitive."""
        feed = MagicMock()
        type(feed).__name__ = "NATSFEED"
        svc, _, _ = _make_service(feed=feed)
        assert svc._resolve_feed_mode() == "nats"

    def test_nats_substring_match(self):
        """Any class name containing 'nats' should resolve to nats."""
        feed = MagicMock()
        type(feed).__name__ = "NatsOptionsFeed"
        svc, _, _ = _make_service(feed=feed)
        assert svc._resolve_feed_mode() == "nats"


# ── Startup Message Tests ──────────────────────────────────────────────────────


class TestStartupFeedMode:
    """Verify startup message includes correct feed mode."""

    @pytest.mark.asyncio
    async def test_startup_message_nats(self):
        feed = MagicMock()
        type(feed).__name__ = "NatsFeed"
        svc, bot, _ = _make_service(feed=feed)
        await svc.start()

        bot.broadcast_monitoring.assert_called_once()
        msg = bot.broadcast_monitoring.call_args[0][0].text
        assert field("Feed mode", "nats") in msg

    @pytest.mark.asyncio
    async def test_startup_message_synthetic(self):
        feed = MagicMock()
        type(feed).__name__ = "SyntheticFeed"
        svc, bot, _ = _make_service(feed=feed)
        await svc.start()

        msg = bot.broadcast_monitoring.call_args[0][0].text
        assert field("Feed mode", "synthetic") in msg

    @pytest.mark.asyncio
    async def test_startup_message_unknown(self):
        svc, bot, _ = _make_service(feed=None)
        await svc.start()

        msg = bot.broadcast_monitoring.call_args[0][0].text
        assert field("Feed mode", "unknown") in msg


# ── Watchdog Chain Tests ───────────────────────────────────────────────────────


def _patch_db(market_open: bool):
    """Return a combined context manager that patches DB + market hours."""
    from contextlib import contextmanager

    @contextmanager
    def _ctx():
        fake_session = MagicMock()
        fake_session.flush = AsyncMock()
        fake_session.rollback = AsyncMock()
        mock_ctx = AsyncMock()
        mock_ctx.__aenter__ = AsyncMock(return_value=fake_session)
        mock_ctx.__aexit__ = AsyncMock(return_value=False)

        with (
            patch(
                "booksmart.monitoring.service.pg_health_check",
                new_callable=AsyncMock,
                return_value=True,
            ),
            patch(
                "booksmart.monitoring.service.get_pg_session",
                return_value=mock_ctx,
            ),
            patch(
                "booksmart.monitoring.service._market_open",
                return_value=market_open,
            ),
        ):
            yield

    return _ctx()


class TestWatchdogChain:
    """Verify watchdog chain: heartbeat.alive gauge is set during collection.

    The watchdog monitors heartbeat.alive in PostgreSQL. As long as
    MonitoringService._collect_cycle() runs, it sets heartbeat.alive=1.0.
    If booksmart dies, heartbeat.alive goes stale → watchdog fires DEAD MAN.

    This test verifies no regression: heartbeat.alive is still set during
    collection even after bridge changes.
    """

    @pytest.mark.asyncio
    async def test_heartbeat_alive_set_during_cycle(self):
        """heartbeat.alive should be set to 1.0 on every collection cycle."""
        feed = MagicMock()
        type(feed).__name__ = "NatsFeed"
        feed.is_connected = MagicMock(return_value=True)
        feed.get_status = MagicMock(
            return_value={
                "connected": True,
                "bridge.state": "STREAMING",
                "bridge.heartbeat_rtt_ms": 10.0,
                "bridge.reconnects": 0,
                "bridge.trade_count": 100,
                "bridge.mbo_count": 200,
            }
        )

        svc, bot, registry = _make_service(feed=feed)

        with _patch_db(market_open=False):
            await svc._collect_cycle()

        points = registry.flush()
        heartbeat_points = [
            p for p in points if p.component == "heartbeat" and p.metric_name == "alive"
        ]
        assert len(heartbeat_points) == 1
        assert heartbeat_points[0].value == 1.0

    @pytest.mark.asyncio
    async def test_heartbeat_alive_persists_as_gauge(self):
        """heartbeat.alive is a gauge, so it persists across flushes."""
        feed = MagicMock()
        type(feed).__name__ = "NatsFeed"
        feed.is_connected = MagicMock(return_value=True)
        feed.get_status = MagicMock(
            return_value={
                "connected": True,
                "bridge.state": "STREAMING",
                "bridge.heartbeat_rtt_ms": 10.0,
                "bridge.reconnects": 0,
                "bridge.trade_count": 100,
                "bridge.mbo_count": 200,
            }
        )

        svc, bot, registry = _make_service(feed=feed)

        with _patch_db(market_open=False):
            await svc._collect_cycle()

        # First flush
        points1 = registry.flush()
        hb1 = [p for p in points1 if p.component == "heartbeat" and p.metric_name == "alive"]
        assert len(hb1) == 1

        # Second flush — gauge persists
        points2 = registry.flush()
        hb2 = [p for p in points2 if p.component == "heartbeat" and p.metric_name == "alive"]
        assert len(hb2) == 1
        assert hb2[0].value == 1.0

    @pytest.mark.asyncio
    async def test_heartbeat_alive_with_bridge_disconnected(self):
        """heartbeat.alive should still be set even if bridge is disconnected.

        The watchdog monitors the booksmart *process*, not the bridge.
        Bridge health is a separate concern handled by threshold alerts.
        """
        feed = MagicMock()
        type(feed).__name__ = "NatsFeed"
        feed.is_connected = MagicMock(return_value=False)
        feed.get_status = MagicMock(
            return_value={
                "connected": False,
                "bridge.state": "unknown",
                "bridge.heartbeat_rtt_ms": 0,
                "bridge.reconnects": 0,
                "bridge.trade_count": 0,
                "bridge.mbo_count": 0,
            }
        )

        svc, bot, registry = _make_service(feed=feed)

        with _patch_db(market_open=False):
            await svc._collect_cycle()

        points = registry.flush()
        heartbeat_points = [
            p for p in points if p.component == "heartbeat" and p.metric_name == "alive"
        ]
        assert len(heartbeat_points) == 1
        assert heartbeat_points[0].value == 1.0

    @pytest.mark.asyncio
    async def test_process_metrics_still_collected(self):
        """Process metrics (memory, CPU) should still be collected with NatsFeed."""
        feed = MagicMock()
        type(feed).__name__ = "NatsFeed"
        feed.is_connected = MagicMock(return_value=True)
        feed.get_status = MagicMock(
            return_value={
                "connected": True,
                "bridge.state": "STREAMING",
                "bridge.heartbeat_rtt_ms": 10.0,
                "bridge.reconnects": 0,
                "bridge.trade_count": 100,
                "bridge.mbo_count": 200,
            }
        )

        svc, bot, registry = _make_service(feed=feed)

        with _patch_db(market_open=False):
            await svc._collect_cycle()

        points = registry.flush()
        mem_points = [
            p for p in points if p.component == "process" and p.metric_name == "memory_mb"
        ]
        assert len(mem_points) == 1
        assert mem_points[0].value > 0
