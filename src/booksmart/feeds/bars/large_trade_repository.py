"""Async read repository for persisted large-trade alerts.

Mirrors ``BarRepository``: accepts either an explicit ``AsyncSession`` or an
``async_sessionmaker``-style factory. Reads degrade gracefully -- if
PostgreSQL is unavailable, methods log and return ``[]`` rather than raising,
so chart-history backfill stays best-effort and never blocks the WS reply.
"""

from __future__ import annotations

import logging
from typing import Protocol

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.models import LargeTradeAlertModel

logger = logging.getLogger(__name__)


class AsyncSessionFactory(Protocol):
    def __call__(self) -> AsyncSession: ...


def _row_to_dict(row: LargeTradeAlertModel) -> dict:
    """Project a stored alert row into a plain dict for the WS serializer."""
    return {
        "ts": row.ts,
        "instrument": row.instrument,
        "threshold_contracts": row.threshold_contracts,
        "trade_volume": row.trade_volume,
        "side": row.side,
        "price": row.price,
        "trade_id": row.trade_id,
    }


class LargeTradeRepository:
    """Read boundary for persisted large-trade alerts."""

    def __init__(
        self,
        *,
        session_factory: AsyncSessionFactory | None = None,
        session: AsyncSession | None = None,
    ) -> None:
        if session is None and session_factory is None:
            raise ValueError("Either session or session_factory must be provided.")
        self._session = session
        self._session_factory = session_factory

    async def load_recent(self, instrument: str, *, limit: int = 50) -> list[dict]:
        stmt = (
            select(LargeTradeAlertModel)
            .where(LargeTradeAlertModel.instrument == instrument)
            .order_by(LargeTradeAlertModel.ts.desc())
            .limit(limit)
        )
        try:
            rows = await self._fetch_all(stmt)
        except Exception:
            logger.warning(
                "large_trades.load_recent_failed instrument=%s",
                instrument,
                exc_info=True,
            )
            return []
        return [_row_to_dict(row) for row in rows]

    async def _fetch_all(self, stmt) -> list[LargeTradeAlertModel]:
        if self._session is not None:
            result = await self._session.execute(stmt)
            return list(result.scalars().all())

        assert self._session_factory is not None
        async with self._session_factory() as session:
            result = await session.execute(stmt)
            return list(result.scalars().all())
