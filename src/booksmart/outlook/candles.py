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
    ("UP", "UP"): ("BUYERS_HOLD_BOTH", "buyers hold both the {big} and the {small} candle"),
    ("DOWN", "DOWN"): ("SELLERS_HOLD_BOTH", "sellers hold both the {big} and the {small} candle"),
    ("UP", "DOWN"): ("CORRECTION_AGAINST_BUYERS", "a down {small} candle inside an up {big} candle"),
    ("DOWN", "UP"): ("CORRECTION_AGAINST_SELLERS", "an up {small} candle inside a down {big} candle"),
    ("UP", "NONE"): ("PAUSE_UNDER_BUYERS", "the {small} candle paused inside an up {big} candle"),
    ("DOWN", "NONE"): ("PAUSE_UNDER_SELLERS", "the {small} candle paused inside a down {big} candle"),
    ("NONE", "UP"): ("BUYERS_STEPPING_IN", "buyers took the {small} candle; the {big} has no side"),
    ("NONE", "DOWN"): ("SELLERS_STEPPING_IN", "sellers took the {small} candle; the {big} has no side"),
    ("NONE", "NONE"): ("NO_CONTROL", "neither the {big} nor the {small} candle has a side"),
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
