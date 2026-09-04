"""Regression tests for liquidity indicator bug fixes.

Phases covered:
  1 — _total_frames stabilisation (clustering.py)
  2 — MBO action counting for stack/pull metadata (dynamics.py)
  3 — on_book_update rate-limiting (marker.py)
  4 — _last_emit dict pruning (marker.py)
  5 — Resting-depth ratio edge-cases (dynamics.py)
  6 — TRANSITIONAL regime classification (dynamics.py)
"""

from __future__ import annotations

import asyncio
import logging
import random
from datetime import datetime, timedelta, timezone
from time import perf_counter
from unittest.mock import MagicMock, patch

import pytest

from booksmart.config import load_heatmap_config
from booksmart.core.event_bus import EventBus
from booksmart.core.models import liquidity_marker_event_to_row_dict
from booksmart.core.types import (
    BBO,
    AggregatedLevel,
    LiquidityMarkerEvent,
    LiquidityRegimeEvent,
    Side,
    SignalHorizon,
    TradeEvent,
    classify_horizon,
)
from booksmart.indicators.liquidity.clustering import LiquidityClusterer
from booksmart.indicators.liquidity.config import HeatmapConfig
from booksmart.indicators.liquidity.dynamics import LiquidityMarker, _PriceAccumulator
from booksmart.indicators.liquidity.heatmap import LiquidityHeatmap
from booksmart.indicators.volume_profile.config import VolumeProfileConfig
from booksmart.indicators.volume_profile.tracker import VolumeProfileTracker
from booksmart.websocket.serializers import serialize_liquidity_marker

# ── Helpers ───────────────────────────────────────────────────────────────────


def _make_bbo(bid: float, ask: float) -> BBO:
    return BBO(
        bid=bid,
        bid_size=1,
        ask=ask,
        ask_size=1,
        timestamp=datetime.now(timezone.utc),
    )


def _make_levels(prices_and_sizes: dict[float, int], side: str) -> list[AggregatedLevel]:
    return [
        AggregatedLevel(price=p, side=side, total_size=s, order_count=1)
        for p, s in prices_and_sizes.items()
    ]


def _make_order_book(bids: dict[float, int], asks: dict[float, int], mid: float = 3300.0):
    """Return a mock OrderBook compatible with LiquidityMarker."""
    bid_levels = _make_levels(bids, "BUY")
    ask_levels = _make_levels(asks, "SELL")

    book = MagicMock()
    book.get_depth.return_value = {"bids": bid_levels, "asks": ask_levels}
    book.get_bbo.return_value = _make_bbo(mid - 0.10, mid + 0.10)
    return book


def _small_heatmap_config(**overrides) -> HeatmapConfig:
    """HeatmapConfig with tiny buffers for fast unit tests."""
    defaults = {
        "tick_size": 0.10,
        "cluster_ticks": 5,
        "min_cluster_persistence_pct": 0.30,
        "min_cluster_volume": 1,
        "min_persistence_frames": 10,
        "trend_shift_lookback_frames": 20,
        "frame_interval_ms": 100,
    }
    defaults.update(overrides)
    return HeatmapConfig(**defaults)


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _run(coro):
    """Run a coroutine in a fresh event loop (test helper)."""
    return asyncio.run(coro)


def test_heatmap_settings_overlay_ws_b_knobs(monkeypatch):
    monkeypatch.setenv("HEATMAP_MIN_PERSISTENCE_FRAMES", "123")
    monkeypatch.setenv("HEATMAP_MEMBERSHIP_SMOOTH_FRAMES", "6")
    monkeypatch.setenv("HEATMAP_LEVEL_REMOVED_HYSTERESIS", "4")
    monkeypatch.setenv("HEATMAP_ABSORPTION_MATCH_GRACE_REFRESHES", "7")
    monkeypatch.setenv("HEATMAP_S1_FLIP_MIN_VOLUME", "42")
    monkeypatch.setenv("HEATMAP_ACCEPTANCE_MAX_BEYOND_TICKS", "11")
    monkeypatch.setenv("HEATMAP_VERIFIED_BAND_DOLLARS", "31.5")

    cfg = load_heatmap_config()

    assert cfg.min_persistence_frames == 123
    assert cfg.membership_smooth_frames == 6
    assert cfg.level_removed_hysteresis == 4
    assert cfg.absorption_match_grace_refreshes == 7
    assert cfg.s1_flip_min_volume == 42
    assert cfg.acceptance_max_beyond_ticks == 11
    assert cfg.verified_band_dollars == 31.5



class TestPersistenceCounter:
    """Phase 1 regression: _total_frames tracks buffer size, not lifetime."""

    def _make_clusterer(self, max_frames: int = 10) -> LiquidityClusterer:
        cfg = HeatmapConfig(
            max_frames=max_frames,
            tick_size=0.10,
            cluster_ticks=5,
            min_cluster_persistence_pct=0.01,
            min_cluster_volume=1,
            min_persistence_frames=1,
            trend_shift_lookback_frames=20,
        )
        return LiquidityClusterer(cfg)

    def _add(self, cl: LiquidityClusterer, bids: dict, asks: dict):
        cl.add_frame(bids, asks, _now())

    def _remove(self, cl: LiquidityClusterer, bids: dict, asks: dict):
        # remove_binned_frame takes what add_frame returned. These tests keep
        # naming raw levels, so bin them here exactly as add_frame does.
        cl.remove_binned_frame(cl._aggregate_to_bins(bids), cl._aggregate_to_bins(asks))

    def test_total_frames_stabilises_at_buffer_size(self):
        max_frames = 10
        cl = self._make_clusterer(max_frames)
        frame = {3300.0: 100}

        for _i in range(max_frames):
            self._add(cl, frame, {})

        assert cl._total_frames == max_frames

        for _i in range(max_frames):
            self._remove(cl, frame, {})
            self._add(cl, frame, {})

        assert cl._total_frames == max_frames, (
            f"Expected {max_frames}, got {cl._total_frames}"
        )

    def test_total_frames_never_goes_below_zero(self):
        cl = self._make_clusterer(10)
        self._remove(cl, {3300.0: 50}, {})
        assert cl._total_frames == 0

    def test_persistence_remains_correct_after_buffer_fills(self):
        max_frames = 10
        cl = self._make_clusterer(max_frames)
        frame = {3300.0: 200}

        for _ in range(max_frames * 2):
            self._remove(cl, frame, {})
            self._add(cl, frame, {})

        bin_p = cl._round_to_bin(3300.0)
        assert bin_p in cl._bins, "Persistent bin should exist"
        stats = cl._bins[bin_p]
        persistence = cl._persistence(stats)
        assert persistence == pytest.approx(1.0, abs=0.05), (
            f"Persistence should be ~1.0, got {persistence}"
        )

    def test_key_levels_produced_after_long_runtime(self):
        max_frames = 10
        cl = self._make_clusterer(max_frames)
        frame = {3300.0: 200}

        for _ in range(max_frames):
            self._add(cl, frame, {})

        for _ in range(max_frames * 2):
            self._remove(cl, frame, {})
            self._add(cl, frame, {})

        levels = cl.compute_key_levels(3300.0)
        assert len(levels) >= 1, "Should produce at least one key level after long runtime"


# ── Phase 2: MBO Action Counts ────────────────────────────────────────────────


class TestTrendIncrementalStats:
    """WS-A: trend older/recent sums stay equivalent to brute force."""

    def _sum_frames(
        self, frames: list[tuple[dict[float, int], dict[float, int]]]
    ) -> dict[float, int]:
        sums: dict[float, int] = {}
        for bid_bins, ask_bins in frames:
            for side_bins in (bid_bins, ask_bins):
                for bin_p, vol in side_bins.items():
                    sums[bin_p] = sums.get(bin_p, 0) + vol
        return sums

    def _brute_trend(
        self, frames: list[tuple[dict[float, int], dict[float, int]]], bin_p: float
    ) -> str:
        n = len(frames)
        if n < 100:
            return "stable"

        half = n // 2
        recent_sum = sum(f[0].get(bin_p, 0) + f[1].get(bin_p, 0) for f in frames[half:])
        older_sum = sum(f[0].get(bin_p, 0) + f[1].get(bin_p, 0) for f in frames[:half])
        recent_avg = recent_sum / half
        older_avg = older_sum / half

        if older_avg == 0:
            return "stable"
        ratio = recent_avg / older_avg
        if ratio > 1.15:
            return "building"
        if ratio < 0.85:
            return "thinning"
        return "stable"

    def test_incremental_trend_matches_brute_force_random_sequence(self):
        cfg = _small_heatmap_config(
            cluster_ticks=1,
            trend_shift_lookback_frames=120,
        )
        clusterer = LiquidityClusterer(cfg)
        rng = random.Random(42)
        prices = [round(3299.5 + i * cfg.tick_size, 1) for i in range(12)]
        ts = _now()

        for frame_idx in range(180):
            bids = {
                price: rng.randint(1, 80)
                for price in rng.sample(prices, rng.randint(1, 5))
            }
            asks = {
                price: rng.randint(1, 80)
                for price in rng.sample(prices, rng.randint(1, 5))
            }
            clusterer.add_frame(bids, asks, ts + timedelta(milliseconds=frame_idx))

            frames = list(clusterer._trend_frames)
            half = len(frames) // 2
            assert clusterer._trend_older_sums == self._sum_frames(frames[:half])
            assert clusterer._trend_recent_sums == self._sum_frames(frames[half:])

            for price in prices:
                bin_p = clusterer._round_to_bin(price)
                assert clusterer._compute_trend(bin_p) == self._brute_trend(frames, bin_p)

    def test_regime_and_trend_refresh_micro_benchmark(self):
        cfg = _small_heatmap_config(
            cluster_ticks=20,
            trend_shift_lookback_frames=12_000,
        )
        dyn = LiquidityMarker(cfg, EventBus())
        clusterer = LiquidityClusterer(cfg)
        tick = cfg.tick_size
        ts = _now()

        raw_bids = {3300.0 - (i + 1) * tick: 5 + (i % 7) for i in range(150)}
        raw_asks = {3300.0 + (i + 1) * tick: 5 + (i % 7) for i in range(150)}
        for frame_idx in range(cfg.trend_shift_lookback_frames):
            mid = 3300.0 + frame_idx * 0.01
            dyn._regime_frames.append(
                (mid - 5 * tick, 1000.0, mid + 5 * tick, 1000.0, mid, frame_idx * 0.1)
            )
            clusterer.add_frame(raw_bids, raw_asks, ts + timedelta(milliseconds=frame_idx))

        bins = {
            *clusterer._trend_older_sums.keys(),
            *clusterer._trend_recent_sums.keys(),
        }
        started = perf_counter()
        dyn._detect_regime(ts, "GC")
        for bin_p in bins:
            clusterer._compute_trend(bin_p)
        elapsed_ms = (perf_counter() - started) * 1000.0

        assert elapsed_ms < 100.0


