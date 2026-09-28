from __future__ import annotations

from datetime import datetime, timezone

import pytest

from booksmart.core.event_bus import EventBus
from booksmart.core.types import BBO
from booksmart.feeds.rithmic.order_book import OrderBook
from booksmart.indicators.liquidity.cob import (
    CobBlock,
    CobConfig,
    CobSnapshot,
    build_cob_snapshot,
    cob_blocks_as_dicts,
)
from booksmart.indicators.liquidity.config import HeatmapConfig
from booksmart.indicators.liquidity.heatmap import LiquidityHeatmap


def _ts() -> datetime:
    return datetime(2026, 6, 4, 12, 0, tzinfo=timezone.utc)


def _book_with_bbo(bid: float, ask: float) -> OrderBook:
    book = OrderBook()
    book.update_bbo(
        BBO(bid=bid, bid_size=1, ask=ask, ask_size=1, timestamp=_ts())
    )
    return book


def test_returns_none_when_no_bbo() -> None:
    book = OrderBook()
    book.replace_mbp_levels([(4495.0, 30)], [(4500.0, 40)], update_type=7)
    assert build_cob_snapshot(book) is None


def test_returns_none_when_bbo_side_non_positive() -> None:
    book = _book_with_bbo(bid=0.0, ask=4500.0)
    book.replace_mbp_levels([(4495.0, 30)], [(4500.0, 40)], update_type=7)
    assert build_cob_snapshot(book) is None

    book2 = _book_with_bbo(bid=4495.0, ask=0.0)
    book2.replace_mbp_levels([(4495.0, 30)], [(4500.0, 40)], update_type=7)
    assert build_cob_snapshot(book2) is None


def test_returns_none_when_book_empty() -> None:
    book = _book_with_bbo(bid=4495.0, ask=4497.0)
    assert build_cob_snapshot(book) is None


def test_mid_is_midpoint_of_bbo() -> None:
    book = _book_with_bbo(bid=4495.0, ask=4497.0)
    book.replace_mbp_levels([(4495.0, 30)], [(4497.0, 40)], update_type=7)
    snapshot = build_cob_snapshot(book)
    assert snapshot is not None
    assert snapshot.mid == pytest.approx(4496.0)


def test_floor_binning_to_two_decimals() -> None:
    book = _book_with_bbo(bid=4494.0, ask=4497.6)
    # 4494.0 and 4495.9 both floor to bin 4494.0 (floor(p/2.0)*2.0).
    # 4497.6 floors to bin 4496.0 (floor(4497.6/2.0)*2.0 = 2248*2.0 = 4496.0).
    book.replace_mbp_levels([(4494.0, 10), (4495.9, 5)], [(4497.6, 8)], update_type=7)
    snapshot = build_cob_snapshot(book)
    assert snapshot is not None
    by_bin = {row.bin_price: row for row in snapshot.rows}
    assert 4494.0 in by_bin
    assert by_bin[4494.0].bid == 15
    assert 4496.0 in by_bin
    assert by_bin[4496.0].ask == 8
    # bin floor is rounded to 2dp, never a long float tail
    assert all(round(b, 2) == b for b in by_bin)


def test_side_aggregation_buy_to_bid_sell_to_ask() -> None:
    book = _book_with_bbo(bid=4495.0, ask=4497.5)
    book.replace_mbp_levels([(4495.0, 30)], [(4495.0, 38)], update_type=7)
    snapshot = build_cob_snapshot(book)
    assert snapshot is not None
    row = next(r for r in snapshot.rows if r.bin_price == 4494.0)
    assert row.bid == 30
    assert row.ask == 38


