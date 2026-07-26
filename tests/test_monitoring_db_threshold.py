"""The ``db.healthy`` threshold rule.

This is the one threshold rule not covered by
``tests/integration/test_monitoring_thresholds.py``, which covers
``bridge.connected``, ``bridge.heartbeat_rtt_ms`` and ``feed.connected``. That is
why this file survives the #94 formatter wiring rather than being folded in.

Renamed from ``test_monitoring_plain_text.py``, and both of its old assertions were
retired along with the name:

* It pinned the alert as the literal string ``"CRITICAL: Database unreachable"``.
  Threshold alerts now render through ``format_monitoring_alert``, so severity
  lives in a bold header instead of a ``"CRITICAL: "`` prefix. That is the
  formatting sprint's intent, not drift.
* It banned three emoji. That is not a project requirement — the operator's
  standing preference (2026-07-26) is that emoji are welcome and only excessively
  cartoonish ones are not, which is a judgement no assertion can carry.
  ``format_monitoring_alert`` happens to emit none, and that belongs where the
  formatter itself is tested, not here.

What survives is what was always load-bearing: ``db.healthy=0`` sustained past the
window produces exactly one CRITICAL alert naming the database.
"""

from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock

import pytest
from telegram.constants import ParseMode

from booksmart.monitoring.registry import MetricsRegistry
from booksmart.monitoring.service import MonitoringService


def _make_service():
    bot = AsyncMock()
    bot.broadcast_monitoring = AsyncMock()
    service = MonitoringService(bot=bot, registry=MetricsRegistry())
    return service, bot


@pytest.mark.asyncio
async def test_db_unreachable_fires_exactly_one_critical_alert():
    service, bot = _make_service()
    now = datetime.now(timezone.utc)
    snapshot = {"db.healthy": 0.0}

    # First evaluation arms the rule; the second is past the sustain window and is
    # what actually fires. Asserting awaited ONCE covers both halves: the alert
    # does fire, and it does not re-fire on every subsequent evaluation.
    await service._evaluate_thresholds(snapshot, now)
    await service._evaluate_thresholds(snapshot, now + timedelta(seconds=121))

    bot.broadcast_monitoring.assert_awaited_once()
    msg = bot.broadcast_monitoring.await_args.args[0]

    # ``.text``/``.parse_mode`` rather than the bare value: a plain ``str`` has
    # neither, so this also pins that a TelegramMessage reaches the bot. HTML mode
    # is the invariant that makes the header render instead of arriving as literal
    # ``<b>`` markup.
    assert msg.parse_mode == ParseMode.HTML
    assert "CRITICAL" in msg.text
    assert "Database unreachable" in msg.text
