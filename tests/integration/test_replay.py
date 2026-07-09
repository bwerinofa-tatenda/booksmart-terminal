"""Integration tests for ReplayFeed with full system.

These tests verify that:
1. ReplayFeed can process recordings without errors
2. Indicators produce output (non-zero event counts)
3. Speed multiplier works correctly
4. No memory leaks over extended replays
"""

import time
import tracemalloc
from collections import defaultdict
from pathlib import Path
from typing import Any

import pytest

from booksmart.core.event_bus import EventBus
from booksmart.core.types import BBOEvent, OrderBookEvent, TradeEvent
from booksmart.feeds.rithmic.order_book import OrderBook
from booksmart.feeds.simulator.replay_feed import ReplayFeed

FIXTURES_DIR = Path(__file__).parent.parent / "fixtures"
SAMPLE_SESSION = FIXTURES_DIR / "sample_session.jsonl"


@pytest.fixture
def event_bus() -> EventBus:
    return EventBus()


@pytest.fixture
def order_book() -> OrderBook:
    return OrderBook()


class EventCounter:
    """Counts events by type for verification."""

    def __init__(self):
        self.counts: dict[str, int] = defaultdict(int)

    def count(self, event: Any) -> None:
        self.counts[type(event).__name__] += 1

    @property
    def total(self) -> int:
        return sum(self.counts.values())


@pytest.mark.asyncio
async def test_replay_processes_sample_session():
    """Test that ReplayFeed processes the sample session without errors."""
    assert SAMPLE_SESSION.exists(), f"Sample session not found: {SAMPLE_SESSION}"

    counter = EventCounter()
    feed = ReplayFeed(str(SAMPLE_SESSION), speed=0, on_event=counter.count)

    await feed.connect()
    events = [e async for e in feed.stream()]
    await feed.disconnect()

    assert len(events) == 30, f"Expected 30 events, got {len(events)}"
    assert counter.counts["TradeEvent"] == 15
    assert counter.counts["BBOEvent"] == 8
    assert counter.counts["OrderBookEvent"] == 7


@pytest.mark.asyncio
async def test_replay_with_indicators(event_bus: EventBus, order_book: OrderBook):
    """Test that indicators process replay events without errors."""
    from booksmart.indicators.absorption.detector import AbsorptionDetector
    from booksmart.indicators.delta.tracker import DeltaTracker
    from booksmart.indicators.svi.tracker import SVITracker

    # Initialize indicators
    absorption = AbsorptionDetector(event_bus, order_book=order_book)
    delta = DeltaTracker(event_bus)
    svi = SVITracker(event_bus)

    # Replay
    feed = ReplayFeed(str(SAMPLE_SESSION), speed=0)
    await feed.connect()

    trade_count = 0
    async for event in feed.stream():
        if isinstance(event, TradeEvent):
            await absorption.on_trade(event)
            await delta.on_trade(event)
            await svi.on_trade(event)
            trade_count += 1
        elif isinstance(event, BBOEvent):
            order_book.update_bbo(event)

    await feed.disconnect()

    # Verify indicators processed trades (check internal state)
    assert trade_count == 15, f"Expected 15 trades, got {trade_count}"

    # Delta tracker should have accumulated state
    state = delta.get_state("GCM5:COMEX")
    assert state["session_cvd"] != 0, "DeltaTracker should have accumulated CVD"


@pytest.mark.asyncio
async def test_speed_multiplier():
    """Test that speed multiplier affects replay duration."""
    # Create a small recording with known timing
    import json
    import tempfile
    from datetime import datetime, timezone

    with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False) as f:
        base_time = datetime(2026, 3, 29, 14, 0, 0, tzinfo=timezone.utc)
        # 5 events, 100ms apart = 400ms total at 1x speed
        for i in range(5):
            ts = base_time.replace(microsecond=i * 100000)
            record = {
                "type": "trade",
                "instrument": "GCM5:COMEX",
                "timestamp": ts.isoformat(),
                "price": 3000.0,
                "volume": 1,
                "side": "BUY",
                "trade_id": f"T{i}",
            }
            f.write(json.dumps(record) + "\n")
        temp_path = f.name

    try:
        # Test at 10x speed - should complete in ~40ms instead of ~400ms
        feed = ReplayFeed(temp_path, speed=10.0)
        await feed.connect()

        start = time.time()
        events = [e async for e in feed.stream()]
        elapsed = time.time() - start

        await feed.disconnect()

        assert len(events) == 5
        # At 10x speed, 400ms becomes 40ms. Allow some margin.
        assert elapsed < 0.2, f"10x replay took too long: {elapsed:.3f}s"

        # Test at instant speed (0)
        feed = ReplayFeed(temp_path, speed=0)
        await feed.connect()

        start = time.time()
        events = [e async for e in feed.stream()]
        elapsed = time.time() - start

        await feed.disconnect()

        assert len(events) == 5
        # Instant should be very fast
        assert elapsed < 0.05, f"Instant replay took too long: {elapsed:.3f}s"

    finally:
        Path(temp_path).unlink()


