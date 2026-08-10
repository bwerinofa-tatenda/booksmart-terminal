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

# The two tapes a bar can come from. Both reach the same series and the same
# ``minute_bars`` table, so a consumer that cares which one it is reading has to
# say so; see ``Bar.source``.
SOURCE_LIVE = "live"
SOURCE_HISTORY = "history"


@dataclass(frozen=True)
class Bar:
    """One 1-minute OHLCV bar; ``epoch`` is the Rithmic end-of-interval marker.

    ``source`` names the tape the bar arrived on, ``SOURCE_LIVE`` or
    ``SOURCE_HISTORY``. It is **required and has no default** on purpose: the
    series is fed from both, a history replay upserts healed bars straight into
    it, and a consumer that cannot tell them apart cannot choose. A default here
    would put every future construction site on one blanket policy, which is the
    defect this field exists to remove rather than a convenience.
    """

    epoch: int
    open: float
    high: float
    low: float
    close: float
    volume: int
    bid_volume: int
    ask_volume: int
    num_trades: int
    source: str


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

    def bars_between(self, start_epoch: int, end_epoch: int) -> list[Bar]:
        """Bars whose epoch lies in the inclusive range ``[start_epoch, end_epoch]``,
        ascending. Used to measure high-low range over exactly the span the returns
        provider measures displacement across (anchor bar through latest bar), so the
        two axes never describe offset populations."""
        return [
            self._bars[e]
            for e in sorted(self._bars)
            if start_epoch <= e <= end_epoch
        ]

    def clear(self) -> None:
        self._bars.clear()

    def epochs(self) -> list[int]:
        """All bar epochs, sorted ascending."""
        return sorted(self._bars)

    def __len__(self) -> int:
        return len(self._bars)
