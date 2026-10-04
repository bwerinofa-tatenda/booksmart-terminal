"""Revision 0049 moves stored calendar releases onto their true instant."""

from __future__ import annotations

import importlib.util
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import pytest
from sqlalchemy import select

from booksmart.core.booksmart_data_models import NewsItemModel
from booksmart.news.store import (
    KIND_ECON_EVENT,
    KIND_HEADLINE,
    econ_event_natural_key,
    upsert_news_item,
)

_MIGRATION = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
    / "0049_news_items_event_time_utc.py"
)


def _load_migration():
    spec = importlib.util.spec_from_file_location("migration_0049", _MIGRATION)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


async def _run(bd, step: str) -> None:
    """Run the migration's ``upgrade`` or ``downgrade`` against the test store."""
    module = _load_migration()

    def _go(sync_conn) -> None:
        with patch.object(module.op, "get_bind", return_value=sync_conn):
            getattr(module, step)()

    async with bd.get_bd_engine().begin() as conn:
        await conn.run_sync(_go)


async def _store_release(day: str, hhmm: str, name: str, country: str = "USD", **extra) -> None:
    """Store one release the way the calendar stores it, at a given stored time."""
    event = {
        "event_date": day,
        "event_time": hhmm,
        "event_name": name,
        "country": country,
        "impact": 3,
        "forecast": "0.3%",
        "previous": "0.3%",
        "actual": extra.get("actual"),
        "url": "https://www.forexfactory.com/calendar/1-x",
    }
    await upsert_news_item(
        kind=KIND_ECON_EVENT,
        natural_key=econ_event_natural_key(event),
        title=name,
        source="forexfactory_xml",
        event_time=datetime.fromisoformat(f"{day}T{hhmm}:00+00:00"),
        impact="3",
        country=country,
        forecast="0.3%",
        previous="0.3%",
        actual=extra.get("actual"),
        first_seen_by="GC",
        payload=event,
        fetched_at=datetime(2026, 10, 2, 12, 31, 43, tzinfo=timezone.utc),
    )


async def _rows(bd) -> list[dict]:
    """Every stored row as a dict, ordered by key, with the time read as UTC."""
    async with bd.get_bd_session() as db:
        found = (await db.execute(select(NewsItemModel))).scalars().all()
    out = []
    for row in found:
        when = row.event_time
        if when is not None and when.tzinfo is None:
            when = when.replace(tzinfo=timezone.utc)
        out.append(
            {
                "id": row.id,
                "kind": row.kind,
                "key": row.natural_key,
                "event_time": when,
                "payload": row.payload,
                "actual": row.actual,
                "fetched_at": row.fetched_at,
                "first_seen_by": row.first_seen_by,
            }
        )
    return sorted(out, key=lambda r: r["key"])


def _utc(text: str) -> datetime:
    return datetime.fromisoformat(text).replace(tzinfo=timezone.utc)


async def test_upgrade_moves_a_summer_release_four_hours_earlier(bd_session):
    await _store_release("2026-10-02", "16:30", "Non-Farm Employment Change", actual="29K")
    before = (await _rows(bd_session))[0]

    await _run(bd_session, "upgrade")

    after = (await _rows(bd_session))[0]
    assert after["event_time"] == _utc("2026-10-02T12:30:00"), after
    assert after["key"] == "2026-10-02|12:30|USD|non-farm employment change", after
    assert after["payload"]["event_date"] == "2026-10-02", after
    assert after["payload"]["event_time"] == "12:30", after
    untouched = ("id", "actual", "fetched_at", "first_seen_by", "kind")
    assert {k: after[k] for k in untouched} == {k: before[k] for k in untouched}


async def test_upgrade_moves_a_winter_release_five_hours_earlier(bd_session):
    await _store_release("2026-02-19", "18:30", "Unemployment Claims")

    await _run(bd_session, "upgrade")

    after = (await _rows(bd_session))[0]
    assert after["event_time"] == _utc("2026-02-19T13:30:00"), after
    assert after["key"] == "2026-02-19|13:30|USD|unemployment claims", after


