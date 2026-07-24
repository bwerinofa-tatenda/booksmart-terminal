"""Frontend v2 §4.2/§6.2: on-connect replay and the holiday/brief pushes are
topic-filtered, and replay is deferred until the client's first ``subscribe``
(or a short fallback for legacy/no-subscribe clients)."""

from __future__ import annotations

import asyncio
import json
from collections import deque

from booksmart.config import WebSocketAuthConfig
from booksmart.core.event_bus import EventBus
from booksmart.websocket import auth as ws_auth
from booksmart.websocket.server import WebSocketServer


def _server() -> WebSocketServer:
    return WebSocketServer(
        EventBus(),
        port=0,
        auth_config=WebSocketAuthConfig(
            passphrase_hash=ws_auth.hash_passphrase("test-pass"),
            secret="test-secret-0123456789abcdef0123456789abcdef",
        ),
    )


class _FakeWS:
    """Minimal websocket double: records sends; ``recv`` yields scripted frames
    then blocks so ``asyncio.wait_for`` times out (models a silent client)."""

    def __init__(self, incoming: list[str] | None = None) -> None:
        self.remote_address = ("127.0.0.1", 5555)
        self.booksmart_authenticated = True
        self.sent: list[str] = []
        self._incoming = list(incoming or [])

    async def send(self, message: str) -> None:
        self.sent.append(message)

    async def recv(self) -> str:
        if self._incoming:
            return self._incoming.pop(0)
        await asyncio.sleep(3600)  # no more frames → block; wait_for cancels us
        raise AssertionError("unreachable")


def _sent_types(ws: _FakeWS) -> list[str]:
    return [json.loads(m).get("eventType") for m in ws.sent]


def _register(server: WebSocketServer, ws: _FakeWS) -> None:
    """Replay is enqueued rather than sent inline (single-sender discipline), so
    a client needs its replay deque + wakeup before ``_replay_buffer`` runs."""
    server._client_replay[ws] = deque()
    server._client_wakeups[ws] = asyncio.Event()


def _replayed(server: WebSocketServer, ws: _FakeWS) -> list[str]:
    return [m.message for m in server._client_replay[ws]]


def _replayed_types(server: WebSocketServer, ws: _FakeWS) -> list[str]:
    return [json.loads(m).get("eventType") for m in _replayed(server, ws)]


# ── (a) replay drops off-topic frames for a subscribed (chart-only) client ──


async def test_replay_omits_offtopic_frames_for_subscribed_client() -> None:
    server = _server()
    ws = _FakeWS()
    server._buffer_message("TRADE", json.dumps({"eventType": "TRADE", "seq": 1}))
    server._buffer_message("UOA", json.dumps({"eventType": "UOA"}))
    server._buffer_message("SVI_ALERT", json.dumps({"eventType": "SVI_ALERT"}))
    server._buffer_message("DELTA", json.dumps({"eventType": "DELTA"}))  # latest-only
    server._buffer_message(
        "OPTIONS_LADDER", json.dumps({"eventType": "OPTIONS_LADDER"})
    )  # latest-only

    server._client_topics[ws] = frozenset({"TRADE", "DELTA"})
    _register(server, ws)
    await server._replay_buffer(ws)

    assert ws.sent == []  # queued for the drain task, never sent inline
    types = _replayed_types(server, ws)
    assert "TRADE" in types
    assert "DELTA" in types
    assert "UOA" not in types
    assert "SVI_ALERT" not in types
    assert "OPTIONS_LADDER" not in types


# ── (b) replay stays complete + in-order for the subscribed topics ──────────


