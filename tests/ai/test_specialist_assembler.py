"""Phase 2 — registry cross-input spec + typed adapters + assembler.

Asserts: all 7 prompts load; a PRESENT cross-input renders under its correct verb;
an ABSENT cross-input renders a ``<missing_cross_input>`` marker with a reason; a
missing OWN input yields a no-call DEFER (no LLM call); and
``assert_matrix_consistency()`` passes (the cross-indicator matrix is now a
machine-checked contract).
"""

from __future__ import annotations

import pytest

from booksmart.ai.specialists import (
    CROSS_INPUT_SPEC,
    SPECIALISTS,
    assert_matrix_consistency,
    load_specialist_prompt,
)
from booksmart.ai.specialists.adapters import assemble_cross_inputs


# ── prompt loading ───────────────────────────────────────────────────────────
@pytest.mark.parametrize("key", SPECIALISTS)
def test_all_seven_prompts_load(key):
    text = load_specialist_prompt(key)
    assert isinstance(text, str) and text.strip()


# ── matrix machine-check ─────────────────────────────────────────────────────
def test_matrix_consistency_passes():
    assert_matrix_consistency()  # raises AssertionError on any violation


def test_every_spec_source_is_a_known_matrix_column():
    valid = {"SVI", "DLT", "PRG", "LIQ", "ABS", "OPT", "LGT", "VP", "FA", "BAR"}
    for key, specs in CROSS_INPUT_SPEC.items():
        for s in specs:
            assert s.source in valid, f"{key}: bad source {s.source!r}"


# ── present cross-input renders under the right verb ─────────────────────────
def _full_ctx() -> dict:
    """A context populated enough that every svi cross-input resolves PRESENT.

    Uses the REAL ContextEngine field names: delta ``session_cvd``, key levels
    ``price_zone``/``role``, absorption-at-levels ``level_price_zone`` +
    ``level_outcome``, and large_trades ``recent_alerts`` (threshold-cleared).
    """
    return {
        "instrument": "GCM6",
        "svi": {"flow_regime": "TRENDING_LONG", "lead_corr_k": 0.4},
        "delta": {
            "session_cvd": 1200,
            "last_price": 2350.5,
            "timeframes": {
                "5m": {
                    "delta": 5000,
                    "returns_points": 3.0,
                    "window_fill_pct": 0.9,
                }
            },
        },
        "heatmap_key_levels": [{"price_zone": 2351.0, "role": "resistance"}],
        "absorption_at_levels": [
            {
                "level_price_zone": 2351.0,
                "price_level": 2351.0,
                "level_outcome": "HELD",
                "defender_type": "institutional",
            }
        ],
        "large_trades": {
            "recent_alerts": [
                {"price": 2350.0, "trade_volume": 120, "side": "BUY"}
            ],
            "last_seen_trade_price": 2350.0,
            "last_seen_trade_volume": 120,
        },
    }


def test_present_cross_input_renders_under_correct_verb():
    out = assemble_cross_inputs("svi", _full_ctx())
    assert not out.no_call
    # svi's reward lane (FlowRewardAdapter / DLT) is a CORROBORATE verb.
    assert '<CORROBORATE name="cumulative delta — reward lane ONLY" source="DLT"' in out.user
    # the liquidity location is a CONTEXTUALIZE verb.
    assert '<CONTEXTUALIZE name="key-levels / liquidity location" source="LIQ"' in out.user
    # No cross-inputs are missing in a fully-populated context.
    assert out.missing == ()
    assert "<missing_cross_input" not in out.user


def test_flow_reward_adapter_carries_real_raw_fields_not_just_label():
    """FlowRewardAdapter must render the RAW fields its labels claim, with values.

    The review's finding: a single ``reward_check`` string was labelled as signed-vol,
    divergence/reward, and returns-vs-delta timing across keys — five evidence claims
    from one field. The adapter now carries the actual ``cvd`` signed-vol and the
    per-TF returns-vs-delta pair, so the rendered prompt contains the real numbers,
    not just a label string.
    """
    from booksmart.ai.specialists.adapters import FlowRewardAdapter

    ctx = _full_ctx()
    ci = FlowRewardAdapter(ctx)
    assert ci.available
    # The reward_check verdict (axis-R / divergence read, side encoded).
    assert "reward_check" in ci.data
    # The RAW signed-vol the signed-vol labels claim — the literal session_cvd value.
    assert "cvd=1200" in ci.data
    # The RAW returns-vs-delta pair (the early/late substrate) — the literal numbers.
    assert "5m:" in ci.data and "Δ5000" in ci.data and "r3.0" in ci.data


