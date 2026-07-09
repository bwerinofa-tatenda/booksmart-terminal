from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from booksmart.core.types import Side, SignalHorizon


@dataclass(frozen=True)
class LargeTradeAlert:
    instrument: str
    alert_timestamp: datetime
    threshold_contracts: int
    trade_volume: int
    side: Side
    price: float
    trade_id: str = ""
    signal_horizon: SignalHorizon = SignalHorizon.SESSION
    meta_order_volume: int = 0
    meta_order_prints: int = 0
    meta_order_duration_seconds: float = 0.0
    meta_order_concentration: float = 0.0


@dataclass(frozen=True)
class LargeTradeFollowThroughAlert:
    instrument: str
    side: Side
    stage: str
    window_start: datetime
    window_end: datetime
    triggered_at: datetime
    threshold: int
    volume_total: int
    opposite_volume_total: int
    net_volume: int
    contributing_trades: int
    originating_trade_id: str
    signal_horizon: SignalHorizon = SignalHorizon.SESSION
    window_seconds: float = 60.0
