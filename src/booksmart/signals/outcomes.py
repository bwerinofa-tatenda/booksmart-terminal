"""Committed reader over the ``signal_events`` lifecycle stream.

``signal_events`` records one row per signal-lifecycle transition
(CONFIRMATION / INVALIDATION / TARGET_HIT / STOP_HIT / REVERSED), written by
``main._persist_signal_event`` on every ``SignalUpdated``. This module is its
``/signal_stats`` reader: it aggregates the transition counts over a window and,
by joining ``signal_events`` to ``signals`` on the human-readable signal code,
computes the mean time-to-first-target per confidence tier where the data
supports it. The offline outcome-calibration CLI (``signal_lab``) is the second
consumer of the same table.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import func, select

from ..core.booksmart_data import bd_degraded, bd_ready, get_bd_session
from ..core.booksmart_data_models import BdSignalModel, SignalEventModel
from .product_scope import product_scope

logger = logging.getLogger(__name__)


# Lifecycle transition sentinels (mirrors SignalUpdated.update_type).
UPDATE_TYPES: tuple[str, ...] = (
    "CONFIRMATION",
    "INVALIDATION",
    "TARGET_HIT",
    "STOP_HIT",
    "REVERSED",
)


def _empty_summary(since_ts: datetime, until_ts: datetime) -> dict[str, Any]:
    return {
        "since": since_ts.isoformat(),
        "until": until_ts.isoformat(),
        "total": 0,
        "update_type_counts": {},
        "mean_time_to_first_target_by_tier": {},
    }


async def summarize_signal_events(
    since: datetime | None = None,
    until: datetime | None = None,
    instrument: str | None = None,
) -> dict[str, Any]:
    """Aggregate the signal-lifecycle stream over ``[since, until]``.

    Returns ``since``/``until`` (iso8601), ``total`` transition rows,
    ``update_type_counts`` (only types that occurred), and
    ``mean_time_to_first_target_by_tier``: ``ts - signals.generated_at``
    averaged over first-target hits (``TARGET_HIT``, ``target_index == 0``)
    joined to ``signals`` by ``signal_id == signal_code`` and grouped by
    confidence tier, omitting tiers with no computable data.

    Product-scoped on BOTH sides of the join, which is one predicate more than
    it looks like it needs. The event scope answers ``/signal_stats`` from this
    product's bot alone; the signal scope is what stops a code collision, since
    a per-product sequence puts the same code on three products and an event
    scoped correctly still finds a sibling's row through it.
    """
    now = datetime.now(timezone.utc)
    until_ts = until or now
    since_ts = since or (now - timedelta(hours=24))

    if not bd_ready():
        bd_degraded("summarize_signal_events")
        return _empty_summary(since_ts, until_ts)

    window = [
        SignalEventModel.ts >= since_ts,
        SignalEventModel.ts <= until_ts,
        *product_scope(SignalEventModel.instrument, instrument),
    ]

    async with get_bd_session() as db:
        count_rows = (
            await db.execute(
                select(SignalEventModel.update_type, func.count(SignalEventModel.id))
                .where(*window)
                .group_by(SignalEventModel.update_type)
            )
        ).all()
        update_type_counts: dict[str, int] = {
            update_type: int(count)
            for update_type, count in count_rows
            if update_type is not None
        }

        ttft_rows = (
            await db.execute(
                select(
                    BdSignalModel.confidence,
                    SignalEventModel.ts,
                    BdSignalModel.generated_at,
                )
                .join(
                    BdSignalModel,
                    SignalEventModel.signal_id == BdSignalModel.signal_code,
                )
                .where(
                    *window,
                    *product_scope(BdSignalModel.instrument, instrument),
                    SignalEventModel.update_type == "TARGET_HIT",
                    SignalEventModel.target_index == 0,
                )
            )
        ).all()

    totals: dict[str, float] = {}
    counts: dict[str, int] = {}
    for tier, ts, generated_at in ttft_rows:
        if tier is None or ts is None or generated_at is None:
            continue
        seconds = (ts - generated_at).total_seconds()
        totals[tier] = totals.get(tier, 0.0) + seconds
        counts[tier] = counts.get(tier, 0) + 1
    mean_ttft = {tier: totals[tier] / counts[tier] for tier in totals}

    return {
        "since": since_ts.isoformat(),
        "until": until_ts.isoformat(),
        "total": sum(update_type_counts.values()),
        "update_type_counts": update_type_counts,
        "mean_time_to_first_target_by_tier": mean_ttft,
    }
