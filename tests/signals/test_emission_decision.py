"""Unit tests for the pure emission-decision module (Plan 1/4).

Encodes all four §1.7 worked-example acceptance vectors verbatim, plus each hard
gate in isolation, E3 first-match ordering, clamp caps, the P1 corroboration
multiplier, None-heavy totality (no NaN), and reserved-row presence. Local
helpers only — no conftest changes (house style).
"""

import math
from dataclasses import replace

import pytest

from booksmart.signals.bias_tracker import parse_brief_directive
from booksmart.signals.construction import ConstructionAssessment, locked_construction_params
from booksmart.signals.emission import (
    EmissionInputs,
    EmissionParams,
    decide_emission,
    snapshot_inputs,
)
from booksmart.signals.geometry import plan_trade_geometry

P = EmissionParams()

_CONSTRUCTION_GATE_IDS = ("H5", "H6", "H7", "H8", "H9", "H10", "H11")


def _assessment(**over) -> ConstructionAssessment:
    """A fully-PASS construction assessment; override fields per test."""
    base = {
        "menu_status": "MENU_OK",
        "recipe_status": "PASS",
        "selected_recipe_id": "S3_TRAP_REVERSAL",
        "selected_direction": "LONG",
        "selected_anchor": 100.0,
        "selected_scenario": "S3_CONFIRMED",
        "selected_story": "VALUE_EDGE",
        "stop_status": "PASS",
        "stop_boundary": 94.8,
        "void_status": "NO_VOID",
        "stop_hunt_status": "PASS",
        "target_status": "PASS",
        "t1_status": "PASS",
        "story_magnet_status": "PASS",
        "story_magnet_price": None,
        "target_count": 3,
        "risk_ticks": 50.0,
        "low_stop_too_wide": False,
        "target_matches": (),
        "declaration": None,
        "declaration_present": False,
        "p3": 0.0,
        "p4": 0.0,
    }
    base.update(over)
    return ConstructionAssessment(**base)


def _d(inp):
    """Run the decision with the locked default params."""
    return decide_emission(inp, P)


def _inp(**over):
    """A plan-complete, all-gates-pass LONG signal; override fields per test."""
    base = {
        "sig_type": "LONG",
        "entry": 100.0,
        "stop": 95.0,
        "targets": [109.0],  # R = 9/5 = 1.8
        "declared_confidence": "HIGH",
        "confidence_explicit": True,
        "live_price": 100.0,
        "tick_size": 0.25,
        "entry_distance_pts": 10.0,
        "brief_bias": "LONG",
        "brief_conviction": "STRONG",
        "brief_dimensions_aligned": 5,
        "brief_malformed": False,
        "alt_biases": [],
        "flipped_to_bias": None,
        "bias_status": "HOLDS",
        "veto_reason": None,
        "panel_aligned": 5,
        "panel_opposed": 0,
    }
    base.update(over)
    return EmissionInputs(**base)


# --------------------------------------------------------------------------- #
# §1.7 worked examples — the four canonical acceptance vectors
# --------------------------------------------------------------------------- #

# sig 232 (Jul 8 15:33Z, truncated): SHORT, plan all None, brief SHORT/MEDIUM,
# veto not fired, panel aligned 3 / opposed 1.
_SIG_232 = EmissionInputs(
    sig_type="SHORT",
    entry=None,
    stop=None,
    targets=[],
    declared_confidence="MEDIUM",
    confidence_explicit=False,  # truncated output — tier never explicitly parsed
    live_price=None,
    tick_size=0.10,
    entry_distance_pts=10.0,
    brief_bias="SHORT",
    brief_conviction="MODERATE",
    brief_dimensions_aligned=3,
    brief_malformed=False,
    alt_biases=[],
    flipped_to_bias=None,
    bias_status="HOLDS",
    veto_reason=None,
    panel_aligned=3,
    panel_opposed=1,
)

# sig 233 (Jul 8 17:12Z): SHORT, entry 4080 / stop 4076.10 / T1 4055, live 4081.5,
# veto FIRED, panel aligned(SHORT) 0 / opposed 5, brief SHORT/MEDIUM, declared HIGH.
_SIG_233 = EmissionInputs(
    sig_type="SHORT",
    entry=4080.0,
    stop=4076.10,
    targets=[4055.0],
    declared_confidence="HIGH",
    confidence_explicit=True,
    live_price=4081.5,
    tick_size=0.10,
    entry_distance_pts=10.0,
    brief_bias="SHORT",
    brief_conviction="MODERATE",
    brief_dimensions_aligned=0,
    brief_malformed=False,
    alt_biases=[],
    flipped_to_bias=None,
    bias_status="HOLDS",
    veto_reason="opposite case is stronger",
    panel_aligned=0,
    panel_opposed=5,
)

# strong pass: LONG, plan complete, R 1.8, panel aligned 5 / opposed 0,
# brief LONG/HIGH, declared HIGH explicit, veto not fired.
_STRONG = _inp()

# marginal: SHORT, R 0.7, panel aligned 2 / opposed 1, brief bias LONG (opposed)
# BUT bias_status FLIPPED onto SHORT via matching Alt, declared MEDIUM explicit,
# veto fired (opposed_dims 1).
_MARGINAL = EmissionInputs(
    sig_type="SHORT",
    entry=100.0,
    stop=110.0,
    targets=[93.0],  # R = 7/10 = 0.7
    declared_confidence="MEDIUM",
    confidence_explicit=True,
    live_price=100.0,
    tick_size=0.25,
    entry_distance_pts=10.0,
    brief_bias="LONG",
    brief_conviction="STRONG",
    brief_dimensions_aligned=2,
    brief_malformed=False,
    alt_biases=["SHORT"],
    flipped_to_bias="SHORT",
    bias_status="FLIPPED",
    veto_reason="opposite case is stronger",
    panel_aligned=2,
    panel_opposed=1,
)


