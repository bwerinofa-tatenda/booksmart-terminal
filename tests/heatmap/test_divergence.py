"""Step 2.4b red: D21's mechanism 3, the only one that catches a silent loss.

D12's three counters all count messages that arrived and were then dropped. The
one real loss event on record is a NATS restart, where the messages never arrive
at all, so every counter reads clean through 51.75 seconds of a book drifting
away from the tape. What separates that state from a healthy one is the
independent quote: ``rithmic.bbo`` keeps arriving and stops agreeing with the
book we reconstructed from ``rithmic.mbp``.

Two rulings bind this file and neither is the number in D21's own heading.
``dwell_ms`` is **100**, ruled 2026-08-14, superseding the 750 that D21's body
still carries. And M8 suppresses the flag while either drop counter is rising,
because queue overflow sheds the QUOTE and keeps the BOOK, so the monitor's
false-positive mode is exactly the moment of maximum load.
"""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from booksmart.core.types import BBO
from booksmart.feeds.rithmic.order_book import OrderBook
from booksmart.heatmap.column import FLAG_DIVERGED, decode_column
from booksmart.heatmap.divergence import BboDivergenceMonitor

_MBP_SNAPSHOT = 3


class _Clock:
    """Monotonic seconds the test advances by hand."""

    def __init__(self, start: float = 1000.0) -> None:
        self.now = start

    def monotonic(self) -> float:
        return self.now

    def advance_ms(self, ms: float) -> None:
        self.now += ms / 1000.0


class _StubBook:
    """The two reads D21 allows, and a third that must never be called."""

    def __init__(self, *, bbo: BBO | None, bid: float | None, ask: float | None) -> None:
        self.bbo = bbo
        self.bid = bid
        self.ask = ask

    def get_bbo(self) -> BBO | None:
        return self.bbo

    def best_bid_ask(self) -> tuple[float | None, float | None]:
        return self.bid, self.ask

    def get_depth(self, n_levels: int = 10) -> dict:
        raise AssertionError("get_depth sorts both whole sides; D21 forbids it here")


def _bbo(bid: float, ask: float) -> BBO:
    return BBO(
        bid=bid,
        bid_size=1,
        ask=ask,
        ask_size=1,
        timestamp=datetime(2026, 8, 21, tzinfo=timezone.utc),
    )


def _disagreeing_book() -> _StubBook:
    """The quote says 100.0 / 100.1; the book we rebuilt says 99.9 / 100.1."""
    return _StubBook(bbo=_bbo(100.0, 100.1), bid=99.9, ask=100.1)


def _agreeing_book() -> _StubBook:
    return _StubBook(bbo=_bbo(100.0, 100.1), bid=100.0, ask=100.1)


def _monitor(book, clock: _Clock, **kwargs) -> BboDivergenceMonitor:
    kwargs.setdefault("dwell_ms", 100)
    return BboDivergenceMonitor(book, monotonic=clock.monotonic, **kwargs)



def test_a_disagreement_held_past_the_dwell_sets_diverged() -> None:
    clock = _Clock()
    monitor = _monitor(_disagreeing_book(), clock)

    assert monitor.check() == 0
    clock.advance_ms(100)

    assert monitor.check() == FLAG_DIVERGED


def test_a_disagreement_held_under_the_dwell_does_not() -> None:
    """The dwell is the whole mechanism. Without it every quote update that

    lands between two book updates is a one-sample disagreement, and D21's own
    measurement is that a healthy 900 seconds of NQ carries about 10,200 of
    them.
    """
    clock = _Clock()
    monitor = _monitor(_disagreeing_book(), clock)

    assert monitor.check() == 0
    clock.advance_ms(50)
    assert monitor.check() == 0
    clock.advance_ms(49)

    assert monitor.check() == 0


def test_agreement_restarts_the_dwell_clock() -> None:
    """A disagreement that resolves does not bank its time toward the next one."""
    clock = _Clock()
    book = _disagreeing_book()
    monitor = _monitor(book, clock)

    assert monitor.check() == 0
    clock.advance_ms(90)
    book.bid = 100.0  # the book caught up, 10 ms short of the dwell
    assert monitor.check() == 0

    clock.advance_ms(90)
    book.bid = 99.9  # and fell behind again
    assert monitor.check() == 0
    clock.advance_ms(90)

    assert monitor.check() == 0


