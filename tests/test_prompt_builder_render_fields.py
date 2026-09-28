"""Render-field coverage for the indicator-underutilization sprint (F1-F19).

One focused assertion per new prompt-render addition, plus a >5-event fixture
proving the newest events render (oldest dropped), recap-wiring for both the
signal and brief prompts, and the price-helper delegation preference.
"""

from booksmart.ai.prompt_builder import PromptBuilder


def _ctx(**sections):
    """Wrap section dicts into a context with empty freshness meta."""
    ctx = {"_freshness_meta": {}}
    ctx.update(sections)
    return ctx


# --- F1: newest-N slices (oldest dropped) ----------------------------------


def test_f1_absorption_renders_newest_five_drops_oldest():
    pb = PromptBuilder()
    # 7 events: price_level 0..6. Newest five = 2..6; oldest (0, 1) dropped.
    events = [
        {"price_level": float(i), "side": "BUY", "volume": 10 + i} for i in range(7)
    ]
    out = pb._format_context_sections(_ctx(absorption=events))
    assert '"price_level": 6.0' in out
    assert '"price_level": 2.0' in out
    assert '"price_level": 0.0' not in out
    assert '"price_level": 1.0' not in out


def test_f1_sweeps_render_newest_five_drops_oldest():
    pb = PromptBuilder()
    events = [
        {"price_level": float(i), "side": "SELL", "detection_method": "IMPACT"}
        for i in range(7)
    ]
    out = pb._format_context_sections(_ctx(absorption_sweeps=events))
    assert '"price_level": 6.0' in out
    assert '"price_level": 2.0' in out
    assert '"price_level": 0.0' not in out


def test_f1_absorption_at_levels_render_newest_six_drops_oldest():
    pb = PromptBuilder()
    # 8 at-level rows: price_level 0..7. Newest six = 2..7; oldest (0, 1) dropped.
    rows = [
        {
            "outcome": "HELD",
            "price_level": float(i),
            "side": "BUY",
            "level_price_zone": 3300.0 + i,
        }
        for i in range(8)
    ]
    out = pb._format_context_sections(_ctx(absorption_at_levels=rows))
    assert "abs @ 7.00" in out
    assert "abs @ 2.00" in out
    assert "abs @ 0.00" not in out
    assert "abs @ 1.00" not in out


# --- F2 / F17 / F19: heatmap key-level line --------------------------------


def _heatmap_ctx(**level_overrides):
    level = {
        "above_price": False,
        "price_zone": 3345.0,
        "level_type": "resting",
        "sources": ["resting"],
        "resting_volume": 500,
        "bid_volume": 500,
        "ask_volume": 0,
        "avg_volume": 480,
        "max_volume": 900,
        "traded_volume": 1200,
        "persistence_pct": 0.65,
        "persistence_8h": 0.42,
        "newest_age_s": 120.0,
        "oldest_age_s": 120.0,
        "largest_resting_level": 0,
        "largest_resting_age_s": None,
        "block_flag": False,
        "distance_ticks": 8,
        "distance_category": "near",
        "trend": "building",
    }
    level.update(level_overrides)
    return _ctx(
        heatmap_key_levels=[level],
        heatmap_regime={"regime": "BALANCED", "regime_confidence": 0.73},
    )


def test_f2_heatmap_renders_8h_persistence_segment():
    pb = PromptBuilder()
    out = pb._format_context_sections(_heatmap_ctx())
    assert "8h:42%" in out


def test_f2_heatmap_omits_8h_segment_when_zero():
    pb = PromptBuilder()
    out = pb._format_context_sections(_heatmap_ctx(persistence_8h=0))
    assert "8h:" not in out


def test_f17_heatmap_renders_avg_and_max_volume():
    pb = PromptBuilder()
    out = pb._format_context_sections(_heatmap_ctx())
    assert "avg:480" in out
    assert "max:900" in out


def test_f19_heatmap_tag_carries_regime_confidence():
    pb = PromptBuilder()
    out = pb._format_context_sections(_heatmap_ctx())
    assert 'regime_confidence="0.73"' in out


def test_f19_heatmap_regime_confidence_defaults_zero():
    pb = PromptBuilder()
    ctx = _heatmap_ctx()
    ctx["heatmap_regime"] = {"regime": "BALANCED"}  # no confidence key
    out = pb._format_context_sections(ctx)
    assert 'regime_confidence="0.0"' in out


# --- Resting-first heatmap render redesign ---------------------------------


def test_heatmap_renders_src_rest_and_age_tokens():
    pb = PromptBuilder()
    out = pb._format_context_sections(
        _heatmap_ctx(sources=["resting", "hvn"], resting_volume=120, newest_age_s=10800.0)
    )
    assert "src:resting+hvn" in out
    assert "rest:120" in out
    assert "age:3h" in out


def test_heatmap_renders_block_token_when_block_flag():
    pb = PromptBuilder()
    out = pb._format_context_sections(
        _heatmap_ctx(block_flag=True, largest_resting_level=85, largest_resting_age_s=10800.0)
    )
    assert "blk:85@3h" in out


def test_heatmap_age_includes_oldest_when_meaningfully_older():
    pb = PromptBuilder()
    # newest 1h, oldest 5h -> oldest >= 2x newest, "(old 5h)" appended.
    out = pb._format_context_sections(
        _heatmap_ctx(newest_age_s=3600.0, oldest_age_s=18000.0)
    )
    assert "age:1h(old 5h)" in out


def test_heatmap_groups_resistances_and_supports():
    pb = PromptBuilder()
    ctx = _heatmap_ctx()
    resistance = dict(ctx["heatmap_key_levels"][0])
    resistance.update({"above_price": True, "price_zone": 3360.0})
    ctx["heatmap_key_levels"] = [ctx["heatmap_key_levels"][0], resistance]
    out = pb._format_context_sections(ctx)
    assert "Resistances (price desc):" in out
    assert "Supports (price desc):" in out


def test_heatmap_resistance_cap_keeps_nearest_twelve_price_desc():
    pb = PromptBuilder()
    base = _heatmap_ctx()["heatmap_key_levels"][0]
    resistances = []
    for dist in [15, 1, 14, 2, 13, 3, 12, 4, 11, 5, 10, 6, 9, 7, 8]:
        level = dict(base)
        level.update(
            {
                "above_price": True,
                "price_zone": 3350.0 + dist * 0.1,
                "distance_ticks": dist,
            }
        )
        resistances.append(level)

    out = pb._format_context_sections(_ctx(heatmap_key_levels=resistances))
    rendered_prices = [
        float(line.split()[1])
        for line in out.splitlines()
        if line.startswith("  [R]")
    ]

    assert rendered_prices == [
        round(3350.0 + dist * 0.1, 2) for dist in range(12, 0, -1)
    ]
    for dist in (13, 14, 15):
        assert f"{3350.0 + dist * 0.1:.2f}" not in out


def test_heatmap_structure_only_line_omits_resting_tokens():
    pb = PromptBuilder()
    structure = {
        "above_price": True,
        "price_zone": 3505.0,
        "level_type": "structure",
        "sources": ["vah"],
        "resting_volume": 0,
        "avg_volume": 0,
        "max_volume": 0,
        "traded_volume": 1840,
        "persistence_pct": 0.0,
        "persistence_8h": 0.0,
        "newest_age_s": None,
        "oldest_age_s": None,
        "block_flag": False,
        "distance_ticks": 230,
        "distance_category": "medium",
        "trend": "stable",
    }
    out = pb._format_context_sections(_ctx(heatmap_key_levels=[structure]))
    assert "src:vah" in out
    assert "traded:1840" in out
    assert "rest:" not in out
    assert "persist:" not in out
    assert "age:" not in out


