"""Shared fixtures for integration tests."""

from __future__ import annotations

import asyncio
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any, Callable

import pytest

from booksmart.core.event_bus import EventBus
from booksmart.core.types import (
    AbsorptionEvent,
    BBOEvent,
    DeltaUpdate,
    LiquidityKeyLevelEvent,
    LiquidityMarkerEvent,
    OrderBookEvent,
    ProgramDetectionEvent,
    TradeEvent,
    SVIAlert,
    SVIUpdate,
)
from booksmart.feeds.base import BaseFeed
from booksmart.feeds.rithmic.order_book import OrderBook


# Event types we expect indicators to publish
INDICATOR_EVENT_TYPES = [
    AbsorptionEvent,
    DeltaUpdate,
    ProgramDetectionEvent,
    LiquidityMarkerEvent,
    LiquidityKeyLevelEvent,
    SVIUpdate,
    SVIAlert,
]


@dataclass
class EventCapture:
    """Captures all events published to the EventBus for verification."""

    events: dict[type, list[Any]] = field(default_factory=lambda: defaultdict(list))
    _subscribed: bool = False

    def subscribe_all(self, event_bus: EventBus) -> None:
        """Subscribe to all indicator event types."""
        if self._subscribed:
            return
        for event_type in INDICATOR_EVENT_TYPES:
            event_bus.subscribe(event_type, self._make_handler(event_type))
        self._subscribed = True

    def _make_handler(self, event_type: type) -> Callable:
        """Create a handler that captures events of a specific type."""

        def handler(event: Any) -> None:
            self.events[event_type].append(event)

        return handler

    def get_counts(self) -> dict[str, int]:
        """Return count of each event type captured."""
        return {et.__name__: len(evts) for et, evts in self.events.items()}

    def get_types_fired(self) -> set[str]:
        """Return set of event type names that fired at least once."""
        return {et.__name__ for et, evts in self.events.items() if evts}

    def clear(self) -> None:
        """Clear all captured events."""
        self.events.clear()


@pytest.fixture
def event_bus() -> EventBus:
    """Fresh EventBus for each test."""
    return EventBus()


@pytest.fixture
def event_capture() -> EventCapture:
    """Fresh EventCapture for each test."""
    return EventCapture()


@pytest.fixture
def order_book() -> OrderBook:
    """Fresh OrderBook for each test."""
    return OrderBook()


@pytest.fixture
def indicators(event_bus: EventBus, order_book: OrderBook):
    """Initialize all indicators with the given EventBus."""
    from booksmart.indicators.absorption.detector import AbsorptionDetector
    from booksmart.indicators.buysell_program.detection_manager import DetectionManager
    from booksmart.indicators.delta.tracker import DeltaTracker
    from booksmart.indicators.liquidity.config import HeatmapConfig
    from booksmart.indicators.liquidity.heatmap import LiquidityHeatmap
    from booksmart.indicators.svi.tracker import SVITracker

    return {
        "absorption": AbsorptionDetector(event_bus, order_book=order_book),
        "delta": DeltaTracker(event_bus),
        "programs": DetectionManager(event_bus),
        "heatmap": LiquidityHeatmap(event_bus, HeatmapConfig.for_gold(), instrument="GCM5"),
        "svi": SVITracker(event_bus),
    }


async def run_feed_loop(
    feed: BaseFeed,
    indicators: dict,
    order_book: OrderBook,
    duration_seconds: float = 60.0,
    max_events: int | None = None,
) -> tuple[int, dict[str, int]]:
    """Run the main feed processing loop for a specified duration.

    Returns tuple of (total_events, event_type_counts).
    """
    await feed.connect()
    await feed.subscribe(["GCM5:COMEX"])

    event_count = 0
    event_type_counts: dict[str, int] = {"TradeEvent": 0, "BBOEvent": 0, "OrderBookEvent": 0}
    last_detection_second = 0
    start_time = asyncio.get_event_loop().time()

    absorption = indicators["absorption"]
    delta = indicators["delta"]
    programs = indicators["programs"]
    heatmap = indicators["heatmap"]
    svi = indicators["svi"]

    try:
        async for event in feed.stream():
            event_count += 1

            # Check duration limit
            elapsed = asyncio.get_event_loop().time() - start_time
            if elapsed >= duration_seconds:
                break

            # Check event limit
            if max_events and event_count >= max_events:
                break

            # Route events to indicators (mirrors main.py:302-336)
            if isinstance(event, TradeEvent):
                event_type_counts["TradeEvent"] += 1
                await absorption.on_trade(event)
                await delta.on_trade(event)
                programs.on_trade(event)
                await svi.on_trade(event)

                # Check buy/sell program detection every second
                second = int(event.exchange_timestamp.timestamp())
                if second != last_detection_second:
                    programs.check_detection(event.instrument, event.exchange_timestamp)
                    last_detection_second = second

            elif isinstance(event, BBOEvent):
                event_type_counts["BBOEvent"] += 1
                order_book.update_bbo(event)
                programs.on_bbo_update(event.bid, event.bid_size, event.ask, event.ask_size)

            elif isinstance(event, OrderBookEvent):
                event_type_counts["OrderBookEvent"] += 1
                # For non-Rithmic feeds, process MBO event here
                order_book.process_mbo_event(event)
                heatmap.on_mbo_event(event.action)
                heatmap.on_book_update(order_book)

    finally:
        await feed.disconnect()

    return event_count, event_type_counts
