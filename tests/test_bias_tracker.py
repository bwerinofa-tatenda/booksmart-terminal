"""Tests for ``signals.bias_tracker`` — the structural-bias tracker that backs
the micro skill's GATE-1 ``<bias_status>`` input (CRB overhaul, Contracts 1/2/5).

Covers:
- ``parse_brief_directive`` on a well-formed ``<brief_directive>`` block and on
  malformed / missing blocks (a present-but-broken block must be ``malformed``,
  never silently fabricate a directive).
- ``evaluate_trigger`` for the trigger TYPEs the brief actually emits.
- ``evaluate_bias_status`` returning HOLDS / FLIPPED:<bias> /
  INVALIDATED_AMBIGUOUS across the SVI_REGIME, ABSORPTION_BROKEN, DELTA_FLIP and
  VALUE_ACCEPT triggers.

The field names below mirror what ``ai.prompt_builder`` actually emits for each
context section (e.g. ``absorption_at_levels[*].level_price_zone`` /
``level_role`` / ``outcome``; ``heatmap_dynamics.active_stacking``;
``delta.timeframes[*].delta``; ``volume_profile.value_area_high/low``).
"""

from __future__ import annotations

import logging

from booksmart.signals import bias_tracker as bt
from booksmart.signals.bias_tracker import BiasStatus, ParsedBrief

# ---------------------------------------------------------------------------
# Directive parsing (Contract 1)
# ---------------------------------------------------------------------------


_WELL_FORMED_DIRECTIVE = """<brief_directive>
regime: CONTINUATION
bias: LONG
conviction: STRONG
primary_p: 0.62
dimensions_aligned: 3
invalidation: ABSORPTION_HELD@3310.5#resistance
alternatives:
- bias: SHORT; p: 0.25; activation: SVI_REGIME:TRENDING_SHORT
- bias: NEUTRAL; p: 0.13; activation: SVI_REGIME:CHOPPY
</brief_directive>

## PRIMARY HYPOTHESIS
GC one-time-framing higher; flow initiative-buy.
"""


def test_parse_brief_directive_well_formed():
    parsed = bt.parse_brief_directive(_WELL_FORMED_DIRECTIVE)

    assert parsed is not None
    assert parsed.malformed is False
    assert parsed.regime == "CONTINUATION"
    assert parsed.bias == "LONG"
    assert parsed.conviction == "STRONG"
    assert parsed.primary_p == 0.62
    assert parsed.dimensions_aligned == 3

    # Invalidation parses into a Trigger with price + role.
    assert parsed.invalidation is not None
    assert parsed.invalidation.type == "ABSORPTION_HELD"
    assert parsed.invalidation.price == 3310.5
    assert parsed.invalidation.role == "resistance"

    # Both alternatives parse, with their activation triggers.
    assert len(parsed.alternatives) == 2
    short_alt, neutral_alt = parsed.alternatives
    assert short_alt.bias == "SHORT"
    assert short_alt.p == 0.25
    assert short_alt.activation is not None
    assert short_alt.activation.type == "SVI_REGIME"
    assert short_alt.activation.value == "TRENDING_SHORT"
    assert neutral_alt.bias == "NEUTRAL"
    assert neutral_alt.activation.type == "SVI_REGIME"
    assert neutral_alt.activation.value == "CHOPPY"


def test_parse_brief_directive_missing_block_returns_none():
    # No <brief_directive> block at all → None (distinct from malformed).
    assert bt.parse_brief_directive("## PRIMARY HYPOTHESIS\nbody, no directive") is None
    assert bt.parse_brief_directive("") is None
    assert bt.parse_brief_directive(None) is None


def test_parse_brief_directive_malformed_block_flags_not_fabricates():
    # Block present but missing the required scalars (no conviction/primary_p)
    # → malformed=True, and the consumers treat it like a missing directive.
    malformed_text = """<brief_directive>
regime: CONTINUATION
bias: LONG
</brief_directive>"""
    parsed = bt.parse_brief_directive(malformed_text)

    assert parsed is not None
    assert parsed.malformed is True
    # raw is preserved for diagnostics; no fabricated bias/conviction leaks.
    assert "<brief_directive>" in parsed.raw