def test_flow_reward_raw_values_reach_the_rendered_prompt():
    """Through the assembler, the liquidity DLT block carries the signed-vol VALUE."""
    ctx = _full_ctx()
    out = assemble_cross_inputs("liquidity", ctx)
    assert not out.no_call
    # The liquidity label claims "signed-vol + reward_check"; the rendered block must
    # carry the literal signed-vol value (cvd), not merely the label text.
    assert 'name="cumulative delta signed-vol + reward_check"' in out.user
    assert "cvd=1200" in out.user


def test_liquidity_adapter_carries_regime_depth_and_artifact_guards():
    """LiquidityLevelAdapter must supply regime / depth / artifact-guard flags.

    The review's finding: the adapter supplied only price + role, but the registry
    labels promise heatmap regime/depth and the artifact (HVN / round-number) guards
    a consuming prompt reasons about. The adapter now carries them with the real
    values, not just the label.
    """
    from booksmart.ai.specialists.adapters import LiquidityLevelAdapter

    ctx = {
        "instrument": "GCM6",
        "heatmap_regime": {"regime": "BID_SKEW"},
        # 2350.0 is a $5/$10 round-number magnet; resting_volume is the depth read.
        "heatmap_key_levels": [
            {"price_zone": 2350.0, "role": "support", "resting_volume": 1800}
        ],
        # A VP value node co-located with the level ⇒ hvn_nearby fires.
        "volume_profile": {"poc": 2350.4, "value_area_low": 2345.0,
                           "value_area_high": 2355.0},
    }
    ci = LiquidityLevelAdapter(ctx)
    assert ci.available
    # Book-skew regime is rendered (the "heatmap regime" the label promises).
    assert "regime=BID_SKEW" in ci.data
    # Depth read (resting volume) with its value.
    assert "resting_volume=1800" in ci.data
    # Artifact guards: the round-number magnet AND the nearby HVN.
    assert "round_number" in ci.data
    assert "hvn_nearby" in ci.data


def test_liquidity_artifact_guards_absent_when_not_applicable():
    """Off a magnet and away from any VP node, neither artifact guard fires."""
    from booksmart.ai.specialists.adapters import LiquidityLevelAdapter

    ctx = {
        "instrument": "GCM6",
        "heatmap_key_levels": [{"price_zone": 2347.3, "role": "resistance",
                                "resting_volume": 900}],
        "volume_profile": {"poc": 2300.0},  # far away
    }
    ci = LiquidityLevelAdapter(ctx)
    assert ci.available
    assert "round_number" not in ci.data
    assert "hvn_nearby" not in ci.data


def test_collinearity_guard_attribute_rendered():
    ctx = {
        "instrument": "GCM6",
        "delta": {
            "session_cvd": 1,
            "timeframes": {"5m": {"delta": 5000, "returns_points": 3.0, "window_fill_pct": 0.9}},
        },
        "svi": {"flow_regime": "TRENDING_LONG"},
        "program": {"regime": "BUY"},
        "volume_profile": {"developing_poc": 2350.0, "developing_value_area_low": 2348.0,
                           "developing_value_area_high": 2352.0},
        "absorption_at_levels": [{"level_price_zone": 2350.0, "level_outcome": "HELD"}],
    }
    out = assemble_cross_inputs("cumulative_delta", ctx)
    assert not out.no_call
    assert 'guard="COLLINEARITY"' in out.user
    assert '<COLLINEARITY-GUARD name="SVI flow_regime" source="SVI"' in out.user


