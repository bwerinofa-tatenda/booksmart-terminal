#!/usr/bin/env python3
"""Record GC options chain snapshots from Rithmic for replay testing.

Usage:
    python -m scripts.record_gc_options                    # Record during killzones
    python -m scripts.record_gc_options --duration 3600    # Record for 1 hour
    python -m scripts.record_gc_options --interval 1200    # Snapshot every 20 min
    python -m scripts.record_gc_options --no-killzone-only # Record continuously

Recording creates files in data/options/GC_YYYYMMDD_HHMMSS.jsonl
Format compatible with ReplayOptionsFeed for offline testing.
"""

import argparse
import asyncio
import json
import logging
import signal
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

# Load .env from project root
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path)

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from booksmart.options.feeds.rithmic_feed import RithmicOptionsFeed  # noqa: E402

from booksmart.config import load_config  # noqa: E402
from booksmart.killzones.scheduler import KillzoneScheduler  # noqa: E402
from booksmart.options.feeds.config import RithmicOptionsConfig  # noqa: E402
from booksmart.options.types import OptionQuote, OptionsChainSnapshot  # noqa: E402

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


class OptionsRecorder:
    """Records options chain snapshots to JSONL file."""

    def __init__(
        self,
        output_dir: Path,
        killzone_name: str | None = None,
    ):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.killzone_name = killzone_name

        # Generate timestamped filename
        ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        if killzone_name:
            self.file_path = self.output_dir / f"GC_{killzone_name}_{ts}.jsonl"
        else:
            self.file_path = self.output_dir / f"GC_{ts}.jsonl"

        self._file = None
        self._snapshot_count = 0
        self._start_time: datetime | None = None

    def open(self) -> None:
        """Open the output file for writing."""
        self._file = open(self.file_path, "w", encoding="utf-8")
        self._start_time = datetime.now(timezone.utc)
        logger.info("Recording to: %s", self.file_path)

    def close(self) -> None:
        """Close file and log stats."""
        if self._file:
            self._file.close()
            self._file = None

        if self._start_time and self._snapshot_count > 0:
            duration = (datetime.now(timezone.utc) - self._start_time).total_seconds()
            file_size = self.file_path.stat().st_size if self.file_path.exists() else 0
            kz_info = f" [{self.killzone_name}]" if self.killzone_name else ""
            logger.info(
                "Recording complete%s: %d snapshots, %.1f minutes, %.2f KB",
                kz_info,
                self._snapshot_count,
                duration / 60,
                file_size / 1024,
            )

    def record_snapshot(self, snapshot: OptionsChainSnapshot) -> None:
        """Record a single snapshot to file."""
        if not self._file:
            return

        record = self._snapshot_to_dict(snapshot)
        self._file.write(json.dumps(record, default=str) + "\n")
        self._file.flush()
        self._snapshot_count += 1

        logger.info(
            "Snapshot %d: %d quotes, spot=%.2f, GEX data ready",
            self._snapshot_count,
            len(snapshot.quotes),
            snapshot.spot_price,
        )

    def _snapshot_to_dict(self, snapshot: OptionsChainSnapshot) -> dict[str, Any]:
        """Convert snapshot to dictionary for JSON serialization."""
        return {
            "underlying": snapshot.underlying,
            "spot_price": snapshot.spot_price,
            "timestamp": snapshot.timestamp.isoformat(),
            "provider": snapshot.provider,
            "quotes": [self._quote_to_dict(q) for q in snapshot.quotes],
        }

    def _quote_to_dict(self, quote: OptionQuote) -> dict[str, Any]:
        """Convert quote to dictionary."""
        return {
            "symbol": quote.symbol,
            "underlying": quote.underlying,
            "strike": quote.strike,
            "expiration": quote.expiration.isoformat(),
            "option_type": quote.option_type.value,
            "bid": quote.bid,
            "ask": quote.ask,
            "volume": quote.volume,
            "open_interest": quote.open_interest,
            "timestamp": quote.timestamp.isoformat(),
            "last": quote.last,
            "delta": quote.delta,
            "gamma": quote.gamma,
            "iv": quote.iv,
        }

    @property
    def snapshot_count(self) -> int:
        return self._snapshot_count