def test_a_missed_observation_ends_the_open_episode() -> None:
    clock = _Clock()
    monitor = _monitor(_disagreeing_book(), clock)

    assert monitor.check() == 0
    monitor.observation_missed()
    clock.advance_ms(100)

    assert monitor.check() == 0
    assert monitor.gaps == 1


def test_a_missed_observation_delays_the_flag_rather_than_disabling_it() -> None:
    clock = _Clock()
    monitor = _monitor(_disagreeing_book(), clock)

    assert monitor.check() == 0
    monitor.observation_missed()
    clock.advance_ms(100)
    assert monitor.check() == 0
    clock.advance_ms(100)

    assert monitor.check() == FLAG_DIVERGED
    assert monitor.firings == 1


def test_a_missed_observation_with_no_open_episode_is_not_a_gap() -> None:
    """gaps counts episodes cut short, not slots skipped.

    Without the guard it becomes a count of skipped slots, which on a 50 ms
    cadence is a different quantity by orders of magnitude.
    """
    monitor = _monitor(_agreeing_book(), _Clock())

    assert monitor.check() == 0
    monitor.observation_missed()

    assert monitor.gaps == 0, "a skip with nothing open cut no episode short"


def test_a_gap_splits_one_event_into_two_counted_firings() -> None:
    """Stage 1 redefined firings: it counted divergence EVENTS and now counts
    observed-contiguous RUNS within one.

    One unbroken disagreement is a single firing normally and two if a slot
    was skipped in the middle. That is intended - the run after the gap is a
    genuinely separate claim about observed time - but nothing else in the
    suite crosses a gap with the counter, and a partial clear that left
    _counted_firing set would silently keep the count at one. D532.
    """
    clock = _Clock()
    monitor = _monitor(_disagreeing_book(), clock)

    assert monitor.check() == 0
    clock.advance_ms(100)
    assert monitor.check() == FLAG_DIVERGED
    assert monitor.firings == 1

    monitor.observation_missed()

    assert monitor.check() == 0
    clock.advance_ms(100)
    assert monitor.check() == FLAG_DIVERGED
    assert monitor.firings == 2, "the run after the gap was not counted"


# -- M8's suppression ----------------------------------------------------


class _Counters:
    """M8's two keys, read per sample as a pair."""

    def __init__(self, mbp: int = 0, bbo: int = 0) -> None:
        self.mbp = mbp
        self.bbo = bbo

    def __call__(self) -> tuple[int, int]:
        return self.mbp, self.bbo


def test_a_rising_mbp_queue_drop_suppresses_the_flag() -> None:
    """``_dropped_from_queue_by_type["mbp"]`` rising says the book may be corrupt."""
    clock = _Clock()
    counters = _Counters()
    monitor = _monitor(_disagreeing_book(), clock, drop_counts=counters)

    assert monitor.check() == 0
    clock.advance_ms(100)
    counters.mbp += 1

    assert monitor.check() == 0


def test_a_rising_bbo_overflow_drop_suppresses_the_flag_on_its_own() -> None:
    """The asymmetry D21 states by name, and Risk 6 had backwards.

    A burst that sheds quotes without evicting a queued MBP moves the BBO
    counter and leaves the MBP counter flat. That is the case that actually
    causes the false positive, because the shed quote is what goes stale, so
    suppressing on the MBP counter alone would miss it entirely.
    """
    clock = _Clock()
    counters = _Counters()
    monitor = _monitor(_disagreeing_book(), clock, drop_counts=counters)

    assert monitor.check() == 0
    clock.advance_ms(100)
    counters.bbo += 1

    assert monitor.check() == 0
    assert counters.mbp == 0


def test_flat_counters_do_not_suppress() -> None:
    """The positive control, built from arm 1's assertion with M8 wired.

    It is not arm 1 with the counters loosened away: the reader is attached and
    returning real numbers, and the only difference is that nothing is rising.
    Without this, a monitor that suppressed unconditionally would pass every
    suppression arm above.
    """
    clock = _Clock()
    counters = _Counters(mbp=7, bbo=3)
    monitor = _monitor(_disagreeing_book(), clock, drop_counts=counters)

    assert monitor.check() == 0
    clock.advance_ms(100)

    assert monitor.check() == FLAG_DIVERGED