# ── buysell_program gets SVI's orthogonal facet ONLY (no flow_regime) ─────────
def test_buysell_svi_input_omits_directional_flow_regime():
    # SVI in TRENDING_LONG (directional) + ABSORBING is impossible simultaneously,
    # so use a directional regime with divergence/lead present: the buysell SVI
    # block must WITHHOLD flow_regime (collinearity shield) but keep the orthogonal
    # transforms.
    ctx = {
        "instrument": "GCM6",
        "program": {"regime": "BUY_PROGRAM"},
        "svi": {
            "flow_regime": "TRENDING_LONG",  # directional — must NOT leak
            "pressure_price_divergence": 0.4,
            "lead_corr_k": 0.3,
        },
        "delta": {
            "session_cvd": 100,
            "timeframes": {"5m": {"delta": 5000, "returns_points": 3.0, "window_fill_pct": 0.9}},
        },
        "absorption_at_levels": [{"level_price_zone": 2350.0, "level_outcome": "HELD"}],
        "heatmap_key_levels": [{"price_zone": 2351.0, "role": "resistance"}],
        "hedging_pressure": {"regime": "positive_gamma", "call_wall_strike": 2360.0},
    }
    out = assemble_cross_inputs("buysell_program", ctx)
    assert not out.no_call
    # The SVI block is present, carries the orthogonal transforms, but NOT the
    # directional flow_regime.
    assert 'source="SVI"' in out.user
    assert "divergence=0.4" in out.user
    assert "lead_corr_k=0.3" in out.user
    assert "flow_regime=" not in out.user
    assert "TRENDING_LONG" not in out.user


def test_buysell_svi_absorbing_surfaces_in_divergence_facet():
    # An ABSORBING SVI is a non-directional exhaustion state ⇒ it IS surfaced in the
    # divergence facet (it is not a direction).
    ctx = {
        "instrument": "GCM6",
        "program": {"regime": "SELL_PROGRAM"},
        "svi": {"flow_regime": "ABSORBING", "pressure_price_divergence": -0.2},
        "delta": {
            "session_cvd": -100,
            "timeframes": {"5m": {"delta": -5000, "returns_points": -3.0, "window_fill_pct": 0.9}},
        },
        "absorption_at_levels": [{"level_price_zone": 2350.0, "level_outcome": "BROKEN"}],
        "heatmap_key_levels": [{"price_zone": 2351.0, "role": "support"}],
        "hedging_pressure": {"regime": "negative_gamma", "put_wall_strike": 2340.0},
    }
    out = assemble_cross_inputs("buysell_program", ctx)
    assert "SVI ABSORBING" in out.user
    assert "flow_regime=" not in out.user


# ── options wall-coincidence is source-specific (LIQ vs VP) ───────────────────
def test_options_wall_coincidence_is_source_specific():
    # A wall co-located with a LIQUIDITY-only level (no VP level near it) must appear
    # in the LIQ block but NOT the VP block — the two source-specific entries must
    # not double-report the same liquidity level as VP confluence.
    from booksmart.ai.specialists.adapters import WallCoincidenceAdapter

    ctx = {
        "instrument": "GCM6",
        "hedging_pressure": {"regime": "positive_gamma", "call_wall_strike": 2351.0},
        "heatmap_key_levels": [{"price_zone": 2351.5, "role": "resistance"}],  # within $2 of wall
        "volume_profile": {"developing_poc": 2300.0,  # far from the wall
                           "developing_value_area_low": 2295.0,
                           "developing_value_area_high": 2305.0},
    }
    liq = WallCoincidenceAdapter(ctx, source="LIQ")
    vp = WallCoincidenceAdapter(ctx, source="VP")
    # LIQ source: the liquidity level coincides ⇒ present, labelled liquidity.
    assert liq.available
    assert "liquidity 2351.5" in liq.data
    # VP source: no VP level near the wall ⇒ absent (the liquidity level did NOT
    # bleed into the VP block — the LIQ-only level cannot show up here).
    assert not vp.available
    assert vp.data is None  # no coincidence rendered from a liquidity-only level


