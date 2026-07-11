"""In-memory minute-bar series for the OHLCV bars suite.

Bars are keyed by their Rithmic ``marker`` epoch, which is the
**end-of-interval** label: a bar labelled 12:35:00 covers 12:34:00-12:35:00.
Live template-250 frames and history replay (templates 202/203) both use this
labelling, so the series stores markers verbatim and consumers do pure epoch
arithmetic against them.
"""

from __future__ import annotations

import time
from dataclasses import dataclass


@dataclass(frozen=True)
class Bar:
    """One 1-minute OHLCV bar; ``epoch`` is the Rithmic end-of-interval marker."""

    epoch: int
    open: float
    high: float
    low: float
    close: float
    volume: int
    bid_volume: int
    ask_volume: int
    num_trades: int


class BarSeries:
    """Epoch-keyed upsert store holding the most recent ``maxlen`` minute bars.

    Single-event-loop by design: it is mutated by the NATS bar-feed callback
    task and read by DeltaTracker on the same asyncio loop, so it is not
    thread-safe and must not be shared across threads.
    """

    def __init__(self, maxlen: int = 960) -> None:
        self._maxlen = maxlen
        self._bars: dict[int, Bar] = {}

    def upsert(self, bar: Bar) -> None:
        """Insert or overwrite the bar at ``bar.epoch``; evict oldest past maxlen."""
        self._bars[bar.epoch] = bar
        while len(self._bars) > self._maxlen:
            del self._bars[min(self._bars)]

    def latest(self) -> Bar | None:
        """The bar with the highest epoch, or None when empty."""
        if not self._bars:
            return None
        return self._bars[max(self._bars)]

    def bar_at_or_after(self, epoch: int) -> Bar | None:
        """The earliest bar whose epoch is >= ``epoch``, or None."""
        candidates = [e for e in self._bars if e >= epoch]
        if not candidates:
            return None
        return self._bars[min(candidates)]

    def coverage(self, window_seconds: int, *, now_epoch: int | None = None) -> float:
        """Fraction of minutes in the trailing window that have a bar.

        With end-of-interval labels, bars covering ``[floor(now) - W, floor(now)]``
        carry epochs in ``(floor(now) - W, floor(now)]``.
        """
        if window_seconds <= 0:
            return 0.0
        slots = window_seconds // 60
        if slots <= 0:
            return 0.0
        now = int(time.time()) if now_epoch is None else now_epoch
        floor = now - (now % 60)
        present = sum(1 for e in self._bars if floor - window_seconds < e <= floor)
        return min(1.0, present / slots)

    def bars_in_window(
        self, window_seconds: int, *, now_epoch: int | None = None
    ) -> list[Bar]:
        """Bars whose end-label epoch falls in ``(floor(now) - W, floor(now)]``,
        ascending — the same population ``coverage()`` counts."""
        now = int(time.time()) if now_epoch is None else now_epoch
        floor = now - (now % 60)
        return [
            self._bars[e]
            for e in sorted(self._bars)
            if floor - window_seconds < e <= floor
        ]

    def clear(self) -> None:
        self._bars.clear()

    def epochs(self) -> list[int]:
        """All bar epochs, sorted ascending."""
        return sorted(self._bars)

    def __len__(self) -> int:
        return len(self._bars)
