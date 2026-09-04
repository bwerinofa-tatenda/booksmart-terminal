"""Replays recorded market data files through the BaseFeed interface.

Supports JSON lines format. Playback modes: real-time, fast-forward, stepped.
"""

from __future__ import annotations

import asyncio
import json
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import AsyncIterator

from ...core.event_bus import EventBus
from ...core.types import BBOEvent, FeedReconnected, OrderBookEvent, Side, TradeEvent
from ..base import BaseFeed

logger = logging.getLogger(__name__)


class ReplayFeed(BaseFeed):
    """Replays recorded market data from a JSONL file.

    Each line is a JSON object with keys:
      type, instrument, timestamp, price, volume, side, order_id, action, ...

    Playback modes:
    - speed=1.0  → real-time (original timestamps)
    - speed=10.0 → 10x speed
    - speed=0    → as fast as possible (for backtesting)

    Options:
    - loop=True  → replay indefinitely (restarts from beginning)
    - on_event   → callback for each event (for logging/stats)
    """

    def __init__(
        self,
        file_path: str,
        speed: float = 1.0,
        loop: bool = False,
        on_event: callable | None = None,
        event_bus: EventBus | None = None,
    ) -> None:
        self.file_path = Path(file_path)
        self.speed = speed
        self.loop = loop
        self.on_event = on_event
        self.event_bus = event_bus
        self._connected = False
        self._subscribed: set[str] = set()
        self._event_count = 0
        self._loop_count = 0
        self._first_timestamp: datetime | None = None
        self._last_timestamp: datetime | None = None

    async def connect(self) -> None:
        if not self.file_path.exists():
            raise FileNotFoundError(f"Replay file not found: {self.file_path}")
        self._connected = True
        self._event_count = 0
        self._loop_count = 0
        self._first_timestamp = None
        self._last_timestamp = None
        loop_str = " loop=ON" if self.loop else ""
        logger.info(
            "ReplayFeed connected: %s (speed=%.1fx%s)", self.file_path.name, self.speed, loop_str
        )

    async def disconnect(self) -> None:
        self._connected = False
        logger.info("ReplayFeed disconnected (%d events replayed)", self._event_count)

    async def subscribe(self, instruments: list[str]) -> None:
        for inst in instruments:
            self._subscribed.add(inst)

    async def unsubscribe(self, instruments: list[str]) -> None:
        for inst in instruments:
            self._subscribed.discard(inst)

    async def stream(self) -> AsyncIterator[TradeEvent | OrderBookEvent | BBOEvent]:
        while self._connected:
            prev_ts: datetime | None = None
            self._loop_count += 1

            with open(self.file_path, "r") as f:
                for line in f:
                    if not self._connected:
                        return
                    line = line.strip()
                    if not line:
                        continue

                    try:
                        data = json.loads(line)
                    except json.JSONDecodeError:
                        continue

                    event = self._parse_event(data)
                    if event is None:
                        continue

                    # Track timestamps for stats
                    ts = self._get_timestamp(data)
                    if ts:
                        if self._first_timestamp is None:
                            self._first_timestamp = ts
                        self._last_timestamp = ts

                    # Apply timing if speed > 0
                    if self.speed > 0 and prev_ts is not None and ts:
                        delay = (ts - prev_ts).total_seconds() / self.speed
                        if delay > 0:
                            await asyncio.sleep(min(delay, 5.0))
                    prev_ts = ts

                    self._event_count += 1

                    # Callback for external logging/stats
                    if self.on_event:
                        try:
                            self.on_event(event)
                        except Exception as e:
                            logger.debug("on_event callback error: %s", e)

                    yield event

            # If not looping, exit after first pass
            if not self.loop:
                break

            logger.info("ReplayFeed loop %d complete, restarting...", self._loop_count)
            await self._announce_loop_restart()

        self._connected = False

    async def _announce_loop_restart(self) -> None:
        """Tell the runtime the recorded clock just jumped back to the top.

        The rewind guard downstream cannot catch every restart, because a
        recording whose first event repeats the timestamp already in the deque
        is indistinguishable from a legitimate duplicate, so the boundary is
        the only place that knows (D505 C5). The warm-up is zero: replayed
        events are as valid on the second pass as on the first, and what is
        stale is the accumulated state the reset clears.
        """
        if not self.event_bus:
            return
        now = datetime.now(timezone.utc)
        await self.event_bus.publish(FeedReconnected(warm_up_until=now, timestamp=now))

    def is_connected(self) -> bool:
        return self._connected

    def get_status(self) -> dict:
        duration_sec = 0.0
        if self._first_timestamp and self._last_timestamp:
            duration_sec = (self._last_timestamp - self._first_timestamp).total_seconds()
        return {
            "state": "STREAMING" if self._connected else "DISCONNECTED",
            "connected": self._connected,
            "warming_up": False,
            "feed_type": "replay",
            "file": str(self.file_path),
            "speed": self.speed,
            "loop": self.loop,
            "events_replayed": self._event_count,
            "loop_count": self._loop_count,
            "duration_seconds": duration_sec,
        }

    def _parse_event(self, data: dict) -> TradeEvent | OrderBookEvent | BBOEvent | None:
        event_type = data.get("type", "").lower()
        try:
            ts = self._get_timestamp(data) or datetime.now(timezone.utc)

            if event_type == "trade":
                return TradeEvent(
                    instrument=data["instrument"],
                    exchange_timestamp=ts,
                    price=float(data["price"]),
                    volume=int(data["volume"]),
                    side=Side(data.get("side", "BUY")),
                    trade_id=data.get("trade_id") or str(uuid.uuid4()),
                )
            if event_type == "order_book":
                return OrderBookEvent(
                    instrument=data["instrument"],
                    timestamp=ts,
                    order_id=data["order_id"],
                    action=data["action"],
                    side=data["side"],
                    price=float(data["price"]),
                    size=int(data["size"]),
                )
            if event_type == "bbo":
                return BBOEvent(
                    instrument=data["instrument"],
                    timestamp=ts,
                    bid=float(data["bid"]),
                    bid_size=int(data["bid_size"]),
                    ask=float(data["ask"]),
                    ask_size=int(data["ask_size"]),
                )
        except (KeyError, ValueError) as e:
            logger.debug("Skipping malformed replay event: %s", e)
        return None

    @staticmethod
    def _get_timestamp(data: dict) -> datetime | None:
        ts_str = data.get("timestamp") or data.get("exchange_timestamp")
        if ts_str:
            try:
                ts = datetime.fromisoformat(ts_str)
            except (ValueError, TypeError):
                return None
            # A recording written without an offset parses naive, and a naive
            # .timestamp() resolves against the LOCAL zone (D490 F10).
            return ts if ts.tzinfo is not None else ts.replace(tzinfo=timezone.utc)
        return None