def test_sig_232_plan_incomplete_blocks():
    d = _d(_SIG_232)
    assert d.gates["H1"] == "FAIL"
    assert d.gates["H2"] == "SKIPPED_NO_PLAN"
    assert d.gates["H3"] == "SKIPPED_NO_PLAN"
    assert d.gates["H4"] == "SKIPPED_NO_PLAN"
    assert d.gates["B1"] == "PASS"  # veto not fired
    assert d.emit is False
    assert d.primary_reason == "H1_PLAN_INCOMPLETE"
    # net still computed; P2 skipped -> 0.0
    assert d.components["P2"] == 0.0
    assert not math.isnan(d.net)
    # E1 +2.0, E3 +1.5, E4 0.0, P1 0.0, P2 0.0
    assert d.components["E1"] == 2.0
    assert d.components["E3"] == 1.5
    assert d.net == pytest.approx(3.5)


def test_sig_233_stop_breached_blocks():
    d = _d(_SIG_233)
    assert d.gates["H1"] == "PASS"
    assert d.gates["H2"] == "FAIL"
    assert d.gates["H3"] == "PASS"
    assert d.gates["H4"] == "FAIL"
    assert d.gates["B1"] == "FAIL"
    assert d.components["E1"] == -5.0
    assert d.components["E3"] == 1.5
    assert d.components["E4"] == 1.0
    assert d.components["P1"] == -3.0
    assert d.components["P2"] == 0.0
    assert d.net == pytest.approx(-5.5)
    assert d.emit is False
    # first failing row in table order H1,H2,H3,H4,B1 -> H2
    assert d.primary_reason == "H2_STOP_BREACHED"


def test_strong_pass_emits_high():
    d = _d(_STRONG)
    assert all(d.gates[g] == "PASS" for g in ("H1", "H2", "H3", "H4", "B1"))
    # Plan 4 construction is unwired here (legacy): H5–H11 are inert.
    assert all(d.gates[g] == "SKIPPED_DISABLED" for g in _CONSTRUCTION_GATE_IDS)
    assert d.components["E1"] == 5.0
    assert d.components["E3"] == 2.0
    assert d.components["E4"] == 1.0
    assert d.net == pytest.approx(8.0)
    assert d.emit is True
    assert d.final_tier == "HIGH"  # clamp uncapped (aligned 5)
    assert d.primary_reason is None


def test_marginal_below_floor_blocks():
    d = _d(_MARGINAL)
    assert all(d.gates[g] == "PASS" for g in ("H1", "H2", "H3", "H4", "B1"))
    assert all(d.gates[g] == "SKIPPED_DISABLED" for g in _CONSTRUCTION_GATE_IDS)
    assert d.components["E1"] == 1.0
    assert d.components["E3"] == 1.5  # FLIPPED branch beats the opposed bias
    assert d.components["E4"] == 0.5
    assert d.components["P1"] == -1.5
    assert d.components["P2"] == -0.5
    assert d.net == pytest.approx(1.0)
    assert d.emit is False
    assert d.primary_reason == "SCORE_BELOW_FLOOR"
    assert d.final_tier == "LOW"  # tier LOW; clamp cap MEDIUM (aligned 2)


# --------------------------------------------------------------------------- #
# Hard gates in isolation (both LONG/SHORT sides for H2/H4)
# --------------------------------------------------------------------------- #


def test_h1_only_failure_skips_h2_h4():
    d = _d(_inp(entry=None))
    assert d.gates["H1"] == "FAIL"
    assert d.gates["H2"] == d.gates["H3"] == d.gates["H4"] == "SKIPPED_NO_PLAN"
    assert d.primary_reason == "H1_PLAN_INCOMPLETE"


def test_h1_missing_stop_and_empty_targets():
    assert _d(_inp(stop=None)).gates["H1"] == "FAIL"
    assert _d(_inp(targets=[])).gates["H1"] == "FAIL"


def test_h2_short_stop_breached():
    # SHORT geometry intact (stop>entry>T1); stop at/under live -> breach.
    d = _d(_inp(sig_type="SHORT", entry=100.0, stop=105.0, targets=[95.0], live_price=110.0))
    assert d.gates["H2"] == "FAIL"
    assert d.gates["H3"] == "PASS"
    assert d.gates["H4"] == "PASS"
    assert d.primary_reason == "H2_STOP_BREACHED"


def test_h2_long_stop_breached():
    d = _d(_inp(sig_type="LONG", entry=100.0, stop=95.0, targets=[110.0], live_price=90.0))
    assert d.gates["H2"] == "FAIL"
    assert d.gates["H4"] == "PASS"
    assert d.primary_reason == "H2_STOP_BREACHED"


def test_h2_no_live_price_distinct_reason():
    d = _d(_inp(live_price=None))
    assert d.gates["H2"] == "FAIL"
    assert d.gates["H3"] == "PASS"  # H3 cannot fire without a live price
    assert d.primary_reason == "H2_NO_LIVE_PRICE"


def test_h3_entry_far():
    # LONG so H2 passes (stop<live); entry far from live vs Y.
    d = _d(
        _inp(
            sig_type="LONG",
            entry=100.0,
            stop=95.0,
            targets=[115.0],
            live_price=120.0,
            entry_distance_pts=5.0,
        )
    )
    assert d.gates["H2"] == "PASS"
    assert d.gates["H3"] == "FAIL"
    assert d.gates["H4"] == "PASS"
    assert d.primary_reason == "H3_ENTRY_FAR"