def test_parse_brief_directive_non_numeric_primary_p_is_malformed():
    # A present block whose primary_p cannot parse as float must be malformed,
    # never silently coerced.
    bad_p = """<brief_directive>
regime: BALANCE
bias: NEUTRAL
conviction: WAIT
primary_p: not-a-number
</brief_directive>"""
    parsed = bt.parse_brief_directive(bad_p)
    assert parsed is not None
    assert parsed.malformed is True


def test_parse_brief_directive_invalid_bias_is_malformed():
    invalid_bias = _WELL_FORMED_DIRECTIVE.replace("bias: LONG", "bias: WAIT", 1)
    parsed = bt.parse_brief_directive(invalid_bias)

    assert parsed is not None
    assert parsed.malformed is True


def test_parse_brief_directive_off_vocabulary_conviction_warns(caplog):
    # S44: an out-of-vocabulary conviction token must be LOUD, not silent. "HIGH" is
    # the literal token that hid S42 — emission's conv_mult was keyed HIGH/MEDIUM/LOW
    # against a STRONG/MODERATE/WEAK/WAIT vocabulary, so every brief silently took the
    # WEAK-equivalent default with no log, no metric and no failing test.
    drifted = _WELL_FORMED_DIRECTIVE.replace("conviction: STRONG", "conviction: HIGH", 1)
    with caplog.at_level(logging.WARNING, logger="booksmart.signals.bias_tracker"):
        parsed = bt.parse_brief_directive(drifted)

    assert parsed is not None
    # NOT malformed and passed through verbatim: bias tracking is unchanged, the
    # warning is the whole behaviour change.
    assert parsed.malformed is False
    assert parsed.conviction == "HIGH"
    assert parsed.bias == "LONG"
    warnings = [r for r in caplog.records if r.levelno >= logging.WARNING]
    assert warnings, "off-vocabulary conviction must emit a warning"
    assert "HIGH" in warnings[0].getMessage()


def test_parse_brief_directive_known_conviction_does_not_warn(caplog):
    # Every §1.4 tier (skills/*/market_macro.md) parses silently — a warning on a
    # legitimate token would fire on every cycle and train the operator to ignore it.
    for tier in ("STRONG", "MODERATE", "WEAK", "WAIT"):
        caplog.clear()
        text = _WELL_FORMED_DIRECTIVE.replace("conviction: STRONG", f"conviction: {tier}", 1)
        with caplog.at_level(logging.WARNING, logger="booksmart.signals.bias_tracker"):
            parsed = bt.parse_brief_directive(text)
        assert parsed is not None and parsed.conviction == tier
        assert [r for r in caplog.records if r.levelno >= logging.WARNING] == []


# ---------------------------------------------------------------------------
# squeeze_watch directive field (Phase D)
# ---------------------------------------------------------------------------


def _directive_with_squeeze(value_line: str) -> str:
    # A well-formed directive body plus an arbitrary squeeze_watch line.
    return (
        "<brief_directive>\n"
        "regime: CONTINUATION\n"
        "bias: LONG\n"
        "conviction: STRONG\n"
        "primary_p: 0.62\n"
        "dimensions_aligned: 3\n"
        "invalidation: PRICE_CLOSE:BELOW@3300\n"
        f"{value_line}"
        "alternatives:\n"
        "- bias: SHORT; p: 0.30; activation: PRICE_CLOSE:ABOVE@3320\n"
        "</brief_directive>"
    )


def test_parse_squeeze_watch_long_and_short():
    long_parsed = bt.parse_brief_directive(_directive_with_squeeze("squeeze_watch: LONG\n"))
    assert long_parsed is not None and long_parsed.malformed is False
    assert long_parsed.squeeze_watch == "LONG"

    # Case-insensitive on parse, normalized to upper.
    short_parsed = bt.parse_brief_directive(_directive_with_squeeze("squeeze_watch: short\n"))
    assert short_parsed is not None and short_parsed.squeeze_watch == "SHORT"


