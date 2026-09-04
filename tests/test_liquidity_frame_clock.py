"""Which clock stamps a depth frame.

C1 of the pre-deploy council (D505). `on_book_update` stamped every frame with
`bbo.timestamp`, the CACHED best-quote clock, so a book whose depth migrated
behind an unmoved level 1 published its regime window on a frozen clock.

The trigger is narrower than a quiet top of book. The cached BBO advances on
any level-1 price OR size change, so the clock freezes only while level 1 holds
both and levels 2 and deeper move. That is the shape of accumulation, which is
what a regime detector exists to read.

The harm is a wrong number rather than a missing one. `regime_window_seconds`
reads 0.0 beside a confident label, and that pair reaches the trader's card and
the specialist prompt.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock

from booksmart.core.event_bus import EventBus
from booksmart.core.types import BBO, AggregatedLevel, LiquidityKeyLevelEvent
from booksmart.indicators.liquidity.config import HeatmapConfig
from booksmart.indicators.liquidity.heatmap import LiquidityHeatmap

_T0 = datetime(2026, 9, 4, 14, 0, 0, tzinfo=timezone.utc)


def _cfg() -> HeatmapConfig:
    return HeatmapConfig(
        tick_size=0.10,
        cluster_ticks=5,
        min_cluster_persistence_pct=0.30,
        min_cluster_volume=1,
        min_persistence_frames=10,
        frame_interval_ms=100,
        distance_clip_dollars=0.0,
        # A look-back of 4 puts the detector's frame floor at max(2, 1) = 2 and a
        # zero check interval runs it on every frame, so three captures publish
        # a span without the suite waiting on a real interval.
        trend_shift_lookback_frames=4,
        regime_check_interval_seconds=0.0,
    )


def _book(bbo_ts: datetime, offset: float, mid: float = 3300.0):
    """A book whose level 1 never moves and whose deeper levels migrate.

    Level 1 holds both its price and its size on every capture. That is the
    condition, and the only one, that keeps the cached BBO and its stamp frozen.
    """
    book = MagicMock()
    book.get_bbo.return_value = BBO(
        bid=mid - 0.05, bid_size=7, ask=mid + 0.05, ask_size=7, timestamp=bbo_ts,
    )
    book.get_depth.return_value = {
        "bids": [
            AggregatedLevel(price=mid - 0.05, side="BUY", total_size=7, order_count=1),
            AggregatedLevel(
                price=round(mid - 0.35 + offset, 2), side="BUY", total_size=40, order_count=3,
            ),
        ],
        "asks": [
            AggregatedLevel(price=mid + 0.05, side="SELL", total_size=7, order_count=1),
            AggregatedLevel(
                price=round(mid + 0.35 + offset, 2), side="SELL", total_size=40, order_count=3,
            ),
        ],
    }
    book.get_resting_levels.return_value = []
    return book


def _drive(hm: LiquidityHeatmap, stamps: list[tuple[datetime, datetime]]) -> None:
    """Capture one frame per (event stamp, BBO stamp) pair."""
    for i, (event_ts, bbo_ts) in enumerate(stamps):
        hm._last_capture_mono = 0.0  # bypass the frame-interval rate limiter
        hm.on_book_update(_book(bbo_ts, offset=i * 0.1), event_ts)


class TestDepthFramesFollowTheEventClock:
    async def test_a_migrating_book_behind_a_frozen_bbo_still_spans_real_time(self):
        hm = LiquidityHeatmap(EventBus(), _cfg(), instrument="GCM6")

        _drive(hm, [(_T0 + timedelta(seconds=10 * i), _T0) for i in range(3)])

        summary = await hm.get_dynamics_summary("GCM6")
        assert summary["regime_window_seconds"] == 20.0, (
            "three captures 10s apart span 20s of market time; a 0.0 here is the "
            "cached BBO stamp, which a book migrating behind an unmoved level 1 "
            "never advances"
        )

    async def test_a_moving_bbo_stamp_cannot_stretch_a_window_the_book_did_not_span(self):
        hm = LiquidityHeatmap(EventBus(), _cfg(), instrument="GCM6")

        _drive(hm, [(_T0, _T0 + timedelta(seconds=10 * i)) for i in range(3)])

        summary = await hm.get_dynamics_summary("GCM6")
        assert summary["regime_window_seconds"] == 0.0, (
            "the frame clock is the clock of the event that caused the frame, so "
            "a best quote re-stamped 20s later must not lengthen a window three "
            "same-instant captures cover"
        )

    async def test_a_removed_level_ages_against_the_frames_own_stamp(self):
        # A second consumer chain: the retained frame carries the stamp where the
        # marker does not, so the two window arms above cannot see this one.
        # MUT-J survived 890 tests until this arm existed.
        hm = LiquidityHeatmap(EventBus(), _cfg(), instrument="GCM6")
        hm._record_recent_removed_level(3299.0, "support", _T0, swept=False)

        _drive(hm, [(_T0 + timedelta(seconds=10 * i), _T0) for i in range(3)])

        summary = await hm.get_heatmap_summary("GCM6")
        assert [row["age_s"] for row in summary["recent_removed_levels"]] == [20.0], (
            "the age is measured against the newest frame's stamp, so a level "
            "removed 20s before the last capture reads 20.0s; a 0.0 is the "
            "cached BBO clock reaching the frame the marker no longer takes"
        )

    async def test_a_new_key_level_is_stamped_by_the_event_that_formed_it(self):
        # A third consumer chain, and the public seam DE-57 deferred on a claim
        # that is false: NEW_LEVEL publishes on formation alone, so no removal
        # hysteresis has to be arranged to reach it. MUT-L survived 195 tests.
        bus = EventBus()
        seen: list[LiquidityKeyLevelEvent] = []
        bus.subscribe(LiquidityKeyLevelEvent, seen.append)
        hm = LiquidityHeatmap(bus, _cfg(), instrument="GCM6")

        _drive(hm, [(_T0 + timedelta(seconds=10 * i), _T0) for i in range(10)])
        await asyncio.sleep(0)  # publish_sync schedules; one yield runs the tasks

        assert [e.timestamp for e in seen] == [_T0 + timedelta(seconds=90)], (
            "the refresh runs on the tenth capture, 90s of market time after the "
            "first, and the event carries that frame's clock; a 14:00:00 here is "
            "the cached BBO stamp reaching the key-level refresh"
        )
