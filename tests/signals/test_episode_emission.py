"""P7 step 1: the emission payload and the per-session budget.

An emission has no stop and no targets, because the episode row has no geometry
to build them from, so it must never join the live-signal lifecycle. That arm
runs the real ``load_active_signals`` predicate against a real store rather than
asserting the shape of a dict.

The budget bounds a burst rather than a day, and it is fitted to nothing: D433
measured zero emissions at the shipped threshold.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timedelta, timezone

import pytest
from structlog.testing import capture_logs

from booksmart.core.event_bus import EventBus
from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict
from booksmart.episodes.ledger import BiasLedger, EpisodeArmed, LedgerConfig
from booksmart.signals.episode_emission import (
    EpisodeEmission,
    EpisodeEmissionService,
    EpisodeEmitter,
)

# 14:00Z is inside NEW_YORK and the source-tz date is the 25th. The codes below
# are literals rather than recomputations, which would only prove the code
# agrees with itself.
T0 = datetime(2026, 8, 25, 14, 0, 0, tzinfo=timezone.utc)

# 21:30Z is an hour into SYDNEY, which runs 21:00-24:00Z. The source tz is
# UTC+2, so its calendar date rolls at 22:00Z, one hour in and two hours before
# the session ends.
SYD = datetime(2026, 8, 27, 21, 30, 0, tzinfo=timezone.utc)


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


def _armed(at: datetime = T0):
    """A decision the real gate armed at `at`.

    Six STOP_RUN_RECLAIM promotions at 0.10 each put the long case exactly on
    the 0.60 threshold, and the last of them is the fresh confirmation. Driven
    through the ledger rather than by constructing an EmissionDecision by hand,
    so the emitter meets a decision the gate actually produced.
    """
    ledger = BiasLedger("GCZ6")
    for _ in range(6):
        ledger.observe(_event(resolved_at=at))
    decision = ledger.emission_check("LONG", at, enabled=True)
    assert decision.emit, "fixture must arm the gate"
    return decision


def test_an_armed_decision_builds_the_first_code_of_its_killzone():
    emission = EpisodeEmitter("GCZ6").build(_armed())

    assert emission is not None
    assert emission.code == "EP250826NY1"
    assert emission.side == "LONG"
    assert emission.level_price == 3408.0


def test_the_sequence_runs_on_within_a_killzone_and_restarts_in_the_next():
    emitter = EpisodeEmitter("GCZ6")
    next_kz = datetime(2026, 8, 26, 9, 0, 0, tzinfo=timezone.utc)
    first = emitter.build(_armed(), issued=0)
    second = emitter.build(_armed(T0 + timedelta(minutes=1)), issued=1)
    third = emitter.build(_armed(next_kz), issued=0)

    assert [e.code for e in (first, second, third)] == [
        "EP250826NY1",
        "EP250826NY2",
        "EP260826LON1",
    ]
    # 09:00Z the next day is LONDON, so the PREFIX moves. That is what restarts
    # the sequence now the count is per-prefix: the caller counts rows under a
    # prefix the next killzone has not written yet (P7-1).
    assert emitter.session_prefix(T0) == "EP250826NY"
    assert emitter.session_prefix(next_kz) == "EP260826LON"


def test_one_sydney_occurrence_keeps_one_prefix_across_the_date_roll():
    """The prefix names a session OCCURRENCE, so it is dated at that start.

    Dating it at the emission instant splits SYDNEY in two at 22:00Z, which
    refills the budget with two hours of the session still to run. The third
    arm is the other half of the same defect and is what stops the fix
    overshooting: today the tail of one Sydney and the head of the next SHARE
    a prefix 21 hours apart, so the next session opens with its budget already
    partly spent by yesterday's.
    """
    emitter = EpisodeEmitter("GCZ6")

    assert emitter.session_prefix(SYD) == "EP270826SYD"
    assert emitter.session_prefix(SYD + timedelta(hours=1)) == "EP270826SYD"
    assert emitter.session_prefix(SYD + timedelta(days=1)) == "EP280826SYD"


def test_the_budget_refuses_past_the_cap_and_says_so():
    emitter = EpisodeEmitter("GCZ6", max_per_session=2)

    # Both sides of the boundary. A cap asserted only well past it does not pin
    # where it IS, so the admitted arm is the half that catches an off-by-one.
    assert emitter.build(_armed(T0 + timedelta(minutes=1)), issued=1) is not None

    with capture_logs() as logs:
        refused = emitter.build(_armed(T0 + timedelta(minutes=2)), issued=2)

    assert refused is None
    # Loud, not debug: a silent cap and a quiet market look identical in the
    # record afterwards, which is the whole reason the cap is logged at all.
    (line,) = [e for e in logs if e["event"] == "episodes.emission_budget_spent"]
    assert line["log_level"] == "warning"
    assert line["instrument"] == "GCZ6"
    assert line["max_per_session"] == 2


def test_the_stored_instrument_is_the_exchange_qualified_form():
    """The two layers use different conventions and the payload is the seam.

    EI-4 counted 3 bare rows against 35 qualified for GC and 3 against 29 for
    NQ, so a consumer filtering on the qualified form drops every episode
    emission silently. Normalised here rather than upstream: the episode rows
    are internally consistent on the bare form, and rewriting them would move
    every row this sprint's replay is computed from.

    Display is unaffected, which is why this is a coding call and not a wording
    one. `_resolve_instrument_label` splits the suffix off before rendering, so
    the trader's header reads GCZ6 either way.
    """
    emission = EpisodeEmitter("GCZ6").build(_armed())
    assert emission is not None

    assert emission.to_signal()["instrument"] == "GCZ6:COMEX"


def test_the_exchange_is_looked_up_per_product_not_assumed():
    """Two of the three products are not on COMEX, so a constant would file
    every ES and NQ emission under an exchange it does not trade on."""
    emission = EpisodeEmitter("ESZ6").build(_armed())
    assert emission is not None

    assert emission.to_signal()["instrument"] == "ESZ6:CME"


def test_a_symbol_that_already_carries_a_suffix_is_not_suffixed_twice():
    """The roll builds the qualified form (`f"{new}:{exchange}"`) and hands the
    runner the bare half of it, so the two forms travel together here. A
    normaliser that only appends turns one wrong call site into GCZ6:COMEX:COMEX,
    which no lookup matches and no log line makes obvious."""
    emission = EpisodeEmitter("GCZ6:COMEX").build(_armed())
    assert emission is not None

    assert emission.to_signal()["instrument"] == "GCZ6:COMEX"


def test_the_emission_label_itself_stays_bare():
    """The other half of the boundary, and the half nothing held: a mutant that
    qualified the label passed the whole suite (council M26). The pair is
    asserted together because either alone reads as a preference about one
    string, and the two together say where the boundary is.
    """
    emission = EpisodeEmitter("GCZ6").build(_armed())
    assert emission is not None

    assert emission.instrument == "GCZ6"
    assert emission.to_signal()["instrument"] == "GCZ6:COMEX"


async def test_the_payload_is_not_rehydrated_as_an_active_signal(bd_session):
    from booksmart.signals.repository import load_active_signals, save_signal

    emission = EpisodeEmitter("GCZ6").build(_armed())
    assert emission is not None

    await save_signal(emission.to_signal())

    # The real predicate, not a description of it: signal_type is LONG here, so
    # the ONLY thing keeping this row out of the lifecycle is the absent status.
    assert await load_active_signals(instrument="GCZ6") == []


async def test_the_same_payload_with_an_active_status_would_be_rehydrated(bd_session):
    """The control for the arm above, and it is not decoration.

    Without it ``== []`` also passes on an empty table, a wrong instrument scope
    or a query that raised and was swallowed, none of which say anything about
    the payload.
    """
    from booksmart.signals.repository import load_active_signals, save_signal

    emission = EpisodeEmitter("GCZ6").build(_armed())
    assert emission is not None

    await save_signal({**emission.to_signal(), "status": "ACTIVE"})

    rehydrated = await load_active_signals(instrument="GCZ6")
    assert [p["id"] for p in rehydrated] == ["EP250826NY1"]


AI_CODE = "250826LON3"


async def _insert_ai_signal(bd_session, code: str, at: datetime, *, coded: bool = True) -> None:
    """Insert one AI row directly, so its ``generated_at`` is deterministic.

    ``save_signal`` stamps ``datetime.now``, and consecutive calls TIE on this
    host: the clock is coarser than two inserts, so a fixture ordered by
    insertion alone would be flaky rather than merely slow. ``coded=False`` is
    the pre-code legacy shape, whose payload carries an id and whose column
    does not.
    """
    from booksmart.core.booksmart_data_models import BdSignalModel

    async with bd_session.get_bd_session() as db:
        db.add(
            BdSignalModel(
                instrument="GCZ6",
                signal_type="LONG",
                confidence="HIGH",
                trigger=None,
                signal_code=code if coded else None,
                payload={"id": code, "instrument": "GCZ6", "signal_type": "LONG"},
                generated_at=at,
            )
        )


async def _newest_code(bd_session) -> str | None:
    from sqlalchemy import select

    from booksmart.core.booksmart_data_models import BdSignalModel

    async with bd_session.get_bd_session() as db:
        return (
            (
                await db.execute(
                    select(BdSignalModel.signal_code).order_by(
                        BdSignalModel.generated_at.desc()
                    )
                )
            )
            .scalars()
            .first()
        )


async def test_the_payload_is_not_taken_as_the_cooldown_anchor(bd_session):
    """An emission must not become the directional cooldown's anchor.

    ``_rehydrate_directional_cooldown`` anchors on the newest row, and the
    payload is confidence LOW, which ranks below every AI signal. So on a
    restart it BOTH over-suppresses a later LOW on the same side and loses the
    genuine anchor on the other. Both halves and the blast radius: D458.
    """
    from booksmart.signals.repository import get_latest_signal, save_signal

    emission = EpisodeEmitter("GCZ6").build(_armed())
    assert emission is not None

    await _insert_ai_signal(bd_session, AI_CODE, T0 - timedelta(hours=4))
    await save_signal(emission.to_signal())

    # The EP row must genuinely be the newest, or the arm below passes on an
    # ordering accident and pins nothing.
    assert await _newest_code(bd_session) == emission.code

    latest = await get_latest_signal(instrument="GCZ6")
    assert latest is not None
    assert latest["payload"]["id"] == AI_CODE


async def test_the_same_payload_without_the_prefix_would_be_the_anchor(bd_session):
    """The control, and it pins the discriminator to the PREFIX.

    Without it the arm above also passes on a filter keyed on confidence, on
    the ``episode_emission`` payload key, or on anything else the emission
    happens to carry, none of which is what was asked for.
    """
    from booksmart.signals.repository import get_latest_signal, save_signal

    emission = EpisodeEmitter("GCZ6").build(_armed())
    assert emission is not None

    await _insert_ai_signal(bd_session, AI_CODE, T0 - timedelta(hours=4))
    await save_signal({**emission.to_signal(), "id": emission.code.removeprefix("EP")})

    latest = await get_latest_signal(instrument="GCZ6")
    assert latest is not None
    assert latest["payload"]["id"] == "250826NY1"


async def test_a_legacy_row_carrying_no_code_is_still_eligible(bd_session):
    """The NULL arm of the filter, which is load-bearing rather than defensive.

    ``signal_code`` is nullable and pre-code AI rows carry none. In SQL
    ``NOT (NULL LIKE 'EP%')`` is NULL, so a bare negation drops exactly the
    history the cooldown most needs and leaves it anchored on nothing. The
    mutation pass asked for this arm: dropping the NULL limb passed every other
    one. D458.
    """
    from booksmart.signals.repository import get_latest_signal, save_signal

    emission = EpisodeEmitter("GCZ6").build(_armed())
    assert emission is not None

    await _insert_ai_signal(bd_session, AI_CODE, T0 - timedelta(hours=4), coded=False)
    await save_signal(emission.to_signal())

    latest = await get_latest_signal(instrument="GCZ6")
    assert latest is not None
    assert latest["payload"]["id"] == AI_CODE


def _armed_event(at: datetime = T0) -> EpisodeArmed:
    return EpisodeArmed(
        instrument="GCZ6", decision=_armed(at), changelog="long case 0.60, up from 0.50"
    )


async def test_an_armed_event_is_persisted_as_a_signal(bd_session):
    from booksmart.signals.repository import get_signal_by_code

    bus = EventBus()
    EpisodeEmissionService(max_per_session=3).subscribe(bus)

    # Built outside the capture: the fixture drives a real ledger, whose own
    # `episodes.` lines would otherwise land in the list under test.
    event = _armed_event()
    with capture_logs() as logs:
        await bus.publish(event)

    stored = await get_signal_by_code("EP250826NY1", instrument="GCZ6")
    assert stored is not None
    assert stored["signal_type"] == "LONG"
    payload = stored["payload"]
    assert payload["episode_emission"] is True
    assert payload["level_price"] == 3408.0
    # The ledger's own line, carried through the bus rather than rebuilt here.
    assert payload["bias_reasoning"].startswith("long case 0.60, up from 0.50")
    # No delivery target is a quiet configuration, not a failing one.
    assert [e["event"] for e in logs if e["event"].startswith("episodes.")] == [
        "episodes.emission_saved"
    ]


async def test_the_budget_stops_the_fourth_of_a_killzone_reaching_the_store(
    bd_session, caplog
):
    """The cap is a delivery property, so it is asserted on the STORE.

    Asserting the emitter returned None would only restate its own unit test.
    What matters here is that nothing was written and nothing was sent, which
    is the same question P8 asks of the row count.

    The absent row alone cannot tell a held budget from a handler that crashed,
    because EventBus.publish catches and logs and both leave no row. The quiet
    log is what separates them.
    """
    from booksmart.signals.repository import get_signal_by_code

    bus = EventBus()
    EpisodeEmissionService(max_per_session=3).subscribe(bus)

    with caplog.at_level(logging.ERROR, logger="booksmart.core.event_bus"):
        for minute in range(4):
            await bus.publish(_armed_event(T0 + timedelta(minutes=minute)))

    assert await get_signal_by_code("EP250826NY3", instrument="GCZ6") is not None
    assert await get_signal_by_code("EP250826NY4", instrument="GCZ6") is None
    assert [r.getMessage() for r in caplog.records if r.levelno >= logging.ERROR] == []


async def test_each_product_gets_its_own_budget(bd_session):
    """Per PRODUCT, which is what the counter scopes on, and not per contract.

    This arm paired GCZ6 with GCZ7 and called them separate products. They are
    one product's successive contracts, so it pinned the roll defect instead of
    the property, and the roll now has its own arm below. The separation is
    shown against a real second product.

    The SECOND GCZ6 event is what makes the configured cap load-bearing: with
    one event per instrument, a service that ignored ``max_per_session`` and
    fell back to the shipped 3 would behave identically.
    """
    from booksmart.signals.repository import get_signal_by_code

    bus = EventBus()
    EpisodeEmissionService(max_per_session=1).subscribe(bus)

    await bus.publish(_armed_event())
    await bus.publish(_armed_event(T0 + timedelta(minutes=1)))
    await bus.publish(
        EpisodeArmed(instrument="ESZ6", decision=_armed(), changelog=None)
    )

    assert await get_signal_by_code("EP250826NY1", instrument="GCZ6") is not None
    assert await get_signal_by_code("EP250826NY2", instrument="GCZ6") is None
    assert await get_signal_by_code("EP250826NY1", instrument="ESZ6") is not None


async def test_a_roll_neither_refills_the_budget_nor_reissues_a_code(bd_session):
    """GCZ6 and GCZ7 are one product, so they share one session sequence.

    A code carries no product component and a product has one Telegram group,
    so a counter that restarted on the roll would send one code twice inside a
    killzone. ``product_scope``'s own docstring already states the rule the
    call site was breaking: the counter must not reset when the contract rolls.
    """
    from booksmart.signals.repository import get_signal_by_code

    bus = EventBus()
    EpisodeEmissionService(max_per_session=3).subscribe(bus)

    await bus.publish(_armed_event())
    await bus.publish(
        EpisodeArmed(
            instrument="GCZ7",
            decision=_armed(T0 + timedelta(minutes=1)),
            changelog=None,
        )
    )

    assert await get_signal_by_code("EP250826NY1", instrument="GCZ6") is not None
    assert await get_signal_by_code("EP250826NY2", instrument="GCZ7") is not None
    assert await get_signal_by_code("EP250826NY1", instrument="GCZ7") is None


async def test_the_sydney_budget_binds_across_the_date_roll(bd_session):
    """DE-15's cap is per session, and 22:00Z is not the end of one.

    Asserted on the STORE rather than on the prefix, because the cap is a
    delivery property: a refill at 22:00Z puts a fourth message of the same
    killzone on a phone, which is the thing the cap exists to stop. Arms sit
    both sides of the roll so a cap that only bound the first hour would still
    admit the fourth.
    """
    from booksmart.signals.repository import get_signal_by_code

    bus = EventBus()
    EpisodeEmissionService(max_per_session=3).subscribe(bus)

    for offset in (timedelta(0), timedelta(minutes=15), timedelta(hours=1), timedelta(hours=2)):
        await bus.publish(_armed_event(SYD + offset))

    assert await get_signal_by_code("EP270826SYD3", instrument="GCZ6") is not None
    assert await get_signal_by_code("EP270826SYD4", instrument="GCZ6") is None
    assert await get_signal_by_code("EP280826SYD1", instrument="GCZ6") is None


async def test_an_armed_event_reaches_delivery_only_once_it_is_stored(bd_session):
    """P7.3. The order is the assertion, not a comment about the order.

    A Telegram outage must not be able to cost the row P8 scores from, so the
    spy reads the store from inside the delivery call rather than after it.
    """
    from booksmart.signals.repository import get_signal_by_code

    delivered: list[dict] = []
    stored_when_delivered: list[object] = []

    async def deliver(payload: dict) -> None:
        delivered.append(payload)
        stored_when_delivered.append(
            await get_signal_by_code(payload["id"], instrument="GCZ6")
        )

    bus = EventBus()
    EpisodeEmissionService(max_per_session=3, deliver=deliver).subscribe(bus)

    await bus.publish(_armed_event())

    assert [p["id"] for p in delivered] == ["EP250826NY1"]
    assert delivered[0]["episode_emission"] is True
    assert stored_when_delivered[0] is not None


async def test_a_budgeted_emission_is_neither_stored_nor_sent(bd_session):
    """The cap has to bound the send as well as the row.

    Spending it inside the store and not inside the send would put the fourth
    message of a killzone on a phone with nothing behind it.
    """
    delivered: list[dict] = []

    async def deliver(payload: dict) -> None:
        delivered.append(payload)

    bus = EventBus()
    EpisodeEmissionService(max_per_session=1, deliver=deliver).subscribe(bus)

    await bus.publish(_armed_event())
    await bus.publish(_armed_event(T0 + timedelta(minutes=1)))

    assert [p["id"] for p in delivered] == ["EP250826NY1"]


async def test_two_killzones_of_one_date_do_not_share_a_sequence(bd_session):
    """The counter matches the WHOLE prefix, date and session together.

    Every other sequence arm here separates its killzones by date as well as
    by session, so a counter matching the date alone passes all of them and
    still merges London into New York on any single day.
    """
    from booksmart.signals.repository import get_signal_by_code

    bus = EventBus()
    EpisodeEmissionService(max_per_session=3).subscribe(bus)

    await bus.publish(_armed_event())
    await bus.publish(_armed_event(datetime(2026, 8, 25, 9, 0, tzinfo=timezone.utc)))

    assert await get_signal_by_code("EP250826NY1", instrument="GCZ6") is not None
    assert await get_signal_by_code("EP250826LON1", instrument="GCZ6") is not None


async def test_one_arm_writes_exactly_one_row(bd_session):
    """Counted, not fetched by code, which is what a duplicate insert defeats.

    ix_bd_signals_signal_code is not unique, so a second insert of the same
    code succeeds silently and get_signal_by_code still answers with one row.
    Only the count separates one write from two.
    """
    from sqlalchemy import func, select

    from booksmart.core.booksmart_data_models import BdSignalModel

    bus = EventBus()
    EpisodeEmissionService(max_per_session=3).subscribe(bus)

    await bus.publish(_armed_event())

    async with bd_session.get_bd_session() as db:
        rows = (await db.execute(select(func.count()).select_from(BdSignalModel))).scalar_one()

    assert rows == 1


async def test_the_payload_keeps_the_confirming_stamp_to_the_microsecond(bd_session):
    """confirming_at is the join key back into pattern_episodes.

    Every other fixture here stamps a whole second, so a truncating round trip
    is invisible to them and the join would miss the row it is meant to find.
    """
    from booksmart.signals.repository import get_signal_by_code

    at = T0 + timedelta(microseconds=123456)
    bus = EventBus()
    EpisodeEmissionService(max_per_session=3).subscribe(bus)

    await bus.publish(_armed_event(at))

    stored = await get_signal_by_code("EP250826NY1", instrument="GCZ6")
    assert stored is not None
    assert stored["payload"]["confirming_at"] == at.isoformat()


async def test_the_payload_names_the_episode_type_and_not_the_side(bd_session):
    """P7-8's header renders this field, so a side here reads as a type.

    LONG and STOP_RUN_RECLAIM are both plausible strings in that slot, and the
    fixture arms on a LONG STOP_RUN_RECLAIM, so nothing but this arm tells them
    apart.
    """
    from booksmart.signals.repository import get_signal_by_code

    bus = EventBus()
    EpisodeEmissionService(max_per_session=3).subscribe(bus)

    await bus.publish(_armed_event())

    stored = await get_signal_by_code("EP250826NY1", instrument="GCZ6")
    assert stored is not None
    assert stored["payload"]["episode_type"] == "STOP_RUN_RECLAIM"
    assert stored["signal_type"] == "LONG"


async def test_a_failed_count_stops_the_emission_rather_than_reissuing_code_one(
    bd_session, monkeypatch, caplog
):
    """The strict count, driven through the production path.

    A lenient count reads a failed query as an empty session and hands out code
    1 again, and save_signal opens its own transaction so nothing downstream
    refuses it. Broken at the session factory rather than by stubbing the
    counter, so the real strict branch is what runs.
    """
    from booksmart.signals import repository

    delivered: list[dict] = []

    async def deliver(payload: dict) -> None:
        delivered.append(payload)

    def _boom():
        raise RuntimeError("query failed")

    bus = EventBus()
    EpisodeEmissionService(max_per_session=3, deliver=deliver).subscribe(bus)

    monkeypatch.setattr(repository, "get_bd_session", _boom)
    with caplog.at_level(logging.ERROR, logger="booksmart.core.event_bus"):
        await bus.publish(_armed_event())
    monkeypatch.undo()

    assert delivered == []
    assert await repository.get_signal_by_code("EP250826NY1", instrument="GCZ6") is None
    # Loud, because a swallowed read error and a quiet market look identical in
    # the record afterwards. This is the arm that separates fail-closed from
    # fail-silent.
    assert [r.getMessage() for r in caplog.records if r.levelno >= logging.ERROR] != []


async def test_a_delivery_failure_does_not_cost_the_stored_row(bd_session, caplog):
    """Contained on purpose, so the containment is asserted rather than assumed.

    The row is already written when delivery runs, so there is nothing to roll
    back and an outage must not kill the subscriber. The arm asserts the
    episode layer's own failure key fired, not merely that nothing raised: a
    swallowed crash and a clean send are otherwise the same picture.
    """
    from booksmart.signals.repository import get_signal_by_code

    async def deliver(payload: dict) -> None:
        raise RuntimeError("telegram is down")

    bus = EventBus()
    EpisodeEmissionService(max_per_session=3, deliver=deliver).subscribe(bus)

    # Built outside the capture: the fixture drives a real ledger, whose own
    # `episodes.` lines would otherwise land in the list under test.
    event = _armed_event()
    with capture_logs() as logs:
        with caplog.at_level(logging.ERROR, logger="booksmart.core.event_bus"):
            await bus.publish(event)

    assert await get_signal_by_code("EP250826NY1", instrument="GCZ6") is not None
    assert [e["event"] for e in logs if e["event"].startswith("episodes.")] == [
        "episodes.emission_saved",
        "episodes.emission_delivery_failed",
    ]
    # This deliver is one plain callable, so there is no leg to name and the log
    # must say so. Without the arm the getattr default is free to invent one.
    assert [
        e.get("leg") for e in logs if e["event"] == "episodes.emission_delivery_failed"
    ] == [None]
    assert [r.getMessage() for r in caplog.records if r.levelno >= logging.ERROR] == []


def test_building_from_a_decision_that_did_not_arm_is_refused():
    ledger = BiasLedger("GCZ6")
    ledger.observe(_event())
    decision = ledger.emission_check("LONG", T0, enabled=True)
    assert not decision.emit

    with pytest.raises(ValueError):
        EpisodeEmitter("GCZ6").build(decision)


async def test_a_restart_neither_refills_the_budget_nor_reissues_a_code(bd_session):
    """P7-1. A fresh service against the same store is what a restart looks like.

    Asserted as a row COUNT because the two harms are one number: a refilled
    budget writes a third row, and a reset sequence writes it under a code that
    already exists on a non-unique index, so both show up here and neither shows
    up in a lookup by code.
    """
    from booksmart.signals.repository import count_signals_for_session

    bus = EventBus()
    EpisodeEmissionService(max_per_session=2).subscribe(bus)
    for minute in range(2):
        await bus.publish(_armed_event(T0 + timedelta(minutes=minute)))

    restarted = EventBus()
    EpisodeEmissionService(max_per_session=2).subscribe(restarted)
    await restarted.publish(_armed_event(T0 + timedelta(minutes=2)))

    assert await count_signals_for_session("EP250826NY", "GCZ6") == 2


async def test_a_store_that_cannot_persist_sends_nothing_to_the_trader(
    bd_session, monkeypatch
):
    """P7-2. The real degraded path, reached by making the store not ready.

    save_signal returns 0 rather than raising, so the delivery arm is what
    catches it. The emission_saved assertion is the other half: a line claiming
    a row that does not exist is what an operator would grep to confirm the
    path worked.
    """
    sent: list[dict] = []

    async def _spy(payload):
        sent.append(payload)

    bus = EventBus()
    EpisodeEmissionService(max_per_session=3, deliver=_spy).subscribe(bus)
    event = _armed_event()
    monkeypatch.setattr("booksmart.signals.repository.bd_ready", lambda: False)

    with capture_logs() as logs:
        await bus.publish(event)

    assert sent == []
    assert "episodes.emission_saved" not in [e["event"] for e in logs]


def _armed_after_its_confirmation(gap_s: int = 300):
    """A decision whose trigger is NOT its confirming episode.

    Eight promotions leave enough weight to clear 0.60 after the decay over
    `gap_s`, and 300s is inside the 900s freshness window, so the gate arms on a
    confirmation that is older than the evaluation. That divergence is the case
    a join on the triggering stamp gets wrong.
    """
    ledger = BiasLedger("GCZ6")
    for _ in range(8):
        ledger.observe(_event(resolved_at=T0))
    at = T0 + timedelta(seconds=gap_s)
    decision = ledger.emission_check("LONG", at, enabled=True)
    assert decision.emit, "fixture must arm the gate"
    assert decision.fresh_confirmation.at == T0
    return decision


async def test_the_row_carries_the_confirming_stamp_not_only_the_trigger(bd_session):
    """P7-3. The join key into pattern_episodes, as a field rather than prose.

    EvidenceContribution.at is filed from the episode's resolved_at, so this is
    what resolves the row back to exactly one episode. Without it the only link
    is confirming_age_s inside bias_reasoning, rounded to a whole second and
    embedded in a sentence, which the plan names as a defect.
    """
    from booksmart.signals.repository import get_signal_by_code

    bus = EventBus()
    EpisodeEmissionService(max_per_session=3).subscribe(bus)
    event = EpisodeArmed(
        instrument="GCZ6",
        decision=_armed_after_its_confirmation(),
        changelog="long case 0.71, up from 0.60",
    )

    await bus.publish(event)

    stored = await get_signal_by_code("EP250826NY1", instrument="GCZ6")
    assert stored is not None
    payload = stored["payload"]
    assert payload["confirming_at"] == T0.isoformat()
    assert payload["timestamp"] != payload["confirming_at"]


async def test_two_arms_in_flight_are_not_given_the_same_code(bd_session):
    """The count and the insert are one allocation, not two awaits.

    `_record` walks a list of resolved episodes synchronously into `_arm`, and
    `publish_sync` is `create_task` with nothing awaiting it, so two arms of one
    detector pass reach `on_armed` concurrently. Each awaits the count before it
    saves, so both can read the same number and build the same code. The index
    on `signal_code` is not unique, so the second insert succeeds and the trader
    is sent one code twice.

    `gather` is the honest reproduction of that: it interleaves at exactly the
    awaits the live bus interleaves at, without needing a second event loop.
    """
    from sqlalchemy import select

    from booksmart.core.booksmart_data_models import BdSignalModel

    service = EpisodeEmissionService(max_per_session=3)

    await asyncio.gather(
        service.on_armed(_armed_event()),
        service.on_armed(_armed_event(T0 + timedelta(minutes=1))),
    )

    async with bd_session.get_bd_session() as db:
        codes = sorted((await db.execute(select(BdSignalModel.signal_code))).scalars())

    assert codes == ["EP250826NY1", "EP250826NY2"]


# fan_out is the composition main.py hands to `deliver`. It lives here because
# main.py has no tests, so this is the only seam where its branching is pinned.


def _recorder(log: list, name: str, *, boom: Exception | None = None):
    async def leg(payload: dict) -> None:
        log.append((name, payload))
        if boom is not None:
            raise boom

    return leg


async def test_fan_out_runs_every_leg_in_the_order_it_was_given():
    from booksmart.signals.episode_emission import fan_out

    log: list = []
    payload = {"id": "EP250826NY1"}

    await fan_out(
        ("telegram", _recorder(log, "telegram")), ("ws", _recorder(log, "ws"))
    )(payload)

    assert [name for name, _ in log] == ["telegram", "ws"]
    assert all(sent is payload for _, sent in log)


async def test_fan_out_runs_the_later_leg_when_an_earlier_one_raises():
    """The whole reason this exists: one leg down must not silence the other."""
    from booksmart.signals.episode_emission import DeliveryLegError, fan_out

    log: list = []
    boom = RuntimeError("telegram is down")
    deliver = fan_out(
        ("telegram", _recorder(log, "telegram", boom=boom)),
        ("ws", _recorder(log, "ws")),
    )

    with pytest.raises(DeliveryLegError) as raised:
        await deliver({"id": "EP250826NY1"})

    assert [name for name, _ in log] == ["telegram", "ws"]
    assert raised.value.leg == "telegram"
    assert raised.value.__cause__ is boom


async def test_fan_out_re_raises_the_first_failure_when_every_leg_raises():
    """The first is the one that reaches the log, so it is the one to keep.

    A later leg's exception overwriting it would attribute a Telegram outage to
    the socket, which is the misattribution the premise-check rule names.
    """
    from booksmart.signals.episode_emission import DeliveryLegError, fan_out

    log: list = []
    first = RuntimeError("telegram is down")
    deliver = fan_out(
        ("telegram", _recorder(log, "telegram", boom=first)),
        ("ws", _recorder(log, "ws", boom=RuntimeError("socket is down"))),
    )

    with pytest.raises(DeliveryLegError) as raised:
        await deliver({"id": "EP250826NY1"})

    assert [name for name, _ in log] == ["telegram", "ws"]
    assert raised.value.leg == "telegram"
    assert raised.value.__cause__ is first


async def test_a_fan_out_leg_failure_still_reaches_the_service_failure_log(
    bd_session, caplog
):
    """The re-raise is not decoration: it is what keeps the service's log honest.

    A fan_out that swallowed its legs' exceptions would leave
    `episodes.emission_delivery_failed` unreachable, and a half-delivered
    emission would then be indistinguishable from a clean one.
    """
    from booksmart.signals.episode_emission import fan_out
    from booksmart.signals.repository import get_signal_by_code

    log: list = []
    deliver = fan_out(
        ("telegram", _recorder(log, "telegram", boom=RuntimeError("down"))),
        ("ws", _recorder(log, "ws")),
    )
    bus = EventBus()
    EpisodeEmissionService(max_per_session=3, deliver=deliver).subscribe(bus)

    event = _armed_event()
    with capture_logs() as logs:
        with caplog.at_level(logging.ERROR, logger="booksmart.core.event_bus"):
            await bus.publish(event)

    assert [name for name, _ in log] == ["telegram", "ws"]
    assert await get_signal_by_code("EP250826NY1", instrument="GCZ6") is not None
    assert [e["event"] for e in logs if e["event"].startswith("episodes.")] == [
        "episodes.emission_saved",
        "episodes.emission_delivery_failed",
    ]
    assert [r.getMessage() for r in caplog.records if r.levelno >= logging.ERROR] == []


async def _failed_legs(deliver) -> list:
    """Publish one armed emission and return the leg each failure log named."""
    bus = EventBus()
    EpisodeEmissionService(max_per_session=3, deliver=deliver).subscribe(bus)
    with capture_logs() as logs:
        await bus.publish(_armed_event())
    return [
        e.get("leg") for e in logs if e["event"] == "episodes.emission_delivery_failed"
    ]


async def test_the_delivery_failure_log_names_the_leg_that_failed(bd_session):
    """Telegram down and the socket down otherwise write the identical line.

    That leaves the next diagnosis guessing which component failed, which is
    the misattribution `diagnose` phase 2 spends a whole bullet on.
    """
    from booksmart.signals.episode_emission import fan_out

    log: list = []
    deliver = fan_out(
        ("telegram", _recorder(log, "telegram", boom=RuntimeError("down"))),
        ("ws", _recorder(log, "ws")),
    )

    assert await _failed_legs(deliver) == ["telegram"]


async def test_the_delivery_failure_log_names_the_socket_leg_too(bd_session):
    """The pair is the point: one arm alone passes on a hardcoded name."""
    from booksmart.signals.episode_emission import fan_out

    log: list = []
    deliver = fan_out(
        ("telegram", _recorder(log, "telegram")),
        ("ws", _recorder(log, "ws", boom=RuntimeError("down"))),
    )

    assert await _failed_legs(deliver) == ["ws"]
    assert [name for name, _ in log] == ["telegram", "ws"]


# --- What the message CLAIMS, beside the measurement that decides it ---


def _emission() -> EpisodeEmission:
    return EpisodeEmission(
        instrument="GCZ6",
        side="LONG",
        at=T0,
        code="EP250825NY1",
        level_price=3400.0,
        conviction=0.45,
        threshold=0.36,
        confirming_type="STOP_RUN_RECLAIM",
        confirming_verdict="PROMOTED",
        confirming_side="LONG",
        confirming_age_s=118.0,
        confirming_at=T0 - timedelta(seconds=118),
        changelog="long case 0.34, up from 0.22",
    )


def test_the_narrative_does_not_pair_the_score_with_its_threshold():
    """`0.45 against a 0.36 threshold` reads as a confidence in the direction.

    Section 4 of the threshold recommendation measures the number as tracking
    arrival density, so the pairing states a claim the score does not carry.
    D494.
    """
    reasoning = _emission().reasoning

    assert "threshold" not in reasoning
    assert "0.36" not in reasoning


def test_the_narrative_keeps_the_changelog_and_the_confirmation():
    """Dropping the pairing must not take the two true lines out with it.

    The changelog is the ledger's own arithmetic and the confirmation names the
    episode the emission was armed on, so both stand on their own evidence.
    """
    reasoning = _emission().reasoning

    assert reasoning.startswith("long case 0.34, up from 0.22")
    assert "Confirmed by STOP_RUN_RECLAIM PROMOTED at 3400, 118s old." in reasoning


def test_the_score_still_reaches_the_row_it_no_longer_reaches_in_prose():
    """The number leaves the sentence and must not leave the record.

    `conviction` and `conviction_threshold` are what a re-fit reads and what the
    frontend renders, so the change is to the framing and not to the data.
    """
    payload = _emission().to_signal()

    assert payload["conviction"] == 0.45
    assert payload["conviction_threshold"] == 0.36


def _faded_emission():
    # Files BREAK_ACCEPT explicitly, in case a template turns it off (D582). The
    # fade is the subject: the LONG promotion below has to reach the SHORT case.
    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=True))
    for _ in range(6):
        ledger.observe(_event("SHORT", resolved_at=T0))
    later = T0 + timedelta(seconds=60)
    ledger.observe(_event("LONG", episode_type="BREAK_ACCEPT", resolved_at=later))
    decision = ledger.emission_check("SHORT", later, enabled=True)
    return EpisodeEmitter("GCZ6").build(decision)


def test_a_faded_confirmation_is_named_in_the_narrative():
    emission = _faded_emission()
    assert emission.side == "SHORT"
    assert emission.confirming_side == "LONG"
    assert "(LONG, counted for SHORT)" in emission.reasoning


def test_the_payload_names_the_side_that_confirmed():
    payload = _faded_emission().to_signal()
    assert payload["signal_type"] == "SHORT"
    assert payload["confirming_side"] == "LONG"


def test_a_promoted_absorption_arms_the_side_the_aggressor_ran_into():
    """Six at 0.10 decay to 0.586 over the minute; the absorption's 0.08 lifts it to 0.666."""
    ledger = BiasLedger("GCZ6")
    for _ in range(6):
        ledger.observe(_event("LONG", resolved_at=T0))
    later = T0 + timedelta(seconds=60)
    ledger.observe(_event("SHORT", episode_type="FLOW_ABSORPTION", resolved_at=later))
    decision = ledger.emission_check("LONG", later, enabled=True)
    assert decision.emit, f"a SHORT aggressor absorbed should confirm LONG: {decision.reason}"
    payload = EpisodeEmitter("GCZ6").build(decision).to_signal()
    assert payload["signal_type"] == "LONG"
    assert payload["confirming_side"] == "SHORT"
