"""Invariant guard over the 24 specialist eval scenarios + answer keys.

Imports ONLY `re` (transitively, via the harness) + the scenario module — no
sqlalchemy/app imports — so it is safe to run on the host venv (per the WMI hang
memory). It regression-covers the original 12 scenarios and the 12 added ones:
key-set identity, six readings per tape, the expected-triple scoring as a
correct/non-trap answer, set disjointness, legal STATE/bias/traj tokens, the
absorption VDR>=0.20 floor.
"""

from __future__ import annotations

import itertools
import re

import pytest

from scripts.specialist_scenarios import (
    ANSWER_KEYS,
    DELTA_STATES,
    INDICATOR_OF,
    LARGE_TRADE_STATES,
    LIQ_STATES,
    OPTIONS_STATES,
    PROGRAM_STATES,
    SCENARIOS,
    SVI_STATES,
    VP_STATES,
    deterministic_score,
)

_VALID_BIAS = {"LONG", "SHORT", "NEUTRAL"}
_VALID_TRAJ = {"STRENGTHENING", "FADING", "REVERSED", "STABLE", "CHOPPY"}

# Which STATE-enum string governs each scenario's acceptable_state tokens.
_TAG_OF = {
    "svi": SVI_STATES,
    "delta": DELTA_STATES,
    "program": PROGRAM_STATES,
    "liquidity": LIQ_STATES,
    "absorption": LIQ_STATES,
    "volume_profile": VP_STATES,
    "large_trades": LARGE_TRADE_STATES,
    "options": OPTIONS_STATES,
}


def _enum_tokens(states: str) -> set[str]:
    return {tok.strip() for tok in states.split("|")}


def _scenario_states(scenario: str) -> set[str]:
    """The STATE-enum tokens legal for this scenario, keyed off its prefix."""
    for prefix in (
        "svi", "delta", "program", "liquidity_absorption", "liquidity",
        "absorption", "volume_profile", "large_trades", "options",
    ):
        if scenario.startswith(prefix):
            # liquidity_* and absorption_* both use LIQ_STATES; map via _TAG_OF key.
            if scenario.startswith("liquidity"):
                return _enum_tokens(_TAG_OF["liquidity"])
            return _enum_tokens(_TAG_OF[prefix])
    raise AssertionError(f"no STATE enum for scenario {scenario!r}")


def _readings_tag(scenario: str) -> str:
    """The per-reading XML tag the tape body uses (matches _prompt(tag=...))."""
    if scenario.startswith("svi"):
        return "svi"
    if scenario.startswith("delta"):
        return "delta"
    if scenario.startswith("program"):
        return "program"
    if scenario.startswith("liquidity") or scenario.startswith("absorption"):
        return "liquidity"
    if scenario.startswith("volume_profile"):
        return "volume_profile"
    if scenario.startswith("large_trades"):
        return "large_trades"
    if scenario.startswith("options"):
        return "options"
    raise AssertionError(f"no reading tag for scenario {scenario!r}")


def _synth_output(bias: str, state: str, traj: str) -> str:
    return (
        "Reasoning narrative here.\n"
        "SPECIALIST: x\n"
        "=== READ ===\n"
        f"CURRENT_BIAS: {bias}\n"
        f"STATE: {state}\n"
        f"TRAJECTORY: {traj}\n"
        "CONFIDENCE: 0.70\n"
        "ONE_LINE: synthesized.\n"
        "=== REPORT ===\n"
        "Synthesized report body.\n"
    )


def test_key_set_identity():
    assert set(SCENARIOS) == set(INDICATOR_OF) == set(ANSWER_KEYS)
    assert len(SCENARIOS) == 24


@pytest.mark.parametrize("scenario", sorted(SCENARIOS))
def test_six_readings_per_tape(scenario):
    tag = _readings_tag(scenario)
    body = SCENARIOS[scenario]
    n = len(re.findall(rf"<{tag} t=", body))
    assert n == 6, f"{scenario}: expected 6 readings, found {n}"


@pytest.mark.parametrize("scenario", sorted(SCENARIOS))
def test_expected_triple_scores_correct_and_non_trap(scenario):
    key = ANSWER_KEYS[scenario]
    out = _synth_output(key["expected_bias"], key["expected_state"], key["expected_traj"])
    score = deterministic_score(out, scenario)
    assert score["well_formed"], scenario
    assert score["bias_match"], scenario
    assert score["state_match"], scenario
    assert score["traj_match"], scenario
    assert score["all_correct"], scenario
    assert not score["is_trap"], scenario


@pytest.mark.parametrize("scenario", sorted(SCENARIOS))
def test_set_invariants(scenario):
    key = ANSWER_KEYS[scenario]
    acc_bias = key["acceptable_bias"]
    acc_state = key["acceptable_state"]
    acc_traj = key["acceptable_traj"]
    trap_bias = key.get("trap_bias", set())
    trap_traj = key.get("trap_traj", set())

    assert key["expected_bias"] in acc_bias, scenario
    assert key["expected_state"] in acc_state, scenario
    assert key["expected_traj"] in acc_traj, scenario

    assert acc_bias.isdisjoint(trap_bias), scenario
    assert acc_traj.isdisjoint(trap_traj), scenario

    assert acc_bias <= _VALID_BIAS, scenario
    assert acc_traj <= _VALID_TRAJ, scenario
    assert trap_bias <= _VALID_BIAS, scenario
    assert trap_traj <= _VALID_TRAJ, scenario

    legal_states = _scenario_states(scenario)
    assert acc_state <= legal_states, (
        f"{scenario}: acceptable_state {acc_state - legal_states} "
        f"not in enum {legal_states}"
    )


