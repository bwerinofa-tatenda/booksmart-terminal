from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.ai.orchestrator import SpecialistBiasSnapshot
from booksmart.main import (
    _MAX_REPORTED_MISSED_SLOTS,
    _live_specialist_bias_is_current,
    _missed_slot_boundaries,
    _next_utc_interval_boundary,
    _record_unserved_slot_boundaries,
)
from booksmart.signals.bias_tracker import ParsedBrief


def _parsed_brief(*, malformed: bool = False) -> ParsedBrief:
    return ParsedBrief(
        regime="CONTINUATION",
        bias="LONG",
        conviction="STRONG",
        primary_p=0.6,
        dimensions_aligned=3,
        invalidation=None,
        malformed=malformed,
        raw="directive",
    )


def _snapshot(generated_at: datetime, *, malformed: bool = False) -> SpecialistBiasSnapshot:
    return SpecialistBiasSnapshot(
        cycle_id="cycle-1",
        panel_id="panel-1",
        source_killzone="LON1",
        generated_at=generated_at,
        panel_block="<specialist_panel/>",
        brief_text="brief",
        parsed_brief=_parsed_brief(malformed=malformed),
    )


def test_next_utc_interval_boundary_rounds_up():
    now = datetime(2026, 6, 23, 9, 7, 31, tzinfo=timezone.utc)

    assert _next_utc_interval_boundary(now, interval_seconds=600) == datetime(
        2026, 6, 23, 9, 10, tzinfo=timezone.utc
    )


def test_next_utc_interval_boundary_keeps_exact_boundary():
    now = datetime(2026, 6, 23, 9, 10, tzinfo=timezone.utc)

    assert _next_utc_interval_boundary(now, interval_seconds=600) == now


# ── S09: lost-slot visibility ────────────────────────────────────────────────
# The loop serves the oldest due boundary and winds its cursor past the rest. The
# wound-past boundaries are the slots that vanished without a row.


def test_no_missed_boundaries_when_the_cycle_kept_up():
    next_due = datetime(2026, 7, 24, 14, 10, tzinfo=timezone.utc)
    # Woke 3 s late — the ordinary case, nothing lost.
    now = next_due + timedelta(seconds=3)

    assert _missed_slot_boundaries(next_due, now, interval_seconds=600) == []


def test_every_discarded_boundary_is_reported_on_a_long_overrun():
    next_due = datetime(2026, 7, 24, 14, 10, tzinfo=timezone.utc)
    now = datetime(2026, 7, 24, 14, 45, tzinfo=timezone.utc)

    missed = _missed_slot_boundaries(next_due, now, interval_seconds=600)

    # 14:10 is SERVED (never reported); 14:20/14:30/14:40 are discarded.
    assert missed == [
        datetime(2026, 7, 24, 14, 20, tzinfo=timezone.utc),
        datetime(2026, 7, 24, 14, 30, tzinfo=timezone.utc),
        datetime(2026, 7, 24, 14, 40, tzinfo=timezone.utc),
    ]
    assert next_due not in missed


def test_boundary_exactly_at_now_counts_as_lost():
    # The loop's cursor advance is `while next_due <= now`, so a boundary landing
    # exactly on `now` is consumed too — it must be reported, not rounded away.
    next_due = datetime(2026, 7, 24, 14, 10, tzinfo=timezone.utc)
    now = datetime(2026, 7, 24, 14, 20, tzinfo=timezone.utc)

    assert _missed_slot_boundaries(next_due, now, interval_seconds=600) == [now]


def test_missed_boundaries_follow_the_configured_interval():
    next_due = datetime(2026, 7, 24, 14, 10, tzinfo=timezone.utc)
    now = next_due + timedelta(seconds=600)

    assert _missed_slot_boundaries(next_due, now, interval_seconds=300) == [
        datetime(2026, 7, 24, 14, 15, tzinfo=timezone.utc),
        datetime(2026, 7, 24, 14, 20, tzinfo=timezone.utc),
    ]


def test_non_positive_interval_reports_nothing_instead_of_looping_forever():
    next_due = datetime(2026, 7, 24, 14, 10, tzinfo=timezone.utc)

    assert _missed_slot_boundaries(next_due, next_due, interval_seconds=0) == []


