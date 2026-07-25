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

from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert as _pg_insert
from sqlalchemy.dialects.sqlite import insert as _sqlite_insert
from sqlalchemy.exc import IntegrityError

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


def headline_natural_key(item: dict) -> str | None:
    """Dedup anchor for a scraped Forex-Factory headline.

    The story URL is the identity FF itself uses, and ``fetch_breaking_news``
    already drops any candidate without one. Namespaced by kind because
    ``natural_key`` is UNIQUE across the whole table, not per kind.
    """
    url = str(item.get("url") or "").strip()
    if not url:
        return None
    return f"{KIND_HEADLINE}|{url}"


# Columns a later revision may move. Deliberately excluded:
#
# * ``kind`` / ``natural_key`` / ``country`` / ``title`` — identity. An FF event
#   whose name or country changed is a DIFFERENT event and gets its own row;
#   the only identity move that is real is a time revision, and that goes
#   through ``supersedes_natural_key``. (A revised headline title still reaches
#   readers: ``payload`` carries it, and both read paths prefer ``payload``.)
# * ``source`` / ``first_seen_by`` — provenance. ``first_seen_by`` is the audit
#   trail of which instance won the insert; a later writer must not rewrite it.
#
# ``event_time`` IS mutable: ``supersedes_natural_key`` re-keys a row onto a new
# time, so the column has to follow the key.
_MUTABLE_FIELDS = ("event_time", "impact", "forecast", "previous", "actual", "fetched_at")


async def _rekey_row(db, *, old_key: str, new_key: str) -> None:
    """Move an existing row onto ``new_key`` (S05 gap 3: Tentative → concrete).

    Guarded on ``new_key`` being free. If BOTH keys already exist they are two
    genuine events — Forex Factory really does list the same speaker twice in
    one day — and folding one onto the other would silently delete a row.

    The guard is a bare SELECT, so it cannot see a concurrent insert landing on
    ``new_key`` between it and the UPDATE — and with every product process
    writing this table that race is live. Hence the SAVEPOINT: the unique
    violation then costs only the re-key, and the caller's insert/revision still
    runs. Unwrapped it costs the whole upsert, because the ``IntegrityError``
    invalidates the session and ``upsert_news_item``'s broad handler discards
    everything it was carrying — the scraped ``actual`` included, which
    ``_fetch_ff_xml`` does not re-derive.
    """
    taken = await db.scalar(
        select(NewsItemModel.id).where(NewsItemModel.natural_key == new_key)
    )
    if taken is not None:
        return
    try:
        async with db.begin_nested():
            await db.execute(
                update(NewsItemModel)
                .where(NewsItemModel.natural_key == old_key)
                .values(natural_key=new_key)
            )
    except IntegrityError:
        logger.debug(
            "news_items re-key lost a race: %s -> %s (row kept under the old key)",
            old_key,
            new_key,
        )


async def _apply_revision(db, natural_key: str, values: dict) -> None:
    """Fold a later fetch into the row that already exists (S05 gap 2).

    COALESCE, never assignment, and the distinction is load-bearing:
    ``daily_refresh`` re-persists the weekly XML with ``actual=None`` on every
    event, so a blind assignment would erase every actual the actual-checks had
    recorded — daily. The same rule applies INSIDE ``payload``: ``_row_to_event``
    PREFERS a non-empty payload over the columns, so a wholesale payload
    replacement puts the stale value back on the read path even when the column
    is right (that branch is exactly how the phase-1 payload bug hid).
    """
    row = (
        await db.execute(
            select(NewsItemModel).where(NewsItemModel.natural_key == natural_key)
        )
    ).scalar_one_or_none()
    if row is None:
        return

    revised = {f: values[f] for f in _MUTABLE_FIELDS if values.get(f) is not None}
    new_payload = values.get("payload")
    if isinstance(new_payload, dict):
        merged = dict(row.payload) if isinstance(row.payload, dict) else {}
        merged.update({k: v for k, v in new_payload.items() if v is not None})
        revised["payload"] = merged
    # No emptiness guard: ``fetched_at`` is in ``_MUTABLE_FIELDS`` and
    # ``upsert_news_item`` always supplies it, so ``revised`` is never empty and
    # a guard here would be an unreachable branch. Refreshing ``fetched_at`` on
    # every losing write is also the point — it is the only evidence that a row
    # is still being seen in the feed.
    await db.execute(
        update(NewsItemModel)
        .where(NewsItemModel.natural_key == natural_key)
        .values(**revised)
    )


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
    update_on_conflict: bool = False,
    supersedes_natural_key: str | None = None,
) -> bool:
    """Upsert one news item; return ``True`` iff THIS call inserted the row.

    ``ON CONFLICT (natural_key) DO NOTHING``: a second instance upserting the same
    ``natural_key`` gets ``False`` (insert-wins). Best-effort — a store outage
    returns ``False`` (nothing inserted) and never raises into a fetch loop.

    ``update_on_conflict`` folds a later revision into the row that already
    exists (see :func:`_apply_revision`). It is a SECOND statement on the losing
    path, never ``DO UPDATE``, and that shape is the point: ``DO UPDATE`` reports
    rowcount 1 for an update too, so it would make every instance believe it won
    the insert and hand insert-wins arbitration to all of them at once. Splitting
    the statements keeps the return value meaning exactly "did THIS call INSERT"
    under any number of writers.

    ``supersedes_natural_key`` moves an existing row onto ``natural_key`` before
    the insert is attempted, for the one identity change that is real: Forex
    Factory publishing a concrete time for an event it had listed ``Tentative``.
    A re-keyed row then loses the insert and takes the revision path, so it
    correctly returns ``False`` — nothing was inserted, the row was already ours.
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
            if supersedes_natural_key:
                await _rekey_row(
                    db, old_key=supersedes_natural_key, new_key=natural_key
                )
            dialect = db.get_bind().dialect.name
            insert_ctor = _sqlite_insert if dialect == "sqlite" else _pg_insert
            stmt = (
                insert_ctor(NewsItemModel)
                .values(**values)
                .on_conflict_do_nothing(index_elements=["natural_key"])
            )
            result = await db.execute(stmt)
            if (result.rowcount or 0) == 1:
                return True
            if update_on_conflict:
                await _apply_revision(db, natural_key, values)
            return False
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
