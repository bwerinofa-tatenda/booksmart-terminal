"""Unit tests for NatsFeed bridge-restart detection + auto-resubscribe.

Tests cover:
  - an uptime_seconds drop re-publishes the subscribe command for every
    subscribed instrument and fires registered restart callbacks
  - the first-ever status message does NOT trigger
  - normally increasing uptime does NOT trigger
  - missing / non-numeric uptime_seconds neither triggers nor raises
  - a crashing callback is logged and does not block the command
    re-publish or other callbacks
  - last_tick_age_seconds is None before any tick and positive after one

Uses a FakeNatsClient — no real NATS broker required.
"""

from __future__ import annotations

import asyncio
import json
import logging
from typing import Awaitable, Callable

import pytest

try:
    import msgpack
    import nats  # noqa: F401  (NatsFeed module import requires the package)

    from booksmart.feeds.nats_feed import NatsFeed, NatsFeedConfig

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
    registered handlers.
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
    f._status_sub = await f._nc.subscribe("rithmic.status", cb=f._on_status_message)
    yield f


async def _send_status(feed, payload: dict) -> None:
    await feed._nc.dispatch("rithmic.status", json.dumps(payload).encode())


async def _drain_tasks() -> None:
    """Let tasks scheduled via asyncio.create_task run to completion."""
    for _ in range(5):
        await asyncio.sleep(0)


def _subscribe_commands(feed) -> list[dict]:
    return [
        json.loads(payload)
        for subject, payload in feed._nc.published
        if subject == "rithmic.command" and json.loads(payload).get("action") == "subscribe"
    ]


# ── Restart detection ──────────────────────────────────────────────────────────


async def test_uptime_drop_resends_subscriptions_and_fires_callback(feed):
    feed._subscribed_instruments = {"GCM6:COMEX", "SIM6:COMEX"}
    fired: list[bool] = []

    async def on_restart():
        fired.append(True)

    feed.add_bridge_restart_callback(on_restart)

    await _send_status(feed, {"state": "STREAMING", "uptime_seconds": 1000})
    await _send_status(feed, {"state": "CONNECTING", "uptime_seconds": 4})
    await _drain_tasks()

    cmds = _subscribe_commands(feed)
    assert len(cmds) == 2
    by_symbol = {c["symbol"]: c for c in cmds}
    assert set(by_symbol) == {"GCM6", "SIM6"}
    for cmd in cmds:
        assert cmd["exchange"] == "COMEX"
        assert cmd["data_types"] == ["trade", "bbo", "mbo", "mbp"]
    assert fired == [True]


async def test_first_status_message_does_not_trigger(feed):
    feed._subscribed_instruments = {"GCM6:COMEX"}

    await _send_status(feed, {"state": "CONNECTING", "uptime_seconds": 3})
    await _drain_tasks()

    assert feed._nc.published == []


async def test_increasing_uptime_does_not_trigger(feed):
    feed._subscribed_instruments = {"GCM6:COMEX"}

    await _send_status(feed, {"state": "STREAMING", "uptime_seconds": 100})
    await _send_status(feed, {"state": "STREAMING", "uptime_seconds": 105})
    await _drain_tasks()

    assert feed._nc.published == []


async def test_equal_uptime_does_not_trigger(feed):
    feed._subscribed_instruments = {"GCM6:COMEX"}

    await _send_status(feed, {"state": "STREAMING", "uptime_seconds": 100})
    await _send_status(feed, {"state": "STREAMING", "uptime_seconds": 100})
    await _drain_tasks()

    assert feed._nc.published == []


async def test_missing_or_non_numeric_uptime_does_not_trigger_or_raise(feed):
    feed._subscribed_instruments = {"GCM6:COMEX"}

    await _send_status(feed, {"state": "STREAMING", "uptime_seconds": 1000})
    await _send_status(feed, {"state": "STREAMING"})
    await _send_status(feed, {"state": "STREAMING", "uptime_seconds": "soon"})
    # Numeric after a non-numeric previous — still no trigger
    await _send_status(feed, {"state": "STREAMING", "uptime_seconds": 5})
    # Malformed JSON must not raise either
    await feed._nc.dispatch("rithmic.status", b"not json")
    await _drain_tasks()

    assert feed._nc.published == []
    # Status tracking itself keeps working
    assert feed._last_status_time > 0


async def test_crashing_callback_is_logged_and_isolated(feed, caplog):
    feed._subscribed_instruments = {"GCM6:COMEX"}
    order: list[str] = []

    async def crashing():
        order.append("crash")
        raise RuntimeError("intentional")

    async def ok():
        order.append("ok")

    feed.add_bridge_restart_callback(crashing)
    feed.add_bridge_restart_callback(ok)

    with caplog.at_level(logging.ERROR, logger="booksmart.feeds.nats_feed"):
        await _send_status(feed, {"state": "STREAMING", "uptime_seconds": 500})
        await _send_status(feed, {"state": "CONNECTING", "uptime_seconds": 1})
        await _drain_tasks()

    cmds = _subscribe_commands(feed)
    assert [c["symbol"] for c in cmds] == ["GCM6"]
    assert order == ["crash", "ok"]
    assert any("Bridge restart callback failed" in r.message for r in caplog.records)


# ── last_tick_age_seconds ──────────────────────────────────────────────────────


async def test_last_tick_age_none_before_any_tick(feed):
    assert feed.last_tick_age_seconds() is None


async def test_last_tick_age_positive_after_tick(feed):
    # Minimal valid trade tick in the bridge's array format (integer keys)
    tick = [0] * 24
    tick[0] = 1  # type = trade
    tick[1] = "GCM6"
    tick[2] = "COMEX"
    tick[3] = 1_700_000_000  # ssboe
    tick[5] = 4450.1  # trade price
    tick[6] = 2  # trade size
    tick[7] = 1  # aggressor = buy
    msg = _FakeMsg("rithmic.trade.GCM6.COMEX", msgpack.packb(tick))

    await feed._on_tick_message(msg)
    await asyncio.sleep(0.05)

    age = feed.last_tick_age_seconds()
    assert age is not None
    assert 0.0 < age < 5.0