def test_parse_squeeze_watch_none_explicit():
    parsed = bt.parse_brief_directive(_directive_with_squeeze("squeeze_watch: NONE\n"))
    assert parsed is not None and parsed.squeeze_watch == "NONE"


def test_parse_squeeze_watch_invalid_value_is_none():
    parsed = bt.parse_brief_directive(_directive_with_squeeze("squeeze_watch: sideways\n"))
    assert parsed is not None and parsed.malformed is False
    assert parsed.squeeze_watch == "NONE"


def test_parse_squeeze_watch_absent_is_none_and_not_malformed():
    # An old brief without the field parses exactly as before: not malformed,
    # squeeze_watch defaults to NONE.
    parsed = bt.parse_brief_directive(_directive_with_squeeze(""))
    assert parsed is not None and parsed.malformed is False
    assert parsed.squeeze_watch == "NONE"


# ---------------------------------------------------------------------------
# Trigger parsing + evaluation (Contract 2)
# ---------------------------------------------------------------------------


def test_parse_trigger_shapes():
    # TYPE only
    assert bt.parse_trigger("DELTA_FLIP").type == "DELTA_FLIP"
    # TYPE:VALUE
    t = bt.parse_trigger("SVI_REGIME:TRENDING_SHORT")
    assert t.type == "SVI_REGIME" and t.value == "TRENDING_SHORT"
    # TYPE@PRICE#ROLE
    t = bt.parse_trigger("ABSORPTION_BROKEN@3310.5#resistance")
    assert t.type == "ABSORPTION_BROKEN" and t.price == 3310.5 and t.role == "resistance"
    # SVI_PERSISTENCE:LT0.10 splits the comparator out of VALUE
    t = bt.parse_trigger("SVI_PERSISTENCE:LT0.10")
    assert t.type == "SVI_PERSISTENCE" and t.op == "LT" and t.threshold == 0.10
    # Bracketed prose token tolerated
    assert bt.parse_trigger("[SVI_REGIME:TRENDING_LONG]").value == "TRENDING_LONG"
    # Empty / garbage
    assert bt.parse_trigger(None) is None
    assert bt.parse_trigger("") is None


def test_evaluate_trigger_unknown_type_and_empty_ctx_are_not_fired():
    assert bt.evaluate_trigger(bt.parse_trigger("TOTALLY_MADE_UP:X"), {"svi": {}}) is False
    assert bt.evaluate_trigger(bt.parse_trigger("SVI_REGIME:CHOPPY"), {}) is False
    assert bt.evaluate_trigger(None, {"svi": {}}) is False


def _sweep(*, one_sided: bool, price: float = 3310.5) -> dict:
    """One ``ctx['absorption_sweeps']`` row (``detector.get_recent_sweeps`` shape)."""
    return {
        "detection_method": "IMPACT",
        "price_level": price,
        "one_sided": one_sided,
        "side": "BUY",
        "volume": 645,
    }


def test_evaluate_trigger_sweep_requires_one_sided_flow():
    # Measured 2026-08-25: 81% of emitted ES sweeps were mixed two-way flow
    # (median volume-delta ratio 0.10) — churn at a busy level wearing the
    # SWEEP label. A mixed-flow sweep must NOT fire a SWEEP trigger; the
    # one-sided sweep at the same price still must.
    t = bt.parse_trigger("SWEEP:IMPACT@3310.5")
    assert bt.evaluate_trigger(t, {"absorption_sweeps": [_sweep(one_sided=False)]}) is False
    assert bt.evaluate_trigger(t, {"absorption_sweeps": [_sweep(one_sided=True)]}) is True


