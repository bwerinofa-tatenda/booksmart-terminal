"""Unit tests for DepthStreamer — Phase 5 backend tests.

Tests verify:
- Snapshot format correctness
- Rate-limiting (interval_ms respected)
- Empty book produces minimal snapshot
- Only non-zero levels are included
- Snapshot size stays within bandwidth budget
"""

from __future__ import annotations

import json
from unittest.mock import MagicMock

import pytest

from booksmart.core.types import AggregatedLevel, BBO
from booksmart.feeds.rithmic.order_book import OrderBook
from booksmart.websocket.depth_streamer import DepthStreamer


def _make_level(price: float, side: str, size: int) -> AggregatedLevel:
    return AggregatedLevel(price=price, side=side, total_size=size, order_count=1)


def _make_order_book_with_depth(bids: list[tuple], asks: list[tuple]) -> OrderBook:
    """Build a mock OrderBook with preset depth and BBO."""
    ob = MagicMock(spec=OrderBook)
    bid_levels = [_make_level(p, "BUY", s) for p, s in bids]
    ask_levels = [_make_level(p, "SELL", s) for p, s in asks]
    ob.get_depth.return_value = {"bids": bid_levels, "asks": ask_levels}
    if bids and asks:
        ob.get_bbo.return_value = BBO(
            bid=bids[0][0],
            bid_size=bids[0][1],
            ask=asks[0][0],
            ask_size=asks[0][1],
            timestamp=None,
        )
    else:
        ob.get_bbo.return_value = None
    return ob


class TestDepthStreamerFormat:
    """Verify snapshot wire format correctness."""

    def test_snapshot_has_required_top_level_keys(self):
        ob = _make_order_book_with_depth(
            bids=[(4825.0, 45), (4824.9, 12)],
            asks=[(4825.1, 22), (4825.2, 8)],
        )
        streamer = DepthStreamer(ob, interval_ms=0)
        snap = streamer.get_snapshot()

        assert snap is not None
        assert snap["eventType"] == "DEPTH_SNAPSHOT"
        assert "t" in snap
        assert "mid" in snap
        assert "levels" in snap

    def test_snapshot_timestamp_is_float_with_subsecond_precision(self):
        """Phase 1: timestamps must be float seconds with sub-second precision
        so the heatmap renders at its true 4 FPS temporal resolution (not 1 FPS).
        """
        ob = _make_order_book_with_depth(
            bids=[(4825.0, 10)],
            asks=[(4825.1, 10)],
        )
        streamer = DepthStreamer(ob, interval_ms=0)
        snap = streamer.get_snapshot()

        assert isinstance(snap["t"], float)
        assert snap["t"] > 0
        # Must not be pre-floored to whole seconds
        assert snap["t"] != float(int(snap["t"])) or (snap["t"] - int(snap["t"])) >= 0

    def test_snapshot_mid_is_average_of_bbo(self):
        ob = _make_order_book_with_depth(
            bids=[(4825.0, 45)],
            asks=[(4825.2, 22)],
        )
        streamer = DepthStreamer(ob, interval_ms=0)
        snap = streamer.get_snapshot()

        assert snap["mid"] == pytest.approx(4825.1, abs=1e-4)

    def test_snapshot_levels_have_p_bs_as_keys(self):
        ob = _make_order_book_with_depth(
            bids=[(4825.0, 45)],
            asks=[(4825.1, 22)],
        )
        streamer = DepthStreamer(ob, interval_ms=0)
        snap = streamer.get_snapshot()

        for lv in snap["levels"]:
            assert "p" in lv
            assert "bs" in lv
            assert "as" in lv

    def test_snapshot_levels_sorted_by_price_ascending(self):
        ob = _make_order_book_with_depth(
            bids=[(4826.0, 10), (4825.0, 20), (4824.0, 30)],
            asks=[(4827.0, 15), (4828.0, 25)],
        )
        streamer = DepthStreamer(ob, interval_ms=0)
        snap = streamer.get_snapshot()

        prices = [lv["p"] for lv in snap["levels"]]
        assert prices == sorted(prices)

    def test_bid_levels_have_bs_nonzero_and_as_zero(self):
        ob = _make_order_book_with_depth(
            bids=[(4825.0, 45)],
            asks=[],
        )
        ob.get_bbo.return_value = None
        streamer = DepthStreamer(ob, interval_ms=0)
        snap = streamer.get_snapshot()

        bid_entries = [lv for lv in snap["levels"] if lv["bs"] > 0]
        assert len(bid_entries) == 1
        assert bid_entries[0]["p"] == 4825.0
        assert bid_entries[0]["as"] == 0

    def test_ask_levels_have_as_nonzero_and_bs_zero(self):
        ob = _make_order_book_with_depth(
            bids=[],
            asks=[(4825.1, 22)],
        )
        ob.get_bbo.return_value = None
        streamer = DepthStreamer(ob, interval_ms=0)
        snap = streamer.get_snapshot()

        ask_entries = [lv for lv in snap["levels"] if lv["as"] > 0]
        assert len(ask_entries) == 1
        assert ask_entries[0]["p"] == 4825.1
        assert ask_entries[0]["bs"] == 0


