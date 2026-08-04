"""Phase 2 — mechanical ``large_trades`` classifier.

Assertions are resolved through the production path wherever one exists:

* every ``recent_alerts`` / ``recent_followthroughs`` row is built by
  ``LargeTradeTracker._alert_to_dict`` / ``._followthrough_to_dict`` from a real
  ``LargeTradeAlert`` / ``LargeTradeFollowThroughAlert``, so a renamed or dropped
  field breaks these tests instead of silently starving the classifier;
* the ``level_outcome`` vocabulary is pinned against ``LiquidityHeatmap``'s own
  outcome ladder;
* every non-DEFER state is asserted to carry a ``bias``.

Two things this file is built around:

* **CLIMAX is unreachable by design** (no session size distribution reaches
  ``ctx``). That is pinned exhaustively, not anecdotally.
* **``DEFER_STATE["large_trades"]`` IS "NEUTRAL"**, and NEUTRAL is also a genuine
  computed measurement. ``state`` alone therefore proves nothing — every DEFER
  assertion here carries ``degraded`` and a distinct ``failure_class``, and the
  amendment to feasibility audit §6 (an unadjudicable print DEFERS, it does not
  collapse into NEUTRAL) gets its own section.
"""

from __future__ import annotations

import copy
import inspect
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.ai.mech_dimensions import classify_large_trades
from booksmart.ai.mech_directive import _flevel, _fstate
from booksmart.ai.specialists.contract import DEFER_STATE, STATE_ENUMS
from booksmart.ai.specialists.fusion import _bias_sign
from booksmart.core.types import Side
from booksmart.indicators.large_trades.tracker import LargeTradeTracker
from booksmart.indicators.large_trades.types import (
    LargeTradeAlert,
    LargeTradeFollowThroughAlert,
)

NOW = datetime(2026, 8, 4, 12, 0, 0, tzinfo=timezone.utc)


def _alert(*, side="BUY", price=3400.0, minute=0, trade_id="t1", volume=40):
    """A ``recent_alerts`` row built by the PRODUCTION serialiser."""
    return LargeTradeTracker._alert_to_dict(
        LargeTradeAlert(
            instrument="GCZ6",
            alert_timestamp=NOW - timedelta(minutes=10 - minute),
            threshold_contracts=20,
            trade_volume=volume,
            side=Side(side),
            price=price,
            trade_id=trade_id,
        )
    )


def _followthrough(*, side="BUY", trade_id="t1", minute=0):
    """A ``recent_followthroughs`` row built by the PRODUCTION serialiser."""
    return LargeTradeTracker._followthrough_to_dict(
        LargeTradeFollowThroughAlert(
            instrument="GCZ6",
            side=Side(side),
            stage="1m",
            window_start=NOW - timedelta(minutes=11 - minute),
            window_end=NOW - timedelta(minutes=10 - minute),
            triggered_at=NOW - timedelta(minutes=10 - minute),
            threshold=100,
            volume_total=180,
            opposite_volume_total=20,
            net_volume=160,
            contributing_trades=9,
            originating_trade_id=trade_id,
        )
    )


def _at_level(zone, outcome, role="resistance", *, minute=0, price_level=None):
    """An ``absorption_at_levels`` row (``heatmap.py:612-639`` shape)."""
    return {
        "price_level": zone if price_level is None else price_level,
        "side": "BUY",
        "level_role": role,
        "level_price_zone": zone,
        "level_swept": outcome == "BROKEN",
        "level_outcome": outcome,
        "outcome": "HELD",
        "timestamp": (NOW - timedelta(minutes=10 - minute)).isoformat(),
    }


def _key_level(zone, width=1.0):
    return {
        "price_zone": zone,
        "bucket_start": zone - width / 2,
        "bucket_end": zone + width / 2,
        "role": "resistance",
        "above_price": True,
        "score": 100.0,
    }


def _ctx(*, alerts=None, followthroughs=None, at_levels=None, key_levels=None):
    ctx: dict = {
        "instrument": "GCZ6",
        "large_trades": {
            "threshold_contracts": 20,
            "recent_alerts": [] if alerts is None else alerts,
            "recent_followthroughs": [] if followthroughs is None else followthroughs,
        },
    }
    if at_levels is not None:
        ctx["absorption_at_levels"] = at_levels
    if key_levels is not None:
        ctx["heatmap_key_levels"] = key_levels
    return ctx


