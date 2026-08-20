"""Tests for indicator reset() methods used on contract roll.

Verifies that the three Camp A indicators (label-keyed state buffers)
correctly clear internal state and update the instrument label so the
new contract starts fresh after a roll event.
"""

from __future__ import annotations

from datetime import datetime, timezone

from booksmart.core.event_bus import EventBus
from booksmart.indicators.delta.tracker import DeltaTracker
from booksmart.indicators.liquidity.config import HeatmapConfig
from booksmart.indicators.liquidity.heatmap import LiquidityHeatmap

# ── LiquidityHeatmap ───────────────────────────────────────────────────────────


def test_heatmap_reset_clears_frames_and_relabels():
    bus = EventBus()
    heatmap = LiquidityHeatmap(bus, HeatmapConfig(), instrument="GCM6")

    # Seed state.
    from booksmart.indicators.liquidity.heatmap import BookSnapshot, DepthFrame

    heatmap._frames.append(
        DepthFrame(
            timestamp=datetime.now(timezone.utc),
            bid_bins={3050.0: 10},
            ask_bins={3050.5: 8},
            mid_price=3050.25,
            spread=0.5,
        )
    )
    heatmap._latest_book = BookSnapshot(
        bid_levels={3050.0: 10},
        ask_levels={3050.5: 8},
        bid_order_counts={3050.0: 1},
        ask_order_counts={3050.5: 1},
    )
    heatmap._known_key_level_prices.add(3050.0)
    heatmap._known_resting_prices.add(3050.0)
    heatmap._order_book = object()
    heatmap._last_mid_price = 3050.0
    original_clusterer = heatmap._clusterer

    heatmap.reset("GCQ6")

    assert heatmap.instrument == "GCQ6"
    assert len(heatmap._frames) == 0
    assert heatmap._latest_book is None
    assert heatmap._known_key_level_prices == set()
    assert heatmap._known_resting_prices == set()
    assert heatmap._order_book is None
    assert heatmap._last_mid_price is None
    # New clusterer instance — old one's accumulated state is dropped.
    assert heatmap._clusterer is not original_clusterer


# ── DeltaTracker ───────────────────────────────────────────────────────────────


def test_delta_reset_clears_buckets_and_session_cvd():
    bus = EventBus()
    tracker = DeltaTracker(bus)

    # Seed state.
    tracker._instrument = "GCM6"
    tracker._session_cvd = 500
    tracker._session_buy_volume = 1000
    tracker._session_sell_volume = 500
    tracker._last_price = 3050.0
    # Push something into one of the timeframe deques.
    state_5m = tracker._states["5m"]
    state_5m.buckets.append("dummy_bucket")  # type: ignore[arg-type]

    tracker.reset("GCQ6")

    assert tracker._instrument == "GCQ6"
    assert tracker._session_cvd == 0
    assert tracker._session_buy_volume == 0
    assert tracker._session_sell_volume == 0
    assert tracker._last_price is None
    for state in tracker._states.values():
        assert len(state.buckets) == 0


def test_delta_reset_to_none_instrument():
    bus = EventBus()
    tracker = DeltaTracker(bus)
    tracker._instrument = "GCM6"

    tracker.reset()  # no instrument argument → label cleared

    assert tracker._instrument is None
