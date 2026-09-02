from __future__ import annotations

import asyncio
import json

import pytest
import websockets

from booksmart.briefs import repository as briefs_repo
from booksmart.config import WebSocketAuthConfig
from booksmart.core.event_bus import EventBus
from booksmart.websocket import auth as ws_auth
from booksmart.websocket.server import (
    WIRE_PROTOCOL_JSON,
    WebSocketServer,
)

# It binds its own server on 127.0.0.1 and connects to it, which is medium by
# the taxonomy and not large: nothing outside this process has to be running.
pytestmark = pytest.mark.medium

_PASSPHRASE = "test-pass"
_SECRET = "test-secret-0123456789abcdef0123456789abcdef"
_AUTH_SUBPROTOCOL_PREFIX = "booksmart-auth."


def _make_auth_config(
    *,
    passphrase_hash: str | None = None,
    secret: str = _SECRET,
) -> WebSocketAuthConfig:
    return WebSocketAuthConfig(
        passphrase_hash=(
            passphrase_hash if passphrase_hash is not None else ws_auth.hash_passphrase(_PASSPHRASE)
        ),
        secret=secret,
    )


def _make_server(*, auth_config: WebSocketAuthConfig | None = None) -> WebSocketServer:
    return WebSocketServer(EventBus(), port=0, auth_config=auth_config or _make_auth_config())


def _server_url(server: WebSocketServer) -> str:
    assert server._server is not None
    port = server._server.sockets[0].getsockname()[1]
    return f"ws://127.0.0.1:{port}"


async def test_port_reports_the_bound_port_after_an_ephemeral_bind():
    """`port=0` means "any free port", so the caller has to be told which one.

    Without this, a test that wants a URL either reaches into `_server.sockets`
    the way `_server_url` above does, or picks a fixed port and collides with
    whatever else is on the host. Four tests in `test_uoa_e2e.py` chose the
    second, which is what put a bind error in the default gate.
    """
    server = _make_server()
    await server.start()
    try:
        bound = server._server.sockets[0].getsockname()[1]  # hygiene: arrange, not assert
        assert server.port == bound, (
            f"WebSocketServer.port reports {server.port} after binding to {bound}. "
            "Expected the port it is actually listening on. A caller given 0 "
            "cannot build a URL, so it reaches into private state or hardcodes."
        )
        assert server.port != 0, (
            "port is still the configured 0, so this is the pre-fix behaviour: "
            "the property returns what was asked for rather than what was bound."
        )
    finally:
        await server.stop()


async def test_port_survives_a_server_object_whose_sockets_are_already_closed():
    """`stop()` empties the sockets before it clears `_server` (server.py:574-577).

    It is suspended at `wait_closed()` while that happens, so anything else on
    the loop can read `.port` in the window. Measured: `close()` leaves one
    socket, `wait_closed()` leaves none.
    """
    server = _make_server()
    await server.start()
    try:
        server._server.close()  # hygiene: arrange, not assert
        await server._server.wait_closed()  # hygiene: arrange, not assert
        assert server.port == 0, (
            f"port reports {server.port} on a server whose sockets are closed but "
            "whose server object is still set. Expected the configured 0, because "
            "there is no bound socket left to read. Unguarded this raises IndexError."
        )
    finally:
        await server.stop()


async def test_port_reports_the_configured_port_before_the_server_starts():
    """The control. A server that never bound has only its configured port,
    and that has to keep working, or every caller needs a started server."""
    server = WebSocketServer(EventBus(), port=18999, auth_config=_make_auth_config())
    assert server.port == 18999, (
        f"port reports {server.port} on an unstarted server configured for 18999. "
        "Expected the configured value, because there is no bound socket to read."
    )


async def _recv_reply(
    websocket: websockets.ClientConnection,
    req_id: int | str,
    *,
    timeout: float = 1.0,
) -> dict:
    loop = asyncio.get_running_loop()
    deadline = loop.time() + timeout
    while True:
        remaining = deadline - loop.time()
        if remaining <= 0:
            raise TimeoutError(f"Timed out waiting for REPLY reqId={req_id}")
        payload = json.loads(await asyncio.wait_for(websocket.recv(), timeout=remaining))
        if payload.get("eventType") == "REPLY" and payload.get("reqId") == req_id:
            return payload


@pytest.fixture()
async def _init_bd(bd_session):
    yield bd_session


@pytest.fixture()
async def ws_server(_init_bd):
    server = _make_server()
    await server.start()
    try:
        yield server, _server_url(server)
    finally:
        await server.stop()