def test_ladder_window_clipping() -> None:
    book = _book_with_bbo(bid=4495.0, ask=4497.0)  # mid 4496.0
    config = CobConfig(ladder_window_dollars=25.0)
    # 4470.0 is 26 away -> excluded from ladder; 4475.0 is 21 away -> included
    book.replace_mbp_levels(
        [(4475.0, 12), (4470.0, 99)],
        [(4497.0, 8)],
        update_type=7,
    )
    snapshot = build_cob_snapshot(book, config)
    assert snapshot is not None
    bins = {row.bin_price for row in snapshot.rows}
    # 4475.0 floors to bin 4474.0 (floor(4475/2.0)*2.0); the excluded 4470.0
    # would have been bin 4470.0.
    assert 4474.0 in bins
    assert 4470.0 not in bins


def test_zero_total_rows_suppressed() -> None:
    # A level that gets removed (size 0) leaves no resting level, so its bin
    # (with nothing else in it) is dropped from the ladder.
    book = _book_with_bbo(bid=4495.0, ask=4500.0)
    # 4495.0 floors to bin 4494.0; 4500.0 floors to bin 4500.0 (distinct bins).
    book.replace_mbp_levels([(4495.0, 30)], [(4500.0, 40)], update_type=7)
    book.replace_mbp_levels([(4495.0, 0)], [], update_type=7)
    snapshot = build_cob_snapshot(book)
    assert snapshot is not None
    bins = {row.bin_price for row in snapshot.rows}
    assert 4494.0 not in bins  # bid cleared; bin now empty
    assert 4500.0 in bins  # untouched ask bin remains


def test_newest_age_selected_per_bin(monkeypatch: pytest.MonkeyPatch) -> None:
    times = iter([100.0, 110.0])
    monkeypatch.setattr(
        "booksmart.feeds.rithmic.order_book.time.monotonic",
        lambda: next(times),
    )
    book = _book_with_bbo(bid=4495.0, ask=4497.0)
    # Two levels in the same bin written at t=100 and t=110.
    book.replace_mbp_levels([(4495.1, 10)], [], update_type=7)  # stamp 100
    book.replace_mbp_levels([(4495.9, 5)], [], update_type=7)  # stamp 110

    # Read "now" at t=130 -> ages are 30 and 20; newest (smallest) is 20.
    monkeypatch.setattr(
        "booksmart.feeds.rithmic.order_book.time.monotonic",
        lambda: 130.0,
    )
    snapshot = build_cob_snapshot(book)
    assert snapshot is not None
    row = next(r for r in snapshot.rows if r.bin_price == 4494.0)
    assert row.newest_age_s == pytest.approx(20.0)


def test_blocks_threshold_window_topn_and_side(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "booksmart.feeds.rithmic.order_book.time.monotonic",
        lambda: 0.0,
    )
    book = _book_with_bbo(bid=4495.0, ask=4497.0)  # mid 4496.0
    config = CobConfig(block_min_size=20, block_window_dollars=100.0, max_blocks=2)
    book.replace_mbp_levels(
        [
            (4450.1, 202),  # within $100, large -> BID block
            (4490.0, 36),  # within $100, large -> BID block
            (4495.0, 19),  # below threshold -> not a block
            (4380.0, 500),  # 116 away -> outside block window
        ],
        [
            (4515.0, 44),  # within $100, large -> ASK block
        ],
        update_type=7,
    )
    snapshot = build_cob_snapshot(book, config)
    assert snapshot is not None
    # topN=2 by size desc -> 202, 44
    assert [b.size for b in snapshot.blocks] == [202, 44]
    assert snapshot.blocks[0].side == "BID"
    assert snapshot.blocks[0].price == pytest.approx(4450.1)
    assert snapshot.blocks[1].side == "ASK"
    # the out-of-window 500 and the under-threshold 19 are absent
    assert all(b.size not in (500, 19) for b in snapshot.blocks)


def test_rows_sorted_desc_blocks_sorted_by_size_desc() -> None:
    book = _book_with_bbo(bid=4495.0, ask=4497.0)
    book.replace_mbp_levels(
        [(4492.5, 77), (4495.0, 30)],
        [(4500.0, 62), (4505.0, 20)],
        update_type=7,
    )
    snapshot = build_cob_snapshot(book)
    assert snapshot is not None
    bin_prices = [row.bin_price for row in snapshot.rows]
    assert bin_prices == sorted(bin_prices, reverse=True)
    sizes = [block.size for block in snapshot.blocks]
    assert sizes == sorted(sizes, reverse=True)