class TestMboActionCounts:
    """Phase 2 regression: raw MBO actions are counted without spoof APIs."""

    def test_action_counts_increment_pending_interval(self):
        dyn = LiquidityMarker(_small_heatmap_config(), EventBus())

        dyn.on_mbo_event("ADD")
        dyn.on_mbo_event("DELETE")
        dyn.on_mbo_event("MODIFY")

        assert dyn._mbo_add_count == 1
        assert dyn._mbo_delete_count == 1
        assert dyn._mbo_modify_count == 1

    def test_unknown_action_is_ignored(self):
        dyn = LiquidityMarker(_small_heatmap_config(), EventBus())

        dyn.on_mbo_event("UNKNOWN")

        assert dyn._mbo_add_count == 0
        assert dyn._mbo_delete_count == 0
        assert dyn._mbo_modify_count == 0

    async def test_action_counts_emit_on_current_stack_interval(self):
        cfg = _small_heatmap_config(
            marker_threshold=10,
            comparison_window_seconds=0.2,
            sub_comparison_seconds=0.1,
            frame_interval_ms=100,
        )
        bus = EventBus()
        emitted: list[LiquidityMarkerEvent] = []

        def _capture(e: LiquidityMarkerEvent):
            emitted.append(e)

        bus.subscribe(LiquidityMarkerEvent, _capture)
        dyn = LiquidityMarker(cfg, bus)

        with patch(
            "booksmart.indicators.liquidity.dynamics.time.monotonic",
            side_effect=[0.0, 0.1, 0.2],
        ):
            # Frame 1: baseline (sub-comparison saves this)
            dyn.on_frame({3295.0: 100}, {}, 3300.0, _now(), [], "GC")
            dyn.on_mbo_event("ADD")
            dyn.on_mbo_event("DELETE")
            dyn.on_mbo_event("MODIFY")
            # Frame 2: sub-comparison detects +25 delta at 3295.0
            dyn.on_frame({3295.0: 125}, {}, 3300.0, _now(), [], "GC")
            # Frame 3: triggers the time-driven 0.2s window flush
            dyn.on_frame({3295.0: 125}, {}, 3300.0, _now(), [], "GC")
        await asyncio.sleep(0)

        assert emitted
        event = emitted[-1]
        assert event.dominant == "STACKING"
        assert event.mbo_add_count == 1
        assert event.mbo_delete_count == 1
        assert event.mbo_modify_count == 1

    async def test_marker_omits_sample_count_on_an_mbp_only_book(self):
        """F14: the live marker carries no sample_count at all.

        The same harness as the arm above with the three on_mbo_event calls
        removed, which is what the live path looks like once the bridge is
        no longer asked for MBO. An MBO-derived count on a book with no MBO
        stream does not raise, it reads zero on every marker forever.

        The first fix repointed the field onto the level-change tally, which
        made it an exact duplicate of order_count and left the persisted
        liquidity_dynamics.sample_count changing meaning mid-column with
        nothing in the row to mark the boundary. Dropping it from the event
        instead writes NULL for every new row, and a NULL is the boundary.
        That is the marker_state precedent, three lines up the same
        normalizer at websocket/history_api.py:371-374. The history API keeps
        serving the column, because old rows do carry a reading.
        """
        cfg = _small_heatmap_config(
            marker_threshold=10,
            comparison_window_seconds=0.2,
            sub_comparison_seconds=0.1,
            frame_interval_ms=100,
        )
        bus = EventBus()
        emitted: list[LiquidityMarkerEvent] = []
        bus.subscribe(LiquidityMarkerEvent, emitted.append)
        dyn = LiquidityMarker(cfg, bus)

        with patch(
            "booksmart.indicators.liquidity.dynamics.time.monotonic",
            side_effect=[0.0, 0.1, 0.2],
        ):
            dyn.on_frame({3295.0: 100}, {}, 3300.0, _now(), [], "GC")
            dyn.on_frame({3295.0: 125}, {}, 3300.0, _now(), [], "GC")
            dyn.on_frame({3295.0: 125}, {}, 3300.0, _now(), [], "GC")
        await asyncio.sleep(0)

        assert emitted
        event = emitted[-1]
        assert event.mbo_add_count == 0
        assert event.mbo_delete_count == 0
        assert event.mbo_modify_count == 0
        # The positive control is the marker itself, and it is what separates
        # a lost count from an empty window: this book DID produce level
        # changes, so the sum below is not zero for want of anything to count.
        # dominant is decided by net_impact rather than by these two, so it
        # would read STACKING even if both were zero.
        assert event.stacking_count + event.pulling_count > 0
        # order_count is the tally that survives. Pinning the identity here is
        # what stops a duplicate of it being reintroduced under another name.
        assert event.order_count == event.stacking_count + event.pulling_count

        assert not hasattr(event, "sample_count")
        assert "sample_count" not in liquidity_marker_event_to_row_dict(event)
        assert "sample_count" not in serialize_liquidity_marker(event)


# ── Phase 5: Resting Depth Ratio Edge Cases ───────────────────────────────────


class TestLiquidityMarkerTimeWindows:
    """WS-A: marker sub-comparison and flush cadence is monotonic-time driven."""

    def _make_dynamics(
        self, *, comparison_window_seconds: float, sub_comparison_seconds: float
    ) -> tuple[LiquidityMarker, list[LiquidityMarkerEvent]]:
        cfg = _small_heatmap_config(
            marker_threshold=10,
            comparison_window_seconds=comparison_window_seconds,
            sub_comparison_seconds=sub_comparison_seconds,
            frame_interval_ms=100,
        )
        bus = EventBus()
        emitted: list[LiquidityMarkerEvent] = []
        bus.subscribe(LiquidityMarkerEvent, emitted.append)
        return LiquidityMarker(cfg, bus), emitted

    async def test_thin_tape_flushes_on_wall_time_with_truthful_window_seconds(self):
        dyn, emitted = self._make_dynamics(
            comparison_window_seconds=60.0,
            sub_comparison_seconds=10.0,
        )
        start = _now()

        with patch(
            "booksmart.indicators.liquidity.dynamics.time.monotonic",
            side_effect=[float(i) for i in range(61)],
        ):
            for second in range(61):
                dyn.on_frame(
                    {3295.0: 100 + second},
                    {},
                    3300.0,
                    start + timedelta(seconds=second),
                    [],
                    "GC",
                )
        await asyncio.sleep(0)

        assert emitted
        event = emitted[-1]
        assert event.window_seconds == pytest.approx(60.0, abs=0.01)
        assert event.volume_delta == 60

    async def test_net_positive_mixed_subs_labels_stacking(self):
        dyn, emitted = self._make_dynamics(
            comparison_window_seconds=6.0,
            sub_comparison_seconds=1.0,
        )
        volumes = [100, 96, 92, 88, 84, 80, 130]
        start = _now()

        with patch(
            "booksmart.indicators.liquidity.dynamics.time.monotonic",
            side_effect=[float(i) for i in range(len(volumes))],
        ):
            for second, volume in enumerate(volumes):
                dyn.on_frame(
                    {3295.0: volume},
                    {},
                    3300.0,
                    start + timedelta(seconds=second),
                    [],
                    "GC",
                )
        await asyncio.sleep(0)

        assert emitted
        event = emitted[-1]
        assert event.volume_delta == 30
        assert event.stacking_count == 1
        assert event.pulling_count == 5
        assert event.dominant == "STACKING"
        assert event.event_type == "STACKING"

    async def test_summary_marker_entry_carries_window_seconds(self):
        # WS-E D21: the prompt renders window_seconds from each summary marker
        # entry (not the event). Guard the producer→renderer contract: the
        # get_summary() stacking/pulling dicts must carry the actual window.
        dyn, _ = self._make_dynamics(
            comparison_window_seconds=6.0,
            sub_comparison_seconds=1.0,
        )
        volumes = [100, 96, 92, 88, 84, 80, 130]
        start = _now()

        with patch(
            "booksmart.indicators.liquidity.dynamics.time.monotonic",
            side_effect=[float(i) for i in range(len(volumes))],
        ):
            for second, volume in enumerate(volumes):
                dyn.on_frame(
                    {3295.0: volume},
                    {},
                    3300.0,
                    start + timedelta(seconds=second),
                    [],
                    "GC",
                )
        await asyncio.sleep(0)

        stacking = dyn.get_summary()["active_stacking"]
        assert stacking
        assert stacking[-1]["window_seconds"] == pytest.approx(6.0, abs=0.01)


class TestImbalanceRatioEdgeCases:
    """Phase 5 regression: meaningful resting-depth ratio when one side is empty."""

    def _make_dynamics(self) -> LiquidityMarker:
        cfg = _small_heatmap_config()
        bus = EventBus()
        return LiquidityMarker(cfg, bus)

    def test_bid_only_returns_99(self):
        dyn = self._make_dynamics()
        dyn._update_imbalance({3295.0: 100}, {}, 3300.0)
        assert dyn._last_imbalance["resting_depth_ratio"] == 99.0

    def test_bid_only_near_returns_99(self):
        dyn = self._make_dynamics()
        dyn._update_imbalance({3299.0: 100}, {}, 3300.0)
        assert dyn._last_imbalance["near_resting_depth_ratio"] == 99.0

    def test_both_empty_returns_1(self):
        dyn = self._make_dynamics()
        dyn._update_imbalance({}, {}, 3300.0)
        assert dyn._last_imbalance["resting_depth_ratio"] == 1.0
        assert dyn._last_imbalance["near_resting_depth_ratio"] == 1.0

    def test_normal_case_unchanged(self):
        dyn = self._make_dynamics()
        dyn._update_imbalance({3295.0: 200}, {3305.0: 100}, 3300.0)
        ratio = dyn._last_imbalance["resting_depth_ratio"]
        assert ratio == pytest.approx(2.0, abs=0.01)

    def test_ask_only_returns_small_ratio(self):
        dyn = self._make_dynamics()
        dyn._update_imbalance({}, {3305.0: 100}, 3300.0)
        ratio = dyn._last_imbalance["resting_depth_ratio"]
        assert ratio == pytest.approx(0.0, abs=0.01)