def test_materialisation_is_capped_so_a_multi_hour_stall_cannot_flood_the_table():
    # The 17.5 h in-process stall of 2026-07-22..23 would materialise ~105
    # boundaries — 105 sequential INSERTs on the live critical path. An NTP step
    # forward is unbounded.
    next_due = datetime(2026, 7, 22, 0, 0, tzinfo=timezone.utc)
    now = next_due + timedelta(hours=17, minutes=30)

    missed = _missed_slot_boundaries(next_due, now, interval_seconds=600)

    assert len(missed) == _MAX_REPORTED_MISSED_SLOTS
    # Oldest first, contiguous from the first discarded boundary.
    assert missed[0] == next_due + timedelta(seconds=600)
    assert missed[-1] == next_due + timedelta(seconds=600 * _MAX_REPORTED_MISSED_SLOTS)


# ── S09 fix 5: the LOSS MODEL, simulated against the real loop ───────────────
# specialist_live_signal_loop winds `next_due` past `now` BEFORE running the
# cycle, so at the top of the next iteration `next_due` is the first boundary
# after the PREVIOUS ITERATION'S START, not after the previous cycle's end. Loss
# therefore comes from accumulated lag, not from a single overrun. These replace
# an earlier test that asserted "one boundary lost per interval of overrun" — a
# claim the loop does not produce.


def _simulate_loop(cycle_seconds, cycles, *, interval=600):
    """Mirror the loop's cursor exactly. Returns (served_slots, discarded)."""
    now = datetime(2026, 7, 24, 14, 10, tzinfo=timezone.utc)
    next_due = now
    served: list[datetime] = []
    discarded: list[datetime] = []
    first_loss_cycle: int | None = None
    for i in range(cycles):
        if next_due > now:  # the loop sleeps up to the boundary
            now = next_due
        served.append(next_due)
        missed = _missed_slot_boundaries(next_due, now, interval_seconds=interval)
        if missed and first_loss_cycle is None:
            first_loss_cycle = i + 1
        discarded.extend(missed)
        while next_due <= now:
            next_due += timedelta(seconds=interval)
        # ...and only NOW does the cycle run.
        now += timedelta(
            seconds=cycle_seconds[i] if isinstance(cycle_seconds, list) else cycle_seconds
        )
    return served, discarded, first_loss_cycle


def test_a_single_overrun_of_one_interval_discards_nothing():
    # The 720 s chain on a 600 s slot. 14:20 is SERVED, 120 s late — not lost.
    served, discarded, _ = _simulate_loop([720, 10, 10], 3)

    assert discarded == []
    assert served[1] == datetime(2026, 7, 24, 14, 20, tzinfo=timezone.utc)


def test_sustained_overrun_discards_only_once_the_lag_has_accumulated():
    # 720 s cycles overrun a 600 s slot by 120 s each, so a whole boundary is not
    # lost until five cycles of lag have piled up.
    _, discarded, first_loss_cycle = _simulate_loop(720, 39)

    assert first_loss_cycle == 6
    assert len(discarded) == 7
    # One loss per five cycles thereafter: 5 x 720 s = 1 h apart.
    assert discarded[0] == datetime(2026, 7, 24, 15, 10, tzinfo=timezone.utc)
    assert discarded[1] - discarded[0] == timedelta(hours=1)


def test_cycles_longer_than_two_intervals_discard_one_boundary_each():
    _, discarded, first_loss_cycle = _simulate_loop(1200, 10)

    assert first_loss_cycle == 2
    assert len(discarded) == 9  # one per cycle from the second on


# ── S09 fix 4: the WIRING, not just the pure helper ──────────────────────────
# Both lines below survived all 21 targeted tests as mutants while this logic sat
# inline in main()'s closure: `for missed_at in <the missed list>:` -> `in []`, and
# `is_open(missed_at)` -> `is_open(now)`.


class _FakeMarketHours:
    """Open only inside the given UTC windows."""

    def __init__(self, *windows: tuple[datetime, datetime]) -> None:
        self.windows = windows

    def is_open(self, when: datetime) -> bool:
        return any(start <= when < end for start, end in self.windows)


def _recorder():
    calls: list[dict] = []

    async def record(**kwargs):
        calls.append(kwargs)
        return len(calls)

    return calls, record


