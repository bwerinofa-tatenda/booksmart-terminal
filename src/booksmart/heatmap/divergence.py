"""D21's mechanism 3: the reconstructed book against the independent quote.

STUB, standing in for the red commit only, per S7: the arms in
``tests/heatmap/test_divergence.py`` have to fail on their own assertions rather
than on an ImportError, or the red state in git history says nothing about what
the module is supposed to do.
"""

from __future__ import annotations

import time
from collections.abc import Callable


class BboDivergenceMonitor:
    """Flags a book that has drifted away from the quote and stayed there."""

    def __init__(
        self,
        order_book,
        *,
        dwell_ms: int = 100,
        drop_counts: Callable[[], tuple[int, int]] | None = None,
        monotonic: Callable[[], float] = time.monotonic,
    ) -> None:
        self._book = order_book
        self._dwell_ms = dwell_ms
        self._drop_counts = drop_counts
        self._monotonic = monotonic
        self.firings = 0
        self.suppressions = 0

    def check(self) -> int:
        """Return ``FLAG_DIVERGED`` or 0 for the sample happening now."""
        return 0