def test_evaluate_trigger_sweep_absent_one_sided_field_is_not_fired():
    # A row with the field missing is unproven, not proven — conservative,
    # matching evaluate_trigger's "missing data never fabricates a flip".
    t = bt.parse_trigger("SWEEP:IMPACT@3310.5")
    row = _sweep(one_sided=True)
    del row["one_sided"]
    assert bt.evaluate_trigger(t, {"absorption_sweeps": [row]}) is False


def test_evaluate_trigger_sweep_mixed_does_not_mask_one_sided_at_same_price():
    # Both rows at the trigger price: the mixed one must not short-circuit the
    # scan before the one-sided one is reached.
    t = bt.parse_trigger("SWEEP:IMPACT@3310.5")
    ctx = {"absorption_sweeps": [_sweep(one_sided=False), _sweep(one_sided=True)]}
    assert bt.evaluate_trigger(t, ctx) is True


def test_evaluate_trigger_svi_regime():
    t = bt.parse_trigger("SVI_REGIME:TRENDING_SHORT")
    assert bt.evaluate_trigger(t, {"svi": {"flow_regime": "TRENDING_SHORT"}}) is True
    assert bt.evaluate_trigger(t, {"svi": {"flow_regime": "TRENDING_LONG"}}) is False


def test_evaluate_trigger_absorption_broken_matches_level_and_role():
    # The BROKEN trigger confirms against the BOOK verdict (level_outcome), not
    # the event-level outcome (always HELD by construction). Decision D3.
    t = bt.parse_trigger("ABSORPTION_BROKEN@3310.5#resistance")
    ctx = {
        "absorption_at_levels": [
            {
                "outcome": "HELD",
                "level_outcome": "BROKEN",
                "level_price_zone": 3310.5,
                "level_role": "resistance",
            }
        ]
    }
    assert bt.evaluate_trigger(t, ctx) is True
    # HELD book verdict at the same level does not satisfy a BROKEN trigger.
    held = {"absorption_at_levels": [
        {
            "outcome": "HELD",
            "level_outcome": "HELD",
            "level_price_zone": 3310.5,
            "level_role": "resistance",
        }
    ]}
    assert bt.evaluate_trigger(t, held) is False
    # Role mismatch fails.
    wrong_role = {"absorption_at_levels": [
        {
            "outcome": "HELD",
            "level_outcome": "BROKEN",
            "level_price_zone": 3310.5,
            "level_role": "support",
        }
    ]}
    assert bt.evaluate_trigger(t, wrong_role) is False


def _pulling_ctx(**marker) -> dict:
    """One pulling marker at a key level, 3310.5, plus whatever F16 state is under test."""
    return {"heatmap_dynamics": {"active_pulling": [
        {"price": 3310.5, "at_key_level": True, **marker},
    ]}}


def test_a_pulling_token_does_not_fire_on_an_absorption_marker():
    """`PULLING@` is documented as "the level you leaned on turned out not to be
    real". ABSORPTION is the opposite fact: the level was FILLED, real size met
    real trade and the passive side held. Firing an invalidation there kills the
    lean on the very event that confirms it.
    """
    t = bt.parse_trigger("PULLING@3310.5#resistance")
    assert bt.evaluate_trigger(t, _pulling_ctx(marker_state="ABSORPTION")) is False


def test_a_pulling_token_does_not_fire_on_a_far_interest_fading_marker():
    """Doctrine 6: far depth cannot be delete-checked, so a far pull is not
    evidence that a level failed. F16 gives it NEUTRAL for that reason, and an
    invalidation armed on unverifiable far depth is what spoofing exploits.
    """
    t = bt.parse_trigger("PULLING@3310.5#resistance")
    assert bt.evaluate_trigger(t, _pulling_ctx(marker_state="INTEREST_FADING")) is False


def test_a_pulling_token_fires_on_an_unfilled_pull():
    """The arm that must survive. A filter that killed this would not be a fix,
    it would be the token switched off.
    """
    t = bt.parse_trigger("PULLING@3310.5#resistance")
    assert bt.evaluate_trigger(t, _pulling_ctx(marker_state="PULL_UNFILLED")) is True