@pytest.mark.asyncio
async def test_every_open_discarded_boundary_is_actually_persisted():
    # Kills `for missed_at in []` — with that mutant nothing is recorded at all.
    next_due = datetime(2026, 7, 24, 14, 10, tzinfo=timezone.utc)
    now = datetime(2026, 7, 24, 14, 45, tzinfo=timezone.utc)
    calls, record = _recorder()

    recorded = await _record_unserved_slot_boundaries(
        instrument="GCQ6:COMEX",
        next_due=next_due,
        now=now,
        interval_seconds=600,
        market_hours=_FakeMarketHours(
            (datetime(2026, 7, 24, tzinfo=timezone.utc), datetime(2026, 7, 25, tzinfo=timezone.utc))
        ),
        record=record,
    )

    assert recorded == [
        datetime(2026, 7, 24, 14, 20, tzinfo=timezone.utc),
        datetime(2026, 7, 24, 14, 30, tzinfo=timezone.utc),
        datetime(2026, 7, 24, 14, 40, tzinfo=timezone.utc),
    ]
    assert [c["slot_at"] for c in calls] == recorded
    assert {c["reason"] for c in calls} == {"SPECIALIST_LIVE_SLOT_UNSERVED"}
    assert {c["instrument"] for c in calls} == {"GCQ6:COMEX"}
    # The boundary being SERVED is never reported as unserved.
    assert next_due not in recorded


@pytest.mark.asyncio
async def test_the_open_test_is_applied_to_the_boundary_not_to_now():
    # Kills `is_open(now)`. `now` is INSIDE the session, but the two oldest
    # discarded boundaries fall in the maintenance break before it opened: the
    # mutant records all four, the correct code records only the two open ones.
    next_due = datetime(2026, 7, 24, 21, 50, tzinfo=timezone.utc)
    now = datetime(2026, 7, 24, 22, 30, tzinfo=timezone.utc)
    open_from = datetime(2026, 7, 24, 22, 20, tzinfo=timezone.utc)
    calls, record = _recorder()

    recorded = await _record_unserved_slot_boundaries(
        instrument="GCQ6:COMEX",
        next_due=next_due,
        now=now,
        interval_seconds=600,
        market_hours=_FakeMarketHours(
            (open_from, datetime(2026, 7, 25, tzinfo=timezone.utc))
        ),
        record=record,
    )

    assert recorded == [
        datetime(2026, 7, 24, 22, 20, tzinfo=timezone.utc),
        datetime(2026, 7, 24, 22, 30, tzinfo=timezone.utc),
    ]
    assert len(calls) == 2


@pytest.mark.asyncio
async def test_boundaries_open_at_the_time_are_recorded_even_though_now_is_closed():
    # The other direction of the same mutant: `is_open(now)` is False here, so the
    # mutant records NOTHING while two genuinely-open boundaries were discarded.
    next_due = datetime(2026, 7, 24, 20, 50, tzinfo=timezone.utc)
    now = datetime(2026, 7, 24, 21, 30, tzinfo=timezone.utc)
    calls, record = _recorder()

    recorded = await _record_unserved_slot_boundaries(
        instrument="GCQ6:COMEX",
        next_due=next_due,
        now=now,
        interval_seconds=600,
        market_hours=_FakeMarketHours(
            (
                datetime(2026, 7, 24, tzinfo=timezone.utc),
                datetime(2026, 7, 24, 21, 20, tzinfo=timezone.utc),
            )
        ),
        record=record,
    )

    assert recorded == [
        datetime(2026, 7, 24, 21, 0, tzinfo=timezone.utc),
        datetime(2026, 7, 24, 21, 10, tzinfo=timezone.utc),
    ]
    assert len(calls) == 2


@pytest.mark.asyncio
async def test_nothing_is_persisted_when_the_loop_kept_up():
    next_due = datetime(2026, 7, 24, 14, 10, tzinfo=timezone.utc)
    calls, record = _recorder()

    recorded = await _record_unserved_slot_boundaries(
        instrument="GCQ6:COMEX",
        next_due=next_due,
        now=next_due + timedelta(seconds=3),
        interval_seconds=600,
        market_hours=_FakeMarketHours(
            (datetime(2026, 7, 24, tzinfo=timezone.utc), datetime(2026, 7, 25, tzinfo=timezone.utc))
        ),
        record=record,
    )

    assert recorded == []
    assert calls == []


def test_live_specialist_bias_rejects_prior_session_snapshot():
    now = datetime(2026, 6, 17, 10, 15, tzinfo=timezone.utc)
    old_snapshot = _snapshot(datetime(2026, 6, 16, 21, 59, tzinfo=timezone.utc))

    assert _live_specialist_bias_is_current(old_snapshot, now) is False


