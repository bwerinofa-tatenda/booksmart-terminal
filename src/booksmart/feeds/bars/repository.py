"""Async repository for persisted one-minute OHLCV bars.

Mirrors the volume-profile snapshot repository: it accepts either an explicit
``AsyncSession`` or an ``async_sessionmaker``-style factory, and brackets each
write in the factory's transaction (the factory owns the commit — see
``core.database.get_pg_session``).  Reads and writes degrade gracefully — if
PostgreSQL is unavailable, methods log and return ``0`` / ``[]`` / ``None``
rather than raising, so bar persistence is best-effort and never blocks the
feed.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Collection, Iterable, Protocol

from sqlalchemy import (
    BigInteger,
    Column,
    DateTime,
    Numeric,
    Text,
    func,
    select,
)
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.database import Base
from .series import Bar

logger = logging.getLogger(__name__)


class AsyncSessionFactory(Protocol):
    def __call__(self) -> AsyncSession: ...


class MinuteBarModel(Base):
    """One row per (opening-edge timestamp, instrument) one-minute OHLCV bar.

    ``timestamp`` is the minute the bar OPENS, so the row keyed ``T`` covers
    ``[T, T + 60)`` (see ``series.py``).  Rithmic labels its own bars at the
    closing edge; ``feeds.historical.to_open_edge`` re-stamps them at the decode
    boundary, so nothing below it carries the vendor's axis.  The primary key is
    ``(timestamp, instrument)`` WITHOUT
    ``exchange``: the feed is single-active-instrument (one symbol:exchange
    subscription at a time), so ``exchange`` is data, not identity.
    """

    __tablename__ = "minute_bars"

    timestamp = Column(DateTime(timezone=True), primary_key=True)
    instrument = Column(Text, primary_key=True)
    exchange = Column(Text, nullable=False)
    open = Column(Numeric(12, 4), nullable=False)
    high = Column(Numeric(12, 4), nullable=False)
    low = Column(Numeric(12, 4), nullable=False)
    close = Column(Numeric(12, 4), nullable=False)
    volume = Column(BigInteger, nullable=False)
    bid_volume = Column(BigInteger, nullable=False)
    ask_volume = Column(BigInteger, nullable=False)
    num_trades = Column(BigInteger, nullable=False)
    source = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


# Non-PK columns refreshed on conflict (everything an upsert should overwrite).
_UPSERT_COLUMNS: tuple[str, ...] = (
    "exchange",
    "open",
    "high",
    "low",
    "close",
    "volume",
    "bid_volume",
    "ask_volume",
    "num_trades",
    "source",
)


def _source_filter(sources: Collection[str]):
    """The ``source IN (...)`` predicate for a read, or raise on an empty ask.

    Every read takes ``sources`` as a required argument with no default, because
    ``minute_bars`` pools the live tape and replayed history and the right tape
    differs per consumer. ``sources=()`` is the one way to satisfy that argument
    and still say nothing; it would return an empty result forever, which is
    indistinguishable from a genuinely empty window. Callers raise here rather
    than degrade, and this runs OUTSIDE each method's ``except`` so it cannot be
    swallowed into ``[]``.
    """
    if not sources:
        raise ValueError(
            "sources must name at least one tape; pass SOURCE_LIVE and/or SOURCE_HISTORY"
        )
    return MinuteBarModel.source.in_(tuple(sources))


def _bar_to_row(bar: Bar, *, instrument: str, exchange: str, source: str) -> dict:
    """Convert a :class:`Bar` plus its identifiers into a ``minute_bars`` row dict.

    ``bar.epoch`` is the opening edge of the minute the bar covers, in unix
    seconds (UTC); it becomes the timezone-aware ``timestamp`` primary-key
    component.  Numeric columns accept the float OHLC values directly.
    """
    return {
        "timestamp": datetime.fromtimestamp(bar.epoch, tz=timezone.utc),
        "instrument": instrument,
        "exchange": exchange,
        "open": bar.open,
        "high": bar.high,
        "low": bar.low,
        "close": bar.close,
        "volume": bar.volume,
        "bid_volume": bar.bid_volume,
        "ask_volume": bar.ask_volume,
        "num_trades": bar.num_trades,
        "source": source,
    }


class BarRepository:
    """Persistence boundary for one-minute bars."""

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

    async def upsert_many(
        self,
        bars: Iterable[Bar],
        *,
        instrument: str,
        exchange: str,
        source: str,
        chunk_size: int = 1000,
    ) -> int:
        """UPSERT ``bars`` keyed on (timestamp, instrument); return rows submitted.

        Rows are written in ``chunk_size`` batches, each batch inside its own
        session-factory context (the factory commits on exit).  Conflicts on the
        composite primary key refresh every OHLCV column plus ``source``.  On any
        error this logs and returns ``0`` rather than raising.
        """
        rows = [
            _bar_to_row(bar, instrument=instrument, exchange=exchange, source=source)
            for bar in bars
        ]
        if not rows:
            return 0

        try:
            for start in range(0, len(rows), chunk_size):
                chunk = rows[start : start + chunk_size]
                stmt = pg_insert(MinuteBarModel).values(chunk)
                stmt = stmt.on_conflict_do_update(
                    index_elements=["timestamp", "instrument"],
                    set_={col: getattr(stmt.excluded, col) for col in _UPSERT_COLUMNS},
                )
                await self._execute_write(stmt)
        except Exception:
            logger.warning(
                "bars.upsert_many_failed instrument=%s rows=%d",
                instrument,
                len(rows),
                exc_info=True,
            )
            return 0

        return len(rows)

    async def load_range(
        self,
        instrument: str,
        start_epoch: int,
        end_epoch: int,
        *,
        sources: Collection[str],
    ) -> list[Bar]:
        """Return bars for ``instrument`` with opening-edge epoch in [start, end],
        ascending, restricted to ``sources``.

        Tolerates PostgreSQL being unavailable: on any error it logs and returns
        an empty list.
        """
        source_filter = _source_filter(sources)
        start_ts = datetime.fromtimestamp(start_epoch, tz=timezone.utc)
        end_ts = datetime.fromtimestamp(end_epoch, tz=timezone.utc)
        stmt = (
            select(MinuteBarModel)
            .where(
                MinuteBarModel.instrument == instrument,
                MinuteBarModel.timestamp >= start_ts,
                MinuteBarModel.timestamp <= end_ts,
                source_filter,
            )
            .order_by(MinuteBarModel.timestamp)
        )
        try:
            models = await self._fetch_all(stmt)
        except Exception:
            logger.warning(
                "bars.load_range_failed instrument=%s", instrument, exc_info=True
            )
            return []

        return [_model_to_bar(row) for row in models]

    async def load_before(
        self,
        instrument: str,
        before_epoch: int,
        limit: int,
        *,
        sources: Collection[str],
    ) -> list[Bar]:
        """Return the ``limit`` newest bars for ``instrument`` with opening-edge
        epoch **strictly before** ``before_epoch``, ascending (count-based
        scroll-back paging, D-H2).

        Unlike :meth:`load_range` — a fixed ``[start, end]`` time window — this
        is a COUNT query (``ORDER BY timestamp DESC LIMIT n``, then reversed), so
        a ``before`` landing just after a session gap (e.g. GC's ~49h weekend)
        still returns the pre-gap bars rather than a false-empty page. An empty
        list is a genuine start-of-history. Tolerates PostgreSQL being
        unavailable: on any error it logs and returns an empty list.

        ``sources`` is applied inside the query, so the ``limit`` counts rows of
        the requested tape. Filtering the page afterwards would return short
        pages that read as start-of-history.
        """
        source_filter = _source_filter(sources)
        before_ts = datetime.fromtimestamp(before_epoch, tz=timezone.utc)
        stmt = (
            select(MinuteBarModel)
            .where(
                MinuteBarModel.instrument == instrument,
                MinuteBarModel.timestamp < before_ts,
                source_filter,
            )
            .order_by(MinuteBarModel.timestamp.desc())
            .limit(limit)
        )
        try:
            models = await self._fetch_all(stmt)
        except Exception:
            logger.warning(
                "bars.load_before_failed instrument=%s", instrument, exc_info=True
            )
            return []

        return [_model_to_bar(row) for row in reversed(models)]

    async def load_front_month_range(
        self,
        root: str,
        start_epoch: int,
        end_epoch: int,
        *,
        sources: Collection[str],
    ) -> list[Bar]:
        """Return bars for the liquid front-month contract of ``root`` in-window.

        Among ``minute_bars`` rows whose ``instrument`` starts with ``root``
        (e.g. ``"GC"``) and whose opening-edge epoch falls in [start, end], the
        front-month is the instrument with the **maximum summed volume** over the
        window (the data-driven liquid contract, mirroring how the recorded data's
        active contract was chosen — NOT the contract calendar). Returns that
        instrument's bars ascending, like :meth:`load_range`.

        Empty ``[]`` when no rows match. Tolerates PostgreSQL being unavailable:
        on any error it logs and returns an empty list.

        **Both** of this method's queries take ``sources``: the volume race that
        picks the contract as well as the load of its bars. Filtering only the
        second would let a contract that exists solely as replayed history win a
        live-tape caller's race and then return nothing for it.
        """
        source_filter = _source_filter(sources)
        start_ts = datetime.fromtimestamp(start_epoch, tz=timezone.utc)
        end_ts = datetime.fromtimestamp(end_epoch, tz=timezone.utc)
        front_month_stmt = _front_month_instrument_stmt(root, start_ts, end_ts, sources)
        try:
            instrument = await self._fetch_scalar(front_month_stmt)
            if instrument is None:
                return []
            bars_stmt = (
                select(MinuteBarModel)
                .where(
                    MinuteBarModel.instrument == instrument,
                    MinuteBarModel.timestamp >= start_ts,
                    MinuteBarModel.timestamp <= end_ts,
                    source_filter,
                )
                .order_by(MinuteBarModel.timestamp)
            )
            models = await self._fetch_all(bars_stmt)
        except Exception:
            logger.warning(
                "bars.load_front_month_range_failed root=%s", root, exc_info=True
            )
            return []

        return [_model_to_bar(row) for row in models]

    async def resolve_front_month_instrument(
        self,
        root: str,
        start_epoch: int,
        end_epoch: int,
        *,
        sources: Collection[str],
    ) -> str | None:
        """Return the liquid front-month contract symbol of ``root`` in-window.

        Uses the same volume-resolved selection as :meth:`load_front_month_range`,
        run over ``sources`` only. Returns ``None`` when no rows match or
        PostgreSQL is unavailable.
        """
        start_ts = datetime.fromtimestamp(start_epoch, tz=timezone.utc)
        end_ts = datetime.fromtimestamp(end_epoch, tz=timezone.utc)
        stmt = _front_month_instrument_stmt(root, start_ts, end_ts, sources)
        try:
            return await self._fetch_scalar(stmt)
        except Exception:
            logger.warning(
                "bars.resolve_front_month_instrument_failed root=%s",
                root,
                exc_info=True,
            )
            return None

    async def latest_epoch(
        self, instrument: str, *, sources: Collection[str]
    ) -> int | None:
        """Return the opening-edge epoch of the newest stored bar for
        ``instrument`` on ``sources``.

        Returns ``None`` when there are no rows or PostgreSQL is unavailable.
        """
        stmt = (
            select(MinuteBarModel.timestamp)
            .where(
                MinuteBarModel.instrument == instrument,
                _source_filter(sources),
            )
            .order_by(MinuteBarModel.timestamp.desc())
            .limit(1)
        )
        try:
            ts = await self._fetch_scalar(stmt)
        except Exception:
            logger.warning(
                "bars.latest_epoch_failed instrument=%s", instrument, exc_info=True
            )
            return None

        if ts is None:
            return None
        return int(ts.timestamp())

    async def latest_epoch_for_root(
        self, root: str, before_epoch: int, *, sources: Collection[str]
    ) -> int | None:
        """Return the opening-edge epoch of the newest stored bar for any contract
        of ``root`` strictly before ``before_epoch``, on ``sources``.

        Scans ``minute_bars`` rows whose ``instrument`` starts with ``root``
        (e.g. ``"GC"``) across contract rolls — the anchor for gap-aware
        count-based ``get_bars`` paging. Returns ``None`` when there are no rows
        or PostgreSQL is unavailable.
        """
        before_ts = datetime.fromtimestamp(before_epoch, tz=timezone.utc)
        stmt = (
            select(MinuteBarModel.timestamp)
            .where(
                MinuteBarModel.instrument.like(f"{root}%"),
                MinuteBarModel.timestamp < before_ts,
                _source_filter(sources),
            )
            .order_by(MinuteBarModel.timestamp.desc())
            .limit(1)
        )
        try:
            ts = await self._fetch_scalar(stmt)
        except Exception:
            logger.warning(
                "bars.latest_epoch_for_root_failed root=%s", root, exc_info=True
            )
            return None

        if ts is None:
            return None
        return int(ts.timestamp())

    # ── session plumbing ────────────────────────────────────────────────────

    async def _execute_write(self, stmt) -> None:
        if self._session is not None:
            await self._session.execute(stmt)
            return

        assert self._session_factory is not None
        # The factory (production: get_pg_session) owns the transaction and
        # commits on exit, matching the other main.py writers; no nested begin().
        async with self._session_factory() as session:
            await session.execute(stmt)

    async def _fetch_all(self, stmt) -> list[MinuteBarModel]:
        if self._session is not None:
            result = await self._session.execute(stmt)
            return list(result.scalars().all())

        assert self._session_factory is not None
        async with self._session_factory() as session:
            result = await session.execute(stmt)
            return list(result.scalars().all())

    async def _fetch_scalar(self, stmt):
        if self._session is not None:
            result = await self._session.execute(stmt)
            return result.scalar_one_or_none()

        assert self._session_factory is not None
        async with self._session_factory() as session:
            result = await session.execute(stmt)
            return result.scalar_one_or_none()


def _model_to_bar(row: MinuteBarModel) -> Bar:
    """Convert a stored row back into an immutable :class:`Bar`."""
    return Bar(
        epoch=int(row.timestamp.timestamp()),
        open=float(row.open),
        high=float(row.high),
        low=float(row.low),
        close=float(row.close),
        volume=int(row.volume),
        bid_volume=int(row.bid_volume),
        ask_volume=int(row.ask_volume),
        num_trades=int(row.num_trades),
        source=str(row.source),
    )


def _front_month_instrument_stmt(
    root: str, start_ts: datetime, end_ts: datetime, sources: Collection[str]
):
    like_pattern = f"{root}%"
    return (
        select(MinuteBarModel.instrument)
        .where(
            MinuteBarModel.instrument.like(like_pattern),
            MinuteBarModel.timestamp >= start_ts,
            MinuteBarModel.timestamp <= end_ts,
            _source_filter(sources),
        )
        .group_by(MinuteBarModel.instrument)
        .order_by(func.sum(MinuteBarModel.volume).desc())
        .limit(1)
    )