def test_options_wall_liq_coincidence_carries_resting_block_evidence():
    """The options "sweep/resting confirmation at wall" must deliver a RESTING-book
    field (resting size / block_flag), NOT a bare price coincidence (the review's
    options block-evidence over-promise). The resting-block fields the liquidity
    clusterer emits on a key level (``resting_volume`` / ``block_flag`` /
    ``largest_resting_level``) are rendered for the coinciding LIQ level; a VP node
    (no resting concept) stays a bare coincidence.
    """
    from booksmart.ai.specialists.adapters import WallCoincidenceAdapter

    ctx = {
        "instrument": "GCM6",
        "hedging_pressure": {"regime": "positive_gamma", "call_wall_strike": 2351.0},
        "heatmap_key_levels": [
            {"price_zone": 2351.5, "role": "resistance", "resting_volume": 1800,
             "block_flag": True, "largest_resting_level": 950}
        ],
        "volume_profile": {"developing_poc": 2351.2},
    }
    liq = WallCoincidenceAdapter(ctx, source="LIQ")
    assert liq.available
    # Real resting-book evidence at the wall — the literal values, not just a price.
    assert "resting_volume=1800" in liq.data
    assert "block_flag=true" in liq.data
    assert "largest_resting=950" in liq.data
    # The VP-node coincidence has no resting-book concept ⇒ bare coincidence only.
    vp = WallCoincidenceAdapter(ctx, source="VP")
    assert vp.available
    assert "resting_volume" not in vp.data
    assert "block_flag" not in vp.data
    # A liquidity level with NO resting fields ⇒ bare coincidence (no fabrication).
    ctx["heatmap_key_levels"] = [{"price_zone": 2351.5, "role": "resistance"}]
    bare = WallCoincidenceAdapter(ctx, source="LIQ")
    assert bare.available
    assert "liquidity 2351.5" in bare.data
    assert "resting_volume" not in bare.data


def test_options_wall_vp_coincidence_uses_session_poc_when_developing_off():
    """A SESSION POC sitting on a dealer wall must surface in the VP wall block.

    The review's finding: the VP branch read developing-only nodes, but
    ``developing_va_enabled`` defaults False in prod, so the developing fields are None
    and a session POC on a wall was silently dead. The adapter now uses the full VP
    value-node set (session POC/VA/HVN fallbacks), so the VP-at-wall read is real in
    prod, and the LIQ-only path is untouched (no double-report).
    """
    from booksmart.ai.specialists.adapters import WallCoincidenceAdapter

    ctx = {
        "instrument": "GCM6",
        "hedging_pressure": {"regime": "positive_gamma", "call_wall_strike": 2351.0},
        # NO developing_* fields (the prod default) — only a SESSION POC on the wall.
        "volume_profile": {"poc": 2351.4, "value_area_low": 2345.0,
                           "value_area_high": 2356.0},
        # No liquidity level near the wall (isolate the VP path).
        "heatmap_key_levels": [{"price_zone": 2300.0, "role": "support"}],
    }
    vp = WallCoincidenceAdapter(ctx, source="VP")
    assert vp.available  # session POC at 2351.4 coincides with the 2351.0 wall
    assert "VP 2351.4" in vp.data
    # A high-volume node on the wall also coincides (full value-node set).
    ctx["volume_profile"] = {"poc": 2300.0, "high_volume_nodes": [{"price": 2351.3}]}
    hvn = WallCoincidenceAdapter(ctx, source="VP")
    assert hvn.available
    assert "VP 2351.3" in hvn.data
    # A session POC far from the wall ⇒ absent (no fabricated coincidence).
    ctx["volume_profile"] = {"poc": 2300.0, "value_area_low": 2295.0,
                             "value_area_high": 2305.0}
    assert not WallCoincidenceAdapter(ctx, source="VP").available


def test_options_assembled_liq_vp_blocks_do_not_both_carry_a_liq_level():
    # Through the full assembler, the LIQ corroboration block carries the liquidity
    # coincidence and the VP block does not echo it.
    ctx = {
        "instrument": "GCM6",
        "hedging_pressure": {"regime": "positive_gamma", "call_wall_strike": 2351.0},
        "heatmap_key_levels": [{"price_zone": 2351.5, "role": "resistance"}],
        "volume_profile": {"developing_poc": 2300.0, "developing_value_area_low": 2295.0,
                           "developing_value_area_high": 2305.0},
        # Provide remaining options own/cross inputs so the call is real.
        "program": {"regime": "BUY_PROGRAM"},
        "svi": {"flow_regime": "TRENDING_LONG", "lead_corr_k": 0.4},
        "delta": {"session_cvd": 100,
                  "timeframes": {"5m": {"delta": 5000, "returns_points": 3.0,
                                        "window_fill_pct": 0.9}}},
        "absorption_at_levels": [{"level_price_zone": 2351.0, "level_outcome": "HELD"}],
        "large_trades": {"recent_alerts": [
            {"trade_volume": 100, "price": 2351.0, "side": "BUY"}]},
    }
    out = assemble_cross_inputs("options", ctx)
    assert not out.no_call
    # The VP-sourced wall-coincidence input is a missing marker (no VP level near
    # the wall), not a corroboration carrying the liquidity level.
    assert '<missing_cross_input name="VP value-node coincidence at wall' in out.user
    # The LIQ-sourced wall input carries the liquidity coincidence.
    assert 'source="LIQ"' in out.user
    assert "liquidity 2351.5" in out.user


