"""Tests for the volume-profile snapshot repository.

The repository targets async PostgreSQL.  There is no live Postgres in CI, so
this mirrors the throwaway-engine approach of ``test_brief_failures.py`` but
against an in-memory ``aiosqlite`` engine (the repo is async).  The production
model declares ``price_buckets`` as PostgreSQL ``JSONB``; we register a SQLite
type-compilation fallback so ``metadata.create_all`` can build the table on
SQLite, where JSON dict/list values round-trip natively.
"""

from __future__ import annotations

from contextlib import asynccontextmanager

import pytest
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.ext.compiler import compiles

from booksmart.core.models import VolumeProfileSnapshotModel
from booksmart.indicators.volume_profile.repository import VolumeProfileRepository


@compiles(JSONB, "sqlite")
def _compile_jsonb_sqlite(element, compiler, **kw):  # pragma: no cover — test shim
    """Render PostgreSQL JSONB as SQLite JSON for the throwaway test engine."""
    return "JSON"


def _make_snapshot(**overrides) -> dict:
    snap = {
        "date": "2026-06-03",
        "instrument": "GCQ6",
        "poc": 2345.6,
        "value_area_high": 2350.0,
        "value_area_low": 2340.0,
        "session_high": 2360.0,
        "session_low": 2330.0,
        "total_volume": 12345,
        "price_buckets": [
            {"price": 2345.6, "volume": 5000, "buy_volume": 3000, "sell_volume": 2000},
            {"price": 2340.0, "volume": 2000, "buy_volume": 900, "sell_volume": 1100},
        ],
    }
    snap.update(overrides)
    return snap


@pytest.fixture()
async def session_factory():
    """Committing async session factory mirroring production ``get_pg_session``.

    Yields a callable returning an async context manager that commits on success
    — the same transaction contract as ``core.database.get_pg_session`` — so the
    repository's session-factory path is exercised exactly as in production (the
    factory owns the commit; the repo no longer opens a nested ``begin()``).
    """
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as conn:
        await conn.run_sync(VolumeProfileSnapshotModel.__table__.create)
    maker = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)

    @asynccontextmanager
    async def _factory():
        async with maker() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    yield _factory
    await engine.dispose()


async def test_save_then_get_latest_round_trip(session_factory):
    repo = VolumeProfileRepository(session_factory=session_factory)

    await repo.save(_make_snapshot())

    latest = await repo.get_latest("GCQ6")
    assert latest is not None
    assert latest["date"] == "2026-06-03"
    assert latest["poc"] == pytest.approx(2345.6)
    assert latest["value_area_high"] == pytest.approx(2350.0)
    assert latest["value_area_low"] == pytest.approx(2340.0)
    assert latest["session_high"] == pytest.approx(2360.0)
    assert latest["session_low"] == pytest.approx(2330.0)


async def test_get_latest_returns_none_when_empty(session_factory):
    repo = VolumeProfileRepository(session_factory=session_factory)
    assert await repo.get_latest("GCQ6") is None


async def test_save_upserts_on_date_instrument(session_factory):
    repo = VolumeProfileRepository(session_factory=session_factory)

    await repo.save(_make_snapshot(poc=2345.6, total_volume=100))
    await repo.save(_make_snapshot(poc=2400.0, total_volume=999))  # same (date, instrument)

    latest = await repo.get_latest("GCQ6")
    assert latest is not None
    assert latest["poc"] == pytest.approx(2400.0)

    # Still a single row: verify via a fresh session.
    from sqlalchemy import func, select

    async with session_factory() as session:
        count = (
            await session.execute(
                select(func.count()).select_from(VolumeProfileSnapshotModel)
            )
        ).scalar_one()
    assert count == 1


async def test_get_latest_picks_most_recent_date(session_factory):
    repo = VolumeProfileRepository(session_factory=session_factory)

    await repo.save(_make_snapshot(date="2026-06-01", poc=1000.0))
    await repo.save(_make_snapshot(date="2026-06-03", poc=3000.0))
    await repo.save(_make_snapshot(date="2026-06-02", poc=2000.0))

    latest = await repo.get_latest("GCQ6")
    assert latest is not None
    assert latest["date"] == "2026-06-03"
    assert latest["poc"] == pytest.approx(3000.0)


async def test_get_recent_returns_newest_first_with_limit(session_factory):
    repo = VolumeProfileRepository(session_factory=session_factory)

    await repo.save(_make_snapshot(date="2026-06-01", poc=1000.0, session_low=990.0, session_high=1010.0))
    await repo.save(_make_snapshot(date="2026-06-03", poc=3000.0, session_low=2990.0, session_high=3010.0))
    await repo.save(_make_snapshot(date="2026-06-02", poc=2000.0, session_low=1990.0, session_high=2010.0))

    recent = await repo.get_recent("GCQ6", 2)

    assert [row["date"] for row in recent] == ["2026-06-03", "2026-06-02"]
    assert recent[0]["poc"] == pytest.approx(3000.0)
    assert recent[0]["session_low"] == pytest.approx(2990.0)
    assert recent[0]["session_high"] == pytest.approx(3010.0)


async def test_get_latest_swallows_errors_returns_none():
    """A broken session factory must not raise — get_latest returns None."""

    def _boom() -> AsyncSession:
        raise RuntimeError("postgres unavailable")

    repo = VolumeProfileRepository(session_factory=_boom)
    assert await repo.get_latest("GCQ6") is None


async def test_get_recent_swallows_errors_returns_empty():
    """A broken session factory must not raise — get_recent returns []."""

    def _boom() -> AsyncSession:
        raise RuntimeError("postgres unavailable")

    repo = VolumeProfileRepository(session_factory=_boom)
    assert await repo.get_recent("GCQ6", 10) == []


def test_constructor_requires_session_or_factory():
    with pytest.raises(ValueError):
        VolumeProfileRepository()