def test_heatmap_renders_recent_removed_levels_line():
    pb = PromptBuilder()
    ctx = _heatmap_ctx()
    ctx["heatmap_removed_levels"] = [
        {"price": 3349.0, "role": "support", "swept": True, "age_s": 240.0},
        {"price": 3355.0, "role": "resistance", "swept": False, "age_s": 660.0},
    ]
    out = pb._format_context_sections(ctx)

    assert "removed: 3349.0 S swept 4m, 3355.0 R pulled 11m" in out


def test_heatmap_omits_recent_removed_line_when_empty():
    pb = PromptBuilder()
    ctx = _heatmap_ctx()
    ctx["heatmap_removed_levels"] = []
    out = pb._format_context_sections(ctx)

    assert "removed:" not in out


# --- E1: dedicated Historical Hi/Lo sub-block ------------------------------


def _hilo_level(**overrides):
    level = {
        "above_price": True,
        "price_zone": 3500.0,
        "level_type": "structure",
        "sources": ["mhi:Jun"],
        "resting_volume": 0,
        "avg_volume": 0,
        "max_volume": 0,
        "traded_volume": 0,
        "persistence_pct": 0.0,
        "persistence_8h": 0.0,
        "newest_age_s": None,
        "oldest_age_s": None,
        "largest_resting_level": 0,
        "largest_resting_age_s": None,
        "block_flag": False,
        "distance_ticks": 200,
        "distance_category": "medium",
        "trend": "stable",
    }
    level.update(overrides)
    return level


def _twelve_near_resistances():
    """Twelve nearer non-hi/lo resistances that fill the nearest-12 render."""
    base = _heatmap_ctx()["heatmap_key_levels"][0]
    levels = []
    for i in range(12):
        lv = dict(base)
        lv.update(
            {
                "above_price": True,
                "price_zone": 3360.0 + i * 0.1,
                "sources": ["resting"],
                "level_type": "resting",
                "distance_ticks": 5 + i,
                "distance_category": "near",
            }
        )
        levels.append(lv)
    return levels


def test_hilo_block_renders_decoded_family_label():
    pb = PromptBuilder()
    # A far mhi:Jun pushed out of the nearest-12 by twelve nearer resistances
    # surfaces in the dedicated Historical Hi/Lo block (family-decoded label).
    levels = _twelve_near_resistances() + [_hilo_level()]  # mhi:Jun far at 3500
    out = pb._format_context_sections(_ctx(heatmap_key_levels=levels))
    assert "Historical Hi/Lo:" in out
    assert "[R] 3500.00 mHI(Jun)" in out


def test_hilo_block_omitted_when_no_hilo_levels():
    pb = PromptBuilder()
    # Plain resting level with no hi/lo tag -> no block.
    out = pb._format_context_sections(_heatmap_ctx())
    assert "Historical Hi/Lo:" not in out


def test_hilo_block_dedupes_against_nearest_twelve_resting_render():
    pb = PromptBuilder()
    # A confluence hi/lo that lands in the nearest-12 resting render must NOT
    # repeat in the Historical Hi/Lo block (rendered once, in the resting list).
    confluence = _heatmap_ctx()["heatmap_key_levels"][0]
    confluence = dict(confluence)
    confluence.update(
        {
            "above_price": True,
            "price_zone": 3360.0,
            "level_type": "confluence",
            "sources": ["resting", "dhi:0610"],
            "distance_ticks": 8,
        }
    )
    out = pb._format_context_sections(_ctx(heatmap_key_levels=[confluence]))
    # Shows in the resting render with the raw tag, but no dedicated block line.
    assert "src:resting+dhi:0610" in out
    assert "Historical Hi/Lo:" not in out


def test_hilo_block_caps_six_per_side_nearest_first():
    pb = PromptBuilder()
    # Twelve nearer resistances fill the nearest-12; 8 farther hi/lo levels then
    # all fall into the dedicated block, which caps at 6/side nearest-first.
    hilo = []
    for i in range(8):
        hilo.append(
            _hilo_level(
                price_zone=3500.0 + i,
                sources=[f"dhi:06{10 + i:02d}"],
                distance_ticks=200 + i,
            )
        )
    levels = _twelve_near_resistances() + hilo
    out = pb._format_context_sections(_ctx(heatmap_key_levels=levels))
    hilo_lines = [
        line for line in out.splitlines() if line.strip().startswith("[R] 35")
    ]
    assert len(hilo_lines) == 6
    # Farthest two (distance 206, 207) dropped.
    assert "dHI(0617)" not in out
    assert "dHI(0616)" not in out


# --- F3 / F13: absorption_at_levels new fields -----------------------------


def _at_levels_ctx(**row_overrides):
    row = {
        "outcome": "HELD",
        "level_outcome": "HELD",
        "price_level": 3346.0,
        "side": "BUY",
        "absorption_volume": 300,
        "level_role": "support",
        "level_price_zone": 3345.0,
        "level_avg_volume": 480,
        "current_volume_at_level": 410,
        "order_count_at_level": 6,
        "defender_type": "institutional",
        "detection_method": "VOLUME_DELTA",
        "volume_delta_ratio": 0.78,
        "resting_volume_at_start": 600,
        "level_persistence_pct": 0.55,
        "timestamp": "",
    }
    row.update(row_overrides)
    return _ctx(absorption_at_levels=[row])


def test_f3_at_levels_renders_detection_method_and_vdr():
    pb = PromptBuilder()
    out = pb._format_context_sections(_at_levels_ctx())
    assert "VOLUME_DELTA" in out
    assert "vdr:0.78" in out


def test_f3_at_levels_renders_age_from_timestamp_when_present():
    from datetime import datetime, timedelta, timezone

    ts = (datetime.now(timezone.utc) - timedelta(seconds=45)).isoformat()
    pb = PromptBuilder()
    out = pb._format_context_sections(_at_levels_ctx(timestamp=ts))
    assert "s ago" in out  # e.g. "45s ago"


def test_f3_at_levels_omits_age_when_timestamp_absent():
    pb = PromptBuilder()
    out = pb._format_context_sections(_at_levels_ctx(timestamp=""))
    assert "ago" not in out


def test_f13_at_levels_renders_baseline_and_level_persistence():
    pb = PromptBuilder()
    out = pb._format_context_sections(_at_levels_ctx())
    assert "baseline:600" in out
    assert "level_persist:55%" in out


def test_at_levels_renders_level_outcome_passthrough_values():
    pb = PromptBuilder()

    unknown = pb._format_context_sections(_at_levels_ctx(level_outcome="UNKNOWN"))
    broken = pb._format_context_sections(_at_levels_ctx(level_outcome="BROKEN"))
    held = pb._format_context_sections(_at_levels_ctx(level_outcome="HELD"))

    assert "  UNKNOWN" in unknown
    assert "  BROKEN" in broken
    assert "  HELD" in held


def test_at_levels_renders_swept_only_for_broken_outcome():
    pb = PromptBuilder()

    broken = pb._format_context_sections(
        _at_levels_ctx(level_outcome="BROKEN", level_swept=True)
    )
    unknown = pb._format_context_sections(
        _at_levels_ctx(level_outcome="UNKNOWN", level_swept=True)
    )

    assert "BROKEN(swept)" in broken
    assert "UNKNOWN" in unknown
    assert "UNKNOWN(swept)" not in unknown


def test_at_levels_missing_level_outcome_renders_question_mark():
    pb = PromptBuilder()

    out = pb._format_context_sections(_at_levels_ctx(level_outcome=""))

    assert "  ? " in out


# --- F4 / F15: liquidity_markers -------------------------------------------


