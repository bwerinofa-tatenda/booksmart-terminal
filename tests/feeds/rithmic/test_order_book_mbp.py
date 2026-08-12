from __future__ import annotations

import pytest

from booksmart.feeds.rithmic.order_book import OrderBook


def test_solo_delta_updates_do_not_wipe_other_side() -> None:
    book = OrderBook()

    book.replace_mbp_levels([(3300.0, 12)], [(3300.2, 15)], update_type=7)
    assert book.get_level_volume(3300.0, "BUY") == 12
    assert book.get_level_volume(3300.2, "SELL") == 15

    book.replace_mbp_levels([], [(3300.2, 18)], update_type=7)
    assert book.get_level_volume(3300.0, "BUY") == 12
    assert book.get_level_volume(3300.2, "SELL") == 18

    book.replace_mbp_levels([(3300.0, 0)], [], update_type=7)
    assert book.get_level_volume(3300.0, "BUY") == 0
    assert book.get_level_volume(3300.2, "SELL") == 18


def test_clear_update_type_clears_mbp_levels() -> None:
    book = OrderBook()
    book.replace_mbp_levels([(3300.0, 10)], [(3300.2, 11)], update_type=7)

    book.replace_mbp_levels([], [], update_type=1)

    assert book.level_count() == 0


def test_snapshot_image_replaces_the_book_it_does_not_merge() -> None:
    """update_type 3 is a complete book image, so levels absent from it are gone.

    Measured on two instruments 84x apart in depth (study 36.1, 38.1): the
    snapshot arrives as ONE message carrying both sides. Merging it leaves every
    pre-reconnect price that no longer exists resting in the book forever, since
    a delete needs an explicit size-0 message for that exact price.
    """
    book = OrderBook()
    book.replace_mbp_levels([(3300.0, 12), (3299.0, 5)], [(3301.0, 9)], update_type=7)

    # Reconnect. The image carries the whole book; 3299.0 and 3301.0 are gone.
    book.replace_mbp_levels([(3300.0, 40)], [(3302.0, 7)], update_type=3)

    assert book.get_level_volume(3300.0, "BUY") == 40
    assert book.get_level_volume(3302.0, "SELL") == 7
    assert book.get_level_volume(3299.0, "BUY") == 0
    assert book.get_level_volume(3301.0, "SELL") == 0
    assert book.level_count() == 2


def test_snapshot_image_discards_a_stale_in_flight_batch() -> None:
    """A batch open when the connection dropped belongs to the old book."""
    book = OrderBook()
    book.replace_mbp_levels([(3300.0, 12)], [], update_type=4)

    book.replace_mbp_levels([(3305.0, 3)], [], update_type=3)

    assert book.get_level_volume(3305.0, "BUY") == 3
    assert book.get_level_volume(3300.0, "BUY") == 0
    assert book.level_count() == 1


def test_begin_middle_end_batch_applies_at_end() -> None:
    book = OrderBook()

    book.replace_mbp_levels([(3300.0, 10)], [], update_type=4)
    assert book.level_count() == 0

    book.replace_mbp_levels([], [(3300.2, 14)], update_type=5)
    assert book.level_count() == 0

    book.replace_mbp_levels([(3299.9, 7)], [], update_type=6)

    assert book.get_level_volume(3300.0, "BUY") == 10
    assert book.get_level_volume(3299.9, "BUY") == 7
    assert book.get_level_volume(3300.2, "SELL") == 14


def test_interrupted_batch_flushes_before_solo_update() -> None:
    book = OrderBook()

    book.replace_mbp_levels([(3300.0, 11)], [], update_type=4)
    book.replace_mbp_levels([], [(3300.2, 13)], update_type=7)

    assert book.get_level_volume(3300.0, "BUY") == 11
    assert book.get_level_volume(3300.2, "SELL") == 13


def test_get_resting_levels_shape_and_ages(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "booksmart.feeds.rithmic.order_book.time.monotonic", lambda: 100.0
    )
    book = OrderBook()
    book.replace_mbp_levels([(3300.0, 12)], [(3300.2, 15)], update_type=7)

    monkeypatch.setattr(
        "booksmart.feeds.rithmic.order_book.time.monotonic", lambda: 130.0
    )
    levels = book.get_resting_levels()

    assert len(levels) == 2
    by_key = {(price, side): (size, age) for price, side, size, age in levels}
    assert by_key[(3300.0, "BUY")] == (12, 30.0)
    assert by_key[(3300.2, "SELL")] == (15, 30.0)


