#!/usr/bin/env python3
"""Replay a recorded session through the full BookSmart system.

Usage:
    python -m scripts.replay_session D:/booksmart-data/recordings/GCM5_xxx.jsonl
    python -m scripts.replay_session D:/booksmart-data/recordings/GCM5_xxx.jsonl --speed 10
    python -m scripts.replay_session D:/booksmart-data/recordings/GCM5_xxx.jsonl --speed 0  # instant

Outputs:
    - Console summary of events processed, indicators fired, signals generated
    - D:/booksmart-data/logs/replay_YYYYMMDD_HHMMSS.jsonl — all EventBus publications
"""

import argparse
import asyncio
import json
import logging
import sys
import time
import tracemalloc
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

# Load .env from project root
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path)

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from booksmart.config import load_config  # noqa: E402
from booksmart.core.event_bus import EventBus  # noqa: E402
from booksmart.core.types import BBOEvent, OrderBookEvent, TradeEvent  # noqa: E402
from booksmart.feeds.rithmic.order_book import OrderBook  # noqa: E402
from booksmart.feeds.simulator.replay_feed import ReplayFeed  # noqa: E402

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


class EventLogger:
    """Logs all EventBus publications to a JSONL file."""

    def __init__(self, output_path: Path):
        self.output_path = output_path
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self._file = None
        self._count = 0

    def open(self) -> None:
        self._file = open(self.output_path, "w", encoding="utf-8")
        logger.info("Event log: %s", self.output_path)

    def close(self) -> None:
        if self._file:
            self._file.close()
            self._file = None

    def log(self, event_type: str, event: Any) -> None:
        if not self._file:
            return
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": event_type,
            "data": self._serialize(event),
        }
        self._file.write(json.dumps(record, default=str) + "\n")
        self._count += 1

    def _serialize(self, obj: Any) -> dict:
        if hasattr(obj, "__dict__"):
            return {k: str(v) for k, v in obj.__dict__.items()}
        return {"value": str(obj)}

    @property
    def count(self) -> int:
        return self._count


class ReplayStats:
    """Tracks replay statistics."""

    def __init__(self):
        self.start_time: float = 0
        self.end_time: float = 0
        self.event_counts: dict[str, int] = defaultdict(int)
        self.indicator_events: dict[str, int] = defaultdict(int)
        self.signals_generated: int = 0
        self.errors: list[str] = []
        self.peak_memory_mb: float = 0

    def start(self) -> None:
        self.start_time = time.time()
        tracemalloc.start()

    def stop(self) -> None:
        self.end_time = time.time()
        current, peak = tracemalloc.get_traced_memory()
        self.peak_memory_mb = peak / 1024 / 1024
        tracemalloc.stop()

    def record_event(self, event: TradeEvent | OrderBookEvent | BBOEvent) -> None:
        self.event_counts[type(event).__name__] += 1

    def record_indicator(self, indicator_name: str) -> None:
        self.indicator_events[indicator_name] += 1

    def record_signal(self) -> None:
        self.signals_generated += 1

    def record_error(self, error: str) -> None:
        self.errors.append(error)

    @property
    def duration_seconds(self) -> float:
        return self.end_time - self.start_time

    @property
    def total_events(self) -> int:
        return sum(self.event_counts.values())

    def summary(self) -> str:
        lines = [
            "",
            "=" * 60,
            "REPLAY SESSION SUMMARY",
            "=" * 60,
            f"Duration:        {self.duration_seconds:.2f} seconds",
            f"Total Events:    {self.total_events:,}",
            f"Events/sec:      {self.total_events / max(self.duration_seconds, 0.001):.1f}",
            f"Peak Memory:     {self.peak_memory_mb:.2f} MB",
            "",
            "Event Breakdown:",
        ]
        for event_type, count in sorted(self.event_counts.items()):
            lines.append(f"  {event_type}: {count:,}")

        if self.indicator_events:
            lines.append("")
            lines.append("Indicator Events:")
            for indicator, count in sorted(self.indicator_events.items()):
                lines.append(f"  {indicator}: {count:,}")

        lines.append("")
        lines.append(f"Signals Generated: {self.signals_generated}")

        if self.errors:
            lines.append("")
            lines.append(f"Errors: {len(self.errors)}")
            for err in self.errors[:5]:
                lines.append(f"  - {err}")
            if len(self.errors) > 5:
                lines.append(f"  ... and {len(self.errors) - 5} more")

        lines.append("=" * 60)
        return "\n".join(lines)