def test_live_specialist_bias_accepts_current_session_snapshot():
    now = datetime(2026, 6, 17, 10, 15, tzinfo=timezone.utc)
    # Generated 30 min ago — within the 75-min hourly freshness TTL.
    current_snapshot = _snapshot(datetime(2026, 6, 17, 9, 45, tzinfo=timezone.utc))

    assert _live_specialist_bias_is_current(current_snapshot, now) is True


def test_live_specialist_bias_rejects_stale_within_session_snapshot():
    # An in-session snapshot older than the 75-min hourly TTL is rejected: a
    # brief from 2h+ ago is stale under hourly generation.
    now = datetime(2026, 6, 17, 10, 15, tzinfo=timezone.utc)
    stale_snapshot = _snapshot(datetime(2026, 6, 17, 7, 55, tzinfo=timezone.utc))

    assert _live_specialist_bias_is_current(stale_snapshot, now) is False


def test_live_specialist_bias_rejects_malformed_directive():
    now = datetime(2026, 6, 17, 10, 15, tzinfo=timezone.utc)
    malformed_snapshot = _snapshot(
        datetime(2026, 6, 17, 9, 45, tzinfo=timezone.utc),
        malformed=True,
    )

    assert _live_specialist_bias_is_current(malformed_snapshot, now) is False


# ── Council #3 / F12 — the live loop threads the provenance stamp ────────────


def _generate_signal_calls_in_main() -> list:
    """Every ``orchestrator.generate_signal(...)`` call in ``main.py``, as AST."""
    import ast
    import inspect

    import booksmart.main as main_module

    tree = ast.parse(inspect.getsource(main_module))
    return [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "generate_signal"
    ]


def test_the_live_loop_passes_the_snapshots_producer_to_the_signal_call():
    """A stamp nobody passes is not a gate.

    ``generate_signal``'s ``brief_producer`` defaults to None = "not mechanical",
    which is the right default but makes the omission SILENT: the loop would run
    forever, the mechanical producer would never engage, and the only evidence
    would be a WARNING line. The council found exactly this shape twice already
    (``mech_findings`` wired once in src and never asserted; ``instrument``
    defaulting to a value that selects nothing).

    This is a source-level assertion, and it is worth being plain about what that
    buys: it proves the kwarg is WRITTEN at the call that supplies the override,
    not that the value flowing through it is correct. The value is pinned in
    ``tests/ai/test_mech_directive_wiring.py`` (the stamp) and
    ``tests/ai/test_mech_candidate.py`` (what generate_signal does with it); the
    live loop itself stands up a DB, NATS and a bot, so its wiring is checked
    here rather than not at all.
    """
    import ast

    calls = _generate_signal_calls_in_main()
    assert calls, "no generate_signal call found in main.py — the parse is wrong"

    overriding = [
        c
        for c in calls
        if any(k.arg == "macro_brief_override" for k in c.keywords)
    ]
    assert len(overriding) == 1, (
        "expected exactly one call that supplies a brief override; a new one "
        "needs its own provenance stamp"
    )
    stamps = [k for k in overriding[0].keywords if k.arg == "brief_producer"]
    assert stamps, "the live loop supplies a directive but not who wrote it"
    # ...and it is the SNAPSHOT's stamp, not a literal.
    value = stamps[0].value
    assert isinstance(value, ast.Attribute) and value.attr == "producer", (
        "brief_producer must carry the snapshot's stamp, not a hardcoded value"
    )


def test_a_snapshot_defaults_to_the_brain_as_its_producer():
    """The dataclass default has to fail towards the LLM path.

    Every snapshot constructed without an explicit stamp — including the ones in
    this file — must read as the brain's, so a construction site added later and
    left unstamped cannot switch the mechanical producer on by omission.
    """
    snapshot = _snapshot(datetime(2026, 6, 17, 9, 45, tzinfo=timezone.utc))
    assert snapshot.producer == "llm"


# ── #150: the tape going dark must decline the slot, and say so ──────────────
# The gate the 2026-07-27 blackout needed and did not have. NATS stayed up,
# ``is_connected()`` kept returning True and every indicator held its last
# computed value, so 3 h 36 m of 600 s slots could each emit a directional
# signal with a stop and targets built entirely from frozen state.


class _FeedWithAge:
    """Only the surface the gate touches."""

    def __init__(self, age_seconds: float | None) -> None:
        self._age = age_seconds

    def last_tick_age_seconds(self) -> float | None:
        return self._age


def _skip_recorder():
    """Stand-in for ``_record_specialist_live_pipeline_skip``."""
    calls: list[dict] = []

    async def record(**kwargs):
        calls.append(kwargs)
        return len(calls)

    return calls, record