def test_h4_short_geometry_bad():
    # target above entry for a SHORT -> not (stop>entry>T1).
    d = _d(_inp(sig_type="SHORT", entry=100.0, stop=105.0, targets=[110.0], live_price=100.0))
    assert d.gates["H2"] == "PASS"
    assert d.gates["H4"] == "FAIL"
    assert d.primary_reason == "H4_GEOMETRY"


def test_h4_long_geometry_bad():
    # stop above entry for a LONG -> not (stop<entry<T1).
    d = _d(_inp(sig_type="LONG", entry=100.0, stop=105.0, targets=[110.0], live_price=110.0))
    assert d.gates["H4"] == "FAIL"
    assert d.primary_reason == "H4_GEOMETRY"


def test_h4_stop_within_one_tick():
    d = _d(_inp(sig_type="LONG", entry=100.0, stop=99.9, targets=[110.0], tick_size=0.25))
    assert d.gates["H4"] == "FAIL"


def test_h4_targets_not_monotone():
    # LONG: T2 below T1 breaks non-decreasing order.
    d = _d(_inp(sig_type="LONG", entry=100.0, stop=95.0, targets=[110.0, 105.0]))
    assert d.gates["H4"] == "FAIL"


def test_h4_short_targets_not_monotone():
    # SHORT: T2 above T1 breaks the order in the trade direction. The mirror of the
    # LONG case above, which was the only one written; branch coverage on 2026-08-20
    # showed the SHORT arm of the monotone loop had never been taken.
    d = _d(_inp(sig_type="SHORT", entry=100.0, stop=105.0, targets=[90.0, 95.0], live_price=100.0))
    assert d.gates["H4"] == "FAIL"
    assert d.primary_reason == "H4_GEOMETRY"


def test_h4_ties_allowed_monotone():
    # equal adjacent targets (front-run clamp) are allowed.
    d = _d(_inp(sig_type="LONG", entry=100.0, stop=95.0, targets=[110.0, 110.0, 112.0]))
    assert d.gates["H4"] == "PASS"


def test_h4_rejects_a_ladder_the_min_t1_floor_lifted_off_1r():
    """Signal 506 verbatim: GC LONG, R = 3 ticks against a 30-tick floor.

    The rungs come back 3 ticks apart and 30 ticks from entry, labelled 1R/2R/3R
    while sitting 10R/11R/12R away, because the floor lifts T1 and monotonicity
    then drags the rest along at one risk-unit each. D548 (b) rejects it.
    """
    d = _d(
        _inp(
            sig_type="LONG",
            entry=4462.1,
            stop=4461.8,
            targets=[4465.1, 4465.4, 4465.7],
            live_price=4462.1,
            tick_size=0.10,
            min_t1_ticks=30,
        )
    )
    assert d.gates["H4"] == "FAIL"
    assert d.primary_reason == "H4_RISK_UNDER_MIN_T1"


def test_h4_passes_when_risk_is_exactly_the_floor():
    """The same signal with a 30-tick stop: the floor touches without binding.

    T1 is a true 1R, so there is nothing to reject. It pins the exact side of
    the boundary; the inexact side is the binade test below (D603).
    """
    d = _d(
        _inp(
            sig_type="LONG",
            entry=4462.1,
            stop=4459.1,
            targets=[4465.1, 4468.1, 4471.1],
            live_price=4462.1,
            tick_size=0.10,
            min_t1_ticks=30,
        )
    )
    assert d.gates["H4"] == "PASS"


def test_h4_rejects_a_floored_short_ladder_too():
    """Signal 506 mirrored. The floor is a distance, so it binds both ways.

    Written because the risk is an ``abs()`` and nothing else took the SHORT
    arm: dropping that ``abs`` makes every SHORT read as a sub-tick stop, which
    fails H4 for the wrong reason, and the gate looks fine from the LONG side.
    """
    d = _d(
        _inp(
            sig_type="SHORT",
            entry=4462.1,
            stop=4462.4,
            targets=[4459.1, 4458.8, 4458.5],
            live_price=4462.1,
            tick_size=0.10,
            min_t1_ticks=30,
        )
    )
    assert d.gates["H4"] == "FAIL"
    assert d.primary_reason == "H4_RISK_UNDER_MIN_T1"


def test_h4_passes_a_short_whose_stop_clears_the_floor():
    """The positive control for the arm above: a 50-tick SHORT stop still emits.

    Without it, a gate that fired on every SHORT would satisfy the failing arm
    and nothing would say the floor had stopped discriminating.
    """
    d = _d(
        _inp(
            sig_type="SHORT",
            entry=4462.1,
            stop=4467.1,
            targets=[4457.1, 4452.1, 4447.1],
            live_price=4462.1,
            tick_size=0.10,
            min_t1_ticks=30,
        )
    )
    assert d.gates["H4"] == "PASS"


def test_h4_floor_is_inert_when_the_product_declares_no_minimum():
    """The identical 3-tick stop passes once min_t1_ticks is left at its default.

    Pins the fail-open direction, so a caller that never wires the parameter
    cannot start suppressing signals without anyone changing the gate.
    """
    d = _d(
        _inp(
            sig_type="LONG",
            entry=4462.1,
            stop=4461.8,
            targets=[4465.1, 4465.4, 4465.7],
            live_price=4462.1,
            tick_size=0.10,
        )
    )
    assert d.gates["H4"] == "PASS"


