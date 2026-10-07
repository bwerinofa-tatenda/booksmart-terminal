"""The rows the outlook's fact sheet is built from, read once per run."""

from __future__ import annotations

import asyncio
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING, Any

from sqlalchemy import BigInteger, cast, extract, func, select

from booksmart.core.booksmart_data import bd_ready
from booksmart.core.models import LargeTradeAlertModel, LiquidityKeyLevelModel
from booksmart.feeds.bars import SOURCE_HISTORY, SOURCE_LIVE
from booksmart.news.store import fetch_econ_events_between

from .facts import BARS_LOOKBACK, HORIZON_VIEWS, PRINTS_WINDOWS, OutlookUnavailable

if TYPE_CHECKING:
    from booksmart.products.base import MarketHoursSpec

BAR_SOURCES = (SOURCE_LIVE, SOURCE_HISTORY)
BOOK_LOOKBACK_S = 86400
SNAPSHOT_SPAN_S = 5
# The calendar is read a day either side of the request, which holds any trading day.
EVENTS_SPAN_S = 86400
EVENTS_COUNTRY = "USD"
EVENTS_IMPACT = 3


@dataclass(frozen=True)
class SheetInputs:
    resolved: Mapping[str, Any]
    bars: list[Mapping[str, Any]]
    book: list[Mapping[str, Any]]
    prints: list[Mapping[str, Any]]
    # High-impact releases around the request; None when the calendar wasn't read.
    events: list[Mapping[str, Any]] | None = None


def session_fields(ts: datetime, market_hours: MarketHoursSpec) -> dict[str, Any]:
    """The exchange-clock labels of ``ts`` and the bounds of its trading day, as epochs."""
    ny = ts.astimezone(market_hours.tz)
    opens = market_hours.open
    wall = ny.replace(tzinfo=None)
    base = (wall - timedelta(hours=opens.hour, minutes=opens.minute)).date()
    start = datetime.combine(base, opens, tzinfo=market_hours.tz)
    end = datetime.combine(
        base + timedelta(days=1), market_hours.daily_break[0], tzinfo=market_hours.tz
    )
    return {
        "ny": ny.strftime("%Y-%m-%d %H:%M"),
        "ny_min": ny.hour * 60 + ny.minute,
        "ny_hm": ny.strftime("%H:%M"),
        "sess_start": int(start.timestamp()),
        "sess_end": int(end.timestamp()),
    }


def _utc(epoch: int) -> datetime:
    return datetime.fromtimestamp(epoch, tz=timezone.utc)


def _aware(value: datetime) -> datetime:
    # SQLite gives a timezone-aware column back naive; the stored value is UTC.
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value


def _real(value: Any) -> float | None:
    return None if value is None else float(value)


def _epoch_of(column: Any) -> Any:
    return cast(extract("epoch", column), BigInteger)


async def _book(session: Any, contract: str, ref: int) -> list[Mapping[str, Any]]:
    model = LiquidityKeyLevelModel
    snapshot = (model.instrument == contract, model.event_type == "SNAPSHOT")
    newest = (
        await session.execute(
            select(func.max(model.timestamp)).where(
                *snapshot,
                model.timestamp <= _utc(ref),
                model.timestamp > _utc(ref - BOOK_LOOKBACK_S),
            )
        )
    ).scalar()
    if newest is None:
        return []
    newest = _aware(newest)
    rows = (
        await session.execute(
            select(
                _epoch_of(model.timestamp).label("epoch"),
                model.role,
                model.price_zone,
                model.bucket_start,
                model.bucket_end,
                model.avg_volume,
                model.max_volume,
                model.persistence_pct,
                model.trend,
            )
            .where(
                *snapshot,
                model.timestamp > newest - timedelta(seconds=SNAPSHOT_SPAN_S),
                model.timestamp <= newest,
                model.avg_volume > 0,
            )
            .order_by(model.price_zone)
        )
    ).all()
    return [
        {
            "epoch": int(row.epoch),
            "role": row.role or "",
            "price_zone": _real(row.price_zone),
            "bucket_start": _real(row.bucket_start),
            "bucket_end": _real(row.bucket_end),
            "avg_volume": row.avg_volume,
            "max_volume": row.max_volume,
            "persistence_pct": _real(row.persistence_pct),
            "trend": row.trend or "",
        }
        for row in rows
    ]