# ── the vocabularies are the producers' own ──────────────────────────────────


def test_alert_rows_carry_the_fields_the_classifier_joins_on():
    """Pin: ``side`` / ``price`` / ``trade_id`` / ``alert_timestamp`` are real."""
    row = _alert()
    for field in ("side", "price", "trade_id", "alert_timestamp"):
        assert field in row, field
    assert row["side"] == "BUY"
    assert _followthrough()["originating_trade_id"] == "t1"


def test_level_outcome_labels_are_the_producer_s_own():
    from booksmart.indicators.liquidity.heatmap import LiquidityHeatmap

    src = inspect.getsource(LiquidityHeatmap.get_absorption_at_levels)
    for label in ("HELD", "BROKEN", "UNKNOWN"):
        assert f'level_outcome = "{label}"' in src


# ── NEUTRAL — the only genuine no-print measurement ───────────────────────────


def test_no_recent_alerts_is_a_measured_neutral():
    f = classify_large_trades(_ctx(), None, NOW)

    assert f is not None
    assert f.specialist_key == "large_trades"
    assert f.state == "NEUTRAL"
    assert f.degraded is False, "an empty tape IS a measurement, not a DEFER"
    assert f.failure_class is None
    assert f.bias == "NEUTRAL"
    assert f.one_line is None
    # The contract emits no PRIMARY_LEVEL and the spec forbids naming a level.
    assert f.primary_level is None
    assert f.primary_level_role is None


def test_a_missing_recent_alerts_key_is_still_a_measured_neutral():
    ctx = _ctx()
    del ctx["large_trades"]["recent_alerts"]
    f = classify_large_trades(ctx, None, NOW)
    assert f.state == "NEUTRAL"
    assert f.degraded is False


# ── CONTINUATION — fired follow-through into a level that broke ──────────────


@pytest.mark.parametrize(
    ("side", "role", "expected_bias"),
    [("BUY", "resistance", "LONG"), ("SELL", "support", "SHORT")],
)
def test_followthrough_into_a_broken_opposing_level_is_continuation(
    side, role, expected_bias
):
    f = classify_large_trades(
        _ctx(
            alerts=[_alert(side=side, price=3400.0)],
            followthroughs=[_followthrough(side=side)],
            at_levels=[_at_level(3400.0, "BROKEN", role=role)],
        ),
        None,
        NOW,
    )

    assert f.state == "CONTINUATION"
    assert f.degraded is False
    assert f.bias == expected_bias
    assert _bias_sign(f) == (1 if expected_bias == "LONG" else -1)


def test_a_broken_level_without_a_fired_followthrough_is_not_continuation():
    """The spec makes the fired follow-through mandatory, not corroborative."""
    f = classify_large_trades(
        _ctx(
            alerts=[_alert()],
            followthroughs=[],
            at_levels=[_at_level(3400.0, "BROKEN")],
        ),
        None,
        NOW,
    )

    assert f.state != "CONTINUATION"
    assert f.degraded is True
    assert f.failure_class == "broken_without_followthrough"


def test_a_followthrough_for_a_different_print_does_not_count():
    """The join is on ``originating_trade_id``, not on side or recency."""
    f = classify_large_trades(
        _ctx(
            alerts=[_alert(trade_id="t1")],
            followthroughs=[_followthrough(trade_id="t-other")],
            at_levels=[_at_level(3400.0, "BROKEN")],
        ),
        None,
        NOW,
    )
    assert f.state != "CONTINUATION"
    assert f.degraded is True


def test_a_print_without_a_trade_id_cannot_match_a_followthrough():
    f = classify_large_trades(
        _ctx(
            alerts=[_alert(trade_id="")],
            followthroughs=[_followthrough(trade_id="")],
            at_levels=[_at_level(3400.0, "BROKEN")],
        ),
        None,
        NOW,
    )
    assert f.state != "CONTINUATION"


