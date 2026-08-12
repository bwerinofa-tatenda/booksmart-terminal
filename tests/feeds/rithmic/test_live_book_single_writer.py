"""``_levels`` must have one writer, and where both sources exist MBP is it.

``_update_level`` (the MBO path) applies a DELTA: ``level.total_size += size_delta``.
``_set_mbp_level`` (the MBP path) writes an ABSOLUTE: it replaces the level outright.
Both key on ``(price, side)`` in the same dict, so a feed carrying both corrupts it.
Measured against this class (study 45.2): an MBO ADD on top of an MBP absolute inflates
the level, and an MBO DELETE arriving after an MBP absolute REMOVES the price entirely,
so a level with 400 lots resting reads as empty to every consumer of ``get_depth``,
``get_resting_levels``, ``get_level_volume`` and ``get_total_depth``.

Why the precedence lives here and not at the call site. The obvious fix is to stop
feeding MBO to the book in ``main.py``, and it is wrong: ``synthetic_feed.py`` and
``replay_feed.py`` emit ONLY ``OrderBookEvent`` and never ``OrderBookSnapshot`` (the
sole construction site of one is ``nats_feed.py:1202``), and ``_seed_order_book`` builds
a deliberate ``depth_levels`` x ``orders_per_level`` book. Removing the call empties the
book in ``FEED_MODE=synthetic``, silently, with no test to catch it. The rule is not
"MBO never writes"; it is "MBO never writes a book that has an MBP source".

The flag is deliberately STICKY across ``clear()``. It records that this feed has an MBP
source, which is a property of the feed and not of the book's current contents, so a
reconnect must not reopen the collision window before the next snapshot lands.

The third test is the regression guard for the simulator path and it is built from the
real producer's shape, not by loosening an assertion until it passes.
"""

from __future__ import annotations

from datetime import datetime, timezone

from booksmart.core.types import OrderBookEvent
from booksmart.feeds.rithmic.order_book import OrderBook

_T = datetime(2026, 8, 12, 20, 0, tzinfo=timezone.utc)


def _mbo(action: str, order_id: str, price: float, size: int, side: str = "BUY"):
    return OrderBookEvent(
        instrument="GCZ6",
        timestamp=_T,
        order_id=order_id,
        action=action,
        side=side,
        price=price,
        size=size,
    )


def test_mbo_delete_cannot_remove_a_level_that_mbp_owns() -> None:
    """Study 45.2 case B, the severe one: the price vanishes, not merely mis-sizes."""
    book = OrderBook()
    book.process_mbo_event(_mbo("ADD", "o1", 3300.0, 400))
    book.replace_mbp_levels([(3300.0, 400)], [], update_type=7)

    book.process_mbo_event(_mbo("DELETE", "o1", 3300.0, 400))

    assert book.get_level_volume(3300.0, "BUY") == 400
    assert book.level_count() == 1


def test_mbo_add_cannot_inflate_a_level_that_mbp_owns() -> None:
    """Study 45.2 case A: MBP's absolute 500 becomes 510 under an MBO ADD of 10."""
    book = OrderBook()
    book.replace_mbp_levels([(3300.0, 500)], [], update_type=7)

    book.process_mbo_event(_mbo("ADD", "o2", 3300.0, 10))

    assert book.get_level_volume(3300.0, "BUY") == 500


def test_the_mbp_source_survives_a_reconnect_clear() -> None:
    """clear() is the reconnect path. It must not hand the book back to MBO.

    Without this, every reconnect reopens the collision window until the next
    snapshot lands, and the corruption returns for exactly as long as that takes.
    """
    book = OrderBook()
    book.replace_mbp_levels([(3300.0, 500)], [], update_type=7)
    book.clear()

    book.process_mbo_event(_mbo("ADD", "o6", 3300.0, 77))

    assert book.level_count() == 0


def test_a_book_with_no_mbp_source_still_builds_from_mbo() -> None:
    """The simulator path. No MBP ever arrives, so MBO must keep writing."""
    book = OrderBook()
    book.process_mbo_event(_mbo("ADD", "o3", 3300.0, 12))
    book.process_mbo_event(_mbo("ADD", "o4", 3300.0, 8))
    book.process_mbo_event(_mbo("ADD", "o5", 3299.9, 5))

    assert book.get_level_volume(3300.0, "BUY") == 20
    assert book.get_level_volume(3299.9, "BUY") == 5
    assert book.level_count() == 2

    book.process_mbo_event(_mbo("DELETE", "o4", 3300.0, 8))
    assert book.get_level_volume(3300.0, "BUY") == 12
