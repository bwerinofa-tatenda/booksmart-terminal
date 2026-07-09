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
) -> dict[str, Any]:
    """Aggregate the signal-lifecycle stream over ``[since, until]``.

    Returns a dict with shape::

        {
          "since": iso8601 str,
          "until": iso8601 str,
          "total": int,                       # total transition rows in window
          "update_type_counts": {TYPE: int},  # only types that occurred
          "mean_time_to_first_target_by_tier": {tier: seconds},
        }

    ``mean_time_to_first_target_by_tier`` averages ``ts - signals.generated_at``
    over first-target hits (``TARGET_HIT`` with ``target_index == 0``) joined to
    ``signals`` by ``signal_id == signal_code``, grouped by the signal's
    confidence tier. Tiers with no computable data are omitted.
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
