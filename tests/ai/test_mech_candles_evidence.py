"""The [CANDLES] line in the mech digest: where it sits, when it shows, what it says."""

import pytest

from booksmart.ai.mech_dimensions import classify_candles
from booksmart.ai.mech_directive import _EVIDENCE_LABEL, _EVIDENCE_ORDER, _build_digest
from booksmart.ai.specialists.contract import DEFER_STATE, STATE_ENUMS, Finding


def _mkf(key, state, *, bias="NEUTRAL", degraded=False):
    return Finding(
        specialist_key=key,
        bias=bias,
        state=state,
        trajectory="STABLE",
        confidence=0.7,
        one_line="x",
        report=None,
        primary_level=None,
        primary_level_role=None,
        degraded=degraded,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class=None,
        raw="",
    )


def _digest(findings, fired=()):
    return _build_digest(
        regime="BALANCE",
        conviction="MODERATE",
        primary_p=0.40,
        invalidation="none",
        price_trend=None,
        alt1_bias="LONG",
        alt1_p=0.30,
        alt1_activation="none",
        alt2_bias="SHORT",
        alt2_p=0.30,
        alt2_activation="none",
        findings=findings,
        fired=list(fired),
        vah=None,
        val=None,
        poc=None,
        call_wall=None,
        put_wall=None,
        calendar_next=None,
        calendar_facts=None,
    )


def _evidence_lines(text):
    section = next(s for s in text.split("\n\n") if s.startswith("## KEY EVIDENCE"))
    return section.splitlines()[1:]


def _candles(relation="BUYERS_HOLD_BOTH"):
    payload = {
        "as_of_epoch": 1_789_950_600,
        "relation": relation,
        "timeframes": {},
        "sessions": {},
    }
    return classify_candles({"candles": payload}, None, None)


def test_the_candles_line_follows_the_dimension_lines_and_precedes_conflicts():
    findings = {"candles": _candles(), "svi": _mkf("svi", "NEUTRAL")}
    lines = _evidence_lines(_digest(findings, fired=[("R1", "note")]))

    tags = [line.split("]")[0] for line in lines]
    expected = [f"- [{_EVIDENCE_LABEL['svi']}", "- [CANDLES", "- [CONFLICT R1"]
    assert tags == expected, f"expected the order {expected}, got {tags}"


def test_a_degraded_candles_finding_renders_no_line():
    degraded = _candles(relation="")
    assert degraded.degraded is True, "the premise: an empty relation defers"

    text = _digest({"candles": degraded})

    assert "[CANDLES]" not in text, "a degraded candles finding reached KEY EVIDENCE"


def test_no_candles_finding_renders_no_line():
    text = _digest({"svi": _mkf("svi", "NEUTRAL")})

    assert "[CANDLES]" not in text, "a [CANDLES] line rendered with no candles finding"


@pytest.mark.parametrize("relation", sorted(STATE_ENUMS["candles"]))
def test_the_evidence_line_is_the_findings_own_sentence(relation):
    finding = _candles(relation)
    lines = _evidence_lines(_digest({"candles": finding}))

    assert lines == [f"- [CANDLES] {finding.one_line}"], (
        f"{relation}: the digest line and the finding's one_line differ: {lines}"
    )


def test_the_candles_line_does_not_take_one_of_the_five_dimension_slots():
    findings = {key: _mkf(key, DEFER_STATE[key]) for key in _EVIDENCE_ORDER}
    findings["candles"] = _candles()
    lines = _evidence_lines(_digest(findings))

    assert len(lines) == 6, f"expected five dimension lines plus candles, got {len(lines)}"
    assert lines[-1].startswith("- [CANDLES]"), f"the last line is {lines[-1]!r}"
