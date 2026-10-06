"""Writes one row of the outlook's run history."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import structlog

from booksmart.core.booksmart_data import bd_degraded, bd_ready, get_bd_session
from booksmart.core.booksmart_data_models import OutlookRunModel

if TYPE_CHECKING:
    from datetime import datetime

logger = structlog.get_logger(__name__)


async def save_run(
    *,
    instrument: str,
    contract: str | None,
    generated_at: datetime,
    as_of: datetime,
    frame: str,
    close_at: datetime | None,
    trigger: str,
    status: str,
    permission: str | None,
    confidence: str | None,
    answer: Any,
    facts: Any,
    model: str | None,
    attempts: Any,
    error: str | None,
) -> int | None:
    """Store one run and return its id. Never raises: a failed write returns None."""
    if not bd_ready():
        bd_degraded("save_outlook_run")
        return None
    try:
        row = OutlookRunModel(
            instrument=instrument,
            contract=contract,
            generated_at=generated_at,
            as_of=as_of,
            frame=frame,
            close_at=close_at,
            trigger=trigger,
            status=status,
            permission=permission,
            confidence=confidence,
            answer=answer,
            facts=facts,
            model=model,
            attempts=attempts,
            error=error,
        )
        async with get_bd_session() as db:
            db.add(row)
            await db.flush()
            return int(row.id)
    except Exception:
        logger.warning("outlook.store_failed", instrument=instrument, frame=frame, exc_info=True)
        return None
