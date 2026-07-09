"""Phase 6: DEPTH_SNAPSHOT replay is latest-only (no stale-wall flash on reconnect)."""

from __future__ import annotations

import json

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


def test_depth_snapshot_buffered_latest_only() -> None:
    server = _server()
    server._buffer_message(
        "DEPTH_SNAPSHOT", json.dumps({"eventType": "DEPTH_SNAPSHOT", "mid": 1})
    )
    server._buffer_message(
        "DEPTH_SNAPSHOT", json.dumps({"eventType": "DEPTH_SNAPSHOT", "mid": 2})
    )
    # Not accumulated as a history ring buffer...
    assert "DEPTH_SNAPSHOT" not in server._history_buffers
    # ...only the freshest snapshot is retained for on-connect replay.
    assert json.loads(server._latest_events["DEPTH_SNAPSHOT"])["mid"] == 2
