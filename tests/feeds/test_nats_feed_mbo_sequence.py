"""#154: the MBO exchange sequence number is decoded on the wire and discarded.

`_K_SEQUENCE_NUMBER` is declared at `nats_feed.py:88` and read nowhere, so a
gap in the MBO stream leaves no trace and cannot be counted from production.
These tests pin the observation layer: decode the key, track the last one seen
per instrument, and separate the ordinary outcomes from the two anomalies.

The tests are written against three facts measured off the bridge, recorded in
`tasks/ddia-154-mbo-sequence-2026-08-20.md`:

1. One `DepthByOrder` message publishes N ticks that all carry the SAME
   sequence number (`MessageRouter.cs:335` computes it once, outside the loop
   at `:337-354`). A repeat is therefore a normal outcome, not an anomaly.
2. An absent sequence arrives as literal zero (`:335` is
   `HasSequenceNumber ? SequenceNumber : 0`), so it has to be counted apart
   from a clean stream or "Rithmic never sends this" reads as "no gaps".
3. The tracking must not change what the feed emits.
"""

from __future__ import annotations

import pytest

from booksmart.core.types import OrderBookEvent
from booksmart.feeds import nats_feed as nf
from booksmart.feeds.nats_feed import NatsFeed

_K_TYPE = 0
_K_SYMBOL = 1
_K_ORDER_ID = 13
_K_MBO_ACTION = 14
_K_MBO_SIDE = 15
_K_MBO_PRICE = 16
_K_MBO_SIZE = 17
_K_SEQUENCE_NUMBER = 18
_TICK_MBO = 3


def _mbo_tick(sequence: int, symbol: str = "GCZ6", order_id: str = "o1") -> list:
    """One MBO tick in the C# array wire format, with only the MBO keys set."""
    tick = [0] * 24
    tick[_K_SYMBOL] = symbol
    tick[_K_ORDER_ID] = order_id
    tick[_K_TYPE] = _TICK_MBO
    tick[_K_MBO_ACTION] = 1
    tick[_K_MBO_SIDE] = 1
    tick[_K_MBO_PRICE] = 3050.0
    tick[_K_MBO_SIZE] = 3
    tick[_K_SEQUENCE_NUMBER] = sequence
    return tick


@pytest.fixture(autouse=True)
def _clean_tracking():
    nf.reset_mbo_sequence_tracking()
    yield
    nf.reset_mbo_sequence_tracking()


def test_the_wire_constants_restated_here_match_the_module():
    """The constants above are restated rather than imported, so that a change
    to the module's own values fails here instead of silently moving with them.
    That only works if the two are compared somewhere, and this is the guard.

    It exists because they did not match: `_TICK_MBO` was written as 2, which is
    `_TICK_BBO`, so every tick in this file went down the wrong branch. The red
    commit could not show it, because the autouse fixture errored in setup and no
    test body ran at all.
    """
    assert (_K_TYPE, _K_SYMBOL, _K_ORDER_ID) == (nf._K_TYPE, nf._K_SYMBOL, nf._K_ORDER_ID)
    assert (_K_MBO_ACTION, _K_MBO_SIDE) == (nf._K_MBO_ACTION, nf._K_MBO_SIDE)
    assert (_K_MBO_PRICE, _K_MBO_SIZE) == (nf._K_MBO_PRICE, nf._K_MBO_SIZE)
    assert _K_SEQUENCE_NUMBER == nf._K_SEQUENCE_NUMBER
    assert _TICK_MBO == nf._TICK_MBO


def test_a_batch_of_ticks_sharing_one_sequence_reads_as_repeats():
    """Fact 1. The bridge stamps one sequence across a whole DepthByOrder batch.

    A detector that called the second and third tick of a batch a duplicate
    anomaly would fire continuously on a healthy stream, so the ordinary
    outcome has to be named rather than left to fall through to an anomaly.
    """
    for _ in range(3):
        NatsFeed._deserialize_tick(_mbo_tick(100))

    counts = nf.mbo_sequence_counts()["GCZ6"]
    assert counts["first"] == 1
    assert counts["repeat"] == 2
    assert counts["gap"] == 0
    assert counts["backwards"] == 0


def test_consecutive_batches_read_as_advances():
    """The other ordinary outcome: the next batch is the next sequence."""
    for sequence in (100, 101, 102):
        NatsFeed._deserialize_tick(_mbo_tick(sequence))

    counts = nf.mbo_sequence_counts()["GCZ6"]
    assert counts["first"] == 1
    assert counts["advance"] == 2
    assert counts["gap"] == 0
    assert counts["missing"] == 0


def test_a_skipped_range_is_counted_as_one_gap_carrying_its_width():
    """The whole point of the item: a shed depth frame currently leaves no trace.

    The count of gaps and the number of sequences lost inside them are separate
    figures, because one gap of 500 and 500 gaps of one are different failures.
    """
    NatsFeed._deserialize_tick(_mbo_tick(100))
    NatsFeed._deserialize_tick(_mbo_tick(103))

    counts = nf.mbo_sequence_counts()["GCZ6"]
    assert counts["gap"] == 1
    assert counts["missing"] == 2
    assert counts["advance"] == 0


