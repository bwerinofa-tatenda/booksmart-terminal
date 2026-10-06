"""D21's mechanism 3: the reconstructed book against the independent quote.

The other two mechanisms count messages that arrived and were then dropped, so
neither can see a loss where nothing arrives at all. The one real loss event on
record is a NATS restart, 51,750.8 ms of a book drifting away from the tape with
all three of D12's counters reading clean. What separates that from health is
that ``rithmic.bbo`` keeps arriving on its own subject and stops agreeing with
what ``rithmic.mbp`` let us rebuild.

Two numbers here are not the ones D21's body carries. The dwell is **100 ms**,
ruled 2026-08-14, superseding the 750 that paragraph still states. And the
suppression is M8's, on two counters rather than one: past the queue's quote
limit most incoming quotes are shed, while an MBP is still enqueued (at the bound,
by evicting the oldest event), so the book stays current while the quote goes stale and
the monitor's false-positive mode is precisely the moment of maximum load.

Sampled at the column cadence rather than per BBO event, per D21. At 50 ms the
dwell is two samples, so nothing is lost by not watching every quote, and there
is no second task to own.
"""

from __future__ import annotations

import time
from collections.abc import Callable

from .column import FLAG_DIVERGED


class BboDivergenceMonitor:
    """Flags a book that has drifted away from the quote and stayed there.

    ``drop_counts`` returns M8's pair, ``(mbp_dropped_from_queue,
    bbo_queue_overflow)``, read fresh on every sample. It is optional so the
    monitor stays testable and so a feed that exposes neither counter, which is
    every feed except NatsFeed, simply never suppresses.
    """

    def __init__(
        self,
        order_book,
        *,
        dwell_ms: int = 100,
        drop_counts: Callable[[], tuple[int, int]] | None = None,
        monotonic: Callable[[], float] = time.monotonic,
    ) -> None:
        # Public because a monitor is a diagnostic object: an operator reading
        # firings wants the dwell that produced them, and the wiring test has
        # no other way to see which book this is watching.
        self.book = order_book
        self.dwell_ms = dwell_ms
        self.drop_counts = drop_counts
        self._monotonic = monotonic

        self._since_ms: int | None = None
        self._last_counts: tuple[int, ...] | None = None
        # Episode-scoped, so one 51 second event counts once. Reset by
        # agreement or by a missed observation, either of which ends an
        # episode. D532.
        self._counted_firing = False
        self._counted_suppression = False

        # D21: the false-positive rate has to be observable in production
        # rather than inferred from a table, and a suppression that left no
        # trace would make M8 itself unfalsifiable.
        self.firings = 0
        self.suppressions = 0
        # Episodes cut short because the sampler never took the slot. Read by
        # tests only: nothing in src reads it, so stage 1 is measured off the
        # heatmap_columns flag rate instead. D532.
        self.gaps = 0

    def check(self) -> int:
        """Return ``FLAG_DIVERGED`` or 0 for the sample happening now."""
        # First, and unconditionally: the counters have to be read on every
        # sample or a rise that lands while the book agrees is invisible, and
        # the next disagreement then reads it as a fresh rise.
        rising = self._counters_rising()

        quote = self.book.get_bbo()
        bid, ask = self.book.best_bid_ask()
        if not _comparable(quote, bid, ask):
            # No quote, or a side the book has not filled, is no evidence
            # either way. UNSEEDED and UNCONFIRMED already carry that state.
            self._end_episode()
            return 0

        if quote.bid == bid and quote.ask == ask:
            self._end_episode()
            return 0

        now_ms = round(self._monotonic() * 1000)
        if self._since_ms is None:
            self._since_ms = now_ms
        if now_ms - self._since_ms < self.dwell_ms:
            # The dwell is the whole mechanism. A healthy 900 seconds of NQ
            # carries about 10,200 disagreements that resolve inside 466 ms,
            # because a quote update and a book update are two messages.
            return 0

        if rising:
            if not self._counted_suppression:
                self.suppressions += 1
                self._counted_suppression = True
            return 0

        if not self._counted_firing:
            self.firings += 1
            self._counted_firing = True
        return FLAG_DIVERGED

    def observation_missed(self) -> None:
        """End the open episode because a slot was never sampled.

        The flag claims disagreement at EVERY observation across the dwell. A
        skipped slot was never observed, so it cannot extend that claim, and
        carrying the episode across it lets unobserved time count toward the
        dwell. This is not ``check()``: the book at that instant was never
        read, so checking now would date the current book to a missed stamp.

        ``_last_counts`` is deliberately left alone, so the next ``check()``
        compares across the gap and M8 still suppresses a rise that happened
        during it.
        """
        if self._since_ms is not None:
            self.gaps += 1
        self._end_episode()

    def _counters_rising(self) -> bool:
        """M8, read per key and never in aggregate.

        Nothing before the first sample can be a rise: there is no earlier
        read to compare against, so a counter that was already high when the
        process started must not suppress the first episode of the day.
        """
        if self.drop_counts is None:
            return False
        counts = tuple(self.drop_counts())
        previous, self._last_counts = self._last_counts, counts
        if previous is None:
            return False
        # strict: a reader that changed shape between samples would otherwise
        # compare the keys it still has and drop the rest silently, and dropping
        # the BBO key is the exact case M8 exists for.
        return any(new > old for new, old in zip(counts, previous, strict=True))

    def _end_episode(self) -> None:
        """Agreement or a missed observation ends one, so it clears all three."""
        self._since_ms = None
        self._counted_firing = False
        self._counted_suppression = False


def _comparable(quote, bid: float | None, ask: float | None) -> bool:
    """Both sides present on both readings.

    ``BBO(bid=0.0)`` is how an unpopulated side arrives rather than a price of
    zero, which is the same reading ``ColumnSampler._resolve_mid`` takes.
    """
    return (
        quote is not None
        and quote.bid > 0
        and quote.ask > 0
        and bid is not None
        and ask is not None
    )
