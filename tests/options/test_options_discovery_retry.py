"""A served cache is a degraded state, so the retry loop must not stop on it.

A cached chain fills ``_subscribed_symbols`` and sets a nonzero
``_last_discovered_count``, so both the start condition in ``subscribe_chain``
and the loop's own exit check read the fallback as recovery. The discriminator
is ``_cached_chain_age_days``, already maintained on both edges. The 2026-08-28
outage this comes from, and the rejected alternatives: D487.
"""

from __future__ import annotations

import asyncio
import importlib.util
from datetime import datetime, timezone

import pytest

pytestmark = pytest.mark.skipif(
    not (importlib.util.find_spec("msgpack") and importlib.util.find_spec("nats")),
    reason="nats-py / msgpack not installed",
)


class _AlwaysOpen:
    def is_open(self) -> bool:
        return True


class _FakeNats:
    """Enough of a client for the connected guard; the bridge is never asked."""

    is_connected = True


def _feed():
    from booksmart.options.feeds.nats_options_feed import NatsOptionsFeed

    feed = NatsOptionsFeed(market_hours=_AlwaysOpen())
    feed._connected = True
    feed._shared_nc = _FakeNats()
    feed._spot_price = 4574.5
    feed._spot_price_ts = datetime.now(timezone.utc)
    return feed


def _serving_a_cached_chain(feed) -> None:
    """The exact post-fallback state: populated, quoting, second-hand."""
    feed._subscribe_requested_underlying = "GC"
    feed._last_discovered_count = 2
    feed._last_matched_count = 2
    feed._subscribed_symbols = {"OGZ6 C4600"}
    feed._cached_chain_age_days = 0.2


def _no_waiting(monkeypatch, *, cap: int = 10):
    """Collapse the 60/120/300s backoff, and bound the loop so a bug cannot hang."""
    slept: list[float] = []

    async def _sleep(delay, *args, **kwargs):
        slept.append(delay)
        if len(slept) > cap:
            raise asyncio.CancelledError

    monkeypatch.setattr(asyncio, "sleep", _sleep)
    return slept


async def test_the_retry_loop_keeps_going_while_a_cached_chain_is_served(monkeypatch):
    """Red today: the loop returns on its first check and never re-discovers."""
    feed = _feed()
    _serving_a_cached_chain(feed)
    _no_waiting(monkeypatch)
    attempts = []

    async def _attempt(underlying, spot):
        attempts.append((underlying, spot))
        feed._cached_chain_age_days = None

    monkeypatch.setattr(feed, "_do_subscribe_chain", _attempt)

    await feed._discovery_retry_loop("GC")

    assert attempts == [("GC", 4574.5)]


async def test_a_retry_that_falls_back_again_is_not_recovery(monkeypatch):
    """The tail check, which the entry check alone does not pin.

    A retry that times out and serves the cache a second time leaves the feed
    exactly where it started, so the loop has to keep going rather than read
    its own attempt as success.
    """
    feed = _feed()
    _serving_a_cached_chain(feed)
    _no_waiting(monkeypatch)
    attempts = []

    async def _attempt(underlying, spot):
        attempts.append(spot)
        if len(attempts) > 1:
            feed._cached_chain_age_days = None

    monkeypatch.setattr(feed, "_do_subscribe_chain", _attempt)

    await feed._discovery_retry_loop("GC")

    assert len(attempts) == 2


async def test_a_first_hand_chain_stops_the_retry_loop(monkeypatch):
    """The control. Recovery still ends the loop, so this is not retry-forever."""
    feed = _feed()
    _serving_a_cached_chain(feed)
    feed._cached_chain_age_days = None
    _no_waiting(monkeypatch)
    attempts = []

    async def _attempt(underlying, spot):
        attempts.append((underlying, spot))

    monkeypatch.setattr(feed, "_do_subscribe_chain", _attempt)

    await feed._discovery_retry_loop("GC")

    assert attempts == []


async def test_a_subscribe_ending_on_a_cached_chain_starts_the_retry_loop(monkeypatch):
    """The other half of the defect, and the one the outage actually took.

    Nothing was empty and nothing errored, so the start condition never fired
    and no retry task was created at all. Killing only the loop's exit check
    would leave this path unguarded.
    """
    feed = _feed()
    feed._wildcard_trade_sub = object()

    async def _no_spot_subscribe(underlying):
        return None

    async def _attempt(underlying, spot):
        _serving_a_cached_chain(feed)

    monkeypatch.setattr(feed, "_subscribe_spot", _no_spot_subscribe)
    monkeypatch.setattr(feed, "_do_subscribe_chain", _attempt)

    try:
        await feed.subscribe_chain("GC")
        assert feed._discovery_retry_task is not None
    finally:
        for task in (feed._discovery_retry_task, feed._spot_recalibration_task):
            if task is not None:
                task.cancel()