def _dynamics_ctx(**dyn_overrides):
    dynamics = {
        "resting_depth_ratio": 1.2,
        "near_resting_depth_ratio": 0.9,
        "active_stacking": [
            {
                "price": 3344.0,
                "side": "BID",
                "delta": 250,
                "implication": "BULLISH",
                "size_bucket": "LARGE",
                "order_count": 7,
                "volume_before": 300,
                "volume_after": 550,
                "at_key_level": True,
                "window_seconds": 300,
            }
        ],
        "active_pulling": [
            {
                "price": 3352.0,
                "side": "ASK",
                "delta": -180,
                "implication": "BULLISH",
                "size_bucket": "MEDIUM",
                "order_count": 4,
                "volume_before": 400,
                "volume_after": 220,
                "at_key_level": False,
                "window_seconds": 75,
            }
        ],
        "mbo_event_counts_last_interval": {"add": 12, "delete": 5, "modify": 8},
    }
    dynamics.update(dyn_overrides)
    return _ctx(heatmap_dynamics=dynamics)


def test_f4_markers_render_implication_size_bucket_order_count_volume():
    pb = PromptBuilder()
    out = pb._format_context_sections(_dynamics_ctx())
    assert "BULLISH" in out
    assert "LARGE" in out
    assert "7ord" in out
    assert "300->550" in out


def test_markers_render_window_seconds_inside_brackets():
    pb = PromptBuilder()
    out = pb._format_context_sections(_dynamics_ctx())
    assert "300->550 300s]" in out
    assert "400->220 75s]" in out


def test_f16_markers_render_the_five_state_reading():
    """The state has to reach the prompt or the doctrine describes nothing.

    Two of the five states publish ``implication: NEUTRAL`` and they are
    opposite kinds of event, a far stack naming a target against a far pull
    carrying nothing. Without the state the model sees a column of NEUTRAL and
    no reason for any of it.
    """
    pb = PromptBuilder()
    out = pb._format_context_sections(
        _dynamics_ctx(
            active_stacking=[
                {"price": 3344.0, "side": "BID", "delta": 250,
                 "implication": "NEUTRAL", "marker_state": "MAGNET_TARGET",
                 "size_bucket": "LARGE", "order_count": 7,
                 "volume_before": 300, "volume_after": 550,
                 "at_key_level": True, "window_seconds": 300},
            ],
        )
    )
    assert "NEUTRAL MAGNET_TARGET" in out


def test_f16_absorption_renders_the_traded_size_and_other_states_do_not():
    """Absorption is a size question; the other four states are decided without it.

    A level that went away against four lots absorbed nothing, so the doctrine
    tells the reader to grade it, and a number the doctrine names has to be in
    the payload. Both arms come off ONE render so nothing but the state can
    explain the difference.
    """
    pb = PromptBuilder()
    out = pb._format_context_sections(
        _dynamics_ctx(
            active_stacking=[
                {"price": 3344.0, "side": "BID", "delta": 250,
                 "implication": "BULLISH", "marker_state": "DEFENDED_LEVEL",
                 "size_bucket": "LARGE", "order_count": 7,
                 "volume_before": 300, "volume_after": 550,
                 "traded_volume": 999, "at_key_level": True,
                 "window_seconds": 300},
            ],
            active_pulling=[
                {"price": 3352.0, "side": "ASK", "delta": -180,
                 "implication": "BEARISH", "marker_state": "ABSORPTION",
                 "size_bucket": "MEDIUM", "order_count": 4,
                 "volume_before": 400, "volume_after": 220,
                 "traded_volume": 412, "at_key_level": True,
                 "window_seconds": 75},
            ],
        )
    )
    assert "ABSORPTION 412trd" in out
    # The stacking marker carries a traded volume too and must NOT print it:
    # its state was decided without trades, so a size there would read as
    # evidence for a classification that never looked at it.
    assert "999trd" not in out
    assert "DEFENDED_LEVEL LARGE" in out


def test_f16_a_marker_from_the_old_scheme_renders_exactly_as_before():
    """No state, no token. Rows written by the four-way flip must not shift."""
    pb = PromptBuilder()
    out = pb._format_context_sections(_dynamics_ctx())
    assert "300->550 300s]" in out
    assert "[BULLISH LARGE" in out


def test_f14_prompt_omits_mbo_line_when_the_field_is_still_present():
    """F14: the renderer drops the line even when the dict still carries it.

    An F15 arm used to sit above this one, asserting the same thing for a
    dict with the field absent. F14 removed the emitter outright, so that
    arm could no longer fail either way and it is gone. The case that can
    still fail is this one: a dynamics dict that still has the key, which is
    what a synthetic or replay feed produces, and what any dict written
    before the emitter was removed still holds. Rendering the counts from
    either of those puts a number in front of the model that no longer
    describes the live book.
    """
    pb = PromptBuilder()
    out = pb._format_context_sections(
        _dynamics_ctx(mbo_event_counts_last_interval={"add": 12, "delete": 5, "modify": 8})
    )
    assert "MBO events" not in out
    # The positive control comes from the same render rather than from
    # loosening the line above: the marker section is built, so an empty
    # output cannot satisfy this test.
    assert "<liquidity_markers" in out
    assert "3344.00 BID +250" in out


# --- F7: hedging regime intensity + components -----------------------------


def _hedging_ctx(**hp_overrides):
    hp = {
        "score": 0.31,
        "direction": "BULLISH",
        "regime": "positive_gamma",
        "regime_intensity": 0.64,
        "gex_regime_score": 0.41,
        "wall_gravity": -0.22,
        "zero_gamma_score": 0.15,
        "pc_trend_score": -0.10,
        "narrative": "Positive GEX regime.",
    }
    hp.update(hp_overrides)
    return _ctx(hedging_pressure=hp)


def test_f7_hedging_regime_line_carries_intensity():
    pb = PromptBuilder()
    out = pb._format_context_sections(_hedging_ctx())
    assert "intensity 0.64" in out


def test_f7_hedging_components_line():
    pb = PromptBuilder()
    out = pb._format_context_sections(_hedging_ctx())
    assert "gex_regime=+0.4100" in out
    assert "wall_gravity=-0.2200" in out
    assert "zero_gamma=+0.1500" in out
    assert "pc_trend=-0.1000" in out


# --- F8: options gross/wall GEX + volumes + spot ---------------------------


def _options_ctx(**opt_overrides):
    opt = {
        "total_gex": 1_500_000,
        "gross_gex": 4_200_000,
        "call_wall_strike": 3360.0,
        "call_wall_gex": 900_000,
        "put_wall_strike": 3320.0,
        "put_wall_gex": 750_000,
        "zero_gamma": 3345.0,
        "pc_ratio": 0.85,
        "total_call_volume": 1200,
        "total_put_volume": 1020,
        "spot_price": 3348.0,
        "oi_coverage": 0.83,
        "gex_basis": "oi",
    }
    opt.update(opt_overrides)
    return _ctx(options=opt)


def test_f8_options_renders_gross_and_wall_gex():
    pb = PromptBuilder()
    out = pb._format_context_sections(_options_ctx())
    assert "gross 4,200,000" in out
    assert "GEX 900,000" in out
    assert "GEX 750,000" in out


def test_f8_options_renders_volumes_and_spot():
    pb = PromptBuilder()
    out = pb._format_context_sections(_options_ctx())
    assert "call vol 1200" in out
    assert "put vol 1020" in out
    assert "Spot: $3348.00" in out


def test_options_renders_oi_coverage_as_percent():
    # OI coverage (OI-weighted fraction of the GEX surface) renders as a percent
    # so the AI can discount GEX/walls when the chain is volume-dominated.
    pb = PromptBuilder()
    out = pb._format_context_sections(_options_ctx())
    assert "OI Coverage: 83%" in out


def test_options_renders_unmeasured_oi_coverage_as_na():
    pb = PromptBuilder()
    out = pb._format_context_sections(_options_ctx(oi_coverage=None))
    assert "OI Coverage: n/a" in out


