"""Integration tests for DepthStreamer with a real OrderBook.

Exercises the full pipeline:
    OrderBookEvent (MBO) → OrderBook.process_mbo_event() → DepthStreamer.get_snapshot()

Unlike test_depth_streamer.py (which mocks the OrderBook), these tests verify
that the two classes work correctly together end-to-end.
"""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from booksmart.core.types import BBO, OrderBookEvent
from booksmart.feeds.rithmic.order_book import OrderBook
from booksmart.websocket.depth_streamer import DepthStreamer

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_NOW = datetime(2026, 4, 16, 10, 0, 0, tzinfo=timezone.utc)
_INSTRUMENT = "GCM6"


def _add(book: OrderBook, order_id: str, price: float, size: int, side: str) -> None:
    """Feed a single ADD MBO event into the order book."""
    book.process_mbo_event(
        OrderBookEvent(
            instrument=_INSTRUMENT,
            timestamp=_NOW,
            order_id=order_id,
            action="ADD",
            side=side,
            price=price,
            size=size,
        )
    )


def _modify(book: OrderBook, order_id: str, price: float, size: int, side: str) -> None:
    """Feed a MODIFY event — order_id must already exist in the book."""
    book.process_mbo_event(
        OrderBookEvent(
            instrument=_INSTRUMENT,
            timestamp=_NOW,
            order_id=order_id,
            action="MODIFY",
            side=side,
            price=price,
            size=size,
        )
    )


def _delete(book: OrderBook, order_id: str, price: float, size: int, side: str) -> None:
    """Feed a DELETE event — removes the order from the book."""
    book.process_mbo_event(
        OrderBookEvent(
            instrument=_INSTRUMENT,
            timestamp=_NOW,
            order_id=order_id,
            action="DELETE",
            side=side,
            price=price,
            size=size,
        )
    )


