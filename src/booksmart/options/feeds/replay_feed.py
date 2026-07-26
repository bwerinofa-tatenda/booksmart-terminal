"""Replay options feed for offline testing with recorded data."""

from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import AsyncIterator

from ..types import FeedStatus, OptionQuote, OptionsChainSnapshot, OptionType
from .base import BaseOptionsFeed

logger = logging.getLogger(__name__)


class ReplayOptionsFeed(BaseOptionsFeed):
    """Options feed that replays recorded options chain snapshots.

    Reads JSON/JSONL files containing OptionsChainSnapshot data and replays
    them for offline testing. Compatible with data recorded by record_gc_options.py.

    Recording format (JSON per line or single JSON array):
    {
        "underlying": "GC",
        "spot_price": 3050.0,
        "timestamp": "2026-03-31T16:00:00+00:00",
        "provider": "rithmic",
        "quotes": [
            {
                "symbol": "OGJ6C3000",
                "underlying": "GC",
                "strike": 3000.0,
                "expiration": "2026-04-17T00:00:00+00:00",
                "option_type": "CALL",
                "bid": 52.5,
                "ask": 53.0,
                "volume": 150,
                "open_interest": 1200,
                "timestamp": "2026-03-31T16:00:00+00:00",
                "last": 52.8,
                "delta": null,
                "gamma": null,
                "iv": null
            },
            ...
        ]
    }
    """

    def __init__(
        self,
        file_path: str | Path,
        speed: float = 1.0,
        loop: bool = False,
    ) -> None:
        """Initialize replay feed.

        Args:
            file_path: Path to recording file (JSON or JSONL)
            speed: Playback speed multiplier (0 = instant, 1 = real-time)
            loop: Whether to loop back to start after reaching end
        """
        self._file_path = Path(file_path)
        self._speed = speed
        self._loop = loop

        self._connected = False
        self._streaming = False
        self._snapshots: list[OptionsChainSnapshot] = []
        self._current_index = 0
        self._last_update: datetime | None = None
        self._last_error: str | None = None

    async def connect(self) -> None:
        """Load recording file and prepare for replay."""
        if self._connected:
            return

        if not self._file_path.exists():
            self._last_error = f"Recording file not found: {self._file_path}"
            raise FileNotFoundError(self._last_error)

        try:
            self._snapshots = self._load_snapshots()
            self._connected = True
            self._current_index = 0
            self._last_error = None
            logger.info(
                "ReplayOptionsFeed loaded %d snapshots from %s",
                len(self._snapshots),
                self._file_path,
            )
        except Exception as e:
            self._last_error = str(e)
            logger.error("Failed to load recording: %s", e)
            raise

    def _load_snapshots(self) -> list[OptionsChainSnapshot]:
        """Load snapshots from file."""
        snapshots = []
        content = self._file_path.read_text(encoding="utf-8")

        # Try JSONL format first (one JSON object per line)
        if self._file_path.suffix == ".jsonl":
            for line in content.strip().split("\n"):
                if line.strip():
                    data = json.loads(line)
                    snapshots.append(self._parse_snapshot(data))
        else:
            # Try single JSON array or object
            data = json.loads(content)
            if isinstance(data, list):
                for item in data:
                    snapshots.append(self._parse_snapshot(item))
            else:
                snapshots.append(self._parse_snapshot(data))

        return snapshots

    def _parse_snapshot(self, data: dict) -> OptionsChainSnapshot:
        """Parse a snapshot dictionary into OptionsChainSnapshot."""
        quotes = []
        for q in data.get("quotes", []):
            quote = OptionQuote(
                symbol=q["symbol"],
                underlying=q["underlying"],
                strike=float(q["strike"]),
                expiration=datetime.fromisoformat(q["expiration"]),
                option_type=OptionType(q["option_type"]),
                bid=float(q.get("bid", 0)),
                ask=float(q.get("ask", 0)),
                volume=int(q.get("volume", 0)),
                open_interest=int(q.get("open_interest", 0)),
                timestamp=datetime.fromisoformat(q["timestamp"]),
                last=float(q["last"]) if q.get("last") is not None else None,
                delta=float(q["delta"]) if q.get("delta") is not None else None,
                gamma=float(q["gamma"]) if q.get("gamma") is not None else None,
                iv=float(q["iv"]) if q.get("iv") is not None else None,
            )
            quotes.append(quote)

        return OptionsChainSnapshot(
            underlying=data["underlying"],
            spot_price=float(data["spot_price"]),
            quotes=quotes,
            timestamp=datetime.fromisoformat(data["timestamp"]),
            provider=data.get("provider", "replay"),
        )

    async def disconnect(self) -> None:
        """Clean up replay state."""
        self._connected = False
        self._streaming = False
        self._current_index = 0
        logger.info("ReplayOptionsFeed disconnected")

    async def fetch_chain(self, underlying: str) -> OptionsChainSnapshot | None:
        """Return current snapshot in replay sequence."""
        if not self._connected or not self._snapshots:
            return None

        if self._current_index >= len(self._snapshots):
            if self._loop:
                self._current_index = 0
            else:
                return None

        snapshot = self._snapshots[self._current_index]
        self._last_update = snapshot.timestamp
        return snapshot

    async def subscribe_chain(self, underlying: str) -> None:
        """Start replay streaming."""
        if not self._connected:
            raise RuntimeError("Not connected")
        self._streaming = True
        self._current_index = 0
        logger.info("ReplayOptionsFeed subscribed to %s", underlying)

    async def stream(self) -> AsyncIterator[OptionsChainSnapshot]:
        """Yield snapshots from recording."""
        import asyncio

        if not self._streaming:
            return

        prev_ts: datetime | None = None

        while self._current_index < len(self._snapshots):
            snapshot = self._snapshots[self._current_index]
            self._last_update = snapshot.timestamp

            # Apply playback speed delay
            if self._speed > 0 and prev_ts is not None:
                delta = (snapshot.timestamp - prev_ts).total_seconds()
                if delta > 0:
                    await asyncio.sleep(delta / self._speed)

            prev_ts = snapshot.timestamp
            self._current_index += 1

            yield snapshot

            # Handle looping
            if self._current_index >= len(self._snapshots) and self._loop:
                self._current_index = 0
                prev_ts = None

        self._streaming = False

    def provides_greeks(self) -> bool:
        """Return True if recorded data includes greeks."""
        if not self._snapshots:
            return False
        # Check first snapshot's first quote
        for snapshot in self._snapshots:
            for quote in snapshot.quotes:
                if quote.delta is not None or quote.gamma is not None:
                    return True
                return False  # First quote determines
        return False

    def is_streaming(self) -> bool:
        """Replay feed behaves like streaming feed."""
        return True

    def is_market_open(self) -> bool:
        """Always return True for replay (simulated market)."""
        return True

    def get_status(self) -> FeedStatus:
        """Return current feed status."""
        return FeedStatus(
            connected=self._connected,
            streaming=self._streaming,
            market_open=True,
            last_update=self._last_update,
            provider="replay",
            error=self._last_error,
        )

    @property
    def snapshot_count(self) -> int:
        """Total number of snapshots in recording."""
        return len(self._snapshots)

    @property
    def current_index(self) -> int:
        """Current position in replay sequence."""
        return self._current_index

    @property
    def progress(self) -> float:
        """Replay progress as fraction (0.0 to 1.0)."""
        if not self._snapshots:
            return 0.0
        return self._current_index / len(self._snapshots)
