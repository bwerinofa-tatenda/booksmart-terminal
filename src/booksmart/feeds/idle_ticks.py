"""One-second idle ticks over a feed's event stream, without changing BaseFeed."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from contextlib import aclosing
from typing import Any

from .base import BaseFeed

# The consumer must wake at least this often on a silent tape: the feed watchdog
# and the market-hours gate both run once per item (consumer_stall.py).
IDLE_TICK_SECONDS = 1.0


async def stream_with_idle_ticks(
    feed: BaseFeed, *, idle_seconds: float = IDLE_TICK_SECONDS
) -> AsyncIterator[Any]:
    """Yield the feed's events in order, and None after each idle interval."""
    batched = getattr(feed, "stream_batched", None)
    if batched is not None:
        async with aclosing(batched(idle_seconds=idle_seconds)) as items:
            async for item in items:
                yield item
        return
    iterator = feed.stream().__aiter__()
    pending_event = asyncio.create_task(anext(iterator))
    try:
        while True:
            done, _ = await asyncio.wait({pending_event}, timeout=idle_seconds)
            if not done:
                yield None
                continue
            try:
                event = pending_event.result()
            except StopAsyncIteration:
                return
            pending_event = asyncio.create_task(anext(iterator))
            yield event
    finally:
        if not pending_event.done():
            pending_event.cancel()
            await asyncio.gather(pending_event, return_exceptions=True)
