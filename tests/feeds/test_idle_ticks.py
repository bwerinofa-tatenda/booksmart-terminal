"""The feed consumer's stream: order, idle ticks, and what a backlog costs the loop.

`stream_with_idle_ticks` sits between every feed and `process_feed`. These drive
real feeds through it and read only what it yields, and how many event-loop
turns pass while it yields them.
"""

from __future__ import annotations

import asyncio
import inspect
import json
from contextlib import aclosing
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.types import BBOEvent
from booksmart.feeds.idle_ticks import IDLE_TICK_SECONDS, stream_with_idle_ticks
from booksmart.feeds.simulator.replay_feed import ReplayFeed

try:
    import msgpack  # noqa: F401
    import nats  # noqa: F401

    from booksmart.feeds.nats_feed import NatsFeed, NatsFeedConfig

    HAS_NATS = True
except ImportError:
    HAS_NATS = False

needs_nats = pytest.mark.skipif(not HAS_NATS, reason="nats-py / msgpack not installed")

_T0 = datetime(2026, 10, 2, 14, 30, tzinfo=timezone.utc)
_WAIT_S = 5


def _quote(number: int) -> BBOEvent:
    """A quote that carries its place in the sequence in `bid_size`."""
    return BBOEvent(
        instrument="NQZ6", timestamp=_T0, bid=21000.0, bid_size=number, ask=21000.25, ask_size=1
    )


def _backlogged_feed(count: int) -> NatsFeed:
    """A connected feed with `count` quotes already queued, numbered from 0."""
    feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
    feed._connected = True
    for number in range(count):
        feed._enqueue_event(_quote(number))
    return feed


class _LoopTurns:
    """Counts event-loop turns with a task that is ready on every one of them."""

    def __init__(self) -> None:
        self.count = 0
        self._task: asyncio.Task | None = None

    async def __aenter__(self) -> _LoopTurns:
        self._task = asyncio.create_task(self._spin())
        await asyncio.sleep(0)
        return self

    async def __aexit__(self, *exc_info) -> None:
        self._task.cancel()
        await asyncio.gather(self._task, return_exceptions=True)

    async def _spin(self) -> None:
        while True:
            self.count += 1
            await asyncio.sleep(0)


async def _next_item(stream):
    """The stream's next item, an event or an idle tick, or a failure after 5 s."""
    try:
        async with asyncio.timeout(_WAIT_S):
            return await anext(stream)
    except TimeoutError:
        pytest.fail(f"the stream yielded nothing for {_WAIT_S} s")


async def _take_events(stream, count: int, turns: _LoopTurns | None = None):
    """The next `count` events, idle ticks skipped, and the loop turn each arrived on."""
    events: list = []
    arrived_on: list[int] = []
    while len(events) < count:
        item = await _next_item(stream)
        if item is None:
            continue
        events.append(item)
        arrived_on.append(turns.count if turns is not None else 0)
    return events, arrived_on


async def _rest_of(stream, limit: int = 2000) -> list:
    """Every item until the stream ends; fails if it is still going after `limit`."""
    items: list = []
    try:
        async with asyncio.timeout(_WAIT_S):
            async for item in stream:
                items.append(item)
                if len(items) > limit:
                    pytest.fail(f"the stream had not ended after {limit} items")
    except TimeoutError:
        pytest.fail(f"the stream had not ended after {_WAIT_S} s and {len(items)} items")
    return items


def _longest_run_on_one_turn(arrived_on: list[int]) -> int:
    longest = run = 1
    for earlier, later in zip(arrived_on, arrived_on[1:], strict=False):
        run = run + 1 if earlier == later else 1
        longest = max(longest, run)
    return longest


def _one_ms_per_read():
    """A clock that moves 1 ms every time it is read."""
    now = [0.0]

    def clock() -> float:
        now[0] += 0.001
        return now[0]

    return clock


def _timers_armed(monkeypatch) -> list[float]:
    """The deadline of every timer the running loop is asked for from now on."""
    loop = asyncio.get_running_loop()
    armed: list[float] = []
    call_at = loop.call_at

    def counting_call_at(when, callback, *args, **kwargs):
        armed.append(when)
        return call_at(when, callback, *args, **kwargs)

    monkeypatch.setattr(loop, "call_at", counting_call_at)
    return armed