def test_the_snapshot_carries_the_geometry_a_gated_attempt_would_lose():
    """D545: a suppression nothing recorded cannot be reviewed afterwards.

    A gated attempt writes no signal row, so entry, stop and targets survive
    only on the decision snapshot. Measured 2026-09-10: of the 80 attempts
    carrying a decision_json since 2026-09-01, none mentions entry at all.
    """
    snap = snapshot_inputs(
        _inp(entry=4462.1, stop=4461.8, targets=[4465.1, 4465.4, 4465.7])
    )
    assert snap["entry"] == 4462.1
    assert snap["stop"] == 4461.8
    assert snap["targets"] == [4465.1, 4465.4, 4465.7]


def test_b1_corroborated_opposition_blocks():
    d = _d(_inp(veto_reason="opposite case is stronger", panel_aligned=1, panel_opposed=4))
    assert d.gates["H1"] == d.gates["H2"] == d.gates["H3"] == d.gates["H4"] == "PASS"
    assert d.gates["B1"] == "FAIL"
    assert d.primary_reason == "B1_CORROBORATED_OPPOSITION"


def test_b1_cannot_fire_without_panel():
    # veto fired, panel absent -> opposed treated as 0, B1 cannot fire.
    d = _d(_inp(veto_reason="opposite case is stronger", panel_aligned=None, panel_opposed=None))
    assert d.gates["B1"] == "PASS"


# --------------------------------------------------------------------------- #
# E3 first-match ordering
# --------------------------------------------------------------------------- #


def test_e3_flipped_beats_unactivated_alt():
    # brief bias opposite; both a FLIPPED-onto-sig and a matching Alt present.
    d = _d(
        _inp(
            sig_type="LONG",
            brief_bias="SHORT",
            bias_status="FLIPPED",
            flipped_to_bias="LONG",
            alt_biases=["LONG"],
            panel_aligned=None,
            panel_opposed=None,
            brief_dimensions_aligned=0,
        )
    )
    assert d.components["E3"] == 1.5


def test_e3_unactivated_alt_beats_oppose():
    # brief bias opposite, no flip, but the direction is an unactivated Alt.
    d = _d(
        _inp(
            sig_type="LONG",
            brief_bias="SHORT",
            bias_status="HOLDS",
            flipped_to_bias=None,
            alt_biases=["LONG"],
            panel_aligned=None,
            panel_opposed=None,
            brief_dimensions_aligned=0,
        )
    )
    assert d.components["E3"] == 0.5


def test_e3_oppose_when_nothing_matches():
    d = _d(
        _inp(
            sig_type="LONG",
            brief_bias="SHORT",
            bias_status="HOLDS",
            flipped_to_bias=None,
            alt_biases=[],
            brief_malformed=False,
            panel_aligned=None,
            panel_opposed=None,
            brief_dimensions_aligned=0,
        )
    )
    assert d.components["E3"] == -3.0


def test_e3_main_bias_scaled_by_conviction():
    assert _d(_inp(brief_conviction="STRONG")).components["E3"] == 2.0
    assert _d(_inp(brief_conviction="MODERATE")).components["E3"] == 1.5
    assert _d(_inp(brief_conviction="WEAK")).components["E3"] == 1.0


def test_e3_conviction_vocabulary_is_the_one_production_actually_emits():
    """S42 regression: this test previously fed HIGH/MEDIUM/LOW and passed.

    Those tokens are never produced. The brief's conviction comes from
    ``ParsedBrief.conviction``, which ``bias_tracker.parse_brief_directive`` sets
    by straight pass-through from the directive block, and BOTH producers emit the
    §1.4 tier vocabulary (measured live: mech 307 WAIT / 4 WEAK / 3 MODERATE /
    1 STRONG; brain 122 / 18 / 10 / 2 — zero HIGH, MEDIUM or LOW between them).
    So the old constant's keys intersected reality nowhere, the ``.get`` default
    fired every cycle, and STRONG scored identically to WEAK.

    Scope, stated honestly: these tokens ARE hand-written literals and
    ``parse_brief_directive`` uppercases whatever it is handed, so this does NOT
    catch a producer-side rename — a real gap, tracked as S44 (the parser
    validates ``bias`` but never ``conviction``). What it does pin is that the
    three tokens production actually emits are ``conv_mult`` keys, which is the
    assertion whose absence let S42 survive the module's whole life.
    """
    for token in ("STRONG", "MODERATE", "WEAK"):
        parsed = parse_brief_directive(
            "<brief_directive>\n"
            "regime: CONTINUATION_UP\n"
            "bias: LONG\n"
            f"conviction: {token}\n"
            "primary_p: 0.65\n"
            "</brief_directive>"
        )
        assert parsed is not None and not parsed.malformed
        assert parsed.conviction == token
        assert parsed.conviction in EmissionParams().conv_mult, (
            f"{token} is emitted by production but missing from conv_mult — "
            "E3 would silently fall back to the 0.5 default"
        )

    # STRONG must outscore WEAK. This is the assertion the old test could not make:
    # with the mis-keyed dict every branch collapsed to the same 1.0.
    strong = _d(_inp(brief_conviction="STRONG")).components["E3"]
    weak = _d(_inp(brief_conviction="WEAK")).components["E3"]
    assert strong > weak

    # WAIT is intentionally absent from conv_mult. NOT because the pairing is
    # impossible — an LLM-authored directive can emit WAIT with a directional bias
    # (see the comment on EmissionParams.conv_mult) — but because the 0.5 default
    # it falls to equals WEAK's multiplier. Inert by value, not by impossibility.
    assert "WAIT" not in EmissionParams().conv_mult


def test_e3_ambiguous_and_malformed():
    d1 = _d(
        _inp(brief_bias=None, bias_status="INVALIDATED_AMBIGUOUS",
             panel_aligned=None, panel_opposed=None, brief_dimensions_aligned=0)
    )
    assert d1.components["E3"] == -1.0
    d2 = _d(
        _inp(brief_bias=None, brief_malformed=True, bias_status="HOLDS",
             panel_aligned=None, panel_opposed=None, brief_dimensions_aligned=0)
    )
    assert d2.components["E3"] == -1.0