def test_options_renders_measured_zero_oi_coverage_as_zero_percent():
    pb = PromptBuilder()
    out = pb._format_context_sections(_options_ctx(oi_coverage=0.0))
    assert "OI Coverage: 0%" in out


def test_options_renders_gex_basis_oi():
    # GEX basis tells the AI whether GEX/walls came from open interest (inventory)
    # or fell back to volume (flow) when OI coverage was too thin to trust.
    pb = PromptBuilder()
    out = pb._format_context_sections(_options_ctx())
    assert "GEX Basis: oi" in out


def test_options_renders_gex_basis_volume_fallback():
    pb = PromptBuilder()
    out = pb._format_context_sections(_options_ctx(gex_basis="volume_fallback"))
    assert "GEX Basis: volume_fallback" in out



def test_f11_calendar_renders_impact_forecast_previous_actual():
    pb = PromptBuilder()
    ctx = _ctx(
        calendar=[
            {
                "event_name": "CPI",
                "country": "USD",
                "minutes_until": 30,
                "impact": 3,
                "forecast": "3.1%",
                "previous": "3.2%",
                "actual": "3.0%",
            }
        ]
    )
    out = pb._format_context_sections(ctx)
    assert "impact:3" in out
    assert "forecast 3.1%" in out
    assert "prev 3.2%" in out
    assert "actual 3.0%" in out


def test_f11_calendar_omits_absent_optional_fields():
    pb = PromptBuilder()
    ctx = _ctx(
        calendar=[
            {"event_name": "Speech", "country": "USD", "minutes_until": 45}
        ]
    )
    out = pb._format_context_sections(ctx)
    assert "impact:" not in out
    assert "forecast" not in out
    assert "actual" not in out


# --- F14: SVI lag-k / dispersion / current-bucket fill ----------------------


def _svi_ctx(**svi_overrides):
    svi = {
        "flow_regime": "TRENDING_LONG",
        "instant_regime": "DRIFT_LONG",
        "snr": 1.75,
        "regime_age_seconds": 90,
        "buckets_completed": 12,
        "signed_pressure_short": 0.4,
        "signed_pressure_long": 0.3,
        "persistence_lag1": 0.5,
        "persistence_lag_k": [0.5, 0.3, 0.1],
        "imbalance_dispersion": 0.27,
        "run_length": 4,
        "sign_flip_rate": 0.2,
        "lead_corr_k": 0.18,
        "cum_signed_volume": 1500,
        "current_bucket_fill_pct": 0.6,
        "window_fill_pct": 0.9,
        "window_seconds": 300,
        "bucket_duration_seconds": 40,
    }
    svi.update(svi_overrides)
    return _ctx(svi=svi)


def test_f14_svi_renders_persistence_lag_k_and_dispersion():
    pb = PromptBuilder()
    out = pb._format_context_sections(_svi_ctx())
    assert "Persistence lag-k: [+0.50, +0.30, +0.10]" in out
    assert "imbalance dispersion: 0.270" in out


def test_f14_svi_renders_instant_regime_snr_and_age():
    pb = PromptBuilder()
    out = pb._format_context_sections(_svi_ctx())
    assert "Instant regime (unconfirmed, leads confirmed regime): DRIFT_LONG" in out
    assert "SNR (directional consistency" in out
    assert "+1.750" in out
    assert "confirmed regime age: 90s" in out


def test_f14_svi_renders_current_bucket_fill():
    pb = PromptBuilder()
    out = pb._format_context_sections(_svi_ctx())
    assert "fill=60%" in out


# --- F6: price-helper delegation prefers delta.last_price -------------------


def test_f6_price_helper_prefers_delta_last_price():
    # delta.last_price present and positive -> used over key-level reconstruction.
    price = PromptBuilder._current_price_from_context(
        {
            "delta": {"last_price": 3347.5},
            "heatmap_key_levels": [
                {"price_zone": 3300.0, "distance_ticks": 50, "above_price": True},
            ],
        }
    )
    assert price == 3347.5


def test_f6_price_helper_falls_back_to_key_levels():
    # No traded price -> key-level reconstruction (3340 + 10*0.10 = 3341.0).
    price = PromptBuilder._current_price_from_context(
        {
            "heatmap_key_levels": [
                {"price_zone": 3340.0, "distance_ticks": 10, "above_price": False},
            ]
        }
    )
    assert price == 3341.0


# --- F9: recap wired into BOTH prompts -------------------------------------


_PREV_SESSION = {
    "session_name": "LONDON",
    "session_cvd": 1200,
    "program_regime": "BUY_PROGRAM",
    "key_levels": [{"price": 3345.0, "role": "support"}],
}


def test_f9_signal_prompt_includes_recap_and_frame_flag():
    pb = PromptBuilder()
    ctx = _ctx(previous_session=_PREV_SESSION)
    _, user = pb.build_signal_prompt(ctx, macro_brief="Macro brief.")
    assert "Previous Session Recap" in user
    assert "During the prior London session" in user
    # <frame> claim is now true.
    assert "(recap included below)" in user


def test_f9_brief_prompt_includes_recap_and_frame_flag():
    pb = PromptBuilder()
    ctx = _ctx(previous_session=_PREV_SESSION)
    _, user = pb.build_brief_prompt(ctx)
    assert "Previous Session Recap" in user
    assert "During the prior London session" in user
    assert "(recap included below)" in user


def test_f9_no_recap_when_no_previous_session():
    pb = PromptBuilder()
    _, user = pb.build_signal_prompt(_ctx(), macro_brief="Macro brief.")
    assert "Previous Session Recap" not in user
    assert "(recap included below)" not in user


def test_brief_prompt_injects_previous_daily_only_when_supplied():
    pb = PromptBuilder()
    ctx = _ctx(instrument="GCM6")
    _, default_user = pb.build_brief_prompt(ctx)
    _, with_daily = pb.build_brief_prompt(ctx, previous_daily="DAILY BRIEF - prior\nCARRY_FORWARD: Watch 2342")

    assert "<previous_session_daily" not in default_user
    assert "<previous_session_daily" in with_daily
    assert "CARRY_FORWARD: Watch 2342" in with_daily


def test_daily_brief_prompt_labels_hourly_notes_as_context_only():
    pb = PromptBuilder()
    _, user = pb.build_daily_brief_prompt(
        _ctx(instrument="GCM6", timestamp="2026-06-30T21:00:00+00:00"),
        [{"generated_at": "2026-06-30T14:00:00+00:00", "killzone": "H14", "content": "Market rotated around 2347."}],
        prior_daily={"content": "DAILY BRIEF - prior\nCARRY_FORWARD: Neutral."},
    )

    assert "End-of-session facts (AUTHORITATIVE" in user
    assert "Intraday desk notes (CONTEXT ONLY" in user
    assert "Market rotated around 2347." in user
    assert "CARRY_FORWARD: Neutral." in user


def test_daily_brief_prompt_anchors_close_and_net_from_facts():
    pb = PromptBuilder()
    _, user = pb.build_daily_brief_prompt(
        _ctx(
            instrument="GCM6",
            timestamp="2026-06-30T21:00:00+00:00",
            delta={"last_price": 2348.0},
        ),
        [],
        prior_daily={
            "content": "DAILY BRIEF - GC - 2026-06-29 (session close 21:00 UTC)\n"
            "RANGE: high 2350.0 / low 2330.0 / close 2344.0 / net +2.0"
        },
    )

    # The session close and net are now explicit authoritative facts (not n/a).
    assert "Session close (last trade): 2348.00" in user
    assert "Prior session close: 2344.00" in user
    assert "Net vs prior close: +4.00 pts" in user


def test_daily_brief_prompt_close_facts_are_na_without_price_source():
    pb = PromptBuilder()
    _, user = pb.build_daily_brief_prompt(
        _ctx(instrument="GCM6", timestamp="2026-06-30T21:00:00+00:00"),
        [],
    )

    assert "Session close (last trade): n/a" in user
    assert "Net vs prior close: n/a" in user


