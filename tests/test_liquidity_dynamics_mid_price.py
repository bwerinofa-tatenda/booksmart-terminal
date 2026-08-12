"""F16 prerequisite: the mid price a marker's label was derived from is stored.

``dynamics.py:276`` decides ``side`` with ``price > self._last_mid_price``, and
the row written to ``liquidity_dynamics`` has never carried that mid. F16
replaces the four-way STACKING/PULLING label with five states, and relabelling a
historical row means re-deriving ``side``, which is impossible without the mid it
was derived from.

Recovering it later by joining ``minute_bars`` on timestamp does not work: the
label is a boundary test against the mid and markers cluster near the mid, so the
join's error is centred exactly on the boundary that decides the answer.

Migration 0030 adds the column. These tests pin the writer.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone

from booksmart.core.event_bus import EventBus
from booksmart.core.models import liquidity_marker_event_to_row_dict
from booksmart.core.types import LiquidityMarkerEvent
from booksmart.indicators.liquidity.config import HeatmapConfig
from booksmart.indicators.liquidity.dynamics import LiquidityMarker

_MID = 3300.0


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


async def _drive_one_flush(mid: float) -> list[LiquidityMarkerEvent]:
    """Emit markers through ``on_frame``, the production entry point.

    Async because ``EventBus.publish_sync`` schedules onto the running loop and
    silently drops the event when there is none. A synchronous version of this
    helper captured nothing and every assertion below it passed vacuously, which
    is why each test asserts markers were emitted before asserting anything
    about them.

    The window and sub-comparison intervals are zeroed so the second frame
    flushes, rather than reaching into ``_flush_window`` directly. Going through
    ``on_frame`` is what makes ``_last_mid_price`` get set the way production
    sets it.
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

    below, above = mid - 1.0, mid + 1.0
    dyn.on_frame({below: 100}, {above: 100}, mid, ts, [], "GCZ6")
    # Sizes move so the accumulators clear the emit threshold.
    dyn.on_frame({below: 900}, {above: 900}, mid, ts, [], "GCZ6")
    await asyncio.sleep(0.05)
    return seen


async def test_the_marker_event_carries_a_mid_price():
    seen = await _drive_one_flush(_MID)
    assert seen, "no marker emitted, so the test proves nothing about mid_price"
    for event in seen:
        assert event.mid_price == _MID


async def test_the_stored_row_carries_the_mid_price():
    """The event holding it is not enough; the row dict is what reaches the DB."""
    seen = await _drive_one_flush(_MID)
    assert seen
    row = liquidity_marker_event_to_row_dict(seen[0])
    assert "mid_price" in row, "the column exists in migration 0030 but nothing fills it"
    assert row["mid_price"] == _MID


async def test_markers_land_on_both_sides_of_the_mid():
    """Guards the arm below: one-sided markers would make it prove nothing.

    ``test_the_stored_mid_is_the_one_that_decided_side`` checks a boundary test.
    If every emitted marker sat on the same side of the mid, the check would
    exercise one branch of that boundary and still pass.
    """
    seen = await _drive_one_flush(_MID)
    assert {e.side for e in seen} == {"BUY", "SELL"}


async def test_the_stored_mid_is_the_one_that_decided_side():
    """The load-bearing arm, and the reason storing 'a' mid is not enough.

    A marker's ``side`` is a boundary test against the mid. Storing a mid that is
    merely close, or one sampled at a different moment, gives a row that
    re-derives to the OPPOSITE label for every marker near the touch, which is
    where markers concentrate. So the stored value has to satisfy the same
    inequality that produced the stored ``side``, not just be present.
    """
    seen = await _drive_one_flush(_MID)
    assert seen
    for event in seen:
        expected = "SELL" if event.price_level > event.mid_price else "BUY"
        assert event.side == expected, (
            f"stored mid {event.mid_price} re-derives {event.price_level} as "
            f"{expected}, but the row says {event.side}"
        )
