"""Phase 2 step 2.1: a queued ``bytes`` payload reaches ``websocket.send`` intact.

The heat column is already a binary frame when the sampler hands it over. Every
other event on this server is a JSON string, and the binary-subprotocol path
transcodes that string to MessagePack on the way out. A frame that is already
bytes must skip the transcode entirely, on both subprotocols, or the client
receives MessagePack-wrapped bytes and ``decodeBkh2`` throws on the magic.

The frame under test is produced by the real ``ColumnSampler``, not hand-built.
Per the positive-control rule, the JSON arm below is green today and its job is
to prove the assertion can pass at all; it is not the binary arm loosened until
it admits something.
"""

from __future__ import annotations

import asyncio
from collections import deque
from dataclasses import dataclass, field

import pytest

from booksmart.config import WebSocketAuthConfig
from booksmart.core.event_bus import EventBus
from booksmart.feeds.rithmic.order_book import SeedState
from booksmart.heatmap.sampler import ColumnSampler
from booksmart.websocket import auth as ws_auth
from booksmart.websocket.server import WebSocketServer, _QueuedOutboundMessage


class _BBO:
    def __init__(self, bid: float, ask: float) -> None:
        self.bid = bid
        self.ask = ask


class _StubBook:
    """The producer surface the sampler is allowed to touch."""

    def __init__(self, levels: list[tuple[float, str, int]]) -> None:
        self.levels = levels

    def get_resting_levels(self) -> list[tuple[float, str, int, float]]:
        return [(price, side, size, 0.0) for price, side, size in self.levels]

    def get_bbo(self) -> _BBO:
        return _BBO(bid=100.0, ask=100.25)

    def seed_state(self, now_mono: float | None = None) -> SeedState:
        return SeedState.SEEDED


def _real_column_frame() -> bytes:
    """One BKH2 frame straight out of the production sampler."""
    sampler = ColumnSampler(
        _StubBook([(100.0, "BID", 7), (100.25, "ASK", 11)]),
        tick_size=0.25,
    )
    return sampler.sample(1_750_000_000_000)


@dataclass(eq=False)
class FakeWebSocket:
    remote_address: tuple[str, int] = ("127.0.0.1", 8765)
    subprotocol: str | None = None
    sent_messages: list[str | bytes] = field(default_factory=list)

    async def send(self, message: str | bytes) -> None:
        self.sent_messages.append(message)


def _make_server() -> WebSocketServer:
    return WebSocketServer(
        EventBus(),
        port=0,
        auth_config=WebSocketAuthConfig(
            passphrase_hash=ws_auth.hash_passphrase("test-pass"),
            secret="test-secret-0123456789abcdef0123456789abcdef",
        ),
    )


async def _attach(
    server: WebSocketServer, websocket: FakeWebSocket, fmt: str
) -> None:
    server._clients.add(websocket)
    server._client_formats[websocket] = fmt
    server._client_hot[websocket] = deque(maxlen=server._outbound_queue_size)
    server._client_control[websocket] = deque()
    server._client_replay[websocket] = deque()
    # The heat mailbox, exactly as the connect handler initialises it. A client
    # missing the key is a client _enqueue_for_client drops the column for, so
    # leaving it out here would test a state no connection is ever in.
    server._client_heat[websocket] = None
    server._client_heat_evictions[websocket] = 0
    # And the subscription, for the same reason. Since M1 the heat branch
    # requires explicit membership rather than going through _topics_allow, so
    # a client with no recorded topic set receives no column. Every client that
    # really gets one has sent a subscribe naming HEAT_COLUMN.
    server._client_topics[websocket] = frozenset({"HEAT_COLUMN"})
    server._client_wakeups[websocket] = asyncio.Event()
    server._client_drain_tasks[websocket] = asyncio.create_task(
        server._drain_client_queue(websocket)
    )


async def _cleanup(server: WebSocketServer) -> None:
    for task in server._client_drain_tasks.values():
        task.cancel()
    await asyncio.gather(*server._client_drain_tasks.values(), return_exceptions=True)
    server._client_drain_tasks.clear()
    server._client_hot.clear()
    server._client_control.clear()
    server._client_replay.clear()
    server._client_heat.clear()
    server._client_heat_evictions.clear()
    server._client_wakeups.clear()
    server._client_formats.clear()
    server._client_topics.clear()
    server._clients.clear()


async def _wait_for_one(websocket: FakeWebSocket, timeout: float = 0.5) -> None:
    async def _wait() -> None:
        while not websocket.sent_messages:
            await asyncio.sleep(0.005)

    await asyncio.wait_for(_wait(), timeout=timeout)


async def _relay(fmt: str) -> bytes | str:
    server = _make_server()
    websocket = FakeWebSocket()
    await _attach(server, websocket, fmt)
    try:
        server._enqueue_for_client(
            websocket,
            _QueuedOutboundMessage(
                event_type="HEAT_COLUMN", hot=False, message=_real_column_frame()
            ),
        )
        await _wait_for_one(websocket)
        return websocket.sent_messages[0]
    finally:
        await _cleanup(server)


async def test_bytes_message_is_sent_unwrapped() -> None:
    """The binary subprotocol must not transcode a payload that is already bytes."""
    frame = _real_column_frame()

    sent = await _relay("binary")

    assert isinstance(sent, bytes)
    assert sent == frame
    assert sent[:4] == b"BKH2"


async def test_json_client_receives_the_same_bytes() -> None:
    """Positive control: the JSON path already emits a byte-identical frame."""
    frame = _real_column_frame()

    sent = await _relay("json")

    assert isinstance(sent, bytes)
    assert sent == frame
    assert sent[:4] == b"BKH2"


def test_encode_binary_is_what_breaks_the_binary_arm() -> None:
    """Name the mechanism the binary arm fails on, so the red is legible.

    ``_encode_binary`` calls ``json.loads`` on its argument. A BKH2 frame is not
    UTF-8, so the transcode raises before the send is reached.
    """
    with pytest.raises(UnicodeDecodeError):
        WebSocketServer._encode_binary(_real_column_frame())