@pytest.mark.asyncio
async def test_loop_option():
    """Test that loop option replays the file multiple times."""
    counter = EventCounter()
    feed = ReplayFeed(str(SAMPLE_SESSION), speed=0, loop=True, on_event=counter.count)

    await feed.connect()

    # Collect events until we've seen at least 2 loops worth
    events_seen = 0
    target = 60  # 2 loops of 30 events

    async for event in feed.stream():
        events_seen += 1
        if events_seen >= target:
            await feed.disconnect()
            break

    assert events_seen >= target, f"Expected at least {target} events, got {events_seen}"
    assert feed.get_status()["loop_count"] >= 2


@pytest.mark.asyncio
async def test_no_memory_leak():
    """Test that memory usage is stable over multiple replays."""
    tracemalloc.start()

    # Get baseline
    feed = ReplayFeed(str(SAMPLE_SESSION), speed=0)
    await feed.connect()
    _ = [e async for e in feed.stream()]
    await feed.disconnect()

    _, baseline_peak = tracemalloc.get_traced_memory()

    # Run multiple replays
    for _ in range(5):
        feed = ReplayFeed(str(SAMPLE_SESSION), speed=0)
        await feed.connect()
        _ = [e async for e in feed.stream()]
        await feed.disconnect()

    _, final_peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    # Memory should not grow significantly (allow 50% margin for GC timing)
    growth = (final_peak - baseline_peak) / baseline_peak if baseline_peak > 0 else 0
    assert growth < 0.5, f"Memory grew by {growth:.1%} over 5 replays"


@pytest.mark.asyncio
async def test_replay_feed_status():
    """Test that ReplayFeed status reports correct information."""
    feed = ReplayFeed(str(SAMPLE_SESSION), speed=0, loop=False)

    # Before connect
    status = feed.get_status()
    assert status["state"] == "DISCONNECTED"
    assert status["events_replayed"] == 0

    await feed.connect()

    # After connect
    status = feed.get_status()
    assert status["state"] == "STREAMING"
    assert status["feed_type"] == "replay"
    assert status["loop"] is False

    # Consume all events
    async for _ in feed.stream():
        pass

    await feed.disconnect()

    # After complete
    status = feed.get_status()
    assert status["events_replayed"] == 30
    assert status["loop_count"] == 1
    assert status["duration_seconds"] > 0


@pytest.mark.asyncio
async def test_full_system_replay(event_bus: EventBus, order_book: OrderBook):
    """Full integration test matching main.py processing loop."""
    from booksmart.indicators.absorption.detector import AbsorptionDetector
    from booksmart.indicators.buysell_program.detection_manager import DetectionManager
    from booksmart.indicators.delta.tracker import DeltaTracker
    from booksmart.indicators.liquidity.config import HeatmapConfig
    from booksmart.indicators.liquidity.heatmap import LiquidityHeatmap
    from booksmart.indicators.svi.tracker import SVITracker

    # Initialize all indicators
    absorption = AbsorptionDetector(event_bus, order_book=order_book)
    delta = DeltaTracker(event_bus)
    programs = DetectionManager(event_bus)
    heatmap = LiquidityHeatmap(event_bus, HeatmapConfig.for_gold(), instrument="GCM5")
    svi = SVITracker(event_bus)

    # Replay with full processing
    feed = ReplayFeed(str(SAMPLE_SESSION), speed=0)
    await feed.connect()

    last_detection_second = 0
    errors = []

    async for event in feed.stream():
        try:
            if isinstance(event, TradeEvent):
                await absorption.on_trade(event)
                await delta.on_trade(event)
                programs.on_trade(event)
                await svi.on_trade(event)

                second = int(event.exchange_timestamp.timestamp())
                if second != last_detection_second:
                    programs.check_detection(event.instrument, event.exchange_timestamp)
                    last_detection_second = second

            elif isinstance(event, BBOEvent):
                order_book.update_bbo(event)
                programs.on_bbo_update(event.bid, event.bid_size, event.ask, event.ask_size)

            elif isinstance(event, OrderBookEvent):
                order_book.process_mbo_event(event)
                heatmap.on_mbo_event(event.action)
                heatmap.on_book_update(order_book)

        except Exception as e:
            errors.append(str(e))

    await feed.disconnect()

    # Should complete without errors
    assert len(errors) == 0, f"Errors during replay: {errors}"

    # Verify feed completed
    status = feed.get_status()
    assert status["events_replayed"] == 30
