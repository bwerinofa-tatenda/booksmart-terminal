"""Axis-R verdict predicate (``indicators/delta/reward.py``).

The predicate is the ONE implementation of "were the aggressors rewarded?" in
the codebase. Three consumers read it: the signal prompt's ``reward_check``
line, the mech directive's cumulative-delta classifier, and the terminal's AXIS
R column. Before this module existed the terminal ran its own copy in
TypeScript, on an uncalibrated product-blind floor table, and disagreed with the
prompt on live data.

The last test here is the one that matters most: it pins the predicate and the
production prompt renderer to the same answer, so the two cannot drift again
without a red test.
"""

from pathlib import Path

import pytest

from booksmart.ai import prompt_builder
from booksmart.indicators.delta import reward
from booksmart.indicators.delta.reward import (
    REWARD_DELTA_FLOOR,
    REWARD_RETURNS_FLOOR_POINTS,
    axis_r_verdict,
)
from booksmart.products.templates import configure_reward_floors, load_template

REPO = Path(__file__).resolve().parents[2]


@pytest.fixture(autouse=True)
def _gc_floors():
    """Pin GC's floors for every test here, and restore afterwards.

    The floor dicts are module-level and rewritten in place per product, so a
    test that leaves NQ's floors loaded steers every later test in the session.
    """
    delta_before = dict(REWARD_DELTA_FLOOR)
    returns_before = dict(REWARD_RETURNS_FLOOR_POINTS)
    configure_reward_floors(load_template(REPO / "config/templates/gc-default.yaml"))
    yield
    REWARD_DELTA_FLOOR.clear()
    REWARD_DELTA_FLOOR.update(delta_before)
    REWARD_RETURNS_FLOOR_POINTS.clear()
    REWARD_RETURNS_FLOOR_POINTS.update(returns_before)


def _tf(delta, returns_points, fill=1.0):
    return {
        "delta": delta,
        "returns_points": returns_points,
        "window_fill_pct": fill,
    }


# GC 5m floors after the fixture: delta 200, returns 5.0.


def test_signs_agree_and_the_move_pays_is_rewarded():
    v = axis_r_verdict("5m", _tf(500, 8.0))
    assert (v.verdict, v.side, v.below_floor) == ("REWARDED", "BUY", False)

    v = axis_r_verdict("5m", _tf(-500, -8.0))
    assert (v.verdict, v.side, v.below_floor) == ("REWARDED", "SELL", False)


def test_signs_oppose_is_divergent():
    """Price moved against heavy one-sided flow: the absorption read."""
    v = axis_r_verdict("5m", _tf(500, -8.0))
    assert (v.verdict, v.side, v.below_floor) == ("DIVERGENT", "BUY", False)


def test_signs_agree_but_the_move_is_under_the_returns_floor_is_unrewarded():
    """Aggressors right, price has not paid yet. 4.9 is under GC's 5m 5.0."""
    v = axis_r_verdict("5m", _tf(500, 4.9))
    assert (v.verdict, v.side, v.below_floor) == ("UNREWARDED", "BUY", False)


def test_an_exactly_flat_window_is_unrewarded_not_divergent():
    """``returns_points == 0.0`` has no sign, so it cannot be DIVERGENT."""
    v = axis_r_verdict("5m", _tf(500, 0.0))
    assert (v.verdict, v.side) == ("UNREWARDED", "BUY")


def test_below_the_delta_floor_still_returns_a_verdict_flagged_below_floor():
    """The delta floor stops being a visibility gate (D-A3).

    The old frontend dropped these rows entirely, which is what left the AXIS R
    column blank 44% of the time on GC. Sign agreement is true whether or not
    the flow was big; the floor says whether it is tradeable.
    """
    v = axis_r_verdict("5m", _tf(199, 8.0))
    assert (v.verdict, v.side, v.below_floor) == ("REWARDED", "BUY", True)

    v = axis_r_verdict("5m", _tf(-199, 8.0))
    assert (v.verdict, v.side, v.below_floor) == ("DIVERGENT", "SELL", True)


