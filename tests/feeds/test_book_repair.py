"""The mid-session reseed that repairs a book a queue overflow unseeded.

A scenario clock drives the loop: its `sleep` advances fake time and plays the
scheduled changes to the book and the queue, so nothing waits on the wall
clock. `_Stop` ends a scenario whose loop is expected to still be running.
"""

from __future__ import annotations

import json
import logging

import pytest

from booksmart.feeds import book_reseed
from booksmart.feeds.book_reseed import repair_book_seed
from booksmart.feeds.rithmic.order_book import OrderBook

SUBJECT = "rithmic.command"
EXCHANGE = "CME"
DELAY_MS = 500
TIMEOUT_S = 30.0
TICK_SIZE = 0.25


class _Stop(Exception):
    """The scenario clock reached its end time."""


class _Scenario:
    def __init__(self, *, end_at: float) -> None:
        self.now = 0.0
        self.end_at = end_at
        self.depth = 0
        self.evictions = 0
        self._actions: list[tuple[float, object]] = []

    def at(self, when: float, action) -> None:
        self._actions.append((when, action))
        self._actions.sort(key=lambda item: item[0])

    def depth_to(self, depth: int):
        def action() -> None:
            self.depth = depth

        return action

    def clock(self) -> float:
        return self.now

    def pressure(self) -> tuple[int, int]:
        return self.depth, self.evictions

    async def sleep(self, seconds: float) -> None:
        self.now = round(self.now + seconds, 6)
        while self._actions and self._actions[0][0] <= self.now:
            _, action = self._actions.pop(0)
            action()
        if self.now >= self.end_at:
            raise _Stop


def _seed(book: OrderBook) -> None:
    book.replace_mbp_levels([(20999.75, 4)], [(21000.0, 5)], update_type=3)


class _Nats:
    """Records each publish at scenario time, and seeds the book `seed_after` s later."""

    def __init__(self, scenario, book, *, seed_after, fail_first=False) -> None:
        self.scenario = scenario
        self.book = book
        self.seed_after = seed_after
        self.fail_first = fail_first
        self.published: list[tuple[str, dict, float]] = []

    async def publish(self, subject: str, payload: bytes) -> None:
        self.published.append((subject, json.loads(payload.decode()), self.scenario.now))
        if self.fail_first and len(self.published) == 1:
            raise ConnectionError("nats publish failed")
        if self.seed_after is not None:
            self.scenario.at(self.scenario.now + self.seed_after, lambda: _seed(self.book))


def _setup(*, end_at: float, seed_after: float | None = 2.0, fail_first: bool = False):
    scenario = _Scenario(end_at=end_at)
    book = OrderBook()
    _seed(book)
    nats = _Nats(scenario, book, seed_after=seed_after, fail_first=fail_first)
    return scenario, book, nats


def _lose(scenario: _Scenario, book: OrderBook, when: float) -> None:
    """At `when` an eviction unseeds the book and moves the MBP eviction counter."""

    def action() -> None:
        book.mark_unseeded()
        scenario.evictions += 1

    scenario.at(when, action)


async def _run(scenario, book, nats, symbol=lambda: "NQZ6") -> None:
    await repair_book_seed(
        nats,
        book,
        symbol,
        EXCHANGE,
        pressure=scenario.pressure,
        timeout_s=TIMEOUT_S,
        delay_ms=DELAY_MS,
        tick_size=TICK_SIZE,
        sleep=scenario.sleep,
        clock=scenario.clock,
    )


def _times(nats: _Nats) -> list[float]:
    return [at for _, _, at in nats.published]


async def test_reseeds_once_the_queue_settles_after_the_grace() -> None:
    scenario, book, nats = _setup(end_at=60.0)
    _lose(scenario, book, 5.0)
    scenario.at(5.0, scenario.depth_to(40_000))
    scenario.at(20.0, scenario.depth_to(500))

    with pytest.raises(_Stop):
        await _run(scenario, book, nats)

    frame = {"action": "reseed", "symbol": "NQZ6", "exchange": EXCHANGE, "delay_ms": DELAY_MS}
    assert nats.published == [(SUBJECT, frame, 35.0)], (
        f"expected one reseed at t=35 (loss at 5 plus the 30 s grace), got {nats.published}"
    )


async def test_no_reseed_while_book_evictions_continue() -> None:
    scenario, book, nats = _setup(end_at=120.0)
    _lose(scenario, book, 5.0)

    def evict() -> None:
        scenario.evictions += 1

    for when in range(10, 120, 5):
        scenario.at(float(when), evict)

    with pytest.raises(_Stop):
        await _run(scenario, book, nats)

    assert _times(nats) == [], f"reseeded while evictions were still moving: {_times(nats)}"


