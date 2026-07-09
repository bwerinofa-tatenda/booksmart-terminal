from booksmart.ai.prompt_builder import PromptBuilder


_VP_STATE = {
    "instrument": "GCM6",
    "total_volume": 5000,
    "poc": 3350.0,
    "poc_volume": 1200,
    "poc_delta": 150,
    "value_area_high": 3354.0,
    "value_area_low": 3346.0,
    "value_area_pct": 0.70,
    "session_high": 3360.0,
    "session_low": 3340.0,
    "coverage_start": None,
    "coverage_end": None,
    "high_volume_nodes": [
        {
            "price": 3358.0,
            "volume": 900,
            "delta": -40,
            "buy_volume": 430,
            "sell_volume": 470,
        },
        {
            "price": 3344.0,
            "volume": 850,
            "delta": 60,
            "buy_volume": 455,
            "sell_volume": 395,
        },
    ],
    "low_volume_nodes": [],
    "prior_day": None,
    "naked_prior_pocs": [],
}


def _vp_context(**overrides):
    vp = {**_VP_STATE, **overrides.pop("volume_profile", {})}
    ctx = {
        "volume_profile": vp,
        "_freshness_meta": {
            "volume_profile": {"freshness": "live", "coverage_complete": True},
        },
    }
    ctx.update(overrides)
    return ctx


def test_volume_profile_block_renders_when_present():
    pb = PromptBuilder()
    output = pb._format_context_sections(_vp_context())

    assert "<volume_profile" in output
    assert 'freshness="live"' in output
    assert "POC: 3350.00" in output
    assert "Value Area (70%): 3346.00 (VAL) — 3354.00 (VAH)" in output
    assert "Session range: 3340.00 — 3360.00" in output
    assert "High Volume Nodes" in output
    assert "3358.00" in output
    assert "3344.00" in output


def test_volume_profile_block_absent_when_missing():
    pb = PromptBuilder()
    output = pb._format_context_sections({"_freshness_meta": {}})

    assert "<volume_profile" not in output


def test_volume_profile_block_absent_when_no_poc():
    # Empty profile: get_state returns poc=None — block must not render.
    pb = PromptBuilder()
    empty_vp = {**_VP_STATE, "poc": None, "poc_volume": None, "poc_delta": None}
    output = pb._format_context_sections(_vp_context(volume_profile={"poc": None,
                                                                     "poc_volume": None,
                                                                     "poc_delta": None}))
    assert empty_vp["poc"] is None
    assert "<volume_profile" not in output


def test_volume_profile_developing_va_line_renders_when_present():
    pb = PromptBuilder()
    ctx = _vp_context(
        volume_profile={
            "developing_value_area_low": 3349.0,
            "developing_value_area_high": 3352.0,
            "developing_poc": 3350.5,
            "developing_coverage_minutes": 95.0,
        }
    )
    output = pb._format_context_sections(ctx)

    assert "Developing Value Area (~95min trailing): 3349.00 (dVAL) — 3352.00 (dVAH)" in output
    assert "developing POC 3350.50" in output


def test_volume_profile_developing_va_line_absent_when_keys_missing():
    pb = PromptBuilder()
    # _VP_STATE has no developing_* keys -> the developing line must not render.
    output = pb._format_context_sections(_vp_context())

    assert "Developing Value Area" not in output


def test_volume_profile_prior_day_line_renders():
    pb = PromptBuilder()
    ctx = _vp_context(
        volume_profile={
            "prior_day": {
                "date": "2026-06-02",
                "poc": 3330.0,
                "value_area_high": 3338.0,
                "value_area_low": 3322.0,
            }
        }
    )
    output = pb._format_context_sections(ctx)

    assert "Prior day (reference levels):" in output
    assert "POC=3330.00" in output
    assert "VAH=3338.00" in output
    assert "VAL=3322.00" in output


def test_volume_profile_low_volume_node_line_renders():
    pb = PromptBuilder()
    ctx = _vp_context(
        volume_profile={
            "low_volume_nodes": [
                {"price": 3348.0, "volume": 120},
                {"price": 3356.0, "volume": 90},
            ],
        }
    )
    output = pb._format_context_sections(ctx)

    assert "Low Volume Nodes (thin / fast-traverse prices):" in output
    assert "3348.00 (vol:120)" in output
    assert "3356.00 (vol:90)" in output


def test_volume_profile_profile_basis_line_renders_with_coverage():
    pb = PromptBuilder()
    ctx = _vp_context(
        volume_profile={
            "coverage_start": "2026-06-03T22:00:00+00:00",
            "coverage_end": "2026-06-04T12:30:00+00:00",
        }
    )
    output = pb._format_context_sections(ctx)

    assert "Profile basis: 5000 contracts, 22:00–12:30 UTC" in output


def test_volume_profile_profile_basis_line_omits_without_coverage():
    pb = PromptBuilder()
    output = pb._format_context_sections(_vp_context())

    assert "Profile basis:" not in output


def test_volume_profile_naked_prior_pocs_line_renders():
    pb = PromptBuilder()
    ctx = _vp_context(
        volume_profile={
            "naked_prior_pocs": [
                {"price": 3332.0, "date": "2026-06-01", "age_days": 3},
                {"price": 3328.5, "date": "2026-05-29", "age_days": 5},
            ],
        }
    )
    output = pb._format_context_sections(ctx)

    assert "Naked prior POCs (untested):" in output
    assert "3332.00 (2026-06-01, 3d)" in output
    assert "3328.50 (2026-05-29, 5d)" in output


def test_volume_profile_roles_by_position_vs_current_price():
    # A nearby key level lets the builder reconstruct current price.
    # nearest level above price at 3351.0, 5 ticks away -> current ~= 3350.5.
    pb = PromptBuilder()
    ctx = _vp_context(
        heatmap_key_levels=[
            {"price_zone": 3351.0, "distance_ticks": 5, "above_price": True},
        ]
    )
    output = pb._format_context_sections(ctx)

    # POC 3350.0 sits below ~3350.5 -> support; HVN 3358.0 above -> resistance.
    assert "POC: 3350.00 (support)" in output
    assert "3358.00 (resistance)" in output
    assert "3344.00 (support)" in output


def test_volume_profile_omits_roles_when_no_current_price():
    pb = PromptBuilder()
    output = pb._format_context_sections(_vp_context())

    # No heatmap_key_levels -> no current price -> no role labels.
    assert "(support)" not in output
    assert "(resistance)" not in output
    assert "POC: 3350.00 (vol:" in output


def test_current_price_from_context_below_level():
    # Level below price -> current = price_zone + distance.
    price = PromptBuilder._current_price_from_context(
        {"heatmap_key_levels": [
            {"price_zone": 3340.0, "distance_ticks": 10, "above_price": False},
        ]}
    )
    assert price == 3341.0


def test_current_price_from_context_none_when_no_levels():
    assert PromptBuilder._current_price_from_context({}) is None
    assert PromptBuilder._current_price_from_context({"heatmap_key_levels": []}) is None