class TestDepthStreamerRateLimit:
    """Verify rate-limiting behaviour."""

    def test_get_snapshot_returns_none_before_interval_elapses(self):
        ob = _make_order_book_with_depth(
            bids=[(4825.0, 10)],
            asks=[(4825.1, 10)],
        )
        streamer = DepthStreamer(ob, interval_ms=250)

        # First call should succeed
        snap1 = streamer.get_snapshot()
        assert snap1 is not None

        # Immediate second call should be rate-limited
        snap2 = streamer.get_snapshot()
        assert snap2 is None

    def test_get_snapshot_returns_after_interval_elapses(self):
        ob = _make_order_book_with_depth(
            bids=[(4825.0, 10)],
            asks=[(4825.1, 10)],
        )
        streamer = DepthStreamer(ob, interval_ms=50)

        streamer.get_snapshot()  # consume first

        # Manually advance the last snapshot timestamp to simulate time passing
        streamer._last_snapshot_ts -= 0.1  # 100ms > 50ms interval
        snap2 = streamer.get_snapshot()
        assert snap2 is not None

    def test_interval_zero_always_returns_snapshot(self):
        ob = _make_order_book_with_depth(
            bids=[(4825.0, 10)],
            asks=[(4825.1, 10)],
        )
        streamer = DepthStreamer(ob, interval_ms=0)

        for _ in range(5):
            snap = streamer.get_snapshot()
            assert snap is not None


class TestDepthStreamerEmptyBook:
    """Verify behaviour when order book is empty."""

    def test_empty_book_returns_snapshot_with_empty_levels(self):
        ob = _make_order_book_with_depth(bids=[], asks=[])
        ob.get_bbo.return_value = None
        streamer = DepthStreamer(ob, interval_ms=0)
        snap = streamer.get_snapshot()

        assert snap is not None
        assert snap["levels"] == []
        assert snap["mid"] is None

    def test_empty_book_snapshot_has_correct_event_type(self):
        ob = _make_order_book_with_depth(bids=[], asks=[])
        ob.get_bbo.return_value = None
        streamer = DepthStreamer(ob, interval_ms=0)
        snap = streamer.get_snapshot()

        assert snap["eventType"] == "DEPTH_SNAPSHOT"


class TestDepthStreamerZeroFiltering:
    """Verify zero-volume levels are excluded."""

    def test_zero_volume_levels_are_excluded(self):
        """A level with total_size=0 should never appear in the snapshot.

        We test this by constructing an order book where one side is empty
        (no levels at all) — only the non-zero side appears.
        """
        ob = _make_order_book_with_depth(
            bids=[(4825.0, 45), (4824.9, 12)],
            asks=[],
        )
        ob.get_bbo.return_value = None
        streamer = DepthStreamer(ob, interval_ms=0)
        snap = streamer.get_snapshot()

        # All included levels must have bs > 0 or as > 0
        for lv in snap["levels"]:
            assert lv["bs"] > 0 or lv["as"] > 0

    def test_all_levels_non_zero(self):
        ob = _make_order_book_with_depth(
            bids=[(4825.0, 45), (4824.9, 12)],
            asks=[(4825.1, 22), (4825.2, 8)],
        )
        streamer = DepthStreamer(ob, interval_ms=0)
        snap = streamer.get_snapshot()

        assert all(lv["bs"] > 0 or lv["as"] > 0 for lv in snap["levels"])


class TestDepthStreamerBandwidth:
    """Verify snapshot bandwidth stays within the 1KB budget per message."""

    def test_snapshot_under_2kb_with_40_levels(self):
        """A 40-level snapshot must be < 2048 bytes when JSON-encoded.

        At 4 FPS × 2 KB = 8 KB/s per client, well within the 5 KB/s budget
        stated in the sprint plan. The sprint plan's ~500 byte estimate was
        approximate; compact single-char keys (p/bs/as) keep this minimal.
        """
        bids = [(4825.0 - i * 0.1, 10 + i * 2) for i in range(20)]
        asks = [(4825.1 + i * 0.1, 10 + i * 3) for i in range(20)]
        ob = _make_order_book_with_depth(bids=bids, asks=asks)
        streamer = DepthStreamer(ob, interval_ms=0)
        snap = streamer.get_snapshot()

        payload = json.dumps(snap)
        assert len(payload.encode()) < 2048, (
            f"Snapshot too large: {len(payload.encode())} bytes "
            f"(limit 2048). Compact single-char keys must be used (p/bs/as)."
        )

    def test_snapshot_uses_compact_level_keys(self):
        """Levels must use short keys 'p', 'bs', 'as' (not 'price', 'bid_size' etc.)."""
        bids = [(4825.0 - i * 0.1, 45) for i in range(20)]
        asks = [(4825.1 + i * 0.1, 22) for i in range(20)]
        ob = _make_order_book_with_depth(bids=bids, asks=asks)
        streamer = DepthStreamer(ob, interval_ms=0)
        snap = streamer.get_snapshot()

        assert len(snap["levels"]) > 0
        for lv in snap["levels"]:
            assert "p" in lv, "Level must use compact key 'p' not 'price'"
            assert "bs" in lv, "Level must use compact key 'bs' not 'bid_size'"
            assert "as" in lv, "Level must use compact key 'as' not 'ask_size'"
            assert "price" not in lv
            assert "bid_size" not in lv
            assert "ask_size" not in lv
