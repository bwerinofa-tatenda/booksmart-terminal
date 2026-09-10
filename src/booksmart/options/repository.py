"""Async repository for options analytics stored in ``booksmart_data``."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import func, insert, select

from ..core.booksmart_data import bd_degraded, bd_is_sqlite, bd_ready, get_bd_session
from ..core.booksmart_data_models import (
    OiDailyModel,
    OptionsSnapshotModel,
    OptionsStrikeDataModel,
)
from .gex import strike_gex

if TYPE_CHECKING:
    from .types import OptionQuote

logger = logging.getLogger(__name__)


class OptionsRepository:
    """Repository for options analytics data persistence.

    Handles the async ``booksmart_data`` operations for options snapshots and
    per-strike data. Designed as an optional dependency — OptionsEngine works
    without it.
    """

    async def insert_snapshot_with_strikes(
        self,
        snapshot_data: dict,
        quotes: list["OptionQuote"],
        spot_price: float,
        multiplier: int = 100,
    ) -> int:
        """Insert snapshot and all strike data in one transaction.

        Args:
            snapshot_data: Dict with keys matching OptionsSnapshotModel fields
            quotes: List of OptionQuote objects from the chain
            spot_price: Current spot price for GEX calculation
            multiplier: Contract multiplier (default 100 for gold)

        Returns:
            The snapshot ID
        """
        # Compute ALL row payloads BEFORE opening the session so the write
        # transaction holds the database lock only for the insert itself
        # (2026-06-09 slow-consumer incident: per-quote GEX compute inside
        # the transaction stretched the lock across the whole chain walk).
        strike_gex_list = []
        strike_rows: list[dict] = []
        total_gex_vol = 0.0
        for q in quotes:
            oi = q.open_interest or 0
            vol = q.volume or 0
            gex_oi = strike_gex(
                q.gamma, oi, spot_price, multiplier=multiplier, is_call=q.is_call
            )
            gex_vol = strike_gex(
                q.gamma, vol, spot_price, multiplier=multiplier, is_call=q.is_call
            )
            total_gex_vol += gex_vol
            strike_gex_list.append({"strike": q.strike, "gex": gex_oi})
            strike_rows.append(
                {
                    "strike": q.strike,
                    "expiration": q.expiration.isoformat() if q.expiration else "",
                    "option_type": "call" if q.is_call else "put",
                    "bid": q.bid,
                    "ask": q.ask,
                    "volume": vol,
                    "open_interest": oi,
                    "delta": q.delta,
                    "gamma": q.gamma,
                    "iv": q.iv,
                    "gex_oi": gex_oi,
                    "gex_vol": gex_vol,
                }
            )

        # Prefer the engine's strike-aggregated top_5 (matches the walls, P9.13);
        # fall back to the per-quote ranking for direct-repo callers/tests.
        top_5 = snapshot_data.get("top_5_gex")
        if top_5 is None:
            strike_gex_list.sort(key=lambda x: abs(x["gex"]), reverse=True)
            top_5 = strike_gex_list[:5]

        if not bd_ready():
            bd_degraded("insert_snapshot_with_strikes")
            return 0

        fetched_at = snapshot_data.get("fetched_at", datetime.now(timezone.utc))
        async with get_bd_session() as session:
            # Create snapshot
            snapshot = OptionsSnapshotModel(
                symbol=snapshot_data.get("symbol", ""),
                provider=snapshot_data.get("provider", ""),
                fetched_at=fetched_at,
                spot_price=spot_price,
                # total_gex_oi now stores the PURE OI net (P9.13); total_gex is
                # the mixed weighted net kept in total_gex_weighted. Fall back to
                # total_gex for callers that don't provide the split.
                total_gex_oi=snapshot_data.get(
                    "total_gex_oi", snapshot_data.get("total_gex", 0.0)
                ),
                total_gex_vol=total_gex_vol,
                total_gex_weighted=snapshot_data.get("total_gex_weighted"),
                gross_gex=snapshot_data.get("gross_gex"),
                gex_basis=snapshot_data.get("gex_basis"),
                oi_coverage=snapshot_data.get("oi_coverage"),
                expiration_ledger=snapshot_data.get("expiration_ledger") or None,
                spot_source=snapshot_data.get("spot_source"),
                zero_gamma_strike=snapshot_data.get("zero_gamma"),
                call_wall_strike=snapshot_data.get("call_wall_strike"),
                call_wall_gex=snapshot_data.get("call_wall_gex"),
                put_wall_strike=snapshot_data.get("put_wall_strike"),
                put_wall_gex=snapshot_data.get("put_wall_gex"),
                pc_ratio=snapshot_data.get("pc_ratio"),
                top_5_gex=top_5,
                bucket_metrics=snapshot_data.get("bucket_metrics") or None,
            )
            session.add(snapshot)
            await session.flush()
            snapshot_id = snapshot.id

            # Bulk insert strike rows (single executemany, not 1k+ session.add).
            # ``fetched_at`` is denormalised from the parent snapshot (it is the
            # hypertable partition + composite-PK column).
            if strike_rows:
                for row in strike_rows:
                    row["snapshot_id"] = snapshot_id
                    row["fetched_at"] = fetched_at
                # options_strike_data has a composite PK (id, fetched_at) whose
                # id is a Postgres IDENTITY. SQLite (tests) cannot auto-generate a
                # composite-PK id, so assign sequential ids there; Postgres lets
                # IDENTITY populate them.
                if bd_is_sqlite():
                    next_id = (
                        await session.execute(
                            select(func.coalesce(func.max(OptionsStrikeDataModel.id), 0))
                        )
                    ).scalar_one() + 1
                    for offset, row in enumerate(strike_rows):
                        row["id"] = next_id + offset
                await session.execute(insert(OptionsStrikeDataModel), strike_rows)

            logger.info(
                "Stored snapshot id=%d with %d strikes for %s",
                snapshot_id,
                len(quotes),
                snapshot_data.get("symbol", ""),
            )
            return snapshot_id

    async def get_recent_snapshots(
        self,
        symbol: str,
        limit: int = 24,
    ) -> list[dict]:
        """Get recent snapshots for a symbol (last N fetches, default ~1 day)."""
        if not bd_ready():
            bd_degraded("get_recent_snapshots")
            return []
        async with get_bd_session() as session:
            results = (
                (
                    await session.execute(
                        select(OptionsSnapshotModel)
                        .where(OptionsSnapshotModel.symbol == symbol)
                        .order_by(OptionsSnapshotModel.fetched_at.desc())
                        .limit(limit)
                    )
                )
                .scalars()
                .all()
            )
            return [
                {
                    "id": r.id,
                    "symbol": r.symbol,
                    "provider": r.provider,
                    "fetched_at": r.fetched_at,
                    "spot_price": r.spot_price,
                    "total_gex_oi": r.total_gex_oi,
                    "zero_gamma_strike": r.zero_gamma_strike,
                    "call_wall_strike": r.call_wall_strike,
                    "call_wall_gex": r.call_wall_gex,
                    "put_wall_strike": r.put_wall_strike,
                    "put_wall_gex": r.put_wall_gex,
                    "pc_ratio": r.pc_ratio,
                    "top_5_gex": r.top_5_gex,
                    "bucket_metrics": r.bucket_metrics,
                    "expiration_ledger": r.expiration_ledger,
                }
                for r in results
            ]

    async def get_latest_snapshot(self, symbol: str) -> dict | None:
        """Get the most recent snapshot for a symbol."""
        snapshots = await self.get_recent_snapshots(symbol, limit=1)
        return snapshots[0] if snapshots else None

    async def get_oi_shift_inputs(
        self, spot: float, band: float = 100.0
    ) -> tuple[dict, dict] | None:
        """Return the two most recent near-spot OI baselines for OI-shift scoring.

        Loads ``{symbol: (option_type, open_interest)}`` for strikes within
        ``spot +/- band`` on the latest and prior ``oi_daily`` observation dates.
        Returns None when the store is unavailable or fewer than two EOD
        observations exist — the caller then scores oi_shift as neutral.
        """
        if not bd_ready():
            bd_degraded("get_oi_shift_inputs")
            return None
        lo, hi = spot - band, spot + band
        async with get_bd_session() as session:
            dates = (
                await session.execute(
                    select(OiDailyModel.observation_date)
                    .group_by(OiDailyModel.observation_date)
                    .order_by(OiDailyModel.observation_date.desc())
                    .limit(2)
                )
            ).all()
            if len(dates) < 2:
                return None
            today_date, prev_date = dates[0][0], dates[1][0]
            today = await self._oi_near_spot(session, today_date, lo, hi)
            prev = await self._oi_near_spot(session, prev_date, lo, hi)
        if not today or not prev:
            return None
        return today, prev

    @staticmethod
    async def _oi_near_spot(session, obs_date, lo: float, hi: float) -> dict:
        rows = (
            await session.execute(
                select(
                    OiDailyModel.symbol,
                    OiDailyModel.option_type,
                    OiDailyModel.open_interest,
                ).where(
                    OiDailyModel.observation_date == obs_date,
                    OiDailyModel.strike >= lo,
                    OiDailyModel.strike <= hi,
                )
            )
        ).all()
        out: dict[str, tuple[str, float]] = {}
        for symbol, opt_type, oi in rows:
            if not symbol or oi is None:
                continue
            out[symbol] = (opt_type or "?", float(oi))
        return out

    async def get_strikes_by_snapshot(self, snapshot_id: int) -> list[dict]:
        """Get all strike data for a specific snapshot."""
        if not bd_ready():
            bd_degraded("get_strikes_by_snapshot")
            return []
        async with get_bd_session() as session:
            results = (
                (
                    await session.execute(
                        select(OptionsStrikeDataModel)
                        .where(OptionsStrikeDataModel.snapshot_id == snapshot_id)
                        .order_by(OptionsStrikeDataModel.strike)
                    )
                )
                .scalars()
                .all()
            )
            return [
                {
                    "id": r.id,
                    "snapshot_id": r.snapshot_id,
                    "strike": r.strike,
                    "expiration": r.expiration,
                    "option_type": r.option_type,
                    "bid": r.bid,
                    "ask": r.ask,
                    "volume": r.volume,
                    "open_interest": r.open_interest,
                    "delta": r.delta,
                    "gamma": r.gamma,
                    "iv": r.iv,
                    "gex_oi": r.gex_oi,
                    "gex_vol": r.gex_vol,
                    "oi_change_1d": r.oi_change_1d,
                    "vol_change_20m": r.vol_change_20m,
                }
                for r in results
            ]
