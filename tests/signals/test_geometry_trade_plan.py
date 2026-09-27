"""Mechanical stop/target placement (Phase 3 / D3).

``plan_trade_geometry`` is the sole author of a directional signal's risk. The
properties pinned here are the ones a wrong answer costs money on:

* the tier cap is PREFERRED for every product — a compliant candidate always
  wins over a higher-priority one that breaches, and the cap is never met by
  widening a stop or by inventing one tighter than its own structure;
* a cap that cannot be met is RECORDED (``cap_exceeded``), not fatal — enforcing
  it would decline 52 of 54 historical LOW signals, because the cap is a copied
  level-proximity quantum rather than a risk budget (see the module docstring of
  ``signals.geometry``);
* structure outranks ATR whenever both are available;
* ``None`` (i.e. no directional signal) is the outcome when no source yields a
  stop at least one tick beyond entry;
* T1 clears the product's locked minimum-T1 distance and the ladder stays
  monotone, which is what ``emission._geometry_fails`` requires.

Product values come from ``LOCKED_PRODUCT_PARAMS`` via
``locked_construction_params`` — nothing here hardcodes a tick or a cap.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from booksmart.signals.construction import (
    LOCKED_PRODUCT_PARAMS,
    locked_construction_params,
)
from booksmart.signals.geometry import (
    ATR_STOP_MULTIPLE,
    STOP_SOURCE_ATR,
    STOP_SOURCE_RECIPE,
    STOP_SOURCE_STRUCTURE,
    plan_trade_geometry,
    tier_cap_ticks,
)

PRODUCTS = sorted(LOCKED_PRODUCT_PARAMS)


def _params(product: str = "GC"):
    params = locked_construction_params(product)
    assert params is not None
    return params


def _params_with_a_servable_cap(product: str):
    """Locked params with the LOW cap lifted clear of the floor (D603).

    The floor never drops below ``min_t1_ticks``, which sits above the locked
    LOW cap on every product, so no LOW candidate can serve that cap. Lifting
    it by ``min_t1_ticks`` keeps the preference itself pinned.
    """
    params = _params(product)
    return replace(params, low_risk_cap_ticks=params.min_t1_ticks + params.low_risk_cap_ticks)


def _risk_ticks(entry: float, stop: float, params) -> float:
    return abs(entry - stop) / params.tick



@pytest.mark.parametrize("product", PRODUCTS)
@pytest.mark.parametrize("direction", ["LONG", "SHORT"])
def test_a_low_tier_plan_stays_inside_the_cap_when_it_can(product, direction):
    """Levels are offered at every distance from 1 to 100 ticks; LOW must land
    inside the cap for ANY product, and the plan it returns must be a real
    structural stop rather than a number invented to fit."""
    params = _params_with_a_servable_cap(product)
    entry = 1000.0
    sign = -1.0 if direction == "LONG" else 1.0
    levels = [entry + sign * n * params.tick for n in range(1, 101)]

    plan = plan_trade_geometry(
        direction=direction,
        entry=entry,
        tier="LOW",
        params=params,
        structural_levels=levels,
    )

    assert plan is not None
    assert plan.risk_ticks <= params.low_risk_cap_ticks + 1e-6
    assert plan.cap_exceeded is False
    assert plan.cap_ticks == params.low_risk_cap_ticks
    assert plan.stop_source == STOP_SOURCE_STRUCTURE
    # The stop sits a buffer BEYOND the level it names — never on it.
    assert plan.stop_reference is not None
    assert _risk_ticks(plan.stop_reference, plan.stop_loss, params) == pytest.approx(
        params.stop_buffer_ticks, abs=1e-6
    )


@pytest.mark.parametrize("product", PRODUCTS)
def test_a_cap_compliant_candidate_beats_a_higher_priority_breach(product):
    """The cap is a real preference, not a decoration.

    A recipe stop outranks a structural one everywhere else in this module (see
    ``test_recipe_outranks_structure...``). Here the recipe stop breaches the cap
    and the structural one does not, so structure must win — and the plan must
    come back clean. Deleting the cap pass makes the recipe win and this fails.
    """
    params = _params_with_a_servable_cap(product)
    entry = 1000.0
    # The structural stop lands ``stop_buffer_ticks`` BEYOND its level, so the
    # level has to sit that much inside the cap for the stop to land exactly on
    # it. (GC 35-2=33, ES 12-1=11, NQ 87-4=83 ticks out.)
    inside = entry - (params.low_risk_cap_ticks - params.stop_buffer_ticks) * params.tick
    outside = entry - (params.low_risk_cap_ticks + 30) * params.tick

    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="LOW",
        params=params,
        structural_levels=[inside],
        recipe_stops=[outside],
    )

    assert plan is not None
    assert plan.stop_source == STOP_SOURCE_STRUCTURE
    assert plan.cap_exceeded is False
    assert plan.risk_ticks <= params.low_risk_cap_ticks + 1e-6


@pytest.mark.parametrize("product", PRODUCTS)
def test_no_structure_inside_the_cap_records_the_breach_and_still_plans(product):
    """The only level available is far outside the cap.

    Widening is not the question — the level is where it is. Tightening to the
    cap would invent a stop inside sub-minute noise, and DECLINING would silence
    ~96% of LOW (measured 2026-08-04: 2 of 54 historical LOW signals sit inside
    their cap). So the plan ships with the breach recorded. The identical call at
    MEDIUM returns the SAME geometry with ``cap_exceeded`` False, which proves
    the flag tracks the cap and not the distance.
    """
    params = _params(product)
    entry = 1000.0
    # Past the floor as well as the cap: the floor never drops below
    # ``min_t1_ticks`` (D603).
    far = entry - (params.min_t1_ticks + 25) * params.tick

    low = plan_trade_geometry(
        direction="LONG", entry=entry, tier="LOW", params=params,
        structural_levels=[far],
    )
    assert low is not None
    assert low.cap_exceeded is True
    assert low.cap_ticks == params.low_risk_cap_ticks
    assert low.risk_ticks > params.low_risk_cap_ticks
    # A real structural stop, buffered beyond its level — not a fitted number.
    assert low.stop_source == STOP_SOURCE_STRUCTURE
    assert low.stop_reference == far

    uncapped = plan_trade_geometry(
        direction="LONG", entry=entry, tier="MEDIUM", params=params,
        structural_levels=[far],
    )
    assert uncapped is not None
    assert uncapped.stop_loss == low.stop_loss
    assert uncapped.cap_exceeded is False
    assert uncapped.cap_ticks is None


@pytest.mark.parametrize("product", PRODUCTS)
def test_an_over_cap_atr_is_flagged_not_refused_at_low(product):
    """1.5 ATR is one to two orders of magnitude past every product's LOW cap.

    An ATR of 60 ticks is far outside the cap for GC/ES/NQ alike, and 1.5 of
    it clears NQ's 75-tick minimum size. LOW takes it with the breach
    recorded; MEDIUM takes the identical stop unflagged.
    """
    params = _params(product)
    entry = 1000.0
    atr = 60 * params.tick

    low = plan_trade_geometry(
        direction="LONG", entry=entry, tier="LOW", params=params, atr_points=atr
    )
    assert low is not None
    assert low.stop_source == STOP_SOURCE_ATR
    assert low.cap_exceeded is True
    assert low.risk_ticks == pytest.approx(ATR_STOP_MULTIPLE * 60, abs=1e-6)

    medium = plan_trade_geometry(
        direction="LONG", entry=entry, tier="MEDIUM", params=params, atr_points=atr
    )
    assert medium is not None
    assert medium.stop_source == STOP_SOURCE_ATR
    assert medium.cap_exceeded is False
    assert medium.risk_ticks == pytest.approx(ATR_STOP_MULTIPLE * 60, abs=1e-6)


@pytest.mark.parametrize("product", PRODUCTS)
def test_an_all_breaching_field_falls_back_on_priority_not_distance(product):
    """When nothing serves the cap the ladder decides, exactly as when it does.

    Both candidates breach; the structural one is NEARER. Recipe still wins,
    because the fallback re-uses the priority order rather than quietly becoming
    a nearest-wins rule that would move the stop off the trigger's own
    invalidation.
    """
    params = _params(product)
    entry = 1000.0
    # Both clear the floor, so the cap is the only thing either one fails.
    floor = params.min_t1_ticks
    nearer_structure = entry - (floor + 10) * params.tick
    further_recipe = entry - (floor + 30) * params.tick

    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="LOW",
        params=params,
        structural_levels=[nearer_structure],
        recipe_stops=[further_recipe],
    )

    assert plan is not None
    assert plan.cap_exceeded is True
    assert plan.stop_source == STOP_SOURCE_RECIPE
    assert plan.stop_loss == round(further_recipe, 2)


def test_medium_and_high_are_uncapped_and_low_is_the_capped_tier():
    params = _params("GC")
    assert tier_cap_ticks("LOW", params) == params.low_risk_cap_ticks
    assert tier_cap_ticks("MEDIUM", params) is None
    assert tier_cap_ticks("HIGH", params) is None
    # An absent tier is treated as LOW, matching the parser default.
    assert tier_cap_ticks(None, params) == params.low_risk_cap_ticks


# Source priority


def test_structure_outranks_atr_when_both_are_available():
    """Both sources can serve the tier; the structural one must win.

    The ATR stop here is *tighter* than the structural one, so "nearest wins"
    cannot explain the choice — only the priority ladder can.
    """
    params = _params("GC")
    entry = 1000.0
    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="MEDIUM",
        params=params,
        structural_levels=[entry - 3.0],
        atr_points=0.4,  # 1.5 x 0.4 = 0.6 away — much tighter than 3.0
    )
    assert plan is not None
    assert plan.stop_source == STOP_SOURCE_STRUCTURE
    assert plan.stop_loss == round(entry - 3.0 - params.stop_buffer_ticks * params.tick, 2)


def test_a_recipe_stop_outranks_a_nearer_structural_level():
    """The construction recipe's own invalidation geometry ranks first.

    The structural level is nearer, so again distance cannot explain the pick.
    """
    params = _params("GC")
    entry = 1000.0
    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="MEDIUM",
        params=params,
        structural_levels=[entry - 3.5],
        recipe_stops=[entry - 5.0],
    )
    assert plan is not None
    assert plan.stop_source == STOP_SOURCE_RECIPE
    assert plan.stop_loss == 995.0


def test_an_over_cap_recipe_stop_falls_through_to_structure_inside_the_cap():
    """"Clamp to a structural level inside the cap" — the recipe is not widened
    to, and not shrunk; the next source down is consulted instead."""
    params = _params_with_a_servable_cap("GC")
    entry = 1000.0
    inside = entry - 3.0  # 30 ticks away; +2 ticks buffer = 32 ticks risk, cap 35
    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="LOW",
        params=params,
        structural_levels=[inside],
        recipe_stops=[entry - 5.0],
    )
    assert plan is not None
    assert plan.stop_source == STOP_SOURCE_STRUCTURE
    assert plan.risk_ticks == pytest.approx(32.0, abs=1e-6)


def test_the_nearest_qualifying_level_is_chosen_not_the_first_listed():
    params = _params("GC")
    entry = 1000.0
    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="MEDIUM",
        params=params,
        structural_levels=[entry - 9.0, entry - 4.0, entry - 5.0],
    )
    assert plan is not None
    assert plan.stop_loss == round(entry - 4.0 - params.stop_buffer_ticks * params.tick, 2)


def test_levels_on_the_wrong_side_of_entry_are_ignored():
    """A LONG's stop can only come from a level BELOW entry."""
    params = _params("GC")
    assert (
        plan_trade_geometry(
            direction="LONG", entry=1000.0, tier="MEDIUM", params=params,
            structural_levels=[1002.0, 1005.0],
        )
        is None
    )


