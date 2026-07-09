"""P4 — the VALUE_REJECT trigger on both signal sides.

- ``bias_tracker.evaluate_trigger`` fires ``VALUE_REJECT:{ABOVE|BELOW}@{VAH|VAL}``
  only on a fresh (<=660s) ``VALUE_REJECT_CONFIRMED`` whose role matches the
  direction (ABOVE->resistance, BELOW->support); the ``@VAH/@VAL`` alias is
  documentary (no numeric price match).
- ``_eval_value_accept`` yields to a fresh reject at the same edge (reject wins).
- ``trigger.extract_trigger`` emits the ``VALUE_REJECT@PRICE`` token and ranks it
  above a standing ``SQUEEZE_SETUP`` annotation.

Both sides operate purely on the Phase-C context contract
(``ctx["level_reaction"]["last_confirmation"]`` is a plain dict).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from booksmart.signals import bias_tracker as bt
from booksmart.signals.trigger import extract_trigger


def _iso(age_seconds: float) -> str:
    return (datetime.now(timezone.utc) - timedelta(seconds=age_seconds)).isoformat()


def _reject_ctx(role: str, price: float = 2352.0, age_seconds: float = 20.0, **extra) -> dict:
    ctx = {
        "level_reaction": {
            "last_confirmation": {
                "scenario": "VALUE_REJECT_CONFIRMED",
                "price": price,
                "role": role,
                "tier": "C",
                "timestamp": _iso(age_seconds),
                "confidence": 0.6,
                "flow_regime": "TRENDING_LONG",
                "evidence": {"signed_flow": -40, "flow_regime": "TRENDING_LONG"},
            }
        }
    }
    ctx.update(extra)
    return ctx


# ── parse ────────────────────────────────────────────────────────────────────


def test_parse_value_reject_token_shape() -> None:
    t = bt.parse_trigger("VALUE_REJECT:ABOVE@VAH")
    assert t is not None
    assert t.type == "VALUE_REJECT"
    assert t.value == "ABOVE"
    assert t.price is None  # VAH alias never becomes a numeric price


# ── evaluate_trigger (consume side) ──────────────────────────────────────────


def test_value_reject_above_fires_on_fresh_resistance_reject() -> None:
    t = bt.parse_trigger("VALUE_REJECT:ABOVE@VAH")
    assert bt.evaluate_trigger(t, _reject_ctx("resistance")) is True


def test_value_reject_below_fires_on_fresh_support_reject() -> None:
    t = bt.parse_trigger("VALUE_REJECT:BELOW@VAL")
    assert bt.evaluate_trigger(t, _reject_ctx("support")) is True


def test_value_reject_role_must_match_direction() -> None:
    # ABOVE (resistance) token must NOT fire on a support-edge reject.
    t = bt.parse_trigger("VALUE_REJECT:ABOVE@VAH")
    assert bt.evaluate_trigger(t, _reject_ctx("support")) is False


def test_value_reject_stale_is_not_fired() -> None:
    t = bt.parse_trigger("VALUE_REJECT:ABOVE@VAH")
    # Beyond the widened bias-flip recency window (660s); age 400 is now fresh.
    assert bt.evaluate_trigger(t, _reject_ctx("resistance", age_seconds=700)) is False


def test_value_reject_scenario_must_match() -> None:
    # A fresh S1 confirmation does not satisfy a VALUE_REJECT token.
    t = bt.parse_trigger("VALUE_REJECT:ABOVE@VAH")
    ctx = {
        "level_reaction": {
            "last_confirmation": {
                "scenario": "S1_CONFIRMED",
                "price": 2352.0,
                "role": "resistance",
                "timestamp": _iso(20),
            }
        }
    }
    assert bt.evaluate_trigger(t, ctx) is False


def test_value_reject_malformed_direction_not_fired() -> None:
    # "VALUE_REJECT@VAH" (no :ABOVE) stashes VAH into value → unknown direction.
    t = bt.parse_trigger("VALUE_REJECT@VAH")
    assert t.value == "VAH"
    assert bt.evaluate_trigger(t, _reject_ctx("resistance")) is False


def test_value_reject_missing_is_not_fired() -> None:
    t = bt.parse_trigger("VALUE_REJECT:ABOVE@VAH")
    assert bt.evaluate_trigger(t, {}) is False
    assert bt.evaluate_trigger(t, {"level_reaction": {}}) is False
    assert bt.evaluate_trigger(t, {"level_reaction": {"last_confirmation": {}}}) is False


# ── mutual exclusion: reject wins over accept ────────────────────────────────


def _accept_base_ctx() -> dict:
    # price 2360 > VAH 2352 ⇒ VALUE_ACCEPT:ABOVE would otherwise fire.
    return {
        "delta": {"last_price": 2360.0},
        "volume_profile": {"value_area_high": 2352.0, "value_area_low": 2340.0},
    }


def test_value_accept_fires_without_reject() -> None:
    t = bt.parse_trigger("VALUE_ACCEPT:ABOVE@VAH")
    assert bt.evaluate_trigger(t, _accept_base_ctx()) is True


def test_value_accept_yields_to_fresh_reject_at_edge() -> None:
    t = bt.parse_trigger("VALUE_ACCEPT:ABOVE@VAH")
    ctx = _reject_ctx("resistance", **_accept_base_ctx())
    assert bt.evaluate_trigger(t, ctx) is False


def test_value_accept_unaffected_by_stale_reject() -> None:
    t = bt.parse_trigger("VALUE_ACCEPT:ABOVE@VAH")
    # Reject must be older than the widened 660s window to leave accept unblocked.
    ctx = _reject_ctx("resistance", age_seconds=700, **_accept_base_ctx())
    assert bt.evaluate_trigger(t, ctx) is True


def test_value_accept_unaffected_by_opposite_edge_reject() -> None:
    # A support-edge reject must not block an ABOVE (resistance-edge) accept.
    t = bt.parse_trigger("VALUE_ACCEPT:ABOVE@VAH")
    ctx = _reject_ctx("support", **_accept_base_ctx())
    assert bt.evaluate_trigger(t, ctx) is True


# ── extract_trigger (emit side) ──────────────────────────────────────────────


def test_extract_trigger_emits_value_reject_token() -> None:
    token = extract_trigger(_reject_ctx("resistance", price=2352.0, age_seconds=20))
    assert token is not None
    assert "VALUE_REJECT@2352.0" in token


def test_extract_trigger_value_reject_stale_emits_nothing() -> None:
    assert extract_trigger(_reject_ctx("resistance", age_seconds=400)) is None


def test_value_reject_outranks_squeeze_setup() -> None:
    token = extract_trigger(_reject_ctx("resistance"), squeeze_watch="LONG")
    assert token is not None
    parts = token.split(" + ")
    assert any(p.startswith("VALUE_REJECT") for p in parts)
    assert any(p.startswith("SQUEEZE_SETUP") for p in parts)
    vr = next(i for i, p in enumerate(parts) if p.startswith("VALUE_REJECT"))
    sq = next(i for i, p in enumerate(parts) if p.startswith("SQUEEZE_SETUP"))
    assert vr < sq  # the fresh reject event outranks the standing squeeze setup
