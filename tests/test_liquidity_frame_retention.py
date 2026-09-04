"""What the LiquidityHeatmap ring buffer is allowed to retain.

The buffer holds one hour of book at 10 frames per second. Retaining the raw
level maps on every frame is what put three product processes at 11,610 MB
against a 10,954 MB WSL VM; the diagnosis is in
docs/wedge-root-cause-corrected-2026-08-20.md. These tests pin the retention
contract that replaces it:

  - a retained frame carries the clusterer's BINS, never the raw level maps
  - order counts exist for the newest capture only, on the heatmap itself
  - a bucket-width change clears the window instead of replaying it, because
    bins on the old grid cannot be subtracted from a clusterer on the new one
  - eviction from stored bins leaves exactly the state of the surviving window
"""

from __future__ import annotations

from datetime import datetime, timezone
from unittest.mock import MagicMock

from booksmart.core.event_bus import EventBus
from booksmart.core.types import BBO, AggregatedLevel
from booksmart.indicators.liquidity.clustering import LiquidityClusterer
from booksmart.indicators.liquidity.config import HeatmapConfig
from booksmart.indicators.liquidity.heatmap import LiquidityHeatmap

_TS = datetime(2026, 1, 15, 12, 0, 0, tzinfo=timezone.utc)


def _cfg(**overrides) -> HeatmapConfig:
    # cluster_ticks 10 at tick_size 0.10 gives a 1.00 bin, wide enough that
    # several distinct prices collapse into one bin and the difference between
    # retaining levels and retaining bins is visible.
    defaults = {
        "tick_size": 0.10,
        "cluster_ticks": 10,
        "min_cluster_persistence_pct": 0.10,
        "min_cluster_volume": 1,
        "min_persistence_frames": 3,
        "frame_interval_ms": 1,
        "distance_clip_dollars": 0.0,
        "membership_smooth_frames": 1,
        "max_frames": 8,
    }
    defaults.update(overrides)
    return HeatmapConfig(**defaults)


def _heatmap(**overrides) -> LiquidityHeatmap:
    return LiquidityHeatmap(EventBus(), _cfg(**overrides), instrument="GCM6")


def _book(bids: dict[float, int], asks: dict[float, int], mid: float):
    book = MagicMock()
    book.get_bbo.return_value = BBO(
        bid=mid - 0.05, bid_size=1, ask=mid + 0.05, ask_size=1, timestamp=_TS,
    )
    book.get_depth.return_value = {
        "bids": [
            AggregatedLevel(price=p, side="BUY", total_size=s, order_count=1)
            for p, s in bids.items()
        ],
        "asks": [
            AggregatedLevel(price=p, side="SELL", total_size=s, order_count=1)
            for p, s in asks.items()
        ],
    }
    book.get_resting_levels.return_value = (
        [(p, "BUY", s, 5.0) for p, s in bids.items()]
        + [(p, "SELL", s, 5.0) for p, s in asks.items()]
    )
    return book


def _push(hm: LiquidityHeatmap, bids: dict, asks: dict, mid: float = 4500.0) -> None:
    """Drive one capture, bypassing the frame-interval rate limiter."""
    hm._last_capture_mono = 0.0
    hm.on_book_update(_book(bids, asks, mid), _TS)


def _windowed_state(clusterer: LiquidityClusterer) -> dict:
    """The part of BinStats that eviction is responsible for.

    bid_max/ask_max are deliberately excluded: remove_frame decrements counts
    and sums but never the running peak, so a peak set by an evicted frame
    survives it by design. Comparing it would test the wrong thing.
    """
    return {
        price: (stats.bid_count, stats.bid_sum, stats.ask_count, stats.ask_sum)
        for price, stats in clusterer._bins.items()
    }