@pytest.mark.asyncio
async def test_login_only_connection_can_log_in_and_issue_valid_token(ws_server) -> None:
    _, url = ws_server
    async with websockets.connect(url) as websocket:
        await websocket.send(
            json.dumps(
                {
                    "action": "login",
                    "reqId": 1,
                    "passphrase": _PASSPHRASE,
                }
            )
        )
        reply = await _recv_reply(websocket, 1)

    assert reply["ok"] is True
    assert reply["eventType"] == "REPLY"
    assert isinstance(reply["data"]["token"], str)
    assert reply["data"]["token"]
    assert ws_auth.verify_session_token(reply["data"]["token"], _SECRET) is True


@pytest.mark.asyncio
async def test_wrong_passphrase_eventually_rate_limits(ws_server) -> None:
    _, url = ws_server
    async with websockets.connect(url) as websocket:
        errors: list[str] = []
        for req_id in range(1, 6):
            await websocket.send(
                json.dumps(
                    {
                        "action": "login",
                        "reqId": req_id,
                        "passphrase": "wrong-pass",
                    }
                )
            )
            reply = await _recv_reply(websocket, req_id)
            errors.append(reply["error"])

    assert errors[:4] == ["invalid_passphrase"] * 4
    assert errors[4] == "rate_limited"


@pytest.mark.asyncio
async def test_invalid_auth_token_is_rejected_at_handshake(ws_server) -> None:
    _, url = ws_server
    with pytest.raises(websockets.exceptions.InvalidStatus):
        await websockets.connect(
            url,
            subprotocols=[f"{_AUTH_SUBPROTOCOL_PREFIX}garbage", WIRE_PROTOCOL_JSON],
        )


@pytest.mark.asyncio
async def test_valid_auth_token_connects_and_receives_on_connect_frames(ws_server) -> None:
    _, url = ws_server
    token = ws_auth.issue_session_token(_SECRET, 3600)
    async with websockets.connect(
        url,
        subprotocols=[f"{_AUTH_SUBPROTOCOL_PREFIX}{token}", WIRE_PROTOCOL_JSON],
    ) as websocket:
        first = json.loads(await asyncio.wait_for(websocket.recv(), timeout=1.0))
        second = json.loads(await asyncio.wait_for(websocket.recv(), timeout=1.0))

        # HELLO is the first on-connect frame (frontend v2 §4.1), followed by the
        # status/brief frames.
        assert first["eventType"] == "HELLO"
        assert second["eventType"] in {"UOA_STATUS", "OPTIONS_STATUS", "MARKET_BRIEF"}


@pytest.mark.asyncio
async def test_negotiated_subprotocol_never_echoes_auth_token(ws_server) -> None:
    _, url = ws_server
    token = ws_auth.issue_session_token(_SECRET, 3600)
    async with websockets.connect(
        url,
        subprotocols=[f"{_AUTH_SUBPROTOCOL_PREFIX}{token}", WIRE_PROTOCOL_JSON],
    ) as websocket:
        assert websocket.subprotocol == WIRE_PROTOCOL_JSON
        assert websocket.subprotocol is not None
        assert not websocket.subprotocol.startswith(_AUTH_SUBPROTOCOL_PREFIX)


@pytest.mark.asyncio
async def test_login_only_connection_cannot_list_briefs(ws_server) -> None:
    _, url = ws_server
    async with websockets.connect(url) as websocket:
        await websocket.send(json.dumps({"action": "list_briefs", "reqId": "briefs-1"}))
        reply = await _recv_reply(websocket, "briefs-1")

    assert reply == {
        "eventType": "REPLY",
        "reqId": "briefs-1",
        "ok": False,
        "error": "unauthorized",
    }


@pytest.mark.asyncio
async def test_authenticated_connection_can_list_briefs(ws_server) -> None:
    _, url = ws_server
    await briefs_repo.save_brief("Seeded brief", session="NEW_YORK")
    token = ws_auth.issue_session_token(_SECRET, 3600)

    async with websockets.connect(
        url,
        subprotocols=[f"{_AUTH_SUBPROTOCOL_PREFIX}{token}", WIRE_PROTOCOL_JSON],
    ) as websocket:
        await websocket.send(json.dumps({"action": "list_briefs", "reqId": "briefs-2"}))
        reply = await _recv_reply(websocket, "briefs-2")

    assert reply["eventType"] == "REPLY"
    assert reply["reqId"] == "briefs-2"
    assert reply["ok"] is True
    assert isinstance(reply["data"], list)
    assert reply["data"][0]["content"] == "Seeded brief"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("passphrase_hash", "secret"),
    [
        ("", _SECRET),
        (ws_auth.hash_passphrase(_PASSPHRASE), ""),
    ],
)
async def test_server_start_fails_closed_without_auth_material(
    passphrase_hash: str,
    secret: str,
    _init_bd,
) -> None:
    server = _make_server(
        auth_config=_make_auth_config(passphrase_hash=passphrase_hash, secret=secret)
    )

    with pytest.raises(
        RuntimeError,
        match="WS_AUTH_PASSPHRASE_HASH and WS_AUTH_SECRET must be set",
    ):
        await server.start()
