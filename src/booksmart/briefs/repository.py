"""Async repository for market briefs stored in ``booksmart_data``."""

from __future__ import annotations

import logging
from datetime import date, datetime, timezone

from sqlalchemy import or_, select

from ..ai.output_quality import brief_output_quality_issue, daily_brief_schema_issue
from ..core.booksmart_data import bd_degraded, bd_ready, get_bd_session
from ..core.booksmart_data_models import MarketBriefModel
from ..products.registry import get_active_product

logger = logging.getLogger(__name__)

BRIEF_TYPE_MARKET = "market"
BRIEF_TYPE_DAILY = "daily"
BRIEF_TYPE_WEEKLY = "weekly"
_VALID_BRIEF_TYPES = {BRIEF_TYPE_MARKET, BRIEF_TYPE_DAILY, BRIEF_TYPE_WEEKLY}


def _resolve_instrument(instrument: str | None) -> str:
    """Resolve the product-scope for a read/write.

    Council #8: every product-local brief read is scoped to one instrument on the
    shared spine (GC / ES / NQ write to the same ``booksmart_data`` DB). ``None``
    resolves to the active product's root symbol — the same default ``save_brief``
    stamps — so a GC process never reads (and never gets suppressed by) an ES/NQ
    brief.
    """
    return instrument or get_active_product().root_symbol


def _normalize_brief_type(brief_type: str | None, *, is_weekly: bool = False) -> str:
    if brief_type is None:
        return BRIEF_TYPE_WEEKLY if is_weekly else BRIEF_TYPE_MARKET
    normalized = brief_type.strip().lower()
    if normalized not in _VALID_BRIEF_TYPES:
        raise ValueError(
            f"brief_type must be one of {sorted(_VALID_BRIEF_TYPES)}, got {brief_type!r}"
        )
    return normalized


async def save_brief(
    content: str,
    session: str | None = None,
    is_weekly: bool = False,
    brief_type: str | None = None,
    instrument: str | None = None,
) -> int:
    """Persist a market brief and return its row id.

    ``instrument`` keys the row to a product on the shared spine (WP5); it
    defaults to the active product's root symbol when the caller omits it.
    """
    normalized_type = _normalize_brief_type(brief_type, is_weekly=is_weekly)
    is_weekly = is_weekly or normalized_type == BRIEF_TYPE_WEEKLY
    if not bd_ready():
        bd_degraded("save_brief")
        return 0
    resolved_instrument = _resolve_instrument(instrument)
    async with get_bd_session() as db:
        model = MarketBriefModel(
            instrument=resolved_instrument,
            content=content,
            session=session,
            generated_at=datetime.now(timezone.utc),
            is_weekly=is_weekly,
            brief_type=normalized_type,
        )
        db.add(model)
        await db.flush()
        brief_id = model.id
    logger.debug("Saved brief id=%d", brief_id)
    return brief_id


async def get_latest_brief(instrument: str | None = None) -> dict | None:
    """Return the most recent brief for the active product as a dict, or None."""
    if not bd_ready():
        bd_degraded("get_latest_brief")
        return None
    resolved_instrument = _resolve_instrument(instrument)
    async with get_bd_session() as db:
        row: MarketBriefModel | None = (
            (
                await db.execute(
                    # id tiebreak: same-microsecond generated_at ties resolve to
                    # the most recently inserted row instead of arbitrary order.
                    select(MarketBriefModel)
                    .where(MarketBriefModel.instrument == resolved_instrument)
                    .order_by(
                        MarketBriefModel.generated_at.desc(),
                        MarketBriefModel.id.desc(),
                    )
                )
            )
            .scalars()
            .first()
        )
        if row is None:
            return None
        return _row_to_dict(row)


async def get_briefs_for_date(
    target_date: date, instrument: str | None = None
) -> list[dict]:
    """Return all briefs generated on *target_date* (UTC day) for the active product."""
    start = datetime(target_date.year, target_date.month, target_date.day, tzinfo=timezone.utc)
    end = datetime(
        target_date.year, target_date.month, target_date.day, 23, 59, 59, tzinfo=timezone.utc
    )
    if not bd_ready():
        bd_degraded("get_briefs_for_date")
        return []
    resolved_instrument = _resolve_instrument(instrument)
    async with get_bd_session() as db:
        rows = (
            (
                await db.execute(
                    select(MarketBriefModel)
                    .where(
                        MarketBriefModel.instrument == resolved_instrument,
                        MarketBriefModel.generated_at >= start,
                        MarketBriefModel.generated_at <= end,
                    )
                    .order_by(MarketBriefModel.generated_at)
                )
            )
            .scalars()
            .all()
        )
        return [_row_to_dict(r) for r in rows]


