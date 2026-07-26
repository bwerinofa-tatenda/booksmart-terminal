"""Integration tests for NatsFeed.get_status() — verify bridge metrics are exposed.

Verifies that get_status() returns the correct merged dict of NATS connection
state and bridge status payload from rithmic.status messages.
"""

from __future__ import annotations

import asyncio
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


class TestNatsFeedGetStatus:
    """Verify get_status() returns correct bridge metrics."""

    def test_status_with_no_bridge_data(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        status = feed.get_status()

        assert isinstance(status, dict)
        assert status["nats_connected"] is False
        assert status["bridge.state"] == "unknown"
        assert status["bridge.heartbeat_rtt_ms"] == 0
        assert status["bridge.reconnects"] == 0
        assert status["bridge.trade_count"] == 0
        assert status["connected"] is False
        assert status["warming_up"] is False

    def test_status_with_bridge_data(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        # Simulate a bridge status message
        feed._last_status = {
            "state": "STREAMING",
            "heartbeat_rtt_ms": 12.5,
            "reconnects": 1,
            "trade_count": 5000,
            "bbo_count": 10000,
            "mbo_count": 25000,
            "mbp_count": 3000,
            "uptime_seconds": 3600,
            "nats_publish_errors": 0,
            "memory_mb": 45,
            "options_subscribed_count": 200,
        }
        feed._last_status_time = time.monotonic()

        status = feed.get_status()

        assert status["bridge.state"] == "STREAMING"
        assert status["bridge.heartbeat_rtt_ms"] == 12.5
        assert status["bridge.reconnects"] == 1
        assert status["bridge.trade_count"] == 5000
        assert status["bridge.bbo_count"] == 10000
        assert status["bridge.mbo_count"] == 25000
        assert status["bridge.mbp_count"] == 3000
        assert status["bridge.uptime_seconds"] == 3600
        assert status["bridge.nats_publish_errors"] == 0
        assert status["bridge.memory_mb"] == 45
        assert status["bridge.options_subscribed_count"] == 200

    def test_status_includes_nats_url(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://custom:5222"))
        status = feed.get_status()
        assert status["nats_url"] == "nats://custom:5222"

    def test_status_includes_subscribed_instruments(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        feed._subscribed_instruments = {"GCM6:COMEX", "GCQ6:COMEX"}
        status = feed.get_status()
        assert set(status["subscribed_instruments"]) == {"GCM6:COMEX", "GCQ6:COMEX"}

    def test_status_age_seconds(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        feed._last_status = {"state": "STREAMING"}
        feed._last_status_time = time.monotonic() - 10.0

        status = feed.get_status()
        assert status["status_age_seconds"] >= 9.0
        assert status["status_age_seconds"] <= 12.0

    def test_status_age_zero_when_no_status(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        status = feed.get_status()
        assert status["status_age_seconds"] == 0.0

    def test_status_nats_connected_true(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        feed._nc = MagicMock()
        feed._nc.is_connected = True
        status = feed.get_status()
        assert status["nats_connected"] is True

    def test_status_nats_connected_false_when_nc_none(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        feed._nc = None
        status = feed.get_status()
        assert status["nats_connected"] is False

    def test_status_warming_up_field(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        status = feed.get_status()
        assert "warming_up" in status
        assert status["warming_up"] is False

    def test_status_includes_queue_overflow_drop_count(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        feed._queue_overflow_drops = 7

        status = feed.get_status()
        assert status["queue_overflow_drops"] == 7

    def test_enqueue_event_keeps_latest_on_overflow(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        feed._event_queue = asyncio.Queue(maxsize=1)

        first = MagicMock(name="first")
        second = MagicMock(name="second")

        feed._enqueue_event(first)
        feed._enqueue_event(second)

        assert feed._queue_overflow_drops == 1
        assert feed._event_queue.get_nowait() is second


class TestNatsFeedGetStatusBridgeKeys:
    """Verify all expected bridge.* keys are present in get_status()."""

    EXPECTED_BRIDGE_KEYS = [
        "bridge.state",
        "bridge.heartbeat_rtt_ms",
        "bridge.reconnects",
        "bridge.trade_count",
        "bridge.bbo_count",
        "bridge.mbo_count",
        "bridge.mbp_count",
        "bridge.uptime_seconds",
        "bridge.nats_publish_errors",
        "bridge.memory_mb",
        "bridge.options_subscribed_count",
    ]

    def test_all_bridge_keys_present(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        status = feed.get_status()
        for key in self.EXPECTED_BRIDGE_KEYS:
            assert key in status, f"Missing key: {key}"

    def test_bridge_keys_default_to_zero_or_unknown(self):
        feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
        status = feed.get_status()
        assert status["bridge.state"] == "unknown"
        for key in self.EXPECTED_BRIDGE_KEYS:
            if key == "bridge.state":
                continue
            assert status[key] == 0, f"Key {key} should default to 0, got {status[key]}"