def test_a_broken_level_the_print_never_contested_is_not_continuation():
    """A BUY print is opposed by RESISTANCE; a broken SUPPORT below is not its level."""
    f = classify_large_trades(
        _ctx(
            alerts=[_alert(side="BUY")],
            followthroughs=[_followthrough(side="BUY")],
            at_levels=[_at_level(3400.0, "BROKEN", role="support")],
        ),
        None,
        NOW,
    )
    assert f.state != "CONTINUATION"
    assert f.degraded is True
    assert f.failure_class == "absorption_level_unmatched"


# ── ABSORBED — the level held, so the print's side is the LOSING side ────────


@pytest.mark.parametrize(
    ("side", "role", "expected_bias"),
    [("BUY", "resistance", "SHORT"), ("SELL", "support", "LONG")],
)
def test_a_held_opposing_level_absorbs_the_print_and_inverts_the_bias(
    side, role, expected_bias
):
    f = classify_large_trades(
        _ctx(
            alerts=[_alert(side=side)],
            at_levels=[_at_level(3400.0, "HELD", role=role)],
        ),
        None,
        NOW,
    )

    assert f.state == "ABSORBED"
    assert f.degraded is False
    assert f.bias == expected_bias, "the aggressor is the losing side"
    assert _bias_sign(f) == (1 if expected_bias == "LONG" else -1)


def test_absorbed_bias_is_the_opposite_of_the_continuation_bias():
    """Pin the inversion against its own mirror rather than a typed constant."""
    absorbed = classify_large_trades(
        _ctx(alerts=[_alert(side="BUY")], at_levels=[_at_level(3400.0, "HELD")]),
        None,
        NOW,
    )
    continued = classify_large_trades(
        _ctx(
            alerts=[_alert(side="BUY")],
            followthroughs=[_followthrough()],
            at_levels=[_at_level(3400.0, "BROKEN")],
        ),
        None,
        NOW,
    )
    assert absorbed.state == "ABSORBED" and continued.state == "CONTINUATION"
    assert _bias_sign(absorbed) == -_bias_sign(continued)


def test_absorbed_still_raises_the_reversal_gate_counter():
    """The stated cost bound for dropping CLIMAX: ABSORBED covers the same key.

    Resolved through ``mech_directive._fstate``, the accessor the reversal gate
    (``mech_directive.py:441``) actually calls.
    """
    f = classify_large_trades(
        _ctx(alerts=[_alert()], at_levels=[_at_level(3400.0, "HELD")]), None, NOW
    )
    assert _fstate(f) in {"ABSORBED", "CLIMAX"}


def test_a_held_level_is_matched_through_the_heatmap_bucket():
    """The price join uses the producer's own bucket, not an invented tolerance."""
    f = classify_large_trades(
        _ctx(
            alerts=[_alert(price=3400.3)],
            at_levels=[_at_level(3400.0, "HELD")],
            key_levels=[_key_level(3400.0, width=1.0)],
        ),
        None,
        NOW,
    )
    assert f.state == "ABSORBED"


def test_a_price_outside_the_bucket_is_not_the_same_level():
    f = classify_large_trades(
        _ctx(
            alerts=[_alert(price=3406.0)],
            at_levels=[_at_level(3400.0, "HELD")],
            key_levels=[_key_level(3400.0, width=1.0)],
        ),
        None,
        NOW,
    )
    assert f.state != "ABSORBED"
    assert f.degraded is True
    assert f.failure_class == "absorption_level_unmatched"


def test_the_absorption_events_own_price_also_matches_the_print():
    f = classify_large_trades(
        _ctx(
            alerts=[_alert(price=3401.7)],
            at_levels=[_at_level(3400.0, "HELD", price_level=3401.7)],
        ),
        None,
        NOW,
    )
    assert f.state == "ABSORBED"


def test_the_latest_print_is_the_one_adjudicated():
    """Older prints do not decide the STATE — the current footprint does."""
    f = classify_large_trades(
        _ctx(
            alerts=[
                _alert(side="SELL", price=3390.0, minute=0, trade_id="old"),
                _alert(side="BUY", price=3400.0, minute=5, trade_id="new"),
            ],
            at_levels=[
                _at_level(3390.0, "HELD", role="support"),
                _at_level(3400.0, "HELD", role="resistance"),
            ],
        ),
        None,
        NOW,
    )
    assert f.state == "ABSORBED"
    assert f.bias == "SHORT", "the BUY print at 3400 is the latest, not the SELL"


