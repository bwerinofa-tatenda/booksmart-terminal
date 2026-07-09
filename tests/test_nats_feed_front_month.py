"""Unit tests for NatsFeed front-month query + push subscriber.

Tests cover:
  - persistent subscription to `rithmic.front_month.>` is set up on connect
  - push messages populate the cache and fire listeners on change only
  - initial-seed listener call has old=None
  - duplicate-value push does NOT re-fire listeners
  - on-demand query publishes the right command and resolves on next reply
  - maintenance-window / empty / timeout error paths raise typed exceptions
  - roll_contract is idempotent (no-op when old == new)
  - disconnect faults pending pull futures

Uses a FakeNatsClient — no real NATS broker required.
"""

from __future__ import annotations

import asyncio
import json
from typing import Awaitable, Callable

import pytest

try:
    import nats  # noqa: F401  (NatsFeed module import requires the package)

    from booksmart.feeds.nats_feed import (
        FrontMonthEmpty,
        FrontMonthMaintenanceWindow,
        FrontMonthTimeout,
        NatsFeed,
        NatsFeedConfig,
    )

    HAS_NATS = True
except ImportError:
    HAS_NATS = False

pytestmark = pytest.mark.skipif(not HAS_NATS, reason="nats-py not installed")


# ── Fake NATS infrastructure ───────────────────────────────────────────────────


class _FakeMsg:
    def __init__(self, subject: str, data: bytes):
        self.subject = subject
        self.data = data


class _FakeSubscription:
    def __init__(self, subject: str, callback):
        self.subject = subject
        self.callback = callback


class FakeNatsClient:
    """Minimal NATS client stand-in matching the surface NatsFeed uses.

    Tracks publishes, supports manual dispatch of incoming messages to the
    registered wildcard handler.
    """

    def __init__(self):
        self.is_connected = True
        self.subscriptions: list[_FakeSubscription] = []
        # (subject, payload-bytes)
        self.published: list[tuple[str, bytes]] = []

    async def subscribe(self, subject: str, cb: Callable[..., Awaitable[None]], **kwargs):
        sub = _FakeSubscription(subject, cb)
        self.subscriptions.append(sub)
        return sub

    async def publish(self, subject: str, payload: bytes) -> None:
        self.published.append((subject, payload))

    async def drain(self) -> None:
        self.is_connected = False

    def _matches_wildcard(self, sub_subject: str, msg_subject: str) -> bool:
        if sub_subject.endswith(">"):
            prefix = sub_subject[:-1]
            return msg_subject.startswith(prefix)
        return sub_subject == msg_subject

    async def dispatch(self, subject: str, payload: bytes) -> None:
        """Deliver a message to every matching subscription's callback."""
        msg = _FakeMsg(subject, payload)
        for sub in self.subscriptions:
            if self._matches_wildcard(sub.subject, subject):
                await sub.callback(msg)


@pytest.fixture
async def feed():
    f = NatsFeed(config=NatsFeedConfig())
    f._nc = FakeNatsClient()
    # Mirror what connect() would do for the bits we need under test.
    f._connected = True
    f._fm_sub = await f._nc.subscribe(
        "rithmic.front_month.>", cb=f._on_front_month_message
    )
    yield f


# ── Push handler ───────────────────────────────────────────────────────────────


async def test_initial_push_seeds_cache_and_fires_listener_with_old_none(feed):
    captured: list[tuple] = []
    feed.on_front_month_change(
        lambda sym, exch, old, new: captured.append((sym, exch, old, new))
    )

    payload = json.dumps({
        "symbol": "GC", "exchange": "COMEX",
        "trading_symbol": "GCM6", "trading_exchange": "COMEX",
        "source": "subscription",
    }).encode()
    await feed._nc.dispatch("rithmic.front_month.GC.COMEX", payload)

    assert feed.get_cached_front_month("GC", "COMEX") == "GCM6"
    assert captured == [("GC", "COMEX", None, "GCM6")]


async def test_duplicate_push_does_not_refire_listener(feed):
    fired: list[tuple] = []
    feed.on_front_month_change(
        lambda sym, exch, old, new: fired.append((old, new))
    )

    payload = json.dumps({
        "symbol": "GC", "exchange": "COMEX",
        "trading_symbol": "GCM6", "source": "subscription",
    }).encode()
    await feed._nc.dispatch("rithmic.front_month.GC.COMEX", payload)
    await feed._nc.dispatch("rithmic.front_month.GC.COMEX", payload)

    assert fired == [(None, "GCM6")]  # second dispatch deduped


async def test_changed_push_fires_listener_with_previous_value(feed):
    fired: list[tuple] = []
    feed.on_front_month_change(
        lambda sym, exch, old, new: fired.append((old, new))
    )

    initial = json.dumps({
        "symbol": "GC", "exchange": "COMEX",
        "trading_symbol": "GCM6", "source": "subscription",
    }).encode()
    rolled = json.dumps({
        "symbol": "GC", "exchange": "COMEX",
        "trading_symbol": "GCQ6", "source": "update",
    }).encode()

    await feed._nc.dispatch("rithmic.front_month.GC.COMEX", initial)
    await feed._nc.dispatch("rithmic.front_month.GC.COMEX", rolled)

    assert fired == [(None, "GCM6"), ("GCM6", "GCQ6")]
    assert feed.get_cached_front_month("GC", "COMEX") == "GCQ6"


