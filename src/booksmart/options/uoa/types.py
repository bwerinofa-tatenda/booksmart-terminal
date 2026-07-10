"""UOA (Unusual Options Activity) event types and enums."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class UOASignalType(str, Enum):
    """Type of unusual options activity signal."""

    VOLUME_SPIKE = "VOLUME_SPIKE"
    BLOCK_TRADE = "BLOCK_TRADE"
    SHORT_DATED_OTM = "SHORT_DATED_OTM"
    SKEW_SHIFT = "SKEW_SHIFT"


class Severity(str, Enum):
    """Severity level for UOA events."""

    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    EXTREME = "EXTREME"


class Moneyness(str, Enum):
    """Option moneyness classification."""

    ITM = "ITM"
    ATM = "ATM"
    OTM = "OTM"


class TradeSide(str, Enum):
    """Inferred trade side."""

    BUY = "BUY"
    SELL = "SELL"
    UNKNOWN = "UNKNOWN"


class OptionSide(str, Enum):
    """Option type: call or put."""

    CALL = "CALL"
    PUT = "PUT"


@dataclass(slots=True)
class UOAEvent:
    """Unusual Options Activity event.

    Emitted when unusual activity is detected in options trading.

    Attributes:
        timestamp: When the event was detected
        symbol: Option symbol (e.g., OGJ6C2800)
        underlying: Underlying symbol (e.g., GC)
        strike: Strike price
        expiry: Expiration date
        option_type: CALL or PUT
        signal_type: Type of UOA signal detected
        volume: Current session volume
        open_interest: Open interest
        volume_oi_ratio: Volume / Open Interest ratio
        volume_vs_adv: Volume as multiple of ADV (e.g., 5.0 = 5x ADV)
        delta: Option delta (absolute value)
        premium: Total premium in dollars
        trade_side: Inferred trade direction
        dte: Days to expiration
        moneyness: ITM/ATM/OTM classification
        severity: Signal severity level
    """

    timestamp: datetime
    symbol: str
    underlying: str
    strike: float
    expiry: datetime
    option_type: OptionSide
    signal_type: UOASignalType
    volume: int
    open_interest: int
    volume_oi_ratio: float
    volume_vs_adv: float
    delta: float
    premium: float
    trade_side: TradeSide
    dte: int
    moneyness: Moneyness
    severity: Severity
    # Provenance of the originating tape print (synthesized once by the feed as
    # "{symbol}:{ssboe}:{usecs}") and a per-(ts,symbol,signal_type) disambiguator
    # so colliding events at the same instant persist as distinct rows.
    source_trade_id: str | None = None
    event_seq: int = 0


@dataclass(slots=True)
class OptionTrade:
    """Single option trade for UOA processing.

    Attributes:
        timestamp: Trade timestamp
        symbol: Option symbol
        underlying: Underlying symbol
        strike: Strike price
        expiry: Expiration date
        option_type: CALL or PUT
        price: Trade price
        size: Number of contracts
        exchange: Exchange where trade occurred
        delta: Option delta (if available)
        bid: Best bid at time of trade
        ask: Best ask at time of trade
        aggressor: Exchange-reported aggressor side (if available)
        underlying_price: Underlying futures price at trade time, if known
        contract_multiplier: Dollars-per-point of the option contract, set by the
            feed from the product spec (GC 100, ES 50, NQ 20). Default 100 keeps
            the GC/OIC path byte-identical.
    """

    timestamp: datetime
    symbol: str
    underlying: str
    strike: float
    expiry: datetime
    option_type: OptionSide
    price: float
    size: int
    exchange: str
    delta: float | None = None
    bid: float | None = None
    ask: float | None = None
    aggressor: TradeSide | None = None
    underlying_price: float | None = None
    # Tape-print identity synthesized once by the feed ("{symbol}:{ssboe}:{usecs}").
    source_trade_id: str | None = None
    # Contract multiplier ($/point) — spec-set by the feed; default 100 = GC byte-identical.
    contract_multiplier: int = 100

    @property
    def premium(self) -> float:
        """Total premium in dollars (price * size * contract_multiplier)."""
        return self.price * self.size * self.contract_multiplier

    @property
    def trade_side(self) -> TradeSide:
        """Return the exchange aggressor when known, else infer from bid/ask."""
        if self.aggressor is not None:
            return self.aggressor
        if self.bid is None or self.ask is None:
            return TradeSide.UNKNOWN
        mid = (self.bid + self.ask) / 2
        if self.price >= self.ask:
            return TradeSide.BUY
        elif self.price <= self.bid:
            return TradeSide.SELL
        elif self.price > mid:
            return TradeSide.BUY
        elif self.price < mid:
            return TradeSide.SELL
        return TradeSide.UNKNOWN


@dataclass(slots=True)
class UOASummary:
    """Session summary of unusual options activity.

    Used for market brief generation.

    Attributes:
        timestamp: Summary generation time
        underlying: Underlying symbol
        total_events: Total UOA events in session
        events_by_type: Count per signal type
        events_by_severity: Count per severity level
        top_events: Most significant events (sorted by severity/premium)
        net_call_premium: Net call premium (buys - sells)
        net_put_premium: Net put premium (buys - sells)
        call_put_ratio: Call volume / Put volume
        largest_block: Largest single block trade
    """

    timestamp: datetime
    underlying: str
    total_events: int = 0
    events_by_type: dict[UOASignalType, int] = field(default_factory=dict)
    events_by_severity: dict[Severity, int] = field(default_factory=dict)
    top_events: list[UOAEvent] = field(default_factory=list)
    net_call_premium: float = 0.0
    net_put_premium: float = 0.0
    call_put_ratio: float = 1.0
    largest_block: UOAEvent | None = None