def test_a_sub_tick_stop_is_skipped_for_the_next_source():
    """A stop less than one tick from entry is skipped, not used.

    ``emission._geometry_fails`` rejects ``abs(entry - stop) < tick`` outright,
    so a plan built on one would be silently unemittable. A recipe stop already
    carries its own buffer, so it CAN land half a tick from entry — here it does
    (0.05 on a 0.10 tick) and the structural level 4.00 out is taken instead.
    The recipe otherwise outranks structure, so only a rule that drops it can
    explain the choice.
    """
    params = _params("GC")
    entry = 1000.0
    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="MEDIUM",
        params=params,
        structural_levels=[entry - 4.0],
        recipe_stops=[entry - 0.05],
    )
    assert plan is not None
    assert plan.stop_source == STOP_SOURCE_STRUCTURE
    assert plan.stop_loss == round(entry - 4.0 - params.stop_buffer_ticks * params.tick, 2)
    assert plan.risk_ticks >= 1.0

    # The same sub-tick recipe with NO other source is a decline: not a
    # rounding, and not a minimum-size plan either (D603).
    assert (
        plan_trade_geometry(
            direction="LONG", entry=entry, tier="MEDIUM", params=params,
            recipe_stops=[entry - 0.05],
        )
        is None
    )



@pytest.mark.parametrize("product", PRODUCTS)
@pytest.mark.parametrize("direction", ["LONG", "SHORT"])
def test_targets_are_r_multiples_that_clear_min_t1_and_stay_monotone(product, direction):
    params = _params(product)
    entry = 1000.0
    sign = -1.0 if direction == "LONG" else 1.0
    plan = plan_trade_geometry(
        direction=direction,
        entry=entry,
        tier="MEDIUM",
        params=params,
        structural_levels=[entry + sign * 40 * params.tick],
    )
    assert plan is not None
    risk = abs(entry - plan.stop_loss)
    distances = [abs(price - entry) for price in plan.targets]

    assert len(distances) == 3
    # T1 clears the locked minimum-T1 distance...
    assert distances[0] >= params.min_t1_ticks * params.tick - 1e-9
    # ...and is at least 1R.
    assert distances[0] >= risk - 1e-9
    # Strictly monotone away from entry, each step at least 1R.
    for previous, current in zip(distances, distances[1:], strict=False):
        assert current - previous >= risk - 1e-9
    # Directionally correct: LONG targets above entry, SHORT below.
    for price in plan.targets:
        assert (price > entry) is (direction == "LONG")