class TestRegimeTransitional:
    """Phase 6 regression: skew dead-zone shifts classified as TRANSITIONAL."""

    def _make_dynamics(self) -> LiquidityMarker:
        cfg = _small_heatmap_config(trend_shift_lookback_frames=20)
        bus = EventBus()
        return LiquidityMarker(cfg, bus)

    def _inject_regime_frames(
        self,
        dyn: LiquidityMarker,
        older_bid_skew: float,
        older_ask_skew: float,
        recent_bid_skew: float,
        recent_ask_skew: float,
        n_frames: int = 20,
    ):
        """Populate _regime_frames to produce a known mid-relative skew shift.

        First half anchors the older skew; second half anchors the recent skew.
        Skew is (side_com - mid) / tick, matching LiquidityMarker's regime input.
        """
        half = n_frames // 2
        tick = dyn.config.tick_size
        mid = 3300.0
        # Spaced at the configured frame interval so the injected deque has the
        # span a real one would. C8 measures window_seconds off that span.
        step = dyn.config.frame_interval_ms / 1000.0

        for i in range(half):
            dyn._regime_frames.append(
                (
                    mid + older_bid_skew * tick,
                    1000.0,
                    mid + older_ask_skew * tick,
                    1000.0,
                    mid,
                    i * step,
                )
            )
        for i in range(half):
            dyn._regime_frames.append(
                (
                    mid + recent_bid_skew * tick,
                    1000.0,
                    mid + recent_ask_skew * tick,
                    1000.0,
                    mid,
                    (half + i) * step,
                )
            )

    def _get_regime(self, dyn: LiquidityMarker) -> str:
        dyn._detect_regime(_now(), "GC")
        return dyn._current_regime

    def test_asymmetric_shift_is_transitional(self):
        """bid_shift=2.6, ask_shift=0.6 -> avg=1.6 -> TRANSITIONAL."""
        dyn = self._make_dynamics()
        self._inject_regime_frames(
            dyn,
            older_bid_skew=-50.0,
            older_ask_skew=50.0,
            recent_bid_skew=-47.4,
            recent_ask_skew=50.6,
        )
        regime = self._get_regime(dyn)
        assert regime == "TRANSITIONAL", f"Expected TRANSITIONAL, got {regime}"

    def test_range_requires_max_shift_below_2(self):
        """bid_shift=1.8, ask_shift=0.3 → max=1.8 < 2.0 → RANGE."""
        dyn = self._make_dynamics()
        self._inject_regime_frames(
            dyn,
            older_bid_skew=-50.0,
            older_ask_skew=50.0,
            recent_bid_skew=-48.2,
            recent_ask_skew=50.3,
        )
        regime = self._get_regime(dyn)
        assert regime == "RANGE", f"Expected RANGE, got {regime}"

    def test_static_book_in_price_trend_is_range(self):
        """A book that follows the mid keeps constant skew and reads RANGE."""
        dyn = self._make_dynamics()
        tick = dyn.config.tick_size
        for i in range(20):
            mid = 3300.0 + i * 0.5
            dyn._regime_frames.append(
                (mid - 5.0 * tick, 1000.0, mid + 5.0 * tick, 1000.0, mid, i * 0.1)
            )
        regime = self._get_regime(dyn)
        assert regime == "RANGE", f"Expected RANGE, got {regime}"

    def test_one_sided_near_mass_evaporation_is_breakout_imminent(self):
        """ask_shift=6.0 with bid skew stable -> BREAKOUT_IMMINENT."""
        dyn = self._make_dynamics()
        self._inject_regime_frames(
            dyn,
            older_bid_skew=-5.0,
            older_ask_skew=2.0,
            recent_bid_skew=-5.0,
            recent_ask_skew=8.0,
        )
        regime = self._get_regime(dyn)
        assert regime == "BREAKOUT_IMMINENT", f"Expected BREAKOUT_IMMINENT, got {regime}"

    def test_uptrend_both_sides_above_3(self):
        """bid_shift=3.5, ask_shift=3.5 → UPTREND (not TRANSITIONAL)."""
        dyn = self._make_dynamics()
        self._inject_regime_frames(
            dyn,
            older_bid_skew=-50.0,
            older_ask_skew=50.0,
            recent_bid_skew=-46.5,
            recent_ask_skew=53.5,
        )
        regime = self._get_regime(dyn)
        assert regime == "UPTREND", f"Expected UPTREND, got {regime}"

    def test_downtrend_both_sides_below_minus_3(self):
        """bid_shift=-3.5, ask_shift=-3.5 → DOWNTREND."""
        dyn = self._make_dynamics()
        self._inject_regime_frames(
            dyn,
            older_bid_skew=-50.0,
            older_ask_skew=50.0,
            recent_bid_skew=-53.5,
            recent_ask_skew=46.5,
        )
        regime = self._get_regime(dyn)
        assert regime == "DOWNTREND", f"Expected DOWNTREND, got {regime}"

    def test_regime_transition_log_includes_shift_values(self, caplog):
        dyn = self._make_dynamics()
        self._inject_regime_frames(
            dyn,
            older_bid_skew=-50.0,
            older_ask_skew=50.0,
            recent_bid_skew=-46.5,
            recent_ask_skew=53.5,
        )

        with caplog.at_level(logging.INFO, logger="booksmart.indicators.liquidity.dynamics"):
            dyn._detect_regime(_now(), "GC")

        message = next(
            record.getMessage()
            for record in caplog.records
            if "Liquidity regime change" in record.getMessage()
        )
        assert "bid_shift=3.50" in message
        assert "ask_shift=3.50" in message

    def test_regime_periodic_log_includes_shift_values(self, caplog):
        dyn = self._make_dynamics()

        with caplog.at_level(logging.INFO, logger="booksmart.indicators.liquidity.dynamics"):
            for _ in range(12):
                dyn._regime_frames.clear()
                self._inject_regime_frames(
                    dyn,
                    older_bid_skew=-50.0,
                    older_ask_skew=50.0,
                    recent_bid_skew=-49.0,
                    recent_ask_skew=51.0,
                )
                dyn._detect_regime(_now(), "GC")

        message = next(
            record.getMessage()
            for record in caplog.records
            if "Liquidity regime evaluation" in record.getMessage()
        )
        assert "regime=RANGE" in message
        assert "bid_shift=1.00" in message
        assert "ask_shift=1.00" in message


# ── Phase 7: Heatmap Session Range ────────────────────────────────────────────


class TestHeatmapSessionRange:
    """Distance-clip controls for key-level clustering."""

    def _make_heatmap(self, **overrides) -> LiquidityHeatmap:
        cfg = _small_heatmap_config(
            distance_clip_dollars=300.0,
            **overrides,
        )
        return LiquidityHeatmap(EventBus(), cfg, instrument="GCM6")

    def test_apply_distance_clip_filters_around_live_mid(self):
        heatmap = self._make_heatmap()

        # Window centres on the live mid_price (3300.0), not any session anchor.
        bids, asks, bid_oc, ask_oc = heatmap._apply_distance_clip(
            bid_levels={2999.9: 10, 3000.0: 20, 3300.0: 30, 3600.0: 40, 3600.1: 50},
            ask_levels={2990.0: 10, 3005.0: 11, 3599.9: 12, 3610.0: 13},
            bid_order_counts={2999.9: 1, 3000.0: 2, 3300.0: 3, 3600.0: 4, 3600.1: 5},
            ask_order_counts={2990.0: 1, 3005.0: 2, 3599.9: 3, 3610.0: 4},
            mid_price=3300.0,
        )

        assert set(bids.keys()) == {3000.0, 3300.0, 3600.0}
        assert set(asks.keys()) == {3005.0, 3599.9}
        assert set(bid_oc.keys()) == {3000.0, 3300.0, 3600.0}
        assert set(ask_oc.keys()) == {3005.0, 3599.9}

    def test_distance_clip_window_recenters_when_mid_moves(self):
        heatmap = self._make_heatmap()

        # Mid drifted to 3600: the window follows it, so 3600-area survives and
        # the old 3300-area is now outside +/-300.
        bids, asks, _, _ = heatmap._apply_distance_clip(
            bid_levels={3290.0: 10, 3600.0: 20, 3899.9: 30, 3901.0: 40},
            ask_levels={3299.0: 10, 3650.0: 11},
            bid_order_counts={},
            ask_order_counts={},
            mid_price=3600.0,
        )

        assert set(bids.keys()) == {3600.0, 3899.9}
        assert set(asks.keys()) == {3650.0}

    def test_resting_beyond_200_dollar_clip_dropped(self):
        """At the gold default clip ($200), resting beyond mid±$200 is dropped;
        the provider clips its candidate set to the same dollar value.
        """
        from booksmart.indicators.liquidity.config import HeatmapConfig

        cfg = HeatmapConfig()
        assert cfg.distance_clip_dollars == 200.0
        heatmap = LiquidityHeatmap(EventBus(), cfg, instrument="GCM6")

        mid = 3300.0
        bids, asks, _, _ = heatmap._apply_distance_clip(
            bid_levels={3099.9: 10, 3100.0: 20, 3300.0: 30, 3500.0: 40, 3500.1: 50},
            ask_levels={3499.9: 11, 3500.2: 12},
            bid_order_counts={},
            ask_order_counts={},
            mid_price=mid,
        )
        # Inside ±$200 (3100..3500) kept; 3099.9 and 3500.1 dropped.
        assert set(bids.keys()) == {3100.0, 3300.0, 3500.0}
        assert set(asks.keys()) == {3499.9}

        # Provider clip uses the SAME dollar half-width.
        from booksmart.indicators.liquidity.historical_levels import (
            HistoricalLevelProvider,
        )

        provider = HistoricalLevelProvider(MagicMock(), "GCM6", cfg)
        candidates = [
            ("dhi:0610", 3500.0),    # exactly +$200 -> kept
            ("dlo:0610", 3100.0),    # exactly -$200 -> kept
            ("whi:W2406", 3500.1),   # just beyond -> dropped
            ("wlo:W2406", 3099.9),   # just beyond -> dropped
        ]
        clipped = provider._clip(candidates, mid)
        assert {tag for tag, _ in clipped} == {"dhi:0610", "dlo:0610"}

    def test_reset_daily_preserves_8h_checkpoints(self):
        heatmap = self._make_heatmap()
        clusterer = heatmap._clusterer
        ts = datetime.now(timezone.utc)

        # Warm the clusterer and record two hourly checkpoints.
        for _ in range(15):
            clusterer.add_frame({3300.0: 50}, {3310.0: 40}, ts)
        clusterer.maybe_record_hourly_checkpoint(10)
        clusterer.maybe_record_hourly_checkpoint(11)
        assert len(clusterer._hourly_checkpoints) == 1
        last_hour = clusterer._last_checkpoint_hour

        heatmap._frames.append(
            MagicMock(
                bid_levels={3320.0: 10},
                ask_levels={3330.0: 12},
                mid_price=3325.5,
                timestamp=ts,
            )
        )
        heatmap._known_key_level_prices = {3325.0}
        heatmap._known_resting_prices = {3325.0}
        heatmap._frames_since_refresh = 7

        heatmap.reset_daily()

        # Same clusterer instance: bins/frames cleared, checkpoints preserved.
        assert heatmap._clusterer is clusterer
        assert clusterer._total_frames == 0
        assert clusterer._bins == {}
        assert len(clusterer._hourly_checkpoints) == 1
        assert clusterer._last_checkpoint_hour == last_hour
        assert len(heatmap._frames) == 0
        assert heatmap._known_key_level_prices == set()
        assert heatmap._known_resting_prices == set()
        assert heatmap._frames_since_refresh == 0


# ── Phase 8: Incomplete BBO Guards ────────────────────────────────────────────


class TestIncompleteBboGuards:
    """Midpoint-dependent liquidity paths should ignore one-sided BBO quotes."""

    def test_heatmap_on_book_update_ignores_one_sided_bbo(self):
        heatmap = LiquidityHeatmap(
            EventBus(),
            _small_heatmap_config(frame_interval_ms=1),
            instrument="GCM6",
        )

        book = MagicMock()
        book.get_bbo.return_value = _make_bbo(3300.0, 0.0)
        book.get_depth.return_value = {
            "bids": _make_levels({3299.9: 12}, "BUY"),
            "asks": _make_levels({3300.1: 10}, "SELL"),
        }

        with patch("booksmart.indicators.liquidity.heatmap.time") as mock_time:
            mock_time.monotonic.return_value = 1000.0
            heatmap.on_book_update(book)

        assert len(heatmap._frames) == 0

    def test_heatmap_on_mbo_event_forwards_action(self):
        heatmap = LiquidityHeatmap(EventBus(), _small_heatmap_config(), instrument="GCM6")

        heatmap._marker.on_mbo_event = MagicMock()
        heatmap.on_mbo_event("ADD")

        heatmap._marker.on_mbo_event.assert_called_once_with("ADD")

    def test_dynamics_on_mbo_event_counts_known_actions(self):
        dyn = LiquidityMarker(_small_heatmap_config(), EventBus())

        dyn.on_mbo_event("ADD")
        dyn.on_mbo_event("DELETE")
        dyn.on_mbo_event("MODIFY")

        assert dyn._mbo_add_count == 1
        assert dyn._mbo_delete_count == 1
        assert dyn._mbo_modify_count == 1


# ── Phase 7 — Stale side volume reset ────────────────────────────────────────