async def _prints(
    session: Any, contract: str, ref: int, minutes: int, market_hours: MarketHoursSpec
) -> list[Mapping[str, Any]]:
    model = LargeTradeAlertModel
    rows = (
        await session.execute(
            select(
                _epoch_of(model.ts).label("epoch"),
                model.ts,
                model.side,
                model.trade_volume,
                model.price,
                model.threshold_contracts,
            )
            .where(
                model.instrument == contract,
                model.ts <= _utc(ref),
                model.ts > _utc(ref - minutes * 60),
            )
            .order_by(model.ts)
        )
    ).all()
    return [
        {
            "epoch": int(row.epoch),
            "ny_hm": _aware(row.ts).astimezone(market_hours.tz).strftime("%H:%M"),
            "side": row.side or "",
            "trade_volume": row.trade_volume,
            "price": _real(row.price),
            "threshold_contracts": row.threshold_contracts,
        }
        for row in rows
    ]


async def _events(ref: int, market_hours: MarketHoursSpec) -> list[Mapping[str, Any]] | None:
    # The reader gives an empty list for a store that isn't ready; that is not "no release".
    if not bd_ready():
        return None
    rows = await fetch_econ_events_between(_utc(ref - EVENTS_SPAN_S), _utc(ref + EVENTS_SPAN_S))
    return [
        {
            "epoch": int(row["ts"]),
            "ny_hm": _utc(int(row["ts"])).astimezone(market_hours.tz).strftime("%H:%M"),
            "name": row["name"],
        }
        for row in rows
        if row["country"] == EVENTS_COUNTRY and row["impact"] == EVENTS_IMPACT
    ]


def _bar_rows(bars: list[Any], market_hours: MarketHoursSpec) -> list[Mapping[str, Any]]:
    rows = []
    for bar in bars:
        fields = session_fields(_utc(bar.epoch), market_hours)
        rows.append(
            {
                "epoch": int(bar.epoch),
                "ny": fields["ny"],
                "ny_min": fields["ny_min"],
                "sess_start": fields["sess_start"],
                "sess_end": fields["sess_end"],
                "open": _real(bar.open),
                "high": _real(bar.high),
                "low": _real(bar.low),
                "close": _real(bar.close),
                "volume": int(bar.volume),
                "bid_volume": int(bar.bid_volume),
                "ask_volume": int(bar.ask_volume),
            }
        )
    return rows


async def load_inputs(
    *,
    root: str,
    as_of: datetime,
    frame: str,
    bar_repo: Any,
    pg_session_factory: Any,
    market_hours: MarketHoursSpec,
) -> SheetInputs:
    """Every read the fact sheet needs, as of ``as_of`` cut to the whole second."""
    ref = int(as_of.timestamp())
    no_bars = OutlookUnavailable(f"No {root} minute bars in the 24 hours before the request.")

    contract = await bar_repo.resolve_front_month_instrument(
        root, ref - 86400 + 1, ref, sources=BAR_SOURCES
    )
    if contract is None:
        raise no_bars
    bars = await bar_repo.load_range(
        contract, ref - BARS_LOOKBACK[frame] + 1, ref - 60, sources=BAR_SOURCES
    )
    if not bars:
        raise no_bars

    bar_rows = await asyncio.to_thread(_bar_rows, bars, market_hours)

    async with pg_session_factory() as session:
        book = await _book(session, contract, ref)
        prints = await _prints(session, contract, ref, max(PRINTS_WINDOWS[frame]), market_hours)

    events = await _events(ref, market_hours) if frame in HORIZON_VIEWS else None

    resolved = {
        "instrument": contract,
        "ref_epoch": ref,
        "ref_ny": session_fields(_utc(ref), market_hours)["ny"],
        "last_bar_epoch": int(bars[-1].epoch),
    }
    return SheetInputs(resolved=resolved, bars=bar_rows, book=book, prints=prints, events=events)