# ── at-level adapters join to the CONSUMER'S own level (no false confluence) ──
def test_absorption_at_level_join_filters_off_level_rows_for_options():
    """An absorption row far from the dealer wall must NOT corroborate options.

    The options label is "AT wall strike"; an absorption HELD 30 points away from the
    wall is not co-located and must render a missing marker, not a corroboration.
    """
    from booksmart.ai.specialists.adapters import AbsorptionAtLevelAdapter

    ctx = {
        "instrument": "GCM6",
        "hedging_pressure": {"regime": "positive_gamma", "call_wall_strike": 2360.0},
        # Absorption HELD at 2330 — 30 points from the 2360 wall (way outside $2).
        "absorption_at_levels": [{"level_price_zone": 2330.0, "level_outcome": "HELD"}],
    }
    off = AbsorptionAtLevelAdapter(ctx, consumer="options")
    assert not off.available  # off-level ⇒ no manufactured confluence
    # The SAME row moved onto the wall IS a real co-location.
    ctx["absorption_at_levels"] = [{"level_price_zone": 2360.5, "level_outcome": "HELD"}]
    on = AbsorptionAtLevelAdapter(ctx, consumer="options")
    assert on.available
    assert "HELD@2360.5" in on.data


def test_large_print_at_level_join_filters_off_level_and_subthreshold_for_vp():
    """A large print away from the VP node — and any sub-threshold tape — must NOT
    corroborate volume_profile (the "at/just beyond a VP level" label)."""
    from booksmart.ai.specialists.adapters import LargePrintAtLevelAdapter

    ctx = {
        "instrument": "GCM6",
        "volume_profile": {"developing_poc": 2350.0, "developing_value_area_low": 2348.0,
                           "developing_value_area_high": 2352.0},
        # A threshold-cleared print 20 points above the VP node (off-level).
        "large_trades": {"recent_alerts": [{"price": 2370.0, "trade_volume": 200, "side": "BUY"}],
                         "last_seen_trade_price": 2350.0, "last_seen_trade_volume": 3},
    }
    off = LargePrintAtLevelAdapter(ctx, consumer="volume_profile")
    # Off-level alert + NO sub-threshold fallback for a level-bound consumer.
    assert not off.available
    assert "sub-threshold" not in (off.data or "")
    # A print AT the VP node is a real co-location.
    ctx["large_trades"]["recent_alerts"] = [
        {"price": 2350.5, "trade_volume": 200, "side": "BUY"}
    ]
    on = LargePrintAtLevelAdapter(ctx, consumer="volume_profile")
    assert on.available
    assert "@2350.5" in on.data


def test_absorption_at_level_join_filters_off_level_rows_for_liquidity():
    """An absorption row away from the liquidity suite's OWN key levels must NOT
    corroborate the liquidity consumer (no generic any-row fallback)."""
    from booksmart.ai.specialists.adapters import AbsorptionAtLevelAdapter

    ctx = {
        "instrument": "GCM6",
        "heatmap_key_levels": [{"price_zone": 2360.0, "role": "resistance"}],
        # Absorption HELD 30 points from the only liquidity level.
        "absorption_at_levels": [{"level_price_zone": 2330.0, "level_outcome": "HELD"}],
    }
    off = AbsorptionAtLevelAdapter(ctx, consumer="liquidity")
    assert not off.available
    # The same row moved onto the liquidity level IS a real co-location.
    ctx["absorption_at_levels"] = [{"level_price_zone": 2360.5, "level_outcome": "HELD"}]
    on = AbsorptionAtLevelAdapter(ctx, consumer="liquidity")
    assert on.available
    assert "HELD@2360.5" in on.data


