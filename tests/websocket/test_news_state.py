"""NEWS_STATE: the store snapshot the chart's news marks are drawn from.

A latest-only snapshot on a fingerprint-gated poll, not an event stream. The
gate is what makes a 60 s poll affordable: the store changes a handful of times
a week, so an unchanged tick must cost nothing on the wire.
"""

from __future__ import annotations

import asyncio
import json
from collections import deque

from booksmart.config import WebSocketAuthConfig
from booksmart.core.event_bus import EventBus
from booksmart.websocket import auth as ws_auth
from booksmart.websocket.server import VALID_TOPICS, WebSocketServer


def _server(news_fetch=None) -> WebSocketServer:
    return WebSocketServer(
        EventBus(),
        port=0,
        auth_config=WebSocketAuthConfig(
            passphrase_hash=ws_auth.hash_passphrase("test-pass"),
            secret="test-secret-0123456789abcdef0123456789abcdef",
        ),
        news_fetch=news_fetch,
    )


def _snapshot(actual=None, *, headline_key="headline|https://x/1"):
    # TWO events, which is load-bearing rather than generous: the reorder arm below
    # reverses this list, and reversing a one-element list is the identity, so with
    # one event that arm asserts what the identical-poll arm already does.
    return {
        "events": [
            {
                "key": "2026-08-26|16:30|USD|core pce price index m/m",
                "name": "Core PCE Price Index m/m",
                "country": "USD",
                "ts": 1_787_000_000,
                "actual": actual,
                "forecast": "0.1%",
                "previous": "0.2%",
            },
            {
                "key": "2026-08-26|16:30|USD|ism manufacturing pmi",
                "name": "ISM Manufacturing PMI",
                "country": "USD",
                "ts": 1_787_000_600,
                "actual": None,
                "forecast": "48.5",
                "previous": "48.0",
            },
        ],
        "headlines": [{"key": headline_key, "title": "Fed holds", "ts": 1_786_999_000}],
    }


def _spy(server: WebSocketServer) -> list[dict]:
    """Record every broadcast_payload call while still exercising the real one."""
    sent: list[dict] = []
    original = server.broadcast_payload

    async def recording(payload: dict) -> None:
        sent.append(payload)
        await original(payload)

    server.broadcast_payload = recording  # type: ignore[method-assign]
    return sent


class _FakeWS:
    def __init__(self) -> None:
        self.remote_address = ("127.0.0.1", 5555)
        self.booksmart_authenticated = True
        self.sent: list[str] = []

    async def send(self, message: str) -> None:
        self.sent.append(message)


# -- the fingerprint gate -----------------------------------------------------


async def test_first_poll_always_broadcasts() -> None:
    server = _server(news_fetch=lambda: asyncio.sleep(0, result=_snapshot()))
    sent = _spy(server)

    await server._poll_news_once()

    assert [p["eventType"] for p in sent] == ["NEWS_STATE"]


async def test_first_poll_broadcasts_an_empty_store_too() -> None:
    # The empty snapshot is a real state, not "no news yet": it is what a client
    # connecting before the store fills must be told, or it renders stale marks.
    server = _server(news_fetch=lambda: asyncio.sleep(0, result={"events": [], "headlines": []}))
    sent = _spy(server)

    await server._poll_news_once()

    assert len(sent) == 1


async def test_identical_second_poll_sends_nothing() -> None:
    server = _server(news_fetch=lambda: asyncio.sleep(0, result=_snapshot()))
    sent = _spy(server)

    await server._poll_news_once()
    await server._poll_news_once()

    assert len(sent) == 1


async def test_a_released_actual_rebroadcasts() -> None:
    actuals = [None, "0.3%"]

    async def fetch() -> dict:
        return _snapshot(actual=actuals.pop(0))

    server = _server(news_fetch=fetch)
    sent = _spy(server)

    await server._poll_news_once()
    await server._poll_news_once()

    assert [p["events"][0]["actual"] for p in sent] == [None, "0.3%"]


async def test_a_new_headline_rebroadcasts() -> None:
    keys = ["headline|https://x/1", "headline|https://x/2"]

    async def fetch() -> dict:
        return _snapshot(headline_key=keys.pop(0))

    server = _server(news_fetch=fetch)
    sent = _spy(server)

    await server._poll_news_once()
    await server._poll_news_once()

    assert len(sent) == 2


async def test_a_reordered_snapshot_does_not_rebroadcast() -> None:
    # Row order is the database's business, not the chart's: the marks are keyed
    # and re-sorted client-side, so a reorder is not a change.
    base = _snapshot()
    second = {"events": list(base["events"]), "headlines": list(base["headlines"])}
    second["events"] = second["events"][::-1]
    snapshots = [base, second]

    async def fetch() -> dict:
        return snapshots.pop(0)

    server = _server(news_fetch=fetch)
    sent = _spy(server)

    await server._poll_news_once()
    await server._poll_news_once()

    assert len(sent) == 1


