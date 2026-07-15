"""HELLO payload + emission tests (frontend v2 plan §4.1)."""

from __future__ import annotations

import json
from unittest.mock import AsyncMock, MagicMock

from booksmart.config import WebSocketAuthConfig
from booksmart.core.event_bus import EventBus
from booksmart.websocket import auth as ws_auth
from booksmart.websocket.hello import (
    RETENTION_DAYS,
    SESSIONS,
    WS_CONTRACT_VERSION,
    build_hello,
)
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


def test_build_hello_shape() -> None:
    hello = build_hello()
    assert hello["eventType"] == "HELLO"
    assert set(hello["data"].keys()) == {"product", "server"}

    product = hello["data"]["product"]
    assert set(product.keys()) == {
        "product_id",
        "root_symbol",
        "exchange",
        "name",
        "tick_size",
        "tick_value",
        "price_decimals",
        "contract",
        "sessions",
    }
    # Default (no BOOKSMART_PROFILE) resolves to GC.
    assert product["product_id"] == "GC"
    assert product["root_symbol"] == "GC"
    assert product["exchange"] == "COMEX"
    assert product["price_decimals"] == 1
    assert product["tick_size"] == 0.1
    # Front-month contract from the active-instrument provider.
    assert isinstance(product["contract"], str) and product["contract"].startswith("GC")


def test_build_hello_sessions_are_the_literal_4_session_table() -> None:
    sessions = build_hello()["data"]["product"]["sessions"]
    assert [s["name"] for s in sessions] == ["SYDNEY", "ASIA", "LONDON", "NEW_YORK"]
    for session in sessions:
        assert set(session.keys()) == {"name", "start_utc", "end_utc"}
    # Constant is the source of truth.
    assert sessions == [dict(s) for s in SESSIONS]


def test_build_hello_server_block() -> None:
    server = build_hello()["data"]["server"]
    assert server["ws_contract"] == WS_CONTRACT_VERSION == 2
    assert server["retention_days"] == RETENTION_DAYS
    # Honest unlimited retentions preserved as null.
    assert server["retention_days"]["bars"] is None
    assert server["retention_days"]["delta"] == 30
    assert server["retention_days"]["options_strikes"] == 90


async def test_get_hello_action_returns_hello() -> None:
    server = _make_server()
    out = await server._dispatch_history_action("get_hello", {})
    assert out == build_hello()


async def test_send_hello_on_connect_sends_hello_frame() -> None:
    server = _make_server()
    sent: list[str] = []
    ws = MagicMock()
    ws.send = AsyncMock(side_effect=lambda msg: sent.append(msg))
    ws.remote_address = ("127.0.0.1", 12345)
    server._client_formats[ws] = "json"

    await server._send_hello_on_connect(ws)

    assert len(sent) == 1
    payload = json.loads(sent[0])
    assert payload["eventType"] == "HELLO"
    assert payload["data"]["product"]["product_id"] == "GC"
