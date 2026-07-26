"""Standalone watchdog — separate process that monitors the main BookSmart heartbeat.

Runs as its own Docker service.  Only imports ``core.database`` and ``config``
from the main package to avoid circular dependencies.

Entry point: ``python -m booksmart.monitoring.watchdog``
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone

import structlog
from sqlalchemy import text
from telegram import Bot

from ..config import TelegramConfig, load_config
from ..core.database import get_pg_session, init_postgres
from ..core.timezone import format_local

logger = structlog.get_logger(__name__)

_CHECK_INTERVAL = 60  # seconds between checks
_STALE_THRESHOLD = 120  # heartbeat older than this → alert
_COOLDOWN_SECONDS = 600  # 10-minute cooldown between repeated alerts

_HEARTBEAT_QUERY = text(
    "SELECT MAX(time) FROM system_metrics WHERE component = 'heartbeat' "
    "AND metric_name = 'alive' AND instrument = :instrument"
)


async def run_watchdog() -> None:
    """Main watchdog loop — check heartbeat staleness, alert via Telegram."""
    settings = load_config()
    tg_config = TelegramConfig()

    # Resolve the watched product from BOOKSMART_PROFILE (no ctor to inject
    # through) — NOT a GC pin, so an ES/NQ watchdog queries its OWN product's
    # heartbeat + uses its OWN market hours (GC heartbeats can never satisfy a dead
    # ES/NQ watchdog — the exact failure the WP5 instrument keying prevents).
    from ..products import get_product, load_profile_from_env

    _spec = get_product(load_profile_from_env().instance.product)
    market_hours = _spec.market_hours
    # Shared-spine keying (WP5): this watchdog watches ONLY its own product's
    # heartbeat.
    instrument = _spec.root_symbol

    # Initialise database
    await init_postgres(settings.database_url)
    logger.info("watchdog.db_connected")

    # Initialise Telegram bot directly (no BookSmartBot to avoid heavy imports)
    bot: Bot | None = None
    if tg_config.bot_token:
        bot = Bot(token=tg_config.bot_token)
        await bot.initialize()
        logger.info("watchdog.telegram_connected")
    else:
        logger.warning("watchdog.telegram_disabled", reason="no bot token")

    last_alert_time: datetime | None = None

    while True:
        try:
            now = datetime.now(timezone.utc)

            # Skip checks when market is closed
            if not market_hours.is_open(now):
                await asyncio.sleep(_CHECK_INTERVAL)
                continue

            # Query latest heartbeat timestamp
            last_heartbeat: datetime | None = None
            try:
                async with get_pg_session() as session:
                    result = await session.execute(
                        _HEARTBEAT_QUERY, {"instrument": instrument}
                    )
                    row = result.scalar()
                    if row is not None:
                        last_heartbeat = row
            except Exception:
                logger.exception("watchdog.db_query_failed")
                await asyncio.sleep(_CHECK_INTERVAL)
                continue

            # Evaluate staleness
            stale = False
            stale_seconds = 0
            if last_heartbeat is None:
                stale = True
            else:
                if last_heartbeat.tzinfo is None:
                    last_heartbeat = last_heartbeat.replace(tzinfo=timezone.utc)
                stale_seconds = (now - last_heartbeat).total_seconds()
                if stale_seconds > _STALE_THRESHOLD:
                    stale = True

            if stale:
                # Check cooldown
                if (
                    last_alert_time is not None
                    and (now - last_alert_time).total_seconds() < _COOLDOWN_SECONDS
                ):
                    await asyncio.sleep(_CHECK_INTERVAL)
                    continue

                last_seen = format_local(last_heartbeat, "%H:%M:%S") if last_heartbeat else "never"
                alert_text = (
                    f"\U0001f6a8 DEAD MAN TRIGGERED | {format_local(now, '%H:%M')} CAT\n"
                    f"No heartbeat from BookSmart for {stale_seconds:.0f}s\n"
                    f"Last seen: {last_seen}"
                )

                if bot and tg_config.group_id:
                    try:
                        kwargs: dict[str, object] = {
                            "chat_id": tg_config.group_id,
                            "text": alert_text,
                        }
                        if tg_config.monitoring_thread_id != 1:
                            kwargs["message_thread_id"] = tg_config.monitoring_thread_id
                        await bot.send_message(**kwargs)
                    except Exception:
                        logger.exception("watchdog.telegram_send_failed")
                elif bot:
                    # ``group_id`` defaults to empty precisely so a stale env
                    # cannot silently send this to an unwatched group. Say so:
                    # otherwise the only trace is the critical below, which does
                    # not distinguish "alerted" from "could not alert".
                    logger.error(
                        "watchdog.dead_man_alert_undeliverable",
                        reason="TELEGRAM_GROUP_ID is not set",
                    )

                logger.critical(
                    "watchdog.dead_man_triggered",
                    stale_seconds=stale_seconds,
                    last_seen=last_seen,
                )
                last_alert_time = now

        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("watchdog.loop_error")

        await asyncio.sleep(_CHECK_INTERVAL)
