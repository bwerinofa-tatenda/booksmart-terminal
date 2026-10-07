import json

from booksmart.outlook.validate import validate

FACTS = """FACTS for ES (ESZ6) as of 2026-09-28 15:30 New York time
S1 [lean NONE] Price 7751.00 (close of the minute bar that opened at 15:29). T3 = 7.5 points.
C1 [lean DOWN] Last closed 15m candle 15:00-15:15: SELLERS_IN_CONTROL, FLOW_WITH. Delta -1352 of 32822 contracts (-4.1%).
C2 [lean UP] Last closed 30m candle 14:30-15:00: BUYERS_DEFENDED_LOW, FLOW_FLAT. Close 7760.75.
B3 [lean NONE] Resting zone above price 7750.00-7754.00 (mid 7752.00; +4.00 points, +0.53 T3): 1828 contracts.
L2 [lean NONE] Prior trading day: low 7748.50 (-2.50 points, -0.33 T3)."""
LEANS = {"S1": "NONE", "C1": "DOWN", "C2": "UP", "B3": "NONE", "L2": "NONE"}


def ans(**over):
    base = {
        "permission": "SHORT",
        "confidence": "LOW",
        "summary": "Sellers took the 15:00-15:15 candle with delta -1352, and 1828 contracts rest just above at 7752.00.",
        "reasons": [
            {
                "stance": "FOR",
                "text": "The last 15m candle is sellers in control.",
                "facts": ["C1"],
            },
            {
                "stance": "AGAINST",
                "text": "The last 30m candle defended its low and closed at 7760.75.",
                "facts": ["C2"],
            },
        ],
        "would_change": [{"text": "A move back above the 7750.00-7754.00 zone.", "facts": ["B3"]}],
    }
    base.update(over)
    return json.dumps(base)


def ok(raw):
    return validate(raw, FACTS, LEANS)


def test_valid_answer_passes_and_tolerates_a_fence_and_trailing_zeros():
    a, e = ok("```json\n" + ans(summary="Price is at 7751 near the prior low 7748.5.") + "\n```")
    assert e == [] and a["permission"] == "SHORT"


def test_invented_number_is_rejected():
    _, e = ok(ans(summary="Price is 2.75 points above the prior low."))
    assert any("2.75" in x for x in e)


def test_computed_difference_is_rejected_but_copied_one_passes():
    _, bad = ok(ans(summary="Resistance is 1 point above price."))
    _, good = ok(ans(summary="Resistance sits 4.00 points above price."))
    assert bad and good == []


def test_invented_clock_time_is_rejected():
    _, e = ok(ans(summary="Sellers have held since 14:45."))
    assert any("14:45" in x for x in e)


def test_unknown_fact_id_is_rejected():
    r = [
        {"stance": "FOR", "text": "Flow agrees.", "facts": ["F9"]},
        {"stance": "AGAINST", "text": "The 30m defended.", "facts": ["C2"]},
    ]
    _, e = ok(ans(reasons=r))
    assert any("F9" in x for x in e)


def test_for_reason_citing_only_opposite_lean_is_rejected():
    r = [
        {"stance": "FOR", "text": "Buyers defended the low.", "facts": ["C2"]},
        {"stance": "AGAINST", "text": "Sellers took the 15m.", "facts": ["C1"]},
    ]
    _, e = ok(ans(reasons=r))
    assert any("cites no fact leaning DOWN" in x for x in e)


def test_hiding_the_opposing_fact_is_rejected():
    r = [
        {"stance": "FOR", "text": "Sellers took the 15m.", "facts": ["C1"]},
        {"stance": "FOR", "text": "Resistance overhead.", "facts": ["C1", "B3"]},
    ]
    _, e = ok(ans(reasons=r))
    assert any("no AGAINST reason" in x for x in e)


def test_trade_instructions_are_rejected():
    _, e = ok(ans(summary="Sell at the zone with a stop loss above it."))
    assert any("trade instructions" in x for x in e)


def test_bad_enum_and_non_json():
    _, e = ok(ans(permission="BUY"))
    assert any("permission" in x for x in e)
    _, e = ok("I think the bias is short.")
    assert e and "JSON" in e[0]


def test_none_permission_skips_lean_checks():
    r = [
        {"stance": "FOR", "text": "The 15m and 30m disagree.", "facts": ["C1", "C2"]},
        {"stance": "AGAINST", "text": "Sellers took the 15m.", "facts": ["C1"]},
    ]
    _, e = ok(ans(permission="NONE", reasons=r))
    assert e == []


RELEASE = "\nE1 [lean NONE] High-impact USD release at 16:00 New York time: FOMC Statement."
LEVEL = [{"text": "A loss of the prior low 7748.50.", "facts": ["L2"]}]
LEVEL_AND_RELEASE = [*LEVEL, {"text": "The release at 16:00.", "facts": ["E1"]}]


def horizon(raw, **checks):
    return validate(raw, FACTS + RELEASE, {**LEANS, "E1": "NONE"}, **checks)


def test_would_change_must_cite_a_fact_of_the_named_family():
    _, missing = horizon(ans(), change_family="L")
    _, cited = horizon(ans(would_change=LEVEL), change_family="L")
    assert any("would_change must cite at least one L fact" in x for x in missing), missing
    assert cited == []


def test_the_family_check_is_skipped_when_the_sheet_has_no_such_fact():
    leans = {key: lean for key, lean in LEANS.items() if key != "L2"}
    _, e = validate(ans(), FACTS, leans, change_family="L")
    assert e == [], "a sheet with no L fact can't be cited, so the answer isn't refused for it"


def test_high_confidence_is_refused_while_a_release_is_ahead():
    _, e = horizon(ans(confidence="HIGH", would_change=LEVEL_AND_RELEASE), ahead=("E1",))
    assert any("confidence can't be HIGH" in x and "E1" in x for x in e), e
    _, medium = horizon(ans(confidence="MEDIUM", would_change=LEVEL_AND_RELEASE), ahead=("E1",))
    assert medium == []


def test_would_change_must_cite_a_release_that_is_ahead():
    _, e = horizon(ans(would_change=LEVEL), ahead=("E1",))
    assert any("would_change must cite a release that is still ahead (E1)" in x for x in e), e
    _, cited = horizon(ans(would_change=LEVEL_AND_RELEASE), ahead=("E1",))
    assert cited == []


def test_the_two_checks_are_off_unless_the_sheet_asks_for_them():
    _, e = horizon(ans(confidence="HIGH"))
    assert e == [], "a candle frame's answer is judged as before"