def test_ladder_window_is_inclusive_at_boundary() -> None:
    # mid 4496.0; a level exactly $25.00 away (4471.0) must be included.
    book = _book_with_bbo(bid=4495.0, ask=4497.0)
    config = CobConfig(ladder_window_dollars=25.0)
    book.replace_mbp_levels([(4471.0, 12)], [(4497.0, 8)], update_type=7)
    snapshot = build_cob_snapshot(book, config)
    assert snapshot is not None
    # 4471.0 floors to bin 4470.0 (floor(4471/2.0)*2.0).
    row = next(r for r in snapshot.rows if r.bin_price == 4470.0)
    assert row.bid == 12


def test_block_window_is_inclusive_at_boundary() -> None:
    # mid 4496.0; a level exactly $100.00 away (4396.0) with size >= threshold
    # IS a block. It sits outside the $25 ladder window so it is block-only.
    book = _book_with_bbo(bid=4495.0, ask=4497.0)
    config = CobConfig(block_min_size=20, block_window_dollars=100.0)
    book.replace_mbp_levels([(4396.0, 50)], [(4497.0, 8)], update_type=7)
    snapshot = build_cob_snapshot(book, config)
    assert snapshot is not None
    assert any(b.price == 4396.0 and b.size == 50 for b in snapshot.blocks)


def test_block_size_threshold_is_inclusive() -> None:
    # A level whose size equals the threshold exactly (20) IS a block.
    book = _book_with_bbo(bid=4495.0, ask=4497.0)
    config = CobConfig(block_min_size=20, block_window_dollars=100.0)
    # 4466.0 is $30 from mid -> outside ladder, inside block window.
    book.replace_mbp_levels([(4466.0, 20)], [(4497.0, 8)], update_type=7)
    snapshot = build_cob_snapshot(book, config)
    assert snapshot is not None
    assert any(b.price == 4466.0 and b.size == 20 for b in snapshot.blocks)


def test_far_unverified_uses_strict_verified_band() -> None:
    book = _book_with_bbo(bid=4495.0, ask=4497.0)  # mid 4496.0
    config = CobConfig(
        block_min_size=20,
        block_window_dollars=100.0,
        verified_band_dollars=50.0,
    )
    book.replace_mbp_levels(
        [
            (4436.0, 61),  # $60 away -> far/unverified
            (4446.0, 50),  # $50 away -> verified boundary, not far
            (4466.0, 31),  # $30 away -> verified
        ],
        [],
        update_type=7,
    )

    snapshot = build_cob_snapshot(book, config)

    assert snapshot is not None
    by_price = {b.price: b for b in snapshot.blocks}
    assert by_price[4436.0].far_unverified is True
    assert by_price[4446.0].far_unverified is False
    assert by_price[4466.0].far_unverified is False



def test_cob_blocks_as_dicts_none_returns_empty() -> None:
    assert cob_blocks_as_dicts(None) == []


def test_cob_blocks_as_dicts_no_blocks_returns_empty() -> None:
    snapshot = CobSnapshot(mid=4496.0, rows=[], blocks=[])
    assert cob_blocks_as_dicts(snapshot) == []


def test_cob_blocks_as_dicts_maps_block_fields() -> None:
    snapshot = CobSnapshot(
        mid=4496.0,
        rows=[],
        blocks=[
            CobBlock(
                price=4450.1,
                side="BID",
                size=202,
                age_s=30.0,
                far_unverified=False,
            ),
            CobBlock(
                price=4515.0,
                side="ASK",
                size=44,
                age_s=5.5,
                far_unverified=True,
            ),
        ],
    )
    out = cob_blocks_as_dicts(snapshot)
    assert out == [
        {
            "price": 4450.1,
            "side": "BID",
            "size": 202,
            "age_s": 30.0,
            "far_unverified": False,
        },
        {
            "price": 4515.0,
            "side": "ASK",
            "size": 44,
            "age_s": 5.5,
            "far_unverified": True,
        },
    ]
    # exact keys, nothing extra
    assert set(out[0]) == {"price", "side", "size", "age_s", "far_unverified"}