# --------------------------------------------------------------------------- #
# E1 panel-None fallback
# --------------------------------------------------------------------------- #


def test_e1_fallback_uses_signed_brief_dims():
    aligned = _d(
        _inp(sig_type="LONG", brief_bias="LONG", brief_dimensions_aligned=4,
             panel_aligned=None, panel_opposed=None)
    )
    assert aligned.components["E1"] == 4.0
    opposed = _d(
        _inp(sig_type="LONG", brief_bias="SHORT", brief_dimensions_aligned=4,
             panel_aligned=None, panel_opposed=None)
    )
    assert opposed.components["E1"] == -4.0
    none_bias = _d(
        _inp(sig_type="LONG", brief_bias=None, brief_dimensions_aligned=4,
             panel_aligned=None, panel_opposed=None)
    )
    assert none_bias.components["E1"] == 0.0


def test_e1_fallback_clamp_floors_aligned_at_zero():
    # brief opposite -> E1 negative -> aligned floored at 0 -> clamp caps LOW.
    d = _d(
        _inp(sig_type="LONG", brief_bias="SHORT", brief_dimensions_aligned=4,
             brief_conviction="STRONG", declared_confidence="HIGH",
             confidence_explicit=True, panel_aligned=None, panel_opposed=None)
    )
    assert d.final_tier == "LOW"


# --------------------------------------------------------------------------- #
# E4 declared confidence
# --------------------------------------------------------------------------- #


def test_e4_declared_confidence_scale():
    assert _d(_inp(declared_confidence="HIGH", confidence_explicit=True)).components["E4"] == 1.0
    assert _d(_inp(declared_confidence="MEDIUM", confidence_explicit=True)).components["E4"] == 0.5
    assert _d(_inp(declared_confidence="LOW", confidence_explicit=True)).components["E4"] == 0.25
    assert _d(_inp(declared_confidence="HIGH", confidence_explicit=False)).components["E4"] == 0.0


# --------------------------------------------------------------------------- #
# P1 corroboration multiplier at opposed 0 / 1 / 2
# --------------------------------------------------------------------------- #


def test_p1_multiplier_by_opposed_dims():
    veto = "opposite case is stronger"
    p1_0 = _d(_inp(veto_reason=veto, panel_aligned=3, panel_opposed=0)).components["P1"]
    p1_1 = _d(_inp(veto_reason=veto, panel_aligned=3, panel_opposed=1)).components["P1"]
    p1_2 = _d(_inp(veto_reason=veto, panel_aligned=3, panel_opposed=2)).components["P1"]
    assert p1_0 == pytest.approx(-1.5 * 0.33)
    assert p1_1 == pytest.approx(-1.5)
    assert p1_2 == pytest.approx(-3.0)


def test_p1_panel_none_uses_unit_multiplier():
    d = _d(_inp(veto_reason="opposite case is stronger", panel_aligned=None, panel_opposed=None))
    assert d.components["P1"] == pytest.approx(-1.5)


def test_p1_not_fired_is_zero():
    assert _d(_inp(veto_reason=None)).components["P1"] == 0.0


# --------------------------------------------------------------------------- #
# P2 risk/reward bands
# --------------------------------------------------------------------------- #


def test_p2_bands():
    assert _d(_inp(sig_type="LONG", entry=100.0, stop=95.0, targets=[110.0])).components["P2"] == 0.0
    # 0.6 <= R < 1.0 -> -0.5  (R = 4/5 = 0.8)
    assert _d(_inp(sig_type="LONG", entry=100.0, stop=95.0, targets=[104.0])).components["P2"] == -0.5
    # R < 0.6 -> -1.5  (R = 2/5 = 0.4)
    assert _d(_inp(sig_type="LONG", entry=100.0, stop=95.0, targets=[102.0])).components["P2"] == -1.5


def test_p2_skipped_on_zero_denominator():
    # abs(entry-stop) < tick -> SKIP -> 0.0 (H4 also flags the geometry).
    d = _d(_inp(sig_type="LONG", entry=100.0, stop=100.0, targets=[110.0], tick_size=0.25))
    assert d.components["P2"] == 0.0


# --------------------------------------------------------------------------- #
# Clamp caps (§1.4) — synthetic nets to exercise the clamp table verbatim
# --------------------------------------------------------------------------- #


def test_clamp_net_high_aligned_one_capped_low():
    # panel_opposed set so E1 lifts net to 8.0 while aligned (=panel_aligned) is 1.
    d = _d(_inp(brief_bias=None, confidence_explicit=False, panel_aligned=1, panel_opposed=-7))
    assert d.net == pytest.approx(8.0)
    assert d.final_tier == "LOW"


def test_clamp_net_high_aligned_three_capped_medium():
    # Same net 8.0 as the aligned-1 case above (§A.2 mandates the identical net,
    # clamped MEDIUM here vs LOW there): panel_opposed=-5 lifts E1 to 3-(-5)=8.
    d = _d(_inp(brief_bias=None, confidence_explicit=False, panel_aligned=3, panel_opposed=-5))
    assert d.net == pytest.approx(8.0)
    assert d.final_tier == "MEDIUM"


def test_clamp_aligned_four_uncapped():
    d = _d(_inp(brief_bias=None, confidence_explicit=False, panel_aligned=4, panel_opposed=-3))
    assert d.net == pytest.approx(7.0)
    assert d.final_tier == "HIGH"