def test_a_counter_that_was_already_high_at_construction_is_not_rising() -> None:
    """Nothing before the first sample can be a rise; there is no earlier read."""
    clock = _Clock()
    counters = _Counters(mbp=41_000, bbo=900)
    monitor = _monitor(_disagreeing_book(), clock, drop_counts=counters)

    assert monitor.check() == 0
    clock.advance_ms(100)

    assert monitor.check() == FLAG_DIVERGED


def test_a_burst_that_ends_before_the_dwell_does_not_suppress() -> None:
    """The counters are read on every sample, including the ones that return

    early under the dwell. A reader that only looked when it was about to fire
    would compare against a snapshot from several samples back and suppress a
    burst that was already over by the time the dwell elapsed.
    """
    clock = _Clock()
    counters = _Counters()
    monitor = _monitor(_disagreeing_book(), clock, drop_counts=counters)

    assert monitor.check() == 0
    counters.bbo += 1  # a burst that lands inside the dwell
    clock.advance_ms(50)
    assert monitor.check() == 0  # under the dwell, and the rise is consumed here
    clock.advance_ms(50)

    assert monitor.check() == FLAG_DIVERGED


def test_suppression_lifts_once_the_counters_settle() -> None:
    """Suppression tracks the rise, not the episode. A load spike that passes

    while the book is still wrong must not hide the divergence for as long as
    the disagreement happens to last.
    """
    clock = _Clock()
    counters = _Counters()
    monitor = _monitor(_disagreeing_book(), clock, drop_counts=counters)

    assert monitor.check() == 0
    clock.advance_ms(100)
    counters.bbo += 5
    assert monitor.check() == 0

    clock.advance_ms(50)

    assert monitor.check() == FLAG_DIVERGED


# -- what it counts ------------------------------------------------------


def test_it_counts_episodes_not_samples() -> None:
    """§40.5 wants the false-positive RATE observable in production.

    A rate needs episodes. At 50 ms a single 51.75 second event is 1,035
    samples, so a per-sample counter reports the length of one event as though
    it were a thousand of them.
    """
    clock = _Clock()
    book = _disagreeing_book()
    monitor = _monitor(book, clock)

    monitor.check()
    for _ in range(5):
        clock.advance_ms(100)
        assert monitor.check() == FLAG_DIVERGED
    assert monitor.firings == 1

    book.bid = 100.0
    clock.advance_ms(50)
    assert monitor.check() == 0
    book.bid = 99.9
    assert monitor.check() == 0
    clock.advance_ms(100)
    assert monitor.check() == FLAG_DIVERGED

    assert monitor.firings == 2


def test_a_suppressed_episode_is_counted_and_not_fired() -> None:
    """D21: the suppression itself is recorded. A silent suppression would make

    M8 unfalsifiable in production, which is the same defect D12's counters
    exist to avoid.
    """
    clock = _Clock()
    counters = _Counters()
    monitor = _monitor(_disagreeing_book(), clock, drop_counts=counters)

    assert monitor.check() == 0
    clock.advance_ms(100)
    counters.mbp += 1
    assert monitor.check() == 0

    # The load keeps climbing sample after sample, inside one episode. A
    # per-sample count would report a single 250 ms squeeze as six of them,
    # which is the same defect the firing counter avoids for the same reason.
    for _ in range(5):
        clock.advance_ms(50)
        counters.mbp += 1
        assert monitor.check() == 0

    assert monitor.suppressions == 1
    assert monitor.firings == 0


# -- the reads it is allowed to make -------------------------------------


def test_a_missing_quote_is_not_a_divergence() -> None:
    """No quote is no evidence. UNSEEDED already says the book is not trusted."""
    clock = _Clock()
    monitor = _monitor(_StubBook(bbo=None, bid=99.9, ask=100.1), clock)

    assert monitor.check() == 0
    clock.advance_ms(1000)

    assert monitor.check() == 0


def test_an_empty_book_side_is_not_a_divergence() -> None:
    clock = _Clock()
    monitor = _monitor(_StubBook(bbo=_bbo(100.0, 100.1), bid=None, ask=100.1), clock)

    assert monitor.check() == 0
    clock.advance_ms(1000)

    assert monitor.check() == 0