def test_a_wide_stop_makes_the_targets_pure_r_multiples():
    """When 1R already clears min-T1 the floor is inert: 1R/2R/3R exactly.

    GC's min T1 is 30 ticks = 3.0 points; a 4.0-point risk overtakes it.
    """
    params = _params("GC")
    entry = 1000.0
    plan = plan_trade_geometry(
        direction="LONG", entry=entry, tier="MEDIUM", params=params,
        structural_levels=[entry - 3.8],  # +2 ticks buffer = 4.0 risk
    )
    assert plan is not None
    assert plan.risk_ticks == pytest.approx(40.0, abs=1e-6)
    assert plan.targets == (1004.0, 1008.0, 1012.0)


# Refusals


def test_a_malformed_request_declines_rather_than_guessing():
    params = _params("GC")
    assert plan_trade_geometry(
        direction="NO_SIGNAL", entry=1000.0, tier="LOW", params=params,
        structural_levels=[999.0],
    ) is None
    assert plan_trade_geometry(
        direction="LONG", entry=0.0, tier="LOW", params=params,
        structural_levels=[999.0],
    ) is None
    assert plan_trade_geometry(
        direction="LONG", entry=1000.0, tier="LOW", params=params,
    ) is None


def test_non_numeric_levels_are_skipped_without_raising():
    params = _params("GC")
    plan = plan_trade_geometry(
        direction="LONG",
        entry=1000.0,
        tier="MEDIUM",
        params=params,
        structural_levels=[None, "998.0", True, float("nan"), 997.0],
    )
    assert plan is not None
    assert plan.stop_reference == 997.0


