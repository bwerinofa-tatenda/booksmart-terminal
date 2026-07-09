"""Abstract options feed interface that all options data providers implement."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import AsyncIterator

from ..types import FeedStatus, OptionsChainSnapshot


class BaseOptionsFeed(ABC):
    """Abstract interface for options data feeds.

    This abstraction enables provider switching between:
    - OICOptionsFeed (iVolatility/OIC — delayed snapshots, provides greeks)
    - RithmicOptionsFeed (CME — real-time streaming, compute greeks client-side)
    - ReplayOptionsFeed (recorded data playback for testing)

    Scheduling is feed-specific:
    - OIC: Internal 20-min polling timer, is_streaming() returns False
    - Rithmic: Continuous streaming, is_streaming() returns True
    - Each feed implements is_market_open() based on its underlying's hours
    """

    @abstractmethod
    async def connect(self) -> None:
        """Establish connection to the data source.

        For OIC: Validates credentials and prepares for API calls.
        For Rithmic: Opens WebSocket connection and authenticates.
        """
        ...

    @abstractmethod
    async def disconnect(self) -> None:
        """Gracefully shut down the feed and release resources."""
        ...

    @abstractmethod
    async def fetch_chain(self, underlying: str) -> OptionsChainSnapshot | None:
        """Fetch a complete options chain snapshot for the underlying.

        Args:
            underlying: The underlying symbol (e.g., "GC" for gold futures, "GLD" for ETF)

        Returns:
            OptionsChainSnapshot with all available strikes and expirations,
            or None if fetch failed.

        Note:
            For streaming feeds (Rithmic), this returns the latest cached snapshot.
            For polling feeds (OIC), this triggers an API call.
        """
        ...

    @abstractmethod
    async def subscribe_chain(self, underlying: str) -> None:
        """Subscribe to options chain updates for the underlying.

        Args:
            underlying: The underlying symbol to subscribe to

        For streaming feeds (Rithmic): Initiates real-time subscription.
        For polling feeds (OIC): Starts internal polling timer.
        """
        ...

    @abstractmethod
    def stream(self) -> AsyncIterator[OptionsChainSnapshot]:
        """Yield options chain snapshots as they become available.

        This is an async generator that yields OptionsChainSnapshot objects.

        For streaming feeds (Rithmic): Yields on each market data update.
        For polling feeds (OIC): Yields after each polling interval.

        Yields:
            OptionsChainSnapshot with updated options data
        """
        ...

    @abstractmethod
    def provides_greeks(self) -> bool:
        """Return True if this feed provides delta/gamma/IV directly.

        OIC/iVolatility: True (greeks included in API response)
        Rithmic/CME: False (must compute via GreeksCalculator)
        """
        ...

    @abstractmethod
    def is_streaming(self) -> bool:
        """Return True if this feed provides real-time streaming data.

        OIC: False (20-min polling intervals)
        Rithmic: True (continuous streaming)
        """
        ...

    @abstractmethod
    def is_market_open(self) -> bool:
        """Return True if the underlying market is currently open.

        Each feed implements based on its underlying's trading hours:
        - OIC (GLD): Equity hours 09:30-16:00 ET, weekdays only
        - Rithmic (GC): Futures hours ~23 hrs/day Sun-Fri

        Must be DST-aware using ZoneInfo("America/New_York").
        """
        ...

    @abstractmethod
    def get_status(self) -> FeedStatus:
        """Return current feed status for monitoring/health checks."""
        ...
