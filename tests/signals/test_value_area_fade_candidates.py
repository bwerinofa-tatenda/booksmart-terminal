"""Value-area excursion fade candidate source — spec pins (sprint 1, raw condition).

Design authority is ``docs/value-area-trigger-spec.md``; every expected value here
is worked out by hand from the spec's own numbers (§1's condition table, §3.2's
field contract, Q1/Q2b/Q4/Q6 rulings) and from the LOCKED ES product row, never
re-derived from the module under test.

Seam: ``build_construction_menu`` -> ``assess_construction``. Nothing here calls a
private helper, and the ctx dicts are the shapes ``context_engine`` publishes.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.signals import construction as C
from booksmart.signals import geometry as G

NOW = datetime(2026, 8, 3, 15, 0, 0, tzinfo=timezone.utc)

# Hand-picked ES geometry. Value area [5290.0, 5300.0]; a poke to 5302.0 is
# 8 ticks (0.25 each) beyond VAH — deeper than the 1-tick topology slop, which
# is the case Q1 says the VA boundary cannot anchor.
VAH = 5300.0
VAL = 5290.0
POC = 5295.0
POKE_ABOVE = 5302.0
POKE_BELOW = 5288.0
# The high the excursion actually reached before price retraced to POKE_ABOVE.
# Deliberately NOT equal to any live price used below, so the shipped anchor
# (live reference) and Q1's ruled anchor (excursion extreme) are distinguishable.
EXCURSION_EXTREME_ABOVE = 5308.0

# Deliberately not a round offset and deliberately not ``NOW``: nothing that
# re-computes a timestamp from the clock can reproduce this string.
ONSET_FRESH = (NOW - timedelta(seconds=600, microseconds=123456)).isoformat()
ONSET_STALE = (NOW - timedelta(seconds=700)).isoformat()

_UNSET = object()  # "caller said nothing", distinct from an explicit None

# How long the settled profile under VAH/VAL has been accumulating. The default
# is a mature session, because every fixture that is not ABOUT maturity needs a
# value area the fade is allowed to read.
COVERAGE_START = (NOW - timedelta(hours=6)).isoformat()
COVERAGE_END = (NOW - timedelta(seconds=1)).isoformat()

# Default retrace off the excursion extreme: 4 ES ticks, past the 2-tick
# entry_live_tolerance floor the fade declines under and well inside the
# 16-tick anchor reach, so a default fixture is both offered and selectable.
_DEFAULT_RETRACE = 1.0


def _es() -> C.ConstructionParams:
    """The ES params exactly as production builds them (locked-table factory)."""
    return C.construction_params_for_product(
        "ES", tick=0.25, level_grid_ticks=16, min_t1_ticks=10,
        front_run_ticks=1, strong_front_run_ticks=2, block_min_size=2000,
    )


def _gc() -> C.ConstructionParams:
    """The GC params, for the pins that must not read as an ES constant."""
    return C.construction_params_for_product(
        "GC", tick=0.10, level_grid_ticks=20, min_t1_ticks=30,
        front_run_ticks=2, strong_front_run_ticks=3, block_min_size=20,
    )


def _nq() -> C.ConstructionParams:
    """The NQ params. Its floor is 12 ticks, so it is the row that kills a
    hardcoded ES tolerance that GC cannot: 2 ES ticks and 5 GC ticks are the
    same 0.50 in price, and 12 NQ ticks are not."""
    return C.construction_params_for_product(
        "NQ", tick=0.25, level_grid_ticks=60, min_t1_ticks=75,
        front_run_ticks=4, strong_front_run_ticks=6, block_min_size=50,
    )


def _ctx(
    *,
    live: float,
    vah: float | None = VAH,
    val: float | None = VAL,
    onset: object = ONSET_FRESH,
    onset_key: bool = True,
    extreme: object = _UNSET,
    extreme_key: bool = True,
    side: object = _UNSET,
    session_high: float | None = None,
    session_low: float | None = None,
    coverage_start: object = COVERAGE_START,
    coverage_end: object = COVERAGE_END,
    coverage_keys: bool = True,
    tick_sources_dark: bool = False,
    extra: dict | None = None,
) -> dict:
    if extreme_key and extreme is _UNSET:
        # Default: an excursion that HAS retraced off its extreme, which is what
        # the producer publishes on every sample that does not extend the run.
        # The un-retraced state (extreme == live) is the one the fade declines,
        # so tests about it, and tests that need Q1's anchor to be a
        # distinguishable number, pass ``extreme=`` explicitly.
        if vah is not None and live > vah:
            extreme = live + _DEFAULT_RETRACE
        elif val is not None and live < val:
            extreme = live - _DEFAULT_RETRACE
        else:
            extreme = live  # inside value: no fade either way
    # The session range CONTAINS the excursion extreme: the producer takes both
    # off traded prices, so an extreme outside it is a shape the engine cannot
    # publish. Defaults only; an explicit session_high/low is a test's own point.
    reached = [live, extreme] if isinstance(extreme, (int, float)) else [live]

    vp: dict = {
        "instrument": "ESU6",
        "poc": POC,
        "value_area_high": vah,
        "value_area_low": val,
        "session_high": (
            session_high
            if session_high is not None
            else max(*reached, vah if vah is not None else live)
        ),
        "session_low": (
            session_low
            if session_low is not None
            else min(*reached, val if val is not None else live)
        ),
        "high_volume_nodes": [],
        "low_volume_nodes": [],
    }
    if coverage_keys:
        vp["coverage_start"] = coverage_start
        vp["coverage_end"] = coverage_end
    if onset_key:
        vp["excursion_started_at"] = onset
    if extreme_key:
        vp["excursion_extreme"] = extreme
    if side is _UNSET:
        # The side the producer would publish for this live price, so the
        # provenance guard sees a consistent run unless a test says otherwise.
        if vah is not None and live > vah:
            side = "above"
        elif val is not None and live < val:
            side = "below"
        else:
            side = None
    vp["excursion_side"] = side
    # ``tick_sources_dark`` drops leg 1 and leg 2 of ``_resolve_live_reference``
    # so the caller's ``heatmap_key_levels`` resolve the live price instead. That
    # is the real dark-tick slot, not a simulated one: it is 26 to 32% of ES/NQ
    # slots, and it is the only state in which the live reference can sit past a
    # carried extreme.
    ctx: dict = {"volume_profile": vp}
    if not tick_sources_dark:
        ctx["delta"] = {"last_price": live}
    if extra:
        ctx.update(extra)
    return ctx


def _fade(menu: C.ConstructionMenu) -> list:
    return [c for c in menu.candidates if c.scenario == "VALUE_EXCURSION_FADE"]


# ── anchor topology (Q1) ─────────────────────────────────────────────────────
#
# Spec §6 Q1 (CLOSED, RULED 2026-07-30) and §3.2's ``stop_reference`` row rule
# that ``anchor_price`` and ``stop_reference`` are the EXCURSION EXTREME (poke
# high for a SHORT), "so required_stop lands beyond the poke, not beyond the
# boundary". Closed 2026-08-05 by the producer-side ``excursion_extreme`` key;
# ``session_high``/``session_low`` are NOT that quantity (session-scoped,
# cleared at ``reset_session`` — ``volume_profile/tracker.py:143,160``), so the
# fixtures below set the extreme to a number no session field would supply.
#
# Every fixture here keeps the live price and the excursion extreme deliberately
# DIFFERENT, so a regression back to the live anchor turns them red.


def test_deep_excursion_anchors_the_excursion_extreme() -> None:
    """Q1: the anchor and the stop are the poke high, not the live price.

    Retraced poke: the excursion reached 5308.0 and price is now back at 5302.0,
    still 8 ticks (0.25 each) beyond VAH. Q1 rules the anchor to 5308.0, which
    is what puts ``required_stop`` beyond the poke instead of a tick beyond the
    entry. Mutation that must go red: anchor -> the VA boundary, or back to the
    live reference.
    """
    ctx = _ctx(live=POKE_ABOVE, extreme=EXCURSION_EXTREME_ABOVE)
    menu = C.build_construction_menu(ctx, NOW, _es())
    assert menu.status == "MENU_OK"
    cand = _fade(menu)[0]

    assert cand.anchor_price == EXCURSION_EXTREME_ABOVE   # 5308.0, by hand
    assert cand.anchor_price != VAH                       # not the boundary
    assert cand.anchor_price != ctx["delta"]["last_price"]  # not the live price
    assert cand.stop_reference == EXCURSION_EXTREME_ABOVE
    # The stop now sits beyond the poke: 24 ticks of room, not the 1 tick the
    # live anchor allowed.
    assert (cand.anchor_price - POKE_ABOVE) / 0.25 == 24.0


def test_shallow_excursion_anchored_at_its_extreme_passes_entry_topology() -> None:
    """Q1's own argument, pinned: the extreme satisfies H5 where the boundary cannot.

    A SHORT clears ``H5_ENTRY_TOPOLOGY`` only when entry <= anchor + 1 tick. The
    extreme is above the entry, so it clears; the VA boundary (5300.0, below the
    5302.0 entry by 8 ticks) is the case Q1 says cannot anchor. Extreme chosen
    inside the 16-tick ES anchor reach so selection is reached at all — see the
    retrace pin below for what happens when it is not.
    """
    near_extreme = 5304.0  # 8 ticks above the entry, within the 16-tick reach
    menu = C.build_construction_menu(
        _ctx(live=POKE_ABOVE, extreme=near_extreme), NOW, _es()
    )
    cand = _fade(menu)[0]
    assert cand.anchor_price == near_extreme

    signal = {"signal_type": "SHORT", "entry_price": POKE_ABOVE,
              "stop_loss": 5309.0, "targets": []}
    a = C.assess_construction(signal, menu, POKE_ABOVE, _es(),
                              require_declaration=False)
    assert a.recipe_status == "PASS"
    assert a.selected_anchor == near_extreme


def test_retrace_beyond_the_anchor_reach_cannot_be_selected() -> None:
    """Q1's unforeseen cost, recorded so it is measured and not discovered live.

    ``_select_recipe`` filters ``|entry - anchor| <= entry_anchor_max_ticks *
    tick`` (ES 16 ticks = 4.0) BEFORE the topology rule Q1 was reasoned from.
    Anchoring at the extreme therefore makes a fade unselectable once price has
    retraced further than that reach from its own poke: 5308.0 -> 5302.0 is 24
    ticks, so the candidate is offered and then filtered out.

    This is the behaviour, not an endorsement of it. The fade is still OFFERED,
    so a reach change alone would revive it; A5's emission numbers must be read
    knowing deep retraces are absent.
    """
    menu = C.build_construction_menu(
        _ctx(live=POKE_ABOVE, extreme=EXCURSION_EXTREME_ABOVE), NOW, _es()
    )
    assert _fade(menu)[0].anchor_price == EXCURSION_EXTREME_ABOVE  # offered

    signal = {"signal_type": "SHORT", "entry_price": POKE_ABOVE,
              "stop_loss": 5309.0, "targets": []}
    a = C.assess_construction(signal, menu, POKE_ABOVE, _es(),
                              require_declaration=False)
    assert a.recipe_status == "H5_NO_RECIPE"   # not H5_ENTRY_TOPOLOGY
    assert a.selected_anchor is None
    # The reach, by hand: 24 ticks retraced against 16 ticks allowed.
    assert (EXCURSION_EXTREME_ABOVE - POKE_ABOVE) / 0.25 == 24.0
    assert _es().entry_anchor_max_ticks == 16


def test_stop_now_lands_beyond_the_poke_which_is_what_q1_is_for() -> None:
    """Q1's PURPOSE, not just its input field: the tight stop is now rejected.

    ``0368ae7`` recorded the defect Q1 exists to close, "H6 accepts a one-tick
    stop inside a 24-tick excursion". Pinning ``stop_reference`` alone does not
    pin that; this resolves it through ``assess_construction``, where H6 lives.

    By hand from the LOCKED ES row: anchor 5304.0, ``stop_buffer_ticks`` 1 at a
    0.25 tick, so a SHORT's stop must sit at or beyond 5304.25. The pre-Q1 stop
    of 5302.25 (one tick above a 5302.0 entry) is inside the poke and fails.

    Mutation that must go red: ``stop_reference`` back to the live reference,
    which drops the boundary to 5302.25 and lets the tight stop pass.
    """
    near_extreme = 5304.0
    menu = C.build_construction_menu(
        _ctx(live=POKE_ABOVE, extreme=near_extreme), NOW, _es()
    )
    signal = {"signal_type": "SHORT", "entry_price": POKE_ABOVE,
              "stop_loss": 5302.25, "targets": []}
    a = C.assess_construction(signal, menu, POKE_ABOVE, _es(),
                              require_declaration=False)

    assert a.recipe_status == "PASS"                    # the recipe is selected
    assert a.stop_status == "H6_STOP_NOT_BEHIND_ANCHOR"  # and its stop is not
    assert a.stop_boundary == 5304.25
    assert a.stop_boundary != POKE_ABOVE + 0.25        # NOT the live-anchored 5302.25

    # Control: a stop actually beyond the poke passes the same check.
    ok = C.assess_construction(
        {"signal_type": "SHORT", "entry_price": POKE_ABOVE,
         "stop_loss": 5304.50, "targets": []},
        menu, POKE_ABOVE, _es(), require_declaration=False,
    )
    assert ok.stop_status == "PASS"

    # The configuration this test did NOT cover, found by the 2026-08-05 council:
    # at the onset sample the extreme IS the live price, H6's boundary collapses
    # to 5302.25, and the exact stop rejected above PASSES. What closes it is the
    # candidate not existing there, not H6, so assert it at H5.
    at_extreme = C.build_construction_menu(
        _ctx(live=POKE_ABOVE, extreme=POKE_ABOVE), NOW, _es()
    )
    tight = C.assess_construction(signal, at_extreme, POKE_ABOVE, _es(),
                                  require_declaration=False)
    assert tight.recipe_status == "H5_NO_RECIPE"
    assert tight.stop_boundary is None


def test_confidence_is_measured_at_the_live_price_not_at_the_anchor() -> None:
    """The commit's own stated decision, on a fixture that can tell them apart.

    §3.2's scalar answers "how far outside value is price NOW", which Q1 does
    not rule. Every other confidence fixture has extreme == live and therefore
    cannot distinguish the two. Here they differ: live depth 2.0 / width 10.0 =
    0.2, while the extreme would give 8.0 / 10.0 = 0.8.

    Mutation that must go red: measure depth from the anchor.
    """
    menu = C.build_construction_menu(
        _ctx(live=POKE_ABOVE, extreme=EXCURSION_EXTREME_ABOVE), NOW, _es()
    )
    cand = _fade(menu)[0]

    assert cand.anchor_price == EXCURSION_EXTREME_ABOVE   # anchored at the poke
    assert cand.confidence == pytest.approx(0.2)          # but measured live
    assert cand.confidence != pytest.approx(0.8)


def test_extreme_from_the_other_sides_run_is_rejected_by_provenance() -> None:
    """A carried above-side extreme must not anchor a below-side LONG.

    The producer holds excursion state through a price-unknown slot (D1's carry
    branch, ~26-32% of ES/NQ slots have no tick feed) while the settled value
    area is recomputed continuously. Let the VA jump past the carried extreme
    and the arithmetic alone is satisfied: an above-side poke high of 5310.0 is
    genuinely "below VAL" once VAL is 5312.0, so a LONG would anchor and stop on
    the high of an unrelated short-side excursion. Only the run's own side can
    reject it.

    Mutation that must go red: drop the ``excursion_side`` guard.
    """
    # VAH is 8.0 above VAL rather than the 0.50 this fixture originally used, so
    # the band clears the ES width floor (4.00) and cannot be what rejects here.
    ctx = _ctx(live=5311.5, vah=5320.0, val=5312.0, extreme=5310.0, side="above")
    menu = C.build_construction_menu(ctx, NOW, _es())

    assert menu.status == "MENU_OK"
    assert _fade(menu) == []

    # Control: the identical geometry with a below-side run DOES propose, so the
    # rejection above is the provenance guard and not some other filter.
    ok = C.build_construction_menu(
        _ctx(live=5311.5, vah=5320.0, val=5312.0, extreme=5310.0, side="below"),
        NOW, _es(),
    )
    cand = _fade(ok)[0]
    assert cand.direction == "LONG"
    assert cand.anchor_price == 5310.0


@pytest.mark.parametrize(
    "side",
    [
        pytest.param(None, id="side_null"),
        pytest.param("", id="side_empty"),
        pytest.param("ABOVE", id="side_wrong_case"),
    ],
)
def test_absent_or_unusable_side_proposes_nothing(side) -> None:
    """Fail closed, same as every other producer field this recipe reads."""
    menu = C.build_construction_menu(
        _ctx(live=POKE_ABOVE, extreme=EXCURSION_EXTREME_ABOVE, side=side),
        NOW, _es(),
    )
    assert menu.status == "MENU_OK"
    assert _fade(menu) == []


@pytest.mark.parametrize(
    "extreme",
    [
        pytest.param(VAH, id="extreme_at_the_boundary"),
        pytest.param(5299.0, id="extreme_inside_value"),
    ],
)
def test_extreme_not_beyond_its_boundary_proposes_nothing(extreme) -> None:
    """A settled VA can move underneath a carried extreme. Fail closed, per Q6.

    This behaviour is now carried by the retrace floor, not by a separate
    ``beyond`` check. The 2026-08-05 council showed that deleting the dedicated
    guard left every test green, and the proof is short: the direction requires
    the live reference to be outside value, and the floor requires the anchor to
    be a further ``entry_live_tolerance_ticks`` out, so an admitted anchor cannot
    be inside value. The guard was removed rather than left as an inert branch
    with a mutation claim that did not hold. The behaviour it named still has to
    hold, which is what this test is for.

    Mutation that must go red: drop the retrace floor. Both parameters then
    anchor inside value and propose a SHORT with the stop on the wrong side.
    """
    menu = C.build_construction_menu(
        _ctx(live=POKE_ABOVE, extreme=extreme), NOW, _es()
    )
    assert menu.status == "MENU_OK"
    assert _fade(menu) == []


def test_short_entry_above_its_anchor_fails_topology() -> None:
    """H5's generic topology rule: a SHORT entry more than one tick above its anchor.

    Two ticks above the anchor, so it fails whatever the anchor is. This is the
    control that H5 is live on this path at all; it constrains nothing about
    where the anchor comes from.
    """
    menu = C.build_construction_menu(_ctx(live=POKE_ABOVE), NOW, _es())
    cand = _fade(menu)[0]
    signal = {"signal_type": "SHORT", "entry_price": cand.anchor_price + 0.50,
              "stop_loss": 5303.0, "targets": []}
    a = C.assess_construction(signal, menu, cand.anchor_price + 0.50, _es(),
                              require_declaration=False)
    assert a.recipe_status == "H5_ENTRY_TOPOLOGY"


# ── where the trade lives, vs the Q1 anchor (§1.5 / §1.7) ────────────────────
#
# Q1 rules ``anchor_price`` and ``stop_reference`` to the excursion extreme, and
# its ruling text reasons only about ``_select_recipe``'s grid-reach filter and
# the H5 topology rule. It does NOT rule the two other things the anchor was
# incidentally carrying while every producer had ``anchor == live``:
#
#   §1.5 "``_usable_magnets`` direction-filters strictly beyond ENTRY"
#   §1.7 the void segment the stop must clear, which is the span price
#        traverses from the trade to the stop.
#
# For a SHORT the extreme sits ABOVE the live price, so an anchor-sourced filter
# admits magnets between the live price and the poke high: targets behind the
# entry. These pin the separation, and every number below is worked out by hand
# from the fixture geometry.


def test_short_fade_is_not_offered_a_target_behind_its_entry() -> None:
    """§1.5: suggestions are beyond the ENTRY, and 5305.0 is behind a 5302.0 SHORT.

    The magnet sits between the live reference (5302.0) and the Q1 anchor
    (5308.0), so an anchor-sourced filter admits it: ``_signed_distance`` for a
    SHORT is ``anchor - price`` = 3.0 > 0. Filtered from where the trade lives
    it is -3.0 and drops out.

    Mutation that must go red: source the suggestions from the anchor.
    """
    ctx = _ctx(
        live=POKE_ABOVE,
        extreme=EXCURSION_EXTREME_ABOVE,
        extra={"heatmap_targets_ranked": [{"tier": "C", "price_zone": 5305.0}]},
    )
    menu = C.build_construction_menu(ctx, NOW, _es())
    cand = _fade(menu)[0]

    assert cand.direction == "SHORT"
    assert cand.anchor_price == EXCURSION_EXTREME_ABOVE  # Q1 stands, untouched
    # Control: the magnet IS in the catalogue, so its absence below is the
    # direction filter and not a magnet that was never built.
    assert 5305.0 in [m.price for m in menu.catalogue]

    assert 5305.0 not in cand.target_suggestions
    assert all(p < POKE_ABOVE for p in cand.target_suggestions)


def test_the_void_segment_runs_from_where_the_trade_lives_not_from_the_extreme() -> None:
    """§1.7: the stop must clear the voids it TRAVERSES, and 5306.5-5307.5 is not one.

    Geometry by hand: live 5305.0 (a shallow retrace, so the entry clears both
    ES's 16-tick anchor reach and its entry-live tolerance), Q1 anchor 5308.0,
    declared entry 5305.0, declared stop 5306.0. HVN peaks 5306.5 / 5307.5 bound
    an LVN at 5307.0, so the void interval is (5306.5, 5307.5), entirely ABOVE
    the stop, and therefore on a stretch price never covers going from 5305.0 to
    5306.0. Anchored at the extreme the segment is [5306.0, 5308.0] and swallows
    it; anchored where the trade lives it is [5305.0, 5306.0] and does not.

    The stop here is deliberately not behind its anchor (H6 FAIL, asserted as a
    control) because that is the only case in which the segment's origin is
    observable at all: once the stop IS beyond the extreme it already clears
    every interval below it, which is why this moved silently.

    Mutation that must go red: run the segment from the anchor.
    """
    ctx = _ctx(live=5305.0, extreme=EXCURSION_EXTREME_ABOVE)
    ctx["volume_profile"]["high_volume_nodes"] = [{"price": 5306.5}, {"price": 5307.5}]
    ctx["volume_profile"]["low_volume_nodes"] = [{"price": 5307.0}]
    menu = C.build_construction_menu(ctx, NOW, _es())

    signal = {"signal_type": "SHORT", "entry_price": 5305.0,
              "stop_loss": 5306.0, "targets": []}
    a = C.assess_construction(signal, menu, 5305.0, _es(), require_declaration=False)

    assert a.recipe_status == "PASS"  # control: the fade really was selected
    assert a.stop_status == "H6_STOP_NOT_BEHIND_ANCHOR"  # control: stop inside the poke
    assert a.void_status == "NO_VOID"


def test_the_fade_names_its_entry_reference_apart_from_its_q1_anchor() -> None:
    """Three references, three jobs, none of them inferred from another.

    ``anchor_price`` and ``stop_reference`` are Q1's extreme; ``entry_reference``
    is where the trade lives. The overload of one field with two jobs is what
    let Q1 move targets and the void segment without ruling them.
    """
    menu = C.build_construction_menu(
        _ctx(live=POKE_ABOVE, extreme=EXCURSION_EXTREME_ABOVE), NOW, _es()
    )
    cand = _fade(menu)[0]

    assert cand.anchor_price == EXCURSION_EXTREME_ABOVE
    assert cand.stop_reference == EXCURSION_EXTREME_ABOVE
    assert cand.entry_reference == POKE_ABOVE
    assert cand.entry_reference != cand.anchor_price


# ── the extreme must be somewhere price has left ─────────────────────────────
#
# ``context_engine.py:443`` seeds ``excursion_extreme`` to the reference price at
# onset and ``:445`` holds it at ``max(prior, price)``, so at the onset sample,
# and at every later sample that EXTENDS the run, the extreme IS the live price.
# Q1 then stops the fade one ``stop_buffer_ticks`` from its own entry: 1 tick on
# ES, 2 on GC, 4 on NQ.
#
# That stop is not shadow telemetry. ``orchestrator._recipe_stops`` reads
# ``required_stop`` off every OFFERED candidate and ``signals/geometry.py`` ranks
# recipe stops ahead of every structural and ATR stop, so it becomes the emitted
# stop of any SHORT taken while price is above VAH.
#
# Operator ruling 2026-08-05, on the council's blocker: DECLINE. A fade has no
# invalidation geometry until price has moved off its own extreme. The floor is
# ``entry_live_tolerance_ticks`` (ES 2, GC 5, NQ 12), the quantum H5 already uses
# for "these two prices are the same place", so no new number is invented and
# none needs calibrating.


def test_a_fade_still_at_its_extreme_proposes_nothing() -> None:
    """The onset sample: extreme == live, and the stop would be one tick.

    Control second: the SAME fixture retraced by exactly the floor IS offered
    and carries a real stop, so the absence above is this rule and not a fixture
    that never produced a fade. That control also pins the floor's boundary, so
    a decline that reached one tick further would fail here.

    By hand from the LOCKED ES row: a 2-tick retrace puts the extreme at 5302.50,
    and ``stop_buffer_ticks`` 1 puts the stop at 5302.75, which is 3 ticks of risk
    against a 5302.0 entry.

    Mutation that must go red: drop the floor and accept any retrace.
    """
    assert _es().entry_live_tolerance_ticks == 2  # the floor, from the LOCKED row

    at_extreme = C.build_construction_menu(
        _ctx(live=POKE_ABOVE, extreme=POKE_ABOVE), NOW, _es()
    )
    assert _fade(at_extreme) == []
    assert [c for c in at_extreme.offered if c.scenario == "VALUE_EXCURSION_FADE"] == []

    # One tick short of the floor, so the floor is pinned from below too: a
    # smaller one (``stop_buffer_ticks``, say) would admit this.
    inside_floor = C.build_construction_menu(
        _ctx(live=POKE_ABOVE, extreme=POKE_ABOVE + 0.25), NOW, _es()
    )
    assert _fade(inside_floor) == []

    retraced = C.build_construction_menu(
        _ctx(live=POKE_ABOVE, extreme=POKE_ABOVE + 0.50), NOW, _es()
    )
    cand = _fade(retraced)[0]
    assert cand.anchor_price == 5302.50
    assert cand.required_stop == 5302.75
    assert (cand.required_stop - POKE_ABOVE) / 0.25 == 3.0


def test_a_carried_extreme_the_price_has_already_passed_proposes_nothing() -> None:
    """The dark-tick path: live BEYOND the carried extreme, so the retrace is negative.

    With ``delta.last_price`` and ``large_trades.last_seen_trade_price`` both
    dark, ``context_engine.py:437`` carries the prior extreme untouched while
    ``_resolve_live_reference`` still resolves its heatmap leg, which can sit past
    that extreme. This ctx is that published state, not a state the producer
    would reach with a live tape: both tick legs are ABSENT here and the price
    comes off the heatmap leg, asserted below, because a fixture that quietly
    supplies ``delta.last_price`` would never enter the branch it names.

    The stop it yields is not merely tight, it is inverted: a SHORT at 5303.0
    stopped at 5302.75, which is BELOW its own entry. Unlike the onset sample
    above, that stop does NOT reach emission: ``geometry.py:343`` drops any
    recipe stop not ``_beyond`` the entry. What this leg costs is the candidate
    itself, which can still be selected, pass H6 and displace a sound recipe.

    Mutation that must go red: measure the retrace unsigned. The first assertion
    holds the unsigned distance at exactly the floor, so an unsigned test admits
    this candidate and a signed one declines it.
    """
    live, carried = 5303.0, 5302.50
    assert abs(carried - live) == _es().entry_live_tolerance_ticks * 0.25

    # 4 ticks below a level zone of 5304.0 is 5303.0, resolved by leg 3 alone.
    ctx = _ctx(
        live=live, extreme=carried, tick_sources_dark=True,
        extra={"heatmap_key_levels": [
            {"price_zone": 5304.0, "distance_ticks": 4, "above_price": True},
        ]},
    )
    assert "delta" not in ctx and "large_trades" not in ctx

    menu = C.build_construction_menu(ctx, NOW, _es())
    assert menu.live_reference == live      # control: leg 3 really did resolve it
    assert _fade(menu) == []
    assert [c for c in menu.offered if c.scenario == "VALUE_EXCURSION_FADE"] == []


def test_the_carried_extreme_pin_has_a_long_mirror_below_val() -> None:
    """The same dark-tick path on the LONG leg, so the sign is pinned both ways.

    The 2026-08-05 phase review mutated the LONG leg alone to ``abs()`` and the
    mutation SURVIVED all 64 tests: the SHORT test above pinned one leg and the
    other was guarded by nothing. Here price has run further DOWN while the
    carried extreme stood still, which is the LONG leg's negative retrace.

    Mutation that must go red: ``abs(live_reference - anchor)`` on the LONG leg.
    """
    live, carried = 5285.0, 5285.50
    assert live < VAL and carried < VAL          # both legs still below value
    assert abs(carried - live) == _es().entry_live_tolerance_ticks * 0.25

    # Dark tick sources, like the SHORT leg above. Until 2026-08-05 this fixture
    # supplied ``delta.last_price`` while its docstring called itself the
    # dark-tick path, which is verbatim the defect the SHORT test was rewritten
    # to remove: a fixture that never enters the branch it names.
    # 4 ticks above a level zone of 5284.0 is 5285.0, resolved by leg 3 alone.
    ctx = _ctx(
        live=live, extreme=carried, tick_sources_dark=True,
        extra={"heatmap_key_levels": [
            {"price_zone": 5284.0, "distance_ticks": 4, "above_price": False},
        ]},
    )
    assert "delta" not in ctx and "large_trades" not in ctx

    menu = C.build_construction_menu(ctx, NOW, _es())
    assert menu.live_reference == live      # control: leg 3 really did resolve it
    assert _fade(menu) == []
    assert [c for c in menu.offered if c.scenario == "VALUE_EXCURSION_FADE"] == []


@pytest.mark.parametrize(
    "factory, product", [(_es, "ES"), (_gc, "GC"), (_nq, "NQ")], ids=["ES", "GC", "NQ"]
)
def test_the_floor_is_the_product_row_not_an_es_constant(factory, product) -> None:
    """The same pin on all three rows, because ES alone cannot hold it.

    The 2026-08-05 council mutated the floor to a hardcoded ES value two ways and
    both survived every owned test, since every fixture in this file was ES. The
    two rows are needed together: GC kills ``2 * params.tick`` (0.20 there, not
    0.50) and NQ kills the literal 0.50 (its floor is 3.00). GC alone cannot kill
    the literal, because 2 ES ticks and 5 GC ticks are the same 0.50 in price.

    Values by hand from the LOCKED table: floors 2 / 5 / 12 ticks, buffers 1 / 2
    / 4 ticks, ticks 0.25 / 0.10 / 0.25.

    Mutation that must go red: any floor that is not this product's own row.
    """
    params = factory()
    floor, buffer, tick = (
        params.entry_live_tolerance_ticks, params.stop_buffer_ticks, params.tick,
    )
    assert (floor, buffer, tick) == {
        "ES": (2, 1, 0.25), "GC": (5, 2, 0.10), "NQ": (12, 4, 0.25),
    }[product]

    # Wide enough to clear every product's width floor (NQ's is the widest at
    # 15.00), so what this test varies is the retrace floor and nothing else.
    wide = {"val": VAH - 20.0}

    short_of_floor = C.build_construction_menu(
        _ctx(live=POKE_ABOVE, extreme=POKE_ABOVE + (floor - 1) * tick, **wide),
        NOW, params,
    )
    assert _fade(short_of_floor) == []

    at_floor = C.build_construction_menu(
        _ctx(live=POKE_ABOVE, extreme=POKE_ABOVE + floor * tick, **wide), NOW, params,
    )
    cand = _fade(at_floor)[0]
    assert cand.anchor_price == pytest.approx(POKE_ABOVE + floor * tick)
    assert cand.required_stop == pytest.approx(POKE_ABOVE + (floor + buffer) * tick)


def test_the_floor_reaches_the_emitted_stop_through_plan_trade_geometry() -> None:
    """The layer the blocker actually lived at, pinned rather than only measured.

    ``orchestrator._recipe_stops`` reads ``required_stop`` off every OFFERED
    candidate and hands the list to ``plan_trade_geometry``, which ranks recipe
    stops ahead of all structural and ATR stops. Every other test in this file
    stops at the construction seam, so nothing held the emitted number.

    Two states, one fixture apart. At the floor the fade owns the emitted stop
    and it is 3 ticks from entry, not 1. At the extreme there is no fade, so
    there is no recipe stop at all, and with neither structure nor ATR the
    geometry declines the signal outright. Declining is the consequence the
    2026-08-05 record names: the degenerate stop is not replaced by a better
    one, it is replaced by nothing.

    ``cap_exceeded`` is True because 3 ticks breaches the ES LOW cap of 2. That
    is recorded, not enforced (ruling 4), and it is the honest cost of the floor.
    """
    params = _es()
    at_floor = C.build_construction_menu(
        _ctx(live=POKE_ABOVE, extreme=POKE_ABOVE + 0.50), NOW, params,
    )
    plan = G.plan_trade_geometry(
        direction="SHORT", entry=POKE_ABOVE, tier="LOW", params=params,
        recipe_stops=[c.required_stop for c in at_floor.offered
                      if c.required_stop is not None],
    )
    assert plan is not None
    assert plan.stop_source == G.STOP_SOURCE_RECIPE
    assert plan.stop_loss == 5302.75
    assert plan.risk_ticks == 3.0
    assert plan.cap_exceeded is True

    at_extreme = C.build_construction_menu(
        _ctx(live=POKE_ABOVE, extreme=POKE_ABOVE), NOW, params,
    )
    assert [c.required_stop for c in at_extreme.offered] == []
    assert G.plan_trade_geometry(
        direction="SHORT", entry=POKE_ABOVE, tier="LOW", params=params,
        recipe_stops=[],
    ) is None


# ── freshness (Q2b) ──────────────────────────────────────────────────────────


def test_freshness_window_is_the_locked_660s_from_the_production_params() -> None:
    """Spec §3.2: -5s .. 660s. Resolved through the production params factory."""
    params = _es()
    assert params.event_freshness_s == 660.0
    assert params.future_skew_s == 5.0


def test_stale_onset_yields_no_candidate() -> None:
    # 700s old: 40s past the spec's 660s ceiling, worked out by hand.
    menu = C.build_construction_menu(
        _ctx(live=POKE_ABOVE, onset=ONSET_STALE), NOW, _es()
    )
    assert menu.status == "MENU_OK"
    assert _fade(menu) == []


def test_fresh_onset_candidate_timestamp_is_the_ctx_onset_verbatim() -> None:
    """Q2b: the candidate is stamped with the excursion onset, never with ``now``."""
    ctx = _ctx(live=POKE_ABOVE, onset=ONSET_FRESH)
    menu = C.build_construction_menu(ctx, NOW, _es())
    cand = _fade(menu)[0]

    assert cand.timestamp == ONSET_FRESH
    assert cand.timestamp == ctx["volume_profile"]["excursion_started_at"]
    assert cand.timestamp != NOW.isoformat()
    assert cand.age_seconds == pytest.approx(600.123456)


# ── fail closed (Q6 / D1) ────────────────────────────────────────────────────


def _with_level_reaction(ctx: dict) -> dict:
    """Add an unrelated, healthy S1 candidate so 'rest of the menu' is checkable."""
    ctx["level_reaction"] = {
        "tracked": [],
        "last_confirmation": {
            "scenario": "S1_CONFIRMED", "price": 5301.5, "role": "support",
            "tier": "A", "timestamp": (NOW - timedelta(seconds=60)).isoformat(),
            "confidence": 0.80, "source_tags": None, "zone_width_ticks": 5,
            "last_scenario_evidence": {},
        },
    }
    return ctx


@pytest.mark.parametrize(
    "ctx",
    [
        pytest.param(_with_level_reaction(_ctx(live=POKE_ABOVE, vah=None)), id="vah_null"),
        pytest.param(_with_level_reaction(_ctx(live=POKE_BELOW, val=None)), id="val_null"),
        pytest.param(
            _with_level_reaction(_ctx(live=POKE_ABOVE, onset_key=False)), id="onset_absent"
        ),
        pytest.param(
            _with_level_reaction(_ctx(live=POKE_ABOVE, onset=None)), id="onset_null"
        ),
        pytest.param(
            _with_level_reaction(_ctx(live=POKE_ABOVE, extreme_key=False)),
            id="extreme_absent",
        ),
        pytest.param(
            _with_level_reaction(_ctx(live=POKE_ABOVE, extreme=None)),
            id="extreme_null",
        ),
        pytest.param(
            _with_level_reaction(_ctx(live=POKE_ABOVE, extreme="5308.0")),
            id="extreme_string",
        ),
    ],
)
def test_fail_closed_inputs_drop_the_candidate_without_touching_the_menu(ctx) -> None:
    menu = C.build_construction_menu(ctx, NOW, _es())

    assert menu.status == "MENU_OK"           # no exception, no swallow
    assert _fade(menu) == []                  # fail closed
    # The rest of the menu is untouched: the S1 LONG is still offered.
    others = [c for c in menu.candidates if c.scenario == "S1_CONFIRMED"]
    assert len(others) == 1
    assert others[0].direction == "LONG"


# ── direction (§3.2) ─────────────────────────────────────────────────────────


def test_vah_excursion_is_short_with_empty_role() -> None:
    """§1: price > VAH proposes SHORT. Direction is set directly; role stays ''.

    ``_direction_from_role`` understands only support/resistance and returns
    None for '' — routing through it silently drops the candidate.
    """
    menu = C.build_construction_menu(_ctx(live=POKE_ABOVE), NOW, _es())
    cand = _fade(menu)[0]

    assert cand.direction == "SHORT"
    assert cand.role == ""
    assert cand.source_tags == ("vah",)
    assert cand.recipe_id == C.RECIPE_VP_EDGE
    assert cand.scenario == "VALUE_EXCURSION_FADE"
    assert cand.scenario != "VALUE_REJECT_CONFIRMED"
    assert cand.origin == "volume_profile"
    assert cand.tier is None
    assert cand.story_label == "VALUE_EDGE"
    assert cand.break_extreme_price is None
    assert cand.data_unavailable is False
    # §3.2: a scalar, never a constant. depth 2.0 / width 10.0, by hand.
    assert cand.confidence == pytest.approx(0.2)


def test_val_excursion_is_long_with_empty_role() -> None:
    menu = C.build_construction_menu(_ctx(live=POKE_BELOW), NOW, _es())
    cand = _fade(menu)[0]

    assert cand.direction == "LONG"
    assert cand.role == ""
    assert cand.source_tags == ("val",)
    assert cand.confidence == pytest.approx(0.2)


def test_inside_value_proposes_nothing() -> None:
    menu = C.build_construction_menu(_ctx(live=5295.0), NOW, _es())
    assert menu.status == "MENU_OK"
    assert _fade(menu) == []


# ── serialization (Q4) ───────────────────────────────────────────────────────


def test_assessment_json_carries_the_candidate_origin() -> None:
    menu = C.build_construction_menu(_ctx(live=POKE_ABOVE), NOW, _es())
    signal = {"signal_type": "SHORT", "entry_price": 5302.0,
              "stop_loss": 5302.25, "targets": []}
    payload = C.assess_construction(
        signal, menu, 5302.0, _es(), require_declaration=False
    ).to_json()

    assert payload["selected_origin"] == "volume_profile"
    # The origin is what separates this source from the R6 VALUE_REJECT revival,
    # which shares the recipe id (Q3).
    assert payload["selected_recipe_id"] == C.RECIPE_VP_EDGE
    assert payload["selected_scenario"] == "VALUE_EXCURSION_FADE"


def test_origin_key_is_additive_and_defaults_for_legacy_assessments() -> None:
    """A legacy assessment built without the new field still serialises.

    ``construction.py``'s own totality fallback constructs the dataclass with
    two keyword arguments and no origin; historical rows carry no such key, and
    the only stored-payload reader in the tree is ``.get()``-based.
    """
    legacy = C.ConstructionAssessment(
        menu_status="MENU_OK", recipe_status="H5_NO_RECIPE"
    )
    payload = legacy.to_json()
    assert payload["selected_origin"] is None

    # Additive: every key the pre-change shape carried is still there, and the
    # new key is the only difference.
    pre_change_keys = {
        "menu_status", "recipe_status", "selected_recipe_id", "selected_direction",
        "selected_anchor", "selected_scenario", "selected_story", "stop_status",
        "stop_boundary", "void_status", "stop_hunt_status", "target_status",
        "t1_status", "story_magnet_status", "story_magnet_price", "target_count",
        "risk_ticks", "low_stop_too_wide", "target_matches", "declaration",
        "declaration_present", "p3", "p4",
    }
    assert pre_change_keys <= set(payload)
    assert set(payload) - pre_change_keys == {"selected_origin"}


# ── totality (§3.2 landmine) ─────────────────────────────────────────────────


def test_zero_width_value_area_does_not_blank_the_menu() -> None:
    """A razor-thin post-reset value area must not reach the :1253-1257 swallow.

    VAH == VAL makes the depth/width confidence a division by zero; the swallow
    turns any raise into MENU_DATA_UNAVAILABLE, which is the exact empty-menu
    symptom this source exists to remove. That is what this test is for, and it
    still holds: the menu comes back MENU_OK.

    What changed on 2026-08-05 is the second assertion. This test used to assert
    the zero-width band produced a fade at ``confidence == 1.0``, which is the
    session-reset defect itself written down as expected behaviour: a
    full-confidence signal off a boundary drawn by a handful of prints. The width
    floor now declines it. Totality is unaffected, which is the distinction the
    test was always about: propose NOTHING is not the same failure as return NO
    MENU.
    """
    menu = C.build_construction_menu(
        _ctx(live=POKE_ABOVE, vah=5300.0, val=5300.0), NOW, _es()
    )
    assert menu.status == "MENU_OK"
    assert menu.status != "MENU_DATA_UNAVAILABLE"
    assert _fade(menu) == []


@pytest.mark.parametrize(
    "onset",
    [
        pytest.param(1754233200.0, id="float_stamp"),
        pytest.param(NOW, id="datetime_stamp"),
        pytest.param("not-a-timestamp", id="unparseable"),
        pytest.param({"at": ONSET_FRESH}, id="dict_stamp"),
    ],
)
def test_malformed_onset_stamps_never_blank_the_menu(onset) -> None:
    menu = C.build_construction_menu(_ctx(live=POKE_ABOVE, onset=onset), NOW, _es())
    assert menu.status == "MENU_OK"
    assert _fade(menu) == []


@pytest.mark.parametrize(
    "vp",
    [
        pytest.param({"value_area_high": "5300.0", "value_area_low": "5290.0",
                      "excursion_started_at": ONSET_FRESH}, id="string_boundaries"),
        pytest.param({"value_area_high": True, "value_area_low": False,
                      "excursion_started_at": ONSET_FRESH}, id="bool_boundaries"),
        pytest.param({"excursion_started_at": ONSET_FRESH}, id="no_boundaries"),
        pytest.param({}, id="empty_vp"),
    ],
)
def test_degenerate_volume_profile_never_blanks_the_menu(vp) -> None:
    ctx = {"delta": {"last_price": POKE_ABOVE}, "volume_profile": vp}
    menu = C.build_construction_menu(ctx, NOW, _es())
    assert menu.status == "MENU_OK"
    assert _fade(menu) == []


# ── the settled profile's maturity (session-reset defect, 2026-08-05) ────────
#
# The daily reset at ``main.py:3949`` clears the volume profile's bins. For the
# first minutes of every session VAH and VAL are therefore computed from a
# handful of prints and sit a few ticks apart AROUND the current price, so the
# next tick in either direction reads as an excursion out of "value". Probed on
# the real tracker through the real engine: six prints produced a 1.00-wide
# value area, and the price that had just traded through it read as a below-side
# excursion at full confidence. The fade must not read a boundary that young.


def test_a_value_area_younger_than_one_freshness_window_proposes_nothing() -> None:
    """The reset's own signature: a profile that has only just started.

    ``event_freshness_s`` is reused rather than calibrated, the same move the
    retrace floor makes with ``entry_live_tolerance_ticks``: a boundary drawn
    over less wall clock than the window in which construction still calls an
    event current is not a settled boundary.
    """
    young = _ctx(
        live=POKE_ABOVE,
        coverage_start=(NOW - timedelta(seconds=659)).isoformat(),
        coverage_end=NOW.isoformat(),
    )
    menu = C.build_construction_menu(young, NOW, _es())
    assert menu.status == "MENU_OK"
    assert _fade(menu) == []

    mature = _ctx(
        live=POKE_ABOVE,
        coverage_start=(NOW - timedelta(seconds=660)).isoformat(),
        coverage_end=NOW.isoformat(),
    )
    offered = C.build_construction_menu(mature, NOW, _es())
    assert [c.scenario for c in _fade(offered)] == [C._VALUE_EXCURSION_FADE]


@pytest.mark.parametrize(
    "kwargs",
    [
        pytest.param({"coverage_keys": False}, id="keys_absent"),
        pytest.param({"coverage_start": None}, id="start_null"),
        pytest.param({"coverage_end": None}, id="end_null"),
        pytest.param({"coverage_start": "not-a-timestamp"}, id="start_unparseable"),
        pytest.param({"coverage_end": 1754233200.0}, id="end_float"),
        pytest.param(
            {"coverage_start": COVERAGE_END, "coverage_end": COVERAGE_START},
            id="inverted_span",
        ),
    ],
)
def test_unusable_coverage_proposes_nothing_and_never_blanks_the_menu(kwargs) -> None:
    """Q6 fail-closed, applied to the maturity gate as to every other input."""
    menu = C.build_construction_menu(_ctx(live=POKE_ABOVE, **kwargs), NOW, _es())
    assert menu.status == "MENU_OK"
    assert _fade(menu) == []


def test_the_maturity_gate_is_not_a_second_freshness_check_on_the_onset() -> None:
    """Coverage END may be stale without the boundary being unsettled.

    A profile that stopped taking prints ten minutes ago (a dark tick feed, not
    a session boundary) still describes six hours of settled trade. Gating on
    ``now - coverage_end`` instead of on the SPAN would make the fade go dark
    exactly when ``_resolve_live_reference`` falls to its heatmap leg, which is
    the state the sprint deliberately keeps serving.
    """
    ctx = _ctx(
        live=POKE_ABOVE,
        coverage_start=(NOW - timedelta(hours=6)).isoformat(),
        coverage_end=(NOW - timedelta(seconds=600)).isoformat(),
    )
    assert [c.scenario for c in _fade(C.build_construction_menu(ctx, NOW, _es()))] == [
        C._VALUE_EXCURSION_FADE
    ]


def test_the_span_is_measured_end_to_start_not_from_coverage_start_alone() -> None:
    """The mutation the 2026-08-05 review found alive: ``started - ended`` to ``started``.

    Both readings agree while the feed is live, because ``coverage_end`` is then
    a second or two old and the span is just the age of ``coverage_start``. They
    come apart the moment the feed stops. Here the session reopened, took prints
    for 500 seconds and went dark 2,500 seconds ago: ``coverage_start`` is 3,000s
    old so the mutant passes, while the profile it describes is 500 seconds wide
    and is exactly the young boundary the gate exists to refuse.

    Mutation that must go red: gate on ``started`` alone.
    """
    ctx = _ctx(
        live=POKE_ABOVE,
        coverage_start=(NOW - timedelta(seconds=3000)).isoformat(),
        coverage_end=(NOW - timedelta(seconds=2500)).isoformat(),
    )
    menu = C.build_construction_menu(ctx, NOW, _es())
    assert menu.status == "MENU_OK"
    assert _fade(menu) == []


# ── the settled profile's WIDTH (the elapsed floor is not enough, 2026-08-05) ─
#
# Elapsed span measures wall clock, not accumulation. The review probed three
# prints 700 seconds apart through ``build_construction_menu``: the span floor
# passed, the value area was 0.50 wide, and the fade came back at confidence 1.0
# carrying a live ``required_stop``. Time alone cannot separate a settled
# boundary from three trades that happen to be far apart.


@pytest.mark.parametrize(
    "factory, product, reach",
    [(_es, "ES", 4.00), (_gc, "GC", 2.00), (_nq, "NQ", 15.00)],
    ids=["ES", "GC", "NQ"],
)
def test_a_value_area_narrower_than_one_anchor_reach_proposes_nothing(
    factory, product, reach,
) -> None:
    """The width floor, on all three rows, because ES alone cannot hold it.

    ``entry_anchor_max_ticks * tick`` by hand from the LOCKED table: ES 16 x
    0.25 = 4.00, GC 20 x 0.10 = 2.00, NQ 60 x 0.25 = 15.00. Three different
    numbers, so a floor hardcoded from any one product dies on the other two.

    The floor is this recipe's own working distance: the reach inside which
    ``_select_recipe`` still treats an entry and its anchor as one excursion. A
    band narrower than that is a point rather than a region, and "outside value"
    against it is a statement about a handful of prints.

    Mutation that must go red: any width floor that is not this product's own
    row, and dropping the floor entirely.
    """
    params = factory()
    assert params.entry_anchor_max_ticks * params.tick == pytest.approx(reach)

    # One tick under the reach. Everything else is a healthy mature fade, so the
    # width is the only thing that can decline it.
    narrow = _ctx(
        live=POKE_ABOVE,
        vah=VAH,
        val=VAH - reach + params.tick,
        extreme=POKE_ABOVE + params.entry_live_tolerance_ticks * params.tick,
    )
    menu = C.build_construction_menu(narrow, NOW, params)
    assert menu.status == "MENU_OK"
    assert _fade(menu) == []

    # Exactly at the reach: offered. The floor is a floor, not a strict margin.
    at_reach = _ctx(
        live=POKE_ABOVE,
        vah=VAH,
        val=VAH - reach,
        extreme=POKE_ABOVE + params.entry_live_tolerance_ticks * params.tick,
    )
    offered = C.build_construction_menu(at_reach, NOW, params)
    assert [c.scenario for c in _fade(offered)] == [C._VALUE_EXCURSION_FADE]


def test_three_prints_far_apart_clear_the_span_floor_and_still_propose_nothing() -> None:
    """The review's probe, kept as a regression pin in its own terms.

    This is the exact context that survived the elapsed-only gate: a 0.50-wide
    value area whose coverage span is 700 seconds. Under the span floor alone it
    was OFFERED at ``confidence == 1.0`` carrying a live ``required_stop``, which
    is the session-reset defect reappearing through the gate written to stop it.
    """
    ctx = _ctx(
        live=5297.5,
        vah=5297.0,
        val=5296.5,
        extreme=5298.5,
        coverage_start=(NOW - timedelta(seconds=700)).isoformat(),
        coverage_end=NOW.isoformat(),
    )
    menu = C.build_construction_menu(ctx, NOW, _es())
    assert menu.status == "MENU_OK"
    assert _fade(menu) == []

    # Control: the identical context with the band opened to one anchor reach
    # DOES propose, so what declines above is the width and not the geometry.
    wide = C.build_construction_menu(
        _ctx(
            live=5297.5,
            vah=5297.0,
            val=5293.0,
            extreme=5298.5,
            coverage_start=(NOW - timedelta(seconds=700)).isoformat(),
            coverage_end=NOW.isoformat(),
        ),
        NOW, _es(),
    )
    assert [c.scenario for c in _fade(wide)] == [C._VALUE_EXCURSION_FADE]


def test_the_fades_required_stop_reaches_geometry_through_the_orchestrator_seam() -> None:
    """The seam the sprint's whole live-risk argument rests on, actually traversed.

    ``test_the_floor_reaches_the_emitted_stop_through_plan_trade_geometry`` names
    ``orchestrator._recipe_stops`` as its reason for existing and then builds the
    stop list by hand, so it pins the geometry half and leaves the half that
    connects a fade to an emitted signal open. The 2026-08-05 review forced
    ``_recipe_stops`` to iterate an empty sequence and the ENTIRE suite stayed
    green: 5,195 passed. Nothing held the link.

    ``_recipe_stops`` builds the menu itself from the ctx, so this drives the
    real path: ctx in, ``build_construction_menu`` inside the orchestrator, out
    to the tuple ``_apply_mechanical_geometry`` hands to ``plan_trade_geometry``.

    It is called unbound because the method touches no instance state, and
    constructing an ``AIOrchestrator`` would drag in providers this test has no
    business starting.

    The stamps are anchored on the REAL clock, not on this module's frozen
    ``NOW``: ``_recipe_stops`` calls ``datetime.now(timezone.utc)`` itself, which
    is the second thing this test discovered. A ctx built at a fixed ``NOW``
    reaches the orchestrator as a stale excursion and yields ``()`` with the
    totality guard swallowing nothing, so a version of this test written the
    obvious way would have passed for no reason.

    Mutations that must go red: ``_recipe_stops`` yielding nothing, and dropping
    its ``c.direction == direction`` filter.
    """
    from booksmart.ai.orchestrator import AIOrchestrator

    params = _es()
    real_now = datetime.now(timezone.utc)
    live_now = {
        "onset": (real_now - timedelta(seconds=120)).isoformat(),
        "coverage_start": (real_now - timedelta(hours=6)).isoformat(),
        "coverage_end": (real_now - timedelta(seconds=1)).isoformat(),
    }
    ctx = _ctx(live=POKE_ABOVE, extreme=POKE_ABOVE + 0.50, **live_now)

    short_stops = AIOrchestrator._recipe_stops(None, ctx, "SHORT", params)
    assert 5302.75 in short_stops

    # The direction filter is what stops a SHORT fade's stop landing on a LONG
    # signal. An above-value excursion offers a SHORT and nothing else, so the
    # opposite direction must come back with the fade's stop absent.
    long_stops = AIOrchestrator._recipe_stops(None, ctx, "LONG", params)
    assert 5302.75 not in long_stops

    # End to end, on the same ctx: the number above IS the emitted stop.
    plan = G.plan_trade_geometry(
        direction="SHORT", entry=POKE_ABOVE, tier="LOW", params=params,
        recipe_stops=list(short_stops),
    )
    assert plan is not None
    assert plan.stop_source == G.STOP_SOURCE_RECIPE
    assert plan.stop_loss == 5302.75

    # And the width floor reaches it too: a degenerate band yields no recipe
    # stop at this seam, which is what "the fade stops emitting" means upstream.
    narrow = _ctx(
        live=POKE_ABOVE, vah=5300.0, val=5299.0,
        extreme=POKE_ABOVE + 0.50, **live_now,
    )
    assert AIOrchestrator._recipe_stops(None, narrow, "SHORT", params) == ()
