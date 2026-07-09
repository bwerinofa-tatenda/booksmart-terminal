"""Smoke tests for recording and replaying market data.

Tests that:
1. Recorded JSONL files can be read by ReplayFeed
2. Event counts match between recording and replay
"""

import json
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import pytest

from booksmart.core.types import BBOEvent, OrderBookEvent, Side, TradeEvent
from booksmart.feeds.simulator.replay_feed import ReplayFeed


def create_sample_recording(file_path: Path, event_count: int = 100) -> int:
    """Create a sample JSONL recording file with mixed event types."""
    base_time = datetime(2026, 3, 29, 14, 0, 0, tzinfo=timezone.utc)
    written = 0

    with open(file_path, "w") as f:
        for i in range(event_count):
            ts = base_time.replace(second=i % 60, microsecond=i * 1000)

            if i % 3 == 0:
                # Trade event
                record = {
                    "type": "trade",
                    "instrument": "GCM5:COMEX",
                    "timestamp": ts.isoformat(),
                    "price": 3000.0 + (i * 0.1),
                    "volume": 1 + (i % 10),
                    "side": "BUY" if i % 2 == 0 else "SELL",
                    "trade_id": f"T{i:06d}",
                }
            elif i % 3 == 1:
                # Order book event
                record = {
                    "type": "order_book",
                    "instrument": "GCM5:COMEX",
                    "timestamp": ts.isoformat(),
                    "order_id": f"O{i:06d}",
                    "action": "ADD",
                    "side": "BUY" if i % 2 == 0 else "SELL",
                    "price": 3000.0 + (i * 0.1),
                    "size": 5 + (i % 20),
                }
            else:
                # BBO event
                record = {
                    "type": "bbo",
                    "instrument": "GCM5:COMEX",
                    "timestamp": ts.isoformat(),
                    "bid": 2999.9,
                    "bid_size": 10,
                    "ask": 3000.0,
                    "ask_size": 15,
                }

            f.write(json.dumps(record) + "\n")
            written += 1

    return written


