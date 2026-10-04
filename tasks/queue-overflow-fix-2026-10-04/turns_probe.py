"""Count event-loop turns the feed consumer's stream costs. In memory; reads and writes nothing.

Host:      PYTHONPATH=src python tasks/queue-overflow-fix-2026-10-04/turns_probe.py
Container: pipe this file to `python -B -` inside a product container (PowerShell, via cmd /c).
"""

import asyncio
import sys

from booksmart.feeds.idle_ticks import stream_with_idle_ticks
from booksmart.feeds.nats_feed import NatsFeed, NatsFeedConfig


def _feed(queued: int) -> NatsFeed:
    feed = NatsFeed(config=NatsFeedConfig(url="nats://probe:4222"))
    feed._connected = True
    for number in range(queued):
        feed._event_queue.put_nowait(number)
    return feed


async def _backlog_turns(queued: int) -> tuple[int, bool]:
    feed = _feed(queued)
    turns = 0

    async def spin() -> None:
        nonlocal turns
        while True:
            turns += 1
            await asyncio.sleep(0)

    spinner = asyncio.create_task(spin())
    await asyncio.sleep(0)
    start = turns
    got = []
    stream = stream_with_idle_ticks(feed)
    async for item in stream:
        if item is not None:
            got.append(item)
        if len(got) == queued:
            break
    used = turns - start
    await stream.aclose()
    spinner.cancel()
    return used, got == list(range(queued))


async def _quiet_feed_turns(events: int = 50) -> int:
    feed = _feed(0)
    got = []

    async def consume() -> None:
        async for item in stream_with_idle_ticks(feed):
            if item is not None:
                got.append(item)

    consumer = asyncio.create_task(consume())
    for _ in range(10):
        await asyncio.sleep(0)
    worst = 0
    for number in range(events):
        feed._event_queue.put_nowait(number)
        waited = 0
        while len(got) <= number and waited < 50:
            await asyncio.sleep(0)
            waited += 1
        worst = max(worst, waited)
    consumer.cancel()
    await asyncio.gather(consumer, return_exceptions=True)
    return worst


async def main() -> None:
    print("python", sys.version.split()[0])
    for queued in (1024, 5000):
        used, in_order = await _backlog_turns(queued)
        print(f"backlog {queued}: turns={used} per_event={used / queued:.4f} in_order={in_order}")
    print(f"quiet feed: turns from arrival to delivery, worst of 50 = {await _quiet_feed_turns()}")


asyncio.run(main())
