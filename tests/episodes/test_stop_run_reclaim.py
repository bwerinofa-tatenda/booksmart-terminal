"""STOP_RUN_RECLAIM, replayed against real stored tape (P2.3).

Section 5.4 makes the replayed fixture the load-bearing asset of the episode
layer, so the first test here is not a unit test at all: it drives four real
GCZ6 episodes through the detector event by event, in tape order, and asserts
the verdict each one actually earned. `tests/fixtures/stop_run_reclaim_tape.json`
was captured by `scripts/extract_stop_run_fixture.py`, which records how the
four were chosen.

**The reclaim is read off a completed minute bar, not off a trade tick, and
that came out of the tape rather than out of taste.** Section 5.6 says the
reclaim is price closing back above the level. Read as a tick, every one of the
seven candidates probed had a trade back through the level within 20 ms to 15 s
of its first tick across: price oscillates tick by tick across a level it is
testing, so a tick rule would invalidate every candidate almost at once and the
detector would promote nothing, ever.

**The confirmation window opens at the break, not at the reclaim.** In episode
1714 the confirming stack lands nine seconds before the reclaim bar closes, so
requiring it strictly after the reclaim would reject a real one on an artifact
of minute quantisation. What the window has to exclude is the pre-break state,
and the fixture carries three arms that pin exactly that: a defended level two
minutes before the break in 1714, a wrong-side one in 1799, and one thirteen
minutes late in 1720. None of the three may count.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from booksmart.episodes.detectors.stop_run_reclaim import StopRunReclaimDetector
from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict

_FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "stop_run_reclaim_tape.json"

# GC. `tick_size` is a ProductSpec fact (products/gc.py); `near_max_ticks` is
# per-product liquidity config, and the penetration prior is 0.05 of it, so the
# floor these four episodes are gated on is 5.0 ticks.
_GC_TICK = 0.10
_GC_NEAR_MAX = 100

_BAR_SECONDS = 60


def _ts(raw: str) -> datetime:
    return datetime.fromisoformat(raw)


def _load() -> list[dict]:
    return json.loads(_FIXTURE.read_text(encoding="utf-8"))["episodes"]


def _by_id(sweep_id: int) -> dict:
    return next(e for e in _load() if e["sweep_id"] == sweep_id)


def _replay(episode: dict) -> list[EpisodeEvent]:
    """Feed one captured episode through the detector in tape order.

    Bars are fed at their COMPLETION stamp rather than their opening one,
    because a completed minute bar is not knowable until it closes. Getting
    that backwards would hand the detector a close a minute before the tape
    had it, which is the one thing a replay must not do.
    """
    detector = StopRunReclaimDetector(
        instrument=episode["instrument"], tick_size=_GC_TICK, near_max_ticks=_GC_NEAR_MAX
    )
    sweep, level, regime = episode["sweep"], episode["level"], episode["regime"]
    stream: list[tuple[datetime, int, object]] = [
        (
            _ts(sweep["at"]),
            0,
            lambda: detector.on_sweep(
                at=_ts(sweep["at"]),
                level_price=episode["level_price"],
                level_role=episode["level_role"],
                zone_width_ticks=level["zone_width_ticks"],
                match_band_ticks=level["zone_width_ticks"] / 2,
                displacement_ticks=sweep["displacement_ticks"],
                outcome=sweep["outcome"],
                instant_regime=regime["instant"],
                confirmed_regime=regime["confirmed"],
            ),
        )
    ]
    for marker in episode["markers"]:
        stream.append(
            (
                _ts(marker["at"]),
                1,
                lambda m=marker: detector.on_marker(
                    at=_ts(m["at"]),
                    state=m["state"],
                    price_level=m["price_level"],
                    side=m["side"],
                ),
            )
        )
    for absorption in episode["absorptions"]:
        stream.append(
            (
                _ts(absorption["at"]),
                1,
                lambda a=absorption: detector.on_absorption(
                    at=_ts(a["at"]),
                    price_level=a["price_level"],
                    absorbing_side=a["absorbing_side"],
                ),
            )
        )
    for bar in episode["bars"]:
        closed_at = _ts(bar["at"]) + timedelta(seconds=_BAR_SECONDS)
        stream.append(
            (
                closed_at,
                2,
                lambda b=bar, c=closed_at: detector.on_bar(closed_at=c, close=b["close"]),
            )
        )

    resolved: list[EpisodeEvent] = []
    for _, _, call in sorted(stream, key=lambda item: (item[0], item[1])):
        resolved.extend(call())
    return resolved


# sweep id, verdict, side, phases, resolution stamp, session bucket, regime
_EXPECTED = [
    (
        1714,
        "PROMOTED",
        "LONG",
        # Both promoted fixtures confirm through the MARKER route, which is the
        # one whose `side` is a geometric position label rather than a defending
        # side. That is M7 measured on real tape rather than argued: the two
        # routes were indistinguishable on the row, and the only two episodes
        # the log has ever promoted both took the weaker-labelled one.
        ("BROKEN", "CONFIRMED_MARKER", "RECLAIMED"),
        "2026-08-21T06:46:00+00:00",
        "ASIA",
        "DRIFT_LONG",
    ),
    (
        1720,
        "INVALIDATED",
        "LONG",
        ("BROKEN",),
        "2026-08-21T08:07:00+00:00",
        "LONDON",
        "DRIFT_SHORT",
    ),
    (
        1799,
        "EXPIRED",
        "LONG",
        ("BROKEN", "RECLAIMED"),
        "2026-08-24T10:00:00+00:00",
        "LONDON",
        "NEUTRAL",
    ),
    (
        1745,
        "PROMOTED",
        "SHORT",
        # The confirmation lands AFTER the reclaim here, so this row is the
        # clamp running on captured tape rather than on a constructed arm: the
        # route stamp and the resolution stamp are both pulled forward to the
        # marker, and without the clamp `advance` would raise and the episode
        # would leave no row at all.
        ("BROKEN", "RECLAIMED", "CONFIRMED_MARKER"),
        "2026-08-21T12:08:57.092558+00:00",
        "LONDON",
        "CHOPPY",
    ),
]


@pytest.mark.parametrize(
    ("sweep_id", "verdict", "side", "phases", "resolved_at", "bucket", "regime"),
    _EXPECTED,
    ids=[str(row[0]) for row in _EXPECTED],
)
def test_replayed_tape_reaches_the_recorded_verdict(
    sweep_id, verdict, side, phases, resolved_at, bucket, regime
):
    episode = _by_id(sweep_id)
    events = _replay(episode)

    assert len(events) == 1, "one break, one row, whatever the verdict"
    event = events[0]
    assert event.episode_type == "STOP_RUN_RECLAIM"
    assert event.verdict.value == verdict
    assert event.side == side
    assert event.level_price == episode["level_price"]
    assert event.opened_at == _ts(episode["sweep"]["at"])
    assert event.resolved_at == _ts(resolved_at)
    assert tuple(phase for phase, _ in event.transitions) == phases
    assert event.session_bucket == bucket
    assert event.instant_regime == regime
    assert event.confirmed_regime == regime


def test_the_priors_in_force_ride_on_every_row():
    """Locked decision 6: the priors ship as stated constants, so a row that
    does not carry the ones it was judged under leaves the later fit nothing to
    move away from."""
    event = _replay(_by_id(1714))[0]
    assert event.priors == {
        "min_penetration_ticks": 5.0,
        "reclaim_window_bars": 3,
        "reclaim_window_s": 600.0,
        "confirmation_deadline_s": 300.0,
        "confirmation_band_ticks": 20,
        "match_band_ticks": 10.0,
        "vacuum_lookback_s": 120.0,
        "level_identity_band_ticks": 4,
    }


def test_the_penetration_the_sweep_actually_ran_rides_on_every_row():
    """EI-5a, and DE-2's penetration primitive. `min_penetration_ticks` records
    the bar the sweep had to clear; without the depth it cleared, the log holds
    only breaks that passed and cannot say by how much, so the fit that would
    move the bar has no distribution to move it along.

    Recorded abs() for the reason the entry gate reads it that way: the stored
    displacement column is signed and is occasionally positive for a SELL sweep,
    so a raw copy would put two signs in one column.
    """
    detector = _detector()
    _sweep(detector, displacement_ticks=-7.5)

    assert detector.tracked[0].candidate.observed == {"penetration_ticks": 7.5}


@pytest.mark.parametrize(
    ("near_max_ticks", "floor"),
    [(100, 5.0), (32, 1.6), (250, 12.5), (10, 1.0)],
    ids=["gc", "es", "nq", "a-near-cut-small-enough-to-round-away"],
)
def test_the_penetration_floor_is_a_fraction_of_the_products_near_cut(near_max_ticks, floor):
    """0.05 of `near_max_ticks`, which is the per-product proxy for median
    half-hour travel (Q-LIQ.2). One tick is the hard floor: a product whose
    near cut is small enough to round the fraction toward zero would otherwise
    admit every break as an episode."""
    detector = StopRunReclaimDetector(
        instrument="GCZ6", tick_size=_GC_TICK, near_max_ticks=near_max_ticks
    )
    assert detector.min_penetration_ticks == floor


# --- the entry gate, the break character and the confirmation filter ---------
#
# Each of these isolates one rule the replay exercises only in combination.
# BROKEN_VACUUM has no arm in the four captured episodes at all: none of them
# carries a PULL_UNFILLED at the level before its break, so it is pinned here or
# nowhere.

_LEVEL = 4620.0
_AT = datetime(2026, 8, 21, 6, 44, 55, tzinfo=timezone.utc)


def _detector() -> StopRunReclaimDetector:
    return StopRunReclaimDetector(
        instrument="GCZ6", tick_size=_GC_TICK, near_max_ticks=_GC_NEAR_MAX
    )


def _sweep(detector: StopRunReclaimDetector, **overrides):
    params = {
        "at": _AT,
        "level_price": _LEVEL,
        "level_role": "support",
        "zone_width_ticks": 20,
        # Mirrors what the runner actually passes (`zone_width_ticks / 2`, the
        # half-zone `_match_level` admits a break inside) rather than a round
        # number, so a helper default can never make the recorded prior disagree
        # with the rule production matched on.
        "match_band_ticks": 10.0,
        "displacement_ticks": -6.0,
        "outcome": "BROKEN",
        "instant_regime": "DRIFT_LONG",
        "confirmed_regime": "DRIFT_LONG",
    }
    params.update(overrides)
    return detector.on_sweep(**params)


def _reclaim(detector: StopRunReclaimDetector, *, after_s: int = 65, close: float = 4620.5):
    return detector.on_bar(closed_at=_AT + timedelta(seconds=after_s), close=close)


@pytest.mark.parametrize(
    ("displacement", "opens"),
    [(-4.9, False), (-5.0, True), (5.0, True), (-0.0, False)],
    ids=["under-the-floor", "on-the-floor", "signed-positive-for-a-sell", "no-penetration"],
)
def test_the_penetration_floor_is_an_entry_gate(displacement, opens):
    """Checked once, at entry, from the sweep's own displacement taken abs():
    the column is signed and is occasionally positive for a SELL sweep. A
    candidate that never met the bar is not an episode and must not reach the
    denominator, which is why this is an entry gate rather than a condition
    re-tested at the reclaim."""
    detector = _detector()
    _sweep(detector, displacement_ticks=displacement)
    _reclaim(detector)
    resolved = detector.on_bar(closed_at=_AT + timedelta(seconds=305), close=4621.0)
    assert bool(detector.tracked) is opens
    assert resolved == []


def test_a_sweep_that_did_not_break_opens_nothing():
    detector = _detector()
    _sweep(detector, outcome="ABSORBED")
    assert detector.tracked == []


def test_a_second_sweep_at_a_live_candidate_opens_nothing():
    """One break, one candidate. A second row for the same break would double
    count it in the base rate the log exists to measure."""
    detector = _detector()
    _sweep(detector)
    _sweep(detector, at=_AT + timedelta(seconds=20))
    assert len(detector.tracked) == 1


def test_a_bar_completing_at_the_break_does_not_consume_the_window():
    """The bar that closes at the instant of the sweep is the PREVIOUS minute,
    so it carries nothing about the break. Counting it would silently shorten
    every reclaim window by a bar whenever a sweep landed on the boundary."""
    detector = _detector()
    _sweep(detector)
    detector.on_bar(closed_at=_AT, close=4610.0)
    assert detector.tracked[0].bars_left == 3


def test_a_pull_before_the_break_makes_it_a_vacuum_break():
    """Section 5.6: a PULL_UNFILLED at the level makes the reclaim MORE
    meaningful, not less. It rides as a phase name rather than a column,
    because that is where a per-pattern fact is queryable without giving every
    other pattern a field it has no use for."""
    detector = _detector()
    detector.on_marker(
        at=_AT - timedelta(seconds=30), state="PULL_UNFILLED", price_level=_LEVEL, side="BUY"
    )
    _sweep(detector)
    assert detector.tracked[0].candidate.phase == "BROKEN_VACUUM"


def test_a_pull_after_the_break_does_not_backdate_the_character():
    detector = _detector()
    _sweep(detector)
    detector.on_marker(
        at=_AT + timedelta(seconds=30), state="PULL_UNFILLED", price_level=_LEVEL, side="BUY"
    )
    assert detector.tracked[0].candidate.phase == "BROKEN"


def test_a_stale_pull_does_not_reach_the_break():
    detector = _detector()
    detector.on_marker(
        at=_AT - timedelta(seconds=121), state="PULL_UNFILLED", price_level=_LEVEL, side="BUY"
    )
    _sweep(detector)
    assert detector.tracked[0].candidate.phase == "BROKEN"


def test_the_pull_memory_stays_bounded():
    """The prune is a memory bound rather than a guard: what decides the break
    character is the horizon in `_break_phase`, measured from the break. This
    is still worth pinning, because the detector runs for weeks and an
    unpruned list of every pull in that time is a leak nothing else would
    show."""
    detector = _detector()
    for minute in range(20):
        detector.on_marker(
            at=_AT + timedelta(minutes=minute),
            state="PULL_UNFILLED",
            price_level=_LEVEL,
            side="BUY",
        )
    assert len(detector.recent_pulls) == 3


def test_a_pull_away_from_the_level_does_not_reach_the_break():
    """A tick either side is the whole of "at the level" here. The wider
    confirmation band would let a pull two dollars away characterise a break it
    had nothing to do with."""
    detector = _detector()
    detector.on_marker(
        at=_AT - timedelta(seconds=30),
        state="PULL_UNFILLED",
        price_level=_LEVEL - 0.2,
        side="BUY",
    )
    _sweep(detector)
    assert detector.tracked[0].candidate.phase == "BROKEN"


@pytest.mark.parametrize(
    ("at_offset_s", "side", "price", "promotes"),
    [
        (30, "BUY", _LEVEL, True),
        (-120, "BUY", _LEVEL, False),
        (30, "SELL", _LEVEL, False),
        (30, "BUY", _LEVEL + 2.1, False),
        (30, "BUY", _LEVEL + 2.0, True),
    ],
    ids=["in-window", "before-the-break", "wrong-side", "outside-the-band", "on-the-band"],
)
def test_only_a_confirming_stack_inside_the_window_promotes(
    at_offset_s, side, price, promotes
):
    """The band is the level's own zone_width_ticks, 20 here, so 2.0 dollars of
    GC either side. On the band counts; a tick past it does not.

    Every arm feeds the marker AFTER the sweep, so the before-the-break one is
    a stamp that arrives out of order rather than a marker with no candidate to
    reach. That is the case the window check actually has to survive: an
    ordered replay never exercises it, and the bus does not promise order.

    The verdicts are collected across all three calls rather than checked
    against an empty `tracked`, because a candidate that expired leaves
    `tracked` just as empty as one that promoted."""
    detector = _detector()
    _sweep(detector)
    on_marker = detector.on_marker(
        at=_AT + timedelta(seconds=at_offset_s),
        state="DEFENDED_LEVEL",
        price_level=price,
        side=side,
    )
    on_reclaim = _reclaim(detector)
    later = detector.on_bar(closed_at=_AT + timedelta(seconds=400), close=4621.0)
    verdicts = [event.verdict.value for event in on_marker + on_reclaim + later]
    assert verdicts == (["PROMOTED"] if promotes else ["EXPIRED"])


@pytest.mark.parametrize(
    ("close", "reclaims"),
    [(4620.1, True), (4620.0, False), (4619.9, False)],
    ids=["back-above", "exactly-at-the-level", "still-below"],
)
def test_the_reclaim_needs_a_close_back_THROUGH_the_level(close, reclaims):
    """A close sitting exactly on the level is not back above it. The break is
    still unanswered there, and counting it would promote the one shape a
    trader would not take."""
    detector = _detector()
    _sweep(detector)
    _reclaim(detector, close=close)
    expected = "RECLAIMED" if reclaims else "BROKEN"
    assert detector.tracked[0].candidate.phase == expected


def test_an_absorption_on_the_defending_side_confirms_too():
    """5.6 names the confirming absorption and the DEFENDED_LEVEL stack in one
    breath, so both routes exist. The absorbing side is what has to match: a
    seller absorbing at a support is not confirming a long reclaim."""
    detector = _detector()
    _sweep(detector)
    detector.on_absorption(
        at=_AT + timedelta(seconds=30), price_level=_LEVEL, absorbing_side="BUY"
    )
    resolved = _reclaim(detector)
    assert [event.verdict.value for event in resolved] == ["PROMOTED"]


@pytest.mark.parametrize(
    ("state", "confirms"),
    [("DEFENDED_LEVEL", True), ("ABSORPTION", True), ("PULL_UNFILLED", False)],
)
def test_only_a_stacking_marker_state_confirms(state, confirms):
    """A pull is the opposite of a defence, so it must not confirm even when it
    lands on the defending side inside the window."""
    detector = _detector()
    _sweep(detector)
    detector.on_marker(
        at=_AT + timedelta(seconds=30), state=state, price_level=_LEVEL, side="BUY"
    )
    assert detector.tracked[0].confirmed is confirms


def test_the_expiry_deadline_is_inclusive():
    """An event landing exactly on the deadline resolves it. Otherwise a
    candidate whose tape ends on that instant never resolves at all, and an
    unresolved candidate is a row the log silently never gets."""
    detector = _detector()
    _sweep(detector)
    _reclaim(detector)
    resolved = detector.on_bar(closed_at=_AT + timedelta(seconds=65 + 300), close=4621.0)
    assert [event.verdict.value for event in resolved] == ["EXPIRED"]


def test_expiry_is_stamped_at_the_deadline_not_at_the_arriving_event():
    """The deadline is when the episode expired; the detector only notices on
    the next event fed to it. Stamping the arrival would make every expired
    duration a function of feed cadence, which is the one thing a fitted prior
    must not depend on."""
    detector = _detector()
    _sweep(detector)
    _reclaim(detector)
    resolved = detector.on_bar(closed_at=_AT + timedelta(seconds=65 + 423), close=4621.0)
    assert resolved[0].resolved_at == _AT + timedelta(seconds=65 + 300)


# --- what the P2 gate found (2026-08-24) -------------------------------------
#
# Three defects the two review legs reached, each pinned here before the fix.
# The first is the blocker, and it is the only path in this detector that
# violates locked decision 3 SILENTLY: the row is not wrong, it is absent, and
# the exception that loses it is swallowed by the bus.


def test_a_confirmation_stamped_behind_the_reclaim_still_produces_its_row():
    """The bus does not promise order, so a DEFENDED_LEVEL stamped inside the
    window can arrive after the bar that reclaimed. That confirmation is real
    and the episode promoted; what must not happen is the row going missing.

    `_close` used to remove the candidate from `tracked` and only then call
    `resolve`, which rejects a stamp behind the RECLAIMED transition and raises.
    The candidate was gone by then, so no later expiry could recover it and the
    episode left no row at all. Both review legs reproduced this independently.
    """
    detector = _detector()
    _sweep(detector)
    _reclaim(detector, after_s=65)
    resolved = detector.on_marker(
        at=_AT + timedelta(seconds=30),
        state="DEFENDED_LEVEL",
        price_level=_LEVEL,
        side="BUY",
    )
    assert [event.verdict.value for event in resolved] == ["PROMOTED"]
    assert detector.tracked == []


def test_a_confirmation_behind_the_reclaim_is_stamped_at_the_reclaim():
    """It resolved when the reclaim completed, not at the moment a late marker
    happened to be delivered. Stamping it at the marker would report a duration
    shorter than the episode actually ran, and occasionally a negative one."""
    detector = _detector()
    _sweep(detector)
    _reclaim(detector, after_s=65)
    resolved = detector.on_marker(
        at=_AT + timedelta(seconds=30),
        state="DEFENDED_LEVEL",
        price_level=_LEVEL,
        side="BUY",
    )
    assert resolved[0].resolved_at == _AT + timedelta(seconds=65)


def test_the_reclaim_window_is_bounded_in_wall_clock():
    """`RECLAIM_WINDOW_BARS` counts bars, and a bar only exists here when the
    tape printed one, so across a session halt three bars can span an hour. The
    row would then carry `reclaim_window_bars: 3` while having been given sixty
    minutes to reclaim, which biases the numerator hardest exactly at session
    edges.

    The other leg was right that empty minutes must NOT be synthesised: the
    stored `minute_bars` rows are sparse and the fixture replays them, so
    manufacturing bars the table does not hold would break that agreement. The
    bound is a deadline instead.
    """
    detector = _detector()
    _sweep(detector)
    resolved = detector.on_bar(closed_at=_AT + timedelta(seconds=3600), close=4621.0)
    assert [event.verdict.value for event in resolved] == ["INVALIDATED"]
    assert detector.tracked == []


def test_the_wall_clock_bound_is_stamped_at_the_deadline():
    """Same reasoning as the confirmation expiry: the episode ran out when the
    deadline passed, and the detector merely notices on the next event. Stamping
    the arrival would make every such duration a function of when the tape
    happened to resume."""
    detector = _detector()
    _sweep(detector)
    resolved = detector.on_bar(closed_at=_AT + timedelta(seconds=3600), close=4621.0)
    assert resolved[0].resolved_at == _AT + timedelta(
        seconds=StopRunReclaimDetector.RECLAIM_WINDOW_S
    )


def test_a_break_at_a_moved_bin_is_the_same_candidate():
    """The grid republishes a shelf at a moved bin before removing the old one,
    so two prices one tick apart are one logical level. `_already_tracked`
    compared the price with `==`, so both opened, both could reclaim on the same
    bar, and one confirmation promoted both: two rows for one interaction, in
    the numerator of the base rate this log exists to measure."""
    detector = _detector()
    _sweep(detector)
    _sweep(detector, at=_AT + timedelta(seconds=20), level_price=_LEVEL + _GC_TICK)
    assert len(detector.tracked) == 1


def test_a_resolve_that_raises_does_not_lose_the_candidate():
    """`_close` resolves before it stops tracking, and this pins that ordering
    on its own rather than through a caller.

    The clamp in `_confirm` closes the one path that reached this today, so a
    mutation putting the removal back first survives every other arm in this
    file. That makes the ordering unpinned, not correct-by-construction: it is
    the last thing standing between a raising `resolve` and an episode that
    leaves no row, and the next caller to close on an unclamped stamp gets no
    warning. The contract is that a failed resolve costs the row a delay, never
    the row itself, so the contract is what is asserted.
    """
    detector = _detector()
    _sweep(detector)
    _reclaim(detector, after_s=65)
    tracked = detector.tracked[0]
    with pytest.raises(ValueError, match="ran backwards"):
        detector._close(tracked, EpisodeVerdict.PROMOTED, at=_AT)
    assert detector.tracked == [tracked]


def test_a_break_at_a_genuinely_separate_level_still_opens():
    """The control for the arm above. Widening the identity band must not
    collapse two real levels into one: two supports far enough apart are two
    episodes, and dropping the second biases the log toward quiet tape."""
    detector = _detector()
    _sweep(detector)
    _sweep(detector, at=_AT + timedelta(seconds=20), level_price=_LEVEL - 4.0)
    assert len(detector.tracked) == 2


# --- Batch 4: the three items the P2 gate carried to the operator -------------
#
# M7 is the first three arms and it is a LABELLING defect, not the semantic one
# the gate reported. `_confirm` takes one `side` parameter that means two
# different things depending on the caller: `on_absorption` passes a genuine
# defending side, and `on_marker` passes what `dynamics.py` derives as
# `"SELL" if price > mid else "BUY"`, which is a position label. The marker
# gate still earns its place, for a reason unrelated to who is defending: it is
# what stops a stack forming while price is still on the broken side of the
# level from arming a reclaim that has not happened. So its BEHAVIOUR does not
# change here, deliberately, and there is no arm below asserting that it did.
#
# What changes is that the confirming route is recorded. Today the row cannot
# say which of the two promoted it, so M7 can only be argued; with the route in
# `transitions` it can be measured, which is what locked decision 3 requires
# when it says every fit must be computable from this log alone.


def test_a_marker_confirmation_records_which_route_confirmed_it():
    """A DEFENDED_LEVEL stack promoted this one, and the row has to say so."""
    detector = _detector()
    _sweep(detector)
    detector.on_marker(
        at=_AT + timedelta(seconds=30),
        state="DEFENDED_LEVEL",
        price_level=_LEVEL,
        side="BUY",
    )
    resolved = _reclaim(detector)
    assert [phase for phase, _ in resolved[0].transitions] == [
        "BROKEN",
        "CONFIRMED_MARKER",
        "RECLAIMED",
    ]


def test_an_absorption_confirmation_records_which_route_confirmed_it():
    """The other route, and the one whose `side` is a real defending side. The
    two are indistinguishable on the row today, which is the whole of M7."""
    detector = _detector()
    _sweep(detector)
    detector.on_absorption(
        at=_AT + timedelta(seconds=30), price_level=_LEVEL, absorbing_side="BUY"
    )
    resolved = _reclaim(detector)
    assert [phase for phase, _ in resolved[0].transitions] == [
        "BROKEN",
        "CONFIRMED_ABSORPTION",
        "RECLAIMED",
    ]


def test_a_route_recorded_behind_the_reclaim_is_clamped_forward():
    """B1's shape, reached by the new path, so it is pinned on the new path.

    `advance` runs `_require_forward` exactly as `resolve` does, so recording
    the route without the same `max(at, last_transition_at)` clamp `_confirm`
    already applies to its resolution would raise on a late marker, the bus
    would swallow it, and the episode would leave no row at all. That is the
    blocker this gate opened with, and adding a second transition is a second
    way to reach it.
    """
    detector = _detector()
    _sweep(detector)
    _reclaim(detector, after_s=65)
    resolved = detector.on_marker(
        at=_AT + timedelta(seconds=30),
        state="DEFENDED_LEVEL",
        price_level=_LEVEL,
        side="BUY",
    )
    assert [event.verdict.value for event in resolved] == ["PROMOTED"]
    # The route assertion has to come first and has to be explicit. Without it
    # this arm passes on TODAY's code, where the only transitions are BROKEN and
    # RECLAIMED: they are already ordered, so the ordering check below is
    # satisfied vacuously and the test would be green for a reason that has
    # nothing to do with what it claims to pin.
    phases = [phase for phase, _ in resolved[0].transitions]
    assert phases == ["BROKEN", "RECLAIMED", "CONFIRMED_MARKER"]
    stamps = [stamp for _, stamp in resolved[0].transitions]
    assert stamps == sorted(stamps)
    assert stamps[-1] == _AT + timedelta(seconds=65)


def test_an_unconfirmed_episode_records_no_route_at_all():
    """The control, and it is GREEN before the change as well as after.

    That is what a control is for here. A route recorded unconditionally would
    satisfy every arm above, because each of those asserts a route is present
    rather than that it is earned. This is the only arm that can fail on that
    implementation, so it is the one carrying the discrimination.

    The exact list is asserted rather than the absence of a prefix: an episode
    that never reclaimed and never confirmed has exactly one transition, and
    checking only for the absence of CONFIRMED_ would pass an implementation
    that recorded some other spurious phase instead.
    """
    detector = _detector()
    _sweep(detector)
    resolved = detector.on_bar(closed_at=_AT + timedelta(seconds=700), close=4619.0)
    assert resolved[0].verdict is EpisodeVerdict.INVALIDATED
    assert [phase for phase, _ in resolved[0].transitions] == ["BROKEN"]


def test_the_matching_band_rides_on_the_row_beside_the_confirmation_band():
    """The band asymmetry is a RECORDING defect rather than a constant defect.

    The two bands answer different questions and should not be equal. Matching
    asks "was this break at this level", which wants to be tight, because a
    break far from a level is not that level's break. Confirming asks "is there
    defensive size near this level", which can legitimately be looser, because
    resting size sits in a shelf around a level rather than at a point.

    What is wrong is that `priors` records only the second, so the asymmetry
    cannot be measured from the log and the ruling cannot be revisited on
    evidence. Locked decision 6 says a prior ships as a stated constant and
    rides on every row, and only one of these two does.
    """
    detector = _detector()
    _sweep(detector, match_band_ticks=10.0)
    priors = detector.tracked[0].candidate.priors
    assert priors["match_band_ticks"] == 10.0
    assert priors["confirmation_band_ticks"] == 20


def test_the_route_is_recorded_once_however_many_markers_confirm():
    """A level is defended repeatedly while a reclaim holds, so the route is a
    property of the episode rather than a running tally.

    Fixture 1714 alone takes four confirming markers inside its window. Without
    the once-only guard the row carries the same route three redundant times,
    and each repeat drags `last_transition_at` forward, which is the mechanism
    the arm below pins.
    """
    detector = _detector()
    _sweep(detector)
    for offset in (30, 40, 50):
        detector.on_marker(
            at=_AT + timedelta(seconds=offset),
            state="DEFENDED_LEVEL",
            price_level=_LEVEL,
            side="BUY",
        )
    resolved = _reclaim(detector)
    assert [phase for phase, _ in resolved[0].transitions] == [
        "BROKEN",
        "CONFIRMED_MARKER",
        "RECLAIMED",
    ]


def test_a_reclaim_bar_closing_behind_a_confirmation_still_produces_its_row():
    """B1's shape a THIRD time, and this one is manufactured by the fix for it.

    Recording the route as a transition moves `last_transition_at`, and
    `_require_forward` measures every later event against it. Before the route
    existed, only RECLAIMED moved that clock and bars close in order, so it was
    monotone by construction. Now a confirmation from a later minute that the
    bus delivers early sits ahead of a bar close that is still legitimately
    coming, `advance` raises inside the handler, the bus swallows it, and the
    episode leaves no row at all.

    The deadline is asserted separately because it must NOT be clamped: it is a
    wall-clock window measured from when the reclaim actually happened, so
    clamping it would silently extend the confirmation window.
    """
    detector = _detector()
    _sweep(detector)
    detector.on_marker(
        at=_AT + timedelta(seconds=200),
        state="DEFENDED_LEVEL",
        price_level=_LEVEL,
        side="BUY",
    )
    resolved = detector.on_bar(closed_at=_AT + timedelta(seconds=120), close=4620.5)

    assert [event.verdict.value for event in resolved] == ["PROMOTED"]
    stamps = [stamp for _, stamp in resolved[0].transitions]
    assert stamps == sorted(stamps)
    assert [phase for phase, _ in resolved[0].transitions] == [
        "BROKEN",
        "CONFIRMED_MARKER",
        "RECLAIMED",
    ]


def test_an_invalidating_bar_closing_behind_a_confirmation_still_produces_its_row():
    """The same clamp on the branch nobody expects to need it, found by mutation.

    Dropping the forward clamp from the INVALIDATED close survived every other
    arm here, because the reading that makes this branch look safe is wrong: a
    confirmation seems like something that only happens to episodes which go on
    to promote, so the branch where the window runs out seems unable to have a
    recorded route ahead of it. It can. `confirmed` is set by the FIRST
    confirming event whether or not a reclaim ever arrives, so a level defended
    once and then abandoned records its route and is then invalidated by the bar
    that exhausts the window, which closes behind that route whenever the bus
    delivers the marker early.

    That is B1 on the denominator side, and it is the worse side to lose it on.
    A promotion that never arrives is a missing success; an invalidation that
    never arrives silently shrinks the base rate the whole log exists to
    measure.
    """
    detector = _detector()
    _sweep(detector)
    # Two bars closing below the broken support, so nothing reclaims and the
    # three-bar window simply runs down.
    detector.on_bar(closed_at=_AT + timedelta(seconds=65), close=4619.0)
    detector.on_bar(closed_at=_AT + timedelta(seconds=125), close=4619.0)
    detector.on_marker(
        at=_AT + timedelta(seconds=200),
        state="DEFENDED_LEVEL",
        price_level=_LEVEL,
        side="BUY",
    )
    resolved = detector.on_bar(closed_at=_AT + timedelta(seconds=185), close=4619.0)

    assert [event.verdict.value for event in resolved] == ["INVALIDATED"]
    stamps = [stamp for _, stamp in resolved[0].transitions]
    assert stamps == sorted(stamps)
    assert [phase for phase, _ in resolved[0].transitions] == ["BROKEN", "CONFIRMED_MARKER"]