class TestStaleSideVolumes:
    def test_last_volume_resets_when_bin_disappears(self):
        cfg = _small_heatmap_config(cluster_ticks=1)
        c = LiquidityClusterer(cfg)
        ts = datetime.now(timezone.utc)

        c.add_frame({3300.0: 50}, {3310.0: 40}, ts)
        bin_3300 = c._bins[3300.0]
        bin_3310 = c._bins[3310.0]
        assert bin_3300.last_bid_volume == 50
        assert bin_3310.last_ask_volume == 40

        # Second frame: 3300 still has bids, but 3310 has no asks
        c.add_frame({3300.0: 30}, {3320.0: 20}, ts)
        assert bin_3300.last_bid_volume == 30
        assert bin_3310.last_ask_volume == 0  # stale volume reset

    def test_last_volume_updates_on_new_frame(self):
        cfg = _small_heatmap_config(cluster_ticks=1)
        c = LiquidityClusterer(cfg)
        ts = datetime.now(timezone.utc)

        c.add_frame({3300.0: 100}, {3300.0: 80}, ts)
        stats = c._bins[3300.0]
        assert stats.last_bid_volume == 100
        assert stats.last_ask_volume == 80

        c.add_frame({3300.0: 60}, {3300.0: 40}, ts)
        assert stats.last_bid_volume == 60
        assert stats.last_ask_volume == 40


# ── Phase 8 — Checkpoint encapsulation ───────────────────────────────────────


class TestCheckpointEncapsulation:
    def _warm_clusterer(self) -> LiquidityClusterer:
        cfg = _small_heatmap_config(cluster_ticks=1)
        c = LiquidityClusterer(cfg)
        ts = datetime.now(timezone.utc)
        for _ in range(15):
            c.add_frame({3300.0: 50}, {3310.0: 40}, ts)
        return c

    def test_first_call_initializes_hour(self):
        c = self._warm_clusterer()
        c.maybe_record_hourly_checkpoint(10)
        assert c._last_checkpoint_hour == 10
        assert len(c._hourly_checkpoints) == 0

    def test_same_hour_is_noop(self):
        c = self._warm_clusterer()
        c.maybe_record_hourly_checkpoint(10)
        c.maybe_record_hourly_checkpoint(10)
        assert len(c._hourly_checkpoints) == 0

    def test_new_hour_records_checkpoint(self):
        c = self._warm_clusterer()
        c.maybe_record_hourly_checkpoint(10)
        c.maybe_record_hourly_checkpoint(11)
        assert c._last_checkpoint_hour == 11
        assert len(c._hourly_checkpoints) == 1


# ── Phase 9 — 8h persistence count/total ─────────────────────────────────────


class TestPersistence8h:
    def test_no_checkpoints_returns_zeros(self):
        cfg = _small_heatmap_config(cluster_ticks=1)
        c = LiquidityClusterer(cfg)
        count, total, frac = c._get_8h_persistence(3300.0)
        assert (count, total, frac) == (0, 0, 0.0)

    def test_returns_count_and_total(self):
        cfg = _small_heatmap_config(cluster_ticks=1)
        c = LiquidityClusterer(cfg)
        ts = datetime.now(timezone.utc)
        for _ in range(15):
            c.add_frame({3300.0: 50}, {3310.0: 40}, ts)

        # Record 4 hourly transitions — first call only initializes,
        # so 4 calls yield 3 actual checkpoints
        for hour in range(4):
            c.maybe_record_hourly_checkpoint(hour)

        count, total, frac = c._get_8h_persistence(3300.0)
        assert count == 3
        assert total == 3
        assert frac == 1.0

        count2, total2, frac2 = c._get_8h_persistence(9999.0)
        assert count2 == 0
        assert total2 == 3
        assert frac2 == 0.0

    def test_compute_key_levels_includes_persistence_fields(self):
        cfg = _small_heatmap_config(cluster_ticks=1)
        c = LiquidityClusterer(cfg)
        ts = datetime.now(timezone.utc)
        for _ in range(15):
            c.add_frame({3300.0: 50}, {3310.0: 40}, ts)

        levels = c.compute_key_levels(3305.0)
        assert len(levels) > 0
        lv = levels[0]
        assert "persistence_8h" in lv


# ── Phase 10 — Absorption baseline ───────────────────────────────────────────


class TestAbsorptionBaseline:
    def _make_heatmap(self) -> LiquidityHeatmap:
        eb = EventBus()
        cfg = _small_heatmap_config(cluster_ticks=1, absorption_proximity_ticks=10)
        return LiquidityHeatmap(eb, cfg, instrument="GCM5")

    def _populate_frames(
        self, hm: LiquidityHeatmap, bid_vol: int, ask_vol: int, count: int = 15
    ) -> datetime:
        """Feed frames directly into clusterer (bypass rate-limiting).

        Returns the frame timestamp so callers can build event timestamps whose
        baseline age lands inside (or outside) the 90s validity window.
        """
        ts = datetime.now(timezone.utc)
        for _ in range(count):
            hm._clusterer.add_frame({3300.0: bid_vol}, {3300.0: ask_vol}, ts)
        hm._frames.append(self._visible_book(
            hm, {3300.0: bid_vol}, {3300.0: ask_vol}, {3300.0: 1}, {3300.0: 1}, ts,
        ))
        return ts

    @staticmethod
    def _visible_book(hm, bids, asks, bid_oc, ask_oc, ts, mid_price=3300.0):
        """One capture's worth of state: the raw latest book, plus the binned
        window entry that on_book_update retains.

        These were one object until the frame buffer stopped retaining raw
        levels, so a hand-injected frame now has to set both. Absorption reads
        the raw book; everything else reads the window.
        """
        from booksmart.indicators.liquidity.heatmap import BookSnapshot, DepthFrame
        hm._latest_book = BookSnapshot(bids, asks, bid_oc, ask_oc)
        return DepthFrame(
            timestamp=ts,
            bid_bins=hm._clusterer._aggregate_to_bins(bids),
            ask_bins=hm._clusterer._aggregate_to_bins(asks),
            mid_price=mid_price,
            spread=0.10,
        )

    def test_captures_baseline_on_first_call(self):
        hm = self._make_heatmap()
        ts = self._populate_frames(hm, bid_vol=100, ask_vol=100)

        # Event timestamp == frame timestamp -> baseline captured ~0s after the
        # event, inside the 90s validity window so the book verdict is live.
        events = [
            {"price_level": 3300.0, "timestamp": ts.isoformat(), "volume": 50, "side": "BUY"}
        ]
        results = asyncio.run(
            hm.get_absorption_at_levels("GCM5", events)
        )
        assert len(results) == 1
        # BUY aggression resolves the defender to the SELL/ask side.
        assert results[0]["resting_volume_at_start"] == 100
        assert results[0]["baseline_age_seconds"] is not None
        assert results[0]["baseline_age_seconds"] <= 90.0
        # Event carries no explicit outcome -> passthrough defaults to HELD;
        # the book-baseline computation lands in level_outcome.
        assert results[0]["outcome"] == "HELD"
        assert results[0]["level_outcome"] == "HELD"

    def test_uses_stored_baseline_on_subsequent_calls(self):
        hm = self._make_heatmap()
        ts = self._populate_frames(hm, bid_vol=100, ask_vol=100)

        event_ts = ts.isoformat()
        events = [{"price_level": 3300.0, "timestamp": event_ts, "volume": 50, "side": "BUY"}]
        asyncio.run(
            hm.get_absorption_at_levels("GCM5", events)
        )
        baseline, _captured_at, defender_side = hm._absorption_baselines[(3300.0, event_ts)]
        assert baseline == 100
        assert defender_side == "SELL"

        # Reduce volume — baseline should NOT change
        hm._frames[-1] = self._visible_book(
            hm, {3300.0: 20}, {3300.0: 20}, {3300.0: 1}, {3300.0: 1},
            hm._frames[-1].timestamp,
        )
        results = asyncio.run(
            hm.get_absorption_at_levels("GCM5", events)
        )
        assert results[0]["resting_volume_at_start"] == 100  # unchanged
        assert results[0]["current_volume_at_level"] == 20
        # 20 < 100 * 0.5 = 50 → book baseline BROKEN (now level_outcome);
        # the event-level outcome passthrough is independent.
        assert results[0]["level_outcome"] == "BROKEN"

    def test_break_and_flip_bid_stack_does_not_hold_swept_resistance(self):
        hm = self._make_heatmap()
        ts = datetime.now(timezone.utc)

        for _ in range(15):
            hm._clusterer.add_frame({}, {3301.0: 100}, ts)
        hm._frames.append(
            self._visible_book(hm, {}, {3301.0: 100}, {}, {3301.0: 2}, ts)
        )

        event_ts = ts.isoformat()
        events = [{"price_level": 3301.0, "timestamp": event_ts, "volume": 50, "side": "BUY"}]
        first = asyncio.run(
            hm.get_absorption_at_levels("GCM5", events)
        )
        assert first[0]["resting_volume_at_start"] == 100

        flip_ts = ts + timedelta(seconds=1)
        hm._clusterer.add_frame({3301.0: 100}, {}, flip_ts)
        hm._frames[-1] = self._visible_book(
            hm, {3301.0: 100}, {}, {3301.0: 2}, {}, flip_ts,
        )

        results = asyncio.run(
            hm.get_absorption_at_levels("GCM5", events)
        )
        assert results[0]["current_volume_at_level"] == 0
        assert results[0]["level_outcome"] == "BROKEN"

    def test_defender_side_persistence_keeps_level_held(self):
        hm = self._make_heatmap()
        ts = self._populate_frames(hm, bid_vol=10, ask_vol=100)

        event_ts = ts.isoformat()
        events = [{"price_level": 3300.0, "timestamp": event_ts, "volume": 50, "side": "BUY"}]
        asyncio.run(
            hm.get_absorption_at_levels("GCM5", events)
        )

        hm._frames[-1] = self._visible_book(
            hm, {3300.0: 100}, {3300.0: 60}, {3300.0: 4}, {3300.0: 3},
            ts + timedelta(seconds=1),
        )
        results = asyncio.run(
            hm.get_absorption_at_levels("GCM5", events)
        )
        assert results[0]["current_volume_at_level"] == 60
        assert results[0]["order_count_at_level"] == 3
        assert results[0]["level_outcome"] == "HELD"

    def test_prunes_stale_baselines(self):
        hm = self._make_heatmap()
        self._populate_frames(hm, bid_vol=100, ask_vol=100)

        events_old = [{"price_level": 3300.0, "timestamp": "t1", "volume": 50, "side": "BUY"}]
        asyncio.run(
            hm.get_absorption_at_levels("GCM5", events_old)
        )
        assert (3300.0, "t1") in hm._absorption_baselines

        events_new = [{"price_level": 3300.0, "timestamp": "t2", "volume": 60, "side": "SELL"}]
        asyncio.run(
            hm.get_absorption_at_levels("GCM5", events_new)
        )
        assert (3300.0, "t1") not in hm._absorption_baselines
        assert (3300.0, "t2") in hm._absorption_baselines



class TestAbsorptionAtLevelFields(TestAbsorptionBaseline):
    """At-levels rows copy volume_delta_ratio/detection_method/timestamp from source."""

    def test_rows_carry_source_event_fields(self):
        hm = self._make_heatmap()
        self._populate_frames(hm, bid_vol=100, ask_vol=100)

        events = [
            {
                "price_level": 3300.0,
                "timestamp": "2026-06-04T12:00:00+00:00",
                "volume": 50,
                "side": "BUY",
                "detection_method": "VOLUME_DELTA",
                "volume_delta_ratio": 0.12,
            }
        ]
        results = asyncio.run(
            hm.get_absorption_at_levels("GCM5", events)
        )

        assert len(results) == 1
        row = results[0]
        assert row["volume_delta_ratio"] == 0.12
        assert row["detection_method"] == "VOLUME_DELTA"
        assert row["timestamp"] == "2026-06-04T12:00:00+00:00"

    def test_rows_default_when_source_fields_absent(self):
        hm = self._make_heatmap()
        self._populate_frames(hm, bid_vol=100, ask_vol=100)

        events = [{"price_level": 3300.0, "timestamp": "t1", "volume": 50, "side": "BUY"}]
        results = asyncio.run(
            hm.get_absorption_at_levels("GCM5", events)
        )

        assert len(results) == 1
        row = results[0]
        assert row["volume_delta_ratio"] == 0.0
        assert row["detection_method"] == ""
        assert row["timestamp"] == "t1"

    def test_event_outcome_passthrough_independent_of_level_outcome(self):
        # Book baseline holds (100 >= 100*0.5 -> level_outcome HELD) while the
        # event carries an explicit BROKEN outcome; the two coexist independently.
        hm = self._make_heatmap()
        ts = self._populate_frames(hm, bid_vol=100, ask_vol=100)

        events = [
            {
                "price_level": 3300.0,
                "timestamp": ts.isoformat(),
                "volume": 50,
                "side": "BUY",
                "outcome": "BROKEN",
            }
        ]
        results = asyncio.run(
            hm.get_absorption_at_levels("GCM5", events)
        )

        assert len(results) == 1
        row = results[0]
        assert row["outcome"] == "BROKEN"  # event passthrough
        assert row["level_outcome"] == "HELD"  # book baseline computation


