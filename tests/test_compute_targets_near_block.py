"""Near-band block relaxation in LiquidityClusterer.compute_targets.

compute_targets normally keeps only medium/far levels (>= 100 ticks). The
relaxation adds a near-band exception: a block-flagged level at least
``tier_min_t1_distance_ticks`` away is kept so a qualified block can claim T1
inside $10. Non-block near levels and sub-floor block levels stay excluded,
and medium/far behaviour is unchanged.

Fixture approach mirrors tests/test_key_levels_fusion.py: warm the clusterer
with >= 10 identical frames, pass synthetic book_levels (price, side, size,
age) so block_flag can be set from a single large resting order.
"""

from __future__ import annotations

from datetime import datetime, timezone

from booksmart.indicators.liquidity.clustering import LiquidityClusterer
from booksmart.indicators.liquidity.config import HeatmapConfig
from booksmart.indicators.liquidity.tiering import (
    TierConfig,
    rank_targets,
    tier_config_from_heatmap,
)

_TS = datetime(2026, 1, 15, 12, 0, 0, tzinfo=timezone.utc)


def _cfg(**overrides) -> HeatmapConfig:
    defaults = {
        "tick_size": 0.10,
        "cluster_ticks": 1,  # 1 tick per bin -> each $1.00 price is its own bin
        "min_cluster_persistence_pct": 0.10,
        "min_cluster_volume": 1,
        "min_persistence_frames": 10,
        "block_min_size": 20,
        "top_n_per_side": 5,
        "trend_shift_lookback_frames": 20,
        "frame_interval_ms": 100,
        "tier_min_t1_distance_ticks": 30,
    }
    defaults.update(overrides)
    return HeatmapConfig(**defaults)


def _warm(clusterer: LiquidityClusterer, bids: dict, asks: dict, n: int = 15) -> None:
    for _ in range(n):
        clusterer.add_frame(dict(bids), dict(asks), _TS)


def _target(price: float, *, above_price: bool = True) -> dict:
    return {
        "price_zone": price,
        "above_price": above_price,
        "zone_width_ticks": 10,
        "level_type": "resting",
        "sources": ["resting"],
        "block_flag": True,
        "resting_volume": 30,
        "largest_resting_level": 30,
        "largest_resting_age_s": 120.0,
        "distance_ticks": 300,
    }


def _cob_block(price: float, *, far_unverified: bool = False) -> dict:
    return {
        "price": price,
        "side": "ASK",
        "size": 30,
        "age_s": 120.0,
        "far_unverified": far_unverified,
    }


def test_far_matched_block_demotes_tier_and_marks_unverified() -> None:
    cfg = TierConfig(verified_band_dollars=50.0)

    row = rank_targets(
        [_target(4560.0)],
        cob_blocks=[_cob_block(4560.0, far_unverified=True)],
        mid_price=4500.0,
        cfg=cfg,
    )[0]

    assert row["tier"] == "B"
    assert row["block_far_unverified"] is True
    assert row["placement_price"] == 4559.8


def test_near_matched_block_remains_tier_a() -> None:
    cfg = TierConfig(verified_band_dollars=50.0)

    row = rank_targets(
        [_target(4549.0)],
        cob_blocks=[_cob_block(4549.0, far_unverified=False)],
        mid_price=4500.0,
        cfg=cfg,
    )[0]

    assert row["tier"] == "A"
    assert row["block_far_unverified"] is False


def test_block_flag_only_far_from_mid_demotes_tier() -> None:
    cfg = TierConfig(verified_band_dollars=50.0)

    row = rank_targets(
        [_target(4560.0)],
        cob_blocks=[],
        mid_price=4500.0,
        cfg=cfg,
    )[0]

    assert row["tier"] == "B"
    assert row["block_far_unverified"] is True


def test_block_flag_only_mid_none_does_not_far_demote() -> None:
    cfg = TierConfig(verified_band_dollars=50.0)

    row = rank_targets(
        [_target(4560.0)],
        cob_blocks=[],
        mid_price=None,
        cfg=cfg,
    )[0]

    assert row["tier"] == "A"
    assert row["block_far_unverified"] is False


def test_verified_band_threads_from_heatmap_config() -> None:
    cfg = tier_config_from_heatmap(_cfg(verified_band_dollars=12.5))

    row = rank_targets(
        [_target(4513.0)],
        cob_blocks=[],
        mid_price=4500.0,
        cfg=cfg,
    )[0]

    assert cfg.verified_band_dollars == 12.5
    assert row["tier"] == "B"
    assert row["block_far_unverified"] is True