def test_a_pulling_token_does_not_fire_on_a_marker_carrying_no_state():
    """``evaluate_trigger`` is conservative by construction: missing data returns
    False rather than a fabricated flip. A marker with no ``marker_state`` is
    missing data, and there is exactly one producer of this bucket
    (``context_engine.py:155`` from ``LiquidityMarker.get_summary``) which always
    sets it, so this shape means something upstream changed shape.
    """
    t = bt.parse_trigger("PULLING@3310.5#resistance")
    assert bt.evaluate_trigger(t, _pulling_ctx()) is False


def test_a_stacking_token_is_not_narrowed_by_the_pulling_state_filter():
    """STACKING's two states are the same directional fact at two distances, not
    opposites, so the filter is PULLING-scoped on purpose. A far build at a price
    is still a build at that price.
    """
    t = bt.parse_trigger("STACKING@3310.5#resistance")
    for state in ("DEFENDED_LEVEL", "MAGNET_TARGET"):
        ctx = {"heatmap_dynamics": {"active_stacking": [
            {"price": 3310.5, "at_key_level": True, "marker_state": state},
        ]}}
        assert bt.evaluate_trigger(t, ctx) is True, state


def test_evaluate_trigger_delta_flip_majority():
    short = bt.parse_trigger("DELTA_FLIP:SHORT")
    # Majority of timeframes negative → SHORT fires.
    ctx = {"delta": {"timeframes": {
        "5m": {"delta": -10}, "15m": {"delta": -5}, "1h": {"delta": 3},
    }}}
    assert bt.evaluate_trigger(short, ctx) is True
    # Not a strict majority (1 of 3 negative) → not fired.
    ctx_no = {"delta": {"timeframes": {
        "5m": {"delta": 10}, "15m": {"delta": 5}, "1h": {"delta": -3},
    }}}
    assert bt.evaluate_trigger(short, ctx_no) is False


def test_evaluate_trigger_value_accept_above_vah():
    t = bt.parse_trigger("VALUE_ACCEPT:ABOVE@VAH")
    # Reconstructed price 3319.5 (3320 zone, 5 ticks above price) > VAH 3315 → fired.
    ctx = {
        "heatmap_key_levels": [
            {"price_zone": 3320.0, "distance_ticks": 5, "above_price": True}
        ],
        "volume_profile": {"value_area_high": 3315.0, "value_area_low": 3300.0},
    }
    assert bt.evaluate_trigger(t, ctx) is True
    # Price below VAH → not accepted above.
    ctx_below = {
        "heatmap_key_levels": [
            {"price_zone": 3320.0, "distance_ticks": 5, "above_price": True}
        ],
        "volume_profile": {"value_area_high": 3330.0, "value_area_low": 3300.0},
    }
    assert bt.evaluate_trigger(t, ctx_below) is False


# ---------------------------------------------------------------------------
# Canonical current-price helper (F6 preference chain)
# ---------------------------------------------------------------------------


def test_current_price_prefers_delta_last_price():
    # delta.last_price wins over large_trades and over key-level reconstruction.
    ctx = {
        "delta": {"last_price": 3318.7},
        "large_trades": {"last_seen_trade_price": 3300.0},
        "heatmap_key_levels": [
            {"price_zone": 3320.0, "distance_ticks": 5, "above_price": True}
        ],
    }
    assert bt.current_price_from_context(ctx) == 3318.7


def test_current_price_falls_through_to_large_trades():
    # delta.last_price absent → large_trades.last_seen_trade_price wins over the
    # key-level reconstruction.
    ctx = {
        "delta": {"last_price": None},
        "large_trades": {"last_seen_trade_price": 3301.4},
        "heatmap_key_levels": [
            {"price_zone": 3320.0, "distance_ticks": 5, "above_price": True}
        ],
    }
    assert bt.current_price_from_context(ctx) == 3301.4


