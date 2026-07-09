"""Tests for the daily signal-attempts digest module.

Covers:
- ``build_digest`` with populated / empty summary data
- ``publish_daily_digest`` error handling (logs, never raises)
"""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

from booksmart.monitoring.signal_attempts_digest import build_digest, publish_daily_digest


class TestBuildDigest:
    async def test_build_digest_populated(self, bd_session):
        """Digest contains outcome counts when attempts exist."""
        from booksmart.signals import attempts

        await attempts.record_attempt(
            instrument="GCM6", outcome=attempts.OUTCOME_NO_SIGNAL, failed_gate="GATE_3"
        )
        await attempts.record_attempt(
            instrument="GCM6", outcome=attempts.OUTCOME_EMITTED
        )

        message = await build_digest()

        assert "SIGNAL STATS" in message.text
        assert "EMITTED" in message.text
        assert "NO_SIGNAL" in message.text
        assert "last 24h (daily digest)" in message.text

    async def test_build_digest_empty(self, bd_session):
        """Digest shows 'No attempts' when no attempts in window."""
        message = await build_digest()

        assert "SIGNAL STATS" in message.text
        assert "No attempts" in message.text
        assert "last 24h (daily digest)" in message.text


class TestPublishDailyDigest:
    async def test_publish_logs_on_error(self, caplog):
        """Exception in summarize is logged, not raised."""
        bot = AsyncMock()

        with patch(
            "booksmart.monitoring.signal_attempts_digest.signal_attempts"
        ) as mock_attempts:
            mock_attempts.summarize.side_effect = RuntimeError("db gone")

            # Must not raise
            await publish_daily_digest(bot)

        bot.broadcast_monitoring.assert_not_awaited()
        assert any(
            "signal_attempts_digest.publish_failed" in r.message
            for r in caplog.records
        )

    async def test_publish_calls_broadcast_monitoring(self, bd_session):
        """Digest is posted via broadcast_monitoring."""
        from booksmart.signals import attempts

        await attempts.record_attempt(
            instrument="GCM6", outcome=attempts.OUTCOME_NO_SIGNAL, failed_gate="GATE_3"
        )

        bot = AsyncMock()
        await publish_daily_digest(bot)

        bot.broadcast_monitoring.assert_awaited_once()
        sent = bot.broadcast_monitoring.call_args.args[0]
        assert "SIGNAL STATS" in sent.text