class GCOptionsRecordingSession:
    """Manages a GC options recording session."""

    def __init__(
        self,
        interval_seconds: int = 1200,  # 20 minutes default
        duration_seconds: int | None = None,
        killzone_only: bool = True,
    ):
        self.interval_seconds = interval_seconds
        self.duration_seconds = duration_seconds
        self.killzone_only = killzone_only
        self.shutdown_event = asyncio.Event()
        self.recorder: OptionsRecorder | None = None
        self.feed: RithmicOptionsFeed | None = None
        self.kz_scheduler = KillzoneScheduler()
        self.settings = load_config()

        # Output directory
        self.output_dir = Path(self.settings.data_dir) / "options"
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Stats
        self.total_snapshots = 0
        self.kz_stats: dict[str, dict] = {}

    async def run(self) -> None:
        """Run the recording session."""
        logger.info("=" * 60)
        logger.info("GC OPTIONS RECORDING SESSION")
        logger.info("=" * 60)
        logger.info("Configuration:")
        logger.info(
            "  Interval:    %d seconds (%d minutes)",
            self.interval_seconds,
            self.interval_seconds // 60,
        )
        logger.info("  Killzone:    %s", "ONLY" if self.killzone_only else "ALL")
        if self.duration_seconds:
            logger.info("  Duration:    %d seconds", self.duration_seconds)
        logger.info("  Output:      %s", self.output_dir)
        logger.info("-" * 60)

        # Setup signal handlers
        loop = asyncio.get_event_loop()
        for sig in (signal.SIGINT, signal.SIGTERM):
            try:
                loop.add_signal_handler(sig, self._signal_handler)
            except NotImplementedError:
                signal.signal(sig, lambda s, f: self._signal_handler())

        try:
            await self._connect_and_record()
        except Exception as e:
            logger.error("Recording failed: %s", e)
            raise
        finally:
            await self._cleanup()

    def _signal_handler(self) -> None:
        """Handle shutdown signals."""
        logger.info("Shutdown signal received, stopping gracefully...")
        self.shutdown_event.set()

    async def _connect_and_record(self) -> None:
        """Connect to Rithmic and record options data."""
        # Create feed with config from environment
        config = RithmicOptionsConfig()
        self.feed = RithmicOptionsFeed(config)

        logger.info("Connecting to Rithmic options feed...")
        await self.feed.connect()
        logger.info("Connected!")

        # Subscribe to GC options chain
        logger.info("Subscribing to GC options chain...")
        await self.feed.subscribe_chain("GC")
        logger.info(
            "Subscribed: %d symbols, spot=%.2f",
            self.feed.subscribed_count,
            self.feed.spot_price or 0,
        )

        # Start duration timer if specified
        if self.duration_seconds:
            asyncio.create_task(self._duration_timer())

        # Recording loop
        current_kz_name: str | None = None
        last_snapshot_time: datetime | None = None

        while not self.shutdown_event.is_set():
            now = datetime.now(timezone.utc)

            # Check killzone status
            if self.killzone_only:
                kz = self.kz_scheduler.get_current_killzone()

                if kz and current_kz_name != kz["name"]:
                    # Killzone started or changed
                    if self.recorder:
                        self._close_recorder_with_stats(current_kz_name)
                    current_kz_name = kz["name"]
                    self.recorder = OptionsRecorder(self.output_dir, current_kz_name)
                    self.recorder.open()
                    logger.info(
                        "Killzone %s active — recording started (ends %s UTC)",
                        current_kz_name,
                        kz["end"],
                    )
                    last_snapshot_time = None  # Force immediate snapshot

                elif not kz and current_kz_name is not None:
                    # Killzone ended
                    self._close_recorder_with_stats(current_kz_name)
                    current_kz_name = None
                    self.recorder = None
                    last_snapshot_time = None

                    # Log next killzone info
                    next_kz = self.kz_scheduler.get_next_killzone()
                    if next_kz:
                        next_info, secs = next_kz
                        logger.info(
                            "Outside killzone — recording paused until %s at %s UTC (~%d min)",
                            next_info["name"],
                            next_info["start"],
                            secs // 60,
                        )

            else:
                # Non-killzone mode: start recorder immediately
                if not self.recorder:
                    self.recorder = OptionsRecorder(self.output_dir)
                    self.recorder.open()

            # Take snapshot if interval elapsed
            if self.recorder:
                should_snapshot = (
                    last_snapshot_time is None
                    or (now - last_snapshot_time).total_seconds() >= self.interval_seconds
                )

                if should_snapshot:
                    snapshot = await self.feed.fetch_chain("GC")
                    if snapshot and snapshot.quotes:
                        self.recorder.record_snapshot(snapshot)
                        self.total_snapshots += 1
                        last_snapshot_time = now
                    else:
                        logger.warning("No quotes available for snapshot")

            # Wait before next check
            await asyncio.sleep(10)  # Check every 10 seconds

        logger.info("Recording stopped. Total snapshots: %d", self.total_snapshots)

    def _close_recorder_with_stats(self, kz_name: str | None) -> None:
        """Close recorder and track stats."""
        if self.recorder:
            count = self.recorder.snapshot_count
            self.recorder.close()
            file_size = (
                self.recorder.file_path.stat().st_size if self.recorder.file_path.exists() else 0
            )
            if kz_name:
                self.kz_stats[kz_name] = {
                    "snapshots": count,
                    "size_kb": file_size / 1024,
                    "file": str(self.recorder.file_path),
                }
                logger.info(
                    "Killzone %s ended — recorded %d snapshots, %.2f KB",
                    kz_name,
                    count,
                    file_size / 1024,
                )

    async def _duration_timer(self) -> None:
        """Stop recording after specified duration."""
        await asyncio.sleep(self.duration_seconds)
        logger.info("Duration limit reached (%d seconds)", self.duration_seconds)
        self.shutdown_event.set()

    async def _cleanup(self) -> None:
        """Clean up resources."""
        if self.recorder:
            self._close_recorder_with_stats(
                self.recorder.killzone_name if hasattr(self.recorder, "killzone_name") else None
            )

        if self.feed:
            try:
                await self.feed.disconnect()
            except Exception as e:
                logger.warning("Error disconnecting: %s", e)

        # Log summary
        if self.kz_stats:
            logger.info("Per-killzone recording summary:")
            for kz_name, stats in self.kz_stats.items():
                logger.info(
                    "  %s: %d snapshots, %.2f KB",
                    kz_name,
                    stats["snapshots"],
                    stats["size_kb"],
                )

        logger.info("=" * 60)


def main():
    parser = argparse.ArgumentParser(description="Record GC options chain snapshots from Rithmic")
    parser.add_argument(
        "--interval",
        type=int,
        default=1200,
        help="Snapshot interval in seconds (default: 1200 = 20 min)",
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=None,
        help="Recording duration in seconds (default: until Ctrl+C)",
    )
    parser.add_argument(
        "--killzone-only",
        action="store_true",
        default=True,
        help="Only record during active killzones (default: True)",
    )
    parser.add_argument(
        "--no-killzone-only",
        action="store_true",
        help="Record continuously, ignoring killzones",
    )
    args = parser.parse_args()

    killzone_only = not args.no_killzone_only

    session = GCOptionsRecordingSession(
        interval_seconds=args.interval,
        duration_seconds=args.duration,
        killzone_only=killzone_only,
    )
    asyncio.run(session.run())


if __name__ == "__main__":
    main()