def test_current_price_falls_through_to_key_levels():
    # Neither traded price usable → key-level reconstruction (3320 zone, 5 ticks
    # above price → 3319.5).
    ctx = {
        "delta": {"last_price": 0.0},  # non-positive: skipped
        "large_trades": {},  # missing trade price: skipped
        "heatmap_key_levels": [
            {"price_zone": 3320.0, "distance_ticks": 5, "above_price": True}
        ],
    }
    assert bt.current_price_from_context(ctx) == 3319.5


def test_current_price_non_positive_values_fall_through():
    # A non-positive delta price AND a non-positive trade price both fall
    # through; with no key levels the helper returns None.
    ctx = {
        "delta": {"last_price": -5.0},
        "large_trades": {"last_seen_trade_price": 0.0},
    }
    assert bt.current_price_from_context(ctx) is None


def test_value_accept_evaluates_with_only_delta_last_price():
    # No key levels at all: VALUE_ACCEPT resolves price purely from
    # delta.last_price via the canonical helper.
    t = bt.parse_trigger("VALUE_ACCEPT:ABOVE@VAH")
    ctx = {
        "delta": {"last_price": 3320.0},
        "volume_profile": {"value_area_high": 3315.0, "value_area_low": 3300.0},
    }
    assert bt.evaluate_trigger(t, ctx) is True
    # Below VAH → not accepted above.
    ctx_below = {
        "delta": {"last_price": 3310.0},
        "volume_profile": {"value_area_high": 3315.0, "value_area_low": 3300.0},
    }
    assert bt.evaluate_trigger(t, ctx_below) is False


def test_price_close_evaluates_with_only_delta_last_price():
    # PRICE_CLOSE:ABOVE@3315 resolves the live price from delta.last_price only.
    above = bt.parse_trigger("PRICE_CLOSE:ABOVE@3315")
    assert bt.evaluate_trigger(above, {"delta": {"last_price": 3320.0}}) is True
    assert bt.evaluate_trigger(above, {"delta": {"last_price": 3310.0}}) is False


# ---------------------------------------------------------------------------
# Bias-status evaluation (Contract 5)
# ---------------------------------------------------------------------------


def _directive(invalidation: str, *alt_lines: str) -> str:
    alts = "\n".join(f"- {line}" for line in alt_lines)
    return (
        "<brief_directive>\n"
        "regime: CONTINUATION\n"
        "bias: LONG\n"
        "conviction: STRONG\n"
        "primary_p: 0.60\n"
        "dimensions_aligned: 3\n"
        f"invalidation: {invalidation}\n"
        "alternatives:\n"
        f"{alts}\n"
        "</brief_directive>"
    )


def test_evaluate_bias_status_holds_when_nothing_fires():
    parsed = bt.parse_brief_directive(
        _directive("SVI_REGIME:TRENDING_SHORT", "bias: SHORT; p: 0.30; activation: DELTA_FLIP:SHORT")
    )
    ctx = {"svi": {"flow_regime": "TRENDING_LONG"}}
    status = bt.evaluate_bias_status(parsed, ctx)
    assert status == BiasStatus("HOLDS", None, None)


def test_evaluate_bias_status_flips_on_svi_regime_alt():
    parsed = bt.parse_brief_directive(
        _directive(
            "ABSORPTION_HELD@3310.5#resistance",
            "bias: SHORT; p: 0.28; activation: SVI_REGIME:TRENDING_SHORT",
        )
    )
    ctx = {"svi": {"flow_regime": "TRENDING_SHORT"}}
    status = bt.evaluate_bias_status(parsed, ctx)
    assert status.status == "FLIPPED"
    assert status.new_bias == "SHORT"
    assert status.fired_trigger == "SVI_REGIME:TRENDING_SHORT"


