"""Phase 0.4 — the shared contract parser + typed ``Finding`` model.

Asserts ``parse_finding`` round-trips a well-formed sample per key (incl. the new
``PRIMARY_LEVEL`` / ``PRIMARY_LEVEL_ROLE`` fields), empty/whitespace → None,
out-of-enum STATE → degenerate (None), and the promoted ``parse_specialist``
keeps its legacy dict shape for the eval harness.
"""

from __future__ import annotations

import pytest

from booksmart.ai.specialists import (
    SPECIALISTS,
    STATE_ENUMS,
    Finding,
    parse_finding,
    parse_specialist,
)

# A legal (bias, state, trajectory) sample per key, drawn from each key's enum.
_SAMPLE: dict[str, tuple[str, str, str]] = {
    "svi": ("LONG", "TRENDING_LONG", "STRENGTHENING"),
    "cumulative_delta": ("LONG", "TRENDING", "STRENGTHENING"),
    "liquidity": ("SHORT", "ABSORPTION_WALL", "REVERSED"),
    "volume_profile": ("NEUTRAL", "BALANCE", "STABLE"),
    "large_trades": ("LONG", "CONTINUATION", "STRENGTHENING"),
    "options": ("NEUTRAL", "REVERSAL", "FADING"),
    "candles": ("NEUTRAL", "CORRECTION_AGAINST_BUYERS", "STABLE"),
}


def _output(bias, state, traj, *, key="svi", primary_level=None, primary_level_role=None) -> str:
    # The SPECIALIST: label MUST name the requested key — the parser's identity
    # guard rejects a mismatched label (a VP response can no longer be accepted as
    # options just because their STATE enums overlap).
    extra = ""
    if primary_level is not None:
        extra += f"PRIMARY_LEVEL: {primary_level}\n"
    if primary_level_role is not None:
        extra += f"PRIMARY_LEVEL_ROLE: {primary_level_role}\n"
    return (
        "Some reasoning narrative first.\n"
        f"SPECIALIST: {key}\n"
        "=== READ ===\n"
        f"CURRENT_BIAS: {bias}\n"
        f"STATE: {state}\n"
        f"TRAJECTORY: {traj}\n"
        "CONFIDENCE: 0.72\n"
        f"{extra}"
        "ONE_LINE: a one-line current call.\n"
        "=== REPORT ===\n"
        "Report body sentence one. Sentence two.\n"
        "KEY_TRANSITIONS:\n"
        "- 10:30: something changed.\n"
    )


def test_sample_covers_every_key():
    assert set(_SAMPLE) == set(SPECIALISTS)


@pytest.mark.parametrize("key", SPECIALISTS)
def test_well_formed_parse_per_key(key):
    bias, state, traj = _SAMPLE[key]
    f = parse_finding(key, _output(bias, state, traj, key=key))
    assert isinstance(f, Finding)
    assert f.specialist_key == key
    assert f.bias == bias
    assert f.state == state
    assert f.trajectory == traj
    assert f.confidence == pytest.approx(0.72)
    assert f.one_line == "a one-line current call."
    assert f.report and f.report.startswith("Report body")
    assert f.degraded is False
    assert f.failure_class is None
    assert f.retry_count == 0
    assert f.missing_cross_inputs == ()


@pytest.mark.parametrize("key", SPECIALISTS)
def test_state_in_enum(key):
    assert parse_finding(key, _output(*_SAMPLE[key], key=key)).state in STATE_ENUMS[key]


def test_primary_level_fields_parse():
    f = parse_finding(
        "liquidity",
        _output("SHORT", "ABSORPTION_WALL", "REVERSED", key="liquidity",
                primary_level="3348.0", primary_level_role="RESISTANCE"),
    )
    assert f is not None
    assert f.primary_level == pytest.approx(3348.0)
    assert f.primary_level_role == "RESISTANCE"


@pytest.mark.parametrize("key", ["liquidity", "volume_profile"])
def test_shipped_prompt_declares_primary_level_fields(key):
    """The SHIPPED liquidity/VP prompts must declare PRIMARY_LEVEL + ROLE.

    Without these in the output contract, production findings parse them as None and
    the fusion 1.5 co-location branch is unreachable. This asserts the field names
    are present in the actual tracked prompt body (not just the parser).
    """
    from booksmart.ai.specialists import load_specialist_prompt

    body = load_specialist_prompt(key)
    assert "PRIMARY_LEVEL:" in body
    assert "PRIMARY_LEVEL_ROLE:" in body


