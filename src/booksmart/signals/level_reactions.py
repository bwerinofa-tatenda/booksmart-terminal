"""Persistence for terminal level-reaction scenarios (signal_lab calibration).

The :class:`~booksmart.indicators.liquidity.level_reaction.LevelReactionMonitor`
classifies what the order book does when price reaches a high-resting-order
level. On a *terminal* transition (an ``S*`` scenario — ``S1_CONFIRMED`` /
``S2_CONFIRMED`` / ``S3_CONFIRMED`` / ``S4_BALANCE`` / ``S6_PHANTOM``) the
integrator persists one row here via :func:`record_level_reaction`.

This table is the prior-calibration source for signal_lab (spec 2.6): how often
a Tier-A support actually rejects (S1) versus traps (S3) versus breaks (S2),
bucketed by tier / block size / distance. Rows live in the ``booksmart_data``
schema (``LevelReactionModel``) and the async writer is best-effort — it never
raises (instrumentation must never break the pipeline it instruments).
"""

from __future__ import annotations

import json
import logging
from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from ..core.booksmart_data import bd_degraded, bd_ready, get_bd_session
from ..core.booksmart_data_models import LevelReactionModel

if TYPE_CHECKING:
    from ..core.types import LevelReactionEvent

logger = logging.getLogger(__name__)


async def record_level_reaction(
    event: "LevelReactionEvent",
    signal_id: int | None = None,
) -> None:
    """Persist one level-reaction event. Best-effort — never raises.

    The integrator calls this only for terminal scenarios, but the function
    writes whatever event it is handed (no scenario filtering here). Failure to
    write the row is logged and swallowed: instrumentation must never break the
    pipeline it instruments.
    """
    try:
        # Normalise to a JSON-safe object up front so a non-serialisable
        # discriminator reading degrades ``evidence`` to NULL rather than losing
        # the whole row (the ``evidence_json`` column is JSONB).
        evidence = json.loads(json.dumps(event.evidence, default=str))
    except (TypeError, ValueError):
        logger.warning("level_reactions.evidence_serialise_failed", exc_info=True)
        evidence = None

    source_tags = event.source_tags
    source_tags_json = json.dumps(source_tags) if source_tags else None

    if not bd_ready():
        bd_degraded("record_level_reaction")
        return
    try:
        async with get_bd_session() as db:
            row = LevelReactionModel(
                created_at=datetime.now(timezone.utc),
                instrument=event.instrument,
                price=event.price,
                role=event.role,
                tier=event.tier,
                state=event.state,
                scenario=event.scenario,
                confidence=event.confidence,
                block_size=event.block_size,
                block_age_s=event.block_age_s,
                distance_ticks=event.distance_ticks,
                evidence_json=evidence,
                signal_id=signal_id,
                source_tags=source_tags_json,
                horizon=event.horizon,
                level_age_days=event.level_age_days,
            )
            db.add(row)
            await db.flush()
            reaction_id = row.id
        logger.debug(
            "level_reactions.recorded",
            extra={
                "reaction_id": reaction_id,
                "scenario": event.scenario,
                "instrument": event.instrument,
                "price": event.price,
                "tier": event.tier,
            },
        )
    except Exception:
        logger.exception(
            "level_reactions.record_failed scenario=%s price=%s",
            event.scenario,
            event.price,
        )


async def list_level_reactions(
    *,
    since: datetime | None = None,
    scenario: str | None = None,
    limit: int = 500,
) -> list[dict[str, Any]]:
    """Read level-reaction rows, ordered most-recent-first.

    signal_lab parity reader. ``since`` defaults to "last 7 days". ``evidence``
    is read back from the ``evidence_json`` JSONB column; a row with no evidence
    yields ``evidence={}``.
    """
    since_ts = since or (datetime.now(timezone.utc) - timedelta(days=7))

    if not bd_ready():
        bd_degraded("list_level_reactions")
        return []
    async with get_bd_session() as db:
        stmt = select(LevelReactionModel).where(
            LevelReactionModel.created_at >= since_ts,
        )
        if scenario is not None:
            stmt = stmt.where(LevelReactionModel.scenario == scenario)
        rows = (
            (
                await db.execute(
                    stmt.order_by(LevelReactionModel.created_at.desc()).limit(
                        max(1, int(limit))
                    )
                )
            )
            .scalars()
            .all()
        )
        return [_row_to_dict(r) for r in rows]


def _row_to_dict(row: LevelReactionModel) -> dict[str, Any]:
    evidence = row.evidence_json if row.evidence_json is not None else {}
    try:
        source_tags = json.loads(row.source_tags) if row.source_tags else None
    except (TypeError, ValueError):
        source_tags = None
    return {
        "id": row.id,
        "created_at": row.created_at,
        "instrument": row.instrument,
        "price": row.price,
        "role": row.role,
        "tier": row.tier,
        "state": row.state,
        "scenario": row.scenario,
        "confidence": row.confidence,
        "block_size": row.block_size,
        "block_age_s": row.block_age_s,
        "distance_ticks": row.distance_ticks,
        "evidence": evidence,
        "signal_id": row.signal_id,
        "source_tags": source_tags,
        "horizon": row.horizon,
        "level_age_days": row.level_age_days,
    }
