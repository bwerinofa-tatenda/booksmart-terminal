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


async def _seed(bd, *, signal_code, tier, generated_at, events, instrument="GCM6"):
    """Insert one signal row + its lifecycle events."""
    async with bd.get_bd_session() as db:
        db.add(
            BdSignalModel(
                instrument=instrument,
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
                    instrument=instrument,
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
async def test_the_transition_counts_are_this_product_s_own(bd_session):
    """Each product runs its own bot, so /signal_stats on GC must not count NQ.

    Measured on production 2026-09-01: 304 events over four contracts, all of
    them reachable by an unscoped window.
    """
    await _seed(
        bd_session,
        signal_code="140626NY0020",
        tier="HIGH",
        generated_at=_T0,
        events=[("CONFIRMATION", None, _T0 + timedelta(seconds=30))],
    )
    await _seed(
        bd_session,
        signal_code="140626NY0021",
        tier="HIGH",
        generated_at=_T0,
        events=[("STOP_HIT", None, _T0 + timedelta(seconds=30))],
        instrument="NQU6",
    )

    summary = await summarize_signal_events(
        since=_T0 - timedelta(hours=1), until=_T0 + timedelta(hours=1)
    )

    assert summary["total"] == 1
    assert summary["update_type_counts"] == {"CONFIRMATION": 1}


@pytest.mark.asyncio
async def test_a_colliding_code_does_not_import_a_sibling_s_tier(bd_session):
    """The join key is the signal code, which carries no product component.

    A per-product sequence is deliberate, so the same code exists on GC, ES and
    NQ in one session. Unscoped, GC's event finds the ES row too and reports a
    tier no GC signal was issued at.
    """
    await _seed(
        bd_session,
        signal_code="140626NY0030",
        tier="HIGH",
        generated_at=_T0,
        events=[("TARGET_HIT", 0, _T0 + timedelta(seconds=120))],
    )
    await _seed(
        bd_session,
        signal_code="140626NY0030",
        tier="LOW",
        generated_at=_T0,
        events=[],
        instrument="ESU6",
    )

    summary = await summarize_signal_events(
        since=_T0 - timedelta(hours=1), until=_T0 + timedelta(hours=1)
    )

    assert set(summary["mean_time_to_first_target_by_tier"]) == {"HIGH"}


@pytest.mark.asyncio
async def test_a_colliding_code_does_not_corrupt_the_tier_it_shares(bd_session):
    """The sharper half of the arm above, and the one the tier-set check misses.

    When the sibling row carries the same tier there is no extra key to notice:
    its generated_at is simply averaged in, so the mean is wrong rather than
    over-populated. Measured on production 2026-09-01: 70 first-target events
    fan out to 116 join rows and 46 of those pair across products.
    """
    await _seed(
        bd_session,
        signal_code="140626NY0040",
        tier="HIGH",
        generated_at=_T0,
        events=[("TARGET_HIT", 0, _T0 + timedelta(seconds=120))],
    )
    await _seed(
        bd_session,
        signal_code="140626NY0040",
        tier="HIGH",
        generated_at=_T0 - timedelta(seconds=600),
        events=[],
        instrument="ESU6",
    )

    summary = await summarize_signal_events(
        since=_T0 - timedelta(hours=1), until=_T0 + timedelta(hours=1)
    )

    ttft = summary["mean_time_to_first_target_by_tier"]
    assert ttft["HIGH"] == pytest.approx(120.0)


@pytest.mark.asyncio
async def test_an_explicit_instrument_overrides_the_active_product(bd_session):
    """The parameter every sibling reader carries, and no shipped caller passes.

    A threaded-but-ignored argument is invisible while the only caller relies on
    the default, so the arm exists to keep the mutation pass able to see it. It
    asserts on the join as well as the window because the two scopes take the
    argument separately, and a mutation pass showed the join's dropping it while
    the window's held.
    """
    await _seed(
        bd_session,
        signal_code="140626NY0050",
        tier="HIGH",
        generated_at=_T0,
        events=[],
    )
    await _seed(
        bd_session,
        signal_code="140626NY0050",
        tier="LOW",
        generated_at=_T0,
        events=[("TARGET_HIT", 0, _T0 + timedelta(seconds=90))],
        instrument="NQU6",
    )

    summary = await summarize_signal_events(
        since=_T0 - timedelta(hours=1),
        until=_T0 + timedelta(hours=1),
        instrument="NQ",
    )

    assert summary["update_type_counts"] == {"TARGET_HIT": 1}
    assert summary["mean_time_to_first_target_by_tier"] == {"LOW": pytest.approx(90.0)}


@pytest.mark.asyncio
async def test_summarize_signal_events_empty_window(bd_session):
    summary = await summarize_signal_events(
        since=_T0, until=_T0 + timedelta(hours=1)
    )
    assert summary["total"] == 0
    assert summary["update_type_counts"] == {}
    assert summary["mean_time_to_first_target_by_tier"] == {}