class TestRetention:
    def test_retained_frame_holds_bins_not_raw_levels(self):
        hm = _heatmap(max_frames=4)
        # Twelve prices 0.10 apart span 1.10, which is two bins at a 1.00 width.
        bids = {round(4490.0 + i * 0.1, 2): 10 for i in range(12)}
        _push(hm, bids, {4510.0: 20})

        frame = hm._frames[-1]
        assert not hasattr(frame, "bid_levels")
        assert not hasattr(frame, "ask_levels")
        assert len(frame.bid_bins) < len(bids)
        assert sum(frame.bid_bins.values()) == sum(bids.values())

    def test_order_counts_live_on_the_latest_book_only(self):
        hm = _heatmap()
        _push(hm, {4490.0: 30}, {4510.0: 40})

        frame = hm._frames[-1]
        assert not hasattr(frame, "bid_order_counts")
        assert not hasattr(frame, "ask_order_counts")
        assert hm._latest_book.bid_order_counts == {4490.0: 1}
        assert hm._latest_book.ask_order_counts == {4510.0: 1}
        assert hm._latest_book.bid_levels == {4490.0: 30}

    def test_latest_book_tracks_the_newest_capture(self):
        hm = _heatmap()
        _push(hm, {4490.0: 30}, {4510.0: 40})
        _push(hm, {4491.0: 55}, {4511.0: 65})

        assert hm._latest_book.bid_levels == {4491.0: 55}
        assert hm._latest_book.ask_levels == {4511.0: 65}

    def test_reset_drops_the_latest_book(self):
        hm = _heatmap()
        _push(hm, {4490.0: 30}, {4510.0: 40})
        hm.reset()

        assert hm._latest_book is None
        assert len(hm._frames) == 0


class TestBinPassthrough:
    def test_add_frame_returns_the_bins_it_applied(self):
        clusterer = LiquidityClusterer(_cfg())
        bids = {4490.0: 10, 4490.5: 20, 4492.0: 5}
        asks = {4510.0: 7}

        bid_bins, ask_bins = clusterer.add_frame(bids, asks, _TS)

        assert bid_bins == clusterer._aggregate_to_bins(bids)
        assert ask_bins == clusterer._aggregate_to_bins(asks)

    def test_eviction_leaves_the_state_of_the_surviving_window(self):
        """Bin-eviction must be indistinguishable from never having seen the
        evicted frames. This is the property that makes retaining bins instead
        of raw levels safe, and the one a wrong-grid subtraction would break."""
        hm = _heatmap(max_frames=4)
        frames = [
            ({round(4490.0 + i * 0.1, 2): 10 + i}, {4510.0: 20 + i})
            for i in range(7)
        ]
        for bids, asks in frames:
            _push(hm, bids, asks)

        reference = LiquidityClusterer(_cfg(max_frames=4))
        for bids, asks in frames[-4:]:
            reference.add_frame(bids, asks, _TS)

        assert hm._clusterer._total_frames == reference._total_frames == 4
        assert _windowed_state(hm._clusterer) == _windowed_state(reference)


class TestWidthChange:
    def test_width_change_clears_the_window(self):
        """Retained bins are on the old grid. Replaying them into a clusterer
        built at the new width would subtract old-grid prices from new-grid
        bins wherever the two coincide, silently and with no exception."""
        hm = _heatmap(max_frames=50)
        for _ in range(6):
            _push(hm, {4490.0: 10}, {4510.0: 20})

        assert len(hm._frames) == 6
        assert hm._clusterer._total_frames == 6

        assert hm.set_cluster_ticks(20) is True

        assert len(hm._frames) == 0
        assert hm._latest_book is None
        assert hm._clusterer._total_frames == 0
        assert hm._clusterer._bins == {}

    def test_window_rebuilds_from_live_capture_after_a_width_change(self):
        hm = _heatmap(max_frames=50)
        for _ in range(6):
            _push(hm, {4490.0: 10}, {4510.0: 20})
        hm.set_cluster_ticks(20)

        for _ in range(3):
            _push(hm, {4490.0: 10}, {4510.0: 20})

        assert len(hm._frames) == 3
        assert hm._clusterer._total_frames == 3


class TestAbsorptionUnchanged:
    async def test_absorption_reads_order_counts_from_the_latest_book(self):
        """The one reader of order counts. Its output must not move: the counts
        are synthetic (one per populated level), so order_count_at_level is the
        number of populated levels inside the bin."""
        hm = _heatmap(max_frames=100)
        for _ in range(10):
            _push(hm, {4490.0: 60, 4490.1: 40}, {4510.0: 30})

        rows = await hm.get_absorption_at_levels(
            "GCM6",
            [
                {
                    # Aggressive selling, so the defender is the resting bid
                    # side, which is where this test's key level sits.
                    "price_level": 4490.0,
                    "volume": 100,
                    "side": "SELL",
                    "timestamp": _TS.isoformat(),
                    "outcome": "HELD",
                }
            ],
        )

        assert rows, "expected the absorption event to match a key level"
        assert rows[0]["current_volume_at_level"] == 100
        assert rows[0]["order_count_at_level"] == 2
        assert rows[0]["volume_per_order"] == 50.0
        assert rows[0]["defender_type"] == "institutional"
