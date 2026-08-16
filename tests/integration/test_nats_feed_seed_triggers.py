"""Pin the seed-state triggers that live on NatsFeed's own call sites.

C's success criterion 5 asks that each implemented trigger move the book out of
``SEEDED`` **under its own test**. The C3 gate's major C3-1 measured that three
call sites were guarded by nothing: deleting ``mark_unseeded()`` from all three
left the whole suite green at 5698 passed / 0 failed. Two of those three are
here (``subscribe`` and ``_handle_bridge_restart``); the third is a closure
inside ``main()`` and is tracked separately.

These drive the production methods rather than calling ``mark_unseeded()``
directly. A test that calls the hook itself is a test of the hook, which
``tests/feeds/rithmic/test_order_book_seeded.py`` already has; what was missing
is evidence that the live paths reach it.
"""

from __future__ import annotations

import pytest

try:
    import msgpack  # noqa: F401
    import nats  # noqa: F401

    from booksmart.feeds.nats_feed import NatsFeed, NatsFeedConfig
    from booksmart.feeds.rithmic.order_book import OrderBook, SeedState

    HAS_NATS = True
except ImportError:
    HAS_NATS = False

pytestmark = pytest.mark.skipif(not HAS_NATS, reason="nats-py / msgpack not installed")


class _FakeSubscription:
    """Stands in for a nats subscription handle; the feed only stores these."""


class _FakeNats:
    """Minimal nats client covering exactly what these two paths touch.

    ``publish_raises`` exists for the ``b5c9be3`` case: the restart handler
    must still unseed when every resubscribe publish fails, because a restart
    whose resubscribes all failed is the case where a book left stamped
    ``SEEDED`` would be most wrong.
    """

    def __init__(self, *, publish_raises: bool = False) -> None:
        self.is_connected = True
        self.publish_raises = publish_raises
        self.published: list[tuple[str, bytes]] = []

    async def subscribe(self, subject, cb=None, **kwargs):  # noqa: ANN001, ANN003
        return _FakeSubscription()

    async def publish(self, subject: str, payload: bytes) -> None:
        if self.publish_raises:
            raise RuntimeError("bridge publish failed")
        self.published.append((subject, payload))


def _seeded_book() -> OrderBook:
    """A book carrying a confirmed snapshot, which is the state under test.

    ``update_type=3`` is the snapshot path, so the book reads SEEDED. Levels are
    non-empty on purpose: D11 forbids clearing them, so every assertion below
    also checks the levels survive.
    """
    book = OrderBook()
    book.replace_mbp_levels([(3300.0, 12)], [(3300.2, 15)], update_type=3)
    assert book.is_seeded() is True
    assert book.level_count() == 2
    return book


def _feed(book: OrderBook, *, publish_raises: bool = False) -> NatsFeed:
    feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"), order_book=book)
    feed._nc = _FakeNats(publish_raises=publish_raises)
    return feed


async def test_subscribe_unseeds_the_book() -> None:
    """Trigger 4, first call site: a subscribe invalidates the book's image.

    Whatever is resting in the book predates this subscription and the snapshot
    that would confirm it has not arrived, so the book must not stay stamped
    SEEDED across a subscribe.
    """
    book = _seeded_book()
    feed = _feed(book)

    await feed.subscribe(["GCM6:COMEX"])

    assert book.is_seeded() is False
    assert book.seed_state() is SeedState.UNSEEDED
    # D11: marking only, never clearing. The analytics pipeline keeps its levels.
    assert book.level_count() == 2
    assert book.get_level_volume(3300.0, "BUY") == 12


async def test_bridge_restart_unseeds_the_book() -> None:
    """Trigger 4, second call site: the restart path bypasses subscribe().

    A restarted bridge holds an empty subscription registry, so the book's
    contents predate every subscription now in force.
    """
    book = _seeded_book()
    feed = _feed(book)
    feed._subscribed_instruments.add("GCM6:COMEX")

    await feed._handle_bridge_restart()

    assert book.is_seeded() is False
    assert book.seed_state() is SeedState.UNSEEDED
    assert book.level_count() == 2


async def test_bridge_restart_unseeds_even_when_every_publish_fails() -> None:
    """The case ``b5c9be3`` exists to cover, and which nothing exercised.

    The unseed is deliberately not conditioned on ``sent``: the trigger is the
    restart, not the publish. A restart whose resubscribes all failed leaves the
    desk dark, and a book still reading SEEDED through that is the worst
    combination available.
    """
    book = _seeded_book()
    feed = _feed(book, publish_raises=True)
    feed._subscribed_instruments.add("GCM6:COMEX")

    await feed._handle_bridge_restart()

    assert feed._nc.published == []  # every publish really did fail
    assert book.is_seeded() is False
    assert book.seed_state() is SeedState.UNSEEDED
    assert book.level_count() == 2


async def test_bridge_restart_unseeds_with_nothing_to_resend() -> None:
    """No subscriptions to restore is still a restart, so it still unseeds."""
    book = _seeded_book()
    feed = _feed(book)

    await feed._handle_bridge_restart()

    assert book.is_seeded() is False
    assert book.seed_state() is SeedState.UNSEEDED


class _RecordingBook:
    """Records the order of calls, because the ordering IS the invariant."""

    def __init__(self, calls: list[str]) -> None:
        self._calls = calls

    def mark_unseeded(self) -> None:
        self._calls.append("mark_unseeded")


class _RecordingFeed(NatsFeed):
    """A real NatsFeed so the isinstance branch is exercised, not stubbed."""

    def __init__(self, calls: list[str], *, roll_raises: bool = False) -> None:
        super().__init__(config=NatsFeedConfig(url="nats://test:4222"))
        self._calls = calls
        self._roll_raises = roll_raises

    async def roll_contract(self, old_sym, new_sym, exchange):  # noqa: ANN001
        self._calls.append(f"roll:{old_sym}->{new_sym}@{exchange}")
        if self._roll_raises:
            raise RuntimeError("roll failed part-way through")


async def test_roll_unseeds_before_rolling() -> None:
    """Trigger 6: the contract roll, whose call site is a closure in main().

    ``roll_contract`` subscribes the new subjects before it publishes, so the
    unseed has to land first or a part-way failure leaves the retired
    contract's levels stamped SEEDED.
    """
    from booksmart.main import _unseed_then_roll

    calls: list[str] = []
    await _unseed_then_roll(_RecordingBook(calls), _RecordingFeed(calls), "GCQ6", "GCZ6", "COMEX")

    assert calls == ["mark_unseeded", "roll:GCQ6->GCZ6@COMEX"]


async def test_roll_unseeds_even_when_the_roll_fails() -> None:
    """The part-way failure the ordering exists for: unseed still happened."""
    from booksmart.main import _unseed_then_roll

    calls: list[str] = []
    with pytest.raises(RuntimeError, match="roll failed"):
        await _unseed_then_roll(
            _RecordingBook(calls), _RecordingFeed(calls, roll_raises=True),
            "GCQ6", "GCZ6", "COMEX",
        )

    assert calls[0] == "mark_unseeded"


async def test_roll_unseeds_when_the_feed_is_not_a_nats_feed() -> None:
    """A non-NATS feed skips the roll; it must not skip the unseed."""
    from booksmart.main import _unseed_then_roll

    calls: list[str] = []
    await _unseed_then_roll(_RecordingBook(calls), object(), "GCQ6", "GCZ6", "COMEX")

    assert calls == ["mark_unseeded"]