async def test_a_revised_forecast_or_previous_rebroadcasts() -> None:
    # A revision is routine on this calendar and the scrape updates the column, so a
    # fingerprint reading only the actual leaves an open chart on a superseded number
    # for as long as the tab stays open.
    revisions = [("0.1%", "0.2%"), ("0.3%", "0.2%"), ("0.3%", "0.4%")]

    async def fetch() -> dict:
        forecast, previous = revisions.pop(0)
        snap = _snapshot()
        snap["events"][0]["forecast"] = forecast
        snap["events"][0]["previous"] = previous
        return snap

    server = _server(news_fetch=fetch)
    sent = _spy(server)

    await server._poll_news_once()
    await server._poll_news_once()
    await server._poll_news_once()

    assert [(p["events"][0]["forecast"], p["events"][0]["previous"]) for p in sent] == [
        ("0.1%", "0.2%"),
        ("0.3%", "0.2%"),
        ("0.3%", "0.4%"),
    ]


async def test_a_degraded_read_holds_the_last_good_snapshot() -> None:
    # None is "I could not read the store", not an empty window. On screen a wiped
    # layer is indistinguishable from "no events today", and this repo has had
    # multi-hour store outages with every other signal green.
    results = [_snapshot(), None, _snapshot()]

    async def fetch():
        return results.pop(0)

    server = _server(news_fetch=fetch)
    sent = _spy(server)

    await server._poll_news_once()
    await server._poll_news_once()
    # The third is the one that matters: an identical snapshot must still be gated,
    # which it can only be if the degraded tick left the fingerprint alone.
    await server._poll_news_once()

    assert len(sent) == 1


async def test_poll_is_inert_without_a_fetcher() -> None:
    server = _server(news_fetch=None)
    sent = _spy(server)

    await server._poll_news_once()

    assert sent == []


# -- the loop that turns the method into a feature ----------------------------


async def test_start_runs_the_poll_loop_and_stop_cancels_it() -> None:
    # Every other arm calls _poll_news_once directly, so the create_task, the repeat,
    # the cancel and the dropped handle are pinned by nothing. Dropping the
    # create_task kills the layer silently: the client degrades to empty by design.
    second_poll = asyncio.Event()
    calls = 0

    async def fetch() -> dict:
        nonlocal calls
        calls += 1
        if calls >= 2:
            second_poll.set()
        return _snapshot(actual=f"{calls}%")

    server = _server(news_fetch=fetch)
    server._NEWS_POLL_INTERVAL_S = 0.01
    sent = _spy(server)

    await server.start()
    try:
        await asyncio.wait_for(second_poll.wait(), timeout=5)
    finally:
        await server.stop()

    assert calls >= 2
    assert [p["eventType"] for p in sent][:2] == ["NEWS_STATE", "NEWS_STATE"]
    assert server._news_task is None


async def test_start_leaves_the_loop_unstarted_without_a_fetcher() -> None:
    server = _server(news_fetch=None)

    await server.start()
    try:
        assert server._news_task is None
    finally:
        await server.stop()


# -- replay class and topic registration --------------------------------------


def test_news_state_is_latest_only_not_a_history_ring() -> None:
    server = _server()
    server._buffer_message("NEWS_STATE", json.dumps({"eventType": "NEWS_STATE", "n": 1}))
    server._buffer_message("NEWS_STATE", json.dumps({"eventType": "NEWS_STATE", "n": 2}))

    assert "NEWS_STATE" not in server._history_buffers
    assert json.loads(server._latest_events["NEWS_STATE"])["n"] == 2


def test_news_state_is_a_valid_topic() -> None:
    # An unknown topic rejects the whole subscribe, so a chart client asking for
    # NEWS_STATE would lose every other topic with it.
    assert "NEWS_STATE" in VALID_TOPICS


async def test_a_connecting_client_is_replayed_the_snapshot() -> None:
    server = _server(news_fetch=lambda: asyncio.sleep(0, result=_snapshot()))
    await server._poll_news_once()

    ws = _FakeWS()
    server._client_topics[ws] = frozenset({"NEWS_STATE"})
    server._client_replay[ws] = deque()
    server._client_wakeups[ws] = asyncio.Event()
    await server._replay_buffer(ws)

    queued = [json.loads(m.message)["eventType"] for m in server._client_replay[ws]]
    assert queued == ["NEWS_STATE"]


async def test_replay_omits_the_snapshot_for_a_client_not_asking_for_it() -> None:
    server = _server(news_fetch=lambda: asyncio.sleep(0, result=_snapshot()))
    await server._poll_news_once()

    ws = _FakeWS()
    server._client_topics[ws] = frozenset({"TRADE"})
    server._client_replay[ws] = deque()
    server._client_wakeups[ws] = asyncio.Event()
    await server._replay_buffer(ws)

    assert list(server._client_replay[ws]) == []


# -- payload shape ------------------------------------------------------------


async def test_payload_carries_both_lists_under_the_wire_event_key() -> None:
    server = _server(news_fetch=lambda: asyncio.sleep(0, result=_snapshot(actual="0.3%")))
    sent = _spy(server)

    await server._poll_news_once()

    (payload,) = sent
    assert set(payload) == {"eventType", "events", "headlines"}
    assert payload["eventType"] == "NEWS_STATE"
    assert payload["events"][0]["actual"] == "0.3%"
    assert payload["headlines"][0]["title"] == "Fed holds"