def test_near_block_flagged_ge_30_ticks_included() -> None:
    """A near (<100t) support with block_flag and >= 30 ticks distance is a
    target despite sitting in the near band.
    """
    cfg = _cfg()
    c = LiquidityClusterer(cfg)
    mid = 4500.0
    # 4496.0 is $4 (40 ticks) from mid -> near band, but >= 30 ticks.
    _warm(c, {4496.0: 40}, {})
    book = [(4496.0, "BUY", 40, 120.0)]  # 40 >= block_min_size -> block_flag True

    targets = c.compute_targets(mid, volume_profile=None, book_levels=book)
    by_price = {lv["price_zone"]: lv for lv in targets}
    assert 4496.0 in by_price
    lv = by_price[4496.0]
    assert lv["block_flag"] is True
    assert lv["distance_category"] == "near"
    assert lv["distance_ticks"] == 40


def test_near_block_flagged_below_30_ticks_excluded() -> None:
    """A near block-flagged support closer than tier_min_t1_distance_ticks is
    NOT a target — too close to claim T1.
    """
    cfg = _cfg()
    c = LiquidityClusterer(cfg)
    mid = 4500.0
    # 4497.2 is $2.80 (28 ticks) from mid -> near band and < 30 ticks.
    _warm(c, {4497.2: 40}, {})
    book = [(4497.2, "BUY", 40, 120.0)]

    targets = c.compute_targets(mid, volume_profile=None, book_levels=book)
    prices = {lv["price_zone"] for lv in targets}
    assert 4497.2 not in prices
    # the level itself still exists in the full key-level set (28 ticks, near)
    all_levels = c.compute_key_levels(mid, volume_profile=None, book_levels=book)
    near = next(lv for lv in all_levels if lv["price_zone"] == 4497.2)
    assert near["block_flag"] is True
    assert near["distance_ticks"] == 28


def test_near_non_block_level_excluded() -> None:
    """A near support with resting volume but no block (< block_min_size) stays
    excluded — the relaxation is gated on block_flag.
    """
    cfg = _cfg()
    c = LiquidityClusterer(cfg)
    mid = 4500.0
    # 4496.0 is 40 ticks away (>= 30) but only 15 lots -> no block_flag.
    _warm(c, {4496.0: 15}, {})
    book = [(4496.0, "BUY", 15, 120.0)]

    targets = c.compute_targets(mid, volume_profile=None, book_levels=book)
    prices = {lv["price_zone"] for lv in targets}
    assert 4496.0 not in prices
    all_levels = c.compute_key_levels(mid, volume_profile=None, book_levels=book)
    near = next(lv for lv in all_levels if lv["price_zone"] == 4496.0)
    assert near["block_flag"] is False
    assert near["distance_category"] == "near"


def test_medium_far_levels_unchanged_by_relaxation() -> None:
    """Medium and far levels are kept exactly as before, with or without a
    block; the relaxation only ever adds near block levels.
    """
    cfg = _cfg()
    c = LiquidityClusterer(cfg)
    mid = 4500.0
    # medium: 4480.0 = 200 ticks; far: 4460.0 = 400 ticks. No book blocks.
    _warm(c, {4480.0: 40, 4460.0: 50}, {})

    targets = c.compute_targets(mid, volume_profile=None, book_levels=None)
    by_price = {lv["price_zone"]: lv for lv in targets}
    assert by_price[4480.0]["distance_category"] == "medium"
    assert by_price[4460.0]["distance_category"] == "far"
    # nearest-first ordering preserved.
    dists = [lv["distance_ticks"] for lv in targets]
    assert dists == sorted(dists)


def test_near_block_resistance_side_included() -> None:
    """The relaxation is side-agnostic: a near ask-side block above mid at
    >= 30 ticks is also a target (LONG magnet).
    """
    cfg = _cfg()
    c = LiquidityClusterer(cfg)
    mid = 4500.0
    # 4504.0 is 40 ticks above mid -> near resistance with a block.
    _warm(c, {}, {4504.0: 40})
    book = [(4504.0, "SELL", 40, 120.0)]

    targets = c.compute_targets(mid, volume_profile=None, book_levels=book)
    by_price = {lv["price_zone"]: lv for lv in targets}
    assert 4504.0 in by_price
    assert by_price[4504.0]["block_flag"] is True
    assert by_price[4504.0]["role"] == "resistance"
