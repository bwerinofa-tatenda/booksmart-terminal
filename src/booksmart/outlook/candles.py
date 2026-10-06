"""The candle names the outlook's fact sheet reads, served by the repo's candle model."""

from __future__ import annotations

from dataclasses import dataclass

from booksmart.indicators.candles.model import (
    MIN_COVERAGE,
    flow_state,
    lean_of,
    shape_of,
    size_ratio,
)
from booksmart.indicators.candles.model import classify_candle as classify

__all__ = [
    "MIN_COVERAGE",
    "RELATION",
    "Candle",
    "classify",
    "flow_state",
    "lean_of",
    "shape_of",
    "size_ratio",
]

RELATION = {
    ("UP", "UP"): ("BUYERS_HOLD_BOTH", "buyers hold both the 4h and the 30m candle"),
    ("DOWN", "DOWN"): ("SELLERS_HOLD_BOTH", "sellers hold both the 4h and the 30m candle"),
    ("UP", "DOWN"): ("CORRECTION_AGAINST_BUYERS", "a down 30m candle inside an up 4h candle"),
    ("DOWN", "UP"): ("CORRECTION_AGAINST_SELLERS", "an up 30m candle inside a down 4h candle"),
    ("UP", "NONE"): ("PAUSE_UNDER_BUYERS", "the 30m candle paused inside an up 4h candle"),
    ("DOWN", "NONE"): ("PAUSE_UNDER_SELLERS", "the 30m candle paused inside a down 4h candle"),
    ("NONE", "UP"): ("BUYERS_STEPPING_IN", "buyers took the 30m candle; the 4h has no side"),
    ("NONE", "DOWN"): ("SELLERS_STEPPING_IN", "sellers took the 30m candle; the 4h has no side"),
    ("NONE", "NONE"): ("NO_CONTROL", "neither the 4h nor the 30m candle has a side"),
}


@dataclass(frozen=True)
class Candle:
    start: str  # exchange-clock (New York) start, "YYYY-MM-DD HH:MM"
    end: str
    open: float
    high: float
    low: float
    close: float
    volume: int
    delta: int  # buy aggressor minus sell aggressor
    bar_count: int
    expected_bars: int