def test_a_zeroed_quote_side_is_not_a_divergence() -> None:
    """``BBO(bid=0.0)`` is how an unpopulated side arrives, not a price of zero.

    ``_resolve_mid`` in the sampler already reads it that way, so a monitor that
    compared it numerically would flag every book on the far side of a reset.
    """
    clock = _Clock()
    monitor = _monitor(_StubBook(bbo=_bbo(0.0, 100.1), bid=100.0, ask=100.1), clock)

    assert monitor.check() == 0
    clock.advance_ms(1000)

    assert monitor.check() == 0


def test_it_reads_the_touch_without_sorting_the_book() -> None:
    """A council minor: ``get_depth(1)`` sorts both whole sides to take one level.

    That is O(n log n) at 20 Hz on the live path, which is the shape the band
    query exists to avoid, so the stub raises rather than answering.
    """
    clock = _Clock()
    monitor = _monitor(_disagreeing_book(), clock)

    monitor.check()
    clock.advance_ms(100)

    assert monitor.check() == FLAG_DIVERGED


# -- against the real book -----------------------------------------------


def _real_book(bids, asks, quote: BBO | None) -> OrderBook:
    book = OrderBook()
    book.replace_mbp_levels(bids, asks, _MBP_SNAPSHOT)
    if quote is not None:
        book.update_bbo(quote)
    return book


def test_a_real_book_agreeing_with_its_own_quote_does_not_diverge() -> None:
    clock = _Clock()
    book = _real_book([(99.8, 4), (100.0, 7), (99.9, 2)], [(100.1, 5), (100.3, 9)], _bbo(100.0, 100.1))
    monitor = _monitor(book, clock)

    assert monitor.check() == 0
    clock.advance_ms(1000)

    assert monitor.check() == 0


def test_a_real_book_whose_quote_moved_away_diverges() -> None:
    """The loss event's shape: the tape moved and the reconstruction did not."""
    clock = _Clock()
    book = _real_book([(99.8, 4), (100.0, 7)], [(100.1, 5), (100.3, 9)], _bbo(100.4, 100.5))
    monitor = _monitor(book, clock)

    assert monitor.check() == 0
    clock.advance_ms(100)

    assert monitor.check() == FLAG_DIVERGED


def test_the_touch_is_the_extreme_of_each_side_not_insertion_order() -> None:
    """``best_bid_ask`` is min/max over the levels, so the dict order is irrelevant.

    Written with the best bid inserted LAST and the best ask inserted LAST,
    which is the order a naive "first one wins" read gets wrong.
    """
    book = _real_book([(99.5, 1), (99.7, 1), (100.0, 7)], [(100.9, 1), (100.4, 1), (100.1, 5)], None)

    assert book.best_bid_ask() == (100.0, 100.1)


def test_the_flag_rides_a_real_sampler_frame() -> None:
    """The seam is ``extra_flags``, so DIVERGED travels with the levels it describes.

    Part A already pins ``extra_flags`` through to the frame and through the
    coarse roll-up. What this adds is that the monitor's own return value is
    the right shape for that seam: an int of flag bits, not a bool and not an
    enum, either of which would OR into something unreadable.
    """
    from booksmart.heatmap.sampler import ColumnSampler

    clock = _Clock()
    book = _real_book([(99.8, 4), (100.0, 7)], [(100.1, 5)], _bbo(100.4, 100.5))
    monitor = _monitor(book, clock)
    sampler = ColumnSampler(book, 0.1, interval_ms=50, extra_flags=monitor.check)

    assert not decode_column(sampler.sample(1_750_000_000_000)).flags & FLAG_DIVERGED
    clock.advance_ms(100)

    assert decode_column(sampler.sample(1_750_000_000_050)).flags & FLAG_DIVERGED


@pytest.mark.parametrize("side", ["bids", "asks"])
def test_an_empty_side_of_a_real_book_reads_none(side: str) -> None:
    bids = [] if side == "bids" else [(100.0, 7)]
    asks = [] if side == "asks" else [(100.1, 5)]
    book = _real_book(bids, asks, None)

    bid, ask = book.best_bid_ask()

    assert (bid is None) is (side == "bids")
    assert (ask is None) is (side == "asks")
