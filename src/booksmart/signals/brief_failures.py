"""Structured persistence for macro and market-brief generation failures.

Every failed brief generation call — whether from the scheduled brief jobs,
catch-up logic, manual trigger, or the macro stage inside ``generate_signal``
— produces exactly one row here.  This table is the companion to
``signal_attempts`` for Phase 2 measurement: it answers the question
"how often did the brief pipeline fail, from which source, and why?"
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from sqlalchemy import select

from ..core.booksmart_data import bd_degraded, bd_ready, get_bd_session
from ..core.booksmart_data_models import BriefFailureModel
from ..products.registry import get_active_product

logger = logging.getLogger(__name__)


FAILURE_SOURCE_MACRO_STAGE = "macro_stage"
FAILURE_SOURCE_PRE_KILLZONE = "pre_killzone"
FAILURE_SOURCE_CATCH_UP = "catch_up"
FAILURE_SOURCE_MANUAL = "manual"
FAILURE_SOURCE_WEEKLY = "weekly"
FAILURE_SOURCE_DAILY = "daily"

VALID_FAILURE_SOURCES = frozenset(
    [
        FAILURE_SOURCE_MACRO_STAGE,
        FAILURE_SOURCE_PRE_KILLZONE,
        FAILURE_SOURCE_CATCH_UP,
        FAILURE_SOURCE_MANUAL,
        FAILURE_SOURCE_WEEKLY,
        FAILURE_SOURCE_DAILY,
    ]
)

_ERROR_MESSAGE_MAX = 500


async def record_brief_failure(
    *,
    failure_source: str,
    failure_reason: str,
    trigger_source: str | None = None,
    error_class: str | None = None,
    error_message: str | None = None,
    provider_attempted: str | None = None,
    chain_length: int | None = None,
    is_macro_stage: bool = False,
    created_at: datetime | None = None,
    instrument: str | None = None,
) -> int:
    """Persist one brief-failure event and return its row id.

    Never raises — instrumentation must not break the pipeline it
    instruments.  Returns -1 on write failure.

    ``instrument`` keys the row to a product on the shared spine (WP5); it
    defaults to the active product's root symbol when the caller omits it.
    """
    ts = created_at or datetime.now(timezone.utc)
    truncated_msg = (
        error_message[:_ERROR_MESSAGE_MAX] if error_message else None
    )
    if not bd_ready():
        bd_degraded("record_brief_failure")
        return -1
    resolved_instrument = instrument or get_active_product().root_symbol
    try:
        async with get_bd_session() as db:
            row = BriefFailureModel(
                instrument=resolved_instrument,
                created_at=ts,
                failure_source=failure_source,
                trigger_source=trigger_source,
                failure_reason=failure_reason,
                error_class=error_class,
                error_message=truncated_msg,
                provider_attempted=provider_attempted,
                chain_length=chain_length,
                is_macro_stage=is_macro_stage,
            )
            db.add(row)
            await db.flush()
            row_id = row.id
        logger.debug(
            "brief_failures.recorded",
            extra={
                "brief_failure_id": row_id,
                "failure_source": failure_source,
                "failure_reason": failure_reason,
            },
        )
        return row_id
    except Exception:
        logger.exception(
            "brief_failures.record_failed source=%s reason=%s",
            failure_source,
            failure_reason,
        )
        return -1


async def list_brief_failures(
    *,
    since: datetime | None = None,
    until: datetime | None = None,
    failure_source: str | None = None,
    limit: int = 200,
    instrument: str | None = None,
) -> list[dict]:
    """Return the active product's brief-failure rows as plain dicts, most-recent first.

    Council #8: scoped to one instrument on the shared spine — ``None`` resolves
    to the active product's root symbol (the same value ``record_brief_failure``
    stamps), so a GC weekly recap never aggregates ES/NQ failures.
    """
    from datetime import timedelta

    now = datetime.now(timezone.utc)
    until_ts = until or now
    since_ts = since or (now - timedelta(hours=24))

    if not bd_ready():
        bd_degraded("list_brief_failures")
        return []
    resolved_instrument = instrument or get_active_product().root_symbol
    async with get_bd_session() as db:
        stmt = select(BriefFailureModel).where(
            BriefFailureModel.instrument == resolved_instrument,
            BriefFailureModel.created_at >= since_ts,
            BriefFailureModel.created_at <= until_ts,
        )
        if failure_source is not None:
            stmt = stmt.where(BriefFailureModel.failure_source == failure_source)
        rows = (
            (
                await db.execute(
                    stmt.order_by(BriefFailureModel.created_at.desc()).limit(
                        max(1, int(limit))
                    )
                )
            )
            .scalars()
            .all()
        )
        return [_row_to_dict(r) for r in rows]


def _row_to_dict(row: BriefFailureModel) -> dict:
    return {
        "id": row.id,
        "instrument": row.instrument,
        "created_at": row.created_at,
        "failure_source": row.failure_source,
        "trigger_source": row.trigger_source,
        "failure_reason": row.failure_reason,
        "error_class": row.error_class,
        "error_message": row.error_message,
        "provider_attempted": row.provider_attempted,
        "chain_length": row.chain_length,
        "is_macro_stage": row.is_macro_stage,
    }