# The volatility floor (F1)
#
# Measured 2026-08-20 over 27 emitted signals reconstructed against T3
# (tasks/signal-stop-geometry-2026-08-20.md): 74% stopped out, median 7 minutes
# from emission, and ten of the twenty stop-outs reached T3 afterwards anyway,
# so the direction was right and the stop could not survive the wait. Stop
# distance in ATR units separates the two populations - a median of 0.42 for the
# losses against 0.75 for the wins - so a floor at 0.5 ATR refuses ten of the
# twenty losing stops and only two of the seven winning ones.
#
# A refused candidate is not a refused signal. It falls through to the next
# structural level and finally to the ATR stop, which clears the floor by
# construction because ATR_STOP_MULTIPLE is the larger multiple. Refusing a
# winner's tight stop therefore does not lose the win; it widens it.

# Kept as a literal rather than imported so this module states the floor it
# means independently of the implementation, and pins it in the last test.
_FLOOR = 0.5


def _nq_floor_case():
    """The real 190826LON2 geometry: NQ long, structure 2.00 points under entry.

    Emitted 2026-08-19 09:30Z at 29571.00 with a stop of 29569.00, stopped two
    minutes later, reached T3 at 12:33Z. NQ's median 15-minute true range over
    the sample is 31.5 points, so that stop was 0.06 ATR.
    """
    return _params("NQ"), 29571.0, 29570.0, 31.5