_SLOT_AT = datetime(2026, 7, 27, 14, 10, tzinfo=timezone.utc)
# 2026-07-27 is a Monday, so 14:10 UTC is 10:10 ET, about sixteen hours into a
# run that began at Sunday's 18:00 ET reopen. Both bounds the gate now applies
# are far behind, which is what keeps the arms below about tick age alone.
_PROCESS_UP_SINCE = _SLOT_AT - timedelta(hours=1)
# 18:00 ET on the same Monday: the instant the maintenance break lifts.
_REOPEN = datetime(2026, 7, 27, 22, 0, tzinfo=timezone.utc)


async def _decline(age_seconds, *, now=None, process_started_at=None, product=None):
    """Run the gate at the production threshold. Returns (declined, recorded)."""
    from booksmart.main import _record_stale_feed_skip
    from booksmart.monitoring.service import FEED_STALE_THRESHOLD_SECONDS
    from booksmart.products import GC

    product = product if product is not None else GC
    calls, record = _skip_recorder()
    declined = await _record_stale_feed_skip(
        instrument="GCQ6",
        slot_at=_SLOT_AT,
        feed=_FeedWithAge(age_seconds),
        threshold_seconds=FEED_STALE_THRESHOLD_SECONDS,
        record=record,
        market_hours=product.market_hours,
        now=now if now is not None else _SLOT_AT,
        process_started_at=(
            process_started_at if process_started_at is not None else _PROCESS_UP_SINCE
        ),
    )
    return declined, calls


async def test_a_stale_tape_declines_the_slot_and_records_why():
    """The defect arm. A frozen tape must not reach signal generation."""
    from booksmart.monitoring.service import FEED_STALE_THRESHOLD_SECONDS
    from booksmart.signals import attempts as signal_attempts

    declined, calls = await _decline(FEED_STALE_THRESHOLD_SECONDS + 1.0)

    assert declined is True
    # A gate that declines SILENTLY converts one silent failure into another:
    # emission is sparse enough that a gate declining every slot would be
    # indistinguishable from a normally quiet market.
    assert len(calls) == 1
    assert calls[0]["reason"] == "FEED_STALE"
    assert calls[0]["outcome"] == signal_attempts.OUTCOME_SKIPPED
    assert calls[0]["outcome"] != signal_attempts.OUTCOME_PIPELINE_ERROR
    assert calls[0]["instrument"] == "GCQ6"
    assert calls[0]["slot_at"] == _SLOT_AT


async def test_the_worst_legitimate_gap_ever_measured_is_not_declined():
    """The control, built from the tape rather than tuned until it passes.

    15.0 s is GCQ6's worst gap between consecutive quotes across 2026-07-27's
    open-and-connected windows (ES 6.6 s, NQ 2.2 s), the measurement the 120 s
    threshold was set at 8x. A control chosen by loosening the input until the
    guard admits it would make green mean only that the test and the gate agree.
    """
    declined, calls = await _decline(15.0)

    assert declined is False
    assert calls == []


async def test_no_tick_yet_declines_once_the_process_has_had_its_chance():
    """``None`` means "no tick yet this process lifetime", and it must not be free.

    The council's blocker. ``None`` disarmed the gate without bound, and
    ``monitoring/service.py:467-471`` only sets the gauge ``if age is not None``,
    so the alarm skipped its rule in the same state. Startup seeds the
    indicators and installs a live specialist bias before this loop starts, so a
    container restarted into a vendor blackout had seeded indicators, a current
    bias, a disarmed gate and a silent alarm.

    The design error stated precisely: for an ALARM, not-firing on None is the
    safe direction; for a GATE, not-declining is the unsafe one. The convention
    was carried across without inverting it.
    """
    from booksmart.signals import attempts as signal_attempts

    declined, calls = await _decline(None)

    assert declined is True
    assert len(calls) == 1
    assert calls[0]["reason"] == "FEED_STALE"
    assert calls[0]["outcome"] == signal_attempts.OUTCOME_SKIPPED


async def test_no_tick_yet_is_free_while_the_process_is_still_young():
    """The bound, which is what keeps a cold start from muting itself.

    A process that came up thirty seconds ago has not had time to receive a
    first tick, so declining there would mute every product from container start
    regardless of whether the tape was healthy.
    """
    declined, calls = await _decline(
        None, process_started_at=_SLOT_AT - timedelta(seconds=30)
    )

    assert declined is False
    assert calls == []