@pytest.mark.parametrize("key", ["liquidity", "volume_profile"])
def test_realistic_prompt_format_emission_parses_primary_level(key):
    """A realistic emission in the SHIPPED contract order round-trips PRIMARY_LEVEL.

    Builds the exact READ block a model would emit per the .md contract (with the
    PRIMARY_LEVEL / PRIMARY_LEVEL_ROLE lines BETWEEN CONFIDENCE and ONE_LINE) and
    asserts parse_finding extracts non-None fields — exercising the shipped layout,
    not an artificial field ordering.
    """
    state = sorted(STATE_ENUMS[key])[0]
    text = (
        "Reasoning narrative before the contract.\n"
        f"SPECIALIST: {key}\n"
        "=== READ ===\n"
        "CURRENT_BIAS: SHORT\n"
        f"STATE: {state}\n"
        "TRAJECTORY: REVERSED\n"
        "CONFIDENCE: 0.66\n"
        "PRIMARY_LEVEL: 3348.5\n"
        "PRIMARY_LEVEL_ROLE: RESISTANCE\n"
        "ONE_LINE: ceiling defended, fading from the edge.\n"
        "=== REPORT ===\n"
        "Body sentence. Second sentence.\n"
    )
    f = parse_finding(key, text)
    assert f is not None
    assert f.primary_level == pytest.approx(3348.5)
    assert f.primary_level_role == "RESISTANCE"
    assert f.bias == "SHORT"


def test_primary_level_null_token_is_none():
    f = parse_finding(
        "liquidity",
        _output("SHORT", "ABSORPTION_WALL", "REVERSED", key="liquidity",
                primary_level="null", primary_level_role="null"),
    )
    assert f is not None
    assert f.primary_level is None
    assert f.primary_level_role is None


def test_primary_level_absent_is_none():
    f = parse_finding("svi", _output(*_SAMPLE["svi"]))
    assert f.primary_level is None
    assert f.primary_level_role is None


@pytest.mark.parametrize("text", ["", "   ", "\n\n  \t"])
def test_empty_returns_none(text):
    assert parse_finding("svi", text) is None


def test_missing_triple_returns_none():
    # No STATE line ⇒ not well-formed ⇒ None.
    bad = (
        "SPECIALIST: svi\n=== READ ===\n"
        "CURRENT_BIAS: LONG\nTRAJECTORY: STRENGTHENING\nCONFIDENCE: 0.5\n"
        "=== REPORT ===\nbody\n"
    )
    assert parse_finding("svi", bad) is None


@pytest.mark.parametrize("key", SPECIALISTS)
def test_out_of_enum_state_is_degenerate(key):
    # A STATE token that is legal for SOME other key but not this one ⇒ None.
    foreign = "ABSORPTION_WALL" if key != "liquidity" else "BUY_PROGRAM"
    assert foreign not in STATE_ENUMS[key]
    out = _output("LONG", foreign, "STRENGTHENING", key=key)
    assert parse_finding(key, out) is None


def test_unknown_key_raises():
    with pytest.raises(KeyError):
        parse_finding("absorption", _output("LONG", "CONTINUATION", "STABLE"))


def test_mismatched_specialist_label_is_rejected():
    # A volume_profile response (SPECIALIST: volume_profile) with a STATE that is
    # ALSO legal for options (CONTINUATION) must NOT be accepted as an options
    # finding — the emitted label names volume_profile, not options.
    vp_response = _output("LONG", "CONTINUATION", "STRENGTHENING", key="volume_profile")
    # CONTINUATION is in BOTH options and volume_profile enums (the overlap that
    # made the identity collision possible).
    assert "CONTINUATION" in STATE_ENUMS["options"]
    assert "CONTINUATION" in STATE_ENUMS["volume_profile"]
    # Routed to options ⇒ rejected (label mismatch); routed to volume_profile ⇒ ok.
    assert parse_finding("options", vp_response) is None
    assert parse_finding("volume_profile", vp_response) is not None


def test_absent_specialist_label_is_tolerated():
    # No SPECIALIST: line at all ⇒ the STATE-enum check is the backstop, the finding
    # still parses (not every contract sample emits the optional label).
    no_label = (
        "=== READ ===\nCURRENT_BIAS: LONG\nSTATE: TRENDING_LONG\n"
        "TRAJECTORY: STRENGTHENING\nCONFIDENCE: 0.5\n=== REPORT ===\nbody\n"
    )
    assert parse_finding("svi", no_label) is not None


def test_parse_specialist_legacy_shape_preserved():
    out = _output("LONG", "TRENDING_LONG", "STRENGTHENING")
    p = parse_specialist(out)
    assert set(p) == {"bias", "state", "trajectory", "confidence", "report", "well_formed"}
    assert p["well_formed"] is True
    assert p["bias"] == "LONG"
    assert p["state"] == "TRENDING_LONG"
    # Empty ⇒ not well-formed (legacy semantics, not None).
    assert parse_specialist("")["well_formed"] is False
