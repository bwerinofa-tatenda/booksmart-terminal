"""The specialist cadence: one stored choice per product, and the half-hour tick it gates."""

from __future__ import annotations  # noqa: I001

import asyncio
from datetime import datetime, timezone

import pytest
from sqlalchemy import select

from booksmart.core import booksmart_data as bd
from booksmart.core.booksmart_data_models import UserSettingModel
from booksmart.core.specialist_cadence import half_hour_tick, read_cadence, write_cadence
from booksmart.products.registry import get_product_by_root

OPEN = datetime(2026, 10, 2, 14, 30, tzinfo=timezone.utc)
SATURDAY = datetime(2026, 10, 3, 14, 30, tzinfo=timezone.utc)
DAILY_BREAK = datetime(2026, 10, 1, 21, 30, tzinfo=timezone.utc)


def _market_hours():
    return get_product_by_root("GC").market_hours


async def _store_row(store, key: str, value) -> None:
    async with store.get_bd_session() as session:
        session.add(UserSettingModel(key=key, value=value, updated_at=OPEN))


async def _rows(store, key: str) -> list:
    async with store.get_bd_session() as session:
        stmt = select(UserSettingModel).where(UserSettingModel.key == key)
        return (await session.execute(stmt)).scalars().all()


def _recording_run(calls: list):
    async def _run() -> bool:
        calls.append("run")
        return True

    return _run


async def _tick(now: datetime, lock: asyncio.Lock, run) -> str:
    return await half_hour_tick(
        root="GC", market_hours=_market_hours(), now=now, lock=lock, run=run
    )


async def test_a_missing_row_reads_as_hour(bd_session) -> None:
    assert await read_cadence("GC") == "hour"


async def test_a_saved_cadence_is_read_back_for_its_own_product(bd_session) -> None:
    saved = await write_cadence("GC", "half")

    assert saved is True
    assert await read_cadence("GC") == "half"
    assert await read_cadence("ES") == "hour"


async def test_the_cadence_is_stored_under_the_products_key_as_a_bare_string(bd_session) -> None:
    await write_cadence("GC", "half")
    await _store_row(bd_session, "specialist_cadence.ES", "half")

    stored = [(row.key, row.value) for row in await _rows(bd_session, "specialist_cadence.GC")]
    assert stored == [("specialist_cadence.GC", "half")], f"rows for GC's key: {stored}"
    assert await read_cadence("ES") == "half"


async def test_a_second_save_replaces_the_first(bd_session) -> None:
    await write_cadence("GC", "half")
    await write_cadence("GC", "hour")

    assert await read_cadence("GC") == "hour"
    rows = await _rows(bd_session, "specialist_cadence.GC")
    assert len(rows) == 1, f"expected one row for GC's key, got {len(rows)}"


async def test_an_unknown_stored_value_reads_as_hour(bd_session) -> None:
    await _store_row(bd_session, "specialist_cadence.GC", "weekly")
    await _store_row(bd_session, "specialist_cadence.ES", {"cadence": "half"})

    assert await read_cadence("GC") == "hour"
    assert await read_cadence("ES") == "hour"


async def test_a_store_that_is_not_ready_reads_as_hour_and_saves_nothing() -> None:
    await bd.close_booksmart_data()

    assert await read_cadence("GC") == "hour"
    assert await write_cadence("GC", "half") is False


async def test_a_store_that_fails_reads_as_hour_and_saves_nothing() -> None:
    await bd.init_booksmart_data("sqlite+aiosqlite://")
    try:
        assert await read_cadence("GC") == "hour"
        assert await write_cadence("GC", "half") is False
    finally:
        await bd.close_booksmart_data()


@pytest.mark.parametrize("now", [SATURDAY, DAILY_BREAK], ids=["saturday", "daily_break"])
async def test_the_tick_is_closed_outside_market_hours(bd_session, now: datetime) -> None:
    calls: list = []
    lock = asyncio.Lock()

    before_any_row = await _tick(now, lock, _recording_run(calls))
    await write_cadence("GC", "half")
    at_cadence_half = await _tick(now, lock, _recording_run(calls))

    assert (before_any_row, at_cadence_half) == ("closed", "closed")
    assert calls == [], f"a closed market ran the panel {len(calls)} time(s)"


async def test_the_tick_does_nothing_at_cadence_hour(bd_session) -> None:
    calls: list = []
    lock = asyncio.Lock()

    lock_free = await _tick(OPEN, lock, _recording_run(calls))
    await lock.acquire()
    lock_held = await _tick(OPEN, lock, _recording_run(calls))

    assert (lock_free, lock_held) == ("cadence_hour", "cadence_hour")
    assert calls == [], f"cadence hour ran the panel {len(calls)} time(s)"


async def test_the_tick_is_busy_while_a_brief_is_generating(bd_session) -> None:
    await write_cadence("GC", "half")
    calls: list = []
    lock = asyncio.Lock()
    await lock.acquire()

    result = await asyncio.wait_for(_tick(OPEN, lock, _recording_run(calls)), timeout=1.0)

    assert result == "busy"
    assert calls == [], f"a tick behind a held lock ran the panel {len(calls)} time(s)"
    assert lock.locked() is True, "the tick released a lock it did not take"


async def test_the_tick_runs_under_the_lock_and_frees_it(bd_session) -> None:
    await write_cadence("GC", "half")
    lock = asyncio.Lock()
    held_during_run: list[bool] = []

    async def _run() -> bool:
        held_during_run.append(lock.locked())
        return True

    result = await _tick(OPEN, lock, _run)

    assert result == "ran"
    assert held_during_run == [True], f"lock held during each run: {held_during_run}"
    assert lock.locked() is False, "the tick left the lock held"


async def test_a_run_that_raises_leaves_the_lock_free(bd_session) -> None:
    await write_cadence("GC", "half")
    lock = asyncio.Lock()

    async def _run() -> bool:
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError, match="boom"):
        await _tick(OPEN, lock, _run)

    assert lock.locked() is False, "a run that raised left the lock held"