async def test_upgrade_moves_the_date_when_the_true_time_is_the_day_before(bd_session):
    await _store_release("2026-09-18", "02:30", "Late Evening Release", country="JPY")

    await _run(bd_session, "upgrade")

    after = (await _rows(bd_session))[0]
    assert after["event_time"] == _utc("2026-09-17T22:30:00"), after
    assert after["key"] == "2026-09-17|22:30|JPY|late evening release", after
    assert after["payload"]["event_date"] == "2026-09-17", after
    assert after["payload"]["event_time"] == "22:30", after


async def test_the_moved_row_is_the_one_a_corrected_fetch_lands_on(bd_session):
    """The key the migration writes must be the key the store builds from the row."""
    await _store_release("2026-10-02", "16:30", "Non-Farm Employment Change")

    await _run(bd_session, "upgrade")
    await _store_release("2026-10-02", "12:30", "Non-Farm Employment Change")

    rows = await _rows(bd_session)
    assert len(rows) == 1, [r["key"] for r in rows]
    assert econ_event_natural_key(rows[0]["payload"]) == rows[0]["key"]


async def test_upgrade_leaves_a_headline_and_a_timeless_release_alone(bd_session):
    stamp = _utc("2026-10-02T16:30:00")
    await upsert_news_item(
        kind=KIND_HEADLINE,
        natural_key="headline|https://www.forexfactory.com/news/1",
        title="Gold slips",
        source="forexfactory_news",
        event_time=stamp,
    )
    await upsert_news_item(
        kind=KIND_ECON_EVENT,
        natural_key="2026-10-02||USD|untimed release",
        title="Untimed Release",
        source="forexfactory_xml",
        event_time=None,
    )
    before = await _rows(bd_session)

    await _run(bd_session, "upgrade")

    assert await _rows(bd_session) == before


async def test_upgrade_moves_two_same_named_releases_four_hours_apart(bd_session):
    """The later one moves onto the key the earlier one held."""
    await _store_release("2026-09-18", "16:30", "BOJ Press Conference", country="JPY")
    await _store_release("2026-09-18", "12:30", "BOJ Press Conference", country="JPY")

    await _run(bd_session, "upgrade")

    keys = [r["key"] for r in await _rows(bd_session)]
    assert keys == [
        "2026-09-18|08:30|JPY|boj press conference",
        "2026-09-18|12:30|JPY|boj press conference",
    ]


async def test_downgrade_puts_every_row_back(bd_session):
    await _store_release("2026-10-02", "16:30", "Non-Farm Employment Change", actual="29K")
    await _store_release("2026-02-19", "18:30", "Unemployment Claims")
    await _store_release("2026-09-18", "02:30", "Late Evening Release", country="JPY")
    await _store_release("2026-09-18", "16:30", "BOJ Press Conference", country="JPY")
    await _store_release("2026-09-18", "12:30", "BOJ Press Conference", country="JPY")
    before = await _rows(bd_session)

    await _run(bd_session, "upgrade")
    assert await _rows(bd_session) != before
    await _run(bd_session, "downgrade")

    assert await _rows(bd_session) == before


async def test_upgrade_refuses_a_key_that_does_not_carry_its_rows_time(bd_session):
    await _store_release("2026-10-02", "16:30", "Non-Farm Employment Change")
    await upsert_news_item(
        kind=KIND_ECON_EVENT,
        natural_key="2026-10-02|09:00|USD|mismatched release",
        title="Mismatched Release",
        source="forexfactory_xml",
        event_time=_utc("2026-10-02T16:30:00"),
    )
    before = await _rows(bd_session)

    with pytest.raises(RuntimeError, match="natural_key does not carry"):
        await _run(bd_session, "upgrade")

    assert await _rows(bd_session) == before


def test_it_chains_onto_the_current_head():
    module = _load_migration()
    assert module.revision == "0049"
    assert module.down_revision == "0048"
