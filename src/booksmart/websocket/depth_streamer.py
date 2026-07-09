"""Periodic depth snapshot producer for WebSocket streaming.

Samples the OrderBook at a configurable interval and formats snapshots
as compact DEPTH_SNAPSHOT wire frames for broadcast to connected clients.
"""

from __future__ import annotations

import time
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from booksmart.feeds.rithmic.order_book import OrderBook


class DepthStreamer:
    """Samples an OrderBook at a fixed rate and produces DEPTH_SNAPSHOT dicts.

    The snapshot is rate-limited: ``get_snapshot()`` returns ``None`` if the
    minimum interval has not elapsed since the last snapshot was emitted.

    Args:
        order_book: The shared OrderBook instance maintained by the feed.
        interval_ms: Minimum milliseconds between snapshots (default 250 → 4 FPS).
        n_levels: Number of price levels per side to include (default 20).
    """

    def __init__(
        self,
        order_book: "OrderBook",
        interval_ms: int = 250,
        n_levels: int = 20,
    ) -> None:
        self._order_book = order_book
        self._interval_s: float = interval_ms / 1000.0
        self._n_levels = n_levels
        self._last_snapshot_ts: float = 0.0

    def get_snapshot(self) -> dict | None:
        """Return a DEPTH_SNAPSHOT dict if the interval has elapsed, else None.

        Wire format::

            {
                "eventType": "DEPTH_SNAPSHOT",
                "t": <unix-seconds: float, sub-second precision>,
                "mid": <float | null>,
                "levels": [
                    {"p": <price: float>, "bs": <bid_size: int>, "as": <ask_size: int>},
                    ...
                ]
            }

        Only price levels with ``bs > 0`` or ``as > 0`` are included.
        Returns None if the rate-limit interval has not elapsed.
        """
        now = time.monotonic()
        if now - self._last_snapshot_ts < self._interval_s:
            return None

        self._last_snapshot_ts = now
        return self._build_snapshot()

    def _build_snapshot(self) -> dict:
        """Build and return the snapshot dict unconditionally."""
        depth = self._order_book.get_depth(self._n_levels)
        bids = depth.get("bids", [])
        asks = depth.get("asks", [])

        # Compute midpoint from BBO if available, else from best bid/ask
        bbo = self._order_book.get_bbo()
        if bbo and bbo.bid > 0 and bbo.ask > 0:
            mid: float | None = (bbo.bid + bbo.ask) / 2.0
        elif bids and asks:
            mid = (bids[0].price + asks[0].price) / 2.0
        elif bids:
            mid = bids[0].price
        elif asks:
            mid = asks[0].price
        else:
            mid = None

        # Merge bid and ask levels into a unified price map
        price_map: dict[float, dict] = {}
        for lv in bids:
            price_map.setdefault(lv.price, {"p": lv.price, "bs": 0, "as": 0})
            price_map[lv.price]["bs"] += lv.total_size
        for lv in asks:
            price_map.setdefault(lv.price, {"p": lv.price, "bs": 0, "as": 0})
            price_map[lv.price]["as"] += lv.total_size

        # Filter out truly empty levels and sort by price ascending
        levels = sorted(
            [entry for entry in price_map.values() if entry["bs"] > 0 or entry["as"] > 0],
            key=lambda x: x["p"],
        )

        return {
            "eventType": "DEPTH_SNAPSHOT",
            "t": time.time(),
            "mid": mid,
            "levels": levels,
        }
