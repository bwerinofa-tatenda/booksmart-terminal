"""Phase 2 — mechanical ``liquidity`` classifier.

Every input this classifier reads is a categorical label some producer already
computed, so the tests are built out of those producers' real vocabularies:

* ``level_outcome`` is resolved through ``LiquidityHeatmap``'s own decision
  (``heatmap.py:604-610``) rather than a hand-typed string, so a test cannot
  assert on an outcome the producer would not emit;
* the ``regime`` labels are taken from ``LiquidityDynamics``'s own classifier
  branches;
* the CONTINUATION <-> BREAKOUT boundary — realized vs prospective — gets its own
  mutation-checked tests, because R7 (``mech_directive.py:580-588``) fires only
  on BREAKOUT and silently caps conviction at WEAK;
* every non-DEFER state is asserted to carry a ``bias``.
"""

from __future__ import annotations

import copy
from datetime import datetime, timezone

import pytest

from booksmart.ai.mech_dimensions import classify_liquidity
from booksmart.ai.mech_directive import _flevel, _frole, _fstate
from booksmart.ai.specialists.contract import DEFER_STATE, STATE_ENUMS
from booksmart.ai.specialists.fusion import _bias_sign

NOW = datetime(2026, 8, 4, 12, 0, 0, tzinfo=timezone.utc)

# The dynamics classifier's own label set (``dynamics.py:453-473``). UNKNOWN is
# the reset / pre-warm value (``dynamics.py:539``) and is deliberately excluded.
MEASURED_REGIMES = ("RANGE", "UPTREND", "DOWNTREND", "BREAKOUT_IMMINENT",
                    "TRANSITIONAL")


def _ts(minute: int) -> str:
    return datetime(2026, 8, 4, 11, minute, tzinfo=timezone.utc).isoformat()


def _at_level(zone, outcome, role="support", *, swept=False, minute=0):
    """An ``absorption_at_levels`` row (``heatmap.py:612-639`` shape)."""
    return {
        "price_level": zone,
        "side": "BUY",
        "level_role": role,
        "level_price_zone": zone,
        "level_swept": swept,
        "level_outcome": outcome,
        "outcome": "HELD",
        "timestamp": _ts(minute),
    }


def _sweep(price, side="BUY", minute=0, *, one_sided=True):
    """An ``absorption_sweeps`` row (``get_recent_sweeps`` shape).

    ``one_sided`` is part of that shape and was missing here, which is why the
    two consumers of this exact list could disagree about it invisibly: every
    row this file built looked one-sided to a reader and carried no field at
    all to a filter.
    """
    return {
        "price_level": price,
        "side": side,
        "detection_method": "IMPACT",
        "displacement_ticks": 8,
        "outcome": "BROKEN",
        "one_sided": one_sided,
        "timestamp": _ts(minute),
    }


def _marker(price, implication, *, at_key_level=True, side="SELL", minute=0,
            marker_state=None):
    """An ``active_stacking`` / ``active_pulling`` row (``dynamics.py:294-308``).

    ``marker_state`` is left off by default, which is what a row written under
    the four-way sign flip looks like. That is the right default here: under
    that scheme every pull carried the ``PULL_UNFILLED`` sign, so an absent
    state is a pull that agrees with ``_break_bias`` and belongs in the scan.
    """
    row = {
        "price": price,
        "at_key_level": at_key_level,
        "implication": implication,
        "side": side,
        "dominant": "PULLING",
        "timestamp": _ts(minute),
    }
    if marker_state is not None:
        row["marker_state"] = marker_state
    return row


def _key_level(zone, width=1.0):
    return {
        "price_zone": zone,
        "bucket_start": zone - width / 2,
        "bucket_end": zone + width / 2,
        "role": "support",
        "above_price": False,
        "score": 100.0,
    }