def test_weekly_brief_prompt_uses_daily_briefs_as_authoritative_rows():
    pb = PromptBuilder()
    daily = """DAILY BRIEF - GCM6 - 2026-06-30 (session close 21:00 UTC)
SESSION_REGIME: BALANCE
RANGE: high 2355.0 / low 2338.5 / close 2348.0 / net +4.0 (+0.17%)
VALUE: POC 2347.0 | VAH 2352.0 | VAL 2342.0 | developing=no
HVNS: 2347.0
LVNS: 2340.0
LEVELS_DEFENDED: 2342.0 - held
LEVELS_BROKEN: none
FLOW_SUMMARY: CVD neutral; reward verdict DIVERGENT
OPTIONS_GAMMA: positive GEX, call wall 2360, put wall 2325
WHAT_CHANGED: Trend cooled into balance.
CARRY_FORWARD: Neutral bias; watch 2342.0 and 2352.0.
RISKS_NEXT_SESSION: Invalidation beyond value.

NARRATIVE: Balance carried forward.
"""
    _, user = pb.build_weekly_brief_prompt(
        _ctx(timestamp="2026-07-03T21:00:00+00:00"),
        [{"generated_at": "2026-06-30", "content": daily, "brief_type": "daily"}],
    )

    assert "This week's DAILY briefs (authoritative" in user
    assert "CARRY_FORWARD: Neutral bias" in user
    assert "## Daily Briefs This Week" not in user


# --- Tier-ranked liquidity targets + cob_blocks (Phase A render) ------------


def _ranked_target(**overrides):
    t = {
        "above_price": True,
        "price_zone": 3360.0,
        "distance_ticks": 50,
        "trend": "stable",
        "tier": "A",
        "tier_strong": True,
        "confluence": True,
        "block_age_s": 180.0,
        "largest_resting_level": 85,
        "placement_price": 3359.70,
        "qualifies_t1": True,
    }
    t.update(overrides)
    return t


def test_ranked_targets_render_tier_place_t1ok_tokens():
    pb = PromptBuilder()
    out = pb._format_context_sections(
        _ctx(heatmap_targets_ranked=[_ranked_target()])
    )
    assert "T1 [R]" in out
    assert "tier:A" in out
    assert "+strong" in out
    assert " conf" in out
    assert "blk:85@180s" in out
    assert "blk:85@180s?" not in out
    assert "place:3359.70" in out
    assert "t1ok" in out


def test_ranked_targets_mark_far_unverified_block_token():
    pb = PromptBuilder()
    out = pb._format_context_sections(
        _ctx(heatmap_targets_ranked=[_ranked_target(block_far_unverified=True)])
    )
    assert "blk:85@180s?" in out


def test_ranked_targets_render_more_than_three():
    pb = PromptBuilder()
    targets = [
        _ranked_target(price_zone=3350.0 + i, distance_ticks=40 + i, tier="B",
                       tier_strong=False, confluence=False, placement_price=None,
                       largest_resting_level=0)
        for i in range(5)
    ]
    out = pb._format_context_sections(_ctx(heatmap_targets_ranked=targets))
    for i in range(1, 6):
        assert f"T{i} [R]" in out


def _t1_line(out: str) -> str:
    """The T1 target line alone. The key-levels section renders its own ``src:``
    token, so a bare substring search over the whole render cannot tell which
    section answered."""
    return next(line for line in out.splitlines() if "T1 [R]" in line)


def test_ranked_targets_render_the_source_tags():
    """Once the grid admits more than one kind of level it has to say which kind
    each row is, or an admitted far stack reads as a book level at the same price.
    Same ``src:`` form the key-levels section three sections up already uses."""
    pb = PromptBuilder()
    out = pb._format_context_sections(
        _ctx(heatmap_targets_ranked=[_ranked_target(sources=["resting", "far_stack"])])
    )
    assert "src:resting+far_stack" in _t1_line(out)


def test_ranked_targets_omit_the_source_token_when_absent():
    """A row with no sources renders as it does today rather than as an empty
    token, so the unranked fallback list is unaffected."""
    pb = PromptBuilder()
    out = pb._format_context_sections(_ctx(heatmap_targets_ranked=[_ranked_target()]))
    assert "src:" not in _t1_line(out)


def test_ranked_targets_prefers_ranked_over_plain():
    pb = PromptBuilder()
    out = pb._format_context_sections(
        _ctx(
            heatmap_targets_ranked=[_ranked_target(price_zone=3360.0)],
            heatmap_targets=[{"above_price": True, "price_zone": 9999.0,
                              "distance_ticks": 1, "trend": "stable"}],
        )
    )
    assert "3360.00" in out
    assert "9999.00" not in out


def test_targets_fall_back_to_unranked_no_tier_tokens():
    pb = PromptBuilder()
    out = pb._format_context_sections(
        _ctx(
            heatmap_targets=[
                {"above_price": False, "price_zone": 3340.0,
                 "distance_ticks": 12, "trend": "building"}
            ]
        )
    )
    assert "T1 [S] 3340.00" in out
    assert "tier:" not in out
    assert "place:" not in out
    assert "t1ok" not in out


def test_cob_blocks_section_renders_when_present():
    pb = PromptBuilder()
    out = pb._format_context_sections(
        _ctx(
            cob_blocks=[
                {"price": 3360.00, "side": "ASK", "size": 120, "age_s": 95.0},
                {"price": 3340.00, "side": "BID", "size": 80, "age_s": 12.0},
            ]
        )
    )
    assert '<cob_blocks freshness="live" dimension="book-liquidity">' in out
    assert "3360.00 ASK 120 lots age:95s" in out
    assert "3340.00 BID 80 lots age:12s" in out
    assert "blocks beyond $50" not in out
    assert "unverified" not in out


def test_cob_blocks_far_unverified_renders_note_and_line_token():
    pb = PromptBuilder()
    out = pb._format_context_sections(
        _ctx(
            cob_blocks=[
                {
                    "price": 3360.00,
                    "side": "ASK",
                    "size": 120,
                    "age_s": 95.0,
                    "far_unverified": True,
                },
                {
                    "price": 3340.00,
                    "side": "BID",
                    "size": 80,
                    "age_s": 12.0,
                    "far_unverified": False,
                },
            ]
        )
    )
    assert (
        '<cob_blocks freshness="live" dimension="book-liquidity" '
        'note="blocks beyond $50 of mid: resting size cannot be '
        'delete-verified (may be stale)">'
    ) in out
    assert "3360.00 ASK 120 lots age:95s unverified" in out
    assert "3340.00 BID 80 lots age:12s\n" in out


def test_cob_blocks_section_absent_when_empty():
    pb = PromptBuilder()
    out = pb._format_context_sections(_ctx(cob_blocks=[]))
    assert "<cob_blocks" not in out
    out_missing = pb._format_context_sections(_ctx())
    assert "<cob_blocks" not in out_missing


# --- Level-reaction section (Phase C render) -------------------------------


def test_level_reaction_section_renders_tracked_and_confirmation():
    pb = PromptBuilder()
    state = {
        "tracked": [
            {
                "price": 3345.0,
                "role": "support",
                "tier": "A",
                "state": "S1_CONFIRMED",
                "scenario": "S1_CONFIRMED",
                "confidence": 0.8,
                "block_size": 120,
                "block_age_s": 200.0,
                "distance_ticks": 5,
                "test_count": 2,
                "evidence": {"signed_flow": 400},
            }
        ],
        "phantom_prices": [],
        "last_confirmation": {
            "scenario": "S1_CONFIRMED",
            "price": 3345.0,
            "role": "support",
            "tier": "A",
            "timestamp": "",
            "confidence": 0.8,
        },
    }
    out = pb._format_context_sections(_ctx(level_reaction=state))
    assert '<level_reaction freshness="live" dimension="book-liquidity">' in out
    assert "[S] 3345.00 support tier:A state:S1_CONFIRMED" in out
    assert "scenario:S1_CONFIRMED" in out
    assert "tests:2" in out
    assert "last_confirmation: S1_CONFIRMED @ 3345.00" in out