async def test_replay_complete_and_in_order_for_subscribed_topics() -> None:
    server = _server()
    ws = _FakeWS()
    for i in range(5):
        server._buffer_message("TRADE", json.dumps({"eventType": "TRADE", "seq": i}))
    server._buffer_message("SIGNAL_CREATED", json.dumps({"eventType": "SIGNAL_CREATED"}))
    server._buffer_message("UOA", json.dumps({"eventType": "UOA"}))  # off-topic

    server._client_topics[ws] = frozenset({"TRADE", "SIGNAL_CREATED"})
    _register(server, ws)
    await server._replay_buffer(ws)

    queued = _replayed(server, ws)
    trades = [json.loads(m)["seq"] for m in queued if json.loads(m)["eventType"] == "TRADE"]
    assert trades == [0, 1, 2, 3, 4]  # complete, original order preserved within topic
    assert "SIGNAL_CREATED" in _replayed_types(server, ws)
    assert "UOA" not in _replayed_types(server, ws)


# ── (c) a client that never subscribes gets the full (unfiltered) replay ────


async def test_replay_sends_everything_when_never_subscribed() -> None:
    server = _server()
    ws = _FakeWS()
    server._buffer_message("TRADE", json.dumps({"eventType": "TRADE"}))
    server._buffer_message("UOA", json.dumps({"eventType": "UOA"}))
    server._buffer_message("DELTA", json.dumps({"eventType": "DELTA"}))

    assert ws not in server._client_topics  # topics=None → back-compat full replay
    _register(server, ws)
    await server._replay_buffer(ws)

    types = _replayed_types(server, ws)
    assert "TRADE" in types and "UOA" in types and "DELTA" in types


async def test_await_first_subscribe_processes_subscribe_then_returns() -> None:
    server = _server()
    frame = json.dumps({"action": "subscribe", "reqId": "r1", "topics": ["TRADE", "DELTA"]})
    ws = _FakeWS(incoming=[frame])

    await server._await_first_subscribe(ws)

    assert server._client_topics[ws] == frozenset({"TRADE", "DELTA"})
    # The subscribe reply is flushed on this connection before replay runs.
    assert any(json.loads(m).get("eventType") == "REPLY" for m in ws.sent)


async def test_await_first_subscribe_falls_back_when_no_subscribe() -> None:
    server = _server()
    server._REPLAY_SUBSCRIBE_FALLBACK_S = 0.05  # keep the test fast
    ws = _FakeWS()  # recv blocks forever → fallback fires

    await server._await_first_subscribe(ws)

    assert ws not in server._client_topics  # → replay proceeds under topics=None (all)


# ── (d) the on-connect brief/holiday pushes respect topics ──────────────────


class _FakeCalendar:
    def get_holidays_in_range(self, start, end):  # noqa: ANN001, ANN201
        return [
            {
                "date": "2026-07-20",
                "name": "Test Holiday",
                "type": "FULL",
                "reason": "",
                "exchange": "CME",
            }
        ]


async def test_holiday_push_filtered_out_when_not_subscribed() -> None:
    server = _server()
    server._calendar = _FakeCalendar()
    ws = _FakeWS()
    server._client_topics[ws] = frozenset({"TRADE"})  # no MARKET_HOLIDAY

    await server._send_holidays_on_connect(ws)
    assert ws.sent == []


async def test_holiday_push_sent_when_subscribed() -> None:
    server = _server()
    server._calendar = _FakeCalendar()
    ws = _FakeWS()
    server._client_topics[ws] = frozenset({"MARKET_HOLIDAY"})

    await server._send_holidays_on_connect(ws)
    assert _sent_types(ws) == ["MARKET_HOLIDAY"]


async def test_brief_push_filtered_out_even_when_a_brief_exists(monkeypatch) -> None:
    server = _server()
    ws = _FakeWS()
    server._client_topics[ws] = frozenset({"TRADE"})  # no MARKET_BRIEF

    async def _fake_latest(instrument=None):  # noqa: ANN001, ANN202
        return {"content": "hello", "generated_at": 1_780_000_000, "id": 1, "is_weekly": False}

    monkeypatch.setattr("booksmart.briefs.repository.get_latest_brief", _fake_latest)
    await server._send_latest_brief_on_connect(ws)

    # A brief exists, but the topic guard short-circuits before any send.
    assert ws.sent == []
