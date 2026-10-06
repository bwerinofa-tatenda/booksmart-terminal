"""How often the specialist panel runs for a product, and the half-hour tick it gates."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from datetime import datetime, timezone
from typing import TYPE_CHECKING

import structlog

from .booksmart_data import bd_ready, get_bd_session
from .booksmart_data_models import UserSettingModel

if TYPE_CHECKING:
    from ..products.base import MarketHoursSpec

logger = structlog.get_logger(__name__)

CADENCES = ("hour", "half")
_DEFAULT = "hour"


def _key(root: str) -> str:
    return f"specialist_cadence.{root}"


async def read_cadence(root: str) -> str:
    """The stored cadence for a product; ``hour`` when none is usable. Never raises."""
    if not bd_ready():
        return _DEFAULT
    try:
        async with get_bd_session() as session:
            row = await session.get(UserSettingModel, _key(root))
            value = row.value if row is not None else None
    except Exception:
        logger.warning("cadence.read_failed", root=root, exc_info=True)
        return _DEFAULT
    if isinstance(value, str) and value in CADENCES:
        return value
    return _DEFAULT


async def write_cadence(root: str, value: str) -> bool:
    """Upsert the product's cadence row as given; False when the store refuses."""
    if not bd_ready():
        return False
    try:
        async with get_bd_session() as session:
            await session.merge(
                UserSettingModel(
                    key=_key(root), value=value, updated_at=datetime.now(timezone.utc)
                )
            )
    except Exception:
        logger.warning("cadence.write_failed", root=root, exc_info=True)
        return False
    return True


async def half_hour_tick(
    *,
    root: str,
    market_hours: MarketHoursSpec,
    now: datetime,
    lock: asyncio.Lock,
    run: Callable[[], Awaitable[object]],
) -> str:
    """Run the half-hour panel once if the market is open, the cadence asks, and no brief runs."""
    if not market_hours.is_open(now):
        return _report(root, "closed")
    if await read_cadence(root) != "half":
        return _report(root, "cadence_hour")
    # The lock is the hourly brief's; a tick that waited on it would run late, on stale tape.
    if lock.locked():
        return _report(root, "busy")
    async with lock:
        await run()
    return _report(root, "ran")


def _report(root: str, reason: str) -> str:
    logger.info("specialist.half_hour_tick", root=root, reason=reason)
    return reason
