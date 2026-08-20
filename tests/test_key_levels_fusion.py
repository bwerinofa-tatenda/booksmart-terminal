"""Key-levels resting-first scoring, VP fusion, ages/blocks, events.

Covers the resting-first upgrade to clustering.py / heatmap.py:
  - resting-volume score (traded volume out of the ranking)
  - qualification gate (persistence+volume OR block; resting>0 required)
  - per-side top-N selection
  - VP fusion (poc/vah/val/hvn de-clustered + raw-set, prior_*)
  - standalone structure-only levels with merged sources
  - true per-level ages / largest / block fields, side-relevant
  - distance bands 100/300
  - events only for resting/confluence, role-on-removal
  - absorption path passes VP (cache consistency / BUG-2)
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock

from booksmart.core.event_bus import EventBus
from booksmart.core.types import BBO, AggregatedLevel, LiquidityKeyLevelEvent
from booksmart.indicators.liquidity.clustering import LiquidityClusterer
from booksmart.indicators.liquidity.config import HeatmapConfig
from booksmart.indicators.liquidity.heatmap import LiquidityHeatmap
from booksmart.indicators.liquidity.tiering import classify_target_tier, tier_config_from_heatmap

_TS = datetime(2026, 1, 15, 12, 0, 0, tzinfo=timezone.utc)


# ── Fakes ─────────────────────────────────────────────────────────────────────


class FakeVolumeProfile:
    """Minimal VolumeProfileTracker stand-in for fusion/scoring tests.

    Exposes only the surface clustering.py consumes:
    get_state / get_volume_at_bin / get_top_volume_bins.
    """

    def __init__(
        self,
        *,
        volumes: dict[float, int] | None = None,
        state: dict | None = None,
        top_bins: list[float] | None = None,
        session_lo: float | None = None,
        session_hi: float | None = None,
    ) -> None:
        self._volumes = volumes or {}
        self._state = state or {
            "poc": None,
            "value_area_high": None,
            "value_area_low": None,
            "high_volume_nodes": [],
            "prior_day": None,
            "naked_prior_pocs": [],
        }
        self._top_bins = top_bins or []
        self._lo = session_lo
        self._hi = session_hi

    def get_state(self, instrument: str = "") -> dict:
        return self._state

    def get_volume_at_bin(self, bin_price: float) -> int:
        return self._volumes.get(round(bin_price, 6), 0)

    def get_top_volume_bins(self, n: int = 10) -> list[float]:
        return list(self._top_bins[:n])


def _cfg(**overrides) -> HeatmapConfig:
    defaults = {
        "tick_size": 0.10,
        "cluster_ticks": 1,
        "min_cluster_persistence_pct": 0.30,
        "min_cluster_volume": 1,
        "min_persistence_frames": 10,
        "block_min_size": 20,
        "top_n_per_side": 5,
        "trend_shift_lookback_frames": 20,
        "frame_interval_ms": 100,
    }
    defaults.update(overrides)
    return HeatmapConfig(**defaults)


def _warm(clusterer: LiquidityClusterer, bids: dict, asks: dict, n: int = 15) -> None:
    for _ in range(n):
        clusterer.add_frame(dict(bids), dict(asks), _TS)


# ── Scoring / qualification ─────────────────────────────────────────────────────


class TestRestingFirstScoring:
    def test_buried_shelf_outranks_near_mid_churn(self):
        """A large resting shelf far from mid must outrank a near-mid bin with
        huge traded volume but small resting size (the 4450@202 scenario).
        """
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4455.0
        # Near-mid churn: tiny resting bid (5), but enormous traded volume there.
        # Far shelf: big resting bid (202), little traded volume.
        _warm(c, {4454.0: 5, 4450.1: 202}, {})
        vp = FakeVolumeProfile(volumes={4454.0: 50000, 4450.1: 100})

        levels = c.compute_key_levels(mid, volume_profile=vp)
        supports = [lv for lv in levels if not lv["above_price"]]
        assert supports[0]["price_zone"] == 4450.1
        assert supports[0]["resting_volume"] == 202
        # Traded volume is informational only — does not lift the churn bin above.
        churn = next(lv for lv in supports if lv["price_zone"] == 4454.0)
        assert supports[0]["score"] > churn["score"]

    def test_fresh_block_qualifies_below_persistence_floor(self):
        """A single frame with resting >= block_min_size qualifies even when
        persistence is far below min_cluster_persistence_pct.
        """
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.90, min_cluster_volume=999)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        # 14 frames of nothing-qualifying churn, then 1 frame with a 50-lot block.
        for _ in range(14):
            c.add_frame({4499.0: 1}, {}, _TS)
        c.add_frame({4499.0: 1}, {4510.0: 50}, _TS)

        book = [(4499.0, "BUY", 1, 1.0), (4510.0, "SELL", 50, 1.0)]
        levels = c.compute_key_levels(mid, volume_profile=None, book_levels=book)
        block = [lv for lv in levels if lv["price_zone"] == 4510.0]
        assert block, "fresh 50-lot block must qualify on size alone"
        assert block[0]["resting_volume"] == 50
        # persistence is 1/15 ~ 0.067, well under the 0.90 floor.
        assert block[0]["persistence_pct"] < 0.10

    def test_post_reset_noise_waits_for_frame_floor_but_single_wall_lists(self):
        cfg = _cfg(
            cluster_ticks=20,
            min_cluster_persistence_pct=0.10,
            min_cluster_volume=5,
            min_persistence_frames=300,
            block_min_size=20,
        )
        c = LiquidityClusterer(cfg)
        c.reset_stats_preserving_checkpoints()
        mid = 4490.0
        noisy_asks = {4499.0 + i * cfg.tick_size: 1 for i in range(20)}
        noisy_book = [(p, "SELL", 1, 1.0) for p in noisy_asks]

        for _ in range(60):
            c.add_frame({}, noisy_asks, _TS)

        assert c.compute_key_levels(mid, book_levels=noisy_book) == []

        c.add_frame({}, {**noisy_asks, 4510.0: 25}, _TS)
        wall_book = noisy_book + [(4510.0, "SELL", 25, 1.0)]
        levels = c.compute_key_levels(mid, book_levels=wall_book)

        by_price = {lv["price_zone"]: lv for lv in levels}
        assert 4510.0 in by_price
        assert by_price[4510.0]["block_flag"] is True
        assert by_price[4510.0]["largest_resting_level"] == 25

    def test_scattered_twenty_lot_bin_does_not_fast_qualify_as_block(self):
        cfg = _cfg(
            cluster_ticks=20,
            min_cluster_persistence_pct=0.10,
            min_cluster_volume=5,
            min_persistence_frames=300,
            block_min_size=20,
        )
        c = LiquidityClusterer(cfg)
        mid = 4490.0
        scattered = {4499.0 + i * cfg.tick_size: 1 for i in range(20)}
        book = [(p, "SELL", 1, 1.0) for p in scattered]

        for _ in range(60):
            c.add_frame({}, scattered, _TS)

        levels = c.compute_key_levels(mid, book_levels=book)
        assert 4500.0 not in {lv["price_zone"] for lv in levels}

    def test_single_blank_is_smoothed_but_sustained_sweep_delists(self):
        cfg = _cfg(
            cluster_ticks=1,
            min_cluster_persistence_pct=0.0,
            min_cluster_volume=0,
            membership_smooth_frames=3,
        )
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        for _ in range(10):
            c.add_frame({4490.0: 100}, {4510.0: 30}, _TS)

        c.add_frame({}, {4510.0: 30}, _TS)
        levels = c.compute_key_levels(mid, volume_profile=None)
        prices = {lv["price_zone"] for lv in levels}
        assert 4490.0 in prices
        blanked = next(lv for lv in levels if lv["price_zone"] == 4490.0)
        assert blanked["bid_volume"] == 0
        assert blanked["resting_volume"] == 0
        assert blanked["score"] > 0

        for _ in range(3):
            c.add_frame({}, {4510.0: 30}, _TS)

        levels = c.compute_key_levels(mid, volume_profile=None)
        prices = {lv["price_zone"] for lv in levels}
        assert 4490.0 not in prices
        assert 4510.0 in prices

    def test_traded_volume_is_info_only_field(self):
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        _warm(c, {4490.0: 40}, {})
        vp = FakeVolumeProfile(volumes={4490.0: 1234})
        levels = c.compute_key_levels(mid, volume_profile=vp)
        lv = next(x for x in levels if x["price_zone"] == 4490.0)
        assert lv["traded_volume"] == 1234  # raw, no out-of-range special-case
        # score depends only on resting/persistence/8h, not traded volume.
        c2 = LiquidityClusterer(cfg)
        _warm(c2, {4490.0: 40}, {})
        vp2 = FakeVolumeProfile(volumes={4490.0: 0})
        lv2 = next(
            x for x in c2.compute_key_levels(mid, volume_profile=vp2)
            if x["price_zone"] == 4490.0
        )
        assert lv["score"] == lv2["score"]


class TestPerSideSelection:
    def test_top_n_per_side_caps_each_side(self):
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1,
                   top_n_per_side=2)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        # 4 distinct resting bids below, 4 distinct resting asks above.
        bids = {4490.0: 10, 4491.0: 20, 4492.0: 30, 4493.0: 40}
        asks = {4507.0: 10, 4508.0: 20, 4509.0: 30, 4510.0: 40}
        _warm(c, bids, asks)

        levels = c.compute_key_levels(mid, volume_profile=None)
        above = [lv for lv in levels if lv["above_price"]]
        below = [lv for lv in levels if not lv["above_price"]]
        assert len(above) == 2
        assert len(below) == 2
        # Highest resting kept per side.
        assert {lv["price_zone"] for lv in below} == {4492.0, 4493.0}
        assert {lv["price_zone"] for lv in above} == {4509.0, 4510.0}


# ── Ages / blocks ───────────────────────────────────────────────────────────────


class TestAgesAndBlocks:
    def test_side_relevant_ages_and_largest(self):
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        _warm(c, {4490.0: 60}, {4510.0: 80})
        # Book: bin 4490 (BUY side relevant), bin 4510 (SELL side relevant).
        # Include an opposite-side entry at each bin that must be ignored.
        book = [
            (4490.0, "BUY", 25, 5.0),
            (4490.0, "BUY", 40, 120.0),
            (4490.0, "SELL", 999, 1.0),   # wrong side for a support bin -> ignored
            (4510.0, "SELL", 30, 10.0),
            (4510.0, "SELL", 80, 300.0),
            (4510.0, "BUY", 999, 1.0),    # wrong side for a resistance bin -> ignored
        ]
        levels = c.compute_key_levels(mid, volume_profile=None, book_levels=book)

        sup = next(lv for lv in levels if lv["price_zone"] == 4490.0)
        assert sup["newest_age_s"] == 5.0
        assert sup["oldest_age_s"] == 120.0
        assert sup["largest_resting_level"] == 40
        assert sup["largest_resting_age_s"] == 120.0
        assert sup["block_flag"] is True  # 40 >= 20

        res = next(lv for lv in levels if lv["price_zone"] == 4510.0)
        assert res["newest_age_s"] == 10.0
        assert res["oldest_age_s"] == 300.0
        assert res["largest_resting_level"] == 80
        assert res["block_flag"] is True

    def test_no_book_levels_gives_none_ages(self):
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        _warm(c, {4490.0: 60}, {})
        levels = c.compute_key_levels(mid, volume_profile=None, book_levels=None)
        lv = next(x for x in levels if x["price_zone"] == 4490.0)
        assert lv["newest_age_s"] is None
        assert lv["oldest_age_s"] is None
        assert lv["largest_resting_level"] == 0
        assert lv["largest_resting_age_s"] is None
        assert lv["block_flag"] is False

    def test_block_flag_false_below_threshold(self):
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1,
                   block_min_size=20)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        _warm(c, {4490.0: 15}, {})
        book = [(4490.0, "BUY", 15, 3.0)]
        lv = next(
            x for x in c.compute_key_levels(mid, volume_profile=None, book_levels=book)
            if x["price_zone"] == 4490.0
        )
        assert lv["largest_resting_level"] == 15
        assert lv["block_flag"] is False


# ── VP fusion ───────────────────────────────────────────────────────────────────


class TestVolumeProfileFusion:
    def _state(self, **kw):
        base = {
            "poc": None,
            "value_area_high": None,
            "value_area_low": None,
            "high_volume_nodes": [],
            "prior_day": None,
        }
        base.update(kw)
        return base

    def test_confluence_tag_on_resting_level_at_poc(self):
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        _warm(c, {4490.0: 60}, {})
        vp = FakeVolumeProfile(state=self._state(poc=4490.0))
        lv = next(
            x for x in c.compute_key_levels(mid, volume_profile=vp)
            if x["price_zone"] == 4490.0
        )
        assert "poc" in lv["sources"]
        assert "resting" in lv["sources"]
        assert lv["level_type"] == "confluence"

    def test_vah_val_tags_and_standalone_structure(self):
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        # Resting support at 4490 coincides with VAL; VAH 4520 has no resting.
        _warm(c, {4490.0: 60}, {})
        vp = FakeVolumeProfile(
            state=self._state(value_area_low=4490.0, value_area_high=4520.0),
            volumes={4520.0: 1840},
        )
        levels = c.compute_key_levels(mid, volume_profile=vp)

        val_lv = next(lv for lv in levels if lv["price_zone"] == 4490.0)
        assert "val" in val_lv["sources"]
        assert val_lv["level_type"] == "confluence"

        vah_lv = next(lv for lv in levels if lv["price_zone"] == 4520.0)
        assert vah_lv["level_type"] == "structure"
        assert vah_lv["sources"] == ["vah"]
        assert vah_lv["resting_volume"] == 0
        assert vah_lv["bid_volume"] == 0
        assert vah_lv["ask_volume"] == 0
        assert vah_lv["score"] == 0.0
        assert vah_lv["traded_volume"] == 1840
        assert vah_lv["newest_age_s"] is None
        assert vah_lv["block_flag"] is False
        # role/above_price assigned by enrichment: 4520 > mid -> resistance.
        assert vah_lv["above_price"] is True
        assert vah_lv["role"] == "resistance"

    def test_unqualified_resting_on_structure_bin_stays_bare_structure(self):
        cfg = _cfg(
            cluster_ticks=1,
            min_cluster_persistence_pct=0.90,
            min_cluster_volume=999,
            min_persistence_frames=20,
            block_min_size=999,
        )
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        for _ in range(15):
            c.add_frame({}, {4520.0: 50}, _TS)
        vp = FakeVolumeProfile(state=self._state(poc=4520.0), volumes={4520.0: 1840})

        lv = next(
            x for x in c.compute_key_levels(mid, volume_profile=vp)
            if x["price_zone"] == 4520.0
        )

        assert lv["level_type"] == "structure"
        assert lv["sources"] == ["poc"]
        assert lv["resting_volume"] == 0
        assert lv["ask_volume"] == 0
        assert lv["block_flag"] is False
        assert lv["score"] == 0.0

    def test_qualified_but_unselected_poc_wall_is_rescued_as_confluence(self):
        cfg = _cfg(
            cluster_ticks=1,
            min_cluster_persistence_pct=0.10,
            min_cluster_volume=1,
            top_n_per_side=2,
            block_min_size=20,
        )
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        _warm(c, {4499.0: 100, 4498.0: 90, 4497.0: 80}, {})
        vp = FakeVolumeProfile(state=self._state(poc=4497.0), volumes={4497.0: 1234})
        book = [
            (4499.0, "BUY", 100, 120.0),
            (4498.0, "BUY", 90, 120.0),
            (4497.0, "BUY", 25, 120.0),
        ]

        levels = c.compute_key_levels(mid, volume_profile=vp, book_levels=book)
        supports = [lv for lv in levels if not lv["above_price"]]
        rescued = next(lv for lv in levels if lv["price_zone"] == 4497.0)

        assert {lv["price_zone"] for lv in supports[:2]} == {4499.0, 4498.0}
        assert rescued is supports[2]
        assert rescued["level_type"] == "confluence"
        assert set(rescued["sources"]) == {"resting", "poc"}
        assert rescued["bid_volume"] == 80
        assert rescued["resting_volume"] == 80
        assert rescued["traded_volume"] == 1234
        assert rescued["block_flag"] is True
        assert rescued["largest_resting_level"] == 25
        assert rescued["score"] > 0
        assert classify_target_tier(
            rescued,
            cob_blocks=None,
            cfg=tier_config_from_heatmap(cfg),
            mid=mid,
        ) == "A"

    def test_raw_top_set_tags_hvn_on_shelf_adjacent_bucket(self):
        """A resting level whose bin is in the raw top-10 set (but not the
        de-clustered HVN list) still gets an hvn tag — unless it is the POC bin.
        """
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        _warm(c, {4490.0: 60, 4488.0: 50}, {})
        # raw_top includes 4490 and the poc 4488; 4490 should get hvn, 4488 not.
        vp = FakeVolumeProfile(
            state=self._state(poc=4488.0, high_volume_nodes=[]),
            top_bins=[4488.0, 4490.0],
        )
        levels = c.compute_key_levels(mid, volume_profile=vp)
        lv_4490 = next(lv for lv in levels if lv["price_zone"] == 4490.0)
        lv_4488 = next(lv for lv in levels if lv["price_zone"] == 4488.0)
        assert "hvn" in lv_4490["sources"]
        assert "poc" in lv_4488["sources"]
        assert "hvn" not in lv_4488["sources"]  # poc bin excluded from raw-set hvn

    def test_prior_day_tags(self):
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        _warm(c, {4490.0: 60}, {})
        vp = FakeVolumeProfile(
            state=self._state(
                prior_day={
                    "poc": 4490.0,
                    "value_area_high": 4525.0,
                    "value_area_low": 4470.0,
                    "session_high": 4535.0,
                    "session_low": 4465.0,
                }
            ),
            volumes={4525.0: 10, 4470.0: 12, 4535.0: 9, 4465.0: 8},
        )
        levels = c.compute_key_levels(mid, volume_profile=vp)
        conf = next(lv for lv in levels if lv["price_zone"] == 4490.0)
        assert "prior_poc" in conf["sources"]
        struct_prices = {
            lv["price_zone"]: lv for lv in levels if lv["level_type"] == "structure"
        }
        assert "prior_vah" in struct_prices[4525.0]["sources"]
        assert "prior_val" in struct_prices[4470.0]["sources"]
        assert "prior_high" in struct_prices[4535.0]["sources"]
        assert "prior_low" in struct_prices[4465.0]["sources"]

    def test_prior_day_extremes_tag_selected_resting_bins_as_confluence(self):
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        _warm(c, {4470.0: 60}, {4525.0: 70})
        vp = FakeVolumeProfile(
            state=self._state(
                prior_day={
                    "session_high": 4525.0,
                    "session_low": 4470.0,
                }
            ),
        )

        levels = c.compute_key_levels(mid, volume_profile=vp)
        high = next(lv for lv in levels if lv["price_zone"] == 4525.0)
        low = next(lv for lv in levels if lv["price_zone"] == 4470.0)

        assert "prior_high" in high["sources"]
        assert high["level_type"] == "confluence"
        assert "prior_low" in low["sources"]
        assert low["level_type"] == "confluence"

    def test_session_extreme_candidates_skip_mid_bin_only(self):
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        mid = 4500.0

        high_skip = LiquidityClusterer(cfg)
        _warm(high_skip, {4490.0: 60}, {})
        vp = FakeVolumeProfile(
            state=self._state(session_high=4500.04, session_low=4480.0),
            volumes={4480.0: 12},
        )
        levels = high_skip.compute_key_levels(mid, volume_profile=vp)
        sources = {src for lv in levels for src in lv["sources"]}
        struct_prices = {
            lv["price_zone"]: lv for lv in levels if lv["level_type"] == "structure"
        }
        assert "session_high" not in sources
        assert "session_low" in struct_prices[4480.0]["sources"]

        low_skip = LiquidityClusterer(cfg)
        _warm(low_skip, {4490.0: 60}, {})
        vp = FakeVolumeProfile(
            state=self._state(session_high=4520.0, session_low=4500.04),
            volumes={4520.0: 14},
        )
        levels = low_skip.compute_key_levels(mid, volume_profile=vp)
        sources = {src for lv in levels for src in lv["sources"]}
        struct_prices = {
            lv["price_zone"]: lv for lv in levels if lv["level_type"] == "structure"
        }
        assert "session_low" not in sources
        assert "session_high" in struct_prices[4520.0]["sources"]

    def test_naked_poc_standalone_structure_with_distance(self):
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        _warm(c, {4490.0: 60}, {})
        vp = FakeVolumeProfile(
            state=self._state(
                naked_prior_pocs=[
                    {"price": 4520.0, "date": "2026-06-03", "age_days": 3}
                ]
            ),
            volumes={4520.0: 12},
        )

        levels = c.compute_key_levels(mid, volume_profile=vp)

        struct = next(lv for lv in levels if lv["price_zone"] == 4520.0)
        assert struct["level_type"] == "structure"
        assert struct["sources"] == ["naked_poc"]
        assert struct["traded_volume"] == 12
        assert struct["distance_ticks"] == 200

    def test_naked_poc_tags_selected_resting_bin_as_confluence(self):
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        _warm(c, {4490.0: 60}, {})
        vp = FakeVolumeProfile(
            state=self._state(
                naked_prior_pocs=[
                    {"price": 4490.0, "date": "2026-06-03", "age_days": 3}
                ]
            )
        )

        lv = next(
            x for x in c.compute_key_levels(mid, volume_profile=vp)
            if x["price_zone"] == 4490.0
        )

        assert "resting" in lv["sources"]
        assert "naked_poc" in lv["sources"]
        assert lv["level_type"] == "confluence"

    def test_absent_naked_pocs_matches_no_volume_profile_output(self):
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        mid = 4500.0
        c_without_vp = LiquidityClusterer(cfg)
        c_with_empty_vp = LiquidityClusterer(cfg)
        _warm(c_without_vp, {4490.0: 60}, {})
        _warm(c_with_empty_vp, {4490.0: 60}, {})

        no_vp = c_without_vp.compute_key_levels(mid, volume_profile=None)
        empty_vp = c_with_empty_vp.compute_key_levels(
            mid, volume_profile=FakeVolumeProfile(state=self._state())
        )

        assert empty_vp == no_vp

    def test_merged_sources_on_same_structure_bin(self):
        """Multiple tags landing on one bin merge into a single structure dict."""
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        _warm(c, {4480.0: 60}, {})  # resting elsewhere, leaves 4520 structure-only
        vp = FakeVolumeProfile(
            state=self._state(value_area_high=4520.0, high_volume_nodes=[{"price": 4520.0}]),
        )
        levels = c.compute_key_levels(mid, volume_profile=vp)
        struct = [lv for lv in levels if lv["price_zone"] == 4520.0]
        assert len(struct) == 1
        assert set(struct[0]["sources"]) == {"vah", "hvn"}

    def test_structure_ordering_after_resting(self):
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        _warm(c, {4490.0: 60}, {4510.0: 70})
        vp = FakeVolumeProfile(
            state=self._state(value_area_high=4530.0, value_area_low=4470.0),
            volumes={4530.0: 5, 4470.0: 5},
        )
        levels = c.compute_key_levels(mid, volume_profile=vp)
        types = [lv["level_type"] for lv in levels]
        # All resting/confluence come before any structure-only entry.
        last_resting = max(
            i for i, t in enumerate(types) if t in ("resting", "confluence")
        )
        first_structure = min(i for i, t in enumerate(types) if t == "structure")
        assert last_resting < first_structure

    def test_structure_tail_sorted_by_distance_asc(self):
        """Structure-only levels are appended nearest-first (distance_ticks asc)."""
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        _warm(c, {4490.0: 60}, {})  # one resting support; rest are structure
        # VA edges + prior levels at varied distances, none with a resting level.
        vp = FakeVolumeProfile(
            state=self._state(
                value_area_high=4540.0,  # 400 ticks
                value_area_low=4470.0,   # 300 ticks
                prior_day={"poc": 4520.0, "value_area_high": 4560.0,
                           "value_area_low": 4485.0},  # 200, 600, 150 ticks
            ),
            volumes={4540.0: 5, 4470.0: 5, 4520.0: 5, 4560.0: 5, 4485.0: 5},
        )
        levels = c.compute_key_levels(mid, volume_profile=vp)
        struct = [lv for lv in levels if lv["level_type"] == "structure"]
        dists = [lv["distance_ticks"] for lv in struct]
        assert dists == sorted(dists)

    def test_raw_top_does_not_spawn_standalone_structure(self):
        """raw top-volume bins with no resting level and no real VP candidate
        must NOT become spurious 'hvn' structure-only levels (MUST-FIX).
        """
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        # Only one resting level (4490). top_bins lists several near-mid traded
        # buckets with no resting and no poc/va/prior candidate.
        _warm(c, {4490.0: 60}, {})
        vp = FakeVolumeProfile(
            state=self._state(poc=4490.0),
            top_bins=[4490.0, 4470.0, 4471.0, 4472.0, 4473.0],
            volumes={4470.0: 9000, 4471.0: 9000, 4472.0: 9000, 4473.0: 9000},
        )
        levels = c.compute_key_levels(mid, volume_profile=vp)
        struct_prices = {lv["price_zone"] for lv in levels if lv["level_type"] == "structure"}
        # None of the bare traded bins became a structure level.
        assert struct_prices.isdisjoint({4470.0, 4471.0, 4472.0, 4473.0})
        # The resting level at the poc still carries poc; raw-top hvn tag is fine
        # on an existing level but produces no new bins.
        lv_4490 = next(lv for lv in levels if lv["price_zone"] == 4490.0)
        assert "poc" in lv_4490["sources"]


# ── Extra-candidate (historical hi/lo) fusion channel ───────────────────────────


class TestExtraCandidatesChannel:
    def test_extra_candidate_on_resting_bin_becomes_confluence(self):
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        _warm(c, {4490.0: 60}, {})
        levels = c.compute_key_levels(
            mid, volume_profile=None, extra_candidates=[("dhi:0610", 4490.0)]
        )
        lv = next(x for x in levels if x["price_zone"] == 4490.0)
        assert "dhi:0610" in lv["sources"]
        assert "resting" in lv["sources"]
        assert lv["level_type"] == "confluence"

    def test_extra_candidate_on_empty_bin_becomes_structure_tail(self):
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        _warm(c, {4490.0: 60}, {})  # resting support; 4520 has no resting/VP
        levels = c.compute_key_levels(
            mid, volume_profile=None, extra_candidates=[("mhi:Jun", 4520.0)]
        )
        struct = next(lv for lv in levels if lv["price_zone"] == 4520.0)
        assert struct["level_type"] == "structure"
        assert struct["sources"] == ["mhi:Jun"]
        assert struct["resting_volume"] == 0
        assert struct["traded_volume"] == 0
        assert struct["above_price"] is True
        assert struct["distance_ticks"] == 200

    def test_extra_candidates_fuse_alongside_volume_profile(self):
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        _warm(c, {4490.0: 60}, {})
        vp = FakeVolumeProfile(state={
            "poc": 4490.0, "value_area_high": None, "value_area_low": None,
            "high_volume_nodes": [], "prior_day": None,
        })
        levels = c.compute_key_levels(
            mid, volume_profile=vp, extra_candidates=[("whi:W2406", 4530.0)]
        )
        conf = next(lv for lv in levels if lv["price_zone"] == 4490.0)
        assert "poc" in conf["sources"]
        struct = next(lv for lv in levels if lv["price_zone"] == 4530.0)
        assert struct["sources"] == ["whi:W2406"]
        assert struct["level_type"] == "structure"

    def test_cache_stays_warm_across_identical_extra_candidate_calls(self):
        """R3: an identity-stable list must NOT invalidate the cache per frame."""
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        _warm(c, {4490.0: 60}, {})
        extras = [("dhi:0610", 4490.0)]

        c.compute_key_levels(mid, volume_profile=None, extra_candidates=extras)
        assert c._cache_valid is True

        # Same list object handed again — cache must stay valid (no recompute).
        c.compute_key_levels(mid, volume_profile=None, extra_candidates=extras)
        assert c._cache_valid is True

        # An equal-but-new list is value-equal -> still warm.
        c.compute_key_levels(
            mid, volume_profile=None, extra_candidates=[("dhi:0610", 4490.0)]
        )
        assert c._cache_valid is True

    def test_cache_invalidates_when_extra_candidates_change(self):
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        _warm(c, {4490.0: 60}, {})

        c.compute_key_levels(mid, volume_profile=None, extra_candidates=[("dhi:0610", 4490.0)])
        assert c._cache_valid is True

        # Different candidate set -> cache invalidated, recomputed, tag updates.
        levels = c.compute_key_levels(
            mid, volume_profile=None, extra_candidates=[("dlo:0609", 4490.0)]
        )
        lv = next(x for x in levels if x["price_zone"] == 4490.0)
        assert "dlo:0609" in lv["sources"]
        assert "dhi:0610" not in lv["sources"]

    def test_empty_extra_candidates_match_no_channel(self):
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        mid = 4500.0
        a = LiquidityClusterer(cfg)
        b = LiquidityClusterer(cfg)
        _warm(a, {4490.0: 60}, {})
        _warm(b, {4490.0: 60}, {})
        assert (
            a.compute_key_levels(mid, volume_profile=None, extra_candidates=[])
            == b.compute_key_levels(mid, volume_profile=None)
        )


# ── Distance bands ──────────────────────────────────────────────────────────────


class TestDistanceBands:
    def test_bands_100_300(self):
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        # near: 50 ticks ($5); medium: 200 ticks ($20); far: 400 ticks ($40)
        _warm(c, {4495.0: 30, 4480.0: 40, 4460.0: 50}, {})
        levels = c.compute_key_levels(mid, volume_profile=None)
        by_price = {lv["price_zone"]: lv for lv in levels}
        assert by_price[4495.0]["distance_category"] == "near"
        assert by_price[4480.0]["distance_category"] == "medium"
        assert by_price[4460.0]["distance_category"] == "far"

    def test_boundary_300_ticks_is_medium(self):
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        _warm(c, {4470.0: 30}, {})  # exactly 300 ticks ($30) away
        lv = next(
            x for x in c.compute_key_levels(mid, volume_profile=None)
            if x["price_zone"] == 4470.0
        )
        assert lv["distance_ticks"] == 300
        assert lv["distance_category"] == "medium"

    def test_configured_band_boundaries_shift_categories(self):
        cfg = _cfg(
            cluster_ticks=1,
            min_cluster_persistence_pct=0.10,
            min_cluster_volume=1,
            near_max_ticks=50,
            medium_max_ticks=150,
        )
        c = LiquidityClusterer(cfg)
        mid = 4500.0
        _warm(c, {4496.0: 30, 4495.0: 30, 4485.0: 30, 4484.9: 30}, {})
        levels = c.compute_key_levels(mid, volume_profile=None)
        by_price = {lv["price_zone"]: lv for lv in levels}
        assert by_price[4496.0]["distance_category"] == "near"
        assert by_price[4495.0]["distance_category"] == "medium"
        assert by_price[4485.0]["distance_category"] == "medium"
        assert by_price[4484.9]["distance_category"] == "far"


# ── Heatmap events / book wiring ────────────────────────────────────────────────


def _make_bbo(bid: float, ask: float) -> BBO:
    return BBO(bid=bid, bid_size=1, ask=ask, ask_size=1,
               timestamp=datetime.now(timezone.utc))


def _book_with(bids: dict[float, int], asks: dict[float, int], mid: float):
    book = MagicMock()
    book.get_bbo.return_value = _make_bbo(mid - 0.05, mid + 0.05)
    book.get_depth.return_value = {
        "bids": [AggregatedLevel(price=p, side="BUY", total_size=s, order_count=1)
                 for p, s in bids.items()],
        "asks": [AggregatedLevel(price=p, side="SELL", total_size=s, order_count=1)
                 for p, s in asks.items()],
    }
    resting = (
        [(p, "BUY", s, 5.0) for p, s in bids.items()]
        + [(p, "SELL", s, 5.0) for p, s in asks.items()]
    )
    book.get_resting_levels.return_value = resting
    return book


def _push_frame(hm, bids: dict[float, int], asks: dict[float, int], mid: float, ts):
    """Stand in for one on_book_update, minus the rate limiter.

    Writes all three pieces of per-capture state that the real path writes: the
    clusterer stats, the raw latest book (which only absorption reads), and the
    binned window entry. The window stopped retaining raw levels because 36,000
    books per product exhausted the WSL VM, so a hand-injected frame that sets
    only ``_frames`` leaves absorption looking at nothing.
    """
    from booksmart.indicators.liquidity.heatmap import BookSnapshot, DepthFrame

    bid_bins, ask_bins = hm._clusterer.add_frame(bids, asks, ts)
    hm._order_book = _book_with(bids, asks, mid)
    hm._latest_book = BookSnapshot(
        bid_levels=bids,
        ask_levels=asks,
        bid_order_counts=dict.fromkeys(bids, 1),
        ask_order_counts=dict.fromkeys(asks, 1),
    )
    hm._frames.append(DepthFrame(
        timestamp=ts,
        bid_bins=bid_bins,
        ask_bins=ask_bins,
        mid_price=mid,
        spread=0.10,
    ))


class TestHeatmapEventsAndWiring:
    def _heatmap(self, vp=None, **overrides) -> LiquidityHeatmap:
        defaults = {
            "cluster_ticks": 1,
            "min_cluster_persistence_pct": 0.10,
            "min_cluster_volume": 1,
            "frame_interval_ms": 1,
            "distance_clip_dollars": 0.0,
            "membership_smooth_frames": 1,
        }
        defaults.update(overrides)
        cfg = _cfg(
            **defaults,
        )
        return LiquidityHeatmap(EventBus(), cfg, instrument="GCM6", volume_profile=vp)

    def test_on_book_update_stashes_order_book(self):
        hm = self._heatmap()
        book = _book_with({4490.0: 30}, {4510.0: 40}, 4500.0)
        hm.on_book_update(book)
        assert hm._order_book is book
        assert hm._book_levels() == book.get_resting_levels.return_value

    async def test_events_only_for_resting_levels_not_structure(self):
        events: list[LiquidityKeyLevelEvent] = []
        vp = FakeVolumeProfile(
            state={
                "poc": None,
                "value_area_high": 4530.0,  # structure-only, no resting there
                "value_area_low": None,
                "high_volume_nodes": [],
                "prior_day": None,
            },
            volumes={4530.0: 99},
        )
        hm = self._heatmap(vp=vp)
        hm.event_bus.subscribe(LiquidityKeyLevelEvent, events.append)

        book = _book_with({4490.0: 60}, {4510.0: 70}, 4500.0)
        for _ in range(12):
            hm._clusterer.add_frame({4490.0: 60}, {4510.0: 70}, _TS)
        hm._order_book = book
        hm._refresh_key_levels(4500.0, _TS)
        await asyncio.sleep(0)  # drain publish_sync tasks

        new_events = [e for e in events if e.event_type == "NEW_LEVEL"]
        emitted_prices = {e.price_zone for e in new_events}
        assert 4490.0 in emitted_prices
        assert 4510.0 in emitted_prices
        assert 4530.0 not in emitted_prices  # structure VA edge does not emit
        # but the full fused list (incl structure) is retained for marker matching.
        assert 4530.0 in {lv["price_zone"] for lv in hm._known_key_levels}

    async def test_level_removed_carries_last_known_role(self):
        events: list[LiquidityKeyLevelEvent] = []
        hm = self._heatmap(level_removed_hysteresis=1)
        hm.event_bus.subscribe(LiquidityKeyLevelEvent, events.append)

        # First refresh: resistance at 4510 present.
        for _ in range(12):
            hm._clusterer.add_frame({4490.0: 60}, {4510.0: 70}, _TS)
        hm._order_book = _book_with({4490.0: 60}, {4510.0: 70}, 4500.0)
        hm._refresh_key_levels(4500.0, _TS)
        await asyncio.sleep(0)
        assert 4510.0 in hm._known_resting_prices

        # Drop the 4510 ask so it leaves the level set, then refresh again.
        hm._clusterer = LiquidityClusterer(hm.config)
        for _ in range(12):
            hm._clusterer.add_frame({4490.0: 60}, {}, _TS)
        hm._order_book = _book_with({4490.0: 60}, {}, 4500.0)
        events.clear()
        hm._refresh_key_levels(4500.0, _TS)
        await asyncio.sleep(0)

        removed = [e for e in events if e.event_type == "LEVEL_REMOVED"]
        assert any(e.price_zone == 4510.0 and e.role == "resistance" for e in removed)

    async def test_level_removed_waits_for_three_consecutive_absences(self):
        events: list[LiquidityKeyLevelEvent] = []
        hm = self._heatmap(min_persistence_frames=3, level_removed_hysteresis=3)
        hm.event_bus.subscribe(LiquidityKeyLevelEvent, events.append)
        mid = 4500.0

        for _ in range(10):
            hm._clusterer.add_frame({4490.0: 40}, {}, _TS)
        hm._order_book = _book_with({4490.0: 40}, {}, mid)
        hm._refresh_key_levels(mid, _TS)
        await asyncio.sleep(0)
        events.clear()

        def refresh_bid(volume: int, seconds: int) -> None:
            ts = datetime(2026, 1, 15, 12, 0, seconds, tzinfo=timezone.utc)
            bids = {4490.0: volume} if volume else {}
            hm._clusterer.add_frame(bids, {}, ts)
            hm._order_book = _book_with(bids, {}, mid)
            hm._refresh_key_levels(mid, ts)

        refresh_bid(0, 1)
        refresh_bid(40, 2)
        refresh_bid(0, 3)
        await asyncio.sleep(0)
        assert [e for e in events if e.event_type == "LEVEL_REMOVED"] == []

        refresh_bid(0, 4)
        await asyncio.sleep(0)
        assert [e for e in events if e.event_type == "LEVEL_REMOVED"] == []

        refresh_bid(0, 5)
        await asyncio.sleep(0)
        removed = [e for e in events if e.event_type == "LEVEL_REMOVED"]
        assert len(removed) == 1
        assert removed[0].price_zone == 4490.0
        assert removed[0].role == "support"

    async def test_membership_smoothing_keeps_one_blank_but_delists_sustained_sweep(self):
        events: list[LiquidityKeyLevelEvent] = []
        hm = self._heatmap(
            min_persistence_frames=3,
            level_removed_hysteresis=1,
            membership_smooth_frames=3,
        )
        hm.event_bus.subscribe(LiquidityKeyLevelEvent, events.append)
        mid = 4500.0

        for _ in range(10):
            hm._clusterer.add_frame({4490.0: 40}, {}, _TS)
        hm._order_book = _book_with({4490.0: 40}, {}, mid)
        hm._refresh_key_levels(mid, _TS)
        await asyncio.sleep(0)
        events.clear()

        for second in range(1, 5):
            ts = datetime(2026, 1, 15, 12, 0, second, tzinfo=timezone.utc)
            hm._clusterer.add_frame({}, {}, ts)
            hm._order_book = _book_with({}, {}, mid)
            hm._refresh_key_levels(mid, ts)
            await asyncio.sleep(0)

            if second == 1:
                assert 4490.0 in hm._known_resting_prices
                assert [e for e in events if e.event_type == "LEVEL_REMOVED"] == []

        assert 4490.0 not in hm._known_resting_prices
        removed = [e for e in events if e.event_type == "LEVEL_REMOVED"]
        assert len(removed) == 1
        assert removed[0].price_zone == 4490.0

    async def test_new_level_not_refired_on_flicker_inside_removed_hysteresis(self):
        events: list[LiquidityKeyLevelEvent] = []
        hm = self._heatmap(
            min_persistence_frames=3,
            level_removed_hysteresis=3,
            membership_smooth_frames=1,
        )
        hm.event_bus.subscribe(LiquidityKeyLevelEvent, events.append)
        mid = 4500.0

        for _ in range(10):
            hm._clusterer.add_frame({4490.0: 40}, {}, _TS)
        hm._order_book = _book_with({4490.0: 40}, {}, mid)
        hm._refresh_key_levels(mid, _TS)
        await asyncio.sleep(0)
        assert any(e.event_type == "NEW_LEVEL" and e.price_zone == 4490.0 for e in events)
        events.clear()

        missing_ts = datetime(2026, 1, 15, 12, 0, 1, tzinfo=timezone.utc)
        hm._clusterer.add_frame({}, {}, missing_ts)
        hm._order_book = _book_with({}, {}, mid)
        hm._refresh_key_levels(mid, missing_ts)
        await asyncio.sleep(0)
        assert hm._level_removed_miss_counts[4490.0] == 1
        assert [e for e in events if e.event_type == "LEVEL_REMOVED"] == []

        reappear_ts = datetime(2026, 1, 15, 12, 0, 2, tzinfo=timezone.utc)
        hm._clusterer.add_frame({4490.0: 40}, {}, reappear_ts)
        hm._order_book = _book_with({4490.0: 40}, {}, mid)
        hm._refresh_key_levels(mid, reappear_ts)
        await asyncio.sleep(0)

        assert 4490.0 in hm._known_resting_prices
        assert 4490.0 not in hm._level_removed_miss_counts
        assert [e for e in events if e.event_type == "NEW_LEVEL"] == []

    async def test_recent_removed_levels_record_swept_vs_pulled(self):
        from booksmart.indicators.liquidity.heatmap import DepthFrame

        cfg = _cfg(
            cluster_ticks=1,
            min_cluster_persistence_pct=0.10,
            min_cluster_volume=30,
            frame_interval_ms=1,
            distance_clip_dollars=0.0,
            min_persistence_frames=3,
            level_removed_hysteresis=1,
            absorption_match_grace_refreshes=5,
            membership_smooth_frames=1,
            max_frames=10,
        )
        hm = LiquidityHeatmap(EventBus(), cfg, instrument="GCM6")
        mid = 4500.0

        def push_pulled_frame(volume: int, ts: datetime) -> None:
            bids = {4480.0: volume}
            if len(hm._frames) == hm._frames.maxlen:
                old = hm._frames[0]
                hm._clusterer.remove_binned_frame(old.bid_bins, old.ask_bins)
            bid_bins, ask_bins = hm._clusterer.add_frame(bids, {}, ts)
            hm._frames.append(DepthFrame(
                timestamp=ts,
                bid_bins=bid_bins,
                ask_bins=ask_bins,
                mid_price=mid,
                spread=0.10,
            ))
            hm._order_book = _book_with(bids, {}, mid)

        for _ in range(10):
            hm._clusterer.add_frame({4490.0: 40}, {}, _TS)
        hm._order_book = _book_with({4490.0: 40}, {}, mid)
        hm._refresh_key_levels(mid, _TS)

        swept_ts = _TS + timedelta(seconds=1)
        hm._clusterer.add_frame({}, {}, swept_ts)
        hm._order_book = _book_with({}, {}, mid)
        hm._refresh_key_levels(mid, swept_ts)

        pulled_present_ts = _TS + timedelta(seconds=30)
        for _ in range(10):
            push_pulled_frame(40, pulled_present_ts)
        hm._refresh_key_levels(mid, pulled_present_ts)
        assert 4480.0 in hm._known_resting_prices

        pulled_ts = _TS + timedelta(seconds=61)
        for _ in range(10):
            push_pulled_frame(1, pulled_ts)
        hm._refresh_key_levels(mid, pulled_ts)
        assert not hm._clusterer.is_swept_bin(4480.0)

        summary = (await hm.get_heatmap_summary("GCM6"))["recent_removed_levels"]
        assert summary == [
            {"price": 4480.0, "role": "support", "swept": False, "age_s": 0.0},
            {"price": 4490.0, "role": "support", "swept": True, "age_s": 60.0},
        ]

    async def test_recent_removed_levels_ttl_expiry(self):
        hm = self._heatmap()
        hm._record_recent_removed_level(4490.0, "support", _TS, swept=False)
        hm._record_recent_removed_level(
            4510.0, "resistance", _TS + timedelta(minutes=16), swept=False,
        )

        summary = (await hm.get_heatmap_summary("GCM6"))["recent_removed_levels"]
        assert summary == [
            {"price": 4510.0, "role": "resistance", "swept": False, "age_s": 0.0}
        ]

    async def test_recent_removed_levels_summary_is_newest_first_and_capped(self):
        hm = self._heatmap()
        for idx in range(6):
            hm._record_recent_removed_level(
                4490.0 + idx,
                "support",
                _TS + timedelta(seconds=idx),
                swept=False,
            )

        summary = (await hm.get_heatmap_summary("GCM6"))["recent_removed_levels"]
        assert [row["price"] for row in summary] == [
            4495.0, 4494.0, 4493.0, 4492.0, 4491.0,
        ]
        assert all("age_s" in row for row in summary)

    def test_recent_removed_levels_clear_on_reset_paths(self):
        hm = self._heatmap()
        hm._record_recent_removed_level(4490.0, "support", _TS, swept=True)

        hm.reset()
        assert list(hm._recent_removed_levels) == []

        hm._record_recent_removed_level(4510.0, "resistance", _TS, swept=False)
        hm.reset_daily()
        assert list(hm._recent_removed_levels) == []

    async def test_swept_grace_ages_by_refresh_not_qualification_reads(self):
        hm = self._heatmap(
            min_persistence_frames=10,
            absorption_match_grace_refreshes=5,
            absorption_proximity_ticks=5,
        )
        mid = 4500.0
        event_ts = _TS.isoformat()
        absorption = [
            {"price_level": 4490.0, "timestamp": event_ts, "volume": 50, "side": "SELL"}
        ]

        def push_frame(bids: dict[float, int], asks: dict[float, int], ts: datetime) -> None:
            _push_frame(hm, bids, asks, mid, ts)

        def swept_match() -> dict | None:
            match_levels = hm._clusterer.get_absorption_match_levels(
                mid,
                book_levels=hm._book_levels(),
            )
            return next((lv for lv in match_levels if lv["price_zone"] == 4490.0), None)

        for _ in range(10):
            push_frame({4490.0: 40}, {}, _TS)
        hm._refresh_key_levels(mid, _TS)
        initial = await hm.get_absorption_at_levels("GCM6", absorption)
        assert len(initial) == 1
        assert initial[0]["resting_volume_at_start"] == 40

        ts = datetime(2026, 1, 15, 12, 0, 1, tzinfo=timezone.utc)
        push_frame({}, {}, ts)
        hm._refresh_key_levels(mid, ts)
        assert 4490.0 not in {lv["price_zone"] for lv in hm._known_key_levels}
        assert swept_match()["swept"] is True

        for second in range(2, 9):
            ts = datetime(2026, 1, 15, 12, 0, second, tzinfo=timezone.utc)
            push_frame({}, {}, ts)
            hm._clusterer.compute_key_levels(mid, book_levels=hm._book_levels())
            await hm.get_liquidity_targets("GCM6")

        swept = swept_match()
        assert swept is not None
        assert swept["swept"] is True
        results = await hm.get_absorption_at_levels("GCM6", absorption)
        assert len(results) == 1
        assert results[0]["level_price_zone"] == 4490.0
        assert results[0]["level_outcome"] == "BROKEN"

        for refresh in range(2, 6):
            ts = datetime(2026, 1, 15, 12, 0, 10 + refresh, tzinfo=timezone.utc)
            push_frame({}, {}, ts)
            hm._refresh_key_levels(mid, ts)
            assert 4490.0 not in {lv["price_zone"] for lv in hm._known_key_levels}
            swept = swept_match()
            assert swept is not None
            assert swept["swept"] is True

        ts = datetime(2026, 1, 15, 12, 0, 16, tzinfo=timezone.utc)
        push_frame({}, {}, ts)
        hm._refresh_key_levels(mid, ts)
        assert swept_match() is None
        assert await hm.get_absorption_at_levels("GCM6", absorption) == []

    async def test_swept_first_crossref_reports_swept_and_broken(self):
        hm = self._heatmap(
            min_persistence_frames=10,
            absorption_match_grace_refreshes=5,
            absorption_proximity_ticks=5,
        )
        mid = 4500.0

        def push_frame(bids: dict[float, int], asks: dict[float, int], ts: datetime) -> None:
            _push_frame(hm, bids, asks, mid, ts)

        for _ in range(10):
            push_frame({4490.0: 40}, {}, _TS)
        hm._refresh_key_levels(mid, _TS)

        sweep_ts = datetime(2026, 1, 15, 12, 0, 1, tzinfo=timezone.utc)
        push_frame({}, {}, sweep_ts)
        hm._refresh_key_levels(mid, sweep_ts)
        absorption = [
            {
                "price_level": 4490.0,
                "timestamp": sweep_ts.isoformat(),
                "volume": 50,
                "side": "SELL",
            }
        ]

        results = await hm.get_absorption_at_levels("GCM6", absorption)

        assert len(results) == 1
        row = results[0]
        assert row["level_swept"] is True
        assert row["current_volume_at_level"] == 0
        assert row["resting_volume_at_start"] == 0
        assert row["level_outcome"] == "BROKEN"

    def test_absorption_path_uses_match_universe_without_published_cache(self):
        """get_absorption_at_levels uses the D7 match universe and leaves the
        published key-level cache untouched.
        """
        vp = FakeVolumeProfile(state={
            "poc": 4490.0,
            "value_area_high": None,
            "value_area_low": None,
            "high_volume_nodes": [],
            "prior_day": None,
        })
        hm = self._heatmap(vp=vp)
        for _ in range(14):
            hm._clusterer.add_frame({4490.0: 60}, {4510.1: 70}, _TS)
        _push_frame(hm, {4490.0: 60}, {4510.1: 70}, 4500.0, _TS)

        events = [{"price_level": 4490.0, "timestamp": "t1", "volume": 10, "side": "SELL"}]
        results = asyncio.run(
            hm.get_absorption_at_levels("GCM6", events)
        )
        assert len(results) == 1
        assert results[0]["level_price_zone"] == 4490.0
        assert hm._clusterer._cached_levels == []


class TestEnrichSideRederivation:
    def test_cached_level_rederives_resting_volume_when_mid_crosses(self):
        """A cache-valid call with mid on the other side of a bin must flip the
        role AND re-derive resting_volume to the new side, not show the stale
        compute-time side's volume.
        """
        cfg = _cfg(cluster_ticks=1, min_cluster_persistence_pct=0.10, min_cluster_volume=1)
        c = LiquidityClusterer(cfg)
        # Both sides resting at the same bin: bid 30, ask 80.
        _warm(c, {4455.0: 30}, {4455.0: 80})

        first = c.compute_key_levels(4456.0)  # bin below mid -> support, bid side
        lv = next(x for x in first if x["price_zone"] == 4455.0)
        assert lv["role"] == "support"
        assert lv["resting_volume"] == 30

        # No frames added between calls: cache stays valid. Mid now below the bin.
        second = c.compute_key_levels(4454.0)
        lv = next(x for x in second if x["price_zone"] == 4455.0)
        assert lv["role"] == "resistance"
        assert lv["resting_volume"] == 80  # ask side, re-derived at query time
