"""Unit tests for the pure emission-decision module (Plan 1/4).

Encodes all four §1.7 worked-example acceptance vectors verbatim, plus each hard
gate in isolation, E3 first-match ordering, clamp caps, the P1 corroboration
multiplier, None-heavy totality (no NaN), and reserved-row presence. Local
helpers only — no conftest changes (house style).
"""

import math

import pytest

from booksmart.signals.emission import (
    EmissionInputs,
    EmissionParams,
    decide_emission,
)

P = EmissionParams()


def _d(inp):
    """Run the decision with the locked default params."""
    return decide_emission(inp, P)


def _inp(**over):
    """A plan-complete, all-gates-pass LONG signal; override fields per test."""
    base = dict(
        sig_type="LONG",
        entry=100.0,
        stop=95.0,
        targets=[109.0],  # R = 9/5 = 1.8
        declared_confidence="HIGH",
        confidence_explicit=True,
        live_price=100.0,
        tick_size=0.25,
        entry_distance_pts=10.0,
        brief_bias="LONG",
        brief_conviction="HIGH",
        brief_dimensions_aligned=5,
        brief_malformed=False,
        alt_biases=[],
        flipped_to_bias=None,
        bias_status="HOLDS",
        veto_reason=None,
        panel_aligned=5,
        panel_opposed=0,
    )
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
    brief_conviction="MEDIUM",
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
    brief_conviction="MEDIUM",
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
    brief_conviction="HIGH",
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
    assert all(v == "PASS" for v in d.gates.values())
    assert d.components["E1"] == 5.0
    assert d.components["E3"] == 2.0
    assert d.components["E4"] == 1.0
    assert d.net == pytest.approx(8.0)
    assert d.emit is True
    assert d.final_tier == "HIGH"  # clamp uncapped (aligned 5)
    assert d.primary_reason is None


def test_marginal_below_floor_blocks():
    d = _d(_MARGINAL)
    assert all(v == "PASS" for v in d.gates.values())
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


def test_h4_ties_allowed_monotone():
    # equal adjacent targets (front-run clamp) are allowed.
    d = _d(_inp(sig_type="LONG", entry=100.0, stop=95.0, targets=[110.0, 110.0, 112.0]))
    assert d.gates["H4"] == "PASS"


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
    assert _d(_inp(brief_conviction="HIGH")).components["E3"] == 2.0
    assert _d(_inp(brief_conviction="MEDIUM")).components["E3"] == 1.5
    assert _d(_inp(brief_conviction="LOW")).components["E3"] == 1.0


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
             brief_conviction="HIGH", declared_confidence="HIGH",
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
    # R >= 1.0 -> 0.0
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
        _inp(panel_aligned=1, panel_opposed=0, brief_bias="LONG", brief_conviction="HIGH",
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
    # _MARGINAL nets exactly 1.0 (< 2.0 floor -> SCORE_BELOW_FLOOR). A matching
    # ALIGNED transition (+1.0) lifts it to the floor and the signal emits —
    # the ±1.0 is behavior-bearing, not cosmetic.
    from dataclasses import replace as _replace

    blocked = _d(_MARGINAL)
    assert blocked.emit is False
    assert blocked.primary_reason == "SCORE_BELOW_FLOOR"

    armed = _d(_replace(_MARGINAL, aligned_onset_direction="SHORT"))
    assert armed.net == blocked.net + 1.0
    assert armed.emit is True

    opposed = _d(_replace(_MARGINAL, aligned_onset_direction="LONG"))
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
    assert p.floor == 2.0
    assert p.tier_medium == 4.0
    assert p.tier_high == 6.5
