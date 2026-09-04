"""What a discontinuity in the tape resets.

C5 and C6 of the pre-deploy council (D505). Three places where the tape jumps
and the runtime is told nothing, or told too little: the rewind guard in
`on_frame` clears the regime deque and leaves the eight derived values
standing; a bridge restart is a Rithmic-side gap with NATS up and published no
`FeedReconnected` at all, so a straddled window read 2700.3 seconds against
tape it never covered; and a looping replay restarts the recorded clock, where
an exact-equality restart cannot be told from a legitimate duplicate, so the
boundary has to announce itself.

All three assert at a seam a consumer reads.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

from booksmart.core.event_bus import EventBus
from booksmart.core.types import FeedReconnected
from booksmart.feeds.simulator.replay_feed import ReplayFeed
from booksmart.indicators.liquidity.config import HeatmapConfig
from booksmart.indicators.liquidity.dynamics import LiquidityMarker

_T0 = datetime(2026, 9, 4, 14, 0, 0, tzinfo=timezone.utc)

_REGIME_KEYS = (
    "regime",
    "regime_confidence",
    "regime_shift_ticks",
    "regime_shift_basis",
    "regime_dwell_seconds",
    "regime_window_seconds",
    "signal_horizon",
)


def _marker() -> LiquidityMarker:
    cfg = HeatmapConfig(
        tick_size=0.10,
        cluster_ticks=5,
        min_cluster_persistence_pct=0.30,
        min_cluster_volume=1,
        min_persistence_frames=10,
        frame_interval_ms=100,
        # A look-back of 4 puts the detector's frame floor at max(2, 1) = 2, and a
        # zero check interval runs it every frame, so two captures already publish
        # a regime. The two 1e6 windows keep the flush comparison out of the way.
        trend_shift_lookback_frames=4,
        regime_check_interval_seconds=0.0,
        comparison_window_seconds=1e6,
        sub_comparison_seconds=1e6,
    )
    return LiquidityMarker(cfg, EventBus())


def _frame(dyn: LiquidityMarker, ts: datetime) -> None:
    dyn.on_frame({3295.0: 100}, {3305.0: 100}, 3300.0, ts, [], "GC")


def _regime_view(dyn: LiquidityMarker) -> dict:
    summary = dyn.get_summary()
    return {key: summary[key] for key in _REGIME_KEYS}


def _replay(tmp_path, *, loop: bool) -> tuple[list[FeedReconnected], ReplayFeed]:
    """A two-event recording and a feed over it, wired to a collecting bus."""
    recording = tmp_path / "two_events.jsonl"
    recording.write_text(
        "".join(
            json.dumps(
                {
                    "type": "bbo",
                    "instrument": "GCM6",
                    "timestamp": (_T0 + timedelta(seconds=i)).isoformat(),
                    "bid": 3299.9,
                    "bid_size": 5,
                    "ask": 3300.1,
                    "ask_size": 5,
                }
            )
            + "\n"
            for i in range(2)
        ),
        encoding="utf-8",
    )
    seen: list[FeedReconnected] = []
    bus = EventBus()
    bus.subscribe(FeedReconnected, lambda e: seen.append(e))
    return seen, ReplayFeed(str(recording), speed=0, loop=loop, event_bus=bus)


class TestARewindClearsWhatItInvalidates:
    async def test_a_backwards_clock_drops_the_label_and_not_only_the_frames(self):
        dyn = _marker()
        _frame(dyn, _T0)
        _frame(dyn, _T0 + timedelta(seconds=20))

        # The control, and it is load-bearing: without it every assertion below
        # passes on a detector that never ran at all.
        settled = _regime_view(dyn)
        assert settled["regime"] != "UNKNOWN", "the detector never published"
        assert settled["regime_window_seconds"] == 20.0, "the window never filled"

        _frame(dyn, _T0 - timedelta(days=1))

        assert _regime_view(dyn) == {
            "regime": "UNKNOWN",
            "regime_confidence": 0.0,
            "regime_shift_ticks": None,
            "regime_shift_basis": None,
            "regime_dwell_seconds": None,
            "regime_window_seconds": None,
            "signal_horizon": None,
        }, (
            "the rewind cleared the frames the label was computed from, so the "
            "label, its confidence, its shift and its window are no longer "
            "evidence of anything and must not still be published"
        )


class TestADiscontinuityAnnouncesItself:
    async def test_a_bridge_restart_publishes_a_feed_gap(self):
        from fakes.nats_client import FakeNatsClient

        from booksmart.feeds.nats_feed import NatsFeed, NatsFeedConfig

        seen: list[FeedReconnected] = []
        bus = EventBus()
        bus.subscribe(FeedReconnected, lambda e: seen.append(e))

        feed = NatsFeed(config=NatsFeedConfig(), event_bus=bus)
        feed._nc = FakeNatsClient()
        feed._connected = True

        await feed._handle_bridge_restart()

        assert len(seen) == 1, (
            "a bridge restart is a Rithmic-side gap with NATS up, so it must "
            "reach the same reset a NATS reconnect does; nothing else publishes "
            "FeedReconnected and the runtime keeps book-shaped state across it"
        )

    async def test_a_replay_loop_boundary_publishes_a_feed_gap(self, tmp_path):
        seen, feed = _replay(tmp_path, loop=True)
        await feed.connect()
        streamed = 0
        async for _event in feed.stream():
            streamed += 1
            if streamed >= 3:
                await feed.disconnect()
                break

        assert len(seen) == 1, (
            "the third event is the second pass, so the recorded clock has just "
            "jumped back by the whole recording; the guard in on_frame cannot see "
            "an exact-equality restart, so the boundary has to say so itself"
        )

    async def test_a_single_pass_replay_reaching_the_end_announces_nothing(self, tmp_path):
        # The other side of the same boundary. Without this arm the announce can
        # sit above the not-looping break and still pass, which makes a one-shot
        # replay wipe runtime state at EOF where no clock ever moved.
        seen, feed = _replay(tmp_path, loop=False)
        await feed.connect()
        streamed = [event async for event in feed.stream()]

        assert (len(streamed), len(seen)) == (2, 0), (
            "a single pass runs out of file, it does not restart a clock, so "
            "reaching the end is not a discontinuity and must announce nothing"
        )