async def get_briefs_for_week(
    week_start: date, week_end: date, instrument: str | None = None
) -> list[dict]:
    """Return briefs between *week_start* and *week_end* inclusive."""
    start = datetime(week_start.year, week_start.month, week_start.day, tzinfo=timezone.utc)
    end = datetime(week_end.year, week_end.month, week_end.day, 23, 59, 59, tzinfo=timezone.utc)
    return await get_briefs_between(start, end, instrument=instrument)


async def get_briefs_between(
    start: datetime,
    end: datetime,
    *,
    brief_type: str | None = None,
    instrument: str | None = None,
) -> list[dict]:
    """Return briefs generated between *start* and *end* inclusive for the active product."""
    start_utc = start if start.tzinfo is not None else start.replace(tzinfo=timezone.utc)
    end_utc = end if end.tzinfo is not None else end.replace(tzinfo=timezone.utc)
    start_utc = start_utc.astimezone(timezone.utc)
    end_utc = end_utc.astimezone(timezone.utc)
    normalized_type = _normalize_brief_type(brief_type) if brief_type is not None else None
    if not bd_ready():
        bd_degraded("get_briefs_between")
        return []
    resolved_instrument = _resolve_instrument(instrument)
    async with get_bd_session() as db:
        stmt = select(MarketBriefModel).where(
            MarketBriefModel.instrument == resolved_instrument,
            MarketBriefModel.generated_at >= start_utc,
            MarketBriefModel.generated_at <= end_utc,
        )
        if normalized_type is not None:
            stmt = stmt.where(MarketBriefModel.brief_type == normalized_type)
        rows = (
            (await db.execute(stmt.order_by(MarketBriefModel.generated_at))).scalars().all()
        )
        return [_row_to_dict(r) for r in rows]


async def daily_brief_exists_for_date(
    target_date: date, instrument: str | None = None
) -> bool:
    """Return True if a usable daily brief exists for the active product on *target_date*."""
    start = datetime(target_date.year, target_date.month, target_date.day, tzinfo=timezone.utc)
    end = datetime(
        target_date.year, target_date.month, target_date.day, 23, 59, 59, tzinfo=timezone.utc
    )
    if not bd_ready():
        bd_degraded("daily_brief_exists_for_date")
        return False
    resolved_instrument = _resolve_instrument(instrument)
    async with get_bd_session() as db:
        rows = (
            await db.execute(
                select(MarketBriefModel.content)
                .where(
                    MarketBriefModel.instrument == resolved_instrument,
                    MarketBriefModel.brief_type == BRIEF_TYPE_DAILY,
                    MarketBriefModel.generated_at >= start,
                    MarketBriefModel.generated_at <= end,
                )
                .order_by(MarketBriefModel.generated_at.desc(), MarketBriefModel.id.desc())
            )
        ).all()
        return any(
            daily_brief_schema_issue(row.content) is None
            and brief_output_quality_issue(row.content) is None
            for row in rows
        )


async def get_daily_briefs_for_week(
    week_start: date, week_end: date, instrument: str | None = None
) -> list[dict]:
    """Return daily briefs between *week_start* and *week_end* inclusive for the active product."""
    start = datetime(week_start.year, week_start.month, week_start.day, tzinfo=timezone.utc)
    end = datetime(week_end.year, week_end.month, week_end.day, 23, 59, 59, tzinfo=timezone.utc)
    if not bd_ready():
        bd_degraded("get_daily_briefs_for_week")
        return []
    resolved_instrument = _resolve_instrument(instrument)
    async with get_bd_session() as db:
        rows = (
            (
                await db.execute(
                    select(MarketBriefModel)
                    .where(
                        MarketBriefModel.instrument == resolved_instrument,
                        MarketBriefModel.brief_type == BRIEF_TYPE_DAILY,
                        MarketBriefModel.generated_at >= start,
                        MarketBriefModel.generated_at <= end,
                    )
                    .order_by(MarketBriefModel.generated_at)
                )
            )
            .scalars()
            .all()
        )
        result = []
        for row in rows:
            data = _row_to_dict(row)
            if (
                daily_brief_schema_issue(data["content"]) is None
                and brief_output_quality_issue(data["content"]) is None
            ):
                result.append(data)
        return result


