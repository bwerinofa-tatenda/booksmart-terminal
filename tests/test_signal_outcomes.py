"""Phase 7 — the committed reader over the ``signal_events`` lifecycle stream.

``summarize_signal_events`` aggregates transition counts over a window and, by
joining ``signal_events`` to ``signals`` on ``signal_id`` = ``signal_code``,
computes the mean time-to-first-target per confidence tier where computable.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.booksmart_data_models import BdSignalModel, SignalEventModel
from booksmart.signals.outcomes import summarize_signal_events

_T0 = datetime(2026, 6, 14, 12, 0, tzinfo=timezone.utc)


async def _seed(bd, *, signal_code, tier, generated_at, events):
    """Insert one signal row + its lifecycle events."""
    async with bd.get_bd_session() as db:
        db.add(
            BdSignalModel(
                instrument="GCM6",
                signal_type="LONG",
                confidence=tier,
                trigger="S1",
                signal_code=signal_code,
                payload={"id": signal_code},
                generated_at=generated_at,
            )
        )
        for update_type, target_index, ts in events:
            db.add(
                SignalEventModel(
                    ts=ts,
                    signal_id=signal_code,
                    update_type=update_type,
                    target_index=target_index,
                    instrument="GCM6",
                    signal_type="LONG",
                    confidence=tier,
                )
            )


@pytest.mark.asyncio
async def test_summarize_signal_events_counts_by_update_type(bd_session):
    await _seed(
        bd_session,
        signal_code="140626NY0001",
        tier="HIGH",
        generated_at=_T0,
        events=[
            ("CONFIRMATION", None, _T0 + timedelta(seconds=30)),
            ("TARGET_HIT", 0, _T0 + timedelta(minutes=2)),
            ("TARGET_HIT", 1, _T0 + timedelta(minutes=5)),
        ],
    )
    await _seed(
        bd_session,
        signal_code="140626NY0002",
        tier="MEDIUM",
        generated_at=_T0,
        events=[("STOP_HIT", None, _T0 + timedelta(minutes=1))],
    )

    summary = await summarize_signal_events(
        since=_T0 - timedelta(hours=1), until=_T0 + timedelta(hours=1)
    )

    assert summary["total"] == 4
    assert summary["update_type_counts"] == {
        "CONFIRMATION": 1,
        "TARGET_HIT": 2,
        "STOP_HIT": 1,
    }


@pytest.mark.asyncio
async def test_summarize_signal_events_mean_time_to_first_target_by_tier(bd_session):
    # Two HIGH signals hit first target at +120s and +240s ⇒ mean 180s.
    await _seed(
        bd_session,
        signal_code="140626NY0010",
        tier="HIGH",
        generated_at=_T0,
        events=[("TARGET_HIT", 0, _T0 + timedelta(seconds=120))],
    )
    await _seed(
        bd_session,
        signal_code="140626NY0011",
        tier="HIGH",
        generated_at=_T0,
        events=[("TARGET_HIT", 0, _T0 + timedelta(seconds=240))],
    )
    # A MEDIUM signal hits first target at +60s.
    await _seed(
        bd_session,
        signal_code="140626NY0012",
        tier="MEDIUM",
        generated_at=_T0,
        events=[("TARGET_HIT", 0, _T0 + timedelta(seconds=60))],
    )

    summary = await summarize_signal_events(
        since=_T0 - timedelta(hours=1), until=_T0 + timedelta(hours=1)
    )

    ttft = summary["mean_time_to_first_target_by_tier"]
    assert ttft["HIGH"] == pytest.approx(180.0)
    assert ttft["MEDIUM"] == pytest.approx(60.0)


@pytest.mark.asyncio
async def test_summarize_signal_events_empty_window(bd_session):
    summary = await summarize_signal_events(
        since=_T0, until=_T0 + timedelta(hours=1)
    )
    assert summary["total"] == 0
    assert summary["update_type_counts"] == {}
    assert summary["mean_time_to_first_target_by_tier"] == {}