def test_the_floor_boundary_is_inclusive():
    """A delta exactly ON the floor has cleared it.

    Pins which side of the comparison the boundary falls on; without an arm
    sitting on it, a `<` to `<=` mutation survives.
    """
    assert axis_r_verdict("5m", _tf(200, 8.0)).below_floor is False
    assert axis_r_verdict("5m", _tf(199, 8.0)).below_floor is True


def test_the_returns_floor_boundary_is_inclusive():
    assert axis_r_verdict("5m", _tf(500, 5.0)).verdict == "REWARDED"
    assert axis_r_verdict("5m", _tf(500, 4.99)).verdict == "UNREWARDED"


def test_zero_net_delta_is_flat_with_no_side():
    """There is no aggressor side when the window nets exactly zero.

    The pre-existing predicate would have labelled this UNREWARDED(SELL),
    because its side is ``"BUY" if delta > 0 else "SELL"``. Measured at 0.15% to
    0.33% of samples over 14 days, so it is rare but it is not never.
    """
    v = axis_r_verdict("5m", _tf(0, 8.0))
    assert (v.verdict, v.side) == ("FLAT", None)


@pytest.mark.parametrize(
    "name, tf, why",
    [
        ("5m", _tf(500, 8.0, fill=0.49), "window under half filled"),
        ("5m", _tf(500, None), "no returns, so the axis cannot be evaluated"),
        ("5m", _tf(None, 8.0), "no delta"),
        ("5m", {"returns_points": 8.0, "window_fill_pct": 1.0}, "delta key absent"),
        ("5m", _tf(500, 8.0, fill=None), "fill unknown"),
        ("12h", _tf(500, 8.0), "timeframe carries no floor entry"),
    ],
)
def test_an_unevaluable_row_returns_none(name, tf, why):
    assert axis_r_verdict(name, tf) is None, why


def test_fill_boundary_is_inclusive():
    assert axis_r_verdict("5m", _tf(500, 8.0, fill=0.5)) is not None
    assert axis_r_verdict("5m", _tf(500, 8.0, fill=0.49)) is None


def test_floors_come_from_the_product_template():
    """The same reading must classify differently on GC and on ES.

    Driven through the production ``configure_reward_floors``, so a predicate
    holding its own copy of any one product's table fails here. 500 sits between
    GC's 5m floor of 200 and ES's re-seeded 684 (D262).
    """
    configure_reward_floors(load_template(REPO / "config/templates/gc-default.yaml"))
    assert REWARD_DELTA_FLOOR["5m"] == 200
    assert axis_r_verdict("5m", _tf(500, 8.0)).below_floor is False

    configure_reward_floors(load_template(REPO / "config/templates/es-draft.yaml"))
    assert REWARD_DELTA_FLOOR["5m"] == 684
    assert axis_r_verdict("5m", _tf(500, 8.0)).below_floor is True


def test_the_predicate_and_the_prompt_renderer_never_disagree():
    """The completion criterion of the alignment, as a test.

    For every timeframe the prompt's ``reward_check`` line emits a word for, the
    predicate must return that same word. This is what stopped being true when
    the terminal grew its own copy: on the operator's 2026-08-24 GC screenshot
    the UI read REWARDED on the 8h row while the prompt emitted nothing at all.
    """
    grid = {}
    for i, delta in enumerate([-5000, -500, -199, 0, 199, 500, 5000]):
        for j, rp in enumerate([-40.0, -4.9, 0.0, 4.9, 40.0]):
            grid[f"case_{i}_{j}"] = (delta, rp)

    for case, (delta, rp) in grid.items():
        timeframes = {"5m": _tf(delta, rp)}
        line = prompt_builder.PromptBuilder._format_reward_check(timeframes)
        v = axis_r_verdict("5m", timeframes["5m"])

        if not line:
            # The prompt omits below-floor and flat rows (D-A4, unchanged), so
            # the predicate must agree that this row is one of those two.
            assert v is None or v.below_floor or v.verdict == "FLAT", case
            continue

        word = line.removeprefix("- reward_check: 5m=").split("(")[0]
        assert v is not None, case
        assert v.verdict == word, f"{case}: prompt said {word}, predicate said {v.verdict}"
        assert v.below_floor is False, case


