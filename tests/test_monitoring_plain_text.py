from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock

import pytest

from booksmart.monitoring.registry import MetricsRegistry
from booksmart.monitoring.service import MonitoringService


def _make_service():
    bot = AsyncMock()
    bot.broadcast_monitoring = AsyncMock()
    service = MonitoringService(bot=bot, registry=MetricsRegistry())
    return service, bot


@pytest.mark.asyncio
async def test_threshold_alert_text_is_plain_text():
    service, bot = _make_service()
    now = datetime.now(timezone.utc)
    snapshot = {"db.healthy": 0.0}

    await service._evaluate_thresholds(snapshot, now)
    await service._evaluate_thresholds(snapshot, now + timedelta(seconds=121))

    bot.broadcast_monitoring.assert_awaited_once()
    text = bot.broadcast_monitoring.await_args.args[0]
    assert text == "CRITICAL: Database unreachable"
    assert "🚨" not in text
    assert "⚠" not in text
    assert "📊" not in text
