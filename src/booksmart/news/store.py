"""DB-backed news/econ store (WP5 — operator news ownership, 2026-07-07).

Two surfaces over ``booksmart_data.news_items``:

* :func:`upsert_news_item` — the WRITE path every fetching instance uses. Inserts
  ``ON CONFLICT (natural_key) DO NOTHING`` and returns whether THIS call created
  the row, so the caller can drive insert-wins broadcast arbitration (a
  ``broadcast`` instance posts only items its own insert created — plan decision
  14). Fetching instances keep their in-memory calendar path untouched (zero
  GC-parity risk); the store is additive.

* :class:`NewsStoreReader` — the READ path for ``news: "off"`` instances (NQ),
  exposing the same consumer interface the in-process ``EconomicCalendar`` gives
  brief generation (``ContextEngine`` calls ``get_upcoming`` + ``get_holiday_today``).
  Econ events / headlines are read live from the shared store; holidays are
  deterministic and computed locally (no fetch), so an ``off`` instance needs no
  network.

The upsert is dialect-aware so the sqlite test backend (``bd_session``) exercises
the same insert-wins semantics as prod Postgres.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Awaitable, Callable

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as _pg_insert
from sqlalchemy.dialects.sqlite import insert as _sqlite_insert

from ..core.booksmart_data import bd_degraded, bd_ready, get_bd_session
from ..core.booksmart_data_models import NewsItemModel

logger = logging.getLogger(__name__)

# ``kind`` values (mirrors the migration comment / plan §102).
#
# NOTE: ``impact`` carries a DIFFERENT vocabulary per kind — Forex-Factory's
# numeric level ("3") for ``econ_event``, the calendar's "high"/"medium"/"low"
# label for ``headline``. Nothing filters on the column today; anything that
# starts to must normalise per kind rather than assume one scale.
KIND_ECON_EVENT = "econ_event"
KIND_HOLIDAY = "holiday"
KIND_HEADLINE = "headline"


def econ_event_natural_key(ev: dict) -> str | None:
    """Dedup anchor for a Forex-Factory econ event, mirroring
    :meth:`EconomicCalendar._event_key` (``date|time|COUNTRY|name``).

    Returns ``None`` when the event lacks the identifying fields — such an event
    cannot be deduped, so the caller must skip it.
    """
    date_str = ev.get("event_date")
    name = ev.get("event_name")
    country = ev.get("country")
    time_str = ev.get("event_time", "") or ""
    if not date_str or not name or not country:
        return None
    return f"{date_str}|{time_str}|{str(country).upper()}|{str(name).lower()}"


async def upsert_news_item(
    *,
    kind: str,
    natural_key: str,
    title: str,
    source: str,
    event_time: datetime | None = None,
    impact: str | None = None,
    country: str | None = None,
    forecast: str | None = None,
    previous: str | None = None,
    actual: str | None = None,
    first_seen_by: str | None = None,
    payload: dict | None = None,
    fetched_at: datetime | None = None,
) -> bool:
    """Upsert one news item; return ``True`` iff THIS call inserted the row.

    ``ON CONFLICT (natural_key) DO NOTHING``: a second instance upserting the same
    ``natural_key`` gets ``False`` (insert-wins). Best-effort — a store outage
    returns ``False`` (nothing inserted) and never raises into a fetch loop.
    """
    if not bd_ready():
        bd_degraded("upsert_news_item")
        return False
    values = {
        "kind": kind,
        "natural_key": natural_key,
        "title": title,
        "source": source,
        "event_time": event_time,
        "impact": impact,
        "country": country,
        "forecast": forecast,
        "previous": previous,
        "actual": actual,
        "first_seen_by": first_seen_by,
        "payload": payload,
        "fetched_at": fetched_at or datetime.now(timezone.utc),
    }
    try:
        async with get_bd_session() as db:
            dialect = db.get_bind().dialect.name
            insert_ctor = _sqlite_insert if dialect == "sqlite" else _pg_insert
            stmt = (
                insert_ctor(NewsItemModel)
                .values(**values)
                .on_conflict_do_nothing(index_elements=["natural_key"])
            )
            result = await db.execute(stmt)
            return (result.rowcount or 0) == 1
    except Exception:  # pragma: no cover — defensive, must never raise
        logger.warning("upsert_news_item failed natural_key=%s", natural_key, exc_info=True)
        return False


def _row_to_event(row: NewsItemModel, *, now: datetime) -> dict:
    """Reconstruct a calendar-shaped event dict from a stored econ-event row.

    Prefers the stored ``payload`` (the original event dict, so the shape is
    byte-identical to :meth:`EconomicCalendar.get_upcoming`) and always recomputes
    ``minutes_until`` against ``now``.
    """
    if isinstance(row.payload, dict) and row.payload:
        event = dict(row.payload)
    else:
        event = {
            "event_name": row.title,
            "country": row.country,
            "impact": row.impact,
            "forecast": row.forecast,
            "previous": row.previous,
            "actual": row.actual,
        }
        if row.event_time is not None:
            event["event_date"] = row.event_time.date().isoformat()
            event["event_time"] = row.event_time.strftime("%H:%M")
    if row.event_time is not None:
        et = row.event_time
        if et.tzinfo is None:
            et = et.replace(tzinfo=timezone.utc)
        event["minutes_until"] = int((et - now).total_seconds() / 60)
    return event


class NewsStoreReader:
    """Store-backed drop-in for the :class:`EconomicCalendar` consumer interface.

    Used by ``news: "off"`` instances: econ events / headlines are read from the
    shared ``news_items`` store (populated by the ``broadcast``/``fetch``
    instances), holidays are computed locally (deterministic, no network).
    ``off`` instances never fetch and never post news, so the fetch/broadcast
    methods are inert.
    """

    def __init__(self, *, holiday_source: object | None = None) -> None:
        if holiday_source is None:
            # Local, deterministic holiday computation — no network on construct.
            from .calendar import EconomicCalendar

            holiday_source = EconomicCalendar()
        self._holidays = holiday_source
        self._breaking_news: list[dict] = []
        self._on_actual_available: Callable[[dict], Awaitable[None]] | None = None

    # ── Econ events (live store reads) ───────────────────────────────────────

    async def get_upcoming(self, hours: int = 4) -> list[dict]:
        """Econ events within the next ``hours`` hours, calendar-shaped."""
        now = datetime.now(timezone.utc)
        cutoff = now + _hours(hours)
        if not bd_ready():
            bd_degraded("NewsStoreReader.get_upcoming")
            return []
        async with get_bd_session() as db:
            rows = (
                (
                    await db.execute(
                        select(NewsItemModel)
                        .where(
                            NewsItemModel.kind == KIND_ECON_EVENT,
                            NewsItemModel.event_time.isnot(None),
                            NewsItemModel.event_time >= now,
                            NewsItemModel.event_time <= cutoff,
                        )
                        .order_by(NewsItemModel.event_time.asc())
                    )
                )
                .scalars()
                .all()
            )
        return [_row_to_event(r, now=now) for r in rows]

    async def get_today(self) -> list[dict]:
        """All econ events whose UTC date is today, calendar-shaped."""
        now = datetime.now(timezone.utc)
        start = datetime(now.year, now.month, now.day, tzinfo=timezone.utc)
        end = datetime(now.year, now.month, now.day, 23, 59, 59, tzinfo=timezone.utc)
        if not bd_ready():
            bd_degraded("NewsStoreReader.get_today")
            return []
        async with get_bd_session() as db:
            rows = (
                (
                    await db.execute(
                        select(NewsItemModel)
                        .where(
                            NewsItemModel.kind == KIND_ECON_EVENT,
                            NewsItemModel.event_time.isnot(None),
                            NewsItemModel.event_time >= start,
                            NewsItemModel.event_time <= end,
                        )
                        .order_by(NewsItemModel.event_time.asc())
                    )
                )
                .scalars()
                .all()
            )
        return [_row_to_event(r, now=now) for r in rows]

    # ── Headlines (cached store reads, mirroring the calendar's async model) ──

    async def fetch_breaking_news(self) -> None:
        """Load recent headlines from the store into the sync-read cache.

        Mirrors :meth:`EconomicCalendar.fetch_breaking_news` (async load → sync
        :meth:`get_breaking_news`), but the source is the shared store, not a
        Forex-Factory scrape — an ``off`` instance never scrapes.
        """
        if not bd_ready():
            bd_degraded("NewsStoreReader.fetch_breaking_news")
            return
        async with get_bd_session() as db:
            rows = (
                (
                    await db.execute(
                        select(NewsItemModel)
                        .where(NewsItemModel.kind == KIND_HEADLINE)
                        .order_by(NewsItemModel.fetched_at.desc())
                        .limit(12)
                    )
                )
                .scalars()
                .all()
            )
        self._breaking_news = [
            dict(r.payload) if isinstance(r.payload, dict) and r.payload
            else {"title": r.title, "url": None, "category": "breaking", "impact": r.impact}
            for r in rows
        ]

    def get_breaking_news(self) -> list[dict]:
        """Return the cached headlines (empty until :meth:`fetch_breaking_news`)."""
        return list(self._breaking_news)

    # ── Holidays (deterministic, delegated to the local calendar) ────────────

    def get_holiday_today(self) -> dict | None:
        return self._holidays.get_holiday_today()

    def get_holidays_in_range(self, start, end) -> list[dict]:
        return self._holidays.get_holidays_in_range(start, end)

    def is_trading_restricted(self) -> tuple[bool, str | None]:
        return self._holidays.is_trading_restricted()

    # ── Inert fetch/post surface (off instances neither fetch nor post) ──────

    async def daily_refresh(self) -> None:
        """No-op — an ``off`` instance does not fetch; reads are live from the store."""
        return None

    def get_unposted_actual_events(self) -> list[dict]:
        """Empty — an ``off`` instance never posts news actuals."""
        return []

    def set_actual_available_callback(
        self, callback: Callable[[dict], Awaitable[None]] | None
    ) -> None:
        self._on_actual_available = callback


def _hours(hours: int):
    from datetime import timedelta

    return timedelta(hours=hours)