# ── F7: timestamped baseline + UNKNOWN past validity ─────────────────────────


class TestAbsorptionBaselineAge(TestAbsorptionBaseline):
    """The book baseline is captured at first cross-ref; its age vs the event
    decides whether the level verdict is trusted or degrades to UNKNOWN.
    """

    def test_recent_event_yields_live_verdict_with_age(self):
        # Event ~30s before the captured frame -> age inside 90s -> live verdict
        # (here HELD, since the first-look defender-side baseline is unchanged).
        hm = self._make_heatmap()
        ts = self._populate_frames(hm, bid_vol=100, ask_vol=100)

        hm._frames[-1] = self._visible_book(
            hm, {3300.0: 20}, {3300.0: 20}, {3300.0: 1}, {3300.0: 1}, ts,
        )
        event_ts = (ts - timedelta(seconds=30)).isoformat()
        events = [{"price_level": 3300.0, "timestamp": event_ts, "volume": 50, "side": "BUY"}]
        results = asyncio.run(
            hm.get_absorption_at_levels("GCM5", events)
        )
        assert results[0]["baseline_age_seconds"] == 30.0
        # baseline captured at 20 (current_vol on first look); 20 >= 20*0.5 -> HELD.
        assert results[0]["level_outcome"] == "HELD"

    def test_late_first_crossref_is_unknown(self):
        # Frame captured 120s after the absorption event -> baseline too stale.
        hm = self._make_heatmap()
        ts = self._populate_frames(hm, bid_vol=100, ask_vol=100)

        event_ts = (ts - timedelta(seconds=120)).isoformat()
        events = [{"price_level": 3300.0, "timestamp": event_ts, "volume": 50, "side": "BUY"}]
        results = asyncio.run(
            hm.get_absorption_at_levels("GCM5", events)
        )
        assert len(results) == 1
        assert results[0]["baseline_age_seconds"] == 120.0
        assert results[0]["level_outcome"] == "UNKNOWN"
        # Compat field still present and computed regardless of validity.
        assert results[0]["resting_volume_at_start"] == 100

    def test_unparseable_timestamp_is_unknown(self):
        hm = self._make_heatmap()
        self._populate_frames(hm, bid_vol=100, ask_vol=100)

        events = [{"price_level": 3300.0, "timestamp": "t1", "volume": 50, "side": "BUY"}]
        results = asyncio.run(
            hm.get_absorption_at_levels("GCM5", events)
        )
        assert len(results) == 1
        assert results[0]["baseline_age_seconds"] is None
        assert results[0]["level_outcome"] == "UNKNOWN"

    def test_missing_timestamp_is_unknown(self):
        hm = self._make_heatmap()
        self._populate_frames(hm, bid_vol=100, ask_vol=100)

        events = [{"price_level": 3300.0, "volume": 50, "side": "BUY"}]
        results = asyncio.run(
            hm.get_absorption_at_levels("GCM5", events)
        )
        assert len(results) == 1
        assert results[0]["baseline_age_seconds"] is None
        assert results[0]["level_outcome"] == "UNKNOWN"


# ── Regime confidence lifecycle ──────────────────────────────────────────────


class TestRegimeConfidence(TestRegimeTransitional):
    """regime_confidence: 0.0 initially, set on every evaluation, zeroed on reset."""

    def test_confidence_zero_before_any_detection(self):
        dyn = self._make_dynamics()
        assert dyn._regime_confidence == 0.0
        assert dyn.get_summary()["regime_confidence"] == 0.0

    def test_confidence_set_after_regime_change(self):
        dyn = self._make_dynamics()
        self._inject_regime_frames(
            dyn,
            older_bid_skew=-50.0,
            older_ask_skew=50.0,
            recent_bid_skew=-46.5,
            recent_ask_skew=53.5,
        )
        regime = self._get_regime(dyn)

        assert regime == "UPTREND"
        assert 0.0 < dyn._regime_confidence <= 1.0
        assert dyn.get_summary()["regime_confidence"] == dyn._regime_confidence

    def test_confidence_rewritten_when_label_holds(self):
        """D490: a same-label re-evaluation must rewrite the magnitude."""
        dyn = self._make_dynamics()
        self._inject_regime_frames(
            dyn,
            older_bid_skew=-50.0,
            older_ask_skew=50.0,
            recent_bid_skew=-46.5,
            recent_ask_skew=53.5,
        )
        assert self._get_regime(dyn) == "UPTREND"
        assert dyn._regime_confidence == pytest.approx(0.7)

        self._inject_regime_frames(
            dyn,
            older_bid_skew=-50.0,
            older_ask_skew=50.0,
            recent_bid_skew=-45.0,
            recent_ask_skew=55.0,
        )
        assert self._get_regime(dyn) == "UPTREND"
        assert dyn._regime_confidence == pytest.approx(1.0)
        assert dyn.get_summary()["regime_confidence"] == pytest.approx(1.0)

    def test_confidence_zeroed_on_reset(self):
        dyn = self._make_dynamics()
        self._inject_regime_frames(
            dyn,
            older_bid_skew=-50.0,
            older_ask_skew=50.0,
            recent_bid_skew=-46.5,
            recent_ask_skew=53.5,
        )
        self._get_regime(dyn)
        assert dyn._regime_confidence > 0.0

        dyn.reset_session()
        assert dyn._regime_confidence == 0.0
        assert dyn.get_summary()["regime_confidence"] == 0.0

    def test_uptrend_confidence_reads_the_average_not_one_side(self):
        """Every arm above uses symmetric skews, where avg, max and each side
        are identical, so nothing pinned WHICH statistic the formula reads."""
        dyn = self._make_dynamics()
        self._inject_regime_frames(
            dyn,
            older_bid_skew=-50.0,
            older_ask_skew=50.0,
            recent_bid_skew=-46.9,
            recent_ask_skew=54.5,
        )
        # bid_shift 3.1, ask_shift 4.5: avg 3.8 -> 0.76, max 4.5 -> 0.9, bid -> 0.62.
        assert self._get_regime(dyn) == "UPTREND"
        assert dyn.get_summary()["regime_confidence"] == pytest.approx(0.76)

    def test_downtrend_confidence_reads_the_average_not_one_side(self):
        dyn = self._make_dynamics()
        self._inject_regime_frames(
            dyn,
            older_bid_skew=-50.0,
            older_ask_skew=50.0,
            recent_bid_skew=-53.1,
            recent_ask_skew=45.5,
        )
        assert self._get_regime(dyn) == "DOWNTREND"
        assert dyn.get_summary()["regime_confidence"] == pytest.approx(0.76)

    def test_published_confidence_is_rounded_to_three_decimals(self):
        """The write must sit BELOW the round(), or an unrounded float reaches
        the specialist prompt. Every branch caps itself first, so the outer
        min/max is unobservable and the rounding is the whole contract.
        """
        dyn = self._make_dynamics()
        self._inject_regime_frames(
            dyn,
            older_bid_skew=-5.0,
            older_ask_skew=2.0,
            recent_bid_skew=-5.0,
            recent_ask_skew=7.551,
        )
        # ask_shift 5.551 clears the breakout gate: 0.5551 raw, 0.555 published.
        assert self._get_regime(dyn) == "BREAKOUT_IMMINENT"
        assert dyn.get_summary()["regime_confidence"] == pytest.approx(0.555)

    def test_confidence_floor_binds_at_a_small_trend_shift(self):
        """At the shipped config every arm bottoms out at 0.3, so the 0.1 floor
        is unreachable and nothing pinned it."""
        cfg = _small_heatmap_config(
            trend_shift_lookback_frames=20,
            regime_trend_shift=0.1,
            regime_range_max_shift=0.05,
        )
        dyn = LiquidityMarker(cfg, EventBus())
        self._inject_regime_frames(
            dyn,
            older_bid_skew=-50.0,
            older_ask_skew=50.0,
            recent_bid_skew=-49.89,
            recent_ask_skew=50.11,
        )
        # shifts 0.11 -> 0.11 / 2.1 = 0.052, under the floor.
        assert self._get_regime(dyn) == "UPTREND"
        assert dyn.get_summary()["regime_confidence"] == 0.1

    def test_window_halves_split_an_odd_frame_count_low(self):
        """_inject_regime_frames always appends an even count, so `half` was
        pinned only where n // 2 and (n + 1) // 2 agree. The deque is odd for
        half of warm-up and after every reset.
        """
        dyn = self._make_dynamics()
        tick = dyn.config.tick_size
        mid = 3300.0
        for i in range(9):
            dyn._regime_frames.append(
                (mid - 50.0 * tick, 1000.0, mid + 50.0 * tick, 1000.0, mid, i * 0.1)
            )
        for i in range(9, 19):
            dyn._regime_frames.append(
                (mid - 46.9 * tick, 1000.0, mid + 54.5 * tick, 1000.0, mid, i * 0.1)
            )

        # half = 9 keeps the halves pure. half = 10 pulls one recent frame into
        # the older half, dropping bid_shift to 2.79 and the label to
        # TRANSITIONAL.
        assert self._get_regime(dyn) == "UPTREND"
        assert dyn.get_summary()["regime_confidence"] == pytest.approx(0.76)


