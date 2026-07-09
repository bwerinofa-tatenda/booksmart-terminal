from booksmart.ai.output_quality import brief_output_quality_issue, daily_brief_schema_issue


_GOOD_DAILY = """DAILY BRIEF - GCM6 - 2026-06-30 (session close 21:00 UTC)
SESSION_REGIME: BALANCE
RANGE: high 2355.0 / low 2338.5 / close 2348.0 / net +4.0 (+0.17%)
VALUE: POC 2347.0 | VAH 2352.0 | VAL 2342.0 | developing=no
HVNS: 2347.0, 2351.0
LVNS: 2340.0
LEVELS_DEFENDED: 2342.0 - held on two tests
LEVELS_BROKEN: none
FLOW_SUMMARY: CVD neutral; reward verdict DIVERGENT; two-sided control
OPTIONS_GAMMA: positive GEX, call wall 2360, put wall 2325, zero-gamma 2345
WHAT_CHANGED: Prior trend cooled into balance.
CARRY_FORWARD: Neutral bias; watch 2342.0 and 2352.0.
RISKS_NEXT_SESSION: CPI risk; invalidates on acceptance beyond value.

NARRATIVE: Gold settled into balance after buyers defended value. Carry forward the bracket.
"""


def test_brief_output_quality_rejects_placeholder_loop():
    text = "Weekly recap " + " ".join(["XNUM"] * 12)

    assert brief_output_quality_issue(text) == "placeholder_loop:xnum"


def test_brief_output_quality_rejects_repeated_token_run():
    text = "regime balance bias neutral " + " ".join(["emitting"] * 10)

    assert brief_output_quality_issue(text) == "repeated_token:emitting"


def test_brief_output_quality_rejects_empty_market_placeholder():
    text = (
        "Weekly recap: Price repeatedly tested upper boundaries near before "
        "giving way as Point of Control () failed and value rotated lower."
    )

    assert brief_output_quality_issue(text) == "empty_market_placeholder"


def test_brief_output_quality_rejects_high_diversity_word_salad():
    filler = (
        "truth beauty goodness love light life energy consciousness awareness "
        "being presence essence spirit soul mind body heart center source origin "
        "foundation harmony balance alignment integration wholeness completeness "
        "perfection sacred blessed gifted talented brilliant creative innovative "
        "authentic reality promise hope optimism possibility dreams aspirations "
        "visions manifesting universe cosmic divine wisdom joy happiness peace "
        "resilience courage bravery noble honesty devoted dedicated empowered "
        "inspired awakened enlightened unlimited"
    )
    text = (
        "Weekly recap: Gold opened balanced near 4052 support and rejected "
        "4064 resistance before sellers pressed price below value. "
        + " ".join([filler] * 4)
    )

    assert brief_output_quality_issue(text) in {
        "runaway_sentence",
        "generic_word_salad",
    }


def test_brief_output_quality_allows_normal_brief_repetition():
    text = (
        "Primary hypothesis: balance remains bracketed by 4052 support and "
        "4064 resistance. Buyers defended value twice, sellers failed to "
        "extend below VWAP, and options pressure stayed neutral. Watch value "
        "acceptance above 4064 for long continuation or below 4052 for a short."
    )

    assert brief_output_quality_issue(text) is None


def test_daily_brief_schema_allows_valid_brief():
    assert daily_brief_schema_issue(_GOOD_DAILY) is None


def test_daily_brief_schema_rejects_missing_field():
    text = _GOOD_DAILY.replace("FLOW_SUMMARY: CVD neutral; reward verdict DIVERGENT; two-sided control\n", "")

    assert daily_brief_schema_issue(text) == "daily_missing_field:FLOW_SUMMARY"


def test_daily_brief_schema_rejects_empty_field():
    text = _GOOD_DAILY.replace(
        "CARRY_FORWARD: Neutral bias; watch 2342.0 and 2352.0.",
        "CARRY_FORWARD:",
    )

    assert daily_brief_schema_issue(text) == "daily_empty_field:CARRY_FORWARD"


def test_daily_brief_schema_rejects_empty_placeholders():
    text = _GOOD_DAILY.replace("VALUE: POC 2347.0", "VALUE: POC ()")

    assert daily_brief_schema_issue(text) == "empty_market_placeholder"


def test_daily_brief_schema_rejects_between_and_placeholder():
    text = _GOOD_DAILY.replace(
        "CARRY_FORWARD: Neutral bias; watch 2342.0 and 2352.0.",
        "CARRY_FORWARD: Neutral bias between and until levels appear.",
    )

    assert daily_brief_schema_issue(text) == "empty_market_placeholder"


def test_daily_brief_schema_rejects_low_above_high():
    text = _GOOD_DAILY.replace(
        "RANGE: high 2355.0 / low 2338.5 / close 2348.0",
        "RANGE: high 2338.5 / low 2355.0 / close 2348.0",
    )

    assert daily_brief_schema_issue(text) == "daily_invalid_range_order"


def test_daily_brief_schema_rejects_close_outside_range():
    text = _GOOD_DAILY.replace(
        "RANGE: high 2355.0 / low 2338.5 / close 2348.0",
        "RANGE: high 2355.0 / low 2338.5 / close 2362.0",
    )

    assert daily_brief_schema_issue(text) == "daily_close_outside_range"


def test_daily_brief_schema_rejects_invalid_regime():
    text = _GOOD_DAILY.replace("SESSION_REGIME: BALANCE", "SESSION_REGIME: SIDEWAYS")

    assert daily_brief_schema_issue(text) == "daily_invalid_regime"


def test_daily_brief_schema_rejects_non_numeric_range():
    text = _GOOD_DAILY.replace(
        "RANGE: high 2355.0 / low 2338.5 / close 2348.0 / net +4.0 (+0.17%)",
        "RANGE: high abc / low 2338.5 / close 2348.0 / net +4.0 (+0.17%)",
    )

    assert daily_brief_schema_issue(text) == "daily_invalid_range"


def test_daily_brief_schema_rejects_non_numeric_value():
    text = _GOOD_DAILY.replace("VALUE: POC 2347.0", "VALUE: POC around-2347")

    assert daily_brief_schema_issue(text) == "daily_invalid_value"


def test_daily_brief_schema_rejects_missing_developing_token():
    text = _GOOD_DAILY.replace(" | developing=no", "")

    assert daily_brief_schema_issue(text) == "daily_invalid_value"


def test_daily_brief_schema_tolerates_spaced_developing_token():
    # `developing = no` (spaces around '=') is semantically identical to
    # `developing=no` and must NOT fail the schema — guards the regex tolerance.
    text = _GOOD_DAILY.replace("developing=no", "developing = no")

    assert daily_brief_schema_issue(text) is None
