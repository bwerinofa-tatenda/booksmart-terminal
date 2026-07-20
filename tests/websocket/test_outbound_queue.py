from __future__ import annotations

import asyncio
import json
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone

import pytest

from booksmart.config import WebSocketAuthConfig
from booksmart.core.event_bus import EventBus
from booksmart.core.types import MarketBriefEvent, Side, TradeEvent
from booksmart.websocket import auth as ws_auth
from booksmart.websocket.server import WebSocketServer


def _make_auth_config() -> WebSocketAuthConfig:
    return WebSocketAuthConfig(
        passphrase_hash=ws_auth.hash_passphrase("test-pass"),
        secret="test-secret-0123456789abcdef0123456789abcdef",
    )


@dataclass(eq=False)
class FakeWebSocket:
    remote_address: tuple[str, int] = ("127.0.0.1", 8765)
    subprotocol: str | None = None
    send_blocker: asyncio.Event | None = None
    send_started: asyncio.Event = field(default_factory=asyncio.Event)
    sent_messages: list[str] = field(default_factory=list)

    async def send(self, message: str) -> None:
        self.send_started.set()
        if self.send_blocker is not None:
            await self.send_blocker.wait()
        self.sent_messages.append(message)


def _make_server(*, queue_size: int = 2, port: int = 0) -> WebSocketServer:
    # outbound_queue_size is the bounded HOT deque capacity per client.
    return WebSocketServer(
        EventBus(),
        port=port,
        outbound_queue_size=queue_size,
        auth_config=_make_auth_config(),
    )


def _make_trade(price: float = 4825.25) -> TradeEvent:
    return TradeEvent(
        instrument="GCM6",
        exchange_timestamp=datetime(2026, 6, 20, 10, 0, tzinfo=timezone.utc),
        price=price,
        volume=5,
        side=Side.BUY,
        trade_id=f"trade-{price}",
    )


def _brief_payload() -> str:
    # Mirrors serializers.serialize_market_brief (killzone left the event when
    # the killzone columns were retired — this helper had drifted).
    brief = MarketBriefEvent(
        content="Brief body",
        timestamp=datetime(2026, 6, 20, 10, 0, tzinfo=timezone.utc),
        brief_id=42,
    )
    return json.dumps(
        {
            "eventType": "MARKET_BRIEF",
            "content": brief.content,
            "timestamp": brief.timestamp.isoformat(),
            "briefId": brief.brief_id,
            "isWeekly": brief.is_weekly,
        }
    )


async def _attach_client(
    server: WebSocketServer,
    websocket: FakeWebSocket,
    *,
    start_drain: bool,
) -> None:
    server._clients.add(websocket)
    server._client_formats[websocket] = "json"
    server._client_hot[websocket] = deque(maxlen=server._outbound_queue_size)
    server._client_control[websocket] = deque()
    server._client_replay[websocket] = deque()
    server._client_wakeups[websocket] = asyncio.Event()
    if start_drain:
        server._client_drain_tasks[websocket] = asyncio.create_task(
            server._drain_client_queue(websocket)
        )


def _start_drain(server: WebSocketServer, websocket: FakeWebSocket) -> None:
    server._client_drain_tasks[websocket] = asyncio.create_task(
        server._drain_client_queue(websocket)
    )


async def _cleanup_clients(server: WebSocketServer) -> None:
    for task in server._client_drain_tasks.values():
        task.cancel()
    await asyncio.gather(*server._client_drain_tasks.values(), return_exceptions=True)
    server._client_drain_tasks.clear()
    server._client_hot.clear()
    server._client_control.clear()
    server._client_wakeups.clear()
    server._client_formats.clear()
    server._clients.clear()


async def _wait_for_messages(
    websocket: FakeWebSocket, *, count: int = 1, timeout: float = 0.25
) -> None:
    async def _wait() -> None:
        while len(websocket.sent_messages) < count:
            await asyncio.sleep(0)

    await asyncio.wait_for(_wait(), timeout=timeout)


@pytest.mark.asyncio
async def test_publish_returns_without_waiting_for_slow_client_send() -> None:
    """EventBus.publish() must not block on a slow client send — enqueue is
    synchronous, the send happens on the drain task."""
    server = _make_server(queue_size=1)
    slow_send_release = asyncio.Event()
    websocket = FakeWebSocket(send_blocker=slow_send_release)
    await _attach_client(server, websocket, start_drain=True)
    server._event_bus.subscribe(TradeEvent, server._on_event)

    try:
        start = asyncio.get_running_loop().time()
        await asyncio.wait_for(server._event_bus.publish(_make_trade()), timeout=0.1)
        elapsed = asyncio.get_running_loop().time() - start

        assert elapsed < 0.1
        await asyncio.wait_for(websocket.send_started.wait(), timeout=0.1)
    finally:
        slow_send_release.set()
        await _cleanup_clients(server)


@pytest.mark.asyncio
async def test_drain_task_sends_enqueued_messages() -> None:
    server = _make_server()
    websocket = FakeWebSocket()
    await _attach_client(server, websocket, start_drain=True)

    try:
        await server._broadcast(_brief_payload(), event_type="MARKET_BRIEF")
        await _wait_for_messages(websocket)

        assert json.loads(websocket.sent_messages[0])["eventType"] == "MARKET_BRIEF"
    finally:
        await _cleanup_clients(server)