# ── TWO_SIDED — contested tape, no net follow-through ────────────────────────


def test_both_sides_with_no_followthrough_is_two_sided():
    f = classify_large_trades(
        _ctx(
            alerts=[
                _alert(side="BUY", trade_id="a", minute=0),
                _alert(side="SELL", trade_id="b", minute=3),
            ],
            followthroughs=[],
        ),
        None,
        NOW,
    )

    assert f.state == "TWO_SIDED"
    assert f.degraded is False
    assert f.bias == "NEUTRAL"
    assert _bias_sign(f) == 0


def test_two_sided_needs_no_book_cross_input():
    """It is the state that still fires when ``absorption_at_levels`` is absent."""
    ctx = _ctx(
        alerts=[_alert(side="BUY", trade_id="a"), _alert(side="SELL", trade_id="b")]
    )
    assert "absorption_at_levels" not in ctx
    assert classify_large_trades(ctx, None, NOW).state == "TWO_SIDED"


def test_a_fired_followthrough_disqualifies_two_sided():
    f = classify_large_trades(
        _ctx(
            alerts=[
                _alert(side="BUY", trade_id="a", minute=0),
                _alert(side="SELL", trade_id="b", minute=3),
            ],
            followthroughs=[_followthrough(side="SELL", trade_id="b")],
        ),
        None,
        NOW,
    )
    assert f.state != "TWO_SIDED"
    assert f.degraded is True


def test_a_one_sided_tape_is_not_two_sided():
    f = classify_large_trades(
        _ctx(alerts=[_alert(side="BUY", trade_id="a"), _alert(side="BUY", trade_id="b")]),
        None,
        NOW,
    )
    assert f.state != "TWO_SIDED"
    assert f.degraded is True


def test_absorbed_outranks_two_sided():
    """The specific read of the latest print beats the residual contest read."""
    f = classify_large_trades(
        _ctx(
            alerts=[
                _alert(side="SELL", trade_id="a", minute=0),
                _alert(side="BUY", trade_id="b", minute=4),
            ],
            at_levels=[_at_level(3400.0, "HELD", role="resistance")],
        ),
        None,
        NOW,
    )
    assert f.state == "ABSORBED"


# ── the audit §6 amendment: an unadjudicable print DEFERS ────────────────────


def test_a_live_print_with_no_absorption_input_defers_rather_than_claiming_neutral():
    """The amendment. NEUTRAL here would ASSERT "no qualifying large prints".

    The evidence line for NEUTRAL (``mech_directive.py:156-158``) is a
    measurement claim, and one qualifying print demonstrably fired.
    """
    ctx = _ctx(alerts=[_alert()])
    assert "absorption_at_levels" not in ctx

    f = classify_large_trades(ctx, None, NOW)

    assert f.degraded is True
    assert f.failure_class == "absorption_at_levels_absent"
    assert f.state == DEFER_STATE["large_trades"]
    assert _bias_sign(f) == 0


def test_an_empty_absorption_list_defers_the_same_way():
    f = classify_large_trades(_ctx(alerts=[_alert()], at_levels=[]), None, NOW)
    assert f.degraded is True
    assert f.failure_class == "absorption_at_levels_absent"


def test_an_unknown_level_outcome_defers_rather_than_deciding():
    """UNKNOWN is the producer saying its own verdict is unreliable."""
    f = classify_large_trades(
        _ctx(alerts=[_alert()], at_levels=[_at_level(3400.0, "UNKNOWN")]), None, NOW
    )
    assert f.degraded is True
    assert f.failure_class == "absorption_outcome_unknown"


def test_a_row_with_no_verdict_defers():
    row = _at_level(3400.0, "HELD")
    del row["level_outcome"]
    f = classify_large_trades(_ctx(alerts=[_alert()], at_levels=[row]), None, NOW)
    assert f.degraded is True
    assert f.failure_class == "absorption_outcome_unknown"