async def test_no_reseed_while_the_queue_is_deep() -> None:
    scenario, book, nats = _setup(end_at=120.0)
    scenario.depth = book_reseed._REPAIR_MAX_DEPTH + 1
    _lose(scenario, book, 5.0)

    with pytest.raises(_Stop):
        await _run(scenario, book, nats)

    assert _times(nats) == [], f"reseeded into a queue past the depth limit: {_times(nats)}"


async def test_reseeds_with_the_queue_exactly_at_the_depth_limit() -> None:
    scenario, book, nats = _setup(end_at=60.0)
    scenario.depth = book_reseed._REPAIR_MAX_DEPTH
    _lose(scenario, book, 5.0)

    with pytest.raises(_Stop):
        await _run(scenario, book, nats)

    assert _times(nats) == [35.0], f"the depth limit is inclusive; got {_times(nats)}"


async def test_no_reseed_for_a_book_never_seeded_on_this_connection() -> None:
    scenario = _Scenario(end_at=200.0)
    book = OrderBook()
    nats = _Nats(scenario, book, seed_after=2.0)

    with pytest.raises(_Stop):
        await _run(scenario, book, nats)

    assert _times(nats) == [], f"reseeded a book never seen seeded: {_times(nats)}"


async def test_no_reseed_when_the_book_reseeds_itself_inside_the_grace() -> None:
    scenario, book, nats = _setup(end_at=100.0)
    _lose(scenario, book, 5.0)
    scenario.at(20.0, lambda: _seed(book))

    with pytest.raises(_Stop):
        await _run(scenario, book, nats)

    assert _times(nats) == [], f"reseeded a book a queued image restored: {_times(nats)}"


async def test_a_timed_out_reseed_doubles_the_wait() -> None:
    scenario, book, nats = _setup(end_at=2_000.0, seed_after=None)
    _lose(scenario, book, 5.0)

    with pytest.raises(_Stop):
        await _run(scenario, book, nats)

    assert _times(nats) == [35.0, 635.0, 1_835.0], (
        f"expected waits of 600 s then 1,200 s after timeouts, got {_times(nats)}"
    )


async def test_the_loop_returns_at_its_attempt_cap(caplog) -> None:
    caplog.set_level(logging.WARNING, logger="booksmart.feeds.book_reseed")
    scenario, book, nats = _setup(end_at=100_000.0, seed_after=None)
    _lose(scenario, book, 5.0)

    await _run(scenario, book, nats)

    assert len(nats.published) == book_reseed._REPAIR_MAX_ATTEMPTS, (
        f"expected {book_reseed._REPAIR_MAX_ATTEMPTS} requests, got {len(nats.published)}"
    )
    assert any(r.getMessage().startswith("book.repair_cap_reached") for r in caplog.records)


async def test_a_success_holds_the_next_reseed_for_the_minimum_interval() -> None:
    scenario, book, nats = _setup(end_at=800.0)
    _lose(scenario, book, 5.0)
    _lose(scenario, book, 100.0)
    _lose(scenario, book, 700.0)

    with pytest.raises(_Stop):
        await _run(scenario, book, nats)

    assert _times(nats) == [35.0, 335.0, 730.0], (
        f"expected 300 s spacing after a success and a fresh grace per loss, got {_times(nats)}"
    )


async def test_the_symbol_is_read_when_the_reseed_fires() -> None:
    scenario, book, nats = _setup(end_at=60.0)
    current = ["NQZ6"]

    def roll() -> None:
        current[0] = "NQH7"

    _lose(scenario, book, 5.0)
    scenario.at(10.0, roll)

    with pytest.raises(_Stop):
        await _run(scenario, book, nats, symbol=lambda: current[0])

    symbols = [frame["symbol"] for _, frame, _ in nats.published]
    assert symbols == ["NQH7"], f"a roll at t=10 must reach the request at t=35, got {symbols}"


async def test_a_failed_publish_backs_off_and_the_loop_survives() -> None:
    scenario, book, nats = _setup(end_at=1_000.0, fail_first=True)
    _lose(scenario, book, 5.0)
    _lose(scenario, book, 700.0)

    with pytest.raises(_Stop):
        await _run(scenario, book, nats)

    assert _times(nats) == [35.0, 635.0, 935.0], (
        f"expected a 600 s wait after the failure and 300 s after the success, got {_times(nats)}"
    )
