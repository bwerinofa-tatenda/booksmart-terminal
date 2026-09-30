"""The book re-seed lever: ask the bridge for a fresh image the book has lost.

C3 step 11. Rithmic sends one SNAPSHOT_IMAGE per subscription and the bridge
de-duplicates a repeat subscribe, so a process that rejoins a stream Rithmic
already holds never receives another image. The reconstructed book then starts
empty and learns a price level only when something at that level changes. This
asks the bridge to cycle the market-data subscription for one symbol, which is
the only thing that makes Rithmic send another image.

Measured 2026-08-21, and it narrows which restarts this covers. A GRACEFUL stop
publishes an unsubscribe on the way out, so the bridge drops the key and the
next boot's subscribe is a first subscription that Rithmic owes an image. A
graceful restart therefore re-seeds on its own and reaches the skip branch
below, which is what both a deploy and a plain restart of the product container
returned that morning. The sentence this replaces read "a BRIDGE restart
re-seeds and a PYTHON restart does not", and the second half of that is true
only when no unsubscribe was sent: a SIGKILL, an OOM kill, or a hard crash.
That is this lever's domain, and no ordinary restart reproduces it.

Two things here are load-bearing and neither is obvious from the code.

The wait is measured from the feed going live, not from the call. B2 is the
defect where the window is consumed before the tick stream is draining: the
seeded check then runs against a book that never had a chance to fill, and a
re-seed fires on every start whether or not one was needed.

The 500 ms default delay is not a retry cushion. D279 measured the zero-delay
re-seed failing 2 of 2 while 100 ms and 500 ms passed 3 of 3, so the threshold
sits inside (0, 100] ms and the two frames race. At zero the resubscribe takes
effect and no image is delivered, which is worse than a dropped subscription
because the stream stays live and looks healthy from every angle a caller can
see.

A book can also lose its image mid-session: a queue overflow evicts MBP
updates, and `NatsFeed` then marks the book unseeded. `repair_book_seed` asks
again once the evictions stop and the queue drains. Each request cycles trades
and quotes as well as the book (0.62 s of tape on the one measured), and holds
the bridge's only command loop for `delay_ms`, so the requests are spaced and
capped per connection (tasks/book-repair-2026-09-30.md).
"""

from __future__ import annotations

import asyncio
import json
import logging
import time
from collections.abc import Awaitable, Callable, Mapping

from .rithmic.order_book import SEED_WAIT_SECONDS

logger = logging.getLogger(__name__)

_COMMAND_SUBJECT = "rithmic.command"
# The book exposes no event to await on, so the post-request wait polls the
# seed flag. Cheap against a 30 s timeout and it bounds the reported latency.
_POLL_SECONDS = 0.05
# C-D12's window, in ticks either side of the mid.
_GEOMETRY_TICKS = 512
# repair_book_seed's trigger, spacing and cap. The values and their reasons are
# DC4 and DC5 in tasks/book-repair-2026-09-30.md.
_REPAIR_POLL_S = 1.0
_REPAIR_SETTLE_S = 10.0
_REPAIR_MAX_DEPTH = 1_000
_REPAIR_MIN_INTERVAL_S = 300.0
_REPAIR_MAX_INTERVAL_S = 1_800.0
_REPAIR_MAX_ATTEMPTS = 20


async def ensure_book_seeded(
    nats_client,
    order_book,
    symbol: str,
    exchange: str,
    *,
    drain_live: asyncio.Event,
    wait_s: float,
    timeout_s: float,
    delay_ms: int,
    enabled: bool,
    tick_size: float,
    drop_counts: Callable[[], Mapping[str, int]] | None = None,
) -> None:
    """Re-seed the book once, if it has not seeded on its own.

    Held as a fire-and-forget task so startup is not blocked. Publishes at most
    one command: a retry loop would queue frames behind the bridge's own delay,
    which head-of-line blocks every other command on ``rithmic.command``. A book
    that loses its image later is ``repair_book_seed``'s job, and that loop's
    spacing and cap are what bound the same blocking there.
    """
    if not enabled:
        return

    await drain_live.wait()
    await asyncio.sleep(wait_s)

    if order_book.is_seeded():
        logger.info(
            "book.reseed_skipped_seeded: %s:%s level_count=%s",
            symbol,
            exchange,
            order_book.level_count(),
        )
        return

    await _request_reseed(
        nats_client,
        order_book,
        symbol,
        exchange,
        delay_ms=delay_ms,
        timeout_s=timeout_s,
        tick_size=tick_size,
        drop_counts=drop_counts,
    )