def test_level_reaction_renders_scenario_and_confirmation_age_suffixes():
    from datetime import datetime, timedelta, timezone

    ts = (datetime.now(timezone.utc) - timedelta(seconds=250)).isoformat()
    pb = PromptBuilder()
    state = {
        "tracked": [
            {
                "price": 3345.0,
                "role": "support",
                "tier": "A",
                "state": "S1_CONFIRMED",
                "scenario": "S1_CONFIRMED",
                "last_scenario_ts": ts,
                "confidence": 0.8,
                "test_count": 2,
            }
        ],
        "last_confirmation": {
            "scenario": "S1_CONFIRMED",
            "price": 3345.0,
            "role": "support",
            "tier": "A",
            "timestamp": ts,
            "confidence": 0.8,
        },
    }
    out = pb._format_context_sections(_ctx(level_reaction=state))

    assert "scenario:S1_CONFIRMED(4m)" in out
    assert "last_confirmation: S1_CONFIRMED(4m) @ 3345.00" in out


def test_level_reaction_missing_bad_timestamps_do_not_render_suffixes():
    pb = PromptBuilder()
    state = {
        "tracked": [
            {
                "price": 3345.0,
                "role": "support",
                "tier": "A",
                "state": "S1_CONFIRMED",
                "scenario": "S1_CONFIRMED",
                "confidence": 0.8,
                "test_count": 2,
            }
        ],
        "last_confirmation": {
            "scenario": "S1_CONFIRMED",
            "price": 3345.0,
            "role": "support",
            "tier": "A",
            "timestamp": "not-a-timestamp",
            "confidence": 0.8,
        },
    }
    out = pb._format_context_sections(_ctx(level_reaction=state))

    assert "scenario:S1_CONFIRMED conf" in out
    assert "last_confirmation: S1_CONFIRMED @ 3345.00" in out


def test_level_reaction_section_omitted_when_empty_or_missing():
    pb = PromptBuilder()
    # Empty state (no tracked levels, no confirmation) -> omitted.
    empty = {"tracked": [], "phantom_prices": [], "last_confirmation": None}
    assert "<level_reaction" not in pb._format_context_sections(_ctx(level_reaction=empty))
    # Key absent entirely -> omitted.
    assert "<level_reaction" not in pb._format_context_sections(_ctx())


# Phase E — demand/supply weighting (legend roles, reward_check, decision
# relevance, bias_status squeeze attrs, brief squeeze line, 0DTE sub-block)



def test_e1_legend_contains_role_class_sentences():
    pb = PromptBuilder()
    out = pb._format_context_sections(_ctx())
    assert "Rows play roles" in out
    assert "Trigger / Validator (axis R: were the aggressors rewarded?)" in out
    assert "Confirmer (opposing = one-tier haircut, never standalone WAIT)" in out
    assert "Map / Tiebreaker" in out
    assert (
        "Inside archetype D (SQUEEZE) the flow-alignment reading inverts" in out
    )
    assert "WAIT_FLOW_DISAGREE / WAIT_BOOK_DEFENSE are suspended" in out


# --- E2: reward_check line --------------------------------------------------


def _delta_ctx(timeframes: dict) -> dict:
    return _ctx(delta={"session_cvd": 0, "timeframes": timeframes})


def test_e2_reward_check_rewarded_case():
    pb = PromptBuilder()
    # 5m: delta +200 (>= 200 floor), returns +6.0 (>= 5.0 floor), same sign -> REWARDED.
    out = pb._format_context_sections(
        _delta_ctx({"5m": {"delta": 200, "returns_points": 6.0, "window_fill_pct": 0.9}})
    )
    assert "reward_check: 5m=REWARDED" in out


def test_e2_reward_check_unrewarded_buy_case():
    pb = PromptBuilder()
    # 15m: delta +600 (>= 500 floor, BUY aggressors); returns +1.0 (same sign but
    # below the 12.5 floor) -> aggressors right, price hasn't paid -> UNREWARDED(BUY).
    out = pb._format_context_sections(
        _delta_ctx({"15m": {"delta": 600, "returns_points": 1.0, "window_fill_pct": 0.9}})
    )
    assert "reward_check: 15m=UNREWARDED(BUY)" in out


def test_e2_reward_check_divergent_sell_case():
    pb = PromptBuilder()
    # delta -700 (>= 600 floor) -> SELL aggressors; returns positive (price moved
    # AGAINST the heavy one-sided delta) -> DIVERGENT(SELL).
    out = pb._format_context_sections(
        _delta_ctx({"30m": {"delta": -700, "returns_points": 2.5, "window_fill_pct": 0.9}})
    )
    assert "reward_check: 30m=DIVERGENT(SELL)" in out


def test_e2_reward_check_divergent_buy_case():
    pb = PromptBuilder()
    # 15m: delta +600 (>= 500 floor, BUY aggressors) but returns -1.0 (opposite sign:
    # price moved against the buyers) -> DIVERGENT(BUY).
    out = pb._format_context_sections(
        _delta_ctx({"15m": {"delta": 600, "returns_points": -1.0, "window_fill_pct": 0.9}})
    )
    assert "reward_check: 15m=DIVERGENT(BUY)" in out


def test_e2_reward_check_flat_zero_returns_unrewarded():
    pb = PromptBuilder()
    # delta +600 (>= 500 floor, BUY aggressors) but returns exactly 0.0 (price
    # pinned to the tick — sparse/overnight tape). A flat window is NOT opposite
    # sign, so it must read UNREWARDED(BUY) (aggressors not yet paid), never
    # DIVERGENT (which is reserved for price moving AGAINST the flow).
    out = pb._format_context_sections(
        _delta_ctx({"15m": {"delta": 600, "returns_points": 0.0, "window_fill_pct": 0.9}})
    )
    assert "reward_check: 15m=UNREWARDED(BUY)" in out
    assert "DIVERGENT" not in out


def test_e2_reward_check_skips_low_fill():
    pb = PromptBuilder()
    out = pb._format_context_sections(
        _delta_ctx({"5m": {"delta": 200, "returns_points": 3.0, "window_fill_pct": 0.4}})
    )
    assert "reward_check" not in out


def test_e2_reward_check_skips_small_delta():
    pb = PromptBuilder()
    # delta 100 below the 5m floor (200) -> skipped, no verdicts -> no line.
    out = pb._format_context_sections(
        _delta_ctx({"5m": {"delta": 100, "returns_points": 3.0, "window_fill_pct": 0.9}})
    )
    assert "reward_check" not in out


def test_e2_reward_check_skips_missing_returns():
    pb = PromptBuilder()
    # returns_points absent entirely -> the helper's None branch skips the TF.
    out = pb._format_context_sections(
        _delta_ctx({"5m": {"delta": 200, "window_fill_pct": 0.9}})
    )
    assert "reward_check" not in out


def test_e2_reward_check_absent_when_no_verdicts():
    pb = PromptBuilder()
    # Unknown TF key -> skipped; no verdicts -> line omitted entirely.
    out = pb._format_context_sections(
        _delta_ctx({"42m": {"delta": 999, "returns_points": 9.0, "window_fill_pct": 0.9}})
    )
    assert "reward_check" not in out