# ── The header badge's directional floor (D386) ──────────────────────────────
#
# A different question from Axis-R, on a different statistic. Axis-R asks
# whether price PAID the aggressors, so it needs returns. This asks only
# whether the flow was one-sided enough to name a side at all. GC's floor is
# the in-code default of 200, the two-thirds quantile of |30m net delta|
# measured in ``docs/cvd-badge-calibration-2026-08-24.md``.


def _row(delta, fill=1.0):
    """A 30m row carrying NO returns key: the badge must not need returns."""
    return {"delta": delta, "window_fill_pct": fill}


def test_a_one_sided_window_names_the_paying_side():
    assert reward.delta_state(_row(250)) == "BUYERS_PAYING"
    assert reward.delta_state(_row(-250)) == "SELLERS_PAYING"


def test_a_window_inside_the_floor_is_balanced():
    assert reward.delta_state(_row(199)) == "BALANCED"
    assert reward.delta_state(_row(-199)) == "BALANCED"
    assert reward.delta_state(_row(0)) == "BALANCED"


def test_the_directional_boundary_is_inclusive():
    """Pins which side of the comparison the boundary falls on.

    Without an arm sitting exactly ON the floor, a ``>=`` to ``>`` mutation
    survives every other test in this section.
    """
    assert reward.delta_state(_row(200)) == "BUYERS_PAYING"
    assert reward.delta_state(_row(-200)) == "SELLERS_PAYING"


def test_the_badge_is_judgeable_on_a_row_where_axis_r_is_not():
    """Returns are missing, so Axis-R has no answer and the badge still does.

    The two must not share a gate. A row with no returns is ordinary early in
    a window, and sharing Axis-R's gate would leave the header reading
    WARMING UP on a window that is completely full.
    """
    row = _row(250)
    assert axis_r_verdict("30m", row) is None
    assert reward.delta_state(row) == "BUYERS_PAYING"


@pytest.mark.parametrize(
    "row, why",
    [
        (_row(250, fill=0.49), "window under half filled"),
        (_row(250, fill=None), "fill unknown"),
        (_row(None), "no delta"),
        ({"window_fill_pct": 1.0}, "delta key absent"),
    ],
)
def test_an_unjudgeable_row_returns_none(row, why):
    """None means "cannot judge", which the header renders as WARMING UP.

    Never coerced to BALANCED: a half-filled window that happens to net near
    zero is not a balanced market, it is an unfinished measurement.
    """
    assert reward.delta_state(row) is None, why


def test_the_fill_boundary_is_inclusive():
    assert reward.delta_state(_row(250, fill=0.5)) is not None
    assert reward.delta_state(_row(250, fill=0.49)) is None


def test_the_floor_is_read_at_call_time_never_bound_at_import(monkeypatch):
    """D-B1, and it is the reason nothing outside ``reward.py`` names this.

    The floor DICTS are mutated in place, so an importer holding a reference
    still sees a re-configure. A scalar cannot be mutated in place, only
    rebound, and a module that did ``from reward import
    DIRECTIONAL_DELTA_FLOOR_30M`` would hold gold's 200 forever inside an ES
    process. The predicate reads the global on every call, so the only way to
    reintroduce the trap is to stop doing that, and this test is what fails.
    """
    assert reward.delta_state(_row(300)) == "BUYERS_PAYING"
    monkeypatch.setattr(reward, "DIRECTIONAL_DELTA_FLOOR_30M", 480)
    assert reward.delta_state(_row(300)) == "BALANCED"
    assert reward.delta_state(_row(480)) == "BUYERS_PAYING"
