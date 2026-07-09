from __future__ import annotations

import pytest

from booksmart.indicators.liquidity.tiering import (
    TierConfig,
    classify_target_tier,
    place_in_front,
    rank_targets,
    tier_config_from_heatmap,
)


def _level(**overrides) -> dict:
    base = {
        "price_zone": 4500.0,
        "zone_width_ticks": 20,
        "block_flag": False,
        "resting_volume": 0,
        "largest_resting_level": 0,
        "largest_resting_age_s": None,
        "level_type": "structure",
        "sources": [],
        "above_price": True,
        "distance_ticks": 50,
    }
    base.update(overrides)
    return base


def _cfg(**overrides) -> TierConfig:
    return TierConfig(**overrides)


# --- classify_target_tier -------------------------------------------------


def test_block_flag_resting_is_tier_a() -> None:
    level = _level(block_flag=True, level_type="resting")
    assert classify_target_tier(level, None, _cfg()) == "A"


def test_block_flag_confluence_is_tier_a() -> None:
    level = _level(block_flag=True, level_type="confluence")
    assert classify_target_tier(level, None, _cfg()) == "A"


def test_block_flag_on_structure_is_not_tier_a() -> None:
    # block_flag set but level_type structure -> not resting-like -> C.
    level = _level(block_flag=True, level_type="structure")
    assert classify_target_tier(level, None, _cfg()) == "C"


def test_resting_no_block_is_tier_b() -> None:
    level = _level(level_type="resting", resting_volume=120)
    assert classify_target_tier(level, None, _cfg()) == "B"


def test_resting_zero_volume_is_tier_c() -> None:
    level = _level(level_type="resting", resting_volume=0)
    assert classify_target_tier(level, None, _cfg()) == "C"


def test_structure_only_is_tier_c() -> None:
    level = _level(level_type="structure", resting_volume=500)
    assert classify_target_tier(level, None, _cfg()) == "C"


def test_cob_block_inside_bin_on_role_side_promotes_to_a() -> None:
    # Above-price level (resistance) matches an ASK block within the bin half.
    level = _level(
        level_type="resting",
        resting_volume=40,
        above_price=True,
        price_zone=4500.0,
        zone_width_ticks=20,
    )
    # bin half = 20 * 0.10 / 2 = 1.0; block at 4500.8 is inside.
    blocks = [{"price": 4500.8, "side": "ASK", "size": 60, "age_s": 300.0}]
    assert classify_target_tier(level, blocks, _cfg()) == "A"


def test_cob_block_wrong_side_does_not_promote() -> None:
    # Above-price level wants ASK; a BID block must not promote it.
    level = _level(level_type="resting", resting_volume=40, above_price=True)
    blocks = [{"price": 4500.5, "side": "BID", "size": 60, "age_s": 300.0}]
    assert classify_target_tier(level, blocks, _cfg()) == "B"


def test_cob_block_outside_bin_half_does_not_promote() -> None:
    level = _level(
        level_type="resting",
        resting_volume=40,
        above_price=True,
        price_zone=4500.0,
        zone_width_ticks=20,
    )
    # bin half = 1.0; block at 4501.5 is 1.5 away -> outside.
    blocks = [{"price": 4501.5, "side": "ASK", "size": 60, "age_s": 300.0}]
    assert classify_target_tier(level, blocks, _cfg()) == "B"


def test_below_price_level_matches_bid_block() -> None:
    # Support level (below price) matches a BID block.
    level = _level(
        level_type="resting",
        resting_volume=40,
        above_price=False,
        price_zone=4480.0,
        zone_width_ticks=20,
    )
    blocks = [{"price": 4480.5, "side": "BID", "size": 60, "age_s": 300.0}]
    assert classify_target_tier(level, blocks, _cfg()) == "A"


def test_young_matched_block_demotes_a_to_b() -> None:
    level = _level(level_type="resting", resting_volume=40, above_price=True)
    # Matched block age 10s < min_block_age_s 60 -> demote.
    blocks = [{"price": 4500.5, "side": "ASK", "size": 60, "age_s": 10.0}]
    assert classify_target_tier(level, blocks, _cfg()) == "B"


def test_young_block_flag_via_largest_resting_age_demotes() -> None:
    # No COB block; block_flag with a known young largest_resting_age_s -> demote.
    level = _level(
        block_flag=True,
        level_type="resting",
        largest_resting_age_s=5.0,
    )
    assert classify_target_tier(level, None, _cfg()) == "B"


def test_unknown_age_does_not_demote() -> None:
    # block_flag set, age unknown (None) -> stays A.
    level = _level(block_flag=True, level_type="resting", largest_resting_age_s=None)
    assert classify_target_tier(level, None, _cfg()) == "A"


def test_matched_block_age_overrides_level_age_for_demotion() -> None:
    # Level age is old/None but the matched live block is young -> demote.
    level = _level(
        level_type="resting",
        resting_volume=40,
        above_price=True,
        largest_resting_age_s=9999.0,
    )
    blocks = [{"price": 4500.5, "side": "ASK", "size": 60, "age_s": 3.0}]
    assert classify_target_tier(level, blocks, _cfg()) == "B"


