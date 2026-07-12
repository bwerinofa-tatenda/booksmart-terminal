"""user_settings action tests (frontend v2 plan §4.6)."""

from __future__ import annotations

import pytest

from booksmart.websocket.history_api import BadRequestError, HistoryApi


@pytest.fixture
async def settings_api():
    from booksmart.core import booksmart_data as bd
    from booksmart.core import booksmart_data_models  # noqa: F401
    from booksmart.core import models  # noqa: F401
    from booksmart.core.database import Base

    await bd.init_booksmart_data("sqlite+aiosqlite://")
    engine = bd.get_bd_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    api = HistoryApi(pg_session_factory=bd.get_bd_session, bd_session_factory=bd.get_bd_session)
    try:
        yield api
    finally:
        await bd.close_booksmart_data()


async def test_set_then_get_roundtrip(settings_api) -> None:
    api = settings_api
    blob = {"theme": "dark", "accent": "gold", "peek": {"position": "top"}}
    saved = await api.set_settings({"entries": {"ui.v1": blob}})
    assert saved == {"saved": 1}

    out = await api.get_settings({})
    assert out == {"entries": {"ui.v1": blob}}


async def test_get_settings_key_filter(settings_api) -> None:
    api = settings_api
    await api.set_settings({"entries": {"ui.v1": {"a": 1}, "other": {"b": 2}}})
    out = await api.get_settings({"keys": ["ui.v1"]})
    assert out == {"entries": {"ui.v1": {"a": 1}}}


async def test_set_settings_upsert_overwrites(settings_api) -> None:
    api = settings_api
    await api.set_settings({"entries": {"ui.v1": {"v": 1}}})
    await api.set_settings({"entries": {"ui.v1": {"v": 2}}})
    out = await api.get_settings({"keys": ["ui.v1"]})
    assert out["entries"]["ui.v1"] == {"v": 2}


async def test_set_settings_requires_entries(settings_api) -> None:
    api = settings_api
    with pytest.raises(BadRequestError) as exc:
        await api.set_settings({"entries": {}})
    assert str(exc.value) == "entries_required"


async def test_set_settings_value_size_cap_64kib(settings_api) -> None:
    api = settings_api
    big = {"blob": "x" * (64 * 1024 + 10)}
    with pytest.raises(BadRequestError) as exc:
        await api.set_settings({"entries": {"ui.v1": big}})
    assert str(exc.value) == "value_too_large"
    # nothing persisted
    out = await api.get_settings({})
    assert out == {"entries": {}}


async def test_get_settings_empty_when_unset(settings_api) -> None:
    api = settings_api
    out = await api.get_settings({"keys": ["ui.v1"]})
    assert out == {"entries": {}}


async def test_settings_actions_route_through_server_dispatch(settings_api) -> None:
    """set_settings / get_settings reach the API via the server dispatcher."""
    from booksmart.config import WebSocketAuthConfig
    from booksmart.core.event_bus import EventBus
    from booksmart.websocket import auth as ws_auth
    from booksmart.websocket.server import WebSocketServer

    server = WebSocketServer(
        EventBus(),
        port=0,
        auth_config=WebSocketAuthConfig(
            passphrase_hash=ws_auth.hash_passphrase("p"),
            secret="test-secret-0123456789abcdef0123456789abcdef",
        ),
        history_api=settings_api,
    )
    await server._dispatch_history_action(
        "set_settings", {"entries": {"ui.v1": {"z": 9}}}
    )
    out = await server._dispatch_history_action("get_settings", {"keys": ["ui.v1"]})
    assert out == {"entries": {"ui.v1": {"z": 9}}}
