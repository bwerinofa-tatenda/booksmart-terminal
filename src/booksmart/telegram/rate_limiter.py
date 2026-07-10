"""Per-chat token-bucket rate limiter for Telegram sends.

Telegram enforces roughly 20 messages/minute per group chat (and ~30 msg/s
bot-globally). With more than one live chat sharing the bot, one chat's burst
must not exhaust another's budget or trip Telegram's 429s. This module gives
every ``chat_id`` its own token bucket at the single send choke point
(``BookSmartBot._send_to_topic``), so throttling is isolated per chat.

The clock and sleep are injected so unit tests drive them with a fake clock.
"""

from __future__ import annotations

import asyncio
import time
from collections.abc import Awaitable, Callable

# Telegram's documented per-group ceiling. Bucket capacity == this count, so a
# freshly idle chat may burst up to a minute's worth of messages, then settles
# to the steady refill rate.
DEFAULT_MESSAGES_PER_MINUTE = 20


class _TokenBucket:
    """A single chat's token bucket.

    ``capacity`` tokens refill continuously at ``refill_rate`` tokens/second.
    Tokens are clamped to ``[0, capacity]``; a token is consumed only when at
    least one whole token is present.
    """

    __slots__ = ("capacity", "refill_rate", "_tokens", "_updated", "lock")

    def __init__(self, capacity: float, refill_rate: float, now: float) -> None:
        self.capacity = capacity
        self.refill_rate = refill_rate
        self._tokens = capacity
        self._updated = now
        self.lock = asyncio.Lock()

    def _refill(self, now: float) -> None:
        elapsed = now - self._updated
        if elapsed > 0:
            self._tokens = min(self.capacity, self._tokens + elapsed * self.refill_rate)
            self._updated = now

    def wait_time(self, now: float) -> float:
        """Seconds until a whole token is available (0.0 if one is ready now)."""
        self._refill(now)
        if self._tokens >= 1.0:
            return 0.0
        return (1.0 - self._tokens) / self.refill_rate

    def consume(self, now: float) -> None:
        """Consume one token. Callers ensure ``wait_time(now) == 0`` first."""
        self._refill(now)
        self._tokens -= 1.0


class ChatRateLimiter:
    """Token-bucket rate limiter keyed by ``chat_id``.

    Each chat gets its own bucket lazily on first use. ``acquire`` blocks (via
    the injected ``sleep``) until the chat has a token, then consumes it.
    """

    def __init__(
        self,
        messages_per_minute: float = DEFAULT_MESSAGES_PER_MINUTE,
        *,
        capacity: float | None = None,
        time_fn: Callable[[], float] = time.monotonic,
        sleep_fn: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> None:
        if messages_per_minute <= 0:
            raise ValueError("messages_per_minute must be positive")
        self._refill_rate = messages_per_minute / 60.0
        self._capacity = messages_per_minute if capacity is None else capacity
        if self._capacity <= 0:
            raise ValueError("capacity must be positive")
        self._time_fn = time_fn
        self._sleep_fn = sleep_fn
        self._buckets: dict[str, _TokenBucket] = {}

    def _bucket(self, chat_id: str) -> _TokenBucket:
        bucket = self._buckets.get(chat_id)
        if bucket is None:
            bucket = _TokenBucket(self._capacity, self._refill_rate, self._time_fn())
            self._buckets[chat_id] = bucket
        return bucket

    async def acquire(self, chat_id: str) -> float:
        """Block until ``chat_id`` has a token, then consume one.

        Returns the total seconds waited (0.0 when a token was already free).
        Acquisition is serialized per chat, so concurrent sends to one chat
        share its budget in order while other chats are unaffected.
        """
        bucket = self._bucket(chat_id)
        waited = 0.0
        async with bucket.lock:
            while True:
                wait = bucket.wait_time(self._time_fn())
                if wait <= 0.0:
                    bucket.consume(self._time_fn())
                    return waited
                waited += wait
                await self._sleep_fn(wait)
