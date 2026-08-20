"""Unit tests for NatsFeed bridge-restart detection + auto-resubscribe.

Detection asks one question: did the bridge instance now running start AFTER we
last published our subscribe commands? If it did, it cannot be holding them.

Tests cover:
  - a bridge younger than our subscription re-sends on its FIRST status
    message, which is the case that left the desk dark on 2026-08-12
  - a restart mid-session re-sends for every subscribed instrument and fires
    registered restart callbacks
  - a bridge already running when we subscribed does NOT trigger
  - further status messages from the same instance do NOT re-trigger
  - missing / non-numeric uptime_seconds neither triggers, raises, nor gets
    reported as a parse failure, while malformed JSON still is
  - a crashing callback is logged and does not block the command
    re-publish or other callbacks
  - seconds_since_subscribe measures the wait for data we asked for, and resets
    when a bridge restart makes us ask again
  - last_tick_age_seconds is None before any tick and positive after one

Every case drives through subscribe(), the production path, because that is
what records when we last spoke to the bridge. Setting _subscribed_instruments
directly skips it and makes the feed look like it never subscribed at all.

Uses a FakeNatsClient, no real NATS broker required.
"""

from __future__ import annotations

import asyncio
import json
import logging
import time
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


def _age_subscription(feed, seconds: float) -> None:
    """Pretend our last subscribe happened ``seconds`` ago.

    Every scenario here turns on the ORDER of two events: when we published our
    subscribe commands, and when the bridge process now running started. A test
    executes in microseconds, and time.monotonic() on Windows is coarser than
    that, so the order cannot be expressed by simply doing one then the other.
    """
    feed._last_subscribe_at = time.monotonic() - seconds


# ── Restart detection ──────────────────────────────────────────────────────────


async def test_subscribe_records_when_we_last_spoke_to_the_bridge(feed):
    """Every case below leans on subscribe() recording this, and the
    _age_subscription helper writes the field directly. Without this test a
    subscribe() that never recorded it would leave all of them green.
    """
    assert feed._last_subscribe_at is None

    before = time.monotonic()
    await feed.subscribe(["GCM6:COMEX"])
    after = time.monotonic()

    assert feed._last_subscribe_at is not None
    assert before <= feed._last_subscribe_at <= after


async def test_bridge_started_after_our_subscribe_resends_on_first_status(feed):
    """The 2026-08-12 outage.

    The bridge instance that received our subscribe died seconds later, and its
    replacement came up with an empty subscription registry. Python held the
    instrument in _subscribed_instruments so it never re-sent; the bridge held
    nothing so it never sent data. Neither side logged an error and live market
    data was dark for 5h11m.

    The replacement's FIRST status message is the only signal available, so it
    has to be enough on its own.
    """
    await feed.subscribe(["GCM6:COMEX"])
    feed._nc.published.clear()

    # We subscribed 60s ago; the bridge now running is only 10s old, so it
    # started 50s AFTER we spoke and cannot be holding our subscription.
    _age_subscription(feed, 60.0)
    await _send_status(feed, {"state": "STREAMING", "uptime_seconds": 10})
    await _drain_tasks()

    cmds = _subscribe_commands(feed)
    assert [c["symbol"] for c in cmds] == ["GCM6"]
    assert cmds[0]["exchange"] == "COMEX"
    assert cmds[0]["data_types"] == ["trade", "bbo", "mbp"]