@pytest.mark.parametrize(
    "over", [{"side": None}, {"side": "UNKNOWN"}, {"price": None}, {"price": "3400"}]
)
def test_an_unusable_alert_row_defers(over):
    alert = _alert()
    alert.update(over)
    f = classify_large_trades(_ctx(alerts=[alert]), None, NOW)
    assert f.degraded is True
    assert f.failure_class == "alert_fields_missing"


def test_every_defer_reason_is_individually_labelled():
    """Distinct causes must stay distinguishable downstream."""
    classes = set()
    for ctx in (
        _ctx(alerts=[_alert()]),
        _ctx(alerts=[_alert()], at_levels=[_at_level(3500.0, "HELD")]),
        _ctx(alerts=[_alert()], at_levels=[_at_level(3400.0, "BROKEN")]),
        _ctx(alerts=[_alert()], at_levels=[_at_level(3400.0, "UNKNOWN")]),
    ):
        f = classify_large_trades(ctx, None, NOW)
        assert f.degraded is True
        classes.add(f.failure_class)
    assert len(classes) == 4, classes


# ── the DEFER aliasing trap ──────────────────────────────────────────────────


def test_defer_neutral_and_measured_neutral_are_only_told_apart_by_degraded():
    """``DEFER_STATE["large_trades"] == "NEUTRAL"``, the computed state too.

    A test asserting only ``state == DEFER_STATE["large_trades"]`` passes on BOTH
    findings below — which is exactly how a mutant that deleted the amendment
    (deferring vs claiming a measured NEUTRAL) could survive.
    """
    measured = classify_large_trades(_ctx(), None, NOW)
    deferred = classify_large_trades(_ctx(alerts=[_alert()]), None, NOW)

    assert measured.state == deferred.state == DEFER_STATE["large_trades"] == "NEUTRAL"
    assert _bias_sign(measured) == _bias_sign(deferred) == 0

    assert measured.degraded is False and deferred.degraded is True
    assert measured.failure_class is None
    assert deferred.failure_class == "absorption_at_levels_absent"
    # The decision path reads them differently: _fstate erases the degraded one.
    assert _fstate(measured) == "NEUTRAL"
    assert _fstate(deferred) is None


# ── CLIMAX is unreachable, exhaustively ──────────────────────────────────────


def test_climax_is_in_the_enum_so_the_next_test_is_not_vacuous():
    assert "CLIMAX" in STATE_ENUMS["large_trades"]


@pytest.mark.parametrize("volume", [20, 200, 5000, 100_000])
@pytest.mark.parametrize("side", ["BUY", "SELL"])
@pytest.mark.parametrize("outcome", ["HELD", "BROKEN", "UNKNOWN"])
@pytest.mark.parametrize("with_ft", [True, False])
def test_climax_is_never_emitted(volume, side, outcome, with_ft):
    """No print size, however extreme, can reach CLIMAX. It needs a distribution."""
    role = "resistance" if side == "BUY" else "support"
    f = classify_large_trades(
        _ctx(
            alerts=[_alert(side=side, volume=volume)],
            followthroughs=[_followthrough(side=side)] if with_ft else [],
            at_levels=[_at_level(3400.0, outcome, role=role)],
        ),
        None,
        NOW,
    )
    assert f.state != "CLIMAX"
    assert f.state in {"CONTINUATION", "ABSORBED", "TWO_SIDED", "NEUTRAL"}


def test_a_huge_print_is_not_more_climactic_than_a_threshold_one():
    """``threshold_contracts`` is absolute and unnormalised — size decides nothing."""
    small = classify_large_trades(
        _ctx(alerts=[_alert(volume=20)], at_levels=[_at_level(3400.0, "HELD")]),
        None,
        NOW,
    )
    huge = classify_large_trades(
        _ctx(alerts=[_alert(volume=100_000)], at_levels=[_at_level(3400.0, "HELD")]),
        None,
        NOW,
    )
    assert small == huge