@pytest.mark.asyncio
async def test_hot_events_drop_oldest_when_capacity_exceeded() -> None:
    """The bounded hot deque keeps the FRESHEST tick and drops the oldest."""
    server = _make_server(queue_size=1)
    websocket = FakeWebSocket()
    await _attach_client(server, websocket, start_drain=False)

    try:
        await server._broadcast(
            json.dumps({"eventType": "TRADE", "price": 4825.25}), event_type="TRADE"
        )
        await server._broadcast(
            json.dumps({"eventType": "TRADE", "price": 4825.50}), event_type="TRADE"
        )

        hot = server._client_hot[websocket]
        assert len(hot) == 1
        assert hot[0].hot is True
        assert json.loads(hot[0].message)["price"] == 4825.50  # latest retained
    finally:
        await _cleanup_clients(server)


@pytest.mark.asyncio
async def test_control_events_never_dropped_and_drained_before_hot() -> None:
    """Control events go to the unbounded queue (never dropped) and are sent
    before hot events even when the hot deque is full."""
    server = _make_server(queue_size=1)
    websocket = FakeWebSocket()
    await _attach_client(server, websocket, start_drain=False)

    try:
        await server._broadcast(json.dumps({"eventType": "TRADE"}), event_type="TRADE")
        await server._broadcast(_brief_payload(), event_type="MARKET_BRIEF")

        # Separate queues: the hot deque holds the trade, the control deque the
        # brief — the control message is never dropped to make room for hot.
        assert len(server._client_hot[websocket]) == 1
        assert len(server._client_control[websocket]) == 1

        _start_drain(server, websocket)
        await _wait_for_messages(websocket, count=2)

        # Control drains first.
        assert json.loads(websocket.sent_messages[0])["eventType"] == "MARKET_BRIEF"
        assert json.loads(websocket.sent_messages[1])["eventType"] == "TRADE"
    finally:
        await _cleanup_clients(server)


@pytest.mark.asyncio
async def test_many_control_events_are_all_retained() -> None:
    """The control queue is unbounded — a burst is never dropped."""
    server = _make_server(queue_size=1)
    websocket = FakeWebSocket()
    await _attach_client(server, websocket, start_drain=False)

    try:
        for _ in range(10):
            await server._broadcast(_brief_payload(), event_type="MARKET_BRIEF")
        assert len(server._client_control[websocket]) == 10
    finally:
        await _cleanup_clients(server)


@pytest.mark.asyncio
async def test_server_binds_loopback_only() -> None:
    server = _make_server(port=0)

    await server.start()
    try:
        assert server._server is not None
        socket_hosts = {sock.getsockname()[0] for sock in server._server.sockets}
        assert socket_hosts == {"127.0.0.1"}
    finally:
        await server.stop()


@pytest.mark.asyncio
async def test_reply_overtakes_queued_replay_backlog() -> None:
    """Cold-open head-of-line fix (ultra-review 2026-07-20): connect-time
    replay is QUEUED (not sent inline), drained control -> replay -> hot — so
    an RPC REPLY enqueued during the replay flood is sent before it."""
    server = _make_server(queue_size=4)
    websocket = FakeWebSocket()
    await _attach_client(server, websocket, start_drain=False)

    try:
        # Seed a replay backlog + a hot event, then a control REPLY on top.
        for i in range(3):
            server._client_replay[websocket].append(
                server._make_outbound_message("REPLAY", json.dumps({"eventType": "TRADE", "i": i}))
            )
        await server._broadcast(json.dumps({"eventType": "TRADE", "live": True}), event_type="TRADE")
        server._enqueue_for_client(
            websocket,
            server._make_outbound_message("REPLY", json.dumps({"eventType": "REPLY", "reqId": "r1", "ok": True})),
        )

        _start_drain(server, websocket)
        await _wait_for_messages(websocket, count=5)

        order = [json.loads(m)["eventType"] for m in websocket.sent_messages]
        assert order[0] == "REPLY"                    # control first
        assert order[1:4] == ["TRADE", "TRADE", "TRADE"]  # replay backlog next
        assert json.loads(websocket.sent_messages[4]).get("live") is True  # hot last
    finally:
        await _cleanup_clients(server)


@pytest.mark.asyncio
async def test_replay_buffer_enqueues_instead_of_sending_inline() -> None:
    """_replay_buffer must return without any direct socket send — the drain
    task owns delivery, keeping the receive loop free during cold open."""
    server = _make_server(queue_size=4)
    websocket = FakeWebSocket()
    await _attach_client(server, websocket, start_drain=False)

    try:
        server._history_buffers["TRADE"].append(json.dumps({"eventType": "TRADE", "h": 1}))
        server._history_buffers["TRADE"].append(json.dumps({"eventType": "TRADE", "h": 2}))
        await server._replay_buffer(websocket)

        assert websocket.sent_messages == []  # nothing sent inline
        assert len(server._client_replay[websocket]) == 2
        assert server._client_wakeups[websocket].is_set()
    finally:
        await _cleanup_clients(server)