def test_clamp_medium_net_aligned_one_capped_low():
    # realistic: net 4.0 (tier MEDIUM), aligned 1 -> capped LOW.
    d = _d(
        _inp(panel_aligned=1, panel_opposed=0, brief_bias="LONG", brief_conviction="STRONG",
             declared_confidence="HIGH", confidence_explicit=True)
    )
    assert d.net == pytest.approx(4.0)
    assert d.final_tier == "LOW"


# --------------------------------------------------------------------------- #
# Totality: no NaN for None-heavy inputs; reserved rows present at 0.0
# --------------------------------------------------------------------------- #


def test_all_none_inputs_no_nan_no_raise():
    d = _d(
        EmissionInputs(
            sig_type="LONG",
            entry=None,
            stop=None,
            targets=[],
            declared_confidence="",
            confidence_explicit=False,
            live_price=None,
            tick_size=0.25,
            entry_distance_pts=9999.0,
            brief_bias=None,
            brief_conviction=None,
            brief_dimensions_aligned=None,
            brief_malformed=False,
            alt_biases=[],
            flipped_to_bias=None,
            bias_status="HOLDS",
            veto_reason=None,
            panel_aligned=None,
            panel_opposed=None,
        )
    )
    assert not math.isnan(d.net)
    assert all(not math.isnan(v) for v in d.components.values())
    assert d.net == 0.0
    assert d.emit is False
    assert d.primary_reason == "H1_PLAN_INCOMPLETE"


def test_reserved_rows_present_at_zero():
    d = _d(_STRONG)
    assert d.components["TRANSITION_ALIGN"] == 0.0
    assert d.components["FRESH_FLOW"] == 0.0
    assert d.components["UOA_CONFIRM"] == 0.0


def test_to_json_plain_serializable():
    import json

    d = _d(_STRONG)
    payload = d.to_json()
    # round-trips through json without custom encoders
    assert json.loads(json.dumps(payload))["final_tier"] == "HIGH"
    assert set(payload) == {
        "emit", "final_tier", "net", "gates", "components", "primary_reason", "mode",
    }


def test_to_json_carries_the_inputs_snapshot_when_one_is_set():
    # Item 2. The emission DECISION was already persisted and its INPUTS were
    # not, so no stored row can say which panel or brief produced it.
    snapshot = {"panel_aligned": 2, "brief_bias": "LONG", "brief_conviction": "WAIT"}
    payload = replace(_d(_STRONG), inputs=snapshot).to_json()
    assert payload["inputs"] == snapshot
    assert payload["final_tier"] == "HIGH"


def test_to_json_omits_the_inputs_key_when_there_is_no_snapshot():
    # Present-only, like the construction block: the legacy payload stays
    # byte-identical for every row written before the snapshot existed.
    assert "inputs" not in _d(_STRONG).to_json()


# --------------------------------------------------------------------------- #
# Plan 2 §1.5 — TRANSITION_ALIGN (the reserved row goes live)
# --------------------------------------------------------------------------- #


def test_transition_align_matching_direction_adds_one():
    base = _d(_inp())
    armed = _d(_inp(aligned_onset_direction="LONG"))
    assert armed.components["TRANSITION_ALIGN"] == 1.0
    assert armed.net == base.net + 1.0


def test_transition_align_opposite_direction_subtracts_one():
    base = _d(_inp())
    opposed = _d(_inp(aligned_onset_direction="SHORT"))
    assert opposed.components["TRANSITION_ALIGN"] == -1.0
    assert opposed.net == base.net - 1.0


def test_transition_align_none_is_zero():
    d = _d(_inp(aligned_onset_direction=None))
    assert d.components["TRANSITION_ALIGN"] == 0.0


def test_transition_align_aligned_reversal_arms_short_signal():
    # An ALIGNED REVERSAL arming SHORT (new label *_DOWN) feeds the same field;
    # a SHORT signal gets the +1.0.
    from dataclasses import replace as _replace

    short_inp = _replace(
        _inp(sig_type="SHORT", brief_bias="SHORT"),
        aligned_onset_direction="SHORT",
    )
    d = _d(short_inp)
    assert d.components["TRANSITION_ALIGN"] == 1.0


def test_transition_align_crosses_the_floor():
    # _MARGINAL nets exactly 1.0; with declared HIGH (E4 0.5 -> 1.0) it nets 1.5,
    # which is still < the 2.5 floor -> SCORE_BELOW_FLOOR. A matching ALIGNED
    # transition (+1.0) lifts it EXACTLY to the floor and the signal emits — the
    # ±1.0 is behavior-bearing, not cosmetic. The base was retuned from _MARGINAL
    # to _MARGINAL+HIGH when the floor moved 2.0 -> 2.5 with S42, so the test still
    # straddles the floor rather than sitting a half-point under it.
    from dataclasses import replace as _replace

    _BASE = _replace(_MARGINAL, declared_confidence="HIGH")
    blocked = _d(_BASE)
    assert blocked.emit is False
    assert blocked.primary_reason == "SCORE_BELOW_FLOOR"

    armed = _d(_replace(_BASE, aligned_onset_direction="SHORT"))
    assert armed.net == blocked.net + 1.0
    assert armed.emit is True

    opposed = _d(_replace(_BASE, aligned_onset_direction="LONG"))
    assert opposed.net == blocked.net - 1.0
    assert opposed.emit is False


# --------------------------------------------------------------------------- #
# Drift pin — emission thresholds are duplicated, uncoupled, in the frontend
# --------------------------------------------------------------------------- #