def test_cob_blocks_as_dicts_from_built_snapshot(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "booksmart.feeds.rithmic.order_book.time.monotonic",
        lambda: 0.0,
    )
    book = _book_with_bbo(bid=4495.0, ask=4497.0)
    config = CobConfig(block_min_size=20, block_window_dollars=100.0)
    book.replace_mbp_levels([(4490.0, 36)], [(4515.0, 44)], update_type=7)
    snapshot = build_cob_snapshot(book, config)
    assert snapshot is not None
    out = cob_blocks_as_dicts(snapshot)
    assert {d["price"] for d in out} == {4490.0, 4515.0}
    assert all(
        set(d) == {"price", "side", "size", "age_s", "far_unverified"} for d in out
    )


# ── LiquidityHeatmap.get_cob_context ─────────────────────────────────────────────


def _heatmap() -> LiquidityHeatmap:
    cfg = HeatmapConfig()
    return LiquidityHeatmap(EventBus(), cfg, instrument="GCM6")


def test_get_cob_context_no_order_book() -> None:
    hm = _heatmap()
    assert hm.get_cob_context() == {"mid": None, "blocks": []}


def test_get_cob_context_with_populated_book() -> None:
    hm = _heatmap()
    book = _book_with_bbo(bid=4495.0, ask=4497.0)
    book.replace_mbp_levels([(4490.0, 36)], [(4515.0, 44)], update_type=7)
    hm._order_book = book

    ctx = hm.get_cob_context()
    assert isinstance(ctx["mid"], float)
    assert ctx["mid"] == pytest.approx(4496.0)
    assert isinstance(ctx["blocks"], list)
    assert ctx["blocks"]  # populated book yields blocks
    assert all(
        set(b) == {"price", "side", "size", "age_s", "far_unverified"}
        for b in ctx["blocks"]
    )


def test_heatmap_cob_config_uses_heatmap_block_min_size() -> None:
    cfg = HeatmapConfig()
    cfg.block_min_size = 37
    cfg.verified_band_dollars = 31.5
    hm = LiquidityHeatmap(EventBus(), cfg, instrument="GCM6")

    assert hm._cob_config.block_min_size == hm.config.block_min_size
    assert hm._cob_config.verified_band_dollars == hm.config.verified_band_dollars


def test_get_cob_context_book_without_depth_is_safe() -> None:
    # An order book with BBO but no resting levels yields a None snapshot;
    # get_cob_context degrades to the empty shape without raising.
    hm = _heatmap()
    hm._order_book = _book_with_bbo(bid=4495.0, ask=4497.0)
    assert hm.get_cob_context() == {"mid": None, "blocks": []}


# ── Display path vs locked signal floor ──────────────────────────────────────

# Six levels under a 300 floor and seven above it, inside the 100 block window
# of mid 4496.0: enough to straddle the floor and to make the cap of 5 bind.
_SMALL_PRICES = {4490.0, 4489.0, 4488.0, 4500.0, 4501.0, 4502.0}
_DISPLAY_BOOK_BIDS = [
    (4490.0, 40),
    (4489.0, 40),
    (4488.0, 40),
    (4487.0, 500),
    (4486.0, 600),
    (4485.0, 700),
]
_DISPLAY_BOOK_ASKS = [
    (4500.0, 40),
    (4501.0, 40),
    (4502.0, 40),
    (4503.0, 800),
    (4504.0, 900),
    (4505.0, 1000),
    (4506.0, 1100),
]


