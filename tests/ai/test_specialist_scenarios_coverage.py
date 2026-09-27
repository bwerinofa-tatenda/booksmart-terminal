"""Roster-lockstep coverage guard (Phase 0.3 of docs/archive/sprint-specialist-runtime.md).

Asserts every specialist key in the runtime roster has a STATE enum, a DEFER state,
an eval scenario, and a round-tripping contract sample — so a future SPECIALISTS
addition that forgets its scenario / enum, or a contract change that breaks parsing,
fails CI instead of shipping silently.
"""

import pytest

from booksmart.ai.specialists.contract import DEFER_STATE, STATE_ENUMS, parse_finding
from booksmart.ai.specialists.registry import SPECIALISTS
from scripts.specialist_scenarios import INDICATOR_OF


def _sample(key: str) -> str:
    """A minimal well-formed contract sample for ``key`` (STATE from its enum)."""
    return (
        f"SPECIALIST: {key}\n"
        "=== READ ===\n"
        "CURRENT_BIAS: NEUTRAL\n"
        f"STATE: {DEFER_STATE[key]}\n"
        "TRAJECTORY: STABLE\n"
        "CONFIDENCE: 0.70\n"
        f"ONE_LINE: coverage sample for {key}\n"
        "=== REPORT ===\n"
        "A well-formed contract sample.\n"
        "KEY_TRANSITIONS:\n"
        "- 12:00: sample\n"
    )


def test_roster_has_seven_keys_with_enum_and_defer_state():
    assert len(SPECIALISTS) == 7, f"expected 7 specialist keys, got {len(SPECIALISTS)}"
    for key in SPECIALISTS:
        assert key in STATE_ENUMS, f"{key} missing a STATE enum"
        assert key in DEFER_STATE, f"{key} missing a DEFER state"
        assert DEFER_STATE[key] in STATE_ENUMS[key], f"{key} DEFER state not in its enum"


def test_every_roster_key_has_an_eval_scenario():
    covered = set(INDICATOR_OF.values())
    missing = [k for k in SPECIALISTS if k not in covered]
    assert not missing, f"roster keys with no eval scenario: {missing}"


@pytest.mark.parametrize("key", SPECIALISTS)
def test_contract_sample_round_trips(key):
    finding = parse_finding(key, _sample(key))
    assert finding is not None, f"{key}: well-formed sample failed to parse"
    assert finding.specialist_key == key
    assert finding.bias == "NEUTRAL"
    assert finding.state in STATE_ENUMS[key]
    assert finding.trajectory == "STABLE"
    assert not finding.degraded