def test_evaluate_bias_status_flips_on_delta_flip_alt():
    parsed = bt.parse_brief_directive(
        _directive(
            "SVI_REGIME:CHOPPY",
            "bias: SHORT; p: 0.26; activation: DELTA_FLIP:SHORT",
        )
    )
    ctx = {"delta": {"timeframes": {
        "5m": {"delta": -20}, "15m": {"delta": -8}, "30m": {"delta": -4},
    }}}
    status = bt.evaluate_bias_status(parsed, ctx)
    assert status.status == "FLIPPED"
    assert status.new_bias == "SHORT"
    assert status.fired_trigger == "DELTA_FLIP:SHORT"


def test_evaluate_bias_status_flips_on_value_accept_alt():
    parsed = bt.parse_brief_directive(
        _directive(
            "SVI_REGIME:CHOPPY",
            "bias: LONG; p: 0.30; activation: VALUE_ACCEPT:ABOVE@VAH",
        )
    )
    ctx = {
        "heatmap_key_levels": [
            {"price_zone": 3320.0, "distance_ticks": 5, "above_price": True}
        ],
        "volume_profile": {"value_area_high": 3315.0, "value_area_low": 3300.0},
    }
    status = bt.evaluate_bias_status(parsed, ctx)
    assert status.status == "FLIPPED"
    assert status.new_bias == "LONG"
    # _trigger_token consumes the VAH alias into evaluation, so the round-tripped
    # token is the directional VALUE_ACCEPT:ABOVE form.
    assert status.fired_trigger == "VALUE_ACCEPT:ABOVE"


def test_evaluate_bias_status_flip_picks_highest_probability_alt():
    # Two directional alts both activate; the higher-p one wins.
    parsed = bt.parse_brief_directive(
        _directive(
            "SVI_REGIME:CHOPPY",
            "bias: SHORT; p: 0.20; activation: DELTA_FLIP:SHORT",
            "bias: LONG; p: 0.35; activation: SVI_REGIME:TRENDING_LONG",
        )
    )
    ctx = {
        "delta": {"timeframes": {
            "5m": {"delta": -20}, "15m": {"delta": -8}, "30m": {"delta": -4},
        }},
        "svi": {"flow_regime": "TRENDING_LONG"},
    }
    status = bt.evaluate_bias_status(parsed, ctx)
    assert status.status == "FLIPPED"
    assert status.new_bias == "LONG"  # p=0.35 beats SHORT p=0.20


def test_evaluate_bias_status_invalidated_ambiguous_on_neutral_alt():
    # Invalidation (ABSORPTION_BROKEN) fires; the only activated alt is NEUTRAL
    # → invalidated but no clean direction to flip to.
    parsed = bt.parse_brief_directive(
        _directive(
            "ABSORPTION_BROKEN@3310.5#resistance",
            "bias: NEUTRAL; p: 0.20; activation: SVI_REGIME:CHOPPY",
        )
    )
    ctx = {
        "absorption_at_levels": [
            {
                "outcome": "HELD",
                "level_outcome": "BROKEN",
                "level_price_zone": 3310.5,
                "level_role": "resistance",
            }
        ],
        "svi": {"flow_regime": "CHOPPY"},
    }
    status = bt.evaluate_bias_status(parsed, ctx)
    assert status.status == "INVALIDATED_AMBIGUOUS"
    assert status.new_bias is None
    assert status.fired_trigger == "ABSORPTION_BROKEN@3310.5#resistance"


def test_evaluate_bias_status_malformed_brief_is_invalidated_ambiguous():
    # None / malformed parsed brief → INVALIDATED_AMBIGUOUS(malformed_brief) so
    # GATE 1 reads alignment as unproven rather than silently HOLDING.
    assert bt.evaluate_bias_status(None, {"svi": {}}) == BiasStatus(
        "INVALIDATED_AMBIGUOUS", None, "malformed_brief"
    )
    malformed = ParsedBrief(
        regime=None, bias=None, conviction=None, primary_p=None,
        dimensions_aligned=None, invalidation=None, malformed=True,
    )
    status = bt.evaluate_bias_status(malformed, {"svi": {"flow_regime": "TRENDING_LONG"}})
    assert status.status == "INVALIDATED_AMBIGUOUS"
    assert status.fired_trigger == "malformed_brief"