class TestRegimeShiftAndDwell(TestRegimeTransitional):
    """D490: the chip reads LABEL +X.Xt - Nm, so the wire needs all three.

    Every arm uses asymmetric skews. Under symmetric input the average, the
    maximum and each single side are numerically identical, so the basis a
    branch reports would be pinned by nothing.

    Every dwell assertion is EXACT, and it can be because the field is a
    duration. The epoch it replaced needed an explicit `abs=` on every arm,
    since `pytest.approx`'s default tolerance is RELATIVE and on a Unix epoch
    that band is about 1788 seconds, wide enough to swallow a ten-minute jump.

    Every shift assertion is EXACT for a different reason. The skews arrive
    with float noise of order 1e-12, and a relative tolerance swallows that,
    so `approx` left `round(shift_ticks, 2)` deletable-green. Exact equality
    is the contract: the published value is two decimals.

    Each dwell arm sets `_last_frame_timestamp` directly. That is an arrange
    rather than an assert, and it is the second operand of the subtraction, so
    fixing it is what makes the transition instant assertable exactly.
    """

    def _uptrend(self, dyn, recent_bid: float, recent_ask: float) -> None:
        self._inject_regime_frames(
            dyn,
            older_bid_skew=-50.0,
            older_ask_skew=50.0,
            recent_bid_skew=recent_bid,
            recent_ask_skew=recent_ask,
        )

    def _downtrend(self, dyn) -> None:
        self._inject_regime_frames(
            dyn,
            older_bid_skew=-50.0,
            older_ask_skew=50.0,
            recent_bid_skew=-53.1,
            recent_ask_skew=45.5,
        )

    def test_summary_carries_the_shift_its_basis_and_the_dwell(self):
        dyn = self._make_dynamics()
        self._uptrend(dyn, -46.9, 54.5)
        t0 = _now()
        dyn._last_frame_timestamp = t0 + timedelta(seconds=90)  # hygiene: arrange only
        dyn._detect_regime(t0, "GC")

        # bid_shift 3.1, ask_shift 4.5 -> avg 3.8, max 4.5.
        summary = dyn.get_summary()
        assert summary["regime"] == "UPTREND"
        assert summary["regime_shift_ticks"] == 3.8
        assert summary["regime_shift_basis"] == "avg"
        assert summary["regime_dwell_seconds"] == 90.0

    def test_downtrend_keeps_the_sign(self):
        """The average is signed, and its sign is the direction of the drift."""
        dyn = self._make_dynamics()
        self._downtrend(dyn)
        dyn._detect_regime(_now(), "GC")

        summary = dyn.get_summary()
        assert summary["regime"] == "DOWNTREND"
        assert summary["regime_shift_ticks"] == -3.8
        assert summary["regime_shift_basis"] == "avg"

    def test_range_reports_the_unsigned_max(self):
        """RANGE's own confidence formula consumes max_shift, so the chip does."""
        dyn = self._make_dynamics()
        self._inject_regime_frames(
            dyn,
            older_bid_skew=-50.0,
            older_ask_skew=50.0,
            recent_bid_skew=-48.2,
            recent_ask_skew=50.3,
        )
        dyn._detect_regime(_now(), "GC")

        # bid_shift 1.8, ask_shift 0.3 -> max 1.8, avg 1.05.
        summary = dyn.get_summary()
        assert summary["regime"] == "RANGE"
        assert summary["regime_shift_ticks"] == 1.8
        assert summary["regime_shift_basis"] == "max"

    def test_breakout_reports_the_unsigned_max(self):
        dyn = self._make_dynamics()
        self._inject_regime_frames(
            dyn,
            older_bid_skew=-5.0,
            older_ask_skew=2.0,
            recent_bid_skew=-5.0,
            recent_ask_skew=8.0,
        )
        dyn._detect_regime(_now(), "GC")

        # bid_shift 0.0, ask_shift 6.0 -> max 6.0, avg 3.0.
        summary = dyn.get_summary()
        assert summary["regime"] == "BREAKOUT_IMMINENT"
        assert summary["regime_shift_ticks"] == 6.0
        assert summary["regime_shift_basis"] == "max"

    def test_transitional_up_reports_the_signed_average(self):
        """TRANSITIONAL is the only other SIGNED label, and its whole content is
        which of its two arms fired. Reporting the unsigned max there turns a
        two-way label into a one-way magnitude on the chip and in the prompt.
        """
        dyn = self._make_dynamics()
        self._inject_regime_frames(
            dyn,
            older_bid_skew=-50.0,
            older_ask_skew=50.0,
            recent_bid_skew=-47.4,
            recent_ask_skew=50.6,
        )
        dyn._detect_regime(_now(), "GC")

        # bid_shift 2.6, ask_shift 0.6 -> max 2.6, avg 1.6.
        summary = dyn.get_summary()
        assert summary["regime"] == "TRANSITIONAL"
        assert summary["regime_shift_ticks"] == 1.6
        assert summary["regime_shift_basis"] == "avg"

    def test_transitional_down_keeps_the_negative_sign(self):
        dyn = self._make_dynamics()
        self._inject_regime_frames(
            dyn,
            older_bid_skew=-50.0,
            older_ask_skew=50.0,
            recent_bid_skew=-52.6,
            recent_ask_skew=49.4,
        )
        dyn._detect_regime(_now(), "GC")

        # bid_shift -2.6, ask_shift -0.6 -> max 2.6, avg -1.6.
        summary = dyn.get_summary()
        assert summary["regime"] == "TRANSITIONAL"
        assert summary["regime_shift_ticks"] == -1.6
        assert summary["regime_shift_basis"] == "avg"

    def test_opposed_shifts_fall_through_to_range_and_report_the_max(self):
        """The FINAL else, which test_range_reports_the_unsigned_max cannot
        reach: max_shift 1.8 there is below regime_range_max_shift, so that arm
        takes the FIRST RANGE branch and leaves this one unpinned.
        """
        dyn = self._make_dynamics()
        self._inject_regime_frames(
            dyn,
            older_bid_skew=-50.0,
            older_ask_skew=50.0,
            recent_bid_skew=-46.0,
            recent_ask_skew=47.0,
        )
        dyn._detect_regime(_now(), "GC")

        # bid_shift 4.0, ask_shift -3.0 -> max 4.0 (over range_max, under
        # breakout_shift), avg 0.5 (inside +/- trend_shift/2), so every earlier
        # branch declines it.
        summary = dyn.get_summary()
        assert summary["regime"] == "RANGE"
        assert summary["regime_shift_ticks"] == 4.0
        assert summary["regime_shift_basis"] == "max"

    def test_dwell_does_not_move_while_the_label_holds(self):
        """Asserting the dwell is merely SET passes under the mutant that writes
        it on every evaluation, which turns it into an age of last evaluation
        and reads as a five-second-old regime forever.
        """
        dyn = self._make_dynamics()
        self._uptrend(dyn, -46.9, 54.5)
        t0 = _now()
        dyn._detect_regime(t0, "GC")
        assert dyn.get_summary()["regime"] == "UPTREND"

        self._uptrend(dyn, -45.5, 56.5)
        dyn._last_frame_timestamp = t0 + timedelta(seconds=600)  # hygiene: arrange only
        dyn._detect_regime(t0 + timedelta(seconds=600), "GC")

        # bid_shift 4.5, ask_shift 6.5 -> avg 5.5, so the shift moved and the
        # dwell grew by the whole gap. Re-stamping on evaluation reads 0.0.
        summary = dyn.get_summary()
        assert summary["regime"] == "UPTREND"
        assert summary["regime_dwell_seconds"] == 600.0
        assert summary["regime_shift_ticks"] == 5.5

    def test_dwell_restarts_at_a_label_change(self):
        dyn = self._make_dynamics()
        self._uptrend(dyn, -46.9, 54.5)
        t0 = _now()
        dyn._detect_regime(t0, "GC")

        self._downtrend(dyn)
        t1 = t0 + timedelta(seconds=600)
        dyn._last_frame_timestamp = t1 + timedelta(seconds=30)  # hygiene: arrange only
        dyn._detect_regime(t1, "GC")

        # 30 and not 630: the dwell restarts at t1, so carrying the old instant
        # forward is the arm's mutant and it reads an order of magnitude out.
        summary = dyn.get_summary()
        assert summary["regime"] == "DOWNTREND"
        assert summary["regime_dwell_seconds"] == 30.0

    def test_a_frame_behind_the_transition_publishes_no_dwell(self):
        """Leg 2 V1: the negative was reachable and the chip was the only clamp.

        A looping replay restarts the recorded clock, and `on_frame` writes the
        frame stamp with no monotonic guard, so the transition instant can end
        up ahead of it. The producer, the specialist prompt and the wire all
        passed the raw negative through, and only the chip clamped it, to `0s`.

        None and not 0.0, because zero is a real dwell and reads brand new at
        the moment the label has in fact been held longest.
        """
        dyn = self._make_dynamics()
        self._uptrend(dyn, -46.9, 54.5)
        t0 = _now()
        dyn._last_frame_timestamp = t0 + timedelta(seconds=50)  # hygiene: arrange only
        dyn._detect_regime(t0, "GC")
        assert dyn.get_summary()["regime_dwell_seconds"] == 50.0, "nothing to invert"

        dyn._last_frame_timestamp = t0 - timedelta(seconds=35)  # hygiene: arrange only

        assert dyn.get_summary()["regime_dwell_seconds"] is None

    def test_a_transition_frame_publishes_a_zero_dwell_and_not_an_absent_one(self):
        """The boundary the arm above sits next to, and it falls the other way.

        A label change is detected on a frame, so the transition instant and
        the frame stamp are the same instant and the first published dwell is
        exactly 0.0. Tightening the sign guard to `> 0` would turn the ordinary
        first value of every new label into absent, which is the same collapse
        the chip's own zero arm was bought to prevent.
        """
        dyn = self._make_dynamics()
        self._uptrend(dyn, -46.9, 54.5)
        t0 = _now()
        dyn._last_frame_timestamp = t0  # hygiene: arrange only
        dyn._detect_regime(t0, "GC")

        assert dyn.get_summary()["regime_dwell_seconds"] == 0.0

    def test_shift_and_dwell_are_none_before_any_detection(self):
        """Absent must not read as zero: a 0.0-tick shift is a real reading.

        The second half is leg 2 V3. A dwell needs both operands, so asserting
        it is absent on a cold detector is satisfied by either one being
        absent, and seeding the transition instant at construction survived
        this arm once the assertion moved off the epoch. Supplying the frame
        stamp alone is what pins which operand is still missing.
        """
        dyn = self._make_dynamics()
        summary = dyn.get_summary()
        assert summary["regime_shift_ticks"] is None
        assert summary["regime_shift_basis"] is None
        assert summary["regime_dwell_seconds"] is None

        dyn._last_frame_timestamp = _now()  # hygiene: arrange only

        assert dyn.get_summary()["regime_dwell_seconds"] is None

    def test_shift_and_dwell_cleared_on_reset(self):
        """A session boundary must not leave a dwell pointing into the previous
        session, which is the worst available reading of that field.
        """
        dyn = self._make_dynamics()
        self._uptrend(dyn, -46.9, 54.5)
        t0 = _now()
        dyn._last_frame_timestamp = t0 + timedelta(seconds=45)  # hygiene: arrange only
        dyn._detect_regime(t0, "GC")
        assert dyn.get_summary()["regime_dwell_seconds"] == 45.0

        dyn.reset_session()
        summary = dyn.get_summary()
        assert summary["regime_shift_ticks"] is None
        assert summary["regime_shift_basis"] is None
        assert summary["regime_dwell_seconds"] is None

    def test_the_summary_does_not_carry_the_raw_transition_epoch(self):
        """D501 F2: the epoch outlived every reader except the model's prompt.

        The chip stopped reading it at D499 council F4 and no column is written
        from it, so what is left is a bare unitless float in the specialist
        block beside a server-wall-clock ``ts``. Subtracting those two is the
        feed-lag-inflated dwell D499 item 1 was raised on, and it is the same
        wrong subtraction the council rejected the ISO proposal for leaving
        available.
        """
        dyn = self._make_dynamics()
        self._uptrend(dyn, -46.9, 54.5)
        dyn._detect_regime(_now(), "GC")

        assert "regime_since" not in dyn.get_summary()

    def test_the_epoch_does_not_reach_the_specialist_block(self):
        """The seam it was reported against, which is the text the model reads.

        ``OWN_PAYLOAD_KEYS["liquidity"]`` renders the whole summary dict, so an
        empty or absent block would pass the absence assertion for the wrong
        reason. The dwell assertion is the control against that.
        """
        from booksmart.ai.specialists.runtime import SpecialistRuntime

        dyn = self._make_dynamics()
        t0 = _now()
        self._uptrend(dyn, -46.9, 54.5)
        dyn._last_frame_timestamp = t0 + timedelta(seconds=90)  # hygiene: arrange only
        dyn._detect_regime(t0, "GC")

        block = SpecialistRuntime._render_evolution_block(
            "liquidity", {"heatmap_dynamics": dyn.get_summary()}
        )

        assert "regime_dwell_seconds" in block
        assert "regime_since" not in block