def test_large_print_join_filters_off_level_rows_for_large_trades():
    """A large print away from any structural (key-level / VP) target must NOT
    corroborate the large_trades consumer."""
    from booksmart.ai.specialists.adapters import LargePrintAtLevelAdapter

    ctx = {
        "instrument": "GCM6",
        "heatmap_key_levels": [{"price_zone": 2360.0, "role": "resistance"}],
        "volume_profile": {"poc": 2350.0, "value_area_low": 2348.0,
                           "value_area_high": 2352.0},
        # A threshold-cleared print 15 points from the nearest structural level.
        "large_trades": {"recent_alerts": [
            {"price": 2335.0, "trade_volume": 200, "side": "BUY"}]},
    }
    off = LargePrintAtLevelAdapter(ctx, consumer="large_trades")
    assert not off.available
    # A print AT the session POC (a VP value node) is a real co-location — proves the
    # session POC/VA/HVN fallback is wired (developing levels absent here).
    ctx["large_trades"]["recent_alerts"] = [
        {"price": 2350.4, "trade_volume": 200, "side": "BUY"}]
    on = LargePrintAtLevelAdapter(ctx, consumer="large_trades")
    assert on.available
    assert "@2350.4" in on.data


def test_large_print_renders_joined_followthrough_for_options_wall():
    """A large print at the wall carries its FOLLOW-THROUGH (joined by trade id).

    The review's finding: any nearby alert qualified, with no follow-through join and
    no side validation. The adapter now joins ``recent_followthroughs`` to the print
    by ``trade_id == originating_trade_id`` and renders the stage/net so the model
    sees whether the aggressive print was actually followed through.
    """
    from booksmart.ai.specialists.adapters import LargePrintAtLevelAdapter

    ctx = {
        "instrument": "GCM6",
        "hedging_pressure": {"regime": "positive_gamma", "call_wall_strike": 2360.0},
        "large_trades": {
            "recent_alerts": [
                {"price": 2360.3, "trade_volume": 200, "side": "BUY", "trade_id": "T1"}
            ],
            "recent_followthroughs": [
                {"originating_trade_id": "T1", "stage": "5m", "net_volume": 450,
                 "side": "BUY"}
            ],
        },
    }
    ci = LargePrintAtLevelAdapter(ctx, consumer="options")
    assert ci.available
    assert "@2360.3" in ci.data
    # The follow-through joined by trade id is rendered (stage + net).
    assert "followthrough=5m" in ci.data
    assert "net=450" in ci.data

    # A print with NO matching follow-through renders followthrough=none (weak).
    ctx["large_trades"]["recent_followthroughs"] = []
    weak = LargePrintAtLevelAdapter(ctx, consumer="options")
    assert weak.available
    assert "followthrough=none" in weak.data


def test_large_print_side_must_match_proposed_direction():
    """A print whose side opposes the proposed direction does NOT corroborate it."""
    from booksmart.ai.specialists.adapters import LargePrintAtLevelAdapter

    ctx = {
        "instrument": "GCM6",
        "hedging_pressure": {"regime": "positive_gamma", "call_wall_strike": 2360.0},
        # A SELL print at the wall.
        "large_trades": {"recent_alerts": [
            {"price": 2360.2, "trade_volume": 200, "side": "SELL", "trade_id": "T9"}]},
    }
    # A LONG read must NOT be corroborated by a SELL print.
    opp = LargePrintAtLevelAdapter(ctx, consumer="options", direction="LONG")
    assert not opp.available
    assert "oppose" in (opp.missing_reason or "")
    # A SHORT read IS corroborated by the same SELL print.
    agree = LargePrintAtLevelAdapter(ctx, consumer="options", direction="SHORT")
    assert agree.available
    assert "side=SELL" in agree.data
    # No direction supplied ⇒ side not validated (permissive, the assembler default).
    nodir = LargePrintAtLevelAdapter(ctx, consumer="options")
    assert nodir.available


def test_vp_join_uses_session_poc_va_hvn_when_developing_absent():
    """VP at-level join falls back to session POC/VA/HVN (developing off in prod)."""
    from booksmart.ai.specialists.adapters import AbsorptionAtLevelAdapter

    ctx = {
        "instrument": "GCM6",
        # No developing_* fields (the prod default) — only session POC/VA + an HVN.
        "volume_profile": {"poc": 2350.0, "value_area_low": 2345.0,
                           "value_area_high": 2355.0,
                           "high_volume_nodes": [{"price": 2358.0}]},
        "absorption_at_levels": [{"level_price_zone": 2358.3, "level_outcome": "BROKEN"}],
    }
    # The absorption row co-locates with the HVN at 2358 ⇒ present (session fallback).
    on = AbsorptionAtLevelAdapter(ctx, consumer="volume_profile")
    assert on.available
    assert "BROKEN@2358.3" in on.data
    # A row far from every VP node ⇒ absent.
    ctx["absorption_at_levels"] = [{"level_price_zone": 2300.0, "level_outcome": "HELD"}]
    assert not AbsorptionAtLevelAdapter(ctx, consumer="volume_profile").available


