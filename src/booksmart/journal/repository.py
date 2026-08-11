"""Persistence for the trade journal.

Writes go through ``session.merge()`` rather than a dialect-specific upsert.
That is a deliberate trade: ``merge`` costs a SELECT per row and works
identically on PostgreSQL and on the in-memory SQLite the tests bind, whereas
``postgresql.insert(...).on_conflict_do_update`` would need a dialect branch for
no benefit at this volume. A journal ingests hundreds of rows, not millions.

Unlike the market-data repositories, these methods do **not** swallow errors.
A dropped tape row is a gap in a sampled signal; a dropped trade is a missing
trade in the operator's own record, and it should stop the run loudly.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence
from contextlib import asynccontextmanager
from typing import Protocol

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import JournalDealModel, JournalPositionModel, JournalSymbolMapModel
from .records import JournalDeal, JournalPosition
from .symbols import DEFAULT_PROVIDER, DEFAULT_SYMBOL_MAP, SYMBOL_MAP_NOTES

logger = logging.getLogger(__name__)


class AsyncSessionContext(Protocol):
    def __call__(self): ...


class JournalRepository:
    """Persistence boundary for deals, positions and the symbol map."""

    def __init__(
        self,
        *,
        session_factory: AsyncSessionContext | None = None,
        session: AsyncSession | None = None,
        provider: str = DEFAULT_PROVIDER,
    ) -> None:
        if session is None and session_factory is None:
            raise ValueError("Either session or session_factory must be provided.")
        self._session = session
        self._session_factory = session_factory
        self._provider = provider

    # ── deals ───────────────────────────────────────────────────────────────

    async def upsert_deals(self, deals: Sequence[JournalDeal]) -> int:
        """Insert or refresh each deal, keyed on (provider, account, ticket).

        The MT5 deal ticket is stable, so re-ingesting an overlapping export is
        free and the operator never has to reason about which window they
        already loaded.
        """
        if not deals:
            return 0

        async with self._scope() as session:
            for deal in deals:
                await session.merge(JournalDealModel(**_deal_columns(deal)))

        logger.info("journal.deals_upserted count=%d", len(deals))
        return len(deals)

    async def load_deals_for_positions(
        self, account: str, position_ids: Sequence[int]
    ) -> list[JournalDeal]:
        """Every stored deal belonging to the given positions.

        Positions are re-derived from this, not from the export that triggered
        the run. An export is a trailing window, so the batch on its own can be
        missing the opening fill of a position it closes.
        """
        if not position_ids:
            return []

        stmt = (
            select(JournalDealModel)
            .where(
                JournalDealModel.provider == self._provider,
                JournalDealModel.account == account,
                JournalDealModel.position_id.in_(list(position_ids)),
            )
            # Without this the tie-break between two fills stamped in the same
            # second is whatever the heap returns, and an UPDATE moves a row.
            .order_by(JournalDealModel.ts, JournalDealModel.time_msc)
        )

        async with self._scope() as session:
            rows = (await session.execute(stmt)).scalars().all()
            return [_deal_of(row) for row in rows]

    async def load_deals(self, account: str) -> list[JournalDeal]:
        """Every stored deal for one account, oldest first.

        The whole account rather than a window, because the one caller is the
        rebuild: correcting a timezone has to touch every row that zone was
        ever applied to, not the ones a recent export happened to carry.
        """
        stmt = (
            select(JournalDealModel)
            .where(
                JournalDealModel.provider == self._provider,
                JournalDealModel.account == account,
            )
            .order_by(JournalDealModel.ts_raw)
        )

        async with self._scope() as session:
            rows = (await session.execute(stmt)).scalars().all()
            return [_deal_of(row) for row in rows]

    # ── positions ───────────────────────────────────────────────────────────

    async def upsert_positions(self, positions: Sequence[JournalPosition]) -> int:
        """Insert or refresh each derived position."""
        if not positions:
            return 0

        async with self._scope() as session:
            for position in positions:
                await session.merge(JournalPositionModel(**_position_columns(position)))

        logger.info("journal.positions_upserted count=%d", len(positions))
        return len(positions)

    async def delete_positions(
        self, account: str, position_ids: Sequence[int]
    ) -> int:
        """Remove the derived rows for these positions.

        The counterpart to a refusal in :mod:`booksmart.journal.positions`. A
        group is derivable until the deal that spoils it arrives, so declining
        to write a row is not the same as no row existing: the one an earlier
        ingest wrote is now stale and describes a trade that is not there.

        Deleting derived data is safe because the deals are the source of truth
        and a later ingest rebuilds anything that becomes derivable again. The
        caller passes only ids it actually considered, so this cannot reach a
        position the run never looked at.
        """
        if not position_ids:
            return 0

        stmt = delete(JournalPositionModel).where(
            JournalPositionModel.provider == self._provider,
            JournalPositionModel.account == account,
            JournalPositionModel.position_id.in_(list(position_ids)),
        )

        async with self._scope() as session:
            removed = (await session.execute(stmt)).rowcount or 0

        if removed:
            logger.warning(
                "journal.positions_removed count=%d position_ids=%s; these "
                "could no longer be derived, so the rows they had described "
                "trades that are not in the deals any more",
                removed,
                ",".join(str(pid) for pid in position_ids),
            )
        return removed

    # ── symbol map ──────────────────────────────────────────────────────────

    async def seed_symbol_map(self) -> int:
        """Add any missing default mappings; never touch an existing row.

        Insert-if-absent rather than upsert on purpose. The table is the runtime
        source of truth and the operator may correct a row by hand; a seed that
        overwrote would undo that silently on the next run.
        """
        existing = await self.load_symbol_map()
        missing = {
            symbol: product
            for symbol, product in DEFAULT_SYMBOL_MAP.items()
            if symbol not in existing
        }
        if not missing:
            return 0

        async with self._scope() as session:
            for symbol, product in missing.items():
                session.add(
                    JournalSymbolMapModel(
                        provider=self._provider,
                        broker_symbol=symbol,
                        product=product,
                        note=SYMBOL_MAP_NOTES.get(symbol),
                    )
                )

        logger.info("journal.symbol_map_seeded count=%d", len(missing))
        return len(missing)

    async def upsert_symbol_map(self, mapping: dict[str, str | None]) -> int:
        """Set the product for each broker symbol, overwriting what is there."""
        if not mapping:
            return 0

        async with self._scope() as session:
            for symbol, product in mapping.items():
                await session.merge(
                    JournalSymbolMapModel(
                        provider=self._provider,
                        broker_symbol=symbol,
                        product=product,
                        note=SYMBOL_MAP_NOTES.get(symbol),
                    )
                )
        return len(mapping)

    async def load_symbol_map(self) -> dict[str, str | None]:
        """Return ``{broker_symbol: product}`` for this provider."""
        stmt = select(
            JournalSymbolMapModel.broker_symbol, JournalSymbolMapModel.product
        ).where(JournalSymbolMapModel.provider == self._provider)

        async with self._scope() as session:
            result = await session.execute(stmt)
            return dict(result.all())

    # ── session plumbing ────────────────────────────────────────────────────

    @asynccontextmanager
    async def _scope(self):
        """Yield a session, using the injected one or opening one per call.

        The factory (production: ``get_bd_session``) owns the transaction and
        commits on exit, matching every other writer in this codebase.
        """
        if self._session is not None:
            yield self._session
            return

        assert self._session_factory is not None
        async with self._session_factory() as session:
            yield session


def _deal_of(row: JournalDealModel) -> JournalDeal:
    """Rebuild the value type from a stored row."""
    return JournalDeal(
        provider=row.provider,
        account=row.account,
        ticket=row.ticket,
        order_ticket=row.order_ticket,
        position_id=row.position_id,
        ts=row.ts,
        ts_raw=row.ts_raw,
        time_msc=row.time_msc,
        offset_applied_seconds=row.offset_applied_seconds,
        export_offset_seconds=row.export_offset_seconds,
        export_server_time=row.export_server_time,
        broker_symbol=row.broker_symbol,
        product=row.product,
        deal_type=row.deal_type,
        type_name=row.type_name,
        entry=row.entry,
        entry_name=row.entry_name,
        reason=row.reason,
        reason_name=row.reason_name,
        volume=row.volume,
        price=row.price,
        commission=row.commission,
        swap=row.swap,
        fee=row.fee,
        profit=row.profit,
        comment=row.comment,
    )


def _deal_columns(deal: JournalDeal) -> dict:
    return {
        "provider": deal.provider,
        "account": deal.account,
        "ticket": deal.ticket,
        "order_ticket": deal.order_ticket,
        "position_id": deal.position_id,
        "ts": deal.ts,
        "ts_raw": deal.ts_raw,
        "time_msc": deal.time_msc,
        "offset_applied_seconds": deal.offset_applied_seconds,
        "export_offset_seconds": deal.export_offset_seconds,
        "export_server_time": deal.export_server_time,
        "broker_symbol": deal.broker_symbol,
        "product": deal.product,
        "deal_type": deal.deal_type,
        "type_name": deal.type_name,
        "entry": deal.entry,
        "entry_name": deal.entry_name,
        "reason": deal.reason,
        "reason_name": deal.reason_name,
        "volume": deal.volume,
        "price": deal.price,
        "commission": deal.commission,
        "swap": deal.swap,
        "fee": deal.fee,
        "profit": deal.profit,
        "comment": deal.comment,
    }


def _position_columns(position: JournalPosition) -> dict:
    return {
        "provider": position.provider,
        "account": position.account,
        "position_id": position.position_id,
        "product": position.product,
        "broker_symbol": position.broker_symbol,
        "direction": position.direction,
        "opened_at": position.opened_at,
        "closed_at": position.closed_at,
        "entry_volume": position.entry_volume,
        "closed_volume": position.closed_volume,
        "avg_entry_price": position.avg_entry_price,
        "avg_exit_price": position.avg_exit_price,
        "is_open": position.is_open,
        "gross_profit": position.gross_profit,
        "commission": position.commission,
        "swap": position.swap,
        "fee": position.fee,
        "net_profit": position.net_profit,
        "close_reason": position.close_reason,
        "close_reason_name": position.close_reason_name,
        "deal_count": position.deal_count,
    }