async def test_restart_mid_session_resends_every_instrument_and_fires_callback(feed):
    """The case the old uptime-drop rule covered, which must keep working.

    A long-running bridge is replaced mid-session. The first status below comes
    from the bridge we actually subscribed through and must stay silent; the
    second comes from its replacement and must re-send both instruments.
    """
    await feed.subscribe(["GCM6:COMEX", "SIM6:COMEX"])
    feed._nc.published.clear()
    fired: list[bool] = []

    async def on_restart():
        fired.append(True)

    feed.add_bridge_restart_callback(on_restart)

    _age_subscription(feed, 300.0)

    # Still the bridge we subscribed through: up for 1000s, so it predates us.
    await _send_status(feed, {"state": "STREAMING", "uptime_seconds": 1000})
    await _drain_tasks()
    assert _subscribe_commands(feed) == []
    assert fired == []

    # Replaced: 4s old, so it started 296s after we last spoke.
    await _send_status(feed, {"state": "CONNECTING", "uptime_seconds": 4})
    await _drain_tasks()

    cmds = _subscribe_commands(feed)
    assert len(cmds) == 2
    by_symbol = {c["symbol"]: c for c in cmds}
    assert set(by_symbol) == {"GCM6", "SIM6"}
    for cmd in cmds:
        assert cmd["exchange"] == "COMEX"
        assert cmd["data_types"] == ["trade", "bbo", "mbp"]
    assert fired == [True]


async def test_bridge_already_running_when_we_subscribed_does_not_trigger(feed):
    """A first status message is not by itself evidence of anything.

    This is what test_first_status_message_does_not_trigger used to assert, and
    it was asserting the outage as correct. The honest guard is narrower: a
    bridge that was ALREADY UP when we subscribed received our commands, so its
    first status must stay silent.
    """
    await feed.subscribe(["GCM6:COMEX"])
    feed._nc.published.clear()

    await _send_status(feed, {"state": "CONNECTING", "uptime_seconds": 3600})
    await _drain_tasks()

    assert feed._nc.published == []


async def test_same_bridge_instance_does_not_retrigger(feed):
    """One re-send per bridge instance, not one per status message.

    Status arrives every 5s. Without the reconcile point being marked, the
    condition that fired would still hold on the next message and the feed
    would re-send, and fire every restart callback, forever.
    """
    await feed.subscribe(["GCM6:COMEX"])
    feed._nc.published.clear()
    fired: list[bool] = []

    async def on_restart():
        fired.append(True)

    feed.add_bridge_restart_callback(on_restart)

    _age_subscription(feed, 60.0)

    for uptime in (10, 15, 20, 25):
        await _send_status(feed, {"state": "STREAMING", "uptime_seconds": uptime})
        await _drain_tasks()

    assert [c["symbol"] for c in _subscribe_commands(feed)] == ["GCM6"]
    assert fired == [True]


def _feed_warnings(caplog) -> list[str]:
    return [r.message for r in caplog.records if r.name == "booksmart.feeds.nats_feed"]


async def test_missing_or_non_numeric_uptime_does_not_trigger_or_raise(feed, caplog):
    await feed.subscribe(["GCM6:COMEX"])
    feed._nc.published.clear()
    # Aged well past any uptime below, so only the type check can hold it back.
    _age_subscription(feed, 10_000.0)

    with caplog.at_level(logging.WARNING, logger="booksmart.feeds.nats_feed"):
        await _send_status(feed, {"state": "STREAMING"})
        await _send_status(feed, {"state": "STREAMING", "uptime_seconds": "soon"})
        await _send_status(feed, {"state": "STREAMING", "uptime_seconds": None})
        await _drain_tasks()

    assert feed._nc.published == []
    # Status tracking itself keeps working
    assert feed._last_status_time > 0
    # A field we decline to act on is not a parse failure, and asserting the
    # silence is what makes the type check load-bearing. Without this line the
    # check can be deleted and nothing goes red: the TypeError lands in the
    # handler's own except, so the only symptom is a warning every 5 seconds
    # for as long as the bridge omits the field.
    assert _feed_warnings(caplog) == []


async def test_malformed_status_json_is_reported_and_does_not_trigger(feed, caplog):
    await feed.subscribe(["GCM6:COMEX"])
    feed._nc.published.clear()
    _age_subscription(feed, 10_000.0)

    with caplog.at_level(logging.WARNING, logger="booksmart.feeds.nats_feed"):
        await feed._nc.dispatch("rithmic.status", b"not json")
        await _drain_tasks()

    assert feed._nc.published == []
    assert any("Failed to parse status message" in m for m in _feed_warnings(caplog))


