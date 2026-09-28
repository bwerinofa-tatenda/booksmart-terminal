"""The candles classifier: relation in, Finding out, bias from the 30m lean."""

from datetime import datetime, timezone

import pytest

from booksmart.ai.mech_dimensions import classify_candles, classify_panel_findings
from booksmart.ai.specialists.contract import DEFER_STATE, STATE_ENUMS

_AS_OF = 1_789_950_600
_NOW = datetime.fromtimestamp(_AS_OF + 600, tz=timezone.utc)
_STALE_NOW = datetime.fromtimestamp(_AS_OF + 7201, tz=timezone.utc)
_EDGE_NOW = datetime.fromtimestamp(_AS_OF + 7200, tz=timezone.utc)

_RELATIONS = (
    "BUYERS_HOLD_BOTH",
    "SELLERS_HOLD_BOTH",
    "CORRECTION_AGAINST_BUYERS",
    "CORRECTION_AGAINST_SELLERS",
    "PAUSE_UNDER_BUYERS",
    "PAUSE_UNDER_SELLERS",
    "BUYERS_STEPPING_IN",
    "SELLERS_STEPPING_IN",
    "NO_CONTROL",
)


def _payload(relation="BUYERS_HOLD_BOTH", state_30m=None, as_of=_AS_OF):
    timeframes = {}
    if state_30m is not None:
        timeframes["30m"] = {"state": state_30m, "flow": "FLOW_WITH"}
    return {
        "as_of_epoch": as_of,
        "relation": relation,
        "timeframes": timeframes,
        "sessions": {},
    }


def _classify(payload, now=_NOW):
    return classify_candles({"candles": payload}, None, now)


@pytest.mark.parametrize("ctx", [{}, {"candles": {}}, {"candles": None}])
def test_no_payload_returns_none(ctx):
    assert classify_candles(ctx, None, _NOW) is None, f"expected None for ctx {ctx!r}"


def test_the_contract_enum_is_the_nine_relations():
    assert STATE_ENUMS["candles"] == frozenset(_RELATIONS)
    assert DEFER_STATE["candles"] == "NO_CONTROL"


@pytest.mark.parametrize("relation", _RELATIONS)
def test_state_is_the_payload_relation(relation):
    finding = _classify(_payload(relation))

    assert finding is not None, f"no finding for relation {relation}"
    assert finding.specialist_key == "candles"
    assert finding.state == relation, f"expected state {relation}, got {finding.state}"
    assert finding.bias == "NEUTRAL", f"no 30m candle means NEUTRAL, got {finding.bias}"
    assert finding.degraded is False, f"{relation} came back degraded"
    assert finding.one_line, f"{relation} rendered an empty one_line"


def test_each_relation_has_its_own_sentence():
    lines = {_classify(_payload(relation)).one_line for relation in _RELATIONS}

    assert len(lines) == len(_RELATIONS), f"expected 9 distinct sentences, got {len(lines)}"


@pytest.mark.parametrize("relation", ["", "SIDEWAYS", None])
def test_an_unreadable_relation_defers_as_incomplete(relation):
    finding = _classify(_payload(relation))

    assert finding.degraded is True, f"relation {relation!r} was not deferred"
    assert finding.failure_class == "candles_incomplete", (
        f"relation {relation!r}: expected candles_incomplete, got {finding.failure_class}"
    )
    assert finding.state == DEFER_STATE["candles"]
    assert finding.bias == "NEUTRAL"


def test_a_read_older_than_two_hours_defers_as_stale():
    finding = _classify(_payload(), _STALE_NOW)

    assert finding.degraded is True, "a read 7201 s old was still used"
    assert finding.failure_class == "candles_stale", (
        f"expected candles_stale, got {finding.failure_class}"
    )


def test_a_read_exactly_two_hours_old_is_still_used():
    finding = _classify(_payload(), _EDGE_NOW)

    assert finding.degraded is False, "a read exactly 7200 s old was deferred"
    assert finding.state == "BUYERS_HOLD_BOTH"


def test_no_clock_skips_the_staleness_check():
    finding = _classify(_payload(as_of=0), None)

    assert finding.degraded is False, "now=None must skip the staleness check"
    assert finding.state == "BUYERS_HOLD_BOTH"


def test_stale_outranks_incomplete():
    finding = _classify(_payload(relation=""), _STALE_NOW)

    assert finding.failure_class == "candles_stale", (
        f"a stale and incomplete read must say stale, got {finding.failure_class}"
    )


@pytest.mark.parametrize(
    ("state_30m", "expected"),
    [
        ("BUYERS_IN_CONTROL", "LONG"),
        ("BUYERS_LEAN", "LONG"),
        ("BUYERS_DEFENDED_LOW", "LONG"),
        ("SELLERS_IN_CONTROL", "SHORT"),
        ("SELLERS_LEAN", "SHORT"),
        ("SELLERS_DEFENDED_HIGH", "SHORT"),
        ("BUYERS_PUSHED_BACK", "NEUTRAL"),
        ("SELLERS_PUSHED_BACK", "NEUTRAL"),
        ("NO_CONTROL", "NEUTRAL"),
    ],
)
def test_the_bias_is_the_latest_closed_30m_lean(state_30m, expected):
    finding = _classify(_payload(state_30m=state_30m))

    assert finding.bias == expected, f"{state_30m} gave bias {finding.bias}"
    assert finding.state == "BUYERS_HOLD_BOTH", "the 30m lean must not change the state"


def test_the_bias_ignores_the_relation():
    finding = _classify(_payload("SELLERS_HOLD_BOTH", state_30m="BUYERS_IN_CONTROL"))

    assert finding.bias == "LONG", (
        f"the vote follows the 30m candle, not the 4h relation; got {finding.bias}"
    )


def test_a_missing_30m_cell_leaves_the_bias_neutral():
    finding = _classify(_payload())

    assert finding.bias == "NEUTRAL", f"no 30m cell gave bias {finding.bias}"


def test_the_panel_fills_a_no_input_defer_for_candles():
    finding = classify_panel_findings({}, None, _NOW)["candles"]

    assert finding.degraded is True
    assert finding.failure_class == "no_own_input", (
        f"expected no_own_input, got {finding.failure_class}"
    )


def test_the_panel_carries_a_live_candles_finding():
    ctx = {"candles": _payload("NO_CONTROL")}
    finding = classify_panel_findings(ctx, None, _NOW)["candles"]

    assert finding.degraded is False, "a complete payload came back degraded"
    assert finding.state == "NO_CONTROL"


@pytest.mark.parametrize(
    ("payload", "now", "failure_class"),
    [
        (_payload(), _STALE_NOW, "candles_stale"),
        (_payload(relation=""), _NOW, "candles_incomplete"),
    ],
)
def test_each_candles_defer_states_its_own_reason(payload, now, failure_class):
    finding = _classify(payload, now)

    assert finding.failure_class == failure_class
    assert failure_class not in finding.one_line, (
        f"{failure_class} fell back to the generic sentence: {finding.one_line!r}"
    )


def test_a_timeframes_value_that_is_not_a_mapping_leaves_the_bias_neutral():
    finding = _classify({**_payload(), "timeframes": ["30m"]})

    assert finding.bias == "NEUTRAL", f"a malformed timeframes gave bias {finding.bias}"