def test_phantom_price_demotes_a_to_b() -> None:
    level = _level(block_flag=True, level_type="resting", price_zone=4500.0)
    assert classify_target_tier(level, None, _cfg(), phantom_prices={4500.0}) == "B"


def test_phantom_price_not_in_set_stays_a() -> None:
    level = _level(block_flag=True, level_type="resting", price_zone=4500.0)
    assert classify_target_tier(level, None, _cfg(), phantom_prices={4444.0}) == "A"


# --- place_in_front -------------------------------------------------------


def test_place_in_front_resistance_subtracts_ticks() -> None:
    # LONG target below the ask wall: 4500.0 - 2 * 0.10 = 4499.8.
    assert place_in_front(4500.0, True, strong=False, cfg=_cfg()) == pytest.approx(4499.8)


def test_place_in_front_support_adds_ticks() -> None:
    # SHORT target above the bid wall: 4480.0 + 2 * 0.10 = 4480.2.
    assert place_in_front(4480.0, False, strong=False, cfg=_cfg()) == pytest.approx(4480.2)


def test_place_in_front_strong_uses_wider_offset() -> None:
    # strong -> 3 ticks: 4500.0 - 3 * 0.10 = 4499.7.
    assert place_in_front(4500.0, True, strong=True, cfg=_cfg()) == pytest.approx(4499.7)


def test_place_in_front_snaps_to_tick_grid() -> None:
    # Reference off-grid 4500.07; 2 ticks below = 4499.87, snapped to 4499.9.
    result = place_in_front(4500.07, True, strong=False, cfg=_cfg())
    assert result == pytest.approx(4499.9)
    # result lands cleanly on the 0.10 grid
    assert round(result / 0.10) * 0.10 == pytest.approx(result)


# --- rank_targets ---------------------------------------------------------


def test_rank_targets_qualifies_t1_boundary() -> None:
    near = _level(level_type="resting", resting_volume=40, distance_ticks=29)
    far = _level(level_type="resting", resting_volume=40, distance_ticks=30)
    ranked = rank_targets(
        [near, far], cob_blocks=None, mid_price=4496.0, cfg=_cfg()
    )
    assert ranked[0]["qualifies_t1"] is False
    assert ranked[1]["qualifies_t1"] is True


def test_rank_targets_tier_strong_from_block_size() -> None:
    # Matched block 50 >= 2 * 20 = 40 -> strong.
    level = _level(level_type="resting", resting_volume=40, above_price=True)
    blocks = [{"price": 4500.5, "side": "ASK", "size": 50, "age_s": 300.0}]
    ranked = rank_targets([level], cob_blocks=blocks, mid_price=4496.0, cfg=_cfg())
    assert ranked[0]["tier"] == "A"
    assert ranked[0]["tier_strong"] is True


def test_rank_targets_tier_strong_below_threshold_is_false() -> None:
    # Block 39 < 40 and largest_resting_level 0 -> not strong.
    level = _level(
        level_type="resting",
        resting_volume=40,
        above_price=True,
        largest_resting_level=0,
    )
    blocks = [{"price": 4500.5, "side": "ASK", "size": 39, "age_s": 300.0}]
    ranked = rank_targets([level], cob_blocks=blocks, mid_price=4496.0, cfg=_cfg())
    assert ranked[0]["tier_strong"] is False


def test_rank_targets_tier_strong_from_largest_resting_level() -> None:
    # No COB block; largest_resting_level 40 >= 40 -> strong.
    level = _level(
        block_flag=True,
        level_type="resting",
        largest_resting_level=40,
        largest_resting_age_s=300.0,
    )
    ranked = rank_targets([level], cob_blocks=None, mid_price=4496.0, cfg=_cfg())
    assert ranked[0]["tier_strong"] is True


def test_rank_targets_confluence_flag_from_sources() -> None:
    level = _level(
        block_flag=True,
        level_type="confluence",
        largest_resting_age_s=300.0,
        sources=["resting", "POC"],
    )
    ranked = rank_targets([level], cob_blocks=None, mid_price=4496.0, cfg=_cfg())
    assert ranked[0]["confluence"] is True


def test_rank_targets_confluence_false_on_tier_c() -> None:
    # Multiple sources but structure-only -> tier C -> confluence False.
    level = _level(level_type="structure", sources=["POC", "VAH"])
    ranked = rank_targets([level], cob_blocks=None, mid_price=4496.0, cfg=_cfg())
    assert ranked[0]["tier"] == "C"
    assert ranked[0]["confluence"] is False


def test_rank_targets_confluence_false_single_source() -> None:
    level = _level(
        block_flag=True,
        level_type="resting",
        largest_resting_age_s=300.0,
        sources=["resting"],
    )
    ranked = rank_targets([level], cob_blocks=None, mid_price=4496.0, cfg=_cfg())
    assert ranked[0]["confluence"] is False