def test_emission_thresholds_pinned_to_frontend_decision_ts():
    """DRIFT PIN: floor / tier bands are the sheet-locked EmissionParams defaults AND are
    HARDCODED, uncoupled, in the frontend at ``frontend/src/features/intel/decision.ts``
    (EMISSION_FLOOR / EMISSION_TIER_MEDIUM / EMISSION_TIER_HIGH). ``EmissionDecision.to_json``
    does NOT serialize them, so the card's net-vs-floor scale reads them from there. If a
    retune ever changes these defaults, THIS test fails and names the coupled frontend
    constant that must move in lockstep."""
    p = EmissionParams()
    assert p.floor == 2.5
    assert p.tier_medium == 4.0
    assert p.tier_high == 6.5
# Plan 4 §1.2/§1.3/§1.8/§1.9 — construction gates (H5–H11) + penalties (P3/P4)
# --------------------------------------------------------------------------- #


def test_legacy_construction_rows_are_inert():
    """No construction wired (default legacy): H5–H11 SKIPPED_DISABLED, P3/P4=0,
    no counterfactual/nested keys, behavioral net/tier/emit exactly as base."""
    d = _d(_STRONG)  # construction_mode defaults to "legacy", construction None
    assert all(d.gates[g] == "SKIPPED_DISABLED" for g in _CONSTRUCTION_GATE_IDS)
    assert d.components["P3"] == 0.0
    assert d.components["P4"] == 0.0
    assert d.counterfactual_net is None
    assert d.construction is None
    payload = d.to_json()
    assert set(payload) == {
        "emit", "final_tier", "net", "gates", "components", "primary_reason", "mode",
    }


def test_shadow_records_true_gate_failure_without_changing_behavior():
    """Shadow: an H5 recipe failure serializes a true FAIL row and a would-block
    counterfactual, but behavioral net/tier/emit stay on the base decision."""
    d = _d(_inp(construction_mode="shadow", construction=_assessment(recipe_status="H5_NO_RECIPE", p3=None)))
    # behavioral is the strong-pass base decision, untouched by construction
    assert d.emit is True
    assert d.net == pytest.approx(8.0)
    assert d.final_tier == "HIGH"
    assert d.primary_reason is None
    # the construction row is TRUE and the counterfactual would block
    assert d.gates["H5"] == "FAIL"
    assert d.construction_would_block is True
    assert d.construction_primary_reason == "H5_NO_RECIPE"
    # counterfactual keys present + nested telemetry rides the JSON
    payload = d.to_json()
    assert {
        "construction", "counterfactual_net", "counterfactual_tier",
        "construction_would_block", "construction_primary_reason",
    } <= set(payload)
    assert payload["construction"]["selected_recipe_id"] == "S3_TRAP_REVERSAL"


def test_shadow_penalties_never_enter_behavioral_net():
    """Shadow: P3/P4 (penalty-only) are recorded and lower the counterfactual net,
    but the behavioral net is the base net (construction excluded)."""
    d = _d(_inp(construction_mode="shadow", construction=_assessment(p3=-1.0, p4=-1.0)))
    assert d.net == pytest.approx(8.0)                 # base, unchanged
    assert d.counterfactual_net == pytest.approx(6.0)  # base + (-1.0) + (-1.0)
    assert d.counterfactual_net < d.net
    assert d.components["P3"] == -1.0
    assert d.components["P4"] == -1.0


def test_enforce_folds_penalties_into_behavioral_net():
    """Enforce: P3/P4 join the ONE net; penalties only ever LOWER it."""
    clean = _d(_inp(construction_mode="enforce", construction=_assessment(p3=0.0, p4=0.0)))
    assert clean.net == pytest.approx(8.0)  # zero penalties -> unchanged
    penalized = _d(_inp(construction_mode="enforce", construction=_assessment(p3=-1.0, p4=-0.5)))
    assert penalized.net == pytest.approx(6.5)  # 8.0 - 1.0 - 0.5
    assert penalized.net < clean.net           # cannot increase the net
    assert penalized.counterfactual_net == penalized.net  # enforce: cf == behavioral


def test_none_p3_is_absent_from_counterfactual_net():
    """§1.9: a NOT_ASSESSABLE (None) P3 contributes NOTHING to the net (not 0.0,
    not -1.0) and serializes to null; only P4 moves the counterfactual."""
    d = _d(_inp(construction_mode="enforce", construction=_assessment(p3=None, p4=-0.5)))
    assert d.net == pytest.approx(7.5)  # 8.0 + (P3 absent) + (-0.5)
    assert d.to_json()["components"]["P3"] is None


def test_counterfactual_blocks_on_score_with_every_gate_passing():
    """Shadow: the penalties alone can make the counterfactual block, with no FAIL row.

    This is the case the counterfactual exists to record and the one hardest to read off
    the gate table, because the table is all PASS. A marginal signal emits on its
    behavioral net (4.0, above the 2.5 floor) while the same signal scored with P3/P4
    folded in lands at 2.0 and would not have. The reason is `SCORE_BELOW_FLOOR` rather
    than a gate code, so nothing in `gates` says why it would have been blocked.

    Branch coverage on 2026-08-20 had this arm dark: every counterfactual block in the
    suite came from a gate failure short-circuiting before the floor check.
    """
    d = _d(
        _inp(
            construction_mode="shadow",
            construction=_assessment(p3=-1.0, p4=-1.0),
            brief_conviction="MEDIUM",
            brief_dimensions_aligned=3,
            panel_aligned=3,
            panel_opposed=1,
        )
    )
    assert d.emit is True
    assert d.net == pytest.approx(4.0)
    assert all(d.gates[g] != "FAIL" for g in _CONSTRUCTION_GATE_IDS)
    assert d.counterfactual_net == pytest.approx(2.0)
    assert d.counterfactual_net < P.floor <= d.net
    assert d.construction_primary_reason == "SCORE_BELOW_FLOOR"
    assert d.construction_would_block is True