def test_mbp_stamp_set_on_insert_and_overwrite(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "booksmart.feeds.rithmic.order_book.time.monotonic", lambda: 100.0
    )
    book = OrderBook()
    book.replace_mbp_levels([(3300.0, 12)], [], update_type=7)

    # Overwrite the same level later -> stamp refreshes (age resets).
    monkeypatch.setattr(
        "booksmart.feeds.rithmic.order_book.time.monotonic", lambda: 150.0
    )
    book.replace_mbp_levels([(3300.0, 20)], [], update_type=7)

    monkeypatch.setattr(
        "booksmart.feeds.rithmic.order_book.time.monotonic", lambda: 160.0
    )
    levels = book.get_resting_levels()
    age = next(age for price, side, _, age in levels if (price, side) == (3300.0, "BUY"))
    assert age == 10.0


def test_mbp_stamp_popped_on_delete(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "booksmart.feeds.rithmic.order_book.time.monotonic", lambda: 100.0
    )
    book = OrderBook()
    book.replace_mbp_levels([(3300.0, 12)], [(3300.2, 15)], update_type=7)

    book.replace_mbp_levels([(3300.0, 0)], [], update_type=7)

    levels = book.get_resting_levels()
    keys = {(price, side) for price, side, _, _ in levels}
    assert (3300.0, "BUY") not in keys
    assert (3300.2, "SELL") in keys


def test_clear_update_type_clears_age_stamps() -> None:
    book = OrderBook()
    book.replace_mbp_levels([(3300.0, 10)], [(3300.2, 11)], update_type=7)

    book.replace_mbp_levels([], [], update_type=1)

    assert book.get_resting_levels() == []


def test_clear_resets_age_stamps() -> None:
    book = OrderBook()
    book.replace_mbp_levels([(3300.0, 10)], [(3300.2, 11)], update_type=7)

    book.clear()

    assert book.get_resting_levels() == []


def test_mbo_path_stamps_and_pops(monkeypatch: pytest.MonkeyPatch) -> None:
    from booksmart.core.types import OrderBookEvent

    def _event(action: str, order_id: str, price: float, size: int) -> OrderBookEvent:
        from datetime import datetime, timezone

        return OrderBookEvent(
            instrument="GCM6",
            timestamp=datetime(2026, 6, 4, tzinfo=timezone.utc),
            order_id=order_id,
            action=action,
            side="BUY",
            price=price,
            size=size,
        )

    monkeypatch.setattr(
        "booksmart.feeds.rithmic.order_book.time.monotonic", lambda: 100.0
    )
    book = OrderBook()
    book.process_mbo_event(_event("ADD", "o1", 3300.0, 10))

    monkeypatch.setattr(
        "booksmart.feeds.rithmic.order_book.time.monotonic", lambda: 120.0
    )
    levels = book.get_resting_levels()
    age = next(age for price, side, _, age in levels if (price, side) == (3300.0, "BUY"))
    assert age == 20.0

    book.process_mbo_event(_event("DELETE", "o1", 3300.0, 10))
    assert book.get_resting_levels() == []


def test_batched_delete_removes_level_and_readd_uses_fresh_stamp(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        "booksmart.feeds.rithmic.order_book.time.monotonic", lambda: 100.0
    )
    book = OrderBook()
    # BEGIN inserts the level into the batch; END carries a size-0 delete that
    # flushes -> the level must be gone once the batch applies.
    book.replace_mbp_levels([(3300.0, 12)], [], update_type=4)
    book.replace_mbp_levels([(3300.0, 0)], [], update_type=6)

    keys = {(p, s) for p, s, _, _ in book.get_resting_levels()}
    assert (3300.0, "BUY") not in keys

    # Re-add the level later -> its age reflects the NEW stamp, not a stale one.
    monkeypatch.setattr(
        "booksmart.feeds.rithmic.order_book.time.monotonic", lambda: 200.0
    )
    book.replace_mbp_levels([(3300.0, 9)], [], update_type=7)

    monkeypatch.setattr(
        "booksmart.feeds.rithmic.order_book.time.monotonic", lambda: 205.0
    )
    levels = book.get_resting_levels()
    age = next(age for price, side, _, age in levels if (price, side) == (3300.0, "BUY"))
    assert age == 5.0
