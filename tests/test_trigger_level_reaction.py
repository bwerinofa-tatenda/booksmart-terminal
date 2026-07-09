"""Tests for the level-reaction scenario triggers on both signal sides:

- ``signals.trigger.extract_trigger`` emitting the ``TYPE@PRICE`` token from a
  fresh ``level_reaction.last_confirmation`` (S1_CONFIRMED -> S1_REVERSAL,
  S3_CONFIRMED -> S3_TRAP, S2_CONFIRMED -> S2_BREAK); stale / absent are safe.
- ``signals.bias_tracker.evaluate_trigger`` firing the matching token only on a
  fresh, scenario-matching, price-matching confirmation.

Both sides operate purely on the Phase-C context contract
(``ctx["level_reaction"]["last_confirmation"]`` is a plain dict), so these tests
do not depend on the ``LevelReactionEvent`` dataclass.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from booksmart.signals import bias_tracker as bt
from booksmart.signals.trigger import extract_trigger


def _iso(age_seconds: float) -> str:
    """ISO timestamp ``age_seconds`` in the past (UTC, tz-aware)."""
    return (datetime.now(timezone.utc) - timedelta(seconds=age_seconds)).isoformat()


def _ctx(scenario: str, price: float, age_seconds: float) -> dict:
    return {
        "level_reaction": {
            "last_confirmation": {
                "scenario": scenario,
                "price": price,
                "role": "support",
                "tier": "A",
                "timestamp": _iso(age_seconds),
                "confidence": 0.8,
            }
        }
    }


# ---------------------------------------------------------------------------
# extract_trigger (signals.trigger) — emit side
# ---------------------------------------------------------------------------


def test_extract_trigger_emits_s1_reversal_from_fresh_confirmation():
    token = extract_trigger(_ctx("S1_CONFIRMED", 3310.5, age_seconds=30))
    assert token is not None
    assert "S1_REVERSAL@3310.5" in token


def test_extract_trigger_maps_s3_and_s2_scenarios():
    s3 = extract_trigger(_ctx("S3_CONFIRMED", 3299.0, age_seconds=10))
    assert "S3_TRAP@3299.0" in s3
    s2 = extract_trigger(_ctx("S2_CONFIRMED", 3325.0, age_seconds=10))
    assert "S2_BREAK@3325.0" in s2


def test_extract_trigger_stale_confirmation_emits_nothing():
    # > 300s old → not recent → no token (and nothing else in this sparse ctx).
    assert extract_trigger(_ctx("S1_CONFIRMED", 3310.5, age_seconds=301)) is None


def test_extract_trigger_non_terminal_scenario_ignored():
    # A non-mapped scenario string yields no level-reaction token.
    assert extract_trigger(_ctx("S4_BALANCE", 3310.5, age_seconds=10)) is None


def test_extract_trigger_absent_level_reaction_key_is_safe():
    assert extract_trigger({}) is None
    assert extract_trigger({"level_reaction": {}}) is None
    assert extract_trigger({"level_reaction": {"last_confirmation": None}}) is None


def test_extract_trigger_missing_timestamp_emits_nothing():
    ctx = {
        "level_reaction": {
            "last_confirmation": {"scenario": "S1_CONFIRMED", "price": 3310.5}
        }
    }
    assert extract_trigger(ctx) is None


def test_extract_trigger_confirmation_without_price_emits_bare_token():
    ctx = {
        "level_reaction": {
            "last_confirmation": {
                "scenario": "S1_CONFIRMED",
                "price": None,
                "timestamp": _iso(10),
            }
        }
    }
    token = extract_trigger(ctx)
    assert token == "S1_REVERSAL"


# ---------------------------------------------------------------------------
# evaluate_trigger (signals.bias_tracker) — consume side
# ---------------------------------------------------------------------------


def test_evaluate_trigger_s3_trap_fires_on_matching_fresh_confirmation():
    t = bt.parse_trigger("S3_TRAP@3299.0")
    assert bt.evaluate_trigger(t, _ctx("S3_CONFIRMED", 3299.0, age_seconds=20)) is True


def test_evaluate_trigger_s1_and_s2_tokens_fire():
    assert bt.evaluate_trigger(
        bt.parse_trigger("S1_REVERSAL@3310.5"),
        _ctx("S1_CONFIRMED", 3310.5, age_seconds=20),
    ) is True
    assert bt.evaluate_trigger(
        bt.parse_trigger("S2_BREAK@3325.0"),
        _ctx("S2_CONFIRMED", 3325.0, age_seconds=20),
    ) is True


def test_evaluate_trigger_respects_price_tolerance():
    t = bt.parse_trigger("S3_TRAP@3299.0")
    # Within 5-tick ($0.50) tolerance → fires.
    assert bt.evaluate_trigger(t, _ctx("S3_CONFIRMED", 3299.4, age_seconds=20)) is True
    # Outside tolerance → does not fire.
    assert bt.evaluate_trigger(t, _ctx("S3_CONFIRMED", 3301.0, age_seconds=20)) is False


def test_evaluate_trigger_scenario_must_match_token_type():
    # An S1 confirmation does not satisfy an S3_TRAP token.
    t = bt.parse_trigger("S3_TRAP@3310.5")
    assert bt.evaluate_trigger(t, _ctx("S1_CONFIRMED", 3310.5, age_seconds=20)) is False


def test_evaluate_trigger_level_reaction_stale_is_not_fired():
    t = bt.parse_trigger("S1_REVERSAL@3310.5")
    # Beyond the widened bias-flip recency window (660s); age 400 is now fresh.
    assert bt.evaluate_trigger(t, _ctx("S1_CONFIRMED", 3310.5, age_seconds=700)) is False


def test_evaluate_trigger_level_reaction_missing_is_not_fired():
    t = bt.parse_trigger("S1_REVERSAL@3310.5")
    assert bt.evaluate_trigger(t, {}) is False
    assert bt.evaluate_trigger(t, {"level_reaction": {}}) is False
    assert bt.evaluate_trigger(t, {"level_reaction": {"last_confirmation": {}}}) is False


def test_evaluate_trigger_level_reaction_without_price_token_ignores_price():
    # A bare S1_REVERSAL token (no @price) fires on any fresh S1 confirmation.
    t = bt.parse_trigger("S1_REVERSAL")
    assert t.price is None
    assert bt.evaluate_trigger(t, _ctx("S1_CONFIRMED", 9999.0, age_seconds=20)) is True


def test_evaluate_trigger_unknown_scenario_token_is_not_fired():
    # A made-up S* token is an unknown TYPE → conservative NOT fired.
    assert bt.evaluate_trigger(bt.parse_trigger("S9_BOGUS@3310.5"), _ctx("S9_BOGUS", 3310.5, 10)) is False
