"""Integration tests for NatsFeed reconnection and warm-up behavior.

Verifies that NatsFeed correctly handles NATS disconnection/reconnection
events and sets the warm-up window appropriately.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock

import pytest

try:
    import msgpack  # noqa: F401
    import nats  # noqa: F401

    from booksmart.core.event_bus import EventBus
    from booksmart.core.types import FeedReconnected
    from booksmart.feeds.nats_feed import NatsFeed, NatsFeedConfig

    HAS_NATS = True
except ImportError:
    HAS_NATS = False

pytestmark = pytest.mark.skipif(not HAS_NATS, reason="nats-py / msgpack not installed")


class TestNatsFeedReconnect:
    """Verify warm-up behavior on NATS reconnection."""

    @pytest.mark.asyncio
    async def test_on_reconnected_sets_warm_up(self):
        config = NatsFeedConfig(url="nats://fake:4222", warm_up_seconds=60.0)
        feed = NatsFeed(config=config)

        before = datetime.now(timezone.utc)
        await feed._on_reconnected()
        after = datetime.now(timezone.utc)

        assert feed._warm_up_until is not None
        # warm_up_until should be roughly 60s from now
        expected_min = before + timedelta(seconds=59)
        expected_max = after + timedelta(seconds=61)
        assert expected_min <= feed._warm_up_until <= expected_max

    @pytest.mark.asyncio
    async def test_on_reconnected_sets_connected_true(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        feed._connected = False
        await feed._on_reconnected()
        assert feed._connected is True

    @pytest.mark.asyncio
    async def test_on_reconnected_publishes_event_to_bus(self):
        event_bus = EventBus()
        captured = []
        event_bus.subscribe(FeedReconnected, lambda e: captured.append(e))

        feed = NatsFeed(
            config=NatsFeedConfig(url="nats://fake:4222"),
            event_bus=event_bus,
        )
        await feed._on_reconnected()

        assert len(captured) == 1
        assert isinstance(captured[0], FeedReconnected)
        assert captured[0].warm_up_until is not None

    @pytest.mark.asyncio
    async def test_on_reconnected_without_event_bus(self):
        """Should not crash if event_bus is None."""
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"), event_bus=None)
        await feed._on_reconnected()
        assert feed._connected is True

    @pytest.mark.asyncio
    async def test_is_warming_up_true_during_warm_up(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222", warm_up_seconds=60.0))
        await feed._on_reconnected()
        assert feed.is_warming_up() is True

    @pytest.mark.asyncio
    async def test_is_warming_up_false_after_period(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222", warm_up_seconds=0.0))
        # Setting warm_up_seconds=0 means warm_up_until will be in the past almost immediately
        feed._warm_up_until = datetime.now(timezone.utc) - timedelta(seconds=1)
        assert feed.is_warming_up() is False

    def test_is_warming_up_false_when_never_reconnected(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        assert feed.is_warming_up() is False


class TestNatsFeedDisconnect:
    """Verify disconnect callback behavior."""

    @pytest.mark.asyncio
    async def test_on_disconnected_sets_connected_false(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        feed._connected = True
        await feed._on_disconnected()
        assert feed._connected is False

    @pytest.mark.asyncio
    async def test_on_error_does_not_crash(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        await feed._on_error(Exception("test error"))
        # Should not raise

    @pytest.mark.asyncio
    async def test_disconnect_clears_state(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        feed._connected = True
        feed._subscribed_instruments = {"GCM6:COMEX"}
        feed._subscriptions = [MagicMock()]

        # Mock the NATS client drain
        feed._nc = MagicMock()
        feed._nc.drain = AsyncMock()

        await feed.disconnect()

        assert feed._connected is False
        assert len(feed._subscribed_instruments) == 0
        assert len(feed._subscriptions) == 0
        assert feed._nc is None

    @pytest.mark.asyncio
    async def test_disconnect_handles_drain_error(self):
        """Drain error should not prevent cleanup."""
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        feed._connected = True

        feed._nc = MagicMock()
        feed._nc.drain = AsyncMock(side_effect=Exception("drain failed"))

        await feed.disconnect()
        assert feed._connected is False
        assert feed._nc is None

    @pytest.mark.asyncio
    async def test_disconnect_when_not_connected(self):
        """Disconnect when already disconnected should not crash."""
        feed = NatsFeed(config=NatsFeedConfig(url="nats://fake:4222"))
        await feed.disconnect()
        assert feed._connected is False
