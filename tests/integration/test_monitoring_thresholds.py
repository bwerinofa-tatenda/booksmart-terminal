"""Integration tests for MonitoringService bridge threshold alerts.

Verifies that bridge.connected=0 triggers CRITICAL alert after sustained period,
and bridge.heartbeat_rtt_ms>5000 triggers WARNING alert.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock

import pytest

from booksmart.monitoring.registry import MetricsRegistry
from booksmart.monitoring.service import MonitoringService


def _make_service(*, feed=None):
    bot = AsyncMock()
    bot.broadcast_monitoring = AsyncMock()
    registry = MetricsRegistry()
    svc = MonitoringService(bot=bot, registry=registry, feed=feed)
    return svc, bot, registry


class TestBridgeDisconnectedThreshold:
    """Verify bridge.connected=0 → CRITICAL 'Rithmic bridge unreachable'."""

    @pytest.mark.asyncio
    async def test_not_fired_on_first_observation(self):
        svc, bot, _ = _make_service()
        now = datetime.now(timezone.utc)
        snapshot = {"bridge.connected": 0.0}

        await svc._evaluate_thresholds(snapshot, now)
        bot.broadcast_monitoring.assert_not_called()

    @pytest.mark.asyncio
    async def test_not_fired_before_120s(self):
        svc, bot, _ = _make_service()
        now = datetime.now(timezone.utc)
        snapshot = {"bridge.connected": 0.0}

        await svc._evaluate_thresholds(snapshot, now)
        await svc._evaluate_thresholds(snapshot, now + timedelta(seconds=60))
        bot.broadcast_monitoring.assert_not_called()

    @pytest.mark.asyncio
    async def test_fired_after_120s_sustained(self):
        svc, bot, _ = _make_service()
        now = datetime.now(timezone.utc)
        snapshot = {"bridge.connected": 0.0}

        # First observation → records first-seen
        await svc._evaluate_thresholds(snapshot, now)
        # 121s later → fires
        await svc._evaluate_thresholds(snapshot, now + timedelta(seconds=121))

        bot.broadcast_monitoring.assert_called_once()
        msg = bot.broadcast_monitoring.call_args[0][0].text
        assert "CRITICAL" in msg
        assert "Rithmic bridge unreachable" in msg

    @pytest.mark.asyncio
    async def test_clears_on_recovery(self):
        svc, bot, _ = _make_service()
        now = datetime.now(timezone.utc)

        # Start tracking
        await svc._evaluate_thresholds({"bridge.connected": 0.0}, now)
        assert "bridge.connected" in svc._alert_state

        # Bridge recovers
        await svc._evaluate_thresholds({"bridge.connected": 1.0}, now + timedelta(seconds=30))
        assert "bridge.connected" not in svc._alert_state

    @pytest.mark.asyncio
    async def test_cooldown_prevents_refire(self):
        """After firing, same alert should not re-fire within 10 min cooldown."""
        svc, bot, _ = _make_service()
        now = datetime.now(timezone.utc)
        snapshot = {"bridge.connected": 0.0}

        # Fire first alert
        await svc._evaluate_thresholds(snapshot, now)
        await svc._evaluate_thresholds(snapshot, now + timedelta(seconds=121))
        assert bot.broadcast_monitoring.call_count == 1

        # 5 min later — still in cooldown
        await svc._evaluate_thresholds(snapshot, now + timedelta(seconds=421))
        await svc._evaluate_thresholds(snapshot, now + timedelta(seconds=542))
        assert bot.broadcast_monitoring.call_count == 1  # no re-fire

    @pytest.mark.asyncio
    async def test_refires_after_cooldown(self):
        """After cooldown expires, sustained violation fires again."""
        svc, bot, _ = _make_service()
        now = datetime.now(timezone.utc)
        snapshot = {"bridge.connected": 0.0}

        # Fire first alert at t=0 + 121s
        await svc._evaluate_thresholds(snapshot, now)
        await svc._evaluate_thresholds(snapshot, now + timedelta(seconds=121))
        assert bot.broadcast_monitoring.call_count == 1

        # After cooldown (600s) + sustained (121s) → should re-fire
        t_after_cooldown = now + timedelta(seconds=722)
        await svc._evaluate_thresholds(snapshot, t_after_cooldown)
        await svc._evaluate_thresholds(snapshot, t_after_cooldown + timedelta(seconds=121))
        assert bot.broadcast_monitoring.call_count == 2


class TestBridgeRttThreshold:
    """Verify bridge.heartbeat_rtt_ms > 5000 → WARNING alert."""

    @pytest.mark.asyncio
    async def test_not_fired_when_rtt_normal(self):
        svc, bot, _ = _make_service()
        now = datetime.now(timezone.utc)
        snapshot = {"bridge.heartbeat_rtt_ms": 12.0}

        await svc._evaluate_thresholds(snapshot, now)
        await svc._evaluate_thresholds(snapshot, now + timedelta(seconds=121))
        bot.broadcast_monitoring.assert_not_called()

    @pytest.mark.asyncio
    async def test_not_fired_at_exact_5000(self):
        """Op is 'gt', so exactly 5000 should NOT trigger."""
        svc, bot, _ = _make_service()
        now = datetime.now(timezone.utc)
        snapshot = {"bridge.heartbeat_rtt_ms": 5000.0}

        await svc._evaluate_thresholds(snapshot, now)
        await svc._evaluate_thresholds(snapshot, now + timedelta(seconds=121))
        bot.broadcast_monitoring.assert_not_called()

    @pytest.mark.asyncio
    async def test_fired_when_rtt_exceeds_5000(self):
        svc, bot, _ = _make_service()
        now = datetime.now(timezone.utc)
        snapshot = {"bridge.heartbeat_rtt_ms": 6000.0}

        await svc._evaluate_thresholds(snapshot, now)
        await svc._evaluate_thresholds(snapshot, now + timedelta(seconds=121))

        bot.broadcast_monitoring.assert_called_once()
        msg = bot.broadcast_monitoring.call_args[0][0].text
        assert "WARNING" in msg
        assert "Bridge heartbeat RTT high" in msg
        assert "6000" in msg

    @pytest.mark.asyncio
    async def test_clears_when_rtt_drops(self):
        svc, bot, _ = _make_service()
        now = datetime.now(timezone.utc)

        await svc._evaluate_thresholds({"bridge.heartbeat_rtt_ms": 6000.0}, now)
        assert "bridge.heartbeat_rtt_ms" in svc._alert_state

        await svc._evaluate_thresholds(
            {"bridge.heartbeat_rtt_ms": 10.0}, now + timedelta(seconds=30)
        )
        assert "bridge.heartbeat_rtt_ms" not in svc._alert_state


class TestMultipleBridgeThresholdsSimultaneous:
    """Verify multiple bridge thresholds can fire independently."""

    @pytest.mark.asyncio
    async def test_both_bridge_and_rtt_fire(self):
        svc, bot, _ = _make_service()
        now = datetime.now(timezone.utc)
        snapshot = {
            "bridge.connected": 0.0,
            "bridge.heartbeat_rtt_ms": 6000.0,
        }

        await svc._evaluate_thresholds(snapshot, now)
        await svc._evaluate_thresholds(snapshot, now + timedelta(seconds=121))

        # Both should fire
        assert bot.broadcast_monitoring.call_count == 2
        msgs = [call[0][0].text for call in bot.broadcast_monitoring.call_args_list]
        assert any("Rithmic bridge unreachable" in m for m in msgs)
        assert any("Bridge heartbeat RTT high" in m for m in msgs)

    @pytest.mark.asyncio
    async def test_bridge_threshold_independent_of_feed_threshold(self):
        """bridge.connected and feed.connected are independent thresholds."""
        svc, bot, _ = _make_service()
        now = datetime.now(timezone.utc)
        snapshot = {
            "feed.connected": 0.0,
            "bridge.connected": 0.0,
        }

        await svc._evaluate_thresholds(snapshot, now)
        await svc._evaluate_thresholds(snapshot, now + timedelta(seconds=121))

        # Both should fire
        assert bot.broadcast_monitoring.call_count == 2
        msgs = [call[0][0].text for call in bot.broadcast_monitoring.call_args_list]
        assert any("Feed disconnected" in m for m in msgs)
        assert any("Rithmic bridge unreachable" in m for m in msgs)