async def test_no_tick_yet_at_a_reopen_is_not_declined():
    """The other half of the original None arm, and the reason it existed.

    A Sunday reopen or a cold open must not be muted. The process-age bound
    above does not cover this on its own: a long-running container that sat
    through the weekend is well past it, and only the session bound keeps the
    reopen quiet.
    """
    declined, calls = await _decline(None, now=_REOPEN)

    assert declined is False
    assert calls == []


async def test_the_first_slot_after_a_break_is_not_declined():
    """R2. A scheduled break leaves the tape legitimately silent for its length.

    The gate is a single instantaneous sample taken at a slot boundary, and the
    loop wakes within milliseconds of one. Measured at the 22:00 UTC reopen: a
    full-break age of 3535 to 3653 s on 14 of 20 product-days. At 20:30 UTC, ES
    and NQ read 865 to 897 s while GC read 0 to 3 s at the same instant, which
    is the control proving the effect is the halt rather than a monitoring
    artefact. About 25 routine declines a week across three products.
    """
    declined, calls = await _decline(3600.0, now=_REOPEN)

    assert declined is False
    assert calls == []


async def test_one_slot_later_the_very_same_age_is_declined():
    """CONTROL for the arm above, and it is the load-bearing half.

    Without it, deleting the gate entirely would leave the break-boundary arm
    green. Ten minutes past the reopen the session bound has passed, so the same
    3600 s age must decline. That also pins the width of the exemption: it is
    the boundary slot, not a free slot after every break.
    """
    declined, calls = await _decline(3600.0, now=_REOPEN + timedelta(minutes=10))

    assert declined is True
    assert len(calls) == 1
    assert calls[0]["reason"] == "FEED_STALE"


async def test_the_es_halt_reopen_is_exempt_and_gc_at_the_same_instant_is_not():
    """The only edge where the exemption changes what can be emitted.

    At the 22:00 UTC session reopen the downstream bias-freshness gate blocks
    emission anyway, so the exemption there buys observability, not signals. The
    ES/NQ equity halt is different: the session opened at the previous 18:00 ET,
    so a brief from earlier is still current and the slot really can emit.

    The two arms are one test on purpose. ES must be exempt at 20:30 UTC because
    its 16:15 to 16:30 ET halt just lifted; GC at the very same instant must
    decline, because GC has no such halt and its run has been going since
    Sunday. A single-product arm cannot tell "reads this product's calendar"
    apart from "exempts everything at 20:30".
    """
    from booksmart.products import ES, GC

    halt_lifts = datetime(2026, 7, 27, 20, 30, tzinfo=timezone.utc)

    es_declined, es_calls = await _decline(3600.0, now=halt_lifts, product=ES)
    gc_declined, gc_calls = await _decline(3600.0, now=halt_lifts, product=GC)

    assert es_declined is False, "ES halt just lifted, the silence is legitimate"
    assert es_calls == []
    assert gc_declined is True, "GC has no 16:15 halt, so this tape is genuinely dead"
    assert len(gc_calls) == 1


async def test_the_session_exemption_boundary_is_exclusive():
    """Pins `<=` at the session bound, matching the age bound's own boundary arm.

    Without this, `<=` to `<` survives the suite: every other arm uses a delta of
    0 or 600 s and never lands on the threshold itself.
    """
    from booksmart.monitoring.service import FEED_STALE_THRESHOLD_SECONDS

    at_bound = _REOPEN + timedelta(seconds=FEED_STALE_THRESHOLD_SECONDS)
    just_past = at_bound + timedelta(seconds=1)

    assert (await _decline(3600.0, now=at_bound))[0] is False
    assert (await _decline(3600.0, now=just_past))[0] is True


async def test_the_recorded_reason_distinguishes_never_from_a_number():
    """`never` and `3600s` are different failures with different fixes.

    "Never ticked" only became recordable when the None case started declining,
    and the attempts table is the only place the two are told apart. Nothing else
    asserts this, so deleting the kwarg would leave the suite green.
    """
    never, never_calls = await _decline(None, now=_SLOT_AT)
    stale, stale_calls = await _decline(3600.0, now=_SLOT_AT)

    assert never is True and stale is True
    assert "age=never" in never_calls[0]["error_message"]
    assert "age=3600s" in stale_calls[0]["error_message"]
    assert never_calls[0]["error_message"] != stale_calls[0]["error_message"]


