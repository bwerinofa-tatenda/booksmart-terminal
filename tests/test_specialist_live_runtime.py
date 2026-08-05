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