def test_rank_targets_placement_from_matched_block_price() -> None:
    # placement_price references the matched block's exact price, not price_zone.
    level = _level(
        level_type="resting",
        resting_volume=40,
        above_price=True,
        price_zone=4500.0,
    )
    blocks = [{"price": 4500.6, "side": "ASK", "size": 30, "age_s": 300.0}]
    ranked = rank_targets([level], cob_blocks=blocks, mid_price=4496.0, cfg=_cfg())
    # 4500.6 - 2 * 0.10 = 4500.4 (block 30 < 40 -> not strong).
    assert ranked[0]["placement_price"] == pytest.approx(4500.4)


def test_rank_targets_placement_from_price_zone_when_no_block() -> None:
    level = _level(
        block_flag=True,
        level_type="resting",
        largest_resting_age_s=300.0,
        above_price=True,
        price_zone=4500.0,
        largest_resting_level=0,
    )
    ranked = rank_targets([level], cob_blocks=None, mid_price=4496.0, cfg=_cfg())
    # 4500.0 - 2 * 0.10 = 4499.8.
    assert ranked[0]["placement_price"] == pytest.approx(4499.8)


def test_rank_targets_no_placement_for_tier_c() -> None:
    level = _level(level_type="structure", resting_volume=500)
    ranked = rank_targets([level], cob_blocks=None, mid_price=4496.0, cfg=_cfg())
    assert ranked[0]["tier"] == "C"
    assert ranked[0]["placement_price"] is None


def test_rank_targets_block_age_from_matched_block() -> None:
    level = _level(level_type="resting", resting_volume=40, above_price=True)
    blocks = [{"price": 4500.5, "side": "ASK", "size": 60, "age_s": 222.0}]
    ranked = rank_targets([level], cob_blocks=blocks, mid_price=4496.0, cfg=_cfg())
    assert ranked[0]["block_age_s"] == pytest.approx(222.0)


def test_rank_targets_block_age_from_level_when_no_block() -> None:
    level = _level(block_flag=True, level_type="resting", largest_resting_age_s=180.0)
    ranked = rank_targets([level], cob_blocks=None, mid_price=4496.0, cfg=_cfg())
    assert ranked[0]["block_age_s"] == pytest.approx(180.0)


def test_rank_targets_preserves_nearest_first_order() -> None:
    a = _level(level_type="resting", resting_volume=40, distance_ticks=10, price_zone=4498.0)
    b = _level(level_type="structure", distance_ticks=20, price_zone=4502.0)
    c = _level(block_flag=True, level_type="resting", distance_ticks=40, price_zone=4510.0)
    ranked = rank_targets([a, b, c], cob_blocks=None, mid_price=4496.0, cfg=_cfg())
    assert [r["price_zone"] for r in ranked] == [4498.0, 4502.0, 4510.0]


def test_rank_targets_keeps_tier_c_rows() -> None:
    # Tier-C levels are tagged, never dropped.
    structure = _level(level_type="structure", resting_volume=0, price_zone=4502.0)
    ranked = rank_targets(
        [structure], cob_blocks=None, mid_price=4496.0, cfg=_cfg()
    )
    assert len(ranked) == 1
    assert ranked[0]["tier"] == "C"


def test_rank_targets_returns_copies_not_mutating_input() -> None:
    level = _level(level_type="resting", resting_volume=40, above_price=True)
    original = dict(level)
    ranked = rank_targets([level], cob_blocks=None, mid_price=4496.0, cfg=_cfg())
    # input dict untouched
    assert level == original
    assert "tier" not in level
    # output is a distinct object carrying the new keys
    assert ranked[0] is not level
    assert "tier" in ranked[0]


def test_rank_targets_safe_on_none_cob_blocks() -> None:
    level = _level(level_type="resting", resting_volume=40)
    ranked = rank_targets([level], cob_blocks=None, mid_price=None, cfg=_cfg())
    assert ranked[0]["tier"] == "B"


def test_rank_targets_safe_on_empty_targets() -> None:
    assert rank_targets([], cob_blocks=None, mid_price=4496.0, cfg=_cfg()) == []


# --- tier_config_from_heatmap ---------------------------------------------


def test_tier_config_from_heatmap_maps_fields() -> None:
    class _FakeHeatmapConfig:
        block_min_size = 25
        tick_size = 0.25
        tier_min_block_age_s = 90.0
        tier_min_t1_distance_ticks = 40
        tier_front_run_ticks = 3
        tier_strong_front_run_ticks = 5
        tier_strong_block_multiple = 3.0
        verified_band_dollars = 12.5

    cfg = tier_config_from_heatmap(_FakeHeatmapConfig())
    assert cfg.block_min_size == 25
    assert cfg.tick_size == pytest.approx(0.25)
    assert cfg.min_block_age_s == pytest.approx(90.0)
    assert cfg.min_t1_distance_ticks == 40
    assert cfg.front_run_ticks == 3
    assert cfg.strong_front_run_ticks == 5
    assert cfg.strong_block_multiple == pytest.approx(3.0)
    assert cfg.verified_band_dollars == pytest.approx(12.5)
