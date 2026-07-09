"""Tests for the persisted large-trade read repository."""

from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.models import LargeTradeAlertModel
from booksmart.feeds.bars.large_trade_repository import LargeTradeRepository

_BASE = datetime(2026, 6, 20, 12, 0, tzinfo=timezone.utc)


def _row(index: int, *, side: str = "BUY") -> LargeTradeAlertModel:
    return LargeTradeAlertModel(
        ts=_BASE + timedelta(minutes=index),
        instrument="GCQ6",
        threshold_contracts=20,
        trade_volume=40 + index,
        side=side,
        price=2350.0 + index,
        trade_id=f"trade-{index}",
    )


class _CapturingResult:
    def __init__(self, rows):
        self._rows = list(rows)

    def scalars(self):
        return self

    def all(self):
        return list(self._rows)


class _CapturingSession:
    def __init__(self, executed: list, *, select_rows=None):
        self._executed = executed
        self._select_rows = list(select_rows) if select_rows is not None else []

    async def execute(self, stmt):
        self._executed.append(stmt)
        return _CapturingResult(self._select_rows)


def _make_factory(executed: list, *, select_rows=None):
    @asynccontextmanager
    async def _factory():
        yield _CapturingSession(executed, select_rows=select_rows)

    return _factory


def _make_boom_factory():
    @asynccontextmanager
    async def _factory():
        raise RuntimeError("postgres unavailable")
        yield  # pragma: no cover - never reached

    return _factory


def test_constructor_requires_session_or_factory():
    with pytest.raises(ValueError):
        LargeTradeRepository()


async def test_load_recent_returns_projected_rows_newest_first_and_capped():
    executed: list = []
    repo = LargeTradeRepository(
        session_factory=_make_factory(executed, select_rows=[_row(2), _row(1, side="SELL")])
    )

    rows = await repo.load_recent("GCQ6", limit=2)

    assert rows == [
        {
            "ts": _BASE + timedelta(minutes=2),
            "instrument": "GCQ6",
            "threshold_contracts": 20,
            "trade_volume": 42,
            "side": "BUY",
            "price": 2352.0,
            "trade_id": "trade-2",
        },
        {
            "ts": _BASE + timedelta(minutes=1),
            "instrument": "GCQ6",
            "threshold_contracts": 20,
            "trade_volume": 41,
            "side": "SELL",
            "price": 2351.0,
            "trade_id": "trade-1",
        },
    ]
    sql = str(executed[0].compile(compile_kwargs={"literal_binds": True})).upper()
    assert "ORDER BY" in sql
    assert "DESC" in sql
    assert "LIMIT 2" in sql


async def test_load_recent_swallows_errors_returns_empty():
    repo = LargeTradeRepository(session_factory=_make_boom_factory())

    rows = await repo.load_recent("GCQ6", limit=10)

    assert rows == []