def test_enforce_h5_failure_blocks_through_the_one_decision():
    """Enforce: an H5 recipe failure is the primary reason (first FAIL in the
    interleaved order) and the signal does not emit."""
    d = _d(_inp(construction_mode="enforce", construction=_assessment(recipe_status="H5_RECIPE_DIRECTION")))
    assert d.gates["H5"] == "FAIL"
    assert d.emit is False
    assert d.primary_reason == "H5_RECIPE_DIRECTION"


def test_enforce_h11_too_few_targets_medium_high_tier():
    """H11 is evaluated after the counterfactual tier: a MEDIUM/HIGH plan with
    <3 targets fails H11_TOO_FEW_TARGETS."""
    d = _d(_inp(construction_mode="enforce", construction=_assessment(target_count=2)))
    assert d.counterfactual_tier == "HIGH"  # net 8.0, aligned 5 uncapped
    assert d.gates["H11"] == "FAIL"
    assert d.primary_reason == "H11_TOO_FEW_TARGETS"
    assert d.emit is False


def _low_tier_inp(**over):
    """A net-4.0 / clamp-LOW vector (tier-if-emitted is LOW) for H11 LOW cases."""
    base = {
        "panel_aligned": 1, "panel_opposed": 0, "brief_bias": "LONG", "brief_conviction": "STRONG",
        "declared_confidence": "HIGH", "confidence_explicit": True,
    }
    base.update(over)
    return _inp(**base)


def test_enforce_h11_low_tier_too_few_targets():
    d = _d(_low_tier_inp(construction_mode="enforce", construction=_assessment(target_count=1)))
    assert d.counterfactual_tier == "LOW"
    assert d.gates["H11"] == "FAIL"
    assert d.primary_reason == "H11_TOO_FEW_TARGETS"


def test_enforce_h11_low_stop_too_wide():
    d = _d(
        _low_tier_inp(
            construction_mode="enforce",
            construction=_assessment(target_count=2, low_stop_too_wide=True),
        )
    )
    assert d.counterfactual_tier == "LOW"
    assert d.gates["H11"] == "FAIL"
    assert d.primary_reason == "H11_LOW_STOP_TOO_WIDE"


def test_enforce_h11_story_magnet_omitted_beats_tier_counts():
    d = _d(
        _inp(
            construction_mode="enforce",
            construction=_assessment(story_magnet_status="H11_STORY_MAGNET_OMITTED"),
        )
    )
    assert d.gates["H11"] == "FAIL"
    assert d.primary_reason == "H11_STORY_MAGNET_OMITTED"


def test_h1_fail_skips_construction_gates_no_plan():
    """When H1 fails, H5–H11 record SKIPPED_NO_PLAN (not their true statuses)."""
    d = _d(_inp(entry=None, construction_mode="shadow", construction=_assessment(recipe_status="H5_NO_RECIPE")))
    assert d.gates["H1"] == "FAIL"
    assert all(d.gates[g] == "SKIPPED_NO_PLAN" for g in _CONSTRUCTION_GATE_IDS)
    assert d.primary_reason == "H1_PLAN_INCOMPLETE"


def test_construction_preserves_transition_align():
    """Construction never touches the Plan-2 TRANSITION_ALIGN row."""
    d = _d(
        _inp(
            aligned_onset_direction="LONG",
            construction_mode="shadow",
            construction=_assessment(),
        )
    )
    assert d.components["TRANSITION_ALIGN"] == 1.0
    assert d.net == pytest.approx(9.0)  # base 8.0 + TRANSITION_ALIGN 1.0
    assert d.counterfactual_net == pytest.approx(9.0)  # zero penalties


def test_h4_passes_at_a_binade_edge_where_risk_is_inexact():
    """GC at 4096.4: the 30-tick stop measures 2.9999999999995453, not 3.0.

    Float spacing doubles at each power of two, so a subtraction that
    straddles 4096 loses the last place. The gate must read that as the
    minimum size it is.
    """
    d = _d(
        _inp(
            sig_type="LONG",
            entry=4096.4,
            stop=4093.4,
            targets=[4099.4, 4102.4, 4105.4],
            live_price=4096.4,
            tick_size=0.10,
            min_t1_ticks=30,
        )
    )
    assert d.gates["H4"] == "PASS"


def test_a_minimum_size_plan_from_geometry_clears_the_h4_floor():
    """The two modules must agree at the boundary geometry now lands on."""
    params = locked_construction_params("GC")
    entry = 4096.4

    plan = plan_trade_geometry(
        direction="LONG",
        entry=entry,
        tier="MEDIUM",
        params=params,
        structural_levels=[4096.0],
        atr_points=None,
    )

    assert plan is not None
    assert plan.stop_loss == 4093.4
    d = _d(
        _inp(
            sig_type="LONG",
            entry=entry,
            stop=plan.stop_loss,
            targets=list(plan.targets),
            live_price=entry,
            tick_size=params.tick,
            min_t1_ticks=params.min_t1_ticks,
        )
    )
    assert d.gates["H4"] == "PASS"


def test_h4_still_refuses_a_stop_one_tick_under_the_floor():
    """The tolerance is 1e-6 ticks, so 29 ticks is still under the floor."""
    d = _d(
        _inp(
            sig_type="LONG",
            entry=4462.1,
            stop=4459.2,
            targets=[4465.1, 4468.1, 4471.1],
            live_price=4462.1,
            tick_size=0.10,
            min_t1_ticks=30,
        )
    )
    assert d.gates["H4"] == "FAIL"
    assert d.primary_reason == "H4_RISK_UNDER_MIN_T1"
