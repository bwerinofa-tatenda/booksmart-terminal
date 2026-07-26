"""Integration tests for NatsFeed.is_connected() — verify dual-check logic.

is_connected() must check BOTH:
1. NATS connection is alive
2. Last rithmic.status message received within status_timeout (30s default)
"""

from __future__ import annotations

import time
from unittest.mock import MagicMock

import pytest

try:
    import msgpack  # noqa: F401
    import nats  # noqa: F401

    from booksmart.feeds.nats_feed import NatsFeed, NatsFeedConfig

    HAS_NATS = True
except ImportError:
    HAS_NATS = False

pytestmark = pytest.mark.skipif(not HAS_NATS, reason="nats-py / msgpack not installed")


class TestNatsFeedIsConnected:
    """Verify is_connected() dual-check: NATS alive + status freshness."""

    def test_disconnected_when_nc_is_none(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        feed._nc = None
        assert feed.is_connected() is False

    def test_disconnected_when_nats_not_connected(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        feed._nc = MagicMock()
        feed._nc.is_connected = False
        assert feed.is_connected() is False

    def test_connected_with_nats_alive_and_no_status_yet(self):
        """On startup, before first status message, allow grace period."""
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        feed._nc = MagicMock()
        feed._nc.is_connected = True
        # last_status_time == 0 means no status received yet → grace period
        feed._last_status_time = 0.0
        assert feed.is_connected() is True

    def test_connected_with_fresh_status(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222", status_timeout=30.0))
        feed._nc = MagicMock()
        feed._nc.is_connected = True
        # Status received just now
        feed._last_status_time = time.monotonic()
        assert feed.is_connected() is True

    def test_disconnected_when_status_stale(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222", status_timeout=30.0))
        feed._nc = MagicMock()
        feed._nc.is_connected = True
        # Status received 60s ago → stale (>30s timeout)
        feed._last_status_time = time.monotonic() - 60.0
        assert feed.is_connected() is False

    def test_connected_at_timeout_boundary(self):
        """Status age exactly at timeout boundary."""
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222", status_timeout=30.0))
        feed._nc = MagicMock()
        feed._nc.is_connected = True
        # Status received 29s ago → still within 30s timeout
        feed._last_status_time = time.monotonic() - 29.0
        assert feed.is_connected() is True

    def test_disconnected_just_past_timeout(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222", status_timeout=30.0))
        feed._nc = MagicMock()
        feed._nc.is_connected = True
        # Status received 31s ago → stale
        feed._last_status_time = time.monotonic() - 31.0
        assert feed.is_connected() is False

    def test_custom_status_timeout(self):
        """Verify custom timeout works."""
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222", status_timeout=10.0))
        feed._nc = MagicMock()
        feed._nc.is_connected = True
        # Status received 11s ago → stale with 10s timeout
        feed._last_status_time = time.monotonic() - 11.0
        assert feed.is_connected() is False

    def test_nats_disconnected_overrides_fresh_status(self):
        """Even with fresh status, NATS disconnect means disconnected."""
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222", status_timeout=30.0))
        feed._nc = MagicMock()
        feed._nc.is_connected = False
        feed._last_status_time = time.monotonic()  # Fresh status
        assert feed.is_connected() is False


class TestNatsFeedIsConnectedGetStatusConsistency:
    """Verify is_connected() and get_status()['connected'] are consistent."""

    def test_get_status_connected_matches_is_connected_true(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        feed._nc = MagicMock()
        feed._nc.is_connected = True
        feed._last_status_time = time.monotonic()

        assert feed.is_connected() is True
        assert feed.get_status()["connected"] is True

    def test_get_status_connected_matches_is_connected_false(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        feed._nc = MagicMock()
        feed._nc.is_connected = False

        assert feed.is_connected() is False
        assert feed.get_status()["connected"] is False

    def test_get_status_connected_matches_stale_status(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222", status_timeout=30.0))
        feed._nc = MagicMock()
        feed._nc.is_connected = True
        feed._last_status_time = time.monotonic() - 60.0

        assert feed.is_connected() is False
        assert feed.get_status()["connected"] is False