def test_an_absent_sequence_is_counted_apart_from_a_clean_stream():
    """Fact 2, and the load-bearing one.

    The bridge collapses a missing sequence to literal zero, so a feed on which
    Rithmic never populates the field delivers an unbroken run of zeros. Folded
    into the ordinary counters that is indistinguishable from a perfect stream,
    which is the worst failure a loss detector can have: silence that reads as
    health. It has to have its own number.
    """
    for _ in range(4):
        NatsFeed._deserialize_tick(_mbo_tick(0))

    counts = nf.mbo_sequence_counts()["GCZ6"]
    assert counts["absent"] == 4
    assert counts["first"] == 0
    assert counts["repeat"] == 0
    assert counts["gap"] == 0


def test_an_absent_sequence_does_not_become_the_last_seen_value():
    """A zero must not be recorded as a position, or the next real sequence
    reads as a gap of its own width."""
    NatsFeed._deserialize_tick(_mbo_tick(100))
    NatsFeed._deserialize_tick(_mbo_tick(0))
    NatsFeed._deserialize_tick(_mbo_tick(101))

    counts = nf.mbo_sequence_counts()["GCZ6"]
    assert counts["absent"] == 1
    assert counts["advance"] == 1
    assert counts["gap"] == 0
    assert counts["missing"] == 0


def test_a_backwards_step_is_its_own_anomaly():
    """Reordering and a wrapped counter are not losses, and folding them into
    the gap count would inflate the number the loss decision reads."""
    NatsFeed._deserialize_tick(_mbo_tick(100))
    NatsFeed._deserialize_tick(_mbo_tick(99))

    counts = nf.mbo_sequence_counts()["GCZ6"]
    assert counts["backwards"] == 1
    assert counts["gap"] == 0
    assert counts["missing"] == 0


def test_the_counters_are_kept_per_instrument():
    """A roll subscribes the new contract before the old one is dropped, so two
    instruments reach one feed. One shared counter would read the switch from
    one contract's sequence space to the other's as a gap."""
    NatsFeed._deserialize_tick(_mbo_tick(100, symbol="GCZ6"))
    NatsFeed._deserialize_tick(_mbo_tick(7000, symbol="ESU6"))
    NatsFeed._deserialize_tick(_mbo_tick(101, symbol="GCZ6"))

    counts = nf.mbo_sequence_counts()
    assert counts["GCZ6"]["advance"] == 1
    assert counts["GCZ6"]["gap"] == 0
    assert counts["ESU6"]["first"] == 1
    assert counts["ESU6"]["gap"] == 0


def test_tracking_does_not_change_the_event_the_feed_emits():
    """The control. Layer 1 is observation, so the same MBO event must come out
    of the decoder with or without a gap in front of it."""
    first = NatsFeed._deserialize_tick(_mbo_tick(100, order_id="abc"))
    after_gap = NatsFeed._deserialize_tick(_mbo_tick(500, order_id="abc"))

    assert isinstance(first, OrderBookEvent)
    assert isinstance(after_gap, OrderBookEvent)
    assert after_gap.order_id == "abc"
    assert after_gap.action == first.action
    assert after_gap.side == first.side
    assert after_gap.price == first.price
    assert after_gap.size == first.size


def test_an_anomaly_logs_at_the_first_and_every_thousandth(caplog):
    """An anomaly can arrive at the MBO message rate, so a line per occurrence
    buries the finding under its own volume. The cadence matches the
    empty-MBP discard counter in the same file, for the same reason."""
    caplog.set_level("WARNING", logger="booksmart.feeds.nats_feed")

    sequence = 100
    NatsFeed._deserialize_tick(_mbo_tick(sequence))
    for _ in range(1000):
        sequence += 2  # every step skips one, so every step is a gap
        NatsFeed._deserialize_tick(_mbo_tick(sequence))

    assert nf.mbo_sequence_counts()["GCZ6"]["gap"] == 1000
    logged = [r for r in caplog.records if "sequence_gap" in r.getMessage()]
    assert len(logged) == 2
    assert "count=1 " in logged[0].getMessage()
    assert "count=1000 " in logged[1].getMessage()


def test_get_status_carries_the_totals_and_the_detail():
    """`6e5a747` added the empty-MBP-frame counter and exposed it nowhere, so
    the question it was built to answer is still unanswerable from production.
    Do not repeat that: the numbers have to leave the process."""
    NatsFeed._deserialize_tick(_mbo_tick(100, symbol="GCZ6"))
    NatsFeed._deserialize_tick(_mbo_tick(103, symbol="GCZ6"))
    NatsFeed._deserialize_tick(_mbo_tick(0, symbol="ESU6"))

    status = NatsFeed().get_status()
    assert status["mbo_sequence.gap"] == 1
    assert status["mbo_sequence.missing"] == 2
    assert status["mbo_sequence.absent"] == 1
    assert status["mbo_sequence.backwards"] == 0
    assert status["mbo_sequence.by_instrument"]["GCZ6"]["gap"] == 1
