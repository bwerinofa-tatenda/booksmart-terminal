"""F16 task A: the liquidity chain learns whether a price actually traded.

F16's five states need two binaries. Near/far is free, because ``near_max_ticks``
is already a ``HeatmapConfig`` field and ``dynamics.py`` already holds the mid.
Trades-at-price is not: ``LiquidityMarker`` has exactly two inputs, ``on_frame``
and ``on_mbo_event``, and its only caller ``LiquidityHeatmap`` has
``on_book_update`` and ``on_mbo_event``. The chain is book-only end to end.

That is the whole reason this task runs BEFORE the mapping. Two of the five
states, PULLING-near-with-trades and PULLING-near-without, carry OPPOSITE signs
from each other. Without this input that branch is not merely less precise, it is
undecidable, and a half build would emit a confident direction that the finished
build reverses.

Size is carried as well as the count, deliberately. Absorption is not "a trade
happened here", it is "enough traded here to explain the level going away", and a
count alone cannot tell a one-lot print from a five-hundred-lot sweep.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone

from booksmart.core.event_bus import EventBus
from booksmart.core.models import liquidity_marker_event_to_row_dict
from booksmart.core.types import LiquidityMarkerEvent, Side, TradeEvent
from booksmart.indicators.liquidity.config import HeatmapConfig
from booksmart.indicators.liquidity.dynamics import LiquidityMarker

_MID = 3300.0
_BELOW = _MID - 1.0
_ABOVE = _MID + 1.0


def _config() -> HeatmapConfig:
    return HeatmapConfig(
        tick_size=0.10,
        cluster_ticks=5,
        min_cluster_persistence_pct=0.30,
        min_cluster_volume=1,
        min_persistence_frames=10,
        trend_shift_lookback_frames=20,
        frame_interval_ms=100,
    )


def _trade(price: float, volume: int, ts: datetime) -> TradeEvent:
    return TradeEvent(
        instrument="GCZ6",
        exchange_timestamp=ts,
        price=price,
        volume=volume,
        side=Side.BUY,
    )


async def _drive_one_flush(
    trades: tuple[tuple[float, int], ...] = (),
) -> list[LiquidityMarkerEvent]:
    """Emit markers through ``on_frame``, the production entry point.

    Async for the reason ``test_liquidity_dynamics_mid_price`` records:
    ``EventBus.publish_sync`` schedules onto the running loop and silently drops
    the event when there is none, so a synchronous version captures nothing and
    every assertion below it passes vacuously. Each test therefore asserts
    markers were emitted before asserting anything about them.

    Trades are fed BETWEEN the two frames, which is where they land in
    production: inside the window the second frame closes.
    """
    bus = EventBus()
    seen: list[LiquidityMarkerEvent] = []

    async def _collect(event: LiquidityMarkerEvent) -> None:
        seen.append(event)

    bus.subscribe(LiquidityMarkerEvent, _collect)
    dyn = LiquidityMarker(_config(), bus)
    dyn._sub_comparison_seconds = 0.0
    dyn._comparison_window_seconds = 0.0
    ts = datetime.now(timezone.utc)

    dyn.on_frame({_BELOW: 100}, {_ABOVE: 100}, _MID, ts, [], "GCZ6")
    for price, volume in trades:
        dyn.on_trade(_trade(price, volume, ts))
    # Sizes move so the accumulators clear the emit threshold.
    dyn.on_frame({_BELOW: 900}, {_ABOVE: 900}, _MID, ts, [], "GCZ6")
    await asyncio.sleep(0.05)
    return seen


def _at(seen: list[LiquidityMarkerEvent], price: float) -> LiquidityMarkerEvent:
    match = [e for e in seen if e.price_level == price]
    assert len(match) == 1, f"expected exactly one marker at {price}, got {len(match)}"
    return match[0]


async def test_a_marker_at_a_traded_price_carries_the_trade():
    seen = await _drive_one_flush(trades=((_BELOW, 7),))
    assert seen, "no marker emitted, so this proves nothing about trade counting"
    assert _at(seen, _BELOW).trade_count == 1


async def test_a_marker_at_an_untraded_price_carries_no_trade():
    """The load-bearing arm, and the reason the test above is not enough.

    Fill-versus-cancel is a DISCRIMINATION, so a counter that is non-zero
    everywhere passes the arm above and is worthless. Both arms are read off ONE
    run, with one price traded and the other not, so nothing about the harness
    can make them differ except the thing under test.
    """
    seen = await _drive_one_flush(trades=((_BELOW, 7),))
    assert seen
    assert _at(seen, _BELOW).trade_count == 1
    assert _at(seen, _ABOVE).trade_count == 0


async def test_the_traded_volume_is_carried_not_only_the_count():
    """Absorption is a size question. Two prints of 1 are not a 500-lot sweep."""
    seen = await _drive_one_flush(trades=((_BELOW, 7), (_BELOW, 11)))
    assert seen
    marker = _at(seen, _BELOW)
    assert marker.trade_count == 2
    assert marker.traded_volume == 18


async def test_trades_do_not_leak_into_the_next_window():
    """The counter is per window, like the MBO counters it sits beside.

    A trade that survives its own window would make every later marker at that
    price look filled, which is the exact misreading the five states exist to
    stop.
    """
    bus = EventBus()
    seen: list[LiquidityMarkerEvent] = []

    async def _collect(event: LiquidityMarkerEvent) -> None:
        seen.append(event)

    bus.subscribe(LiquidityMarkerEvent, _collect)
    dyn = LiquidityMarker(_config(), bus)
    dyn._sub_comparison_seconds = 0.0
    dyn._comparison_window_seconds = 0.0
    ts = datetime.now(timezone.utc)

    dyn.on_frame({_BELOW: 100}, {_ABOVE: 100}, _MID, ts, [], "GCZ6")
    dyn.on_trade(_trade(_BELOW, 7, ts))
    dyn.on_frame({_BELOW: 900}, {_ABOVE: 900}, _MID, ts, [], "GCZ6")
    await asyncio.sleep(0.05)
    first = len(seen)
    assert first, "the first window emitted nothing, so the second proves nothing"

    # A second window, no trades at all.
    dyn.on_frame({_BELOW: 100}, {_ABOVE: 100}, _MID, ts, [], "GCZ6")
    await asyncio.sleep(0.05)
    second = seen[first:]
    assert second, "the second window emitted nothing, so the leak check is vacuous"
    for event in second:
        assert event.trade_count == 0, "a trade survived the window that produced it"
        assert event.traded_volume == 0


async def test_a_trade_matches_its_book_level_through_float_noise():
    """Book prices and trade prices arrive down different decoders.

    Nominally the same level can reach the two as different floats, and an exact
    dict lookup then misses silently: ``trade_count`` stays 0 everywhere, the
    feature is inert, and a test using one literal on both sides still passes.
    That is the "test and code agree" trap in its purest form, so the match is
    made on the tick grid and this arm feeds a deliberately noisy price.
    """
    seen = await _drive_one_flush(trades=((_BELOW + 1e-9, 7),))
    assert seen
    assert _at(seen, _BELOW).trade_count == 1


async def test_a_book_level_off_the_grid_still_matches_its_trades():
    """The other half of the same lookup, and it needs its own arm.

    Snapping only the tape leaves the match one-sided: if the BOOK price is the
    noisy one, a raw lookup at flush misses a correctly-snapped trade key. The
    arm above cannot see that, because it puts a clean price on the book side.
    Mutation confirmed it: dropping the snap at the flush site left every other
    test in this file green.
    """
    bus = EventBus()
    seen: list[LiquidityMarkerEvent] = []

    async def _collect(event: LiquidityMarkerEvent) -> None:
        seen.append(event)

    bus.subscribe(LiquidityMarkerEvent, _collect)
    dyn = LiquidityMarker(_config(), bus)
    dyn._sub_comparison_seconds = 0.0
    dyn._comparison_window_seconds = 0.0
    ts = datetime.now(timezone.utc)

    noisy = _BELOW + 1e-9
    dyn.on_frame({noisy: 100}, {_ABOVE: 100}, _MID, ts, [], "GCZ6")
    dyn.on_trade(_trade(_BELOW, 7, ts))
    dyn.on_frame({noisy: 900}, {_ABOVE: 900}, _MID, ts, [], "GCZ6")
    await asyncio.sleep(0.05)

    assert seen, "no marker emitted, so this proves nothing about the lookup"
    match = [e for e in seen if abs(e.price_level - _BELOW) < 0.05]
    assert len(match) == 1, f"expected one marker near {_BELOW}, got {len(match)}"
    assert match[0].trade_count == 1
    assert match[0].traded_volume == 7


async def test_the_stored_row_carries_the_trade_count():
    """The event holding it is not enough; the row dict is what reaches the DB."""
    seen = await _drive_one_flush(trades=((_BELOW, 7),))
    assert seen
    row = liquidity_marker_event_to_row_dict(_at(seen, _BELOW))
    assert "trade_count" in row, "nothing fills the column"
    assert row["trade_count"] == 1
    assert row["traded_volume"] == 7