def _ctx(*, regime="RANGE", at_levels=None, sweeps=None,
         stacking=None, pulling=None, key_levels=None, reactions=None):
    ctx = {
        "instrument": "GCZ6",
        "heatmap_dynamics": {
            "regime": regime,
            "active_stacking": stacking or [],
            "active_pulling": pulling or [],
        },
    }
    if key_levels is not None:
        ctx["heatmap_key_levels"] = key_levels
    if at_levels is not None:
        ctx["absorption_at_levels"] = at_levels
    if sweeps is not None:
        ctx["absorption_sweeps"] = sweeps
    if reactions is not None:
        ctx["level_reaction"] = {"tracked": reactions, "phantom_prices": []}
    return ctx


# ── the level_outcome vocabulary comes from the production producer ──────────


def test_level_outcome_labels_are_the_producer_s_own():
    """Pin: the strings this file feeds in are what ``heatmap.py`` emits.

    Reproduces ``LiquidityHeatmap.get_absorption_at_levels``'s outcome ladder
    (``heatmap.py:604-610``) so a renamed label breaks here, not silently in the
    classifier.
    """
    import inspect

    from booksmart.indicators.liquidity.heatmap import LiquidityHeatmap

    src = inspect.getsource(LiquidityHeatmap.get_absorption_at_levels)
    for label in ("HELD", "BROKEN", "UNKNOWN"):
        assert f'level_outcome = "{label}"' in src


def test_dynamics_regime_labels_are_the_producer_s_own():
    import inspect

    from booksmart.indicators.liquidity import dynamics

    src = inspect.getsource(dynamics)
    for label in MEASURED_REGIMES:
        assert f'new_regime = "{label}"' in src, label
    # UNKNOWN is the reset / pre-warm value, never a classifier outcome — which
    # is exactly why the classifier must not read it as measured balance.
    assert 'new_regime = "UNKNOWN"' not in src
    assert '_current_regime = "UNKNOWN"' in src


# ── ABSORPTION_WALL ──────────────────────────────────────────────────────────


def test_repeated_held_absorption_is_an_absorption_wall():
    ctx = _ctx(at_levels=[
        _at_level(3400.0, "HELD", "support", minute=5),
        _at_level(3400.0, "HELD", "support", minute=15),
    ])
    f = classify_liquidity(ctx, None, NOW)
    assert f.state == "ABSORPTION_WALL"
    assert f.degraded is False
    assert f.bias == "LONG"          # a defended SUPPORT sits below price
    assert f.primary_level == 3400.0
    assert f.primary_level_role == "SUPPORT"


def test_a_defended_resistance_is_short():
    ctx = _ctx(at_levels=[
        _at_level(3450.0, "HELD", "resistance", minute=5),
        _at_level(3450.0, "HELD", "resistance", minute=15),
    ])
    f = classify_liquidity(ctx, None, NOW)
    assert f.bias == "SHORT"
    assert f.primary_level_role == "RESISTANCE"


def test_a_single_held_absorption_is_not_a_wall():
    """Doctrine 3 — repetition, not size. One block is not an iceberg."""
    ctx = _ctx(at_levels=[_at_level(3400.0, "HELD", minute=5)])
    assert classify_liquidity(ctx, None, NOW).state == "TWO_SIDED"


@pytest.mark.parametrize(
    "reaction",
    [
        {"price": 3400.0, "scenario": "S1_CONFIRMED", "test_count": 1},
        {"price": 3400.0, "scenario": "S5_WATCH", "test_count": 2},
    ],
)
def test_the_level_reaction_monitor_supplies_the_repetition_evidence(reaction):
    ctx = _ctx(at_levels=[_at_level(3400.0, "HELD", minute=5)], reactions=[reaction])
    assert classify_liquidity(ctx, None, NOW).state == "ABSORPTION_WALL"


def test_a_single_untested_reaction_does_not_corroborate():
    """``test_count == 1`` is one touch — the doctrine wants repetition.

    The scenario here is deliberately NOT S1_CONFIRMED, so this isolates the
    count threshold from the scenario arm.
    """
    ctx = _ctx(
        at_levels=[_at_level(3400.0, "HELD", minute=5)],
        reactions=[{"price": 3400.0, "scenario": "S5_WATCH", "test_count": 1}],
    )
    assert classify_liquidity(ctx, None, NOW).state == "TWO_SIDED"