@pytest.mark.asyncio
async def test_replay_feed_reads_recording():
    """Test that ReplayFeed can read a recorded JSONL file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        recording_path = Path(tmpdir) / "test_recording.jsonl"
        expected_count = create_sample_recording(recording_path, event_count=50)

        feed = ReplayFeed(str(recording_path), speed=0)  # speed=0 = fast as possible
        await feed.connect()

        events = []
        async for event in feed.stream():
            events.append(event)

        await feed.disconnect()

        assert len(events) == expected_count, f"Expected {expected_count} events, got {len(events)}"


@pytest.mark.asyncio
async def test_event_types_preserved():
    """Test that event types are correctly parsed from recording."""
    with tempfile.TemporaryDirectory() as tmpdir:
        recording_path = Path(tmpdir) / "test_types.jsonl"
        create_sample_recording(recording_path, event_count=30)

        feed = ReplayFeed(str(recording_path), speed=0)
        await feed.connect()

        trades = []
        order_books = []
        bbos = []

        async for event in feed.stream():
            if isinstance(event, TradeEvent):
                trades.append(event)
            elif isinstance(event, OrderBookEvent):
                order_books.append(event)
            elif isinstance(event, BBOEvent):
                bbos.append(event)

        await feed.disconnect()

        # With 30 events and i%3 distribution: 10 trades, 10 order_books, 10 bbos
        assert len(trades) == 10, f"Expected 10 trades, got {len(trades)}"
        assert len(order_books) == 10, f"Expected 10 order_books, got {len(order_books)}"
        assert len(bbos) == 10, f"Expected 10 bbos, got {len(bbos)}"


@pytest.mark.asyncio
async def test_trade_event_fields():
    """Test that trade event fields are correctly parsed."""
    with tempfile.TemporaryDirectory() as tmpdir:
        recording_path = Path(tmpdir) / "test_trade.jsonl"

        ts = datetime(2026, 3, 29, 14, 30, 0, tzinfo=timezone.utc)
        record = {
            "type": "trade",
            "instrument": "GCM5:COMEX",
            "timestamp": ts.isoformat(),
            "price": 3050.50,
            "volume": 25,
            "side": "BUY",
            "trade_id": "T123456",
        }

        with open(recording_path, "w") as f:
            f.write(json.dumps(record) + "\n")

        feed = ReplayFeed(str(recording_path), speed=0)
        await feed.connect()

        events = [e async for e in feed.stream()]
        await feed.disconnect()

        assert len(events) == 1
        trade = events[0]
        assert isinstance(trade, TradeEvent)
        assert trade.instrument == "GCM5:COMEX"
        assert trade.price == 3050.50
        assert trade.volume == 25
        assert trade.side == Side.BUY
        assert trade.trade_id == "T123456"


@pytest.mark.asyncio
async def test_empty_lines_skipped():
    """Test that empty lines in recording are gracefully skipped."""
    with tempfile.TemporaryDirectory() as tmpdir:
        recording_path = Path(tmpdir) / "test_empty.jsonl"

        ts = datetime(2026, 3, 29, 14, 0, 0, tzinfo=timezone.utc)
        with open(recording_path, "w") as f:
            f.write("\n")  # Empty line
            f.write(
                json.dumps(
                    {
                        "type": "trade",
                        "instrument": "GCM5:COMEX",
                        "timestamp": ts.isoformat(),
                        "price": 3000.0,
                        "volume": 1,
                        "side": "BUY",
                        "trade_id": "T1",
                    }
                )
                + "\n"
            )
            f.write("\n")  # Another empty line
            f.write("   \n")  # Whitespace only
            f.write(
                json.dumps(
                    {
                        "type": "trade",
                        "instrument": "GCM5:COMEX",
                        "timestamp": ts.isoformat(),
                        "price": 3001.0,
                        "volume": 2,
                        "side": "SELL",
                        "trade_id": "T2",
                    }
                )
                + "\n"
            )

        feed = ReplayFeed(str(recording_path), speed=0)
        await feed.connect()

        events = [e async for e in feed.stream()]
        await feed.disconnect()

        assert len(events) == 2, f"Expected 2 events (empty lines skipped), got {len(events)}"


@pytest.mark.asyncio
async def test_malformed_json_skipped():
    """Test that malformed JSON lines are skipped without crashing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        recording_path = Path(tmpdir) / "test_malformed.jsonl"

        ts = datetime(2026, 3, 29, 14, 0, 0, tzinfo=timezone.utc)
        with open(recording_path, "w") as f:
            f.write(
                json.dumps(
                    {
                        "type": "trade",
                        "instrument": "GCM5:COMEX",
                        "timestamp": ts.isoformat(),
                        "price": 3000.0,
                        "volume": 1,
                        "side": "BUY",
                        "trade_id": "T1",
                    }
                )
                + "\n"
            )
            f.write("{invalid json\n")  # Malformed
            f.write(
                json.dumps(
                    {
                        "type": "trade",
                        "instrument": "GCM5:COMEX",
                        "timestamp": ts.isoformat(),
                        "price": 3001.0,
                        "volume": 2,
                        "side": "SELL",
                        "trade_id": "T2",
                    }
                )
                + "\n"
            )

        feed = ReplayFeed(str(recording_path), speed=0)
        await feed.connect()

        events = [e async for e in feed.stream()]
        await feed.disconnect()

        assert len(events) == 2, f"Expected 2 events (malformed skipped), got {len(events)}"


@pytest.mark.asyncio
async def test_replay_feed_status():
    """Test that ReplayFeed status reflects correct state."""
    with tempfile.TemporaryDirectory() as tmpdir:
        recording_path = Path(tmpdir) / "test_status.jsonl"
        create_sample_recording(recording_path, event_count=10)

        feed = ReplayFeed(str(recording_path), speed=0)

        # Before connect
        status = feed.get_status()
        assert status["state"] == "DISCONNECTED"
        assert status["connected"] is False

        await feed.connect()

        # After connect
        status = feed.get_status()
        assert status["state"] == "STREAMING"
        assert status["connected"] is True
        assert status["feed_type"] == "replay"

        # Consume all events
        async for _ in feed.stream():
            pass

        await feed.disconnect()

        # After disconnect
        status = feed.get_status()
        assert status["events_replayed"] == 10