def test_the_squeeze_watch_disjunction_is_still_armed_by_absorbed():
    """Stated cost bound: ``_squeeze_watch`` tests {ABSORBED, CLIMAX} as one arm."""
    from booksmart.ai.mech_directive import _TREND_DOWN, _squeeze_watch

    f = classify_large_trades(
        _ctx(alerts=[_alert()], at_levels=[_at_level(3400.0, "HELD")]), None, NOW
    )
    armed = _squeeze_watch(
        pt=sorted(_TREND_DOWN)[0],
        large_state=_fstate(f),
        svi_state=None,
        carry=None,
    )
    assert armed == "LONG"


# ── the bias invariant ───────────────────────────────────────────────────────


def test_bias_is_populated_for_every_non_defer_state():
    """No non-DEFER Finding may leave ``bias`` None — it would cast no vote."""
    cases = {
        "NEUTRAL": _ctx(),
        "TWO_SIDED": _ctx(
            alerts=[_alert(side="BUY", trade_id="a"), _alert(side="SELL", trade_id="b")]
        ),
        "ABSORBED": _ctx(alerts=[_alert()], at_levels=[_at_level(3400.0, "HELD")]),
        "CONTINUATION": _ctx(
            alerts=[_alert()],
            followthroughs=[_followthrough()],
            at_levels=[_at_level(3400.0, "BROKEN")],
        ),
    }
    for state, ctx in cases.items():
        f = classify_large_trades(ctx, None, NOW)
        assert f.state == state, f"{state} unreachable — the fixture is wrong"
        assert f.degraded is False
        assert f.bias is not None, f"{state} left bias unset"
        assert f.bias in {"LONG", "SHORT", "NEUTRAL"}


def test_every_emittable_state_is_reachable_and_climax_is_not():
    reachable = {
        classify_large_trades(ctx, None, NOW).state
        for ctx in (
            _ctx(),
            _ctx(alerts=[_alert(side="BUY", trade_id="a"),
                         _alert(side="SELL", trade_id="b")]),
            _ctx(alerts=[_alert()], at_levels=[_at_level(3400.0, "HELD")]),
            _ctx(alerts=[_alert()], followthroughs=[_followthrough()],
                 at_levels=[_at_level(3400.0, "BROKEN")]),
        )
    }
    assert reachable == STATE_ENUMS["large_trades"] - {"CLIMAX"}


def test_no_level_is_ever_published():
    for ctx in (
        _ctx(alerts=[_alert()], at_levels=[_at_level(3400.0, "HELD")]),
        _ctx(alerts=[_alert()], followthroughs=[_followthrough()],
             at_levels=[_at_level(3400.0, "BROKEN")]),
    ):
        f = classify_large_trades(ctx, None, NOW)
        assert _flevel(f) is None
        assert f.primary_level_role is None


# ── absence / purity ─────────────────────────────────────────────────────────


def test_absent_large_trades_key_returns_none_not_a_finding():
    assert classify_large_trades({"instrument": "GCZ6"}, None, NOW) is None
    assert classify_large_trades({"large_trades": None}, None, NOW) is None
    assert classify_large_trades({"large_trades": []}, None, NOW) is None
    assert classify_large_trades(None, None, NOW) is None


def test_classifier_does_not_mutate_the_context():
    ctx = _ctx(
        alerts=[_alert()],
        followthroughs=[_followthrough()],
        at_levels=[_at_level(3400.0, "BROKEN")],
        key_levels=[_key_level(3400.0)],
    )
    before = copy.deepcopy(ctx)
    classify_large_trades(ctx, None, NOW)
    assert ctx == before


def test_ladder_and_now_are_not_read():
    ctx = _ctx(alerts=[_alert()], at_levels=[_at_level(3400.0, "HELD")])
    assert classify_large_trades(ctx, None, NOW) == classify_large_trades(
        ctx, {"15m": {"range_points": 999.0}}, None
    )


def test_malformed_rows_are_survivable():
    ctx = _ctx(alerts=[_alert()], at_levels=[_at_level(3400.0, "HELD")])
    ctx["large_trades"]["recent_alerts"].insert(0, "not-a-dict")
    ctx["large_trades"]["recent_followthroughs"] = ["junk", None]
    ctx["absorption_at_levels"].append(None)
    ctx["heatmap_key_levels"] = ["junk"]

    f = classify_large_trades(ctx, None, NOW)
    assert f.state == "ABSORBED"
    assert f.state in STATE_ENUMS["large_trades"]