class TestWindowFlushCensus:
    """#121: a flush that publishes nothing must still say why it published nothing.

    ES markers are near-dark and two hypotheses were already eliminated without
    isolating the cause. The flush loop `continue`s past every sub-threshold
    accumulator and records nothing, so "no data reached the book", "data reached
    it but every level sat under the threshold" and "markers fired but did not
    reach the surface" are indistinguishable from outside. This census
    distinguishes them. It is observability only -- no marker is emitted or
    suppressed differently because of it.

    ES runs marker_threshold 500 against GC's 10, which is the first thing the
    census should be able to confirm or kill.
    """

    @staticmethod
    def _accumulators() -> dict[float, _PriceAccumulator]:
        # gross = |120| + |-180| = 300, net = 120 - 180 = -60, max|.| = 180, all
        # three worked out by hand from these two literals rather than from the
        # implementation. The NEGATIVE value is the dominant one deliberately:
        # with a positive maximum, dropping the abs() from max_abs_impact still
        # returns the same answer and the mutation survives.
        return {
            3299.0: _PriceAccumulator(net_impact=120, order_count=3),
            3301.0: _PriceAccumulator(net_impact=-180, order_count=2),
        }

    def _flush(self, caplog, threshold: int):
        dyn = LiquidityMarker(_small_heatmap_config(marker_threshold=threshold), EventBus())
        dyn._last_mid_price = 3300.0
        dyn._accumulators = self._accumulators()
        with caplog.at_level(
            logging.INFO, logger="booksmart.indicators.liquidity.dynamics"
        ):
            dyn._flush_window({}, {}, _now(), [], "ESU6", 60.0)
        matching = [r for r in caplog.records if r.msg == "liquidity.window_flush"]
        assert matching, "no liquidity.window_flush record was emitted"
        return matching[-1]

    def test_flush_reports_the_census_when_nothing_clears_the_threshold(self, caplog):
        record = self._flush(caplog, threshold=500)

        assert record.accumulator_count == 2
        assert record.gross_impact == 300
        assert record.net_impact == -60
        assert record.markers_emitted == 0
        assert record.suppressed_by_threshold == 2
        assert record.marker_threshold == 500
        assert record.instrument == "ESU6"
        # 180 -- distinct from the gross 300 and from the net -60, and the only
        # one of the three that decides whether ANY marker fires, since firing
        # tests a SINGLE level. Without it the census can say a window was
        # suppressed but not by how far, which is why D149's re-calibration had
        # to be estimated from a cross-product ratio instead of measured.
        assert record.max_abs_impact == 180

    def test_census_splits_emitted_from_suppressed(self, caplog):
        """Same accumulators, lower threshold: the split must move, the totals must not."""
        # 150 sits between the two levels, so the 180 fires and the 120 does not.
        record = self._flush(caplog, threshold=150)

        assert record.markers_emitted == 1
        assert record.suppressed_by_threshold == 1
        assert record.accumulator_count == 2
        assert record.gross_impact == 300
        assert record.net_impact == -60
        # The window's maximum is the level that FIRED, so this is the case that
        # separates a max over every accumulator from a max over the suppressed
        # ones only. Restricted to the suppressed it would read 120, and the
        # census would understate exactly the windows that are working.
        assert record.max_abs_impact == 180

    def test_empty_window_is_still_reported(self, caplog):
        dyn = LiquidityMarker(_small_heatmap_config(marker_threshold=10), EventBus())
        dyn._last_mid_price = 3300.0
        with caplog.at_level(
            logging.INFO, logger="booksmart.indicators.liquidity.dynamics"
        ):
            dyn._flush_window({}, {}, _now(), [], "ESU6", 60.0)

        record = [r for r in caplog.records if r.msg == "liquidity.window_flush"][-1]
        assert record.accumulator_count == 0
        assert record.gross_impact == 0
        assert record.markers_emitted == 0
        # An empty window must report 0, not None and not a missing key: the
        # census is read by comparing windows, and a hole would be indistinguishable
        # from a window this instrumentation never covered.
        assert record.max_abs_impact == 0


# ── set_cluster_ticks vs a profile that owns its own grid ────────────────────


class TestClusterTicksDoesNotRebinAnOwnedProfile:
    """A bucket width typed into the Telegram key-levels thread reaches
    ``set_cluster_ticks`` at runtime, and today that re-bins the volume profile
    as a side effect: ``set_bin_size`` clears every bin, the session high and
    low, and the coverage window. The trader gets a blank profile mid-session
    with nothing on the chart saying why. Once the profile names its own tick
    count, the heatmap's clustering grid is no longer the profile's grid and
    must stop dragging it along.
    """

    @staticmethod
    def _trade(price: float, volume: int) -> TradeEvent:
        return TradeEvent(
            instrument="GCM5",
            exchange_timestamp=datetime(2026, 6, 3, tzinfo=timezone.utc),
            price=price,
            volume=volume,
            side=Side.BUY,
        )

    def _heatmap_with_profile(self, vp_config: VolumeProfileConfig):
        cfg = _small_heatmap_config(cluster_ticks=20, tick_size=0.10)
        profile = VolumeProfileTracker.from_heatmap_config(cfg, vp_config)
        profile.on_trade(self._trade(3300.0, 40))
        heatmap = LiquidityHeatmap(
            EventBus(), cfg, instrument="GCM6", volume_profile=profile,
        )
        return heatmap, profile

    def test_owned_grid_survives_a_runtime_bucket_change(self):
        heatmap, profile = self._heatmap_with_profile(
            VolumeProfileConfig(cluster_ticks=10)
        )

        assert heatmap.set_cluster_ticks(50) is True

        # The heatmap's own clustering DID move, which is what the trader asked
        # for; only the profile is spared.
        assert heatmap.config.cluster_ticks == 50
        # 10 * 0.10 = 1.0 still. The probe separates all THREE grids in play,
        # which most prices do not: rounding is nearest, so 3303.4 lands on
        # 3303.0 at 1.0, on 3304.0 at the heatmap's old 2.0, and on 3305.0 at
        # its new 5.0. A probe that only separated 1.0 from 5.0 would pass
        # against a profile that had quietly fallen back to the old grid.
        assert profile._round_to_bin(3303.4) == 3303.0
        # And the session's accumulated volume is still there. This is the half
        # the trader actually sees: a rebin clears every bin, so the grid check
        # alone would pass on a profile that had been wiped and re-derived.
        assert profile.get_state()["total_volume"] == 40

    def test_a_borrowed_grid_still_follows_the_heatmap(self):
        """The old behaviour survives unchanged underneath the guard.

        No shipped template borrows since D268, so this arm is the negative
        control for the one above rather than a live configuration. It has to
        ask for the borrow explicitly: a bare ``VolumeProfileConfig()`` now
        carries GC's own 10 and would quietly test the owned path twice.
        """
        heatmap, profile = self._heatmap_with_profile(
            VolumeProfileConfig(cluster_ticks=None)
        )

        assert heatmap.set_cluster_ticks(50) is True

        assert profile._round_to_bin(3303.4) == 3305.0
        # set_bin_size clears the session on purpose: the old bins are keyed to
        # a grid that no longer exists.
        assert profile.get_state()["total_volume"] == 0