async def get_latest_daily_brief(
    before: datetime | None = None, instrument: str | None = None
) -> dict | None:
    """Return the latest usable daily brief before *before* (UTC) for the active product."""
    cutoff = before if before is None or before.tzinfo is not None else before.replace(
        tzinfo=timezone.utc
    )
    if not bd_ready():
        bd_degraded("get_latest_daily_brief")
        return None
    resolved_instrument = _resolve_instrument(instrument)
    async with get_bd_session() as db:
        stmt = select(MarketBriefModel).where(
            MarketBriefModel.instrument == resolved_instrument,
            MarketBriefModel.brief_type == BRIEF_TYPE_DAILY,
        )
        if cutoff is not None:
            stmt = stmt.where(MarketBriefModel.generated_at < cutoff)
        rows = (
            (
                await db.execute(
                    stmt.order_by(
                        MarketBriefModel.generated_at.desc(), MarketBriefModel.id.desc()
                    )
                )
            )
            .scalars()
            .all()
        )
        for row in rows:
            data = _row_to_dict(row)
            if (
                daily_brief_schema_issue(data["content"]) is None
                and brief_output_quality_issue(data["content"]) is None
            ):
                return data
        return None


async def weekly_brief_exists_since(
    since: datetime, instrument: str | None = None
) -> bool:
    """Return True if a usable weekly brief for the active product was generated at/after *since*."""
    since_utc = since if since.tzinfo is not None else since.replace(tzinfo=timezone.utc)
    if not bd_ready():
        bd_degraded("weekly_brief_exists_since")
        return False
    resolved_instrument = _resolve_instrument(instrument)
    async with get_bd_session() as db:
        rows = (
            await db.execute(
                select(MarketBriefModel.content)
                .where(
                    MarketBriefModel.instrument == resolved_instrument,
                    or_(
                        MarketBriefModel.is_weekly.is_(True),
                        MarketBriefModel.brief_type == BRIEF_TYPE_WEEKLY,
                    ),
                    MarketBriefModel.generated_at >= since_utc,
                )
                .order_by(MarketBriefModel.generated_at.desc(), MarketBriefModel.id.desc())
            )
        ).all()
        return any(brief_output_quality_issue(row.content) is None for row in rows)


async def list_recent_briefs(
    limit: int = 50, instrument: str | None = None
) -> list[dict]:
    """Return the active product's most recent briefs (newest first) as row dicts.

    Powers the Briefs Lab history menu. Raises on real DB errors (the caller
    turns that into an ``{ok: false, error}`` reply) rather than masking a
    failure as an empty history.
    """
    if not bd_ready():
        bd_degraded("list_recent_briefs")
        return []
    resolved_instrument = _resolve_instrument(instrument)
    async with get_bd_session() as db:
        rows = (
            (
                await db.execute(
                    select(MarketBriefModel)
                    .where(MarketBriefModel.instrument == resolved_instrument)
                    .order_by(
                        MarketBriefModel.generated_at.desc(), MarketBriefModel.id.desc()
                    )
                    .limit(limit)
                )
            )
            .scalars()
            .all()
        )
        return [_row_to_dict(r) for r in rows]


async def get_brief_by_id(brief_id: int, instrument: str | None = None) -> dict | None:
    """Return a single brief row dict by id (scoped to the active product), or None."""
    if not bd_ready():
        bd_degraded("get_brief_by_id")
        return None
    resolved_instrument = _resolve_instrument(instrument)
    async with get_bd_session() as db:
        row = await db.get(MarketBriefModel, brief_id)
        if row is None or row.instrument != resolved_instrument:
            return None
        return _row_to_dict(row)


# ── Helpers ──────────────────────────────────────────────────────────────────


def _row_to_dict(row: MarketBriefModel) -> dict:
    return {
        "id": row.id,
        "instrument": row.instrument,
        "content": row.content,
        "session": row.session,
        "generated_at": row.generated_at,
        "is_weekly": row.is_weekly,
        "brief_type": row.brief_type or (BRIEF_TYPE_WEEKLY if row.is_weekly else BRIEF_TYPE_MARKET),
    }