def test_a_reaction_at_a_different_level_does_not_corroborate():
    ctx = _ctx(
        at_levels=[_at_level(3400.0, "HELD", minute=5)],
        reactions=[{"price": 3475.0, "scenario": "S1_CONFIRMED", "test_count": 9}],
        key_levels=[_key_level(3400.0)],
    )
    assert classify_liquidity(ctx, None, NOW).state == "TWO_SIDED"


def test_a_reaction_inside_the_heatmap_bucket_corroborates():
    """Bucket membership uses the heatmap's OWN bucket bounds, not a tolerance."""
    ctx = _ctx(
        at_levels=[_at_level(3400.0, "HELD", minute=5)],
        reactions=[{"price": 3400.4, "scenario": "S1_CONFIRMED", "test_count": 1}],
        key_levels=[_key_level(3400.0, width=1.0)],
    )
    assert classify_liquidity(ctx, None, NOW).state == "ABSORPTION_WALL"

    outside = _ctx(
        at_levels=[_at_level(3400.0, "HELD", minute=5)],
        reactions=[{"price": 3400.9, "scenario": "S1_CONFIRMED", "test_count": 1}],
        key_levels=[_key_level(3400.0, width=1.0)],
    )
    assert classify_liquidity(outside, None, NOW).state == "TWO_SIDED"


def test_a_level_that_later_broke_is_not_a_wall():
    ctx = _ctx(at_levels=[
        _at_level(3400.0, "HELD", minute=5),
        _at_level(3400.0, "HELD", minute=10),
        _at_level(3400.0, "BROKEN", swept=True, minute=20),
    ])
    f = classify_liquidity(ctx, None, NOW)
    assert f.state == "CONTINUATION"


def test_unknown_level_outcome_is_not_a_wall():
    """``UNKNOWN`` means the baseline was too old to grade (heatmap.py:605)."""
    ctx = _ctx(at_levels=[
        _at_level(3400.0, "UNKNOWN", minute=5),
        _at_level(3400.0, "UNKNOWN", minute=15),
    ])
    assert classify_liquidity(ctx, None, NOW).state == "TWO_SIDED"


# ── CONTINUATION — realized break ────────────────────────────────────────────


def test_a_sweep_is_a_realized_break():
    ctx = _ctx(sweeps=[_sweep(3410.0, "BUY", minute=20)])
    f = classify_liquidity(ctx, None, NOW)
    assert f.state == "CONTINUATION"
    assert f.bias == "LONG"
    assert f.primary_level == 3410.0


def test_a_mixed_flow_sweep_is_not_a_realized_break():
    """O15. Both consumers read this same list, so both apply the same test.

    ``_eval_sweep`` (``bias_tracker.py:604``) already refuses a row whose
    ``one_sided`` is not True, on the reasoning that a sweep IS one-sided flow
    overwhelming a level and mixed two-way flow at a busy level is churn
    whatever the detector labelled it. ``_realized_break`` filtered nothing and
    would turn any row into a directional CONTINUATION.

    Nothing live disagrees today, because the detector is the only producer and
    it emits only one-sided sweeps. It stops being true the moment anything
    replays stored rows, and ``public.sweep_events`` holds ten days of
    mixed-flow ones from before that gate went in.
    """
    ctx = _ctx(sweeps=[_sweep(3410.0, "BUY", minute=20, one_sided=False)])
    assert classify_liquidity(ctx, None, NOW).state != "CONTINUATION"


def test_a_sweep_missing_the_one_sided_field_is_not_a_realized_break():
    """Absent is unproven, not proven — the same reading ``_eval_sweep`` takes."""
    row = _sweep(3410.0, "BUY", minute=20)
    del row["one_sided"]
    assert classify_liquidity(_ctx(sweeps=[row]), None, NOW).state != "CONTINUATION"


