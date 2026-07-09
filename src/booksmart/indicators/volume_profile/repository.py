"""Async repository for persisted volume-profile session snapshots.

Mirrors the iceberg evaluation repository: it accepts either an explicit
``AsyncSession`` or an ``async_sessionmaker``-style factory, and brackets each
operation in a transaction.  Reads degrade gracefully — if PostgreSQL is
unavailable, :meth:`get_latest` logs and returns ``None`` rather than raising,
so the prior-day seed is best-effort and never blocks startup.
"""

from __future__ import annotations

import logging
from datetime import date as _date
from typing import Protocol

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.models import VolumeProfileSnapshotModel

logger = logging.getLogger(__name__)


class AsyncSessionFactory(Protocol):
    def __call__(self) -> AsyncSession: ...


def _coerce_date(value: object) -> _date:
    """Accept an ISO ``YYYY-MM-DD`` string or a ``date`` and return a ``date``."""
    if isinstance(value, _date):
        return value
    return _date.fromisoformat(str(value))


class VolumeProfileRepository:
    """Persistence boundary for daily volume-profile snapshots."""

    def __init__(
        self,
        *,
        session: AsyncSession | None = None,
        session_factory: AsyncSessionFactory | None = None,
    ) -> None:
        if session is None and session_factory is None:
            raise ValueError("Either session or session_factory must be provided.")
        self._session = session
        self._session_factory = session_factory

    async def save(self, snapshot: dict) -> None:
        """UPSERT one snapshot keyed on (date, instrument).

        ``snapshot`` is the dict produced by ``VolumeProfileTracker.snapshot``.
        ``merge`` provides dialect-agnostic upsert semantics on the composite
        primary key.
        """
        values = {
            "date": _coerce_date(snapshot["date"]),
            "instrument": snapshot["instrument"],
            "poc_price": snapshot.get("poc"),
            "value_area_high": snapshot.get("value_area_high"),
            "value_area_low": snapshot.get("value_area_low"),
            "session_high": snapshot.get("session_high"),
            "session_low": snapshot.get("session_low"),
            "total_volume": snapshot.get("total_volume"),
            "price_buckets": snapshot.get("price_buckets"),
        }

        if self._session is not None:
            await self._session.merge(VolumeProfileSnapshotModel(**values))
            return

        assert self._session_factory is not None
        # The factory (production: get_pg_session) owns the transaction and
        # commits on exit, matching the other main.py writers; no nested begin().
        async with self._session_factory() as session:
            await session.merge(VolumeProfileSnapshotModel(**values))

    async def get_latest(self, instrument: str) -> dict | None:
        """Return the most recent snapshot for ``instrument`` as a compact dict.

        Tolerates PostgreSQL being unavailable: on any error it logs and
        returns ``None`` instead of propagating.
        """
        stmt = (
            select(VolumeProfileSnapshotModel)
            .where(VolumeProfileSnapshotModel.instrument == instrument)
            .order_by(desc(VolumeProfileSnapshotModel.date))
            .limit(1)
        )
        try:
            row = await self._fetch_one(stmt)
        except Exception:
            logger.warning(
                "volume_profile.get_latest_failed instrument=%s", instrument, exc_info=True
            )
            return None

        if row is None:
            return None

        return {
            "date": row.date.isoformat() if row.date is not None else None,
            "poc": float(row.poc_price) if row.poc_price is not None else None,
            "value_area_high": (
                float(row.value_area_high) if row.value_area_high is not None else None
            ),
            "value_area_low": (
                float(row.value_area_low) if row.value_area_low is not None else None
            ),
            "session_high": (
                float(row.session_high) if row.session_high is not None else None
            ),
            "session_low": (
                float(row.session_low) if row.session_low is not None else None
            ),
        }

    async def get_recent(self, instrument: str, n: int) -> list[dict]:
        """Return up to ``n`` recent snapshots for naked-POC analytics."""
        if n <= 0:
            return []
        stmt = (
            select(VolumeProfileSnapshotModel)
            .where(VolumeProfileSnapshotModel.instrument == instrument)
            .order_by(desc(VolumeProfileSnapshotModel.date))
            .limit(n)
        )
        try:
            rows = await self._fetch_all(stmt)
        except Exception:
            logger.warning(
                "volume_profile.get_recent_failed instrument=%s limit=%s",
                instrument,
                n,
                exc_info=True,
            )
            return []

        return [
            {
                "date": row.date.isoformat() if row.date is not None else None,
                "poc": float(row.poc_price) if row.poc_price is not None else None,
                "value_area_high": (
                    float(row.value_area_high)
                    if row.value_area_high is not None
                    else None
                ),
                "value_area_low": (
                    float(row.value_area_low)
                    if row.value_area_low is not None
                    else None
                ),
                "session_high": (
                    float(row.session_high) if row.session_high is not None else None
                ),
                "session_low": (
                    float(row.session_low) if row.session_low is not None else None
                ),
            }
            for row in rows
        ]

    async def _fetch_one(self, stmt) -> VolumeProfileSnapshotModel | None:
        if self._session is not None:
            result = await self._session.execute(stmt)
            return result.scalar_one_or_none()

        assert self._session_factory is not None
        async with self._session_factory() as session:
            result = await session.execute(stmt)
            return result.scalar_one_or_none()

    async def _fetch_all(self, stmt) -> list[VolumeProfileSnapshotModel]:
        if self._session is not None:
            result = await self._session.execute(stmt)
            return list(result.scalars().all())

        assert self._session_factory is not None
        async with self._session_factory() as session:
            result = await session.execute(stmt)
            return list(result.scalars().all())