async def test_crashing_callback_is_logged_and_isolated(feed, caplog):
    await feed.subscribe(["GCM6:COMEX"])
    feed._nc.published.clear()
    _age_subscription(feed, 600.0)
    order: list[str] = []

    async def crashing():
        order.append("crash")
        raise RuntimeError("intentional")

    async def ok():
        order.append("ok")

    feed.add_bridge_restart_callback(crashing)
    feed.add_bridge_restart_callback(ok)

    with caplog.at_level(logging.ERROR, logger="booksmart.feeds.nats_feed"):
        await _send_status(feed, {"state": "CONNECTING", "uptime_seconds": 1})
        await _drain_tasks()

    cmds = _subscribe_commands(feed)
    assert [c["symbol"] for c in cmds] == ["GCM6"]
    assert order == ["crash", "ok"]
    assert any("Bridge restart callback failed" in r.message for r in caplog.records)


# ── seconds_since_subscribe ────────────────────────────────────────────────────
#
# The staleness alarm's fallback when no tick has ever arrived. Its own tests
# (tests/integration/test_monitoring_feed_staleness.py) mock the feed, so this
# is the only place the real accessor is exercised. Without these, deleting it
# outright would leave both files green.


async def test_seconds_since_subscribe_none_before_any_subscribe(feed):
    assert feed.seconds_since_subscribe() is None


async def test_seconds_since_subscribe_measures_the_wait(feed):
    await feed.subscribe(["GCM6:COMEX"])
    _age_subscription(feed, 42.0)

    waited = feed.seconds_since_subscribe()
    assert waited is not None
    assert 42.0 <= waited < 47.0


async def test_seconds_since_subscribe_resets_after_a_resubscribe(feed):
    """A new bridge instance gets the same grace as a fresh process.

    Without the reset the alarm would keep counting from a subscribe that the
    dead bridge never received, and page for a replacement that has just been
    handed the subscriptions and is about to start delivering.
    """
    await feed.subscribe(["GCM6:COMEX"])
    _age_subscription(feed, 600.0)

    await _send_status(feed, {"state": "STREAMING", "uptime_seconds": 5})
    await _drain_tasks()

    waited = feed.seconds_since_subscribe()
    assert waited is not None
    assert waited < 5.0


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


# -- F14: the Python book is MBP-only -----------------------------------------


async def test_subscribe_asks_the_bridge_for_no_mbo(feed):
    """F14, half one: the command we publish must not order MBO.

    Both halves are asserted here because either one alone is satisfiable
    without the other. Dropping "mbo" from the command while still opening
    rithmic.mbo.* leaves a subscription nothing publishes to; dropping the
    NATS subject while still ordering "mbo" leaves the command asking for a
    stream no one reads.

    What the data_types half does NOT do, measured on the bridge source:
    CommandListener.cs:96-97 gates SubscribeDepthByOrder on this list, but
    the roll case at :148 and the on-connect loop at RithmicConnection.cs:124
    both call it unconditionally. So this assertion stops one of the three
    paths, and the bridge keeps opening the Rithmic depth-by-order stream on
    every connect. Closing the other two is a C# change and is not F14.
    """
    await feed.subscribe(["GCM6:COMEX"])

    cmds = _subscribe_commands(feed)
    assert len(cmds) == 1
    assert cmds[0]["data_types"] == ["trade", "bbo", "mbp"]

    subjects = [sub.subject for sub in feed._nc.subscriptions]
    assert not [s for s in subjects if s.startswith("rithmic.mbo.")]
    # The positive control, and it is built from what the feed already does
    # rather than by loosening the line above until it passes: the three
    # kept types must still be subscribed, so an empty subscription list
    # cannot satisfy this test.
    assert "rithmic.trade.GCM6.COMEX" in subjects
    assert "rithmic.bbo.GCM6.COMEX" in subjects
    assert "rithmic.mbp.GCM6.COMEX" in subjects
