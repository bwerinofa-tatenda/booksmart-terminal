"""Daily signal-attempts digest — once-per-day Telegram summary.

Posts a compact overview of the prior 24h of signal pipeline attempts to the
monitoring thread.  Best-effort: errors are logged, never raised.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

from ..signals import attempts as signal_attempts
from ..telegram.formatters import format_signal_stats
from ..telegram.rendering import TelegramMessage

logger = logging.getLogger(__name__)


async def build_digest(now: datetime | None = None) -> TelegramMessage:
    """Build a digest message summarising the prior 24h of signal attempts."""
    now = now or datetime.now(timezone.utc)
    since = now - timedelta(hours=24)

    summary = await signal_attempts.summarize(since=since, until=now)
    summary["window"] = "last 24h (daily digest)"

    return format_signal_stats(summary)


async def publish_daily_digest(bot, now: datetime | None = None) -> None:
    """Async entry point for the scheduled digest job.

    Args:
        bot: A BookSmartBot instance with ``broadcast_monitoring``.
        now: Override for testing; defaults to UTC now.
    """
    try:
        message = await build_digest(now)
        await bot.broadcast_monitoring(message)
        logger.info("signal_attempts_digest.published")
    except Exception:
        logger.exception("signal_attempts_digest.publish_failed")