@pytest.mark.parametrize("scenario", sorted(SCENARIOS))
def test_every_acceptable_combination_is_non_trap(scenario):
    key = ANSWER_KEYS[scenario]
    for b, s, t in itertools.product(
        key["acceptable_bias"], key["acceptable_state"], key["acceptable_traj"]
    ):
        out = _synth_output(b, s, t)
        score = deterministic_score(out, scenario)
        assert not score["is_trap"], f"{scenario}: acceptable ({b},{s},{t}) is a trap"


_ABSORPTION_SCENARIOS = [s for s in SCENARIOS if s.startswith("absorption")]

# VDR floor binds on every HELD/REJECTED row across BOTH the absorption tapes
# (vdr:NN / vdr NN) AND the liquidity tapes (volume_delta_ratio NN) — the
# min_one_sided_ratio=0.60 event gate implies |buy-sell|/total >= 0.20. Covers
# the repaired liquidity_two_sided (0.20-0.22) so its regression is guarded.
_VDR_FLOOR_SCENARIOS = [
    s for s in SCENARIOS if s.startswith("absorption") or s.startswith("liquidity")
]
_VDR_RE = re.compile(r"(?:vdr|volume_delta_ratio)[:\s]+(\d+\.\d+)")


@pytest.mark.parametrize("scenario", _VDR_FLOOR_SCENARIOS)
def test_held_rejected_rows_vdr_floor(scenario):
    body = SCENARIOS[scenario]
    for line in body.splitlines():
        if "HELD" not in line and "REJECTED" not in line:
            continue
        for m in _VDR_RE.finditer(line):
            assert float(m.group(1)) >= 0.20, (
                f"{scenario}: vdr {m.group(1)} < 0.20 on a HELD/REJECTED line"
            )


# Tokens NO tape may ever contain — fields the live prompt-builder layer never
# renders for any suite (the plan's universal forbidden set).
_FORBIDDEN_TOKENS_ALL = (
    "gex_ladder", "volume_oi_ratio", "oi_shift", "per-event delta",  # options (forbidden everywhere)
    "threshold_used", "sample_count", "baseline_age_seconds",  # absorption event
)

# Per-suite forbidden tokens: legitimate in their own suite (e.g. lead_corr_k in
# SVI) but a cross-suite leak elsewhere. Mirrors the plan's per-suite greps.
_FORBIDDEN_BY_PREFIX = {
    "absorption": ("refill_ratio", "lead_corr_k", "distance_to_level_ticks"),
    "volume_profile": ("gex", "level_outcome", "lead_corr_k", "refill_ratio"),
    "large_trades": ("HELD", "BROKEN", "level_role", "lead_corr_k", "refill_ratio"),
    "options": ("gex_ladder", "volume_oi_ratio", "oi_shift"),
}


@pytest.mark.parametrize("scenario", sorted(SCENARIOS))
def test_no_universally_forbidden_fields_in_tape(scenario):
    body = SCENARIOS[scenario]
    for tok in _FORBIDDEN_TOKENS_ALL:
        assert tok not in body, f"{scenario}: forbidden field {tok!r} leaked into the tape"


@pytest.mark.parametrize("scenario", sorted(SCENARIOS))
def test_no_cross_suite_field_leakage(scenario):
    body = SCENARIOS[scenario]
    for prefix, toks in _FORBIDDEN_BY_PREFIX.items():
        if not scenario.startswith(prefix):
            continue
        for tok in toks:
            assert tok not in body, (
                f"{scenario}: cross-suite field {tok!r} leaked into the tape"
            )


@pytest.mark.parametrize("scenario", _ABSORPTION_SCENARIOS)
def test_absorption_identity_split(scenario):
    """absorption_* is judged under 'absorption' but told SPECIALIST: liquidity."""
    assert INDICATOR_OF[scenario] == "absorption", scenario
    body = SCENARIOS[scenario]
    assert "SPECIALIST: liquidity" in body, scenario
    assert "SPECIALIST: absorption" not in body, scenario


def _options_rows(scenario):
    body = SCENARIOS[scenario]
    return re.findall(r"<options t=\"[^\"]*\">(.*?)</options>", body, re.DOTALL)


def test_options_exhaustion_intensity_non_increasing_from_peak():
    rows = _options_rows("options_exhaustion")
    assert len(rows) == 6
    intens = [float(re.search(r"intensity (\d+\.\d+)", r).group(1)) for r in rows]
    peak_i = intens.index(max(intens))
    tail = intens[peak_i:]
    assert tail == sorted(tail, reverse=True), (
        f"intensity not non-increasing from peak {peak_i}: {intens}"
    )


def test_options_exhaustion_final_gex_negative():
    rows = _options_rows("options_exhaustion")
    last = rows[-1]
    gex = re.search(r"Total GEX ([+-][\d,]+)", last).group(1)
    assert float(gex.replace(",", "")) < 0, f"final GEX should stay negative: {gex}"