def _make_streamer(book: OrderBook) -> DepthStreamer:
    """Return a rate-limit-disabled streamer wrapping the given book."""
    return DepthStreamer(book, interval_ms=0)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestDepthStreamerIntegration:
    """Integration tests: real OrderBook + real DepthStreamer, no mocks."""

    def test_mbo_adds_produce_correct_snapshot(self) -> None:
        """3 bid ADDs and 3 ask ADDs should produce 6 levels with correct prices/sizes."""
        book = OrderBook()
        _add(book, "b1", 4825.0, 45,  "BUY")
        _add(book, "b2", 4824.9, 12,  "BUY")
        _add(book, "b3", 4824.8, 30,  "BUY")
        _add(book, "a1", 4825.1, 22,  "SELL")
        _add(book, "a2", 4825.2, 8,   "SELL")
        _add(book, "a3", 4825.3, 17,  "SELL")

        snap = _make_streamer(book).get_snapshot()

        assert snap is not None
        levels = snap["levels"]
        assert len(levels) == 6

        # Verify bid levels (bs > 0, as == 0)
        bid_levels = [lv for lv in levels if lv["bs"] > 0]
        bid_by_price = {lv["p"]: lv["bs"] for lv in bid_levels}
        assert bid_by_price[4825.0] == 45
        assert bid_by_price[4824.9] == 12
        assert bid_by_price[4824.8] == 30

        # Verify ask levels (as > 0, bs == 0)
        ask_levels = [lv for lv in levels if lv["as"] > 0]
        ask_by_price = {lv["p"]: lv["as"] for lv in ask_levels}
        assert ask_by_price[4825.1] == 22
        assert ask_by_price[4825.2] == 8
        assert ask_by_price[4825.3] == 17

    def test_mbo_modify_updates_level_in_snapshot(self) -> None:
        """After a MODIFY, the snapshot should reflect the new size."""
        book = OrderBook()
        _add(book, "b1", 4825.0, 45, "BUY")
        _add(book, "a1", 4825.1, 22, "SELL")

        # Modify order b1 from size 45 → 100
        _modify(book, "b1", 4825.0, 100, "BUY")

        snap = _make_streamer(book).get_snapshot()

        assert snap is not None
        bid_levels = [lv for lv in snap["levels"] if lv["bs"] > 0]
        assert len(bid_levels) == 1
        assert bid_levels[0]["p"] == 4825.0
        assert bid_levels[0]["bs"] == 100

    def test_mbo_delete_removes_level_from_snapshot(self) -> None:
        """After a DELETE, the removed order's level should not appear in the snapshot."""
        book = OrderBook()
        _add(book, "b1", 4825.0, 45, "BUY")
        _add(book, "b2", 4824.9, 12, "BUY")
        _add(book, "a1", 4825.1, 22, "SELL")

        # Delete b1 entirely
        _delete(book, "b1", 4825.0, 45, "BUY")

        snap = _make_streamer(book).get_snapshot()

        assert snap is not None
        prices = [lv["p"] for lv in snap["levels"]]
        assert 4825.0 not in prices, "Deleted level should not appear in snapshot"
        assert 4824.9 in prices
        assert 4825.1 in prices

    def test_bbo_update_drives_mid_calculation(self) -> None:
        """update_bbo() should result in mid = (bid + ask) / 2 in the snapshot."""
        book = OrderBook()
        _add(book, "b1", 4825.0, 45, "BUY")
        _add(book, "a1", 4825.2, 22, "SELL")

        # Set BBO explicitly (as the feed would do)
        book.update_bbo(
            BBO(bid=4825.0, bid_size=45, ask=4825.2, ask_size=22, timestamp=_NOW)
        )

        snap = _make_streamer(book).get_snapshot()

        assert snap is not None
        assert snap["mid"] == pytest.approx(4825.1, abs=1e-4)

    def test_overlapping_price_bid_ask_merge(self) -> None:
        """When a bid and ask exist at the same price, they merge into one level
        with both bs > 0 and as > 0."""
        book = OrderBook()
        _add(book, "b1", 4825.0, 40, "BUY")
        _add(book, "a1", 4825.0, 25, "SELL")

        snap = _make_streamer(book).get_snapshot()

        assert snap is not None
        levels_at_price = [lv for lv in snap["levels"] if lv["p"] == 4825.0]
        assert len(levels_at_price) == 1, "Same-price bid/ask must merge into one level"
        merged = levels_at_price[0]
        assert merged["bs"] == 40
        assert merged["as"] == 25

    def test_full_pipeline_matches_wire_contract(self) -> None:
        """After feeding realistic MBO events, the snapshot must conform to the
        full DEPTH_SNAPSHOT wire contract (DepthSnapshotEvent TypeScript interface)."""
        book = OrderBook()
        # Simulate a small bid ladder and ask ladder
        for i in range(5):
            _add(book, f"b{i}", round(4825.0 - i * 0.1, 1), 10 + i * 5, "BUY")
            _add(book, f"a{i}", round(4825.1 + i * 0.1, 1), 8 + i * 3,  "SELL")

        book.update_bbo(
            BBO(bid=4825.0, bid_size=10, ask=4825.1, ask_size=8, timestamp=_NOW)
        )

        snap = _make_streamer(book).get_snapshot()

        # ── Top-level contract ──────────────────────────────────────────────
        assert snap is not None
        assert snap["eventType"] == "DEPTH_SNAPSHOT"
        # Phase 1: timestamps are now float seconds with sub-second precision
        assert isinstance(snap["t"], float) and snap["t"] > 0
        assert isinstance(snap["mid"], float)

        # ── levels array ───────────────────────────────────────────────────
        levels = snap["levels"]
        assert isinstance(levels, list)
        assert len(levels) == 10  # 5 bids + 5 asks

        # Levels sorted ascending by price
        prices = [lv["p"] for lv in levels]
        assert prices == sorted(prices)

        # Each level has compact keys with correct types
        for lv in levels:
            assert set(lv.keys()) == {"p", "bs", "as"}, (
                f"Level has unexpected keys: {lv.keys()}"
            )
            assert isinstance(lv["p"],  (int, float))
            assert isinstance(lv["bs"], int) and lv["bs"] >= 0
            assert isinstance(lv["as"], int) and lv["as"] >= 0
            # No level should be fully empty
            assert lv["bs"] > 0 or lv["as"] > 0
