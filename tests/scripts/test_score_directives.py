"""The Brier driver's own tests (D504 item 3, plan section 7).

Everything that turns a stored directive into a score lives in the driver, so
this pins it there, the same way ``test_score_episode_outcomes.py`` next door
pins the P5 driver. ``tests/research/test_episode_outcome_scorer.py`` already
pins the race the driver calls.

Loaded by path, following the file next door. Nothing here touches Postgres:
``query`` is the only door to the container and no arm goes through it.
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from booksmart.research.episode_outcomes import Bar, RaceVerdict

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "score_directives.py"
_spec = importlib.util.spec_from_file_location("score_directives", _SCRIPT)
assert _spec and _spec.loader
S = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = S
_spec.loader.exec_module(S)

T0 = datetime(2026, 8, 25, 18, 0, tzinfo=timezone.utc)


def _bars(specs: list[tuple[int, float, float, float]]) -> list[Bar]:
    return [
        Bar(at=T0 + timedelta(minutes=m), high=h, low=lo, close=c)
        for m, h, lo, c in specs
    ]


# ── The forecast vector ───────────────────────────────────────────────────────


def test_a_long_primary_puts_its_mass_on_up_and_the_alternatives_elsewhere():
    v = S.forecast_vector("LONG", 0.55, "SHORT", 0.25, "NEUTRAL", 0.15)
    assert v == {"UP": 0.55, "DOWN": 0.25, "NEITHER": 0.15}


def test_a_neutral_primary_puts_its_mass_on_neither():
    # The stand-aside brief. NEUTRAL is a forecast that neither bar is reached,
    # not an absence of forecast, which is what makes it scorable at all.
    v = S.forecast_vector("NEUTRAL", 0.30, "LONG", 0.40, "SHORT", 0.25)
    assert v == {"UP": 0.40, "DOWN": 0.25, "NEITHER": 0.30}


def test_the_vector_is_left_five_points_short_and_is_not_renormalised():
    # The synthesizer assigns 0.95 by construction (rem = 0.95 - primary_p).
    # Renormalising here would silently score a brief nobody wrote, and the
    # cost of the missing mass is DE-53's whole question.
    v = S.forecast_vector("LONG", 0.65, "SHORT", 0.20, "NEUTRAL", 0.10)
    assert sum(v.values()) == pytest.approx(0.95, abs=1e-9)


def test_two_slots_naming_one_side_add_rather_than_overwrite():
    # No shipped directive does this today, but a dict built by assignment
    # would drop mass here and report a lower Brier than the brief earned.
    v = S.forecast_vector("LONG", 0.55, "LONG", 0.25, "NEUTRAL", 0.15)
    assert v["UP"] == pytest.approx(0.80)
    assert sum(v.values()) == pytest.approx(0.95)


def test_an_unrecognised_bias_raises_rather_than_being_dropped():
    with pytest.raises(ValueError, match="SIDEWAYS"):
        S.forecast_vector("SIDEWAYS", 0.55, "SHORT", 0.25, "NEUTRAL", 0.15)


# ── The observation ───────────────────────────────────────────────────────────


def test_a_decided_race_observes_one_of_the_three_classes():
    assert S.observed_vector(RaceVerdict.UP) == {"UP": 1.0, "DOWN": 0.0, "NEITHER": 0.0}
    assert S.observed_vector(RaceVerdict.DOWN) == {"UP": 0.0, "DOWN": 1.0, "NEITHER": 0.0}
    assert S.observed_vector(RaceVerdict.NEITHER) == {
        "UP": 0.0,
        "DOWN": 0.0,
        "NEITHER": 1.0,
    }


def test_an_ambiguous_or_unscorable_race_has_no_observation():
    # Both are excluded from every score and counted separately. Folding either
    # into NEITHER would move mass into the class the stand-aside brief holds,
    # which is the one class this report must not flatter.
    assert S.observed_vector(RaceVerdict.AMBIGUOUS) is None
    assert S.observed_vector(RaceVerdict.UNSCORABLE) is None


# ── The score ─────────────────────────────────────────────────────────────────


def test_a_perfect_forecast_scores_zero():
    perfect = {"UP": 1.0, "DOWN": 0.0, "NEITHER": 0.0}
    assert S.brier(perfect, S.observed_vector(RaceVerdict.UP)) == pytest.approx(0.0)


def test_the_score_sums_the_squared_error_over_all_three_classes():
    # Not the primary class alone: a brief that is wrong about which way is a
    # different failure from one that hedged, and only the full sum sees it.
    f = {"UP": 0.55, "DOWN": 0.25, "NEITHER": 0.15}
    expected = (0.55 - 1) ** 2 + 0.25**2 + 0.15**2
    assert S.brier(f, S.observed_vector(RaceVerdict.UP)) == pytest.approx(expected)


def test_the_missing_five_points_of_mass_cost_the_score():
    # A vector summing to 0.95 cannot score 0 even when it is right about the
    # side. This is the number DE-53 asks for, so it is pinned rather than
    # derived at report time.
    f = {"UP": 0.95, "DOWN": 0.0, "NEITHER": 0.0}
    assert S.brier(f, S.observed_vector(RaceVerdict.UP)) == pytest.approx(0.0025)


# ── The Murphy decomposition ──────────────────────────────────────────────────


def _row(cell, forecast, verdict):
    return S.ScoredRow(cell=cell, forecast=forecast, observed=S.observed_vector(verdict))


_A = {"UP": 0.6, "DOWN": 0.2, "NEITHER": 0.2}
_B = {"UP": 0.2, "DOWN": 0.6, "NEITHER": 0.2}


def test_the_decomposition_identity_holds_exactly():
    rows = [
        _row("a", _A, RaceVerdict.UP),
        _row("a", _A, RaceVerdict.UP),
        _row("a", _A, RaceVerdict.DOWN),
        _row("b", _B, RaceVerdict.DOWN),
        _row("b", _B, RaceVerdict.NEITHER),
    ]
    d = S.decompose(rows)
    assert d.brier == pytest.approx(d.reliability - d.resolution + d.uncertainty)


def test_a_forecast_equal_to_its_cells_own_rate_is_perfectly_reliable():
    # Two of three UP in cell a, forecast 2/3 UP: reliability is the distance
    # between the forecast and what the cell did, so here it is zero.
    f = {"UP": 2 / 3, "DOWN": 1 / 3, "NEITHER": 0.0}
    rows = [
        _row("a", f, RaceVerdict.UP),
        _row("a", f, RaceVerdict.UP),
        _row("a", f, RaceVerdict.DOWN),
    ]
    assert S.decompose(rows).reliability == pytest.approx(0.0)


def test_one_cell_carries_no_resolution():
    # Resolution is how far the cells' own rates sit from the pooled rate. With
    # a single cell there is nothing to separate, whatever the forecast says.
    rows = [
        _row("a", _A, RaceVerdict.UP),
        _row("a", _A, RaceVerdict.DOWN),
    ]
    assert S.decompose(rows).resolution == pytest.approx(0.0)


def test_cells_that_separate_the_outcome_carry_resolution():
    rows = [
        _row("a", _A, RaceVerdict.UP),
        _row("a", _A, RaceVerdict.UP),
        _row("b", _B, RaceVerdict.DOWN),
        _row("b", _B, RaceVerdict.DOWN),
    ]
    assert S.decompose(rows).resolution > 0.0


def test_uncertainty_is_the_climatology_and_ignores_the_forecast():
    # It is a property of the tape alone, which is why it is the denominator of
    # the skill score. Changing every forecast must not move it.
    outcomes = [RaceVerdict.UP, RaceVerdict.UP, RaceVerdict.DOWN, RaceVerdict.NEITHER]
    one = S.decompose([_row("a", _A, v) for v in outcomes])
    other = S.decompose([_row("a", _B, v) for v in outcomes])
    assert one.uncertainty == pytest.approx(other.uncertainty)
    assert one.uncertainty == pytest.approx(1 - (0.5**2 + 0.25**2 + 0.25**2))


def test_an_empty_table_decomposes_to_nothing_rather_than_to_zero():
    # Zero would read as a perfect forecast on a cell nobody traded.
    assert S.decompose([]) is None


def test_a_cell_carrying_two_different_forecasts_is_refused():
    # A mixed cell makes reliability depend on the row order (D513).
    rows = [_row("a", _A, RaceVerdict.UP), _row("a", _B, RaceVerdict.DOWN)]
    with pytest.raises(ValueError, match="one forecast"):
        S.decompose(rows)


def test_the_identity_holds_over_directives_that_share_a_label_quadruple():
    # The seam a reader observes, and it is the pairing of cell_of with
    # forecast_vector that has to hold rather than either alone (D513).
    pairs = [
        (_directive(primary_p=0.30, alt1_p=0.40, alt2_p=0.25), RaceVerdict.UP),
        (_directive(primary_p=0.30, alt1_p=0.40, alt2_p=0.25), RaceVerdict.DOWN),
        (_directive(primary_p=0.35, alt1_p=0.35, alt2_p=0.25), RaceVerdict.DOWN),
        (_directive(primary_p=0.35, alt1_p=0.35, alt2_p=0.25), RaceVerdict.NEITHER),
    ]
    rows = [
        S.ScoredRow(
            S.cell_of(d),
            S.forecast_vector(
                d.bias, d.primary_p, d.alt1_bias, d.alt1_p, d.alt2_bias, d.alt2_p
            ),
            S.observed_vector(v),
        )
        for d, v in pairs
    ]
    d = S.decompose(rows)
    assert d.brier == pytest.approx(d.reliability - d.resolution + d.uncertainty)


# ── The skill score ───────────────────────────────────────────────────────────


def test_the_skill_score_is_the_brier_against_the_tapes_own_climatology():
    assert S.skill_score(0.25, 0.50) == pytest.approx(0.5)


def test_a_score_worse_than_climatology_is_negative_rather_than_floored():
    # The registered prediction for the WAIT cells is a negative skill, so
    # clamping at zero would erase the result this report exists to produce.
    assert S.skill_score(0.75, 0.50) == pytest.approx(-0.5)


def test_a_single_outcome_class_has_no_climatology_to_beat():
    assert S.skill_score(0.10, 0.0) is None


# ── The distance the race is run over ─────────────────────────────────────────


def test_the_hourly_atr_reads_the_bars_before_the_directive_not_after():
    # Reading forward would size the race with the move it is scoring.
    before = _bars([(m, 2400.0 + m, 2400.0 + m - 4, 2400.0 + m) for m in range(-960, 0)])
    after = _bars([(m, 3000.0, 2000.0, 2500.0) for m in range(60)])
    series = before + after
    stamps = [b.at for b in series]
    # 63 = 59 of drift + 4 of bar range, beating the 60-point gap. The exact
    # value separates a forward read from a wrong bucket width from a wrong
    # period; a bound catches only the first.
    assert S.hourly_atr(series, stamps, T0) == pytest.approx(63.0)


def test_an_hour_with_a_hole_in_it_gives_no_atr_rather_than_a_fragments_range():
    # This tape has permanent RTH holes. An hour represented by ten minutes has
    # a tenth of an hour's range, so admitting it understates the distance the
    # race is run over and every cell it touches scores against the wrong bar.
    series = _bars(
        [
            (m, 2400.0 + m, 2400.0 + m - 4, 2400.0 + m)
            for m in range(-960, 0)
            if not (-300 <= m < -250)
        ]
    )
    assert S.hourly_atr(series, [b.at for b in series], T0) is None


@pytest.mark.parametrize(
    ("kept", "admitted"), [(47, False), (48, True)]
)
def test_the_hour_is_admitted_at_forty_eight_of_its_minutes_and_not_at_forty_seven(
    kept, admitted
):
    # 48 is 60 at the shipped 12-in-15 fill ratio. Pinned as a pair on the
    # boundary: an arm at ten present minutes says a fragment is refused, and
    # says nothing at all about where the line between them sits.
    dropped = 60 - kept
    series = _bars(
        [
            (m, 2400.0 + m, 2400.0 + m - 4, 2400.0 + m)
            for m in range(-960, 0)
            if not (-300 <= m < -300 + dropped)
        ]
    )
    got = S.hourly_atr(series, [b.at for b in series], T0)
    assert (got is not None) is admitted


def test_thin_history_gives_no_atr_rather_than_a_partial_one():
    series = _bars([(m, 2401.0, 2399.0, 2400.0) for m in range(-30, 0)])
    assert S.hourly_atr(series, [b.at for b in series], T0) is None


# ── The join to the tape ──────────────────────────────────────────────────────


def _directive(**kw):
    base = {
        "id": 1,
        "created_at": T0,
        "instrument": "GCZ6:COMEX",
        "brief_mode": "mech",
        "regime": "BALANCE",
        "bias": "LONG",
        "conviction": "MODERATE",
        "primary_p": 0.55,
        "alt1_bias": "SHORT",
        "alt1_p": 0.25,
        "alt2_bias": "NEUTRAL",
        "alt2_p": 0.15,
    }
    return S.Directive(**{**base, **kw})


def test_a_directive_keyed_with_its_exchange_finds_tape_keyed_without_it():
    # staging_mech_directives stores GCZ6:COMEX and minute_bars stores GCZ6.
    # Joining on the raw string matches nothing, and the run then reports 2421
    # UNSCORABLE, which reads as absent tape rather than as an absent join.
    flat = [(m, 2400.5, 2399.5, 2400.0) for m in range(-60, 61) if m != 10]
    series = _bars([*flat, (10, 2412.0, 2399.5, 2410.0)])
    series.sort(key=lambda b: b.at)
    raced = S.race_all([_directive()], {"GCZ6": series}, timedelta(minutes=60), "t3")
    assert raced[0][1] is RaceVerdict.UP


def test_two_directives_differing_only_in_probability_are_different_cells():
    # Each conviction tier ships two probabilities 0.05 apart (D513).
    a = _directive(primary_p=0.30, alt1_p=0.40, alt2_p=0.25)
    b = _directive(primary_p=0.35, alt1_p=0.35, alt2_p=0.25)
    assert S.cell_of(a) != S.cell_of(b)


def test_the_cell_still_reads_as_product_then_side_for_its_consumers():
    # is_directional and the per-cell table both index the cell positionally,
    # so the probability goes on the end rather than anywhere more natural.
    cell = S.cell_of(_directive(bias="LONG"))
    assert cell[0] == "GCZ6:COMEX"
    assert S.is_directional(cell) is True
    assert " ".join(cell).startswith("GCZ6:COMEX LONG MODERATE SHORT")


def test_tape_that_is_genuinely_absent_is_still_unscorable():
    # The control on the arm above: the join must find the bars, not invent a
    # verdict when there are none.
    raced = S.race_all([_directive()], {"ESU6": []}, timedelta(minutes=60), "t3")
    assert raced[0][1] is RaceVerdict.UNSCORABLE


# ── The session split ─────────────────────────────────────────────────────────


def test_the_session_bucket_is_the_shipped_one_rather_than_a_new_window():
    # Borrowing the shipped classifier rather than inventing an RTH window is
    # the same rule t3_distance follows: no new prior inside a measurement.
    assert S.session_of(datetime(2026, 8, 25, 18, 0, tzinfo=timezone.utc)) == "NEW_YORK"
    assert S.session_of(datetime(2026, 8, 25, 3, 0, tzinfo=timezone.utc)) == "ASIA"


def test_rth_is_the_new_york_bucket_and_everything_else_is_overnight():
    assert S.is_rth("NEW_YORK") is True
    assert S.is_rth("LONDON") is False
    assert S.is_rth("ASIA") is False
    assert S.is_rth("SYDNEY") is False


# -- The deferred-evaluation sweep ---------------------------------------------


def test_the_climatology_is_the_measured_rate_of_each_class():
    # DE-54 wants the rate at which NEITHER bar is reached, per product, to
    # replace the constant 0.30 the stand-aside line used to print.
    rows = [
        _row(("GC", "NEUTRAL", "WAIT", "LONG"), _A, RaceVerdict.NEITHER),
        _row(("GC", "NEUTRAL", "WAIT", "LONG"), _A, RaceVerdict.NEITHER),
        _row(("GC", "NEUTRAL", "WAIT", "LONG"), _A, RaceVerdict.UP),
        _row(("GC", "NEUTRAL", "WAIT", "LONG"), _A, RaceVerdict.DOWN),
    ]
    assert S.climatology(rows) == {"UP": 0.25, "DOWN": 0.25, "NEITHER": 0.5}


def test_the_climatology_of_one_row_is_that_row_and_not_a_prior():
    rows = [_row(("GC", "LONG", "WEAK", "SHORT"), _A, RaceVerdict.UP)]
    assert S.climatology(rows) == {"UP": 1.0, "DOWN": 0.0, "NEITHER": 0.0}


def test_renormalising_scales_the_mass_to_one_and_keeps_the_ratios():
    # DE-53 asks what the unassigned 0.05 costs. Answering it needs the same
    # rows scored both ways, so the scaling has to exist without becoming the
    # default: forecast_vector still returns the brief as published.
    v = S.renormalised({"UP": 0.55, "DOWN": 0.25, "NEITHER": 0.15})
    assert sum(v.values()) == pytest.approx(1.0)
    assert v["UP"] / v["DOWN"] == pytest.approx(0.55 / 0.25)


def test_renormalising_an_empty_forecast_leaves_it_alone():
    # No shipped row is all zeros, but a divide by the total would raise here
    # and take down a whole report for one malformed directive.
    assert S.renormalised(dict.fromkeys(S.CLASSES, 0.0)) == dict.fromkeys(
        S.CLASSES, 0.0
    )


def test_the_residual_costs_brier_on_every_class_at_once():
    # The published vector is short on all three, so the penalty is not a
    # rounding artefact of the class that resolved: it is paid whatever wins.
    published = {"UP": 0.55, "DOWN": 0.25, "NEITHER": 0.15}
    observed = S.observed_vector(RaceVerdict.UP)
    assert S.brier(published, observed) > S.brier(S.renormalised(published), observed)


def test_a_directional_cell_is_one_whose_primary_side_is_long_or_short():
    # DE-52 asks whether the DIRECTIONAL cells resolve better than climatology
    # at the current neutral quantile, so the split has to read the primary
    # bias and not the conviction, which is WAIT on plenty of directional rows.
    assert S.is_directional(("GC", "LONG", "WEAK", "SHORT")) is True
    assert S.is_directional(("GC", "SHORT", "WAIT", "LONG")) is True
    assert S.is_directional(("GC", "NEUTRAL", "WAIT", "LONG")) is False


# -- What recalibration could buy -----------------------------------------------


def _split_sample() -> list[S.ScoredRow]:
    """Two cells that separate the tape, each with one row against them."""
    a = [RaceVerdict.UP, RaceVerdict.UP, RaceVerdict.UP, RaceVerdict.DOWN]
    b = [RaceVerdict.DOWN, RaceVerdict.DOWN, RaceVerdict.DOWN, RaceVerdict.UP]
    return [_row("a", _A, v) for v in a] + [_row("b", _B, v) for v in b]


def test_the_mean_brier_averages_over_the_rows_rather_than_summing():
    rows = [_row("a", {"UP": 1.0, "DOWN": 0.0, "NEITHER": 0.0}, RaceVerdict.UP)] * 3
    assert S.mean_brier(rows) == pytest.approx(0.0)
    assert S.mean_brier([*rows, _row("a", _A, RaceVerdict.DOWN)]) == pytest.approx(
        ((0.6**2) + (0.2 - 1) ** 2 + 0.2**2) / 4
    )


def test_recalibrating_every_cell_to_its_own_rate_removes_all_reliability():
    assert S.decompose(
        S.recalibrated(_split_sample())
    ).reliability == pytest.approx(0.0)


def test_recalibration_keeps_the_cells_so_it_cannot_add_resolution():
    # This is what bounds the exercise. Replacing the numbers cannot make the
    # brief separate outcomes it was not already separating.
    rows = _split_sample()
    assert S.decompose(S.recalibrated(rows)).resolution == pytest.approx(
        S.decompose(rows).resolution
    )


def test_the_recalibration_ceiling_is_resolution_over_uncertainty():
    # The number the operator's decision turns on. Reliability goes to zero and
    # the other two terms do not move, so BS falls to UNC - RES exactly.
    d = S.decompose(_split_sample())
    ceiling = S.decompose(S.recalibrated(_split_sample())).skill
    assert ceiling == pytest.approx(d.resolution / d.uncertainty)
    assert ceiling == pytest.approx(0.25)


def test_leaving_a_row_out_forecasts_it_from_the_rest_of_its_own_cell():
    # The row itself is excluded, which is the whole point: a fit that has seen
    # the outcome it is scored on measures nothing.
    held = S.leave_one_out(_split_sample())
    assert held[3].forecast == {"UP": 1.0, "DOWN": 0.0, "NEITHER": 0.0}
    assert held[0].forecast == pytest.approx(
        {"UP": 2 / 3, "DOWN": 1 / 3, "NEITHER": 0.0}
    )


def test_a_cell_seen_once_falls_back_to_the_rest_of_the_sample():
    # Not to a prior. A bin the fit has never seen twice gets the pooled rate
    # computed without this row, so nothing is invented and nothing leaks.
    rows = [*_split_sample(), _row("c", _A, RaceVerdict.NEITHER)]
    held = S.leave_one_out(rows)
    assert held[-1].forecast == pytest.approx({"UP": 0.5, "DOWN": 0.5, "NEITHER": 0.0})


def test_a_single_row_has_no_held_out_estimate_at_all():
    # Empty rather than a uniform third each: decompose already reads an empty
    # table as n/a, and a prior here would be a number nobody measured.
    assert S.leave_one_out([_row("a", _A, RaceVerdict.UP)]) == []


def test_the_held_out_fit_scores_worse_than_the_ceiling_it_is_measured_against():
    # The claim the report makes. The ceiling is fitted on the rows it scores,
    # so it is an upper bound and not a forecast anybody could have published.
    rows = _split_sample()
    unc = S.decompose(rows).uncertainty
    ceiling = S.decompose(S.recalibrated(rows)).skill
    held = S.skill_score(S.mean_brier(S.leave_one_out(rows)), unc)
    assert held < ceiling
    assert held == pytest.approx(-1 / 3)


# -- DE-59, the reference LLM against the synthesizer ---------------------------


def test_the_brain_keeps_its_own_probability_on_the_class_it_named():
    # Completing the vector may not move the one number the brain published.
    for rule in ("equal", "neither"):
        assert S.brain_forecast_vector("LONG", 0.55, rule)["UP"] == pytest.approx(0.55)
        assert S.brain_forecast_vector("SHORT", 0.65, rule)["DOWN"] == pytest.approx(
            0.65
        )


def test_the_equal_rule_splits_the_rest_over_the_two_classes_it_did_not_name():
    # Maximum entropy given what the brain published, which is nothing at all
    # about the other two: it ships a headline call and one probability.
    v = S.brain_forecast_vector("LONG", 0.55, "equal")
    assert v == pytest.approx({"UP": 0.55, "DOWN": 0.20, "NEITHER": 0.20})


def test_the_neither_rule_reads_a_directional_call_as_the_rest_standing_aside():
    v = S.brain_forecast_vector("SHORT", 0.55, "neither")
    assert v == pytest.approx({"UP": 0.0, "DOWN": 0.55, "NEITHER": 0.40})


def test_the_neither_rule_splits_a_neutral_call_because_there_is_no_third():
    # NEUTRAL is already the class the rest would go to, so this rule has to
    # fall back or it would return the equal rule's answer under another name.
    v = S.brain_forecast_vector("NEUTRAL", 0.55, "neither")
    assert v == pytest.approx({"UP": 0.20, "DOWN": 0.20, "NEITHER": 0.55})


def test_both_rules_carry_the_total_the_synthesizer_publishes():
    # DE-53 measured the unassigned 0.05 as worth 0.0006 to 0.0014 of Brier.
    # Matching it on both arms takes it out of the difference entirely.
    for rule in ("equal", "neither"):
        for bias in ("LONG", "SHORT", "NEUTRAL"):
            v = S.brain_forecast_vector(bias, 0.45, rule)
            assert sum(v.values()) == pytest.approx(0.95)


def test_an_unrecognised_brain_bias_raises_rather_than_being_dropped():
    with pytest.raises(ValueError, match="SIDEWAYS"):
        S.brain_forecast_vector("SIDEWAYS", 0.55, "equal")


def test_an_unrecognised_completion_rule_raises_rather_than_choosing_one():
    with pytest.raises(ValueError, match="midpoint"):
        S.brain_forecast_vector("LONG", 0.55, "midpoint")


def test_a_probability_above_the_total_raises_rather_than_going_negative():
    # The stored maximum is 0.90, so this is a guard and not a live case. An
    # even split of a negative remainder is a forecast nobody could publish.
    with pytest.raises(ValueError, match="0.95"):
        S.brain_forecast_vector("LONG", 0.99, "equal")


def test_two_brain_rows_sharing_a_label_pair_still_differ_by_probability():
    # brain_primary_p is not determined by brain_conviction the way the
    # synthesizer's is: NEUTRAL/WAIT alone spans 0.30 to 0.90 over 372 rows.
    a = _directive(brain_bias="NEUTRAL", brain_conviction="WAIT", brain_primary_p=0.45)
    b = _directive(brain_bias="NEUTRAL", brain_conviction="WAIT", brain_primary_p=0.55)
    assert S.brain_cell_of(a) != S.brain_cell_of(b)
    assert S.is_directional(S.brain_cell_of(a)) is False


def test_the_arms_score_the_same_rows_or_neither_arm_scores_them():
    # The comparison is worthless if the two arms run over different corpora.
    # 214 of the 680 shadow rows carry no brain probability at all, and they
    # are reference failures rather than absent data.
    both = _directive(id=1, brain_bias="LONG", brain_primary_p=0.55)
    no_tape = _directive(id=2, brain_bias="LONG", brain_primary_p=0.55)
    no_brain = _directive(id=3, brain_bias=None, brain_primary_p=None)
    # One stored row has a bias and no probability, and it is the only shape
    # that reaches brain_forecast_vector with a None and raises there.
    half_brain = _directive(id=4, brain_bias="LONG", brain_primary_p=None)
    raced = [
        (both, RaceVerdict.UP, "NEW_YORK"),
        (no_tape, RaceVerdict.UNSCORABLE, "NEW_YORK"),
        (no_brain, RaceVerdict.DOWN, "NEW_YORK"),
        (half_brain, RaceVerdict.DOWN, "NEW_YORK"),
    ]
    assert [d.id for d, _v, _s in S.brain_paired(raced)] == [1]