def test_a_stop_inside_the_volatility_floor_loses_to_a_further_level():
    params, entry, near_level, atr = _nq_floor_case()
    far_level = entry - 40.0

    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="LOW",
        params=params,
        structural_levels=[near_level, far_level],
        atr_points=atr,
    )

    assert plan is not None
    assert plan.stop_source == STOP_SOURCE_STRUCTURE
    assert plan.stop_reference == far_level
    assert abs(entry - plan.stop_loss) >= _FLOOR * atr - 1e-6


def test_a_lone_sub_floor_level_falls_through_to_the_atr_stop():
    params, entry, near_level, atr = _nq_floor_case()

    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="LOW",
        params=params,
        structural_levels=[near_level],
        atr_points=atr,
    )

    assert plan is not None
    assert plan.stop_source == STOP_SOURCE_ATR
    assert plan.risk_ticks == pytest.approx(
        ATR_STOP_MULTIPLE * atr / params.tick, abs=1e-6
    )


def test_the_floor_applies_to_recipe_stops_too():
    """A guaranteed loss is source-independent: doctrine does not exempt it."""
    params, entry, near_level, atr = _nq_floor_case()

    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="LOW",
        params=params,
        recipe_stops=[near_level],
        atr_points=atr,
    )

    assert plan is not None
    assert plan.stop_source == STOP_SOURCE_ATR


def test_the_floor_fails_open_when_no_atr_is_available():
    """ATR absence is a data-quality state, not a reason to stop emitting."""
    params, entry, near_level, _atr = _nq_floor_case()

    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="LOW",
        params=params,
        structural_levels=[near_level],
        atr_points=None,
    )

    assert plan is not None
    assert plan.stop_source == STOP_SOURCE_STRUCTURE
    assert plan.stop_loss == round(
        near_level - params.stop_buffer_ticks * params.tick, 2
    )


def test_the_floor_multiple_is_pinned_and_sits_below_the_fallback():
    """The invariant that keeps a plan producible whenever an ATR exists."""
    from booksmart.signals.geometry import ATR_STOP_FLOOR_MULTIPLE

    assert ATR_STOP_FLOOR_MULTIPLE == _FLOOR
    assert ATR_STOP_FLOOR_MULTIPLE < ATR_STOP_MULTIPLE


def test_the_floor_is_the_minimum_tradeable_size_when_no_atr():
    params, entry, near_level, _atr = _nq_floor_case()

    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="LOW",
        params=params,
        structural_levels=[near_level],
        atr_points=None,
    )

    assert plan is not None
    assert plan.floor_ticks == 75.0
    assert plan.stop_source == "min_size"
    assert plan.stop_loss == 29552.25


def test_a_sub_minimum_stop_gets_a_proportional_ladder():
    params, entry, near_level, _atr = _nq_floor_case()

    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="LOW",
        params=params,
        structural_levels=[near_level],
        atr_points=None,
    )

    assert plan is not None
    risk = entry - plan.stop_loss
    assert plan.targets[0] - entry == pytest.approx(risk)
    assert plan.targets[1] - entry == pytest.approx(2 * risk)
    assert plan.targets[2] - entry == pytest.approx(3 * risk)


def test_the_minimum_size_outranks_a_level_that_only_clears_the_noise_floor():
    params, entry, _near, atr = _nq_floor_case()
    between = entry - 17.0

    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="LOW",
        params=params,
        structural_levels=[between],
        atr_points=atr,
    )

    assert plan is not None
    assert plan.floor_ticks == 75.0
    assert plan.stop_source == STOP_SOURCE_ATR
