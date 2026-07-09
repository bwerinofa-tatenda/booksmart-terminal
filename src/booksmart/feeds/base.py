"""Abstract feed interface that all market data feeds implement."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import AsyncIterator

from ..core.types import BBOEvent, OrderBookEvent, TradeEvent


class BaseFeed(ABC):
    """Abstract interface that all feeds implement.

    This abstraction lets us swap between:
    - RithmicFeed (live production data)
    - ReplayFeed (recorded data playback for testing)
    - SyntheticFeed (generated data for dev before account is ready)

    All indicators and the rest of the system depend ONLY on this interface,
    never on Rithmic directly. This means the entire system can be developed
    and tested end-to-end before the Rithmic account is approved.
    """

    @abstractmethod
    async def connect(self) -> None:
        """Establish connection to the data source."""
        ...

    @abstractmethod
    async def disconnect(self) -> None:
        """Gracefully shut down the feed."""
        ...

    @abstractmethod
    async def subscribe(self, instruments: list[str]) -> None:
        """Subscribe to market data for the given instruments."""
        ...

    @abstractmethod
    async def unsubscribe(self, instruments: list[str]) -> None:
        """Unsubscribe from the given instruments."""
        ...

    @abstractmethod
    def stream(self) -> AsyncIterator[TradeEvent | OrderBookEvent | BBOEvent]:
        """Yield normalised events from the feed.

        This is an async generator that yields one of:
        - TradeEvent
        - OrderBookEvent
        - BBOEvent
        """
        ...

    @abstractmethod
    def is_connected(self) -> bool:
        """Return True if the feed is currently streaming data."""
        ...

    @abstractmethod
    def get_status(self) -> dict:
        """Return a dict summarising the feed's current state (for /status)."""
        ...
