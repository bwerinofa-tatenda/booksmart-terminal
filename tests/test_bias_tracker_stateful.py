"""Tests for ``signals.bias_tracker.BiasStatusTracker`` — the stateful,
edge-triggered, N-cycle-confirmed wrapper over the Contract-5 evaluators
(bias-refresh tuning sprint).

Semantics under test:
- Prime-then-edge: conditions already true at directive birth never fire.
- A trigger fires only after a false→true edge that persists N consecutive
  evaluations; an intervening false cycle resets the streak (re-arm).
- The confirmed status persists while the condition holds and the directive is
  unchanged (drives the main loop's debounced refresh retry), and the tracker
  self-resets when the directive ``raw`` changes.
- Parse failures return INVALIDATED_AMBIGUOUS immediately WITHOUT touching
  confirmation state.

Cycle control uses ``PRICE_CLOSE`` triggers driven by
``ctx["delta"]["last_price"]`` (the canonical current-price source), so each
``evaluate`` call is one deterministic "signal cycle".
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.signals.bias_tracker import (
    SQUEEZE_WATCH_TTL_MINUTES,
    BiasStatus,
    BiasStatusTracker,
    ParsedBrief,
    parse_brief_directive,
)


def _directive(
    invalidation: str,
    *alt_lines: str,
    regime: str = "CONTINUATION",
) -> ParsedBrief:
    alts = "\n".join(f"- {line}" for line in alt_lines)
    parsed = parse_brief_directive(
        "<brief_directive>\n"
        f"regime: {regime}\n"
        "bias: LONG\n"
        "conviction: STRONG\n"
        "primary_p: 0.62\n"
        "dimensions_aligned: 3\n"
        f"invalidation: {invalidation}\n"
        "alternatives:\n"
        f"{alts}\n"
        "</brief_directive>"
    )
    assert parsed is not None and parsed.malformed is False
    return parsed


def _ctx(price: float) -> dict:
    return {"delta": {"last_price": price}}


# Standard bracket: primary invalidated below 3300; SHORT alt activates above 3320.
_INV = "PRICE_CLOSE:BELOW@3300"
_ALT = "bias: SHORT; p: 0.30; activation: PRICE_CLOSE:ABOVE@3320"

_HOLDS = BiasStatus("HOLDS", None, None)


# ---------------------------------------------------------------------------
# Prime-then-edge (born-true suppression) + directive identity


def test_prime_cycle_holds_when_invalidation_true_at_birth():
    tracker = BiasStatusTracker(confirmation_cycles=1)
    parsed = _directive(_INV, _ALT)
    # Invalidation (price < 3300) is true on the very first evaluation.
    assert tracker.evaluate(parsed, _ctx(3290.0)) == _HOLDS
    # Stays HOLDS while the born-true condition persists (no edge available).
    assert tracker.evaluate(parsed, _ctx(3290.0)) == _HOLDS
    assert tracker.evaluate(parsed, _ctx(3295.0)) == _HOLDS


def test_prime_cycle_holds_when_alt_activation_true_at_birth():
    tracker = BiasStatusTracker(confirmation_cycles=1)
    parsed = _directive(_INV, _ALT)
    assert tracker.evaluate(parsed, _ctx(3330.0)) == _HOLDS  # alt true at birth
    assert tracker.evaluate(parsed, _ctx(3330.0)) == _HOLDS
    assert tracker.evaluate(parsed, _ctx(3340.0)) == _HOLDS


def test_new_directive_raw_self_resets():
    tracker = BiasStatusTracker(confirmation_cycles=1)
    parsed_a = _directive(_INV, _ALT)
    assert tracker.evaluate(parsed_a, _ctx(3310.0)) == _HOLDS  # prime A, all false
    assert tracker.evaluate(parsed_a, _ctx(3330.0)).status == "FLIPPED"  # edge @ N=1

    # Directive B (different raw): the same condition is true at B's birth, so
    # the re-primed tracker suppresses it.
    parsed_b = _directive(_INV, _ALT, regime="REVERSAL")
    assert parsed_b.raw != parsed_a.raw
    assert tracker.evaluate(parsed_b, _ctx(3330.0)) == _HOLDS
    assert tracker.evaluate(parsed_b, _ctx(3330.0)) == _HOLDS


# ---------------------------------------------------------------------------
# Edge + confirmation


@pytest.mark.parametrize("n", [1, 3])
def test_flip_requires_n_consecutive_true_cycles(n):
    tracker = BiasStatusTracker(confirmation_cycles=n)
    parsed = _directive(_INV, _ALT)
    assert tracker.evaluate(parsed, _ctx(3310.0)) == _HOLDS  # prime, all false
    for _ in range(n - 1):
        assert tracker.evaluate(parsed, _ctx(3330.0)) == _HOLDS  # confirming
    status = tracker.evaluate(parsed, _ctx(3330.0))  # nth consecutive true
    assert status.status == "FLIPPED"
    assert status.new_bias == "SHORT"
    assert status.fired_trigger == "PRICE_CLOSE:ABOVE@3320"


def test_single_break_does_not_flip():
    # The ASIA2 coil regression: one-cycle pokes through a level must never
    # re-anchor, no matter how often they repeat.
    tracker = BiasStatusTracker(confirmation_cycles=3)
    parsed = _directive(_INV, _ALT)
    assert tracker.evaluate(parsed, _ctx(3310.0)) == _HOLDS  # prime
    assert tracker.evaluate(parsed, _ctx(3330.0)) == _HOLDS  # poke (streak 1)
    assert tracker.evaluate(parsed, _ctx(3310.0)) == _HOLDS  # back inside → re-arm
    assert tracker.evaluate(parsed, _ctx(3330.0)) == _HOLDS  # another poke
    assert tracker.evaluate(parsed, _ctx(3310.0)) == _HOLDS


def test_streak_resets_on_intervening_false():
    tracker = BiasStatusTracker(confirmation_cycles=3)
    parsed = _directive(_INV, _ALT)
    assert tracker.evaluate(parsed, _ctx(3310.0)) == _HOLDS  # prime
    for price in (3330.0, 3330.0, 3310.0, 3330.0, 3330.0):  # T,T,F,T,T @ N=3
        assert tracker.evaluate(parsed, _ctx(price)) == _HOLDS


def test_confirmed_flip_persists_while_condition_true():
    # The confirmed status must keep re-flagging the pending refresh until a
    # successful regeneration swaps the directive (failure-retry semantics).
    tracker = BiasStatusTracker(confirmation_cycles=2)
    parsed = _directive(_INV, _ALT)
    tracker.evaluate(parsed, _ctx(3310.0))  # prime
    assert tracker.evaluate(parsed, _ctx(3330.0)) == _HOLDS  # streak 1
    assert tracker.evaluate(parsed, _ctx(3330.0)).status == "FLIPPED"  # confirmed
    assert tracker.evaluate(parsed, _ctx(3330.0)).status == "FLIPPED"  # persists
    assert tracker.evaluate(parsed, _ctx(3331.0)).status == "FLIPPED"


def test_rearm_after_false_then_reconfirm():
    tracker = BiasStatusTracker(confirmation_cycles=2)
    parsed = _directive(_INV, _ALT)
    tracker.evaluate(parsed, _ctx(3310.0))  # prime
    tracker.evaluate(parsed, _ctx(3330.0))  # streak 1
    assert tracker.evaluate(parsed, _ctx(3330.0)).status == "FLIPPED"
    assert tracker.evaluate(parsed, _ctx(3310.0)) == _HOLDS  # false → re-arm
    assert tracker.evaluate(parsed, _ctx(3330.0)) == _HOLDS  # fresh edge, streak 1
    assert tracker.evaluate(parsed, _ctx(3330.0)).status == "FLIPPED"  # re-confirmed


def test_confirmation_cycles_clamped_to_minimum_one():
    tracker = BiasStatusTracker(confirmation_cycles=0)
    parsed = _directive(_INV, _ALT)
    tracker.evaluate(parsed, _ctx(3310.0))  # prime
    assert tracker.evaluate(parsed, _ctx(3330.0)).status == "FLIPPED"  # acts as N=1


# ---------------------------------------------------------------------------
# Status derivation parity over the confirmed set


def test_confirmed_invalidation_without_directional_alt_is_ambiguous():
    tracker = BiasStatusTracker(confirmation_cycles=2)
    parsed = _directive(_INV, "bias: NEUTRAL; p: 0.20; activation: PROGRAM:NEUTRAL")
    tracker.evaluate(parsed, _ctx(3310.0))  # prime
    assert tracker.evaluate(parsed, _ctx(3290.0)) == _HOLDS  # invalidation streak 1
    status = tracker.evaluate(parsed, _ctx(3290.0))
    assert status.status == "INVALIDATED_AMBIGUOUS"
    assert status.new_bias is None
    assert status.fired_trigger == "PRICE_CLOSE:BELOW@3300"


def test_highest_p_directional_alt_wins_after_confirmation():
    tracker = BiasStatusTracker(confirmation_cycles=2)
    parsed = _directive(
        _INV,
        "bias: SHORT; p: 0.20; activation: PRICE_CLOSE:ABOVE@3320",
        "bias: LONG; p: 0.35; activation: PRICE_CLOSE:ABOVE@3340",
    )
    tracker.evaluate(parsed, _ctx(3310.0))  # prime, both false
    # Price above BOTH levels: both alts edge together and confirm together.
    tracker.evaluate(parsed, _ctx(3350.0))
    status = tracker.evaluate(parsed, _ctx(3350.0))
    assert status.status == "FLIPPED"
    assert status.new_bias == "LONG"  # p=0.35 beats SHORT p=0.20


# ---------------------------------------------------------------------------
# Parse-failure semantics


def test_malformed_parsed_is_invalidated_immediately():
    tracker = BiasStatusTracker(confirmation_cycles=3)
    malformed = ParsedBrief(
        regime=None, bias=None, conviction=None, primary_p=None,
        dimensions_aligned=None, invalidation=None, malformed=True,
    )
    status = tracker.evaluate(malformed, _ctx(3310.0))
    assert status == BiasStatus("INVALIDATED_AMBIGUOUS", None, "malformed_brief")


def test_none_parsed_is_invalidated_immediately():
    tracker = BiasStatusTracker(confirmation_cycles=3)
    status = tracker.evaluate(None, _ctx(3310.0))
    assert status == BiasStatus("INVALIDATED_AMBIGUOUS", None, "malformed_brief")


def test_reset_ends_episode_even_with_identical_directive():
    # After a successful refresh the orchestrator calls reset(); even if the
    # macro re-emits a byte-identical directive while the fired condition is
    # still true, the re-prime suppresses it (no 5-min refresh loop).
    tracker = BiasStatusTracker(confirmation_cycles=2)
    parsed = _directive(_INV, _ALT)
    tracker.evaluate(parsed, _ctx(3310.0))  # prime
    tracker.evaluate(parsed, _ctx(3330.0))  # streak 1
    assert tracker.evaluate(parsed, _ctx(3330.0)).status == "FLIPPED"  # confirmed

    tracker.reset()  # successful regeneration, identical directive text
    assert tracker.evaluate(parsed, _ctx(3330.0)) == _HOLDS  # re-primed born-true
    assert tracker.evaluate(parsed, _ctx(3330.0)) == _HOLDS  # stays suppressed
    # A genuine new episode still works: false → fresh edge → confirm.
    assert tracker.evaluate(parsed, _ctx(3310.0)) == _HOLDS
    assert tracker.evaluate(parsed, _ctx(3330.0)) == _HOLDS  # streak 1
    assert tracker.evaluate(parsed, _ctx(3330.0)).status == "FLIPPED"


def test_transient_malformed_does_not_wipe_confirmation_progress():
    tracker = BiasStatusTracker(confirmation_cycles=2)
    parsed = _directive(_INV, _ALT)
    tracker.evaluate(parsed, _ctx(3310.0))  # prime
    assert tracker.evaluate(parsed, _ctx(3330.0)) == _HOLDS  # streak 1 of 2
    # One bad read mid-confirmation: ambiguous result, but no state mutation.
    transient = tracker.evaluate(None, _ctx(3330.0))
    assert transient.status == "INVALIDATED_AMBIGUOUS"
    # Resuming the same directive: the next true cycle completes confirmation.
    assert tracker.evaluate(parsed, _ctx(3330.0)).status == "FLIPPED"


# ---------------------------------------------------------------------------
# SQUEEZE watch (Phase D)
#
# The watch lives outside the per-directive confirmation state. ``evaluate``
# takes an injectable ``now`` (UTC) so the TTL is deterministic in tests; each
# distinct ``regime`` yields a distinct directive ``raw`` (a "new directive").

_T0 = datetime(2026, 6, 11, 12, 0, 0, tzinfo=timezone.utc)


def _squeeze_directive(squeeze: str, *, regime: str = "CONTINUATION") -> ParsedBrief:
    parsed = parse_brief_directive(
        "<brief_directive>\n"
        f"regime: {regime}\n"
        "bias: LONG\n"
        "conviction: STRONG\n"
        "primary_p: 0.62\n"
        "dimensions_aligned: 3\n"
        f"invalidation: {_INV}\n"
        f"squeeze_watch: {squeeze}\n"
        "alternatives:\n"
        f"- {_ALT}\n"
        "</brief_directive>"
    )
    assert parsed is not None and parsed.malformed is False
    return parsed


def test_arm_on_long_exposes_watch_fields():
    tracker = BiasStatusTracker(confirmation_cycles=1)
    parsed = _squeeze_directive("LONG")
    status = tracker.evaluate(parsed, _ctx(3310.0), now=_T0)  # prime + arm
    assert status.status == "HOLDS"
    assert status.squeeze_watch == "LONG"
    assert status.squeeze_watch_armed_minutes == 0

    # 30 minutes later, same directive: still armed, age advanced.
    later = tracker.evaluate(parsed, _ctx(3310.0), now=_T0 + timedelta(minutes=30))
    assert later.squeeze_watch == "LONG"
    assert later.squeeze_watch_armed_minutes == 30


def test_subsequent_none_carries_forward_without_refreshing_armed_at():
    tracker = BiasStatusTracker(confirmation_cycles=1)
    armed = _squeeze_directive("LONG")
    tracker.evaluate(armed, _ctx(3310.0), now=_T0)  # arm at T0

    # A NEW directive (distinct raw) carrying NONE arrives 10 min later: the
    # watch carries forward, armed_at unchanged (age reflects T0, not the carry).
    carry = _squeeze_directive("NONE", regime="REVERSAL")
    assert carry.raw != armed.raw
    status = tracker.evaluate(carry, _ctx(3310.0), now=_T0 + timedelta(minutes=10))
    assert status.squeeze_watch == "LONG"
    assert status.squeeze_watch_armed_minutes == 10


def test_ttl_boundary_armed_at_exactly_180_then_disarms_past_it():
    tracker = BiasStatusTracker(confirmation_cycles=1)
    parsed = _squeeze_directive("LONG")
    tracker.evaluate(parsed, _ctx(3310.0), now=_T0)  # arm

    # Exactly at the TTL — not yet expired (disarm is strictly greater-than).
    at_ttl = tracker.evaluate(
        parsed, _ctx(3310.0), now=_T0 + timedelta(minutes=SQUEEZE_WATCH_TTL_MINUTES)
    )
    assert at_ttl.squeeze_watch == "LONG"
    assert at_ttl.squeeze_watch_armed_minutes == SQUEEZE_WATCH_TTL_MINUTES

    # One minute past the TTL — disarmed, exposure reverts to NONE/0.
    expired = tracker.evaluate(
        parsed, _ctx(3310.0), now=_T0 + timedelta(minutes=SQUEEZE_WATCH_TTL_MINUTES + 1)
    )
    assert expired.squeeze_watch == "NONE"
    assert expired.squeeze_watch_armed_minutes == 0


def test_opposing_confirmed_flip_disarms_watch():
    tracker = BiasStatusTracker(confirmation_cycles=2)
    parsed = _squeeze_directive("LONG")
    tracker.evaluate(parsed, _ctx(3310.0), now=_T0)  # arm LONG, prime
    # Drive the SHORT alt to a confirmed flip (price above 3320 for 2 cycles).
    streak = tracker.evaluate(parsed, _ctx(3330.0), now=_T0 + timedelta(minutes=1))
    assert streak.status == "HOLDS"  # streak 1, still armed
    assert streak.squeeze_watch == "LONG"
    flipped = tracker.evaluate(parsed, _ctx(3330.0), now=_T0 + timedelta(minutes=2))
    assert flipped.status == "FLIPPED"
    assert flipped.new_bias == "SHORT"  # opposes the armed LONG watch
    assert flipped.squeeze_watch == "NONE"
    assert flipped.squeeze_watch_armed_minutes == 0


def test_same_direction_confirmed_flip_does_not_disarm():
    # Armed SHORT, and the confirmed flip is also SHORT — same direction, the
    # watch is NOT disarmed (only opposing flips disarm).
    tracker = BiasStatusTracker(confirmation_cycles=2)
    parsed = _squeeze_directive("SHORT")
    tracker.evaluate(parsed, _ctx(3310.0), now=_T0)  # arm SHORT, prime
    tracker.evaluate(parsed, _ctx(3330.0), now=_T0 + timedelta(minutes=1))  # streak 1
    flipped = tracker.evaluate(parsed, _ctx(3330.0), now=_T0 + timedelta(minutes=2))
    assert flipped.status == "FLIPPED" and flipped.new_bias == "SHORT"
    assert flipped.squeeze_watch == "SHORT"  # survives a same-direction flip


def test_same_direction_rearm_refreshes_armed_at():
    tracker = BiasStatusTracker(confirmation_cycles=1)
    first = _squeeze_directive("LONG")
    tracker.evaluate(first, _ctx(3310.0), now=_T0)  # arm at T0

    # A new directive (distinct raw) re-arms LONG 50 min later — armed_at resets.
    again = _squeeze_directive("LONG", regime="REVERSAL")
    assert again.raw != first.raw
    rearmed = tracker.evaluate(again, _ctx(3310.0), now=_T0 + timedelta(minutes=50))
    assert rearmed.squeeze_watch == "LONG"
    assert rearmed.squeeze_watch_armed_minutes == 0  # refreshed, not 50

    later = tracker.evaluate(again, _ctx(3310.0), now=_T0 + timedelta(minutes=60))
    assert later.squeeze_watch_armed_minutes == 10  # age from the re-arm, not T0


def test_opposite_rearm_flips_direction():
    tracker = BiasStatusTracker(confirmation_cycles=1)
    tracker.evaluate(_squeeze_directive("LONG"), _ctx(3310.0), now=_T0)  # arm LONG

    flipped = _squeeze_directive("SHORT", regime="REVERSAL")
    status = tracker.evaluate(flipped, _ctx(3310.0), now=_T0 + timedelta(minutes=5))
    assert status.squeeze_watch == "SHORT"
    assert status.squeeze_watch_armed_minutes == 0  # re-armed in the new direction


def test_regeneration_reset_does_not_clear_armed_watch():
    # Step-5 regression: reset-on-generation clears per-directive confirmation
    # state but MUST NOT disarm a standing watch. A regenerated brief carrying
    # squeeze_watch=NONE leaves a previously armed watch armed.
    tracker = BiasStatusTracker(confirmation_cycles=2)
    armed = _squeeze_directive("LONG")
    tracker.evaluate(armed, _ctx(3310.0), now=_T0)  # arm LONG

    tracker.reset()  # successful canonical-brief regeneration

    regenerated = _squeeze_directive("NONE", regime="REVERSAL")
    status = tracker.evaluate(regenerated, _ctx(3310.0), now=_T0 + timedelta(minutes=20))
    assert status.squeeze_watch == "LONG"  # watch survived the reset
    assert status.squeeze_watch_armed_minutes == 20  # original armed_at preserved


def test_holds_exposes_none_when_no_watch_armed():
    # No squeeze_watch ever armed: exposure defaults to NONE/0 and the plain
    # HOLDS equality (no squeeze fields) still holds.
    tracker = BiasStatusTracker(confirmation_cycles=1)
    parsed = _squeeze_directive("NONE")
    status = tracker.evaluate(parsed, _ctx(3310.0), now=_T0)
    assert status == _HOLDS
    assert status.squeeze_watch == "NONE"
    assert status.squeeze_watch_armed_minutes == 0


# ---------------------------------------------------------------------------
# Momentary level-reaction terminals fire on-edge (A1)
#
# S1/S2/S3/VALUE_REJECT are already multi-step-confirmed inside
# LevelReactionMonitor and visible only for the recency window, so the bias flip
# fires on their false→true EDGE (streak requirement 1) even under the default
# 3-cycle tracker — the 3-cycle streak is for LATCHING conditions (PRICE_CLOSE).
# (The module-level ``_directive`` above returns a ParsedBrief; these momentary
# tests need raw directive TEXT for ``parse_brief_directive``, so they use a
# distinct helper name.)


def _momentary_directive(
    invalidation: str = "PRICE_CLOSE:BELOW@2300",
    alt: str = "VALUE_REJECT:ABOVE@VAH",
) -> str:
    return (
        "<brief_directive>\nregime: CONTINUATION_UP\nbias: LONG\n"
        "conviction: MODERATE\nprimary_p: 0.60\ndimensions_aligned: 2\n"
        f"invalidation: {invalidation}\nsqueeze_watch: NONE\nalternatives:\n"
        f"- bias: SHORT ; p: 0.25 ; activation: {alt}\n</brief_directive>"
    )


def _ctx_confirmation(scenario, *, age_s=10.0, role="resistance", price=2352.0):
    ts = (datetime.now(timezone.utc) - timedelta(seconds=age_s)).isoformat()
    return {"level_reaction": {"last_confirmation": {
        "scenario": scenario, "timestamp": ts, "role": role, "price": price}}}


def test_momentary_value_reject_flips_on_first_fresh_cycle():
    tracker = BiasStatusTracker()  # default 3-cycle confirmation
    parsed = parse_brief_directive(_momentary_directive())
    assert tracker.evaluate(parsed, {}) == _HOLDS  # prime, terminal not yet seen
    status = tracker.evaluate(parsed, _ctx_confirmation("VALUE_REJECT_CONFIRMED"))
    assert status.status == "FLIPPED"
    assert status.new_bias == "SHORT"


def test_momentary_s1_flips_on_first_fresh_cycle():
    tracker = BiasStatusTracker()
    parsed = parse_brief_directive(_momentary_directive(alt="S1_REVERSAL@2352"))
    assert tracker.evaluate(parsed, {}) == _HOLDS  # prime
    status = tracker.evaluate(parsed, _ctx_confirmation("S1_CONFIRMED", price=2352.0))
    assert status.status == "FLIPPED"
    assert status.new_bias == "SHORT"


def test_momentary_stale_confirmation_does_not_fire():
    tracker = BiasStatusTracker()
    parsed = parse_brief_directive(_momentary_directive())
    assert tracker.evaluate(parsed, {}) == _HOLDS  # prime
    stale = tracker.evaluate(
        parsed, _ctx_confirmation("VALUE_REJECT_CONFIRMED", age_s=700.0)
    )
    assert stale == _HOLDS


def test_latching_trigger_still_needs_three_cycles():
    tracker = BiasStatusTracker()  # default 3-cycle confirmation
    parsed = parse_brief_directive(_momentary_directive())
    assert tracker.evaluate(parsed, _ctx(2310.0)) == _HOLDS  # prime, above 2300
    assert tracker.evaluate(parsed, _ctx(2290.0)) == _HOLDS  # streak 1
    assert tracker.evaluate(parsed, _ctx(2290.0)) == _HOLDS  # streak 2
    status = tracker.evaluate(parsed, _ctx(2290.0))  # streak 3 → fires
    assert status.status != "HOLDS"


def test_momentary_true_at_prime_never_fires():
    tracker = BiasStatusTracker()
    parsed = parse_brief_directive(_momentary_directive())
    # Confirmation already fresh at prime — born-true, so it never fires.
    assert tracker.evaluate(parsed, _ctx_confirmation("VALUE_REJECT_CONFIRMED")) == _HOLDS
    assert tracker.evaluate(parsed, _ctx_confirmation("VALUE_REJECT_CONFIRMED")) == _HOLDS
    assert tracker.evaluate(parsed, _ctx_confirmation("VALUE_REJECT_CONFIRMED")) == _HOLDS