async def run_replay(
    replay_file: Path,
    speed: float = 0,
    log_events: bool = True,
) -> ReplayStats:
    """Run a replay session through the full system."""

    stats = ReplayStats()
    stats.start()

    # Setup event logging
    settings = load_config()
    settings.ensure_data_dirs()
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    event_logger = EventLogger(settings.logs_dir / f"replay_{ts}.jsonl") if log_events else None

    if event_logger:
        event_logger.open()

    # Create event bus with logging wrapper
    event_bus = EventBus()
    original_publish = event_bus.publish

    async def logging_publish(event: Any) -> None:
        event_type = type(event).__name__
        if event_logger:
            event_logger.log(event_type, event)
        stats.record_indicator(event_type)
        if "Signal" in event_type:
            stats.record_signal()
        await original_publish(event)

    event_bus.publish = logging_publish

    # Create shared order book
    order_book = OrderBook()

    # Create replay feed
    feed = ReplayFeed(
        str(replay_file),
        speed=speed,
        on_event=stats.record_event,
    )

    # Initialize indicators (same as main.py)
    try:
        from booksmart.core.active_instrument import ActiveInstrumentProvider
        from booksmart.indicators.absorption.detector import AbsorptionDetector
        from booksmart.indicators.buysell_program.detection_manager import DetectionManager
        from booksmart.indicators.delta.tracker import DeltaTracker
        from booksmart.indicators.liquidity.config import HeatmapConfig
        from booksmart.indicators.liquidity.heatmap import LiquidityHeatmap
        from booksmart.indicators.svi.tracker import SVITracker

        # Resolve the replay-session instrument from the provider so the
        # script honours RITHMIC_CONTRACT_OVERRIDE / NATS_INSTRUMENTS in dev.
        instrument_provider = ActiveInstrumentProvider.from_env()
        active_symbol = instrument_provider.get_symbol()
        logger.info("Replay session using instrument: %s", active_symbol)

        absorption = AbsorptionDetector(event_bus)
        delta = DeltaTracker(event_bus)
        programs = DetectionManager(event_bus)
        heatmap = LiquidityHeatmap(event_bus, HeatmapConfig.for_gold(), instrument=active_symbol)
        svi = SVITracker(event_bus)

        logger.info("Indicators initialized")
    except Exception as e:
        stats.record_error(f"Indicator init failed: {e}")
        logger.error("Failed to initialize indicators: %s", e)
        raise

    # Connect and stream
    try:
        await feed.connect()
        logger.info("Replaying: %s (speed=%.1fx)", replay_file.name, speed)

        last_detection_second = 0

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
                stats.record_error(f"Event processing error: {e}")
                logger.debug("Error processing event: %s", e)

    except Exception as e:
        stats.record_error(f"Replay failed: {e}")
        logger.error("Replay failed: %s", e)
        raise
    finally:
        await feed.disconnect()
        if event_logger:
            event_logger.close()
            logger.info("Logged %d EventBus publications", event_logger.count)

    stats.stop()
    return stats


def main():
    parser = argparse.ArgumentParser(
        description="Replay a recorded session through the full BookSmart system"
    )
    parser.add_argument(
        "replay_file",
        type=Path,
        help="Path to the JSONL recording file",
    )
    parser.add_argument(
        "--speed",
        type=float,
        default=0,
        help="Playback speed (0=instant, 1=real-time, 10=10x faster)",
    )
    parser.add_argument(
        "--no-log",
        action="store_true",
        help="Disable EventBus logging to file",
    )
    args = parser.parse_args()

    if not args.replay_file.exists():
        logger.error("Replay file not found: %s", args.replay_file)
        sys.exit(1)

    try:
        stats = asyncio.run(
            run_replay(
                args.replay_file,
                speed=args.speed,
                log_events=not args.no_log,
            )
        )
        print(stats.summary())

        # Exit with error if no events processed
        if stats.total_events == 0:
            logger.error("No events processed!")
            sys.exit(1)

    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.error("Replay failed: %s", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
