"""Mechanical stop/target placement (Phase 3 / D3).

``plan_trade_geometry`` is the sole author of a directional signal's risk. The
properties pinned here are the ones a wrong answer costs money on:

* the tier cap is a HARD invariant for every product — never widened, never met
  by inventing a stop tighter than the structure it is anchored to;
* structure outranks ATR whenever both are available;
* ``None`` (i.e. no directional signal) is the outcome when no source fits;
* T1 clears the product's locked minimum-T1 distance and the ladder stays
  monotone, which is what ``emission._geometry_fails`` requires.

Product values come from ``LOCKED_PRODUCT_PARAMS`` via
``locked_construction_params`` — nothing here hardcodes a tick or a cap.
"""

from __future__ import annotations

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


def _risk_ticks(entry: float, stop: float, params) -> float:
    return abs(entry - stop) / params.tick


# ---------------------------------------------------------------------------
# The cap


@pytest.mark.parametrize("product", PRODUCTS)
@pytest.mark.parametrize("direction", ["LONG", "SHORT"])
def test_a_low_tier_plan_never_exceeds_the_products_risk_cap(product, direction):
    """Levels are offered at every distance from 1 to 40 ticks; LOW must not
    reach past the cap for ANY product, and the plan it does return must be a
    real structural stop rather than a number invented to fit."""
    params = _params(product)
    entry = 1000.0
    sign = -1.0 if direction == "LONG" else 1.0
    levels = [entry + sign * n * params.tick for n in range(1, 41)]

    plan = plan_trade_geometry(
        direction=direction,
        entry=entry,
        tier="LOW",
        params=params,
        structural_levels=levels,
    )

    assert plan is not None
    assert plan.risk_ticks <= params.low_risk_cap_ticks + 1e-6
    assert plan.stop_source == STOP_SOURCE_STRUCTURE
    # The stop sits a buffer BEYOND the level it names — never on it.
    assert plan.stop_reference is not None
    assert _risk_ticks(plan.stop_reference, plan.stop_loss, params) == pytest.approx(
        params.stop_buffer_ticks, abs=1e-6
    )


@pytest.mark.parametrize("product", PRODUCTS)
def test_no_structure_inside_the_cap_means_no_directional_signal(product):
    """The only level available is far outside the cap.

    Widening to it would ship a LOW signal with MEDIUM-sized risk; tightening
    to the cap would invent a stop inside sub-minute noise. The answer is
    neither — it is no signal. The identical call at MEDIUM (uncapped) DOES
    return a plan, so the ``None`` is the cap and nothing else.
    """
    params = _params(product)
    entry = 1000.0
    far = entry - (params.low_risk_cap_ticks + 25) * params.tick

    assert (
        plan_trade_geometry(
            direction="LONG", entry=entry, tier="LOW", params=params,
            structural_levels=[far],
        )
        is None
    )
    uncapped = plan_trade_geometry(
        direction="LONG", entry=entry, tier="MEDIUM", params=params,
        structural_levels=[far],
    )
    assert uncapped is not None
    assert uncapped.risk_ticks > params.low_risk_cap_ticks


@pytest.mark.parametrize("product", PRODUCTS)
def test_an_over_cap_atr_never_becomes_a_low_tier_stop(product):
    """1.5 ATR is one to two orders of magnitude past every product's LOW cap.

    An ATR of 40 ticks is far outside the cap for GC/ES/NQ alike. LOW must
    decline; MEDIUM takes the same ATR stop, which proves the ATR itself was
    usable and the cap alone rejected it.
    """
    params = _params(product)
    entry = 1000.0
    atr = 40 * params.tick

    assert (
        plan_trade_geometry(
            direction="LONG", entry=entry, tier="LOW", params=params, atr_points=atr
        )
        is None
    )
    medium = plan_trade_geometry(
        direction="LONG", entry=entry, tier="MEDIUM", params=params, atr_points=atr
    )
    assert medium is not None
    assert medium.stop_source == STOP_SOURCE_ATR
    assert medium.risk_ticks == pytest.approx(ATR_STOP_MULTIPLE * 40, abs=1e-6)


def test_medium_and_high_are_uncapped_and_low_is_the_capped_tier():
    params = _params("GC")
    assert tier_cap_ticks("LOW", params) == params.low_risk_cap_ticks
    assert tier_cap_ticks("MEDIUM", params) is None
    assert tier_cap_ticks("HIGH", params) is None
    # An absent tier is treated as LOW, matching the parser default.
    assert tier_cap_ticks(None, params) == params.low_risk_cap_ticks


# ---------------------------------------------------------------------------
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
        structural_levels=[entry - 0.5],
        recipe_stops=[entry - 2.0],
    )
    assert plan is not None
    assert plan.stop_source == STOP_SOURCE_RECIPE
    assert plan.stop_loss == 998.0


def test_an_over_cap_recipe_stop_falls_through_to_structure_inside_the_cap():
    """"Clamp to a structural level inside the cap" — the recipe is not widened
    to, and not shrunk; the next source down is consulted instead."""
    params = _params("GC")
    entry = 1000.0
    inside = entry - 0.1  # 1 tick away; +2 ticks buffer = 3 ticks risk, cap 5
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
    assert plan.risk_ticks == pytest.approx(3.0, abs=1e-6)


def test_the_nearest_qualifying_level_is_chosen_not_the_first_listed():
    params = _params("GC")
    entry = 1000.0
    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="MEDIUM",
        params=params,
        structural_levels=[entry - 9.0, entry - 2.0, entry - 5.0],
    )
    assert plan is not None
    assert plan.stop_loss == round(entry - 2.0 - params.stop_buffer_ticks * params.tick, 2)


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
    (0.05 on a 0.10 tick) and the structural level 2.00 out is taken instead.
    The recipe otherwise outranks structure, so only the sub-tick rule can
    explain the choice.
    """
    params = _params("GC")
    entry = 1000.0
    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="MEDIUM",
        params=params,
        structural_levels=[entry - 2.0],
        recipe_stops=[entry - 0.05],
    )
    assert plan is not None
    assert plan.stop_source == STOP_SOURCE_STRUCTURE
    assert plan.stop_loss == round(entry - 2.0 - params.stop_buffer_ticks * params.tick, 2)
    assert plan.risk_ticks >= 1.0

    # The same sub-tick recipe with NO other source is a decline, not a rounding.
    assert (
        plan_trade_geometry(
            direction="LONG", entry=entry, tier="MEDIUM", params=params,
            recipe_stops=[entry - 0.05],
        )
        is None
    )


# ---------------------------------------------------------------------------
# Targets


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


# ---------------------------------------------------------------------------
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