def test_a_sell_sweep_is_short():
    f = classify_liquidity(_ctx(sweeps=[_sweep(3390.0, "SELL", minute=20)]), None, NOW)
    assert f.bias == "SHORT"


def test_a_broken_resistance_breaks_upward():
    ctx = _ctx(at_levels=[_at_level(3450.0, "BROKEN", "resistance",
                                    swept=True, minute=20)])
    f = classify_liquidity(ctx, None, NOW)
    assert f.state == "CONTINUATION"
    assert f.bias == "LONG"
    assert f.primary_level_role == "RESISTANCE"


def test_a_broken_support_breaks_downward():
    ctx = _ctx(at_levels=[_at_level(3400.0, "BROKEN", "support",
                                    swept=True, minute=20)])
    assert classify_liquidity(ctx, None, NOW).bias == "SHORT"


def test_depletion_broken_without_level_swept_is_not_a_clean_break():
    """The spec: BROKEN can fire from depletion — "read level_swept"."""
    ctx = _ctx(at_levels=[_at_level(3400.0, "BROKEN", swept=False, minute=20)])
    assert classify_liquidity(ctx, None, NOW).state == "TWO_SIDED"


# ── BREAKOUT — prospective break ─────────────────────────────────────────────


def test_pulling_ahead_and_stacking_behind_is_a_prospective_breakout():
    ctx = _ctx(
        regime="TRANSITIONAL",
        pulling=[_marker(3450.0, "BULLISH", side="SELL", minute=20)],
        stacking=[_marker(3400.0, "BULLISH", side="BUY", minute=19)],
    )
    f = classify_liquidity(ctx, None, NOW)
    assert f.state == "BREAKOUT"
    assert f.bias == "LONG"
    assert f.primary_level == 3450.0
    assert f.primary_level_role == "RESISTANCE"


def test_bearish_marker_agreement_is_short():
    ctx = _ctx(
        regime="TRANSITIONAL",
        pulling=[_marker(3400.0, "BEARISH", side="BUY", minute=20)],
        stacking=[_marker(3450.0, "BEARISH", side="SELL", minute=19)],
    )
    f = classify_liquidity(ctx, None, NOW)
    assert f.bias == "SHORT"
    assert f.primary_level_role == "SUPPORT"


def test_an_absorbed_level_is_not_a_prospective_break():
    """A level that was PAID FOR is not a level about to give way.

    F16's ``ABSORPTION`` is the pulling state for size that left WITH trades
    against it: real depth met real aggression and price is still here. The
    prospective-break read is for the opposite fingerprint, doctrine 4's "a wall
    fading BEFORE a test = defence stepping aside".

    The two are not merely different, they publish opposite signs, so admitting
    absorption here produces a self-contradictory finding: a bid absorbed below
    the mid is BULLISH and its book side makes the role SUPPORT, so the finding
    reads "a SUPPORT is about to break, go LONG".
    """
    ctx = _ctx(
        regime="TRANSITIONAL",
        pulling=[_marker(3400.0, "BULLISH", side="BUY", minute=20,
                         marker_state="ABSORPTION")],
        stacking=[_marker(3395.0, "BULLISH", side="BUY", minute=19,
                          marker_state="DEFENDED_LEVEL")],
    )
    f = classify_liquidity(ctx, None, NOW)
    assert f.state != "BREAKOUT"


def test_an_absorbed_resistance_is_not_a_prospective_break_either():
    """The mirror arm. Both rows of the sign table, so a fix that only handles
    the side it was written against fails here."""
    ctx = _ctx(
        regime="TRANSITIONAL",
        pulling=[_marker(3450.0, "BEARISH", side="SELL", minute=20,
                         marker_state="ABSORPTION")],
        stacking=[_marker(3455.0, "BEARISH", side="SELL", minute=19,
                          marker_state="DEFENDED_LEVEL")],
    )
    f = classify_liquidity(ctx, None, NOW)
    assert f.state != "BREAKOUT"