@needs_nats
class TestABacklog:
    async def test_arrives_whole_and_in_order(self):
        feed = _backlogged_feed(600)
        async with aclosing(stream_with_idle_ticks(feed)) as stream:
            events, _ = await _take_events(stream, 600)

        numbers = [event.bid_size for event in events]
        assert numbers == list(range(600)), (
            "600 queued quotes must reach the consumer once each and in queue order; "
            f"the first out of place is at position "
            f"{next(i for i, n in enumerate(numbers) if n != i)}"
        )

    async def test_of_1024_events_costs_the_loop_at_most_16_turns(self):
        feed = _backlogged_feed(1024)
        async with _LoopTurns() as turns, aclosing(stream_with_idle_ticks(feed)) as stream:
            before = turns.count
            events, _ = await _take_events(stream, 1024, turns)
            used = turns.count - before

        assert len(events) == 1024
        assert used <= 16, (
            f"consuming 1,024 already-queued events took {used} event-loop turns "
            f"({used / 1024:.3f} per event); the budget is 16 (0.016 per event), because "
            "a consumer that pays turns per event starves when the loop is slow"
        )

    async def test_of_1024_events_arms_no_timer_per_event(self, monkeypatch):
        feed = _backlogged_feed(1024)
        async with (
            asyncio.timeout(_WAIT_S),
            aclosing(stream_with_idle_ticks(feed, idle_seconds=0.001)) as stream,
        ):
            armed = _timers_armed(monkeypatch)
            for _ in range(1024):
                await anext(stream)
            for_the_backlog = len(armed)
            idle_tick = await anext(stream)
            for_the_idle_wait = len(armed) - for_the_backlog

        assert idle_tick is None, "the item after a consumed backlog must be an idle tick"
        assert for_the_idle_wait >= 1, (
            "the timer count saw no timer for an idle wait of 1 ms, so it could not see "
            "one per event either; this test no longer measures anything"
        )
        assert for_the_backlog <= 16, (
            f"consuming 1,024 already-queued events armed {for_the_backlog} timers "
            f"({for_the_backlog / 1024:.3f} per event); the budget is 16, because a timer "
            "armed and cancelled for every event is the cost the batched stream removes"
        )

    async def test_never_runs_past_256_events_without_a_loop_turn(self):
        feed = _backlogged_feed(1024)
        async with _LoopTurns() as turns, aclosing(stream_with_idle_ticks(feed)) as stream:
            _, arrived_on = await _take_events(stream, 1024, turns)

        longest = _longest_run_on_one_turn(arrived_on)
        assert longest <= 256, (
            f"{longest} events reached the consumer without one event-loop turn between "
            "them; the bound is 256, so the NATS callbacks, the sampler and the recorder "
            "still run during a backlog"
        )

    async def test_hands_the_loop_back_once_a_batch_has_run_10_ms(self):
        feed = _backlogged_feed(1024)
        stream = feed.stream_batched(idle_seconds=IDLE_TICK_SECONDS, clock=_one_ms_per_read())
        async with _LoopTurns() as turns, aclosing(stream):
            _, arrived_on = await _take_events(stream, 1024, turns)

        longest = _longest_run_on_one_turn(arrived_on)
        assert longest <= 16, (
            f"with a clock that moves 1 ms per read, {longest} events reached the consumer "
            "without an event-loop turn; a batch must end once it has run 10 ms, so at "
            "most 16 here"
        )

    async def test_does_not_add_a_turn_for_a_consumer_that_yields_on_every_event(self):
        feed = _backlogged_feed(200)
        stream = feed.stream_batched(idle_seconds=IDLE_TICK_SECONDS, clock=_one_ms_per_read())
        async with _LoopTurns() as turns, aclosing(stream):
            before = turns.count
            for _ in range(200):
                await _next_item(stream)
                await asyncio.sleep(0)
            used = turns.count - before

        assert used <= 204, (
            f"a consumer that gave the loop a turn after each of 200 events was charged "
            f"{used - 200} more turns by the batch's 10 ms bound; the bound counts from the "
            "loop's last turn, so a trade's publish is not followed by a second yield"
        )

    async def test_an_event_on_a_quiet_feed_reaches_the_consumer_on_the_next_turn(self):
        feed = _backlogged_feed(0)
        received: list[int] = []

        async def consume() -> None:
            async with aclosing(stream_with_idle_ticks(feed)) as stream:
                async for item in stream:
                    if item is not None:
                        received.append(item.bid_size)

        consumer = asyncio.create_task(consume())
        for _ in range(10):
            await asyncio.sleep(0)
        turns_waited: list[int] = []
        for number in range(50):
            feed._enqueue_event(_quote(number))
            waited = 0
            while len(received) <= number and waited < 20:
                await asyncio.sleep(0)
                waited += 1
            turns_waited.append(waited)
        consumer.cancel()
        await asyncio.gather(consumer, return_exceptions=True)

        assert received == list(range(50))
        assert max(turns_waited) <= 1, (
            f"an event queued on a quiet feed reached the consumer after {max(turns_waited)} "
            "event-loop turns; the budget is 1, because a waiting consumer that needs a task "
            "per event pays several turns each on a slow loop"
        )

    async def test_a_cancel_ends_a_consumer_parked_on_a_quiet_feed(self):
        feed = _backlogged_feed(0)

        async def consume() -> None:
            async with aclosing(stream_with_idle_ticks(feed)) as stream:
                async for _ in stream:
                    pass

        consumer = asyncio.create_task(consume())
        for _ in range(10):
            await asyncio.sleep(0)
        consumer.cancel()
        await asyncio.gather(consumer, return_exceptions=True)

        assert consumer.cancelled(), (
            "cancelling a consumer parked on a quiet feed must end its task as cancelled; "
            "it ended normally, so the stream swallowed the cancel, and process_feed would "
            "sleep a second and open a new stream at shutdown"
        )

    async def test_stops_at_a_disconnect_and_leaves_the_rest_queued(self):
        feed = _backlogged_feed(600)
        async with aclosing(stream_with_idle_ticks(feed)) as stream:
            await _take_events(stream, 10)
            await feed._on_disconnected()
            rest = await _rest_of(stream)

        after = [item.bid_size for item in rest if item is not None]
        queued = feed.get_status()["event_queue_depth"]
        assert (after, queued) == ([], 590), (
            "a feed that lost its NATS connection ends the stream, as stream() does; "
            f"{len(after)} more events were yielded and {queued} of the 590 stayed queued"
        )


