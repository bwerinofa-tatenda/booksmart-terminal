"""The OUTLOOK trigger event: a bias run's completion, sent to the clients that asked."""

from __future__ import annotations

import asyncio
import json
from collections import deque

import _events as E

from booksmart.config import WebSocketAuthConfig
from booksmart.core.event_bus import EventBus
from booksmart.websocket import auth as ws_auth
from booksmart.websocket.server import WebSocketServer


def _make_server() -> WebSocketServer:
    return WebSocketServer(
        EventBus(),
        port=0,
        auth_config=WebSocketAuthConfig(
            passphrase_hash=ws_auth.hash_passphrase("test-pass"),
            secret="test-secret-0123456789abcdef0123456789abcdef",
        ),
    )


def _attach(server: WebSocketServer, *, topics: list[str] | None) -> object:
    ws = object()
    server._clients.add(ws)
    server._client_formats[ws] = "binary"
    server._client_hot[ws] = deque(maxlen=server._outbound_queue_size)
    server._client_control[ws] = deque()
    server._client_replay[ws] = deque()
    server._client_wakeups[ws] = asyncio.Event()
    server._client_heat[ws] = None
    server._client_heat_evictions[ws] = 0
    if topics is not None:
        server._client_topics[ws] = frozenset(topics)
    return ws


def _capture_reply(sink: list[dict]):
    async def _reply(ws, req_id, *, ok, data=None, error=None):
        sink.append({"reqId": req_id, "ok": ok, "data": data, "error": error})

    return _reply


def _queued_frames(server: WebSocketServer, ws: object) -> list[dict]:
    queued = [*server._client_control[ws], *server._client_hot[ws]]
    return [json.loads(item.message) for item in queued]


async def test_a_subscribe_naming_outlook_is_accepted() -> None:
    server = _make_server()
    ws = _attach(server, topics=None)
    replies: list[dict] = []
    server._send_reply = _capture_reply(replies)

    await server._handle_subscribe(ws, {"topics": ["OUTLOOK"]}, "r1")

    assert replies[0]["ok"] is True
    assert replies[0]["data"]["topics"] == ["OUTLOOK"]


async def test_a_published_bias_run_reaches_a_subscribed_client() -> None:
    server = _make_server()
    server._install_subscriptions()
    ws = _attach(server, topics=["OUTLOOK"])

    await server._event_bus.publish(E.make_outlook_run_completed())

    (frame,) = _queued_frames(server, ws)
    assert frame["eventType"] == "OUTLOOK"
    assert frame["id"] == 7
    assert frame["frame"] == "30m"
    assert frame["trigger"] == "scheduled"
    assert frame["status"] == "answered"
    assert frame["ts"] == E.TS.isoformat()


async def test_a_run_the_store_refused_is_sent_with_a_null_id() -> None:
    server = _make_server()
    server._install_subscriptions()
    ws = _attach(server, topics=["OUTLOOK"])

    await server._event_bus.publish(E.make_outlook_run_completed(run_id=None))

    (frame,) = _queued_frames(server, ws)
    assert frame["eventType"] == "OUTLOOK"
    assert frame["id"] is None


async def test_a_subscribe_naming_specialist_cycle_is_accepted() -> None:
    server = _make_server()
    ws = _attach(server, topics=None)
    replies: list[dict] = []
    server._send_reply = _capture_reply(replies)

    await server._handle_subscribe(ws, {"topics": ["SPECIALIST_CYCLE"]}, "r1")

    assert replies[0]["ok"] is True
    assert replies[0]["data"]["topics"] == ["SPECIALIST_CYCLE"]


async def test_a_stored_cycle_reaches_a_subscribed_client() -> None:
    server = _make_server()
    server._install_subscriptions()
    ws = _attach(server, topics=["SPECIALIST_CYCLE"])

    await server._event_bus.publish(E.make_specialist_cycle_stored())

    frames = _queued_frames(server, ws)
    assert len(frames) == 1, f"expected one SPECIALIST_CYCLE frame, got {len(frames)}"
    assert frames[0]["eventType"] == "SPECIALIST_CYCLE"
    assert frames[0]["cycleId"] == "c-1"
    assert frames[0]["cycleMode"] == "half_hour"
    assert frames[0]["ts"] == E.TS.isoformat()