def test_an_unfilled_pull_is_still_a_prospective_break():
    """The state this read exists for. Must survive the absorption filter."""
    ctx = _ctx(
        regime="TRANSITIONAL",
        pulling=[_marker(3450.0, "BULLISH", side="SELL", minute=20,
                         marker_state="PULL_UNFILLED")],
        stacking=[_marker(3400.0, "BULLISH", side="BUY", minute=19,
                          marker_state="DEFENDED_LEVEL")],
    )
    f = classify_liquidity(ctx, None, NOW)
    assert f.state == "BREAKOUT"
    assert f.bias == "LONG"
    assert f.primary_level_role == "RESISTANCE"


def test_a_prospective_break_agrees_with_a_realized_one_about_the_role():
    """The invariant the absorption arm violated, asserted directly.

    ``_break_bias`` rules that a broken RESISTANCE is LONG and a broken SUPPORT
    SHORT. A PROSPECTIVE break of the same role must say the same thing, or the
    module contradicts itself across two functions and R2 reads the role
    (``mech_directive.py:498-528``) out of a finding whose bias disputes it.
    """
    for price, side, role, bias, implication in (
        (3450.0, "SELL", "RESISTANCE", "LONG", "BULLISH"),
        (3400.0, "BUY", "SUPPORT", "SHORT", "BEARISH"),
    ):
        ctx = _ctx(
            regime="TRANSITIONAL",
            pulling=[_marker(price, implication, side=side, minute=20,
                             marker_state="PULL_UNFILLED")],
            stacking=[_marker(price, implication, side=side, minute=19,
                              marker_state="DEFENDED_LEVEL")],
        )
        f = classify_liquidity(ctx, None, NOW)
        assert (f.primary_level_role, f.bias) == (role, bias)


def test_a_pull_carrying_no_state_is_still_a_prospective_break():
    """A stateless row was written by the four-way sign flip, where every pull
    carried the ``PULL_UNFILLED`` sign and none of them inverted. Excluding it
    would drop a reading that is correct, so the filter names the one bad state
    rather than requiring a good one. This is the opposite default from the
    ``PULLING@`` token in ``bias_tracker``, deliberately: that token needs a
    specific state to mean anything, this scan needs only to drop one.
    """
    ctx = _ctx(
        regime="TRANSITIONAL",
        pulling=[_marker(3450.0, "BULLISH", side="SELL", minute=20)],
        stacking=[_marker(3400.0, "BULLISH", side="BUY", minute=19)],
    )
    assert classify_liquidity(ctx, None, NOW).state == "BREAKOUT"


def test_disagreeing_markers_are_not_a_breakout():
    ctx = _ctx(
        regime="TRANSITIONAL",
        pulling=[_marker(3450.0, "BULLISH", minute=20)],
        stacking=[_marker(3450.0, "BEARISH", minute=19)],
    )
    assert classify_liquidity(ctx, None, NOW).state == "TWO_SIDED"


def test_markers_away_from_a_key_level_are_not_a_breakout():
    """Doctrine 4 speaks of a wall "at a key level"."""
    ctx = _ctx(
        regime="TRANSITIONAL",
        pulling=[_marker(3450.0, "BULLISH", at_key_level=False, minute=20)],
        stacking=[_marker(3400.0, "BULLISH", at_key_level=False, minute=19)],
    )
    assert classify_liquidity(ctx, None, NOW).state == "TWO_SIDED"


def test_neutral_markers_are_not_a_breakout():
    """F16's abstaining states must not reach the directive path.

    Since the five-state mapping the producer emits NEUTRAL for a far stack and
    a far pull, which is doctrine 6 ("do not act on it until price approaches")
    reaching this classifier for the first time. Two NEUTRAL markers AGREE with
    each other on a string comparison, so the only thing stopping a far-book
    breakout declaration is the ``_IMPLICATION_BIAS`` membership test. This pins
    that test: adding NEUTRAL to that dict, or comparing the two markers before
    checking membership, turns this green case back into a BREAKOUT with a
    direction invented from levels price has not approached.

    The consequence is accepted, not accidental: fewer BREAKOUT declarations
    means R7 (``mech_directive.py:580-588``) fires less often.
    """
    ctx = _ctx(
        regime="TRANSITIONAL",
        pulling=[_marker(3450.0, "NEUTRAL", side="SELL", minute=20)],
        stacking=[_marker(3400.0, "NEUTRAL", side="BUY", minute=19)],
    )
    f = classify_liquidity(ctx, None, NOW)
    assert f.state == "TWO_SIDED"
    assert f.bias == "NEUTRAL"


