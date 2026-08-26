"""Topic-subscription filter tests (frontend v2 plan §4.2)."""

from __future__ import annotations

from collections import deque

from booksmart.config import WebSocketAuthConfig
from booksmart.core.event_bus import EventBus
from booksmart.websocket import auth as ws_auth
from booksmart.websocket.server import (
    TOPIC_FILTER_BYPASS,
    VALID_TOPICS,
    WebSocketServer,
    _QueuedOutboundMessage,
)


def _make_server() -> WebSocketServer:
    return WebSocketServer(
        EventBus(),
        port=0,
        auth_config=WebSocketAuthConfig(
            passphrase_hash=ws_auth.hash_passphrase("test-pass"),
            secret="test-secret-0123456789abcdef0123456789abcdef",
        ),
    )


def _wire_client(server: WebSocketServer) -> object:
    ws = object()
    server._client_hot[ws] = deque(maxlen=server._outbound_queue_size)
    server._client_control[ws] = deque()
    import asyncio

    server._client_wakeups[ws] = asyncio.Event()
    return ws


def _enqueue(server: WebSocketServer, ws: object, event_type: str, *, hot: bool = False) -> None:
    server._enqueue_for_client(
        ws, _QueuedOutboundMessage(event_type=event_type, hot=hot, message="{}")
    )


def _queued_types(server: WebSocketServer, ws: object) -> list[str]:
    return [m.event_type for m in server._client_control[ws]] + [
        m.event_type for m in server._client_hot[ws]
    ]


def test_no_subscribe_means_all_topics_backcompat() -> None:
    server = _make_server()
    ws = _wire_client(server)
    # Never subscribed → every topic passes.
    assert server._topics_allow(ws, "TRADE") is True
    assert server._topics_allow(ws, "UOA") is True
    assert server._topics_allow(ws, "OPTIONS_LADDER") is True


def test_subscribe_replaces_set_and_filters() -> None:
    server = _make_server()
    ws = _wire_client(server)
    server._client_topics[ws] = frozenset({"TRADE", "DELTA"})

    assert server._topics_allow(ws, "TRADE") is True
    assert server._topics_allow(ws, "DELTA") is True
    assert server._topics_allow(ws, "UOA") is False
    assert server._topics_allow(ws, "OPTIONS_LADDER") is False


def test_control_types_bypass_filter() -> None:
    server = _make_server()
    ws = _wire_client(server)
    # Subscribed to nothing at all — bypass frames still pass.
    server._client_topics[ws] = frozenset()
    for event_type in TOPIC_FILTER_BYPASS:
        assert server._topics_allow(ws, event_type) is True
    assert TOPIC_FILTER_BYPASS == {"REPLY", "HELLO", "OPTIONS_STATUS", "UOA_STATUS"}


def test_enqueue_drops_filtered_events_at_the_single_enqueue_point() -> None:
    server = _make_server()
    ws = _wire_client(server)
    server._client_topics[ws] = frozenset({"DELTA"})

    _enqueue(server, ws, "DELTA")  # control queue
    _enqueue(server, ws, "UOA")  # filtered out
    _enqueue(server, ws, "TRADE", hot=True)  # hot queue, filtered out
    _enqueue(server, ws, "HELLO")  # bypass

    queued = _queued_types(server, ws)
    assert "DELTA" in queued
    assert "HELLO" in queued
    assert "UOA" not in queued
    assert "TRADE" not in queued


async def test_handle_subscribe_replace_set_ok() -> None:
    server = _make_server()
    ws = _wire_client(server)
    replies: list[dict] = []
    server._send_reply = _capture_reply(replies)

    await server._handle_subscribe(ws, {"topics": ["TRADE", "DELTA", "TRADE"]}, "r1")

    assert server._client_topics[ws] == frozenset({"TRADE", "DELTA"})
    assert replies[0]["ok"] is True
    assert sorted(replies[0]["data"]["topics"]) == ["DELTA", "TRADE"]


async def test_handle_subscribe_unknown_topic_rejected_lists_valid() -> None:
    server = _make_server()
    ws = _wire_client(server)
    replies: list[dict] = []
    server._send_reply = _capture_reply(replies)

    await server._handle_subscribe(ws, {"topics": ["TRADE", "BOGUS"]}, "r2")

    # Rejected wholesale — the existing (absent) set is left untouched.
    assert ws not in server._client_topics
    assert replies[0]["ok"] is False
    assert replies[0]["error"] == "unknown_topic"
    assert replies[0]["data"]["unknown"] == ["BOGUS"]
    assert set(replies[0]["data"]["valid_topics"]) == set(VALID_TOPICS)


async def test_handle_subscribe_non_list_rejected() -> None:
    server = _make_server()
    ws = _wire_client(server)
    replies: list[dict] = []
    server._send_reply = _capture_reply(replies)

    await server._handle_subscribe(ws, {"topics": "TRADE"}, "r3")

    assert replies[0]["ok"] is False
    assert replies[0]["error"] == "invalid_topics"


def test_valid_topics_covers_every_serialized_event_type() -> None:
    # Every new §4.3 event type must be a subscribable topic.
    for event_type in (
        "LARGE_TRADE",
        "LARGE_TRADE_FT",
        "VOLUME_PROFILE",
        "COB_SNAPSHOT",
        "REGIME_UPDATE",
        "LEVEL_REACTION",
        "OPTIONS_LADDER",
        "EPISODE",
    ):
        assert event_type in VALID_TOPICS


async def test_episode_topic_is_registered() -> None:
    """P6 review F3, and the same shape as ``test_heat_topic_is_registered``.

    Membership was pinned by nothing, and the symptom of losing it is the worst
    available one: the tape still works. ``_handle_subscribe`` rejects the WHOLE
    request on one unknown topic, so the client's set is never recorded, and
    ``_topics_allow`` reads an absent set as backwards compatibility and admits
    everything. The operator would see their episodes arrive, along with every
    other stream on the server, and nothing anywhere would report an error.

    So the arm asserts the consequence rather than the membership alone. A
    subscribe naming EPISODE is accepted, the set is recorded, and the recorded
    set is what filters - which is the property that silently inverts.
    """
    assert "EPISODE" in VALID_TOPICS

    server = _make_server()
    ws = _wire_client(server)
    replies: list[dict] = []
    server._send_reply = _capture_reply(replies)

    await server._handle_subscribe(ws, {"topics": ["EPISODE"]}, "r4")

    assert replies[0]["ok"] is True, replies[0]
    assert server._client_topics[ws] == frozenset({"EPISODE"})
    assert server._topics_allow(ws, "EPISODE") is True
    assert server._topics_allow(ws, "TRADE") is False


def _capture_reply(sink: list[dict]):
    async def _reply(ws, req_id, *, ok, data=None, error=None):
        sink.append({"reqId": req_id, "ok": ok, "data": data, "error": error})

    return _reply