def test_e2_reward_check_multi_tf_display_order():
    pb = PromptBuilder()
    out = pb._format_context_sections(
        _delta_ctx(
            {
                "5m": {"delta": 200, "returns_points": 6.0, "window_fill_pct": 0.9},
                "15m": {"delta": 600, "returns_points": -1.0, "window_fill_pct": 0.9},
                "30m": {"delta": 700, "returns_points": -1.0, "window_fill_pct": 0.9},
            }
        )
    )
    assert (
        "reward_check: 5m=REWARDED 15m=DIVERGENT(BUY) 30m=DIVERGENT(BUY)" in out
    )


# --- B-3: reward_check returns-floor realignment ---------------------------


def test_b3_reward_check_returns_floor_boundary_5m():
    pb = PromptBuilder()
    # returns exactly at the 5m returns floor (5.0) -> REWARDED (>= is inclusive).
    at_floor = pb._format_context_sections(
        _delta_ctx({"5m": {"delta": 200, "returns_points": 5.0, "window_fill_pct": 0.9}})
    )
    assert "reward_check: 5m=REWARDED" in at_floor
    # Just below the floor -> UNREWARDED despite matching sign.
    below = pb._format_context_sections(
        _delta_ctx({"5m": {"delta": 200, "returns_points": 4.99, "window_fill_pct": 0.9}})
    )
    assert "reward_check: 5m=UNREWARDED(BUY)" in below


def test_b3_reward_check_10m_rewarded_uses_doubled_floors():
    pb = PromptBuilder()
    # 10m floors are exactly double the 5m ones: delta 400, returns 10.0.
    out = pb._format_context_sections(
        _delta_ctx({"10m": {"delta": 400, "returns_points": 11.0, "window_fill_pct": 0.9}})
    )
    assert "reward_check: 10m=REWARDED" in out


def test_b3_reward_check_10m_below_doubled_returns_floor_unrewarded():
    pb = PromptBuilder()
    # delta clears the 400 floor but returns +6.0 is below the 10m floor (10.0).
    out = pb._format_context_sections(
        _delta_ctx({"10m": {"delta": 400, "returns_points": 6.0, "window_fill_pct": 0.9}})
    )
    assert "reward_check: 10m=UNREWARDED(BUY)" in out


# --- B-1: returns-unavailable (None) propagation ---------------------------


def test_b1_delta_section_renders_na_for_none_returns():
    pb = PromptBuilder()
    # A window whose returns are unavailable (None) renders "n/a" on the Returns
    # line, never a misleading +0.00 flat reading.
    out = pb._format_context_sections(
        _delta_ctx(
            {
                "5m": {"delta": 50, "returns_points": None, "returns_pct": None,
                       "window_fill_pct": 0.9},
            }
        )
    )
    assert "5m: n/a" in out
    assert "5m: +0.00" not in out


def test_b1_reward_check_skips_tf_with_none_returns():
    pb = PromptBuilder()
    # delta clears the 5m floor, but returns are None -> the TF yields no verdict
    # and (being the only TF) the whole reward_check line is omitted.
    out = pb._format_context_sections(
        _delta_ctx(
            {"5m": {"delta": 300, "returns_points": None, "window_fill_pct": 0.9}}
        )
    )
    assert "reward_check" not in out


# --- E3: decision relevance additions --------------------------------------


def test_e3_armed_watch_outranks_svi_regime_shift():
    pb = PromptBuilder()
    ctx = _ctx(
        bias={"squeeze_watch": "LONG", "squeeze_watch_armed_minutes": 37},
        svi={"flow_regime": "TRENDING_LONG", "signed_pressure_short": 0.4},
    )
    out = pb._format_decision_relevance(ctx)
    assert "SQUEEZE_WATCH armed LONG (37 min)" in out
    assert "evaluate archetype D explicitly" in out
    # Top-1 surfacing — the SVI item must NOT be the chosen one.
    assert "SVI flow_regime" not in out


# --- E4: bias_status squeeze attributes ------------------------------------


class _FakeBiasStatus:
    def __init__(self, squeeze_watch="NONE", armed_minutes=0):
        self.status = "HOLDS"
        self.new_bias = None
        self.fired_trigger = None
        self.squeeze_watch = squeeze_watch
        self.squeeze_watch_armed_minutes = armed_minutes


def test_e4_bias_status_renders_squeeze_attrs():
    pb = PromptBuilder()
    ctx = _ctx()
    _, user = pb.build_signal_prompt(
        ctx,
        macro_brief="Macro brief.",
        bias_status=_FakeBiasStatus(squeeze_watch="LONG", armed_minutes=37),
    )
    assert 'squeeze_watch="LONG"' in user
    assert 'armed_minutes="37"' in user


def test_e4_bias_status_squeeze_attrs_default_none():
    pb = PromptBuilder()
    ctx = _ctx()
    _, user = pb.build_signal_prompt(
        ctx, macro_brief="Macro brief.", bias_status=_FakeBiasStatus()
    )
    assert 'squeeze_watch="NONE"' in user
    assert 'armed_minutes="0"' in user



def test_e5_brief_prompt_renders_squeeze_line_when_armed():
    pb = PromptBuilder()
    _, user = pb.build_brief_prompt(
        _ctx(), squeeze_watch="LONG", squeeze_watch_armed_minutes=37
    )
    assert '<squeeze_watch armed="LONG" minutes="37"/>' in user


def test_e5_brief_prompt_omits_squeeze_line_when_none():
    pb = PromptBuilder()
    _, user = pb.build_brief_prompt(_ctx(), squeeze_watch="NONE")
    assert "<squeeze_watch" not in user


# --- E6: 0DTE options sub-block --------------------------------------------


def _options_0dte():
    return {
        "spot_price": 3348.0,
        "call_wall_strike": 3360.0,
        "put_wall_strike": 3320.0,
        "zero_gamma": 3345.0,
        "total_gex": -1_200_000,
        "hedging_score": -0.42,
        "hedging_direction": "BEARISH",
        "regime": "MOMENTUM",
        "timestamp": "2026-06-11T14:00:00+00:00",
    }


def test_e6_0dte_subblock_renders_when_present_and_fresh():
    pb = PromptBuilder()
    out = pb._format_context_sections(
        _ctx(options=_options_ctx()["options"], options_0dte=_options_0dte())
    )
    assert "0DTE: spot $3348.00" in out
    assert "call wall $3360.00 / put wall $3320.00" in out
    assert "zero gamma $3345.00" in out
    assert "total GEX -1,200,000" in out
    assert "hedging -0.4200 (BEARISH)" in out
    assert "regime MOMENTUM" in out
    assert "weighting: lean 0DTE ~60/40 over broader-DTE structure" in out


def test_e6_0dte_subblock_omitted_when_absent():
    pb = PromptBuilder()
    out = pb._format_context_sections(_ctx(options=_options_ctx()["options"]))
    # Standard options block present, but no 0DTE sub-block.
    assert "<options " in out
    assert "0DTE" not in out
    assert "weighting: lean 0DTE" not in out


def test_e6_0dte_subblock_omitted_when_stale():
    pb = PromptBuilder()
    ctx = _ctx(options=_options_ctx()["options"], options_0dte=_options_0dte())
    ctx["_freshness_meta"] = {"options": {"freshness": "stale", "data_age_seconds": 9999}}
    out = pb._format_context_sections(ctx)
    assert "0DTE" not in out
    assert "weighting: lean 0DTE" not in out


def test_e6_options_block_byte_identical_when_0dte_absent():
    pb = PromptBuilder()
    opt = _options_ctx()["options"]
    without = pb._format_context_sections(_ctx(options=opt))
    # The standard options body must be unchanged by the (absent) 0DTE feature.
    start = without.index("<options ")
    end = without.index("</options>") + len("</options>")
    options_section = without[start:end]
    assert "0DTE" not in options_section
    assert options_section.rstrip().endswith("</options>")


