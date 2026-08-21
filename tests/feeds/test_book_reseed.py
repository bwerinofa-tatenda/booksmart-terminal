"""Red tests for the book re-seed lever (C3 step 10).

Written before ``booksmart.feeds.book_reseed`` exists, so every test here fails
on the import until step 11 lands.

Two notes on what these pin, because both depart from the plan's step 10 list
and the departures are deliberate.

The ordering guard is the one that matters and the plan's version of it does
not work. B2 is the defect where the wait window is consumed before the tick
feed is live: the seeded check then runs against a book that never had a
chance to fill, and a re-seed fires on every start. The plan pins this with
"the drain event is never set, so nothing is published", and that test cannot
fail on the mutant it names. A version that sleeps first and awaits the event
afterwards also publishes nothing while the event stays clear. So the drain is
set LATE here and the publish is timed against the moment it was set, which is
the only shape that separates the two orders.

``delay_ms`` is 500 and not the plan's 0. D279 measured the zero-delay re-seed
failing 2 of 2 while 100 ms and 500 ms passed 3 of 3: at zero the resubscribe
takes effect and no fresh image is delivered, which is worse than a dropped
subscription because the stream stays live and looks healthy. C-D4 called 500
ms an escape hatch for the probe; it is the required setting for the lever.
"""

import asyncio
import json
import logging
import time

import pytest

from booksmart.feeds.book_reseed import ensure_book_seeded

WAIT_S = 0.05
TIMEOUT_S = 0.15
DELAY_MS = 500
TICK_SIZE = 0.1
SYMBOL = "GCZ6"
EXCHANGE = "COMEX"


class FakeNats:
    """Records what was published, and when, without a broker."""

    def __init__(self) -> None:
        self.published: list[tuple[str, dict, float]] = []

    async def publish(self, subject: str, payload: bytes) -> None:
        self.published.append((subject, json.loads(payload.decode()), time.monotonic()))


class FakeBook:
    """The two OrderBook methods the lever reads, and nothing else."""

    def __init__(self, *, seeded: bool = False) -> None:
        self._seeded = seeded
        self.levels: list[tuple[float, str, int, float]] = []

    def is_seeded(self) -> bool:
        return self._seeded

    def mark_seeded(self) -> None:
        self._seeded = True

    def level_count(self) -> int:
        return len(self.levels)

    def get_resting_levels(self) -> list[tuple[float, str, int, float]]:
        return list(self.levels)


def _call(nats: FakeNats, book: FakeBook, drain: asyncio.Event, **overrides):
    kwargs = {
        "drain_live": drain,
        "wait_s": WAIT_S,
        "timeout_s": TIMEOUT_S,
        "delay_ms": DELAY_MS,
        "enabled": True,
        "tick_size": TICK_SIZE,
    }
    kwargs.update(overrides)
    return ensure_book_seeded(nats, book, SYMBOL, EXCHANGE, **kwargs)


async def test_no_command_while_drain_never_goes_live() -> None:
    """The wait cannot start at all until the feed is draining."""
    nats, book = FakeNats(), FakeBook(seeded=False)
    drain = asyncio.Event()

    with pytest.raises(asyncio.TimeoutError):
        await asyncio.wait_for(_call(nats, book, drain), timeout=WAIT_S * 6)

    assert nats.published == []


async def test_wait_starts_only_after_drain_goes_live() -> None:
    """The wait is measured FROM the drain going live, not from the call."""
    nats, book = FakeNats(), FakeBook(seeded=False)
    drain = asyncio.Event()

    async def go_live_late() -> float:
        await asyncio.sleep(WAIT_S * 3)
        drain.set()
        return time.monotonic()

    live_task = asyncio.create_task(go_live_late())
    await _call(nats, book, drain)
    live_at = await live_task

    assert len(nats.published) == 1
    published_at = nats.published[0][2]
    # The loop is allowed to fire a timer up to its own clock resolution early:
    # BaseEventLoop._run_once compares against `self.time() + _clock_resolution`.
    # On the ProactorEventLoop that is 15.625 ms against this 50 ms wait, and
    # measured here `asyncio.sleep(0.05)` came back short 28 times in 300, worst
    # case by 4.0 ms. Asserting the nominal wait made this flake at about that
    # rate. Subtracting the resolution keeps the pin: the mutant that sleeps
    # before awaiting the drain publishes within a millisecond of the set, which
    # is nowhere near this bar.
    loop_slack = asyncio.get_running_loop()._clock_resolution
    assert published_at - live_at >= WAIT_S - loop_slack


async def test_no_reseed_when_book_seeded_within_wait() -> None:
    """A book that seeds on the normal path is left alone."""
    nats, book = FakeNats(), FakeBook(seeded=False)
    drain = asyncio.Event()
    drain.set()

    async def seed_during_wait() -> None:
        await asyncio.sleep(WAIT_S / 2)
        book.mark_seeded()

    seeder = asyncio.create_task(seed_during_wait())
    await _call(nats, book, drain)
    await seeder

    assert nats.published == []


async def test_reseed_published_when_book_unseeded() -> None:
    """Exactly one reseed, on the right subject, in the frame the bridge reads."""
    nats, book = FakeNats(), FakeBook(seeded=False)
    drain = asyncio.Event()
    drain.set()

    await _call(nats, book, drain)

    assert len(nats.published) == 1
    subject, cmd, _ = nats.published[0]
    assert subject == "rithmic.command"
    assert cmd == {
        "action": "reseed",
        "symbol": SYMBOL,
        "exchange": EXCHANGE,
        "delay_ms": DELAY_MS,
    }


async def test_reseed_attempted_once() -> None:
    """A snapshot that never arrives does not become a retry loop."""
    nats, book = FakeNats(), FakeBook(seeded=False)
    drain = asyncio.Event()
    drain.set()

    await _call(nats, book, drain)

    assert len(nats.published) == 1


async def test_disabled_publishes_nothing(caplog) -> None:
    """Disabled returns at once and never touches the drain, the wire, or the log.

    The log clause is the one step 13's control reads. Its flag-off arm expects
    no ``book.reseed_*`` line at all, and that is only correct while the guard
    returns above every logging call in this module. A line added here would
    change no behaviour, break no other test, and turn that arm's criterion into
    a false negative. Measured 2026-08-21 as part of D347.
    """
    caplog.set_level(logging.INFO, logger="booksmart.feeds.book_reseed")
    nats, book = FakeNats(), FakeBook(seeded=False)
    drain = asyncio.Event()

    await asyncio.wait_for(_call(nats, book, drain, enabled=False), timeout=WAIT_S * 6)

    assert nats.published == []
    assert [r.getMessage() for r in caplog.records if r.name == "booksmart.feeds.book_reseed"] == []