def test_a_neutral_pull_does_not_block_a_directional_one_behind_it():
    """The abstention drops the marker, it does not abort the search.

    ``_prospective_break`` walks pulls newest first. A ``return`` where the
    ``continue`` belongs would let one far pull suppress a real breakout read
    from a nearer marker in the same window, which after F16 is the common case
    rather than a rare one.
    """
    ctx = _ctx(
        regime="TRANSITIONAL",
        pulling=[
            _marker(3450.0, "NEUTRAL", side="SELL", minute=20),
            _marker(3450.0, "BULLISH", side="SELL", minute=19),
        ],
        stacking=[_marker(3400.0, "BULLISH", side="BUY", minute=18)],
    )
    f = classify_liquidity(ctx, None, NOW)
    assert f.state == "BREAKOUT"
    assert f.bias == "LONG"


def test_pulling_alone_is_not_a_breakout():
    ctx = _ctx(regime="TRANSITIONAL",
               pulling=[_marker(3450.0, "BULLISH", minute=20)])
    assert classify_liquidity(ctx, None, NOW).state == "TWO_SIDED"


def test_breakout_imminent_regime_alone_carries_no_direction():
    """``regime`` is book-skew; the spec forbids reading direction from it."""
    f = classify_liquidity(_ctx(regime="BREAKOUT_IMMINENT"), None, NOW)
    assert f.state == "BREAKOUT"
    assert f.bias == "NEUTRAL"
    assert f.primary_level is None
    assert _bias_sign(f) == 0


# ── the realized / prospective boundary ──────────────────────────────────────


def test_a_realized_break_outranks_an_imminent_regime():
    """R7 fires only on BREAKOUT and caps conviction at WEAK — the boundary
    is not cosmetic. A level that has ALREADY given way is realized."""
    ctx = _ctx(regime="BREAKOUT_IMMINENT", sweeps=[_sweep(3410.0, minute=20)])
    assert classify_liquidity(ctx, None, NOW).state == "CONTINUATION"


def test_a_defended_wall_outranks_a_break_at_another_level():
    ctx = _ctx(
        at_levels=[
            _at_level(3400.0, "HELD", "support", minute=5),
            _at_level(3400.0, "HELD", "support", minute=10),
        ],
        sweeps=[_sweep(3455.0, minute=20)],
    )
    f = classify_liquidity(ctx, None, NOW)
    assert f.state == "ABSORPTION_WALL"
    assert f.primary_level == 3400.0


# ── TWO_SIDED and the DEFER path ─────────────────────────────────────────────


@pytest.mark.parametrize("regime", MEASURED_REGIMES)
def test_a_measured_regime_with_no_events_is_two_sided(regime):
    f = classify_liquidity(_ctx(regime=regime), None, NOW)
    if regime == "BREAKOUT_IMMINENT":
        assert f.state == "BREAKOUT"   # that regime IS an event read
        return
    assert f.state == "TWO_SIDED"
    assert f.degraded is False
    assert f.bias == "NEUTRAL"
    assert f.primary_level is None


def test_unknown_regime_with_no_events_defers_rather_than_asserting_balance():
    """TWO_SIDED claims "balanced stacking" — an unwarmed tracker measured none."""
    ctx = _ctx(regime="UNKNOWN")
    ctx["heatmap_key_levels"] = [_key_level(3400.0)]
    f = classify_liquidity(ctx, None, NOW)
    assert f.degraded is True
    assert f.failure_class == "book_regime_unknown"
    assert f.state == DEFER_STATE["liquidity"]
    assert _fstate(f) is None
    assert _bias_sign(f) == 0