# Specialist panel (Phase 4) — optional specialist_panel arg on both prompts.
# Empty ⇒ BYTE-IDENTICAL to today; non-empty ⇒ panel injected + raw sections
# relabelled <evidence_only>.

_PANEL = "<specialist_panel id=\"p1\"><flow_vote vote=\"+1\"/></specialist_panel>"


def _panel_ctx():
    return _ctx(
        previous_session=_PREV_SESSION,
        svi=_svi_ctx()["svi"],
        delta={"session_cvd": 0, "timeframes": {
            "5m": {"delta": 200, "returns_points": 6.0, "window_fill_pct": 0.9}}},
        options=_options_ctx()["options"],
    )


def test_brief_prompt_byte_identical_when_panel_empty():
    pb = PromptBuilder()
    ctx = _panel_ctx()
    s0, u0 = pb.build_brief_prompt(ctx)
    s1, u1 = pb.build_brief_prompt(ctx, specialist_panel="")
    assert s0 == s1
    assert u0 == u1
    assert "<specialist_panel" not in u0
    assert "<evidence_only" not in u0


def test_signal_prompt_byte_identical_when_panel_empty():
    pb = PromptBuilder()
    ctx = _panel_ctx()
    s0, u0 = pb.build_signal_prompt(ctx, macro_brief="Macro brief.")
    s1, u1 = pb.build_signal_prompt(ctx, macro_brief="Macro brief.", specialist_panel="")
    assert s0 == s1
    assert u0 == u1
    assert "<specialist_panel" not in u0
    assert "<evidence_only" not in u0


def test_brief_prompt_injects_panel_and_relabels_evidence_only():
    pb = PromptBuilder()
    ctx = _panel_ctx()
    # The prompt_builder's own dimensions legend is emitted on the prod path...
    _, u_empty = pb.build_brief_prompt(ctx)
    assert "Rows play roles" in u_empty
    # ...but SUPPRESSED when a panel is present (the F4 fix). See the signal-prompt
    # sibling for why the role trailer (not the shared rows) is the only correct
    # suppression discriminator.
    _, u = pb.build_brief_prompt(ctx, specialist_panel=_PANEL)
    assert _PANEL in u
    assert "<evidence_only" in u
    assert "</evidence_only>" in u
    assert "sole votable ledger" in u
    assert "Rows play roles" not in u
    # The panel leads the wrapped raw sections.
    assert u.index(_PANEL) < u.index("<evidence_only")


def test_signal_prompt_injects_panel_and_relabels_evidence_only():
    pb = PromptBuilder()
    ctx = _panel_ctx()
    # The prompt_builder's own dimensions legend is emitted on the prod path...
    _, u_empty = pb.build_signal_prompt(ctx, macro_brief="Macro brief.")
    assert "Rows play roles" in u_empty
    # ...but SUPPRESSED when a panel is present (the F4 fix): the panel ships its
    # own collinearity legend inside <specialist_panel>, so the brain is not handed
    # two dimension tables. Both legends now render the SAME five rows from
    # `ai.dimension_ledger`, so every row — and the shared "1. FLOW (collinear ->
    # ONE vote)" wording — is useless as a discriminator. The "Rows play roles"
    # trailer is the only line unique to the prompt_builder legend.
    _, u = pb.build_signal_prompt(ctx, macro_brief="Macro brief.", specialist_panel=_PANEL)
    assert _PANEL in u
    assert "<evidence_only" in u
    assert "</evidence_only>" in u
    assert "Rows play roles" not in u
    # The panel leads the wrapped raw sections.
    assert u.index(_PANEL) < u.index("<evidence_only")


# --- Finding 4: the system-prompt five-dimension override addendum ----------
# The system prompt outranks the user message, so when a panel is present it must
# restate the code-owned ledger: FIVE dimensions, absorption folded into
# book-liquidity and volume_profile not votable at all. When the panel is empty
# the system prompt is byte-identical to prod.

_ADDENDUM_MARKER = "SPECIALIST PANEL OVERRIDE (authoritative when present)"
_ADDENDUM_FIVE = "There are FIVE votable dimensions"


def test_signal_system_addendum_present_only_when_panel_present():
    pb = PromptBuilder()
    ctx = _panel_ctx()
    s_empty, _ = pb.build_signal_prompt(ctx, macro_brief="Macro brief.")
    s_panel, _ = pb.build_signal_prompt(
        ctx, macro_brief="Macro brief.", specialist_panel=_PANEL
    )
    # Empty panel ⇒ NO addendum (prod byte-identity).
    assert _ADDENDUM_MARKER not in s_empty
    # Non-empty panel ⇒ addendum appended, restating the code-owned ledger.
    assert _ADDENDUM_MARKER in s_panel
    assert _ADDENDUM_FIVE in s_panel
    assert "absorption is NOT a separate dimension" in s_panel
    assert "Volume Profile is NOT votable" in s_panel
    # The override APPENDS — the original system prompt is preserved ahead of it.
    assert s_panel.startswith(s_empty)


def test_brief_system_addendum_present_only_when_panel_present():
    pb = PromptBuilder()
    ctx = _panel_ctx()
    s_empty, _ = pb.build_brief_prompt(ctx)
    s_panel, _ = pb.build_brief_prompt(ctx, specialist_panel=_PANEL)
    assert _ADDENDUM_MARKER not in s_empty
    assert _ADDENDUM_MARKER in s_panel
    assert _ADDENDUM_FIVE in s_panel
    assert s_panel.startswith(s_empty)


# --- A blank flip level says WHICH blank, on both options surfaces ----------
# One-sided is a measured fact about the book; the other three nulls are
# unknowns. Diagnosis: tasks/specialist-panel-fixes-2026-08-28.md.

_NO_FLIP = "no flip in profile range"


def test_a_one_sided_book_renders_no_flip_not_na():
    pb = PromptBuilder()
    out = pb._format_context_sections(
        _options_ctx(zero_gamma=None, zero_gamma_status="one_sided")
    )
    assert f"- Zero Gamma: {_NO_FLIP}" in out
    assert "Zero Gamma: n/a" not in out


def test_an_unknown_blank_still_renders_na():
    # Load-bearing: rendering EVERY null as one-sided passes the test above and
    # puts the ambiguity straight back, the other way round.
    pb = PromptBuilder()
    for status in ("not_computed", "no_contribs", "bad_spot"):
        out = pb._format_context_sections(
            _options_ctx(zero_gamma=None, zero_gamma_status=status)
        )
        assert "- Zero Gamma: n/a" in out, status
        assert "no flip" not in out, status


def test_a_blank_with_no_status_key_still_renders_na():
    pb = PromptBuilder()
    out = pb._format_context_sections(_options_ctx(zero_gamma=None))
    assert "- Zero Gamma: n/a" in out
    assert "no flip" not in out


def test_a_present_level_ignores_the_status():
    pb = PromptBuilder()
    out = pb._format_context_sections(_options_ctx(zero_gamma_status="one_sided"))
    assert "- Zero Gamma: $3345.00" in out
    assert "no flip" not in out


def _0dte_blank(status: str | None) -> dict:
    o = _options_0dte() | {"zero_gamma": None}
    if status is not None:
        o["zero_gamma_status"] = status
    return o


def test_the_0dte_subblock_renders_no_flip_for_a_one_sided_book():
    pb = PromptBuilder()
    out = pb._format_context_sections(
        _ctx(options=_options_ctx()["options"], options_0dte=_0dte_blank("one_sided"))
    )
    assert f"zero gamma {_NO_FLIP}" in out


def test_the_0dte_subblock_keeps_na_for_an_unknown_blank():
    pb = PromptBuilder()
    for status in ("not_computed", None):
        out = pb._format_context_sections(
            _ctx(options=_options_ctx()["options"], options_0dte=_0dte_blank(status))
        )
        assert "zero gamma n/a" in out, status
        assert "no flip" not in out, status