def _heatmap_with_floor_300() -> LiquidityHeatmap:
    hm = LiquidityHeatmap(
        EventBus(),
        HeatmapConfig(),
        instrument="ESM6",
        cob_config=CobConfig(block_min_size=300, block_window_dollars=100.0),
    )
    book = _book_with_bbo(bid=4495.0, ask=4497.0)
    book.replace_mbp_levels(_DISPLAY_BOOK_BIDS, _DISPLAY_BOOK_ASKS, update_type=7)
    hm._order_book = book
    return hm


def test_display_snapshot_keeps_blocks_under_the_configured_floor() -> None:
    snapshot = _heatmap_with_floor_300().get_cob_snapshot()
    assert snapshot is not None
    assert _SMALL_PRICES <= {block.price for block in snapshot.blocks}


def test_display_snapshot_is_not_truncated_to_five() -> None:
    snapshot = _heatmap_with_floor_300().get_cob_snapshot()
    assert snapshot is not None
    assert len(snapshot.blocks) == len(_DISPLAY_BOOK_BIDS) + len(_DISPLAY_BOOK_ASKS)


def test_display_snapshot_publishes_a_floor_of_one() -> None:
    snapshot = _heatmap_with_floor_300().get_cob_snapshot()
    assert snapshot is not None
    assert snapshot.block_min_size == 1


def test_display_snapshot_carries_the_signal_floor() -> None:
    snapshot = _heatmap_with_floor_300().get_cob_snapshot()
    assert snapshot is not None
    assert snapshot.signal_block_min_size == 300


def test_cob_context_keeps_the_locked_floor_and_cap() -> None:
    blocks = _heatmap_with_floor_300().get_cob_context()["blocks"]
    assert len(blocks) == 5
    assert all(b["size"] >= 300 for b in blocks)
    assert not _SMALL_PRICES & {b["price"] for b in blocks}


# 130 bids inside the 100 window of mid 4496.0, all over the 300 floor, and one
# level 400 away: enough for the old display cap and window both to bind.
_FAR_PRICE = 4096.0
_DEEP_BIDS = [(4495.0 - 0.25 * i, 400) for i in range(130)]


def _heatmap_with_a_far_level_and_a_deep_book() -> LiquidityHeatmap:
    hm = LiquidityHeatmap(
        EventBus(),
        HeatmapConfig(),
        instrument="ESM6",
        cob_config=CobConfig(block_min_size=300, block_window_dollars=100.0),
    )
    book = _book_with_bbo(bid=4495.0, ask=4497.0)
    book.replace_mbp_levels(_DEEP_BIDS + [(_FAR_PRICE, 900)], [], update_type=7)
    hm._order_book = book
    return hm


def test_display_snapshot_keeps_a_level_outside_the_signal_window() -> None:
    snapshot = _heatmap_with_a_far_level_and_a_deep_book().get_cob_snapshot()
    assert snapshot is not None
    assert _FAR_PRICE in {block.price for block in snapshot.blocks}, (
        f"level {_FAR_PRICE} is 400 from mid {snapshot.mid}; the display column dropped it"
    )


def test_display_snapshot_is_not_truncated_to_120() -> None:
    snapshot = _heatmap_with_a_far_level_and_a_deep_book().get_cob_snapshot()
    assert snapshot is not None
    near = [b for b in snapshot.blocks if abs(b.price - snapshot.mid) <= 100.0]
    assert len(near) == len(_DEEP_BIDS), (
        f"{len(_DEEP_BIDS)} levels inside the window, {len(near)} reached the display column"
    )


def test_cob_context_keeps_the_locked_window() -> None:
    blocks = _heatmap_with_a_far_level_and_a_deep_book().get_cob_context()["blocks"]
    assert len(blocks) == 5
    assert _FAR_PRICE not in {b["price"] for b in blocks}


def test_display_snapshot_window_converts_to_an_integer() -> None:
    snapshot = _heatmap_with_a_far_level_and_a_deep_book().get_cob_snapshot()
    assert snapshot is not None
    assert int(snapshot.block_window_dollars) > 0
