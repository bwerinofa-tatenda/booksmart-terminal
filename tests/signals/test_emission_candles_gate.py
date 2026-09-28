"""H12: a strong closed 15m candle against the side denies the signal."""

from booksmart.signals.construction import ConstructionAssessment
from booksmart.signals.emission import (
    EmissionInputs,
    EmissionParams,
    decide_emission,
    snapshot_inputs,
)

P = EmissionParams()


def _d(inp):
    return decide_emission(inp, P)


def _inp(**over):
    """A plan-complete, all-gates-pass LONG (tests/signals/test_emission_decision.py)."""
    base = {
        "sig_type": "LONG",
        "entry": 100.0,
        "stop": 95.0,
        "targets": [109.0],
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


def _short(**over):
    return _inp(sig_type="SHORT", stop=105.0, targets=[91.0], brief_bias="SHORT", **over)


def _passing_assessment() -> ConstructionAssessment:
    """Every construction gate passes (tests/signals/test_emission_decision.py)."""
    return ConstructionAssessment(
        menu_status="MENU_OK",
        recipe_status="PASS",
        selected_recipe_id="S3_TRAP_REVERSAL",
        selected_direction="LONG",
        selected_anchor=100.0,
        selected_scenario="S3_CONFIRMED",
        selected_story="VALUE_EDGE",
        stop_status="PASS",
        stop_boundary=94.8,
        void_status="NO_VOID",
        stop_hunt_status="PASS",
        target_status="PASS",
        t1_status="PASS",
        story_magnet_status="PASS",
        story_magnet_price=None,
        target_count=3,
        risk_ticks=50.0,
        low_stop_too_wide=False,
        target_matches=(),
        declaration=None,
        declaration_present=False,
        p3=0.0,
        p4=0.0,
    )


def test_a_long_on_a_sellers_in_control_15m_candle_is_denied():
    d = _d(_inp(candles_15m_state="SELLERS_IN_CONTROL"))
    assert d.emit is False
    assert d.gates["H12"] == "FAIL"
    assert d.primary_reason == "H12_CANDLE_OPPOSES"


def test_a_short_on_a_buyers_in_control_15m_candle_is_denied():
    d = _d(_short(candles_15m_state="BUYERS_IN_CONTROL"))
    assert d.emit is False
    assert d.gates["H12"] == "FAIL"
    assert d.primary_reason == "H12_CANDLE_OPPOSES"


def test_a_long_on_a_buyers_in_control_15m_candle_is_not_denied():
    d = _d(_inp(candles_15m_state="BUYERS_IN_CONTROL"))
    assert d.gates["H12"] == "PASS"
    assert d.emit is True


def test_a_short_on_a_sellers_in_control_15m_candle_is_not_denied():
    d = _d(_short(candles_15m_state="SELLERS_IN_CONTROL"))
    assert d.gates["H12"] == "PASS"
    assert d.emit is True


def test_a_missing_15m_state_passes():
    d = _d(_inp(candles_15m_state=None))
    assert d.gates["H12"] == "PASS"
    assert d.emit is True


def test_a_lean_against_the_side_is_not_denied():
    d = _d(_inp(candles_15m_state="SELLERS_LEAN"))
    assert d.gates["H12"] == "PASS"
    assert d.emit is True


def test_h12_outranks_the_score_floor():
    d = _d(_inp(candles_15m_state="SELLERS_IN_CONTROL"))
    assert d.net >= P.floor
    assert d.primary_reason == "H12_CANDLE_OPPOSES"


def test_h12_is_evaluated_without_a_plan():
    d = _d(_inp(entry=None, candles_15m_state="SELLERS_IN_CONTROL"))
    assert d.gates["H1"] == "FAIL"
    assert d.gates["H12"] == "FAIL"


def test_enforced_construction_still_denies_on_h12():
    d = _d(
        _inp(
            construction_mode="enforce",
            construction=_passing_assessment(),
            candles_15m_state="SELLERS_IN_CONTROL",
        )
    )
    assert d.emit is False
    assert d.primary_reason == "H12_CANDLE_OPPOSES"


def test_the_shadow_construction_counterfactual_records_the_h12_denial():
    d = _d(
        _inp(
            construction_mode="shadow",
            construction=_passing_assessment(),
            candles_15m_state="SELLERS_IN_CONTROL",
        )
    )
    assert d.construction_primary_reason == "H12_CANDLE_OPPOSES"
    assert d.construction_would_block is True


def test_the_denied_state_reaches_the_snapshot():
    inputs = _inp(candles_15m_state="SELLERS_IN_CONTROL")
    assert snapshot_inputs(inputs)["candles_15m_state"] == "SELLERS_IN_CONTROL"
