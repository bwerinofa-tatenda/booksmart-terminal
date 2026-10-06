"""The two specialist-cadence actions: read and save the active product's cadence."""

from __future__ import annotations

import pytest

from booksmart.config import WebSocketAuthConfig
from booksmart.core import booksmart_data as bd
from booksmart.core.event_bus import EventBus
from booksmart.websocket import auth as ws_auth
from booksmart.websocket.history_api import BadRequestError, HistoryApi
from booksmart.websocket.server import WebSocketServer


@pytest.fixture
async def history_api():
    from booksmart.core import (
        booksmart_data_models,  # noqa: F401
        models,  # noqa: F401
    )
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


@pytest.fixture(autouse=True)
def _pin_active_root(monkeypatch):
    monkeypatch.setattr(HistoryApi, "_active_root", staticmethod(lambda: "GC"))


def _server(api: HistoryApi | None = None) -> WebSocketServer:
    return WebSocketServer(
        EventBus(),
        port=0,
        auth_config=WebSocketAuthConfig(
            passphrase_hash=ws_auth.hash_passphrase("p"),
            secret="test-secret-0123456789abcdef0123456789abcdef",
        ),
        history_api=api,
    )


async def _refusal(api: HistoryApi, msg: dict) -> str:
    with pytest.raises(BadRequestError) as exc:
        await api.set_specialist_cadence(msg)
    return str(exc.value)


async def test_the_cadence_reads_hour_before_any_save(history_api) -> None:
    assert await history_api.get_specialist_cadence({}) == {"cadence": "hour"}


async def test_a_saved_cadence_is_returned_and_read_back(history_api) -> None:
    reply = await history_api.set_specialist_cadence({"cadence": "half"})

    assert reply == {"cadence": "half"}
    assert await history_api.get_specialist_cadence({}) == {"cadence": "half"}


async def test_the_cadence_is_saved_for_the_active_product_only(history_api, monkeypatch) -> None:
    monkeypatch.setattr(HistoryApi, "_active_root", staticmethod(lambda: "ES"))
    await history_api.set_specialist_cadence({"cadence": "half"})

    monkeypatch.setattr(HistoryApi, "_active_root", staticmethod(lambda: "GC"))
    read_as_gc = await history_api.get_specialist_cadence({})
    monkeypatch.setattr(HistoryApi, "_active_root", staticmethod(lambda: "ES"))
    read_as_es = await history_api.get_specialist_cadence({})

    assert read_as_gc == {"cadence": "hour"}, f"GC read ES's cadence: {read_as_gc}"
    assert read_as_es == {"cadence": "half"}, f"ES lost its own cadence: {read_as_es}"


@pytest.mark.parametrize(
    "msg",
    [{"cadence": "weekly"}, {}, {"cadence": 1}, {"cadence": "HALF"}],
    ids=["unknown", "missing", "not_a_string", "wrong_case"],
)
async def test_a_bad_cadence_is_refused_and_nothing_is_saved(history_api, msg: dict) -> None:
    refused_first = await _refusal(history_api, msg)
    read_first = await history_api.get_specialist_cadence({})
    await history_api.set_specialist_cadence({"cadence": "half"})
    refused_after_a_save = await _refusal(history_api, msg)
    read_after = await history_api.get_specialist_cadence({})

    assert (refused_first, refused_after_a_save) == ("bad_cadence", "bad_cadence")
    assert read_first == {"cadence": "hour"}
    assert read_after == {"cadence": "half"}, f"a refused save replaced the cadence: {read_after}"


async def test_a_save_the_store_refuses_is_reported(history_api) -> None:
    await bd.close_booksmart_data()

    with pytest.raises(BadRequestError) as exc:
        await history_api.set_specialist_cadence({"cadence": "half"})

    assert str(exc.value) == "cadence_not_saved"
    assert await history_api.get_specialist_cadence({}) == {"cadence": "hour"}


async def test_the_cadence_actions_route_through_the_server_dispatch(history_api) -> None:
    server = _server(history_api)

    saved = await server._dispatch_history_action("set_specialist_cadence", {"cadence": "half"})
    read = await server._dispatch_history_action("get_specialist_cadence", {})

    assert saved == {"cadence": "half"}
    assert read == {"cadence": "half"}


async def test_the_cadence_actions_without_a_history_api() -> None:
    server = _server()

    assert await server._dispatch_history_action("get_specialist_cadence", {}) == {
        "cadence": "hour"
    }
    with pytest.raises(BadRequestError) as exc:
        await server._dispatch_history_action("set_specialist_cadence", {"cadence": "half"})
    assert str(exc.value) == "cadence_not_saved"