@needs_nats
class TestTheIdleTick:
    async def test_a_silent_feed_yields_idle_ticks_and_then_the_late_event(self):
        feed = _backlogged_feed(0)
        stream = stream_with_idle_ticks(feed, idle_seconds=0)
        async with _LoopTurns() as turns, aclosing(stream):
            before = turns.count
            first_two = [await _next_item(stream), await _next_item(stream)]
            used = turns.count - before
            feed._enqueue_event(_quote(7))
            late, _ = await _take_events(stream, 1)

        assert first_two == [None, None], (
            f"a feed with nothing queued must yield an idle tick per interval, got {first_two}"
        )
        assert used <= 20, (
            f"two idle ticks at an interval of 0 s took {used} event-loop turns; the stream "
            "is not using the interval it was given"
        )
        assert late[0].bid_size == 7, "the event that arrived after the idle ticks was lost"

    async def test_idle_ticks_resume_after_a_backlog_and_nothing_is_repeated(self):
        feed = _backlogged_feed(3)
        async with aclosing(stream_with_idle_ticks(feed, idle_seconds=0)) as stream:
            backlog, _ = await _take_events(stream, 3)
            after_backlog = await _next_item(stream)
            feed._enqueue_event(_quote(3))
            late, _ = await _take_events(stream, 1)

        assert after_backlog is None, (
            "once the backlog is consumed the next item must be an idle tick, got "
            f"quote {getattr(after_backlog, 'bid_size', after_backlog)}"
        )
        assert [e.bid_size for e in backlog + late] == [0, 1, 2, 3]

    def test_defaults_to_one_second(self):
        default = inspect.signature(stream_with_idle_ticks).parameters["idle_seconds"].default
        assert default == IDLE_TICK_SECONDS == 1.0, (
            f"the idle tick is {default} s; the feed watchdog calls 10 s without a tick a "
            "stall and the market-hours gate is checked once per item, so it stays at 1 s"
        )


@pytest.mark.medium
async def test_a_replay_feed_runs_through_the_same_stream(tmp_path):
    recording = tmp_path / "three_quotes.jsonl"
    recording.write_text(
        "".join(
            json.dumps(
                {
                    "type": "bbo",
                    "instrument": "GCZ6",
                    "timestamp": (_T0 + timedelta(seconds=number)).isoformat(),
                    "bid": 3299.9,
                    "bid_size": number,
                    "ask": 3300.1,
                    "ask_size": 5,
                }
            )
            + "\n"
            for number in range(3)
        ),
        encoding="utf-8",
    )
    feed = ReplayFeed(str(recording), speed=0, loop=False)
    await feed.connect()

    async with aclosing(stream_with_idle_ticks(feed)) as stream:
        items = await _rest_of(stream)

    assert [getattr(item, "bid_size", item) for item in items] == [0, 1, 2], (
        "a feed with no queue to drain must still yield its events in order and end "
        "when the recording does"
    )
