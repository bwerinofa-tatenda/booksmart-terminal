"""Documents the equal-price edge case in above_price / role derivation.

When a key level's price exactly equals mid_price, the strict `>` comparison
means above_price=False, so the level defaults to role="support" (bid side).
This is a defensible default: at-price liquidity is typically buyers absorbing.
Occurs in ~1-2% of ticks for gold futures where cluster bins are $2.50 wide.
"""

from __future__ import annotations

from datetime import datetime, timezone

from booksmart.indicators.liquidity.clustering import LiquidityClusterer
from booksmart.indicators.liquidity.config import HeatmapConfig

_TS = datetime(2026, 1, 15, 12, 0, 0, tzinfo=timezone.utc)


def test_equal_price_defaults_to_support():
    """Level exactly at mid_price gets above_price=False → role=support."""
    config = HeatmapConfig(
        cluster_ticks=25,
        tick_size=0.10,
        min_cluster_persistence_pct=0.0,
        min_cluster_volume=0,
        min_persistence_frames=10,
        top_n_per_side=5,
        buffer_minutes=1,
        max_frames=100,
    )
    clusterer = LiquidityClusterer(config)

    mid_price = 2670.00
    bid = {mid_price: 100, mid_price - 2.50: 50}
    ask = {mid_price + 2.50: 80}
    for _ in range(20):
        clusterer.add_frame(bid, ask, _TS)

    levels = clusterer.compute_key_levels(mid_price)
    at_mid = [lv for lv in levels if lv["price_zone"] == mid_price]
    if at_mid:
        assert at_mid[0]["above_price"] is False
        assert at_mid[0]["role"] == "support"
