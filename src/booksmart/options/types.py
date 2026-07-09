"""Options data types for feed abstraction."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Literal


class OptionType(str, Enum):
    """Option type: call or put."""

    CALL = "CALL"
    PUT = "PUT"


@dataclass(frozen=True, slots=True)
class OptionQuote:
    """Single option quote with price, volume, OI, and optional greeks.

    Attributes:
        symbol: Option symbol (e.g., OGJ6C2800 for CME, or provider-specific)
        underlying: Underlying symbol (e.g., GC, GLD)
        strike: Strike price
        expiration: Expiration date
        option_type: CALL or PUT
        bid: Best bid price
        ask: Best ask price
        last: Last trade price (optional)
        volume: Current session volume
        open_interest: Open interest (EOD or intraday depending on provider)
        delta: Option delta (None if not provided by feed)
        gamma: Option gamma (None if not provided by feed)
        iv: Implied volatility (None if not provided by feed)
        timestamp: Quote timestamp (UTC)
        is_weekly: True for weekly-product chains, False for the monthly OG chain
    """

    symbol: str
    underlying: str
    strike: float
    expiration: datetime
    option_type: OptionType
    bid: float
    ask: float
    volume: int
    open_interest: int
    timestamp: datetime
    last: float | None = None
    delta: float | None = None
    gamma: float | None = None
    iv: float | None = None
    is_weekly: bool = False

    @property
    def mid(self) -> float:
        """Mid price from bid/ask."""
        return (self.bid + self.ask) / 2 if self.bid > 0 and self.ask > 0 else 0.0

    @property
    def is_call(self) -> bool:
        """True if this is a call option."""
        return self.option_type == OptionType.CALL

    @property
    def is_put(self) -> bool:
        """True if this is a put option."""
        return self.option_type == OptionType.PUT


@dataclass(slots=True)
class OptionsChainSnapshot:
    """Snapshot of an options chain at a point in time.

    Attributes:
        underlying: Underlying symbol
        spot_price: Current underlying price
        quotes: List of option quotes in the chain
        timestamp: Snapshot timestamp (UTC)
        provider: Data provider name (e.g., "oic", "rithmic")
        spot_source: Provenance of ``spot_price`` — "live" (fresh futures BBO),
            "stale" (last BBO older than the staleness window), or "fallback"
            (hard-coded default used before any live BBO). The engine only runs
            the pipeline when this is "live".
    """

    underlying: str
    spot_price: float
    quotes: list[OptionQuote]
    timestamp: datetime
    provider: str
    spot_source: Literal["live", "stale", "fallback"] = "live"

    @property
    def calls(self) -> list[OptionQuote]:
        """All call options in the chain."""
        return [q for q in self.quotes if q.is_call]

    @property
    def puts(self) -> list[OptionQuote]:
        """All put options in the chain."""
        return [q for q in self.quotes if q.is_put]

    @property
    def expirations(self) -> list[datetime]:
        """Unique expiration dates in the chain, sorted."""
        return sorted(set(q.expiration for q in self.quotes))

    @property
    def strikes(self) -> list[float]:
        """Unique strike prices in the chain, sorted."""
        return sorted(set(q.strike for q in self.quotes))


@dataclass(slots=True)
class FeedStatus:
    """Status information for an options feed.

    Attributes:
        connected: Whether the feed is connected
        streaming: Whether the feed is actively streaming (vs polling)
        market_open: Whether the market is currently open
        last_update: Timestamp of last data update
        provider: Provider name
        error: Last error message if any
    """

    connected: bool
    streaming: bool
    market_open: bool
    last_update: datetime | None
    provider: str
    error: str | None = None