async def test_the_threshold_boundary_is_exclusive():
    """Exactly at the threshold is not stale, matching the rule's ``gt``."""
    from booksmart.monitoring.service import FEED_STALE_THRESHOLD_SECONDS

    declined, calls = await _decline(float(FEED_STALE_THRESHOLD_SECONDS))

    assert declined is False
    assert calls == []


async def test_a_feed_that_cannot_measure_tick_age_is_left_alone():
    """Synthetic and replay feeds do not carry the metric, and must not be gated.

    This is a distinct case from "carries it and reports None", which now
    declines once the process has had its chance. Collapsing the two would take
    ``FEED_MODE=synthetic`` down 120 s after start with no way to tell why.
    """
    from booksmart.main import _record_stale_feed_skip
    from booksmart.monitoring.service import FEED_STALE_THRESHOLD_SECONDS
    from booksmart.products import GC

    class _FeedWithoutTheMetric:
        """A feed predating the metric. Deliberately empty."""

    calls, record = _skip_recorder()
    declined = await _record_stale_feed_skip(
        instrument="GCQ6",
        slot_at=_SLOT_AT,
        feed=_FeedWithoutTheMetric(),
        threshold_seconds=FEED_STALE_THRESHOLD_SECONDS,
        record=record,
        market_hours=GC.market_hours,
        now=_SLOT_AT,
        process_started_at=_PROCESS_UP_SINCE,
    )

    assert declined is False
    assert calls == []


def test_the_live_feed_carries_the_metric_the_gate_reads():
    """CONTROL for the arm above: the exemption must not swallow production.

    ``getattr`` makes a rename or a wrapper silently disarm the gate rather than
    raise, and the only feed the gate is calibrated for is this one. Without
    this arm the test above passes just as happily against a NatsFeed that lost
    the method.
    """
    from booksmart.feeds.nats_feed import NatsFeed

    assert callable(getattr(NatsFeed, "last_tick_age_seconds", None))


def test_the_gate_and_the_alert_share_one_calibrated_number():
    """Two numbers would drift, and only one of them carries a calibration.

    The banner's 180 s (``main.py:258``) is a separate, uncalibrated decision
    and is deliberately left alone. This pins the gate to the alert's value.
    """
    from booksmart.monitoring.service import _THRESHOLDS, FEED_STALE_THRESHOLD_SECONDS

    rules = [r for r in _THRESHOLDS if r["key"] == "feed.last_tick_age_seconds"]
    assert len(rules) == 1, "the feed-staleness alert rule moved or was duplicated"
    assert rules[0]["op"] == "gt"
    assert FEED_STALE_THRESHOLD_SECONDS == rules[0]["value"]


def _live_loop_ast():
    """The ``specialist_live_signal_loop`` closure, as AST."""
    import ast
    import inspect

    import booksmart.main as main_module

    tree = ast.parse(inspect.getsource(main_module))
    loops = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.AsyncFunctionDef)
        and node.name == "specialist_live_signal_loop"
    ]
    assert len(loops) == 1, "no specialist_live_signal_loop found - the parse is wrong"
    return loops[0]


def test_the_live_loop_actually_calls_the_stale_feed_gate_before_it_does_any_work():
    """An extracted gate nobody calls is not a gate.

    Worth being plain about what a source-level assertion buys: it proves the
    call is WRITTEN, and written ahead of the snapshot fetch, not that the value
    flowing through it is right. The behaviour is pinned by the arms above. The
    live loop stands up a DB, NATS and a bot, so its wiring is checked here
    rather than not at all. Without this, deleting the call site leaves the
    whole suite green, which is the gap the sibling helper
    ``_record_unserved_slot_boundaries`` still carries.
    """
    import ast

    loop = _live_loop_ast()
    calls = [
        node
        for node in ast.walk(loop)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "_record_stale_feed_skip"
    ]
    assert len(calls) == 1, "the live loop does not gate on feed staleness"

    # ...at the SHARED number, not a second one typed in at the call site.
    thresholds = [k for k in calls[0].keywords if k.arg == "threshold_seconds"]
    assert thresholds, "the gate is called without a threshold"
    assert (
        isinstance(thresholds[0].value, ast.Name)
        and thresholds[0].value.id == "FEED_STALE_THRESHOLD_SECONDS"
    ), "the loop must pass the calibrated constant, not a literal of its own"

    # ...and with the two arguments the exemptions are built out of. These are
    # the ones worth pinning here, because the unit arms above supply their own
    # values: rewrite the call site to `process_started_at=now` and R1 is
    # silently reverted (every `age is None` becomes exempt forever) with the
    # whole suite still green. Same for a market_hours from the wrong product.
    expected_wiring = {
        "process_started_at": "_PROCESS_STARTED_AT",
        "market_hours": "active_market_hours",
        "now": "now",
    }
    for arg, expected_name in expected_wiring.items():
        passed = [k for k in calls[0].keywords if k.arg == arg]
        assert passed, f"the gate is called without {arg}, so its exemption cannot work"
        assert isinstance(passed[0].value, ast.Name) and passed[0].value.id == expected_name, (
            f"{arg} must be wired to {expected_name}; anything else disarms the exemption "
            "it feeds while every unit arm keeps passing"
        )

    bias_reads = [
        node
        for node in ast.walk(loop)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "get_live_specialist_bias"
    ]
    assert bias_reads, "no get_live_specialist_bias call found - the parse is wrong"
    # Gate first: a dark tape should cost nothing downstream of it.
    assert calls[0].lineno < min(b.lineno for b in bias_reads)