class TestRegimeWindowIsMeasuredNotNominal:
    """C7/C8 (D490 §6.4): the window is nominal and the horizon is hardcoded.

    Both surfaces are asserted at their published seam, the event the bus carries
    and the dict `get_summary()` hands the liquidity specialist, and never at
    `_regime_frames`, so widening that tuple does not move them.

    The C8 council settled the two things §6.4 left open. The span is measured on
    the FEED clock, so one recording published at 1x and at 10x reads the same;
    and the cold state is `None`, because no measurement exists yet and the five
    sibling regime keys already say so.

    The arithmetic, from the source rather than assumed: 19 frames 5.0s apart
    span 90.0s, which is SESSION, against a cold `None` and a hardcoded
    STRUCTURAL. Three distinct answers, so every arm below discriminates.
    """

    def _drive_one_transition(self):
        cfg = _small_heatmap_config(
            trend_shift_lookback_frames=20,
            frame_interval_ms=100,
            regime_check_interval_seconds=90.0,
            # Pushed out of reach so no marker flush fires and the regime event
            # is the only thing on the bus.
            comparison_window_seconds=1e6,
            sub_comparison_seconds=1e6,
        )
        bus = EventBus()
        emitted: list[LiquidityRegimeEvent] = []
        bus.subscribe(LiquidityRegimeEvent, emitted.append)
        dyn = LiquidityMarker(cfg, bus)
        start = _now()

        mid = 3300.0
        older_bid, older_ask = 3295.0, 3305.0  # -50 / +50 ticks of skew
        recent_bid, recent_ask = 3295.5, 3305.5  # -45 / +55, so both shift +5
        frames, spacing_s = 20, 5.0

        # `_last_regime_check_mono` starts at 0.0, so a check interval equal to
        # the whole span fires the evaluation exactly once, holding 19 frames.
        with patch(
            "booksmart.indicators.liquidity.dynamics.time.monotonic",
            side_effect=[i * spacing_s for i in range(frames)],
        ):
            for i in range(frames):
                recent = i >= frames // 2
                dyn.on_frame(
                    {(recent_bid if recent else older_bid): 100},
                    {(recent_ask if recent else older_ask): 100},
                    mid,
                    start + timedelta(seconds=i * spacing_s),
                    [],
                    "GC",
                )
        return dyn, emitted

    async def test_published_window_is_the_measured_frame_span(self):
        dyn, emitted = self._drive_one_transition()
        await asyncio.sleep(0)

        assert emitted, "no regime transition was published"
        # The clock is driven frame by frame and production rounds to 2dp, so
        # there is no jitter to absorb and a loose band would let a systematic
        # half-second offset through (D490 C8 council, codex m1).
        assert emitted[-1].window_seconds == pytest.approx(90.0, abs=0.005, rel=0)

    async def test_summary_horizon_agrees_with_the_window_it_describes(self):
        dyn, emitted = self._drive_one_transition()
        await asyncio.sleep(0)

        assert emitted
        # Named neither SESSION nor STRUCTURAL on purpose: the claim is that the
        # two published surfaces agree about one window, which survives any later
        # move of classify_horizon's boundaries.
        assert (
            dyn.get_summary()["signal_horizon"]
            == classify_horizon(emitted[-1].window_seconds).value
        )

    async def test_summary_window_follows_the_latest_evaluation_not_the_transition(self):
        """The window describes the evaluation that ran, not the last label change.

        Found by mutation N16 rather than by the plan: writing the window inside
        the transition branch passes every other arm, and it is the same latch
        D490 removed from the confidence, one field over.

        A constant skew reads RANGE from the first evaluation on, so there is
        exactly one transition, at 10 frames and a 45.0s span. Feeding to 20
        frames grows the span to 95.0s with no further transition.
        """
        cfg = _small_heatmap_config(
            trend_shift_lookback_frames=40,
            frame_interval_ms=100,
            regime_check_interval_seconds=0.0,
            comparison_window_seconds=1e6,
            sub_comparison_seconds=1e6,
        )
        bus = EventBus()
        emitted: list[LiquidityRegimeEvent] = []
        bus.subscribe(LiquidityRegimeEvent, emitted.append)
        dyn = LiquidityMarker(cfg, bus)
        start = _now()
        frames, spacing_s = 20, 5.0

        with patch(
            "booksmart.indicators.liquidity.dynamics.time.monotonic",
            side_effect=[i * spacing_s for i in range(frames)],
        ):
            for i in range(frames):
                dyn.on_frame(
                    {3295.0: 100}, {3305.0: 100}, 3300.0,
                    start + timedelta(seconds=i * spacing_s), [], "GC",
                )
        await asyncio.sleep(0)

        at_transition = (cfg.trend_shift_lookback_frames // 4 - 1) * spacing_s
        at_last_eval = (frames - 1) * spacing_s
        # Without this the arm goes vacuous if the boundaries ever move, since
        # both spans would classify the same and the latch would be invisible.
        assert classify_horizon(at_transition) != classify_horizon(at_last_eval)
        assert len(emitted) == 1, "the skew is constant, so only one transition"
        assert dyn.get_summary()["signal_horizon"] == classify_horizon(at_last_eval).value

    def _drive_constant_skew(self, spacing_s, frames=20, mono_step_s=None, start=None):
        """Feed a flat book so RANGE fires once and every later frame re-evaluates.

        `regime_check_interval_seconds=0.0` makes the monotonic clock decide
        nothing, which is what lets an arm vary it and read the window.
        """
        cfg = _small_heatmap_config(
            trend_shift_lookback_frames=40,
            frame_interval_ms=100,
            regime_check_interval_seconds=0.0,
            comparison_window_seconds=1e6,
            sub_comparison_seconds=1e6,
        )
        bus = EventBus()
        emitted: list[LiquidityRegimeEvent] = []
        bus.subscribe(LiquidityRegimeEvent, emitted.append)
        dyn = LiquidityMarker(cfg, bus)
        start = start or _now()

        def _feed():
            for i in range(frames):
                dyn.on_frame(
                    {3295.0: 100}, {3305.0: 100}, 3300.0,
                    start + timedelta(seconds=i * spacing_s), [], "GC",
                )

        if mono_step_s is None:
            _feed()
        else:
            with patch(
                "booksmart.indicators.liquidity.dynamics.time.monotonic",
                side_effect=[i * mono_step_s for i in range(frames)],
            ):
                _feed()
        return cfg, dyn, emitted, start

    async def test_the_horizon_is_none_until_an_evaluation_has_run(self):
        """The C8 council's answer to §6.4, pinned at the seam the model reads.

        The nominal look-back is a config expression, not an observation: at
        `frame_interval_ms=250` it would have a zero-frame detector announcing
        the longest horizon the ladder has.
        """
        dyn = LiquidityMarker(_small_heatmap_config(), EventBus())

        summary = dyn.get_summary()

        assert summary["signal_horizon"] is None
        # The sibling keys are the argument: one confident label beside five
        # statements of ignorance is the only dishonest field in the dict.
        assert summary["regime"] == "UNKNOWN"
        assert summary["regime_dwell_seconds"] is None

        # Leg 2 V3: a cold detector is missing both dwell operands, so the
        # assertion above passes for two reasons. Supply the frame stamp to
        # leave the transition instant as the only one that can answer.
        dyn._last_frame_timestamp = datetime.now(timezone.utc)  # hygiene: arrange only

        assert dyn.get_summary()["regime_dwell_seconds"] is None

    async def test_a_session_reset_returns_the_horizon_to_its_cold_state(self):
        """Not an end-of-day concern: `reset_session` runs on gap and reconnect.

        `main.py`'s `reset_market_runtime_state` reaches it, and one soak window
        recorded 299 reconnects, so this is the dominant source of cold-state
        minutes rather than the daily close.
        """
        dyn, emitted = self._drive_one_transition()
        await asyncio.sleep(0)
        assert emitted
        assert dyn.get_summary()["signal_horizon"] is not None, "nothing to reset"

        dyn.reset_session()

        assert dyn.get_summary()["signal_horizon"] is None

    async def test_summary_carries_the_measured_window_beside_the_horizon(self):
        """A bucket cannot be un-bucketed: 61s and 1799s are both SESSION.

        The horizon is what the ladder acts on and it stays. The magnitude is
        what lets a reader say whether a SESSION read covers a minute or half an
        hour, and the event has carried it since D490 (D499 item 6a).

        The key is `regime_window_seconds` and not `window_seconds`, because the
        marker entries spread into this same dict already carry a
        `window_seconds` meaning the flush window, which runs at ~60s against
        this one's ~3,400-7,800s in production (D499 council, leg A F2).
        """
        dyn, emitted = self._drive_one_transition()
        await asyncio.sleep(0)

        assert emitted
        summary = dyn.get_summary()
        # Exact, not a band: production rounds the span to 2dp at source, so a
        # tolerance here could only hide a systematic offset.
        assert summary["regime_window_seconds"] == 90.0
        assert summary["regime_window_seconds"] == emitted[-1].window_seconds

    async def test_the_measured_window_is_none_until_an_evaluation_has_run(self):
        """Absent must not read as zero, which is a real span and reads TACTICAL."""
        cold = LiquidityMarker(_small_heatmap_config(), EventBus())
        assert cold.get_summary()["regime_window_seconds"] is None

        dyn, emitted = self._drive_one_transition()
        await asyncio.sleep(0)
        assert emitted
        assert dyn.get_summary()["regime_window_seconds"] is not None, "nothing to reset"

        dyn.reset_session()

        assert dyn.get_summary()["regime_window_seconds"] is None

    async def test_the_dwell_is_a_duration_on_the_feed_clock(self):
        """The model gets a duration because the two clocks it could subtract differ.

        `_regime_since` is the exchange clock, carried from `bbo.timestamp`
        through the one production `on_frame` call site. The only other instant
        in the specialist's block is `ctx["timestamp"]`, which is the server
        wall clock, so a model told to subtract them overstates every dwell by
        the feed lag, which this repo has recorded peaking at 1,440-2,791s
        (D499 council, leg A F1). Publishing the duration removes the
        subtraction rather than correcting it.

        The feed clock starts an hour behind the wall clock here, so any
        implementation reaching for `now()` reads about 3,650 rather than 50.
        """
        cfg, dyn, emitted, _ = self._drive_constant_skew(
            5.0, start=_now() - timedelta(hours=1)
        )
        await asyncio.sleep(0)

        assert len(emitted) == 1, "the skew is constant, so only one transition"
        # RANGE fires once the deque first holds a quarter of the look-back, at
        # frame 9; every later frame moves the last-frame stamp and not the
        # transition, which is the gap the dwell measures.
        first_labelled = cfg.trend_shift_lookback_frames // 4 - 1
        expected = (20 - 1 - first_labelled) * 5.0

        assert dyn.get_summary()["regime_dwell_seconds"] == expected

    async def test_the_dwell_is_none_before_any_detection_and_after_reset(self):
        """Absent must not read as zero, which is a real dwell and reads brand new.

        `reset_session` clears the transition stamp and deliberately leaves the
        last-frame stamp alone, so this also pins that a half-cleared pair
        publishes nothing rather than a dwell measured from the previous session.
        """
        cold = LiquidityMarker(_small_heatmap_config(), EventBus())
        assert cold.get_summary()["regime_dwell_seconds"] is None

        _, dyn, emitted, _ = self._drive_constant_skew(5.0)
        await asyncio.sleep(0)
        assert emitted
        assert dyn.get_summary()["regime_dwell_seconds"] is not None, "nothing to reset"

        dyn.reset_session()

        assert dyn.get_summary()["regime_dwell_seconds"] is None

    async def test_the_window_is_invariant_to_playback_speed(self):
        """One recording, two delivery schedules, one published window.

        `ReplayFeed` divides its inter-event sleep by `speed` and re-emits the
        recorded timestamps unchanged, so a host-clock span would divide by ten
        at 10x and a stall would stretch it with no market time passing.
        """
        frames, spacing_s = 20, 5.0
        span = (frames - 1) * spacing_s
        _, slow, slow_events, _ = self._drive_constant_skew(
            spacing_s, frames, mono_step_s=spacing_s
        )
        _, fast, fast_events, _ = self._drive_constant_skew(
            spacing_s, frames, mono_step_s=spacing_s / 10
        )
        await asyncio.sleep(0)

        assert classify_horizon(span) != classify_horizon(span / 10), "vacuous"
        assert slow.get_summary()["signal_horizon"] == fast.get_summary()["signal_horizon"]
        assert slow.get_summary()["signal_horizon"] == classify_horizon(span).value
        # The event fires at the transition rather than at the last evaluation,
        # so its span is shorter than the drive's. Asserting the two against
        # each other keeps the invariance claim off that arithmetic.
        assert slow_events[-1].window_seconds == fast_events[-1].window_seconds

    async def test_a_span_past_thirty_minutes_publishes_the_structural_horizon(self):
        """Named on both sides of 1800s, which is the only boundary that can lie.

        A quiet book stretches the span of a fixed-length deque, so this is the
        crossing production reaches without any market change (D490 C8 council,
        opus B1). The ladder is inclusive at 1800.

        The upper arm sits ON the boundary rather than near it. Mutation N25
        moved the ceiling to 1850 and a 1900s arm survived it, because both
        arms stayed on the sides they started on. 0.05 is five times the
        rounding `window_seconds` applies, so it is the smallest crossing the
        published number can represent without float noise deciding it.
        """
        frames = 21
        ceiling = 1800.0
        smallest_crossing = ceiling + 0.05
        _, below, _, _ = self._drive_constant_skew(ceiling / (frames - 1), frames)
        _, above, _, _ = self._drive_constant_skew(
            smallest_crossing / (frames - 1), frames
        )
        await asyncio.sleep(0)

        assert below.get_summary()["signal_horizon"] == SignalHorizon.SESSION.value
        assert above.get_summary()["signal_horizon"] == SignalHorizon.STRUCTURAL.value

    async def test_a_single_frame_publishes_no_window_at_a_short_look_back(self):
        """The floor of 2 on the early return, which no shipped config reaches.

        Every look-back in the tree is 20 or more, so the quarter-rule already
        sits above 2 and mutation N23 deleted the floor with the whole suite
        green. The defect it guards is one config line away: at a look-back of
        4 the quarter-rule admits a single frame, whose span against itself is
        0.0, and the detector would announce TACTICAL off one book snapshot.
        """
        cfg = _small_heatmap_config(
            trend_shift_lookback_frames=4,
            frame_interval_ms=100,
            regime_check_interval_seconds=0.0,
            comparison_window_seconds=1e6,
            sub_comparison_seconds=1e6,
        )
        dyn = LiquidityMarker(cfg, EventBus())
        start = _now()

        dyn.on_frame({3295.0: 100}, {3305.0: 100}, 3300.0, start, [], "GC")
        assert dyn.get_summary()["signal_horizon"] is None

        dyn.on_frame(
            {3295.0: 100}, {3305.0: 100}, 3300.0,
            start + timedelta(seconds=90.0), [], "GC",
        )
        await asyncio.sleep(0)

        assert dyn.get_summary()["signal_horizon"] == SignalHorizon.SESSION.value

    async def test_a_backwards_feed_clock_clears_the_window_rather_than_straddling_it(self):
        """`ReplayFeed(loop=True)` restarts the recorded clock from the top.

        Without the guard the deque holds both passes and reports their whole
        separation as one observation window, which is a negative number here.
        """
        frames, spacing_s = 20, 5.0
        span = (frames - 1) * spacing_s
        cfg, dyn, emitted, start = self._drive_constant_skew(spacing_s, frames)
        second_start = start - timedelta(days=1)
        straddled = (second_start + timedelta(seconds=span) - start).total_seconds()
        assert classify_horizon(straddled) != classify_horizon(span), "vacuous"

        for i in range(frames):
            dyn.on_frame(
                {3295.0: 100}, {3305.0: 100}, 3300.0,
                second_start + timedelta(seconds=i * spacing_s), [], "GC",
            )
        await asyncio.sleep(0)

        assert dyn.get_summary()["signal_horizon"] == classify_horizon(span).value
