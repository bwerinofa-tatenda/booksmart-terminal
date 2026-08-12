from __future__ import annotations

from datetime import datetime, timezone

from booksmart.core.types import OrderBookEvent
from booksmart.feeds.rithmic.order_book import OrderBook

_PRICE = 2500.0
_SIDE = "BUY"


def _event(action: str, size: int, order_id: str = "o1") -> OrderBookEvent:
    """Build an MBO event the way nats_feed.py:1123-1133 builds one.

    ``side`` is a plain string there, not the ``Side`` enum, so this matches the
    production producer rather than a convenient shape.
    """
    return OrderBookEvent(
        instrument="NQU6",
        timestamp=datetime.now(timezone.utc),
        order_id=order_id,
        action=action,
        side=_SIDE,
        price=_PRICE,
        size=size,
    )


def _level(book: OrderBook):
    for lv in book.get_depth()["bids"]:
        if lv.price == _PRICE:
            return lv
    return None


def test_shrinking_an_order_does_not_remove_it_from_the_order_count() -> None:
    """A MODIFY that reduces size must not be counted as an order leaving.

    ``_update_level`` infers order arrivals and departures from the SIGN of a
    size delta, but ``process_mbo_event`` reaches it for MODIFY with
    ``event.size - old_order.size``. One order shrinking therefore decrements a
    count that no order left, and the ``max(0, ...)`` floor makes the level
    report zero orders while it is still holding size, a state no real book can
    be in.
    """
    book = OrderBook()
    book.process_mbo_event(_event("ADD", 10))
    assert _level(book).order_count == 1

    book.process_mbo_event(_event("MODIFY", 6))

    level = _level(book)
    assert level.total_size == 6, "size accounting is not what is under test here"
    assert level.order_count == 1, "one order is still resting, so the count is 1"


def test_growing_an_order_does_not_add_one_to_the_order_count() -> None:
    """The same defect in the other direction: a size increase counts an arrival."""
    book = OrderBook()
    book.process_mbo_event(_event("ADD", 5, "a"))
    book.process_mbo_event(_event("ADD", 5, "b"))
    assert _level(book).order_count == 2

    book.process_mbo_event(_event("MODIFY", 9, "a"))

    level = _level(book)
    assert level.total_size == 14, "size accounting is not what is under test here"
    assert level.order_count == 2, "still two orders, one of them merely larger"


def test_a_level_holding_size_never_reports_zero_orders() -> None:
    """The invariant the two cases above violate, asserted directly.

    Kept separate because it is the property a consumer actually depends on, and
    it would survive a future rewrite that changed how the count is maintained.
    """
    book = OrderBook()
    book.process_mbo_event(_event("ADD", 10))
    for size in (8, 6, 4, 2, 1):
        book.process_mbo_event(_event("MODIFY", size))
        level = _level(book)
        assert level.total_size == size
        assert level.order_count > 0, (
            f"level holds {level.total_size} lots but reports "
            f"{level.order_count} orders"
        )


def test_an_mbp_deleted_level_is_not_resurrected_by_a_later_modify() -> None:
    """A price MBP deleted stays deleted, whatever the stale order view thinks.

    This test formerly asserted the opposite: that the MODIFY rebuilds the level
    and must floor ``order_count`` at 1. That scenario existed only because MBO
    and MBP both wrote ``_levels`` on one book, which is the corruption study 45
    records. The rebuild was resurrecting a price MBP had deliberately deleted,
    so flooring its order count maintained a plausible-looking count on a level
    that should not have existed at all.

    Now that MBP is the sole writer of any book with an MBP source, the MODIFY
    writes nothing and the price stays gone, which is what MBP said. The
    ``order_count`` floor in ``_update_level`` is untouched and is still
    exercised by the four MBO-only tests around this one.
    """
    book = OrderBook()
    book.process_mbo_event(_event("ADD", 10))
    assert _level(book).order_count == 1

    # An MBP delta deletes the level. Size 0 is the MBP delete encoding.
    book.replace_mbp_levels([(_PRICE, 0)], [], update_type=7)
    assert _level(book) is None

    # The order is still in _orders, so this is a MODIFY, not a re-ADD.
    book.process_mbo_event(_event("MODIFY", 14))

    assert _level(book) is None, "MBP deleted this price, so MBO must not revive it"


def test_add_and_delete_still_count_orders_correctly() -> None:
    """Positive control, built from the real actions rather than by loosening.

    ADD and DELETE reach ``_update_level`` with a whole order's size, so both
    are already correct. This arm must stay green through any fix to the MODIFY
    path, which is what makes it a control rather than a second copy of the
    tests above.
    """
    book = OrderBook()
    book.process_mbo_event(_event("ADD", 5, "a"))
    book.process_mbo_event(_event("ADD", 7, "b"))
    assert _level(book).order_count == 2
    assert _level(book).total_size == 12

    book.process_mbo_event(_event("DELETE", 5, "a"))
    assert _level(book).order_count == 1
    assert _level(book).total_size == 7

    book.process_mbo_event(_event("DELETE", 7, "b"))
    assert _level(book) is None, "the level empties when its last order leaves"