async def _request_reseed(
    nats_client,
    order_book,
    symbol: str,
    exchange: str,
    *,
    delay_ms: int,
    timeout_s: float,
    tick_size: float,
    drop_counts: Callable[[], Mapping[str, int]] | None = None,
    sleep: Callable[[float], Awaitable[object]] = asyncio.sleep,
    clock: Callable[[], float] = time.monotonic,
) -> bool:
    """Publish one reseed command and wait for the image. True if the book seeded."""
    command = {
        "action": "reseed",
        "symbol": symbol,
        "exchange": exchange,
        "delay_ms": delay_ms,
    }
    await nats_client.publish(_COMMAND_SUBJECT, json.dumps(command).encode())
    requested_at = clock()
    logger.info(
        "book.reseed_requested: %s:%s delay_ms=%s level_count=%s drops=%s",
        symbol,
        exchange,
        delay_ms,
        order_book.level_count(),
        dict(drop_counts()) if drop_counts is not None else {},
    )

    deadline = requested_at + timeout_s
    while clock() < deadline:
        await sleep(_POLL_SECONDS)
        if order_book.is_seeded():
            geometry = _geometry(order_book, tick_size)
            logger.info(
                "book.reseed_seeded: %s:%s elapsed_s=%.3f bid_levels=%s "
                "ask_levels=%s min_price=%s max_price=%s near_mid_levels=%s",
                symbol,
                exchange,
                clock() - requested_at,
                geometry["bid_levels"],
                geometry["ask_levels"],
                geometry["min_price"],
                geometry["max_price"],
                geometry["near_mid_levels"],
            )
            return True

    logger.warning(
        "book.reseed_timeout: %s:%s timeout_s=%s level_count=%s",
        symbol,
        exchange,
        timeout_s,
        order_book.level_count(),
    )
    return False


async def repair_book_seed(
    nats_client,
    order_book,
    symbol: Callable[[], str],
    exchange: str,
    *,
    pressure: Callable[[], tuple[int, int]],
    timeout_s: float,
    delay_ms: int,
    tick_size: float,
    sleep: Callable[[float], Awaitable[object]] = asyncio.sleep,
    clock: Callable[[], float] = time.monotonic,
) -> None:
    """Re-seed the book each time it loses its image mid-session, once the queue settles.

    Args:
        symbol: read when a request fires, because a roll changes it mid-connection.
        pressure: returns (event queue depth, MBP evictions so far).
    """
    armed = False
    lost_at: float | None = None
    _, last_evictions = pressure()
    evictions_moved_at = clock()
    interval = _REPAIR_MIN_INTERVAL_S
    next_allowed_at = 0.0
    attempts = 0
    while True:
        await sleep(_REPAIR_POLL_S)
        now = clock()
        depth, evictions = pressure()
        if evictions != last_evictions:
            last_evictions = evictions
            evictions_moved_at = now
        if order_book.is_seeded():
            armed = True
            lost_at = None
            continue
        if not armed:
            continue
        if lost_at is None:
            lost_at = now
        if (
            now - lost_at < SEED_WAIT_SECONDS
            or now - evictions_moved_at < _REPAIR_SETTLE_S
            or depth > _REPAIR_MAX_DEPTH
            or now < next_allowed_at
        ):
            continue

        attempts += 1
        logger.info(
            "book.repair_requested: attempt=%s depth=%s mbp_evictions=%s unseeded_s=%.1f",
            attempts,
            depth,
            evictions,
            now - lost_at,
        )
        try:
            seeded = await _request_reseed(
                nats_client,
                order_book,
                symbol(),
                exchange,
                delay_ms=delay_ms,
                timeout_s=timeout_s,
                tick_size=tick_size,
                drop_counts=lambda: {"queue_mbp": pressure()[1]},
                sleep=sleep,
                clock=clock,
            )
        except Exception:
            logger.warning("book.repair_failed: attempt=%s", attempts, exc_info=True)
            seeded = False
        if seeded:
            interval = _REPAIR_MIN_INTERVAL_S
        else:
            interval = min(interval * 2, _REPAIR_MAX_INTERVAL_S)
        next_allowed_at = now + interval
        if attempts >= _REPAIR_MAX_ATTEMPTS:
            logger.warning("book.repair_cap_reached: attempts=%s", attempts)
            return


def _geometry(order_book, tick_size: float) -> dict[str, object]:
    """C-D12's snapshot geometry, which is what makes C measure D7 for free.

    ``near_mid_levels`` is None rather than 0 when the book has no two-sided
    quote, because there is no mid to measure from and a zero would read as a
    measurement that found nothing.
    """
    levels = order_book.get_resting_levels()
    bids = [price for price, side, *_ in levels if side == "BUY"]
    asks = [price for price, side, *_ in levels if side == "SELL"]
    prices = [price for price, *_ in levels]

    near_mid: int | None = None
    if bids and asks:
        mid = (max(bids) + min(asks)) / 2.0
        band = _GEOMETRY_TICKS * tick_size
        near_mid = sum(1 for price in prices if abs(price - mid) <= band)

    return {
        "bid_levels": len(bids),
        "ask_levels": len(asks),
        "min_price": min(prices) if prices else None,
        "max_price": max(prices) if prices else None,
        "near_mid_levels": near_mid,
    }
