"""P7 step 1: the emission payload and the per-session budget.

An emission has no stop and no targets, because the episode row has no geometry
to build them from, so it must never join the live-signal lifecycle. That arm
runs the real ``load_active_signals`` predicate against a real store rather than
asserting the shape of a dict.

The budget bounds a burst rather than a day, and it is fitted to nothing: D433
measured zero emissions at the shipped threshold.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from booksmart.episodes.emission import EpisodeEmitter
from structlog.testing import capture_logs

from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict
from booksmart.episodes.ledger import BiasLedger

# 14:00Z is inside NEW_YORK and the source-tz date is the 25th. The codes below
# are literals rather than recomputations, which would only prove the code
# agrees with itself.
T0 = datetime(2026, 8, 25, 14, 0, 0, tzinfo=timezone.utc)


def _event(
    side: str = "LONG",
    *,
    resolved_at: datetime = T0,
    episode_type: str = "STOP_RUN_RECLAIM",
) -> EpisodeEvent:
    return EpisodeEvent(
        episode_type=episode_type,
        instrument="GCZ6",
        side=side,
        level_price=3408.0,
        verdict=EpisodeVerdict.PROMOTED,
        opened_at=resolved_at - timedelta(minutes=5),
        resolved_at=resolved_at,
        session_bucket="NEW_YORK",
        instant_regime="TRENDING_LONG",
        confirmed_regime="TRENDING_LONG",
    )


def _armed(at: datetime = T0) -> tuple[BiasLedger, object, EpisodeEvent]:
    """A ledger carrying enough evidence for the gate to arm at `at`.

    Six STOP_RUN_RECLAIM promotions at 0.10 each put the long case exactly on
    the 0.60 threshold, and the last of them is the fresh confirmation. Built
    through the real ledger rather than by constructing an EmissionDecision, so
    the emitter is exercised against a decision the gate actually produced.
    """
    ledger = BiasLedger("GCZ6")
    event = _event(resolved_at=at)
    for _ in range(6):
        ledger.observe(event)
    decision = ledger.emission_check("LONG", at, enabled=True)
    assert decision.emit, "fixture must arm the gate"
    return ledger, decision, event


def test_an_armed_decision_builds_the_first_code_of_its_killzone():
    _, decision, event = _armed()
    emitter = EpisodeEmitter("GCZ6")

    emission = emitter.build(decision, event)

    assert emission is not None
    assert emission.code == "EP250826NY1"
    assert emission.side == "LONG"
    assert emission.level_price == 3408.0


def test_the_sequence_runs_on_within_a_killzone_and_restarts_in_the_next():
    emitter = EpisodeEmitter("GCZ6")
    first = emitter.build(*_armed()[1:])
    second = emitter.build(*_armed(T0 + timedelta(minutes=1))[1:])
    # 09:00Z the next day is LONDON, so both the abbreviation and the counter
    # move. A counter that only reset on the date would keep this at 3.
    next_killzone = datetime(2026, 8, 26, 9, 0, 0, tzinfo=timezone.utc)
    third = emitter.build(*_armed(next_killzone)[1:])

    assert [e.code for e in (first, second, third)] == [
        "EP250826NY1",
        "EP250826NY2",
        "EP260826LON1",
    ]


def test_the_budget_refuses_past_the_cap_and_says_so():
    emitter = EpisodeEmitter("GCZ6", max_per_session=2)
    emitter.build(*_armed()[1:])
    emitter.build(*_armed(T0 + timedelta(minutes=1))[1:])

    with capture_logs() as logs:
        refused = emitter.build(*_armed(T0 + timedelta(minutes=2))[1:])

    assert refused is None
    # Loud, not debug: a silent cap and a quiet market look identical in the
    # record afterwards, which is the whole reason the cap is logged at all.
    (line,) = [e for e in logs if e["event"] == "episodes.emission_budget_spent"]
    assert line["log_level"] == "warning"
    assert line["instrument"] == "GCZ6"
    assert line["max_per_session"] == 2


async def test_the_payload_is_not_rehydrated_as_an_active_signal(bd_session):
    from booksmart.signals.repository import load_active_signals, save_signal

    _, decision, event = _armed()
    emission = EpisodeEmitter("GCZ6").build(decision, event)
    assert emission is not None

    await save_signal(emission.to_signal())

    # The real predicate, not a description of it: signal_type is LONG here, so
    # the ONLY thing keeping this row out of the lifecycle is the absent status.
    assert await load_active_signals(instrument="GCZ6") == []


def test_building_from_a_decision_that_did_not_arm_is_refused():
    ledger = BiasLedger("GCZ6")
    event = _event()
    ledger.observe(event)
    decision = ledger.emission_check("LONG", T0, enabled=True)
    assert not decision.emit

    with pytest.raises(ValueError):
        EpisodeEmitter("GCZ6").build(decision, event)
