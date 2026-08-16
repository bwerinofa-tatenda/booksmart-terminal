"""Seed state on ``OrderBook``: three states, five triggers (C-D7, C-D8).

``docs/heatmap-poc-plan.md`` D10 is binding here and defines three states with
distinct render rules, so a single "seconds since snapshot" float cannot express
it. ``SEEDED`` means a ``SNAPSHOT_IMAGE`` has been consumed and nothing has reset
the book since; ``UNSEEDED`` means a reset happened and no image has arrived,
within the bounded wait; ``UNCONFIRMED`` means the wait has elapsed and no image
came, while MBP deltas keep arriving.

Two of these tests exist because rev 1 of the plan missed the leg entirely.
``test_mbp_clear_unseeds`` and ``test_mbp_no_book_unseeds`` cover update_type 1
and 2, whose branch in ``replace_mbp_levels`` empties the levels and RETURNS
without calling ``clear()``, so an implementation that resets the seed flag only
in ``clear()`` leaves both of them stamped ``SEEDED`` on an emptied book.

``test_state_returns_to_seeded_on_next_snapshot`` is the other one that has
already gone wrong once. D10 records that ``UNCONFIRMED`` became absorbing in
rev 2 of the POC plan: every trading day the book went ``SEEDED`` to ``UNSEEDED``
to ``UNCONFIRMED`` at the 20:15Z break and stayed there until the process
restarted, because the state was a latch rather than a function of the current
condition.

Trigger 5, a change in the connection generation stamped on the tick, is NOT
implemented (C-D8): it needs a new key on the bridge's ``NormalizedTick`` DTO,
which is a live wire-format change and its own operator decision. So there is no
test for it here, and ``_seed_generation`` counts this book's own seeds.
"""

from __future__ import annotations

import pytest

from booksmart.feeds.rithmic.order_book import (
    SEED_WAIT_SECONDS,
    OrderBook,
    SeedState,
)


def _freeze(monkeypatch: pytest.MonkeyPatch, value: float) -> None:
    monkeypatch.setattr(
        "booksmart.feeds.rithmic.order_book.time.monotonic", lambda: value
    )


def test_snapshot_marks_seeded() -> None:
    """update_type 3 is the only message that seeds the book."""
    book = OrderBook()

    book.replace_mbp_levels([(3300.0, 12)], [(3300.2, 15)], update_type=3)

    assert book.is_seeded() is True
    assert book.seed_state() is SeedState.SEEDED
    assert book._seed_generation == 1


def test_delta_does_not_mark_seeded() -> None:
    """A delta carries no image, so it cannot answer "is this book complete".

    This is the test the "set the flag once, at the top of replace_mbp_levels"
    shortcut fails: every MBP message would seed the book, including the deltas
    that are exactly what an unconfirmed book is receiving.

    A completed begin/middle/end batch is covered as well as a solo delta. A
    batch that has applied looks finished, which is the reason to think it is
    an image, and it is not one: the batch carries the prices Rithmic chose to
    send, not every price that exists.
    """
    book = OrderBook()

    book.replace_mbp_levels([(3300.0, 12)], [(3300.2, 15)], update_type=7)

    assert book.is_seeded() is False
    assert book.seed_state() is SeedState.UNSEEDED
    assert book._seed_generation == 0

    book.replace_mbp_levels([(3299.0, 4)], [], update_type=4)
    book.replace_mbp_levels([], [(3301.0, 6)], update_type=5)
    book.replace_mbp_levels([(3298.0, 8)], [], update_type=6)

    assert book.level_count() == 5
    assert book.is_seeded() is False
    assert book.seed_state() is SeedState.UNSEEDED
    assert book._seed_generation == 0


def test_mbp_clear_unseeds() -> None:
    """update_type 1 empties the levels without going through clear()."""
    book = OrderBook()
    book.replace_mbp_levels([(3300.0, 12)], [(3300.2, 15)], update_type=3)
    assert book.is_seeded() is True

    book.replace_mbp_levels([], [], update_type=1)

    assert book.is_seeded() is False
    assert book.seed_state() is SeedState.UNSEEDED


def test_mbp_no_book_unseeds() -> None:
    """update_type 2 is Rithmic's explicit "no book exists" control message."""
    book = OrderBook()
    book.replace_mbp_levels([(3300.0, 12)], [(3300.2, 15)], update_type=3)
    assert book.is_seeded() is True

    book.replace_mbp_levels([], [], update_type=2)

    assert book.is_seeded() is False
    assert book.seed_state() is SeedState.UNSEEDED


def test_clear_unseeds() -> None:
    """Trigger 3, the reconnect path."""
    book = OrderBook()
    book.replace_mbp_levels([(3300.0, 12)], [(3300.2, 15)], update_type=3)
    assert book.is_seeded() is True

    book.clear()

    assert book.is_seeded() is False
    assert book.seed_state() is SeedState.UNSEEDED


def test_mark_unseeded_is_explicit() -> None:
    """The hook triggers 4 and 6 call, and it does NOT empty the book.

    D11: clearing the shared book would blank it for the analytics pipeline for
    up to the measured 23.6 s and emit spurious level-removal events on the live
    signal path. ``mark_unseeded()`` moves the flag and nothing else.
    """
    book = OrderBook()
    book.replace_mbp_levels([(3300.0, 12)], [(3300.2, 15)], update_type=3)
    assert book.level_count() == 2

    book.mark_unseeded()

    assert book.is_seeded() is False
    assert book.seed_state() is SeedState.UNSEEDED
    assert book.level_count() == 2
    assert book.get_level_volume(3300.0, "BUY") == 12


def test_state_escalates_to_unconfirmed_after_wait(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Inside the bounded wait the book is UNSEEDED; past it, UNCONFIRMED."""
    _freeze(monkeypatch, 100.0)
    book = OrderBook()
    book.replace_mbp_levels([(3300.0, 12)], [], update_type=3)

    book.mark_unseeded()

    assert book.seed_state(100.0 + SEED_WAIT_SECONDS - 0.5) is SeedState.UNSEEDED
    assert book.seed_state(100.0 + SEED_WAIT_SECONDS + 0.5) is SeedState.UNCONFIRMED


def test_state_returns_to_seeded_on_next_snapshot(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """UNCONFIRMED is not an absorbing state.

    The state is a function of the current condition, not a latch. A latch is
    what made the book unrenderable for the rest of every session after the
    routine daily break.
    """
    _freeze(monkeypatch, 100.0)
    book = OrderBook()
    book.replace_mbp_levels([(3300.0, 12)], [], update_type=3)
    book.mark_unseeded()
    later = 100.0 + SEED_WAIT_SECONDS + 1.0
    assert book.seed_state(later) is SeedState.UNCONFIRMED

    book.replace_mbp_levels([(3300.0, 20)], [], update_type=3)

    assert book.is_seeded() is True
    assert book.seed_state(later) is SeedState.SEEDED
    assert book._seed_generation == 2