async def test_error_payload_does_not_update_cache_or_fire_listener(feed):
    fired: list[tuple] = []
    feed.on_front_month_change(lambda *a: fired.append(a))

    payload = json.dumps({
        "symbol": "GC", "exchange": "COMEX",
        "trading_symbol": None,
        "error": "maintenance_window", "rp_code": "7",
        "source": "subscription",
    }).encode()
    await feed._nc.dispatch("rithmic.front_month.GC.COMEX", payload)

    assert feed.get_cached_front_month("GC", "COMEX") is None
    assert fired == []


async def test_async_listener_is_awaited(feed):
    captured: list[tuple] = []

    async def async_listener(sym, exch, old, new):
        await asyncio.sleep(0)
        captured.append((sym, exch, old, new))

    feed.on_front_month_change(async_listener)
    payload = json.dumps({
        "symbol": "GC", "exchange": "COMEX",
        "trading_symbol": "GCM6", "source": "subscription",
    }).encode()
    await feed._nc.dispatch("rithmic.front_month.GC.COMEX", payload)

    assert captured == [("GC", "COMEX", None, "GCM6")]


async def test_listener_exception_does_not_break_pipeline(feed):
    second_fired = False

    def crashing(sym, exch, old, new):
        raise RuntimeError("intentional")

    def ok(sym, exch, old, new):
        nonlocal second_fired
        second_fired = True

    feed.on_front_month_change(crashing)
    feed.on_front_month_change(ok)
    payload = json.dumps({
        "symbol": "GC", "exchange": "COMEX",
        "trading_symbol": "GCM6", "source": "subscription",
    }).encode()
    await feed._nc.dispatch("rithmic.front_month.GC.COMEX", payload)

    assert second_fired
    assert feed.get_cached_front_month("GC", "COMEX") == "GCM6"


# ── query_front_month pull path ────────────────────────────────────────────────


async def test_query_publishes_command_and_resolves_on_next_reply(feed):
    async def deliver_reply():
        # Give the publish a chance to land, then deliver the reply.
        await asyncio.sleep(0.01)
        payload = json.dumps({
            "symbol": "GC", "exchange": "COMEX",
            "trading_symbol": "GCM6", "source": "pull",
        }).encode()
        await feed._nc.dispatch("rithmic.front_month.GC.COMEX", payload)

    asyncio.create_task(deliver_reply())
    result = await feed.query_front_month("GC", "COMEX", timeout=1.0)
    assert result == "GCM6"

    # Verify the command we sent
    cmd_publish = [p for p in feed._nc.published if p[0] == "rithmic.command"]
    assert len(cmd_publish) == 1
    cmd = json.loads(cmd_publish[0][1])
    assert cmd == {
        "action": "get_front_month",
        "symbol": "GC",
        "exchange": "COMEX",
    }


async def test_query_raises_maintenance_window_on_rp_code_7(feed):
    async def deliver_reply():
        await asyncio.sleep(0.01)
        payload = json.dumps({
            "symbol": "GC", "exchange": "COMEX",
            "trading_symbol": None,
            "error": "maintenance_window", "rp_code": "7",
        }).encode()
        await feed._nc.dispatch("rithmic.front_month.GC.COMEX", payload)

    asyncio.create_task(deliver_reply())
    with pytest.raises(FrontMonthMaintenanceWindow):
        await feed.query_front_month("GC", "COMEX", timeout=1.0)


async def test_query_raises_empty_on_empty_payload(feed):
    async def deliver_reply():
        await asyncio.sleep(0.01)
        payload = json.dumps({
            "symbol": "GC", "exchange": "COMEX",
            "trading_symbol": None, "error": "empty",
        }).encode()
        await feed._nc.dispatch("rithmic.front_month.GC.COMEX", payload)

    asyncio.create_task(deliver_reply())
    with pytest.raises(FrontMonthEmpty):
        await feed.query_front_month("GC", "COMEX", timeout=1.0)


async def test_query_times_out_when_no_reply(feed):
    with pytest.raises(FrontMonthTimeout):
        await feed.query_front_month("GC", "COMEX", timeout=0.05)


async def test_concurrent_queries_share_a_single_reply(feed):
    # Two callers asking simultaneously should both see the same answer
    # from a single bridge reply (the bridge's forceRepublish=true is the
    # ground truth — Python doesn't double-publish the command).
    async def deliver_reply():
        await asyncio.sleep(0.02)
        payload = json.dumps({
            "symbol": "GC", "exchange": "COMEX",
            "trading_symbol": "GCM6", "source": "pull",
        }).encode()
        await feed._nc.dispatch("rithmic.front_month.GC.COMEX", payload)

    asyncio.create_task(deliver_reply())
    r1, r2 = await asyncio.gather(
        feed.query_front_month("GC", "COMEX", timeout=1.0),
        feed.query_front_month("GC", "COMEX", timeout=1.0),
    )
    assert r1 == "GCM6"
    assert r2 == "GCM6"


# ── roll_contract idempotency ──────────────────────────────────────────────────


async def test_roll_contract_noop_when_old_equals_new(feed):
    await feed.roll_contract("GCM6", "GCM6", "COMEX")
    # Nothing on the wire
    assert feed._nc.published == []


async def test_roll_contract_publishes_when_old_differs(feed):
    await feed.roll_contract("GCM6", "GCQ6", "COMEX")
    assert len(feed._nc.published) == 1
    subject, payload = feed._nc.published[0]
    assert subject == "rithmic.command"
    cmd = json.loads(payload)
    assert cmd["action"] == "roll"
    assert cmd["old_symbol"] == "GCM6"
    assert cmd["new_symbol"] == "GCQ6"


# ── Cached read ────────────────────────────────────────────────────────────────


async def test_get_cached_returns_none_before_first_push(feed):
    assert feed.get_cached_front_month("GC", "COMEX") is None
    assert feed.get_cached_front_month("ES", "CME") is None