def test_generic_caller_keeps_any_row_and_subthreshold_fallback():
    """With no consumer filter the adapters keep the legacy any-row / sub-threshold
    behaviour (the join is consumer-scoped, not a global behaviour change)."""
    from booksmart.ai.specialists.adapters import (
        AbsorptionAtLevelAdapter,
        LargePrintAtLevelAdapter,
    )

    ctx = {
        "absorption_at_levels": [{"level_price_zone": 9999.0, "level_outcome": "HELD"}],
        "large_trades": {"last_seen_trade_price": 2350.0, "last_seen_trade_volume": 3,
                         "last_seen_trade_side": "BUY"},
    }
    # consumer=None ⇒ generic: the arbitrary absorption row is still rendered.
    assert AbsorptionAtLevelAdapter(ctx, consumer=None).available
    # consumer=None ⇒ the sub-threshold tape fallback still surfaces.
    lp = LargePrintAtLevelAdapter(ctx, consumer=None)
    assert lp.available
    assert "sub-threshold" in lp.data


# ── LGT labels are narrowed to the single delivered print (no aggregate) ──────
def test_svi_lgt_label_narrowed_and_delivers_single_print_evidence():
    """The svi LGT input must NOT claim a "one-sidedness" aggregate it never computes.

    The review's finding: the label promised an aggregate one-sidedness flag, but the
    adapter delivers a single threshold-cleared print on the tape. The label is
    narrowed to that, and the rendered svi prompt carries the print's RAW size/side —
    not a label asserting an aggregate.
    """
    lgt_specs = [s for s in CROSS_INPUT_SPEC["svi"] if s.source == "LGT"]
    assert lgt_specs and "one-sided" not in lgt_specs[0].label.lower()
    assert "latest large print on the tape" in lgt_specs[0].label

    ctx = {
        "instrument": "GCM6",
        "svi": {"flow_regime": "TRENDING_LONG"},
        "large_trades": {"recent_alerts": [
            {"price": 2351.0, "trade_volume": 175, "side": "BUY", "trade_id": "S1"}]},
    }
    out = assemble_cross_inputs("svi", ctx)
    assert not out.no_call
    # The narrowed label is what renders (no over-promise).
    assert 'name="latest large print on the tape (size/side)"' in out.user
    # The DELIVERED evidence — the literal print size + side — reaches the prompt.
    assert "large_print" in out.user
    assert "size=175" in out.user
    assert "side=BUY" in out.user
    # No aggregate one-sidedness claim is rendered.
    assert "one-sided" not in out.user.lower()


# ── absent cross-input renders the marker ────────────────────────────────────
def test_absent_cross_input_renders_missing_marker():
    # OWN input present (svi) but every CROSS input absent.
    ctx = {"instrument": "GCM6", "svi": {"flow_regime": "CHOPPY"}}
    out = assemble_cross_inputs("svi", ctx)
    assert not out.no_call
    # All four svi cross-inputs are absent → four markers, each with a reason.
    assert out.user.count("<missing_cross_input") == len(CROSS_INPUT_SPEC["svi"])
    assert 'reason=' in out.user
    # The reward-lane cross-input is one of the missing ones.
    assert 'name="cumulative delta — reward lane ONLY"' in out.user
    assert set(out.missing) == {s.label for s in CROSS_INPUT_SPEC["svi"]}


# ── missing OWN input ⇒ no-call DEFER ─────────────────────────────────────────
def test_missing_own_input_yields_no_call_defer():
    # No svi slice at all ⇒ the OWN input is missing ⇒ no LLM call.
    out = assemble_cross_inputs("svi", {"instrument": "GCM6"})
    assert out.no_call
    assert out.user == ""
    assert out.defer_reason and "own input" in out.defer_reason


# ── adapters never raise on a thin / empty ctx ───────────────────────────────
@pytest.mark.parametrize("key", SPECIALISTS)
def test_assembler_never_raises_on_empty_ctx(key):
    # Empty ctx ⇒ a no-call DEFER for every key (own input missing); never raises.
    out = assemble_cross_inputs(key, {"instrument": "GCM6"})
    assert out.no_call