def test_missing_regime_field_defers():
    ctx = {"heatmap_key_levels": [_key_level(3400.0)], "heatmap_dynamics": {}}
    f = classify_liquidity(ctx, None, NOW)
    assert f.degraded is True
    assert f.failure_class == "book_regime_unknown"


def test_an_event_state_survives_an_unknown_regime():
    """A tested wall is self-evidencing; it does not need the regime."""
    ctx = _ctx(regime="UNKNOWN", at_levels=[
        _at_level(3400.0, "HELD", minute=5),
        _at_level(3400.0, "HELD", minute=10),
    ])
    assert classify_liquidity(ctx, None, NOW).state == "ABSORPTION_WALL"


def test_absent_book_payload_returns_none():
    assert classify_liquidity({"instrument": "GCZ6"}, None, NOW) is None
    assert classify_liquidity({}, None, NOW) is None
    assert classify_liquidity(None, None, NOW) is None


# ── the bias invariant ───────────────────────────────────────────────────────


_STATE_CASES = {
    "ABSORPTION_WALL": _ctx(at_levels=[
        _at_level(3400.0, "HELD", minute=5), _at_level(3400.0, "HELD", minute=10),
    ]),
    "CONTINUATION": _ctx(sweeps=[_sweep(3410.0, minute=20)]),
    "BREAKOUT": _ctx(regime="TRANSITIONAL",
                     pulling=[_marker(3450.0, "BULLISH", minute=20)],
                     stacking=[_marker(3400.0, "BULLISH", side="BUY", minute=19)]),
    "TWO_SIDED": _ctx(regime="RANGE"),
}


@pytest.mark.parametrize("state", sorted(STATE_ENUMS["liquidity"]))
def test_every_enum_member_is_reachable_and_carries_a_bias(state):
    f = classify_liquidity(copy.deepcopy(_STATE_CASES[state]), None, NOW)
    assert f.state == state
    assert f.state in STATE_ENUMS["liquidity"]
    assert f.degraded is False
    assert f.bias is not None, f"{state} left bias unset — it would cast no vote"
    assert f.bias in {"LONG", "SHORT", "NEUTRAL"}
    assert f.one_line is None


def test_levels_resolve_through_the_production_finding_accessors():
    """``_flevel`` / ``_frole`` are what R2 and invalidation selection call."""
    f = classify_liquidity(copy.deepcopy(_STATE_CASES["ABSORPTION_WALL"]), None, NOW)
    assert _fstate(f) == "ABSORPTION_WALL"
    assert _flevel(f) == 3400.0
    assert _frole(f) == "SUPPORT"


def test_two_sided_publishes_no_level():
    """A neutral book must not feed R2 a level it did not observe.

    Key levels ARE on the context here — a classifier that fell back to the
    nearest / highest-scoring one would hand ``_select_invalidation`` and the
    VP co-location weight a level no absorption event ever tested.
    """
    ctx = _ctx(regime="RANGE", key_levels=[_key_level(3400.0), _key_level(3450.0)])
    f = classify_liquidity(ctx, None, NOW)
    assert f.state == "TWO_SIDED"
    assert _flevel(f) is None
    assert _frole(f) is None


# ── purity ───────────────────────────────────────────────────────────────────


def test_classifier_does_not_mutate_the_context():
    ctx = copy.deepcopy(_STATE_CASES["ABSORPTION_WALL"])
    before = copy.deepcopy(ctx)
    classify_liquidity(ctx, None, NOW)
    assert ctx == before


def test_malformed_rows_are_survivable():
    ctx = _ctx(at_levels=["junk", None, _at_level(3400.0, "HELD", minute=5)],
               sweeps=["junk"], pulling=["junk"], stacking=[None])
    assert classify_liquidity(ctx, None, NOW).state == "TWO_SIDED"
