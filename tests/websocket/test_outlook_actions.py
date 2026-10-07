"""The two bias actions: fetch one stored run in full, and start a run on demand."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pytest

from booksmart.config import WebSocketAuthConfig
from booksmart.core import booksmart_data as bd
from booksmart.core.booksmart_data_models import OutlookRunModel
from booksmart.core.event_bus import EventBus
from booksmart.websocket import auth as ws_auth
from booksmart.websocket.history_api import BadRequestError, HistoryApi
from booksmart.websocket.server import WebSocketServer

BASE = datetime(2026, 6, 20, 12, 0, 0, tzinfo=timezone.utc)
ANSWER = {"permission": "LONG", "confidence": "MEDIUM", "reasons_for": ["F1"]}
FACTS = {"head": "GC 30m", "facts": [{"id": "F1", "lean": "long", "text": "t"}]}
LEAN = json.loads(
    (Path(__file__).resolve().parents[2] / "frontend" / "contract" / "ws_contract.json").read_text(
        encoding="utf-8"
    )
)["history"]["outlook_runs"]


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


async def _store_run() -> int:
    row = OutlookRunModel(
        instrument="GC",
        contract="GCZ6",
        generated_at=BASE,
        as_of=BASE,
        frame="30m",
        close_at=BASE,
        trigger="scheduled",
        status="answered",
        permission="LONG",
        confidence="MEDIUM",
        answer=ANSWER,
        facts=FACTS,
        model="deepseek-v4.1-flash",
        attempts=[{"model": "DeepSeek V4.1 Flash", "ok": True}],
        error=None,
    )
    async with bd.get_bd_session() as session:
        session.add(row)
        await session.flush()
        return int(row.id)


class _Service:
    def __init__(self, result: tuple[bool, str | None]) -> None:
        self._result = result
        self.frames: list[str] = []

    def request_run(self, frame: str) -> tuple[bool, str | None]:
        self.frames.append(frame)
        return self._result


async def test_get_outlook_run_returns_the_full_row(history_api) -> None:
    run_id = await _store_run()
    server = _server(history_api)

    reply = await server._dispatch_history_action("get_outlook_run", {"id": run_id})

    run = reply["run"]
    assert set(run) == {*LEAN, "contract", "answer", "facts", "error"}
    assert len(run) == 14
    assert run["id"] == run_id
    assert run["contract"] == "GCZ6"
    assert run["answer"] == ANSWER
    assert run["facts"] == FACTS
    assert run["error"] is None
    assert "attempts" not in run


async def test_get_outlook_run_gives_null_for_an_unknown_id(history_api) -> None:
    await _store_run()
    server = _server(history_api)

    reply = await server._dispatch_history_action("get_outlook_run", {"id": 99})

    assert reply == {"run": None}


@pytest.mark.parametrize("msg", [{}, {"id": "7"}, {"id": 7.5}, {"id": True}])
async def test_get_outlook_run_refuses_a_bad_id(history_api, msg: dict) -> None:
    await _store_run()
    server = _server(history_api)

    with pytest.raises(BadRequestError) as exc:
        await server._dispatch_history_action("get_outlook_run", msg)

    assert str(exc.value) == "bad_id"


async def test_generate_outlook_hands_the_frame_to_the_service() -> None:
    server = _server()
    service = _Service((True, None))
    server.set_outlook_service(service)

    reply = await server._dispatch_history_action("generate_outlook", {"frame": "4h"})

    assert reply == {"accepted": True, "running_frame": None}
    assert service.frames == ["4h"]


async def test_generate_outlook_reports_the_run_in_flight() -> None:
    server = _server()
    server.set_outlook_service(_Service((False, "30m")))

    reply = await server._dispatch_history_action("generate_outlook", {"frame": "4h"})

    assert reply == {"accepted": False, "running_frame": "30m"}


@pytest.mark.parametrize("frame", ["session", "day"])
async def test_generate_outlook_accepts_the_session_and_day_frames(frame: str) -> None:
    server = _server()
    service = _Service((True, None))
    server.set_outlook_service(service)

    reply = await server._dispatch_history_action("generate_outlook", {"frame": frame})

    assert reply == {"accepted": True, "running_frame": None}
    assert service.frames == [frame]


@pytest.mark.parametrize("msg", [{}, {"frame": "1h"}, {"frame": 30}])
async def test_generate_outlook_refuses_a_bad_frame(msg: dict) -> None:
    server = _server()
    service = _Service((True, None))
    server.set_outlook_service(service)

    with pytest.raises(BadRequestError) as exc:
        await server._dispatch_history_action("generate_outlook", msg)

    assert str(exc.value) == "bad_frame"
    assert service.frames == []


async def test_generate_outlook_without_a_service_is_unavailable() -> None:
    server = _server()

    with pytest.raises(BadRequestError) as exc:
        await server._dispatch_history_action("generate_outlook", {"frame": "30m"})

    assert str(exc.value) == "outlook_unavailable"


async def test_a_bad_frame_is_reported_before_a_missing_service() -> None:
    server = _server()

    with pytest.raises(BadRequestError) as exc:
        await server._dispatch_history_action("generate_outlook", {"frame": "1h"})

    assert str(exc.value) == "bad_frame"