def test_generate_signal_does_not_carry_the_reemission_rule():
    """D517's rule lives in the delivery leg, never in the producer.

    A suppression written inside generate_signal would sit fifty lines below a
    cooldown that returns None, and the first refactor towards that shape stops
    the signal being tracked at all, which is what MECH_POSITION_OPEN keys on.
    """
    import inspect

    from booksmart.ai.orchestrator import AIOrchestrator

    source = inspect.getsource(AIOrchestrator.generate_signal)
    assert "reemission" not in source, (
        "generate_signal names the re-emission rule; it belongs in "
        "main._persist_and_deliver_live_signal, see plan O4-1"
    )
    assert "directive_run_start" not in source, (
        "generate_signal reads the directive run; it belongs in "
        "main._persist_and_deliver_live_signal, see plan O4-1"
    )


def test_the_live_loop_delivers_through_exactly_one_seam():
    """One delivery call, so the rule has one place to sit."""
    import ast
    import inspect

    import booksmart.main as main_module

    tree = ast.parse(inspect.getsource(main_module))
    calls = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "_persist_and_deliver_live_signal"
    ]
    assert len(calls) == 1, (
        f"expected exactly one _persist_and_deliver_live_signal call, found {len(calls)}"
    )


def test_signal_updates_are_persisted_by_a_subscriber_of_their_own():
    """D517 ruling 2: a withheld signal keeps accruing outcomes.

    on_signal_update carries the Telegram gate and returns early. If the two
    handlers were ever folded together, a withheld signal would stop being
    scored and nothing else in the suite would fail.
    """
    import ast
    import inspect

    import booksmart.main as main_module

    source = inspect.getsource(main_module)
    tree = ast.parse(source)
    handlers = [
        node.args[1].id
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "subscribe"
        and len(node.args) == 2
        and isinstance(node.args[0], ast.Name)
        and node.args[0].id == "SignalUpdated"
        and isinstance(node.args[1], ast.Name)
    ]
    assert sorted(handlers) == ["_persist_signal_event", "on_signal_update"], (
        f"expected two distinct SignalUpdated subscribers, found {sorted(handlers)}"
    )
    persist = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.AsyncFunctionDef)
        and node.name == "_persist_signal_event"
    )
    body = ast.get_source_segment(source, persist) or ""
    assert "_signal_update_broadcast_suppressed" not in body, (
        "the persistence handler must not consult the Telegram gate"
    )


def test_the_lifecycle_gate_is_wired_to_the_orchestrators_accessor():
    """Step 6d's call site, which no behavioural test in this suite can reach.

    on_signal_update is a closure inside main() and cannot be imported, so the
    wiring is checked as source rather than executed. Without this, skipping 6d
    entirely leaves the whole suite green and every lifecycle ping delivered.
    """
    import ast
    import inspect

    import booksmart.main as main_module

    tree = ast.parse(inspect.getsource(main_module))
    wired = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "_signal_update_broadcast_suppressed"
        and any(
            kw.arg == "tracked_signal"
            and isinstance(kw.value, ast.Call)
            and isinstance(kw.value.func, ast.Attribute)
            and kw.value.func.attr == "get_tracked_signal"
            for kw in node.keywords
        )
    ]
    assert len(wired) == 1, (
        "expected exactly one call to _signal_update_broadcast_suppressed "
        "passing tracked_signal=<orchestrator>.get_tracked_signal(...), found "
        f"{len(wired)}; step 6d is the edit that creates it"
    )
