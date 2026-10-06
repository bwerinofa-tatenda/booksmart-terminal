"""The ``outlook_runs`` history domain: a lean row per run, scoped to the product."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from booksmart.core.booksmart_data_models import OutlookRunModel
from booksmart.websocket.history_api import HistoryApi

BASE = datetime(2026, 6, 20, 12, 0, 0, tzinfo=timezone.utc)
CONTRACT = json.loads(
    (Path(__file__).resolve().parents[2] / "frontend" / "contract" / "ws_contract.json").read_text(
        encoding="utf-8"
    )
)


@pytest.fixture
async def store():
    from booksmart.core import booksmart_data as bd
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
        yield bd, api
    finally:
        await bd.close_booksmart_data()


@pytest.fixture(autouse=True)
def _pin_active_root(monkeypatch):
    monkeypatch.setattr(HistoryApi, "_active_root", staticmethod(lambda: "GC"))


def _run(generated_at: datetime, **overrides) -> OutlookRunModel:
    base = {
        "instrument": "GC",
        "contract": "GCZ6",
        "generated_at": generated_at,
        "as_of": generated_at - timedelta(seconds=20),
        "frame": "30m",
        "close_at": generated_at - timedelta(seconds=30),
        "trigger": "scheduled",
        "status": "answered",
        "permission": "LONG",
        "confidence": "MEDIUM",
        "answer": {"permission": "LONG", "confidence": "MEDIUM"},
        "facts": {"head": "GC 30m", "facts": [{"id": "F1", "lean": "long", "text": "t"}]},
        "model": "deepseek-v4.1-flash",
        "attempts": [{"model": "DeepSeek V4.1 Flash", "ok": True}],
        "error": None,
    }
    base.update(overrides)
    return OutlookRunModel(**base)


async def _add(bd, *rows) -> list[int]:
    async with bd.get_bd_session() as session:
        for row in rows:
            session.add(row)
        await session.flush()
        return [int(row.id) for row in rows]


def _before(newest: datetime) -> int:
    return int((newest + timedelta(hours=1)).timestamp())


def _instant(text: str) -> datetime:
    parsed = datetime.fromisoformat(text)
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


async def test_a_page_holds_the_lean_row_and_nothing_else(store) -> None:
    bd, api = store
    stored = _run(BASE)
    (run_id,) = await _add(bd, stored)

    out = await api.get_history({"domain": "outlook_runs", "before": _before(BASE)})

    (row,) = out["rows"]
    assert set(row) == set(CONTRACT["history"]["outlook_runs"])
    assert row["id"] == run_id
    assert row["frame"] == "30m"
    assert row["trigger"] == "scheduled"
    assert row["status"] == "answered"
    assert row["permission"] == "LONG"
    assert row["confidence"] == "MEDIUM"
    assert row["model"] == "deepseek-v4.1-flash"
    assert _instant(row["generated_at"]) == BASE
    assert _instant(row["as_of"]) == BASE - timedelta(seconds=20)
    assert _instant(row["close_at"]) == BASE - timedelta(seconds=30)


async def test_a_run_on_demand_has_a_null_close(store) -> None:
    bd, api = store
    await _add(bd, _run(BASE, trigger="on_demand", close_at=None))

    out = await api.get_history({"domain": "outlook_runs", "before": _before(BASE)})

    (row,) = out["rows"]
    assert row["trigger"] == "on_demand"
    assert row["close_at"] is None


async def test_rows_are_scoped_to_the_products_root(store) -> None:
    bd, api = store
    gc_id, es_id, _nq_id = await _add(
        bd, _run(BASE, instrument="GC"), _run(BASE, instrument="ES"), _run(BASE, instrument="NQ")
    )

    own = await api.get_history({"domain": "outlook_runs", "before": _before(BASE)})
    other = await api.get_history(
        {"domain": "outlook_runs", "instrument": "ES", "before": _before(BASE)}
    )

    assert own["instrument"] == "GC"
    assert [row["id"] for row in own["rows"]] == [gc_id]
    assert [row["id"] for row in other["rows"]] == [es_id]


async def test_rows_come_back_oldest_first(store) -> None:
    bd, api = store
    newest = BASE + timedelta(minutes=60)
    ids = await _add(bd, _run(newest), _run(BASE), _run(BASE + timedelta(minutes=30)))

    out = await api.get_history({"domain": "outlook_runs", "before": _before(newest)})

    assert [row["id"] for row in out["rows"]] == [ids[1], ids[2], ids[0]]
