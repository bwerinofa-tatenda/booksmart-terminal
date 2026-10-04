"""Economic calendar — Forex Factory XML feed + page scraping."""

from __future__ import annotations

import asyncio
import json
import logging
import random
import re
import xml.etree.ElementTree as ET
from collections import deque
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Awaitable, Callable
from zoneinfo import ZoneInfo

import httpx

logger = logging.getLogger(__name__)


class EconomicCalendar:
    """Fetches and manages the economic calendar.

    Sources:
    - Forex Factory XML feed (calendar events with forecast/previous)
    - Forex Factory event page scraping (actuals after release)
    - Forex Factory news page scraping (breaking news)

    Filters: impact=High (3 stars), countries: see :attr:`COUNTRIES`
    """

    # The four majors whose central-bank decisions move gold and the index
    # futures. Scope, the CNY/CAD/AUD/NZD/CHF exclusions, and the ruling that
    # non-USD events carry the SAME weight: S41, docs/bug-register-2026-07-24.md.
    COUNTRIES = {"USD", "EUR", "GBP", "JPY"}
    # Medium releases stored for the chart only. They never enter ``_events``, so
    # the CAUTION line, the briefs, Telegram and the actual checks stay High (S41).
    CHART_MEDIUM_COUNTRIES = {"USD"}
    FF_XML_URL = "https://nfs.faireconomy.media/ff_calendar_thisweek.xml"
    FF_NEWS_URL = "https://www.forexfactory.com/news"
    _ET = ZoneInfo("America/New_York")
    _IMPACT_MAP = {"High": 3, "Medium": 2, "Low": 1, "Holiday": 0}
    # Cloudflare refuses www.forexfactory.com below Chrome/134; the version is a
    # rotting FLOOR, so a returning 403 means bump this first. Measured: D477.
    _USER_AGENT = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36"
    )
    # As FF prints it in the event page's history table: "Aug 5, 2026".
    _FF_HISTORY_DATE = "%b %d, %Y"
    _NEWS_SECTION_PRIORITY = {"breaking": 0, "latest": 1}
    _NEWS_MAX_CANDIDATES = 24
    _NEWS_MAX_ITEMS = 12
    _NEWS_EXCLUDED_SECTIONS = (
        "entertainment",
        "educational",
        "technical analysis",
        "forex industry",
        "latest liked",
    )
    _NEWS_US_TERMS = (
        "us",
        "u.s.",
        "united states",
        "usd",
        "fed",
        "fomc",
        "treasury",
        "powell",
        "white house",
    )
    _NEWS_JAPAN_TERMS = (
        "japan",
        "japanese",
        "jpy",
        "boj",
        "ueda",
        "tokyo",
    )
    _NEWS_CHINA_TERMS = (
        "china",
        "chinese",
        "pboc",
        "cny",
        "cnh",
        "politburo",
        "yuan",
        "beijing",
    )
    _NEWS_GEOPOLITICAL_TERMS = (
        "geopolitical",
        "war",
        "conflict",
        "sanction",
        "sanctions",
        "tariff",
        "tariffs",
        "military",
        "missile",
        "middle east",
        "hormuz",
        "strait of hormuz",
        "ceasefire",
        "attack",
        "iran",
        "israel",
        "russia",
        "ukraine",
    )
    _NEWS_OIL_TERMS = (
        "oil",
        "crude",
        "brent",
        "wti",
        "opec",
        "opec+",
        "refinery",
        "supply disruption",
        "energy supply",
        "production cut",
        "shipping lane",
        "tankers",
    )
    _NEWS_MARKET_MOVING_TERMS = (
        "rate",
        "rates",
        "policy",
        "inflation",
        "cpi",
        "pce",
        "gdp",
        "jobs",
        "payroll",
        "yield",
        "central bank",
        "intervention",
        "guidance",
        "outlook",
        "decision",
        "volatility",
        "shock",
        "recession",
        "stimulus",
        "monetary",
        "fiscal",
        "sanctions",
        "tariffs",
        "opec",
        "crude",
        "oil",
        "hormuz",
        "war",
    )

    CME_HOLIDAYS = [
        {"name": "New Year's Day", "type": "CLOSED", "month": 1, "day": 1},
        {"name": "MLK Day", "type": "LOW_LIQUIDITY", "month": 1, "weekday": 0, "n": 3},
        {"name": "Presidents Day", "type": "LOW_LIQUIDITY", "month": 2, "weekday": 0, "n": 3},
        {"name": "Memorial Day", "type": "CLOSED", "month": 5, "weekday": 0, "n": -1},
        {"name": "Independence Day", "type": "CLOSED", "month": 7, "day": 4},
        {"name": "Labor Day", "type": "CLOSED", "month": 9, "weekday": 0, "n": 1},
        {"name": "Thanksgiving", "type": "CLOSED", "month": 11, "weekday": 3, "n": 4},
        {
            "name": "Day After Thanksgiving",
            "type": "EARLY_CLOSE",
            "close_time": "13:00",
            "month": 11,
            "weekday": 4,
            "n": 4,
        },
        {
            "name": "Christmas Eve",
            "type": "EARLY_CLOSE",
            "close_time": "13:00",
            "month": 12,
            "day": 24,
        },
        {"name": "Christmas Day", "type": "CLOSED", "month": 12, "day": 25},
        {
            "name": "New Year's Eve",
            "type": "EARLY_CLOSE",
            "close_time": "13:00",
            "month": 12,
            "day": 31,
        },
    ]

    _STATE_VERSION = 1
    # Marks a state file whose posted keys carry UTC times (D575).
    _STATE_KEY_TIMES = "utc"

    def __init__(
        self,
        state_file: str | None = None,
        product: str | None = None,
        *,
        news_broadcast: bool = True,
    ) -> None:
        # Does THIS instance broadcast news (profile ``features.news ==
        # "broadcast"``)? Injected: ``main`` already computes it. True by default
        # so tests and the holiday-only ``news.store`` instance stay unconditional.
        self._news_broadcast = news_broadcast
        self._product = product
        self._events: deque[dict] = deque(maxlen=200)
        self._holidays: list[dict] = []
        self._breaking_news: list[dict] = []
        self._pending_checks: dict[tuple[str, str, str, str], datetime | None] = {}
        self._last_scrape_failure: str | None = None
        self._check_tasks: set[asyncio.Task] = set()
        self._state_file = Path(state_file) if state_file else None
        self._weekly_posted_weeks: set[str] = set()
        self._actual_posted_keys: set[str] = set()
        self._on_actual_available: Callable[[dict], Awaitable[None]] | None = None
        self._load_state()
        self._init_holidays()

    @staticmethod
    def _week_key(moment: datetime | date | None = None) -> str:
        if moment is None:
            moment = datetime.now(timezone.utc)
        if isinstance(moment, datetime):
            iso = moment.date().isocalendar()
        else:
            iso = moment.isocalendar()
        return f"{iso.year}-W{iso.week:02d}"

    def current_week_key(self) -> str:
        return self._week_key()

    def has_weekly_posted(self, week_key: str | None = None) -> bool:
        key = week_key or self.current_week_key()
        return key in self._weekly_posted_weeks

    def mark_weekly_posted(self, week_key: str | None = None) -> None:
        key = week_key or self.current_week_key()
        if key in self._weekly_posted_weeks:
            return
        self._weekly_posted_weeks.add(key)
        # Keep the latest ~26 weeks to bound state-file growth.
        self._weekly_posted_weeks = set(sorted(self._weekly_posted_weeks)[-26:])
        self._save_state()

    def set_actual_available_callback(
        self,
        callback: Callable[[dict], Awaitable[None]] | None,
    ) -> None:
        self._on_actual_available = callback

    @staticmethod
    def _serialise_event_key(event_key: tuple[str, str, str, str] | None) -> str | None:
        if event_key is None:
            return None
        return "|".join(event_key)

    def is_actual_posted(self, ev: dict) -> bool:
        return self._serialise_event_key(self._event_key(ev)) in self._actual_posted_keys

    def mark_actual_posted(self, ev: dict) -> bool:
        key = self._serialise_event_key(self._event_key(ev))
        if not key or key in self._actual_posted_keys:
            return False
        self._actual_posted_keys.add(key)
        # A rolled-back image looks the release up under its late time (D625).
        self._actual_posted_keys.add(self._late_time_key(key))
        # Keep latest entries bounded.
        self._actual_posted_keys = set(sorted(self._actual_posted_keys)[-5000:])
        self._save_state()
        return True

    def get_unposted_actual_events(self) -> list[dict]:
        result: list[dict] = []
        for ev in self._events:
            if not ev.get("actual"):
                continue
            if self.is_actual_posted(ev):
                continue
            result.append(dict(ev))
        return result

    @classmethod
    def _true_time_key(cls, late_key: str) -> str:
        """A posted key written under the old parse, as the UTC parse builds it."""
        parts = late_key.split("|", 2)
        if len(parts) != 3:
            return late_key
        try:
            late = datetime.fromisoformat(f"{parts[0]}T{parts[1]}").replace(tzinfo=timezone.utc)
        except ValueError:
            return late_key
        true = late.astimezone(cls._ET)
        return f"{true.date().isoformat()}|{true.strftime('%H:%M')}|{parts[2]}"

    @classmethod
    def _late_time_key(cls, true_key: str) -> str:
        """A posted key written under the UTC parse, as the old parse builds it."""
        parts = true_key.split("|", 2)
        if len(parts) != 3:
            return true_key
        try:
            true = datetime.fromisoformat(f"{parts[0]}T{parts[1]}").replace(tzinfo=cls._ET)
        except ValueError:
            return true_key
        late = true.astimezone(timezone.utc)
        return f"{late.date().isoformat()}|{late.strftime('%H:%M')}|{parts[2]}"

    def _load_state(self) -> None:
        if self._state_file is None:
            return
        try:
            if not self._state_file.exists():
                return
            data = json.loads(self._state_file.read_text(encoding="utf-8"))
            if int(data.get("version", 0) or 0) != self._STATE_VERSION:
                logger.info(
                    "Calendar state version changed; ignoring previous state file (%s)",
                    self._state_file,
                )
                return

            posted_weeks = data.get("weekly_posted_weeks")
            if isinstance(posted_weeks, list):
                self._weekly_posted_weeks = {
                    str(item) for item in posted_weeks if str(item).strip()
                }

            posted_actuals = data.get("actual_posted_keys")
            if isinstance(posted_actuals, list):
                self._actual_posted_keys = {
                    str(item) for item in posted_actuals if str(item).strip()
                }
                # A file from before the time fix holds late keys. Their true-time
                # twins join them, and the late keys stay for a rolled-back image.
                if data.get("key_times") != self._STATE_KEY_TIMES:
                    self._actual_posted_keys |= {
                        self._true_time_key(key) for key in self._actual_posted_keys
                    }
        except Exception:
            logger.exception("Failed to load calendar state file: %s", self._state_file)

    def _save_state(self) -> None:
        if self._state_file is None:
            return
        try:
            self._state_file.parent.mkdir(parents=True, exist_ok=True)
            payload = {
                "version": self._STATE_VERSION,
                "weekly_posted_weeks": sorted(self._weekly_posted_weeks),
                "actual_posted_keys": sorted(self._actual_posted_keys),
                "updated_at": datetime.now(timezone.utc).isoformat(),
                "key_times": self._STATE_KEY_TIMES,
            }
            tmp_path = self._state_file.with_suffix(f"{self._state_file.suffix}.tmp")
            tmp_path.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
            tmp_path.replace(self._state_file)
        except Exception:
            logger.exception("Failed to persist calendar state file: %s", self._state_file)

    async def daily_refresh(self) -> None:
        """Full calendar refresh — called daily at 00:00 UTC."""
        try:
            events = await self._fetch_ff_xml()

            self._events.clear()
            self._pending_checks.clear()
            chart_only: list[dict] = []
            for ev in events:
                if ev.get("impact", 0) >= 3 and ev.get("country", "") in self.COUNTRIES:
                    self._events.append(ev)
                elif (
                    ev.get("impact", 0) == 2
                    and ev.get("country", "") in self.CHART_MEDIUM_COUNTRIES
                ):
                    chart_only.append(ev)

            logger.info("Calendar refreshed: %d high-impact events", len(self._events))

            # Scheduling first, and over a SNAPSHOT: the persist awaits per event,
            # so a concurrent refresh clearing the deque mid-iteration would raise
            # "deque mutated during iteration" and log a failure for a good fetch.
            self._schedule_upcoming_checks()
            await self._persist_events([*self._events, *chart_only])
        except Exception:
            logger.exception("Calendar refresh failed")

    @classmethod
    def _tentative_twin_key(cls, ev: dict) -> str | None:
        """The natural key this event carried while FF still listed it Tentative.

        ``_ff_to_utc`` collapses ``Tentative``, ``All Day`` and unparseable
        times onto midnight UTC of the feed's date, so the same event before
        and after FF publishes a real time differs in the ``event_time`` half of
        its identity and used to land as two rows. Reconstructing the placeholder
        key lets the persist move the row instead: same date, time ``00:00``.

        Returns ``None`` for an event already AT the sentinel time. NOT
        sufficient on its own either: the sentinel also holds ``All Day``, blank
        and unparseable times, so this key can name a SIBLING rather than an
        earlier form of ``ev``. The caller must check it against what FF
        currently lists. See :meth:`_persist_events`.
        """
        from .store import econ_event_natural_key

        if cls._parse_event_time(ev) is None:
            return None
        twin = dict(ev)
        twin["event_time"] = "00:00"
        key = econ_event_natural_key(twin)
        return None if key == econ_event_natural_key(ev) else key

    async def _persist_events(self, events) -> int:
        """Write fetched events to the shared ``news_items`` store (S05).

        Best-effort by construction: ``upsert_news_item`` never raises, and this
        is wrapped anyway, because persisting the calendar must never be able to
        break the calendar. Returns "did THIS call insert", the store's
        insert-wins arbitration, so with more than one instance fetching exactly
        one wins each row.

        D25 rules single-owner fetch and shared read, but Phase 2 has not landed
        and every instance still writes, so nothing here may assume one writer.
        The remaining gap, the ownership ruling and why the merge coalesces:
        S05, docs/bug-register-2026-07-24.md.
        """
        from .store import KIND_ECON_EVENT, econ_event_natural_key, upsert_news_item

        events = list(events)
        # Sibling guard (S05): a twin key can name a SEPARATE FF entry at the
        # shared sentinel, not this event's earlier self, so re-keying would steal
        # its row. ``self._events`` is in, so a single-event persist sees the batch.
        known_keys = {
            key
            for source in (events, self._events)
            for key in (econ_event_natural_key(ev) for ev in source)
            if key is not None
        }

        inserted = 0
        for ev in events:
            key = econ_event_natural_key(ev)
            if key is None:
                continue
            twin = self._tentative_twin_key(ev)
            try:
                won = await upsert_news_item(
                    kind=KIND_ECON_EVENT,
                    natural_key=key,
                    title=str(ev.get("event_name") or ""),
                    source="forexfactory_xml",
                    event_time=self._parse_event_time(ev),
                    impact=str(ev.get("impact")) if ev.get("impact") is not None else None,
                    country=ev.get("country"),
                    forecast=ev.get("forecast"),
                    previous=ev.get("previous"),
                    actual=ev.get("actual"),
                    first_seen_by=self._product,
                    # The FULL dict, not a fragment: _row_to_event PREFERS a
                    # non-empty payload over the columns, so a partial one wins
                    # and every read-back loses name, country, impact and times.
                    payload=dict(ev),
                    # A later fetch knows more: the XML revises forecast and
                    # previous, and _check_single_actual arrives with the actual.
                    # Without this the row froze at what the first refresh saw.
                    update_on_conflict=True,
                    supersedes_natural_key=twin if twin not in known_keys else None,
                )
            except Exception:  # pragma: no cover - defensive; upsert never raises
                logger.warning("news_items persist failed for %s", key, exc_info=True)
                continue
            inserted += bool(won)
        logger.debug("news_items: %d/%d rows inserted by this instance", inserted, len(events))
        return inserted

    async def _persist_headlines(self, headlines) -> int:
        """Write scraped headlines to the shared ``news_items`` store (S05).

        ``KIND_HEADLINE`` had no writer ANYWHERE, so
        ``NewsStoreReader.fetch_breaking_news`` was querying a partition of the
        table that nothing could ever have filled — guaranteed empty, silently.

        Per-item isolated like :meth:`_persist_events`, and called outside the
        scrape's own error handler — see the call site for why that matters.
        """
        from .store import KIND_HEADLINE, headline_natural_key, upsert_news_item

        inserted = 0
        for item in headlines:
            key = headline_natural_key(item)
            if key is None:
                continue
            try:
                won = await upsert_news_item(
                    kind=KIND_HEADLINE,
                    natural_key=key,
                    title=str(item.get("title") or ""),
                    source="forexfactory_news",
                    event_time=self._parse_iso(item.get("date")),
                    # "high"/"medium"/"low" here, NOT the econ feed's numeric
                    # level — the column carries a different vocabulary per kind
                    # and the store's own docstring says so.
                    impact=item.get("impact"),
                    first_seen_by=self._product,
                    payload=dict(item),
                    update_on_conflict=True,
                )
            except Exception:  # pragma: no cover - defensive; upsert never raises
                logger.warning("news_items headline persist failed for %s", key, exc_info=True)
                continue
            inserted += bool(won)
        logger.debug(
            "news_items: %d/%d headlines inserted by this instance", inserted, len(headlines)
        )
        return inserted

    @staticmethod
    def _parse_iso(value) -> datetime | None:
        """Parse a stored ISO timestamp back to an aware UTC datetime, or None."""
        try:
            parsed = datetime.fromisoformat(str(value))
        except (TypeError, ValueError):
            return None
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed.astimezone(timezone.utc)

    async def check_actuals(self) -> None:
        """DEPRECATED: Use targeted per-event checks instead.

        Kept for backward compatibility. Now triggers scheduling of any
        past-due events that haven't been checked yet.
        """
        if not self._events:
            return
        self._schedule_upcoming_checks()

    def _schedule_upcoming_checks(self) -> None:
        """Schedule actual checks for all upcoming events.

        BROADCASTER ONLY (S27, D46). Nothing outside the broadcaster consumes
        the result: ``actual`` is published by ``_on_actual_available``, which
        ``main`` installs only under its ``news_broadcast_enabled`` gate, and
        ``sweep_actuals_for_day`` is scheduled on that path alone.

        No AI context is lost on a ``fetch`` instance either. The only consumer
        is ``ContextEngine`` and ``get_upcoming(hours=4)``, which admits an event
        only while ``now <= event_time``, and an ``actual`` is never attached
        before ``event_time + 10s``, so a released event has already left.

        Why the gate, what it left behind, and why the broadcaster's page scrape
        is now the only writer of a non-null ``actual``: D46.
        """
        if not self._news_broadcast:
            logger.debug(
                "Actual checks not scheduled: features.news is not 'broadcast' "
                "on this instance"
            )
            return

        now = datetime.now(timezone.utc)

        for ev in self._events:
            if ev.get("actual"):
                continue
            key = self._event_key(ev)
            if not key or key in self._pending_checks:
                continue

            event_dt = self._parse_event_time(ev)
            if not event_dt:
                continue

            delay_seconds = (event_dt - now).total_seconds() + 10
            if delay_seconds < 0:
                delay_seconds = 0

            # None until the first attempt, so the 20-minute budget starts there
            # and not at scheduling.
            self._pending_checks[key] = None
            self._schedule_check_task(key, delay_seconds, attempt=1)
            logger.debug(
                "Scheduled actual check for %s (%s) in %.0f seconds",
                ev.get("event_name"),
                ev.get("country"),
                delay_seconds,
            )

    def _schedule_check_task(
        self, event_key: tuple[str, str, str, str], delay_seconds: float, attempt: int
    ) -> None:
        """Create an async task to check for actual after delay."""
        # Decorrelating jitter (S27): a 12:30 UTC print is routinely three or
        # four separate FF entries, which would otherwise scrape the same host
        # on one clock tick. Random, not per-product: one process, no identity.
        jitter = random.uniform(0, 20)

        async def _delayed_check() -> None:
            await asyncio.sleep(delay_seconds + jitter)
            # Every refresh leaves a first-attempt task per event; only the
            # first to wake starts the polling chain.
            if attempt == 1 and self._pending_checks.get(event_key) is not None:
                return
            await self._check_single_actual(event_key, attempt)

        task = asyncio.create_task(_delayed_check())
        self._check_tasks.add(task)
        task.add_done_callback(self._check_tasks.discard)

    async def _check_single_actual(
        self, event_key: tuple[str, str, str, str], attempt: int
    ) -> None:
        """Check for actual value of a single event.

        The individual FF **event page** is the only source of an ``actual``.
        The ``_fetch_ff_xml`` re-fetch that used to run ahead of the scrape was
        unconditionally dead and is removed; do not re-add it without a parser
        change in that method first. Why, and what it cost: D46.

        Retry logic:
        - If actual found: update event, remove from pending, done
        - If elapsed > 20 min since first attempt: give up
        - If attempt == 1: retry in 60 seconds
        - If attempt >= 2: retry in 5 minutes
        """
        if event_key not in self._pending_checks:
            return

        first_attempt_time = self._pending_checks[event_key]
        if first_attempt_time is None:
            first_attempt_time = datetime.now(timezone.utc)
            self._pending_checks[event_key] = first_attempt_time
        elapsed = (datetime.now(timezone.utc) - first_attempt_time).total_seconds()

        actual = None
        latest = None

        event_url = None
        ff_date = None
        for ev in self._events:
            if self._event_key(ev) == event_key:
                event_url = ev.get("url")
                event_dt = self._parse_event_time(ev)
                # FF dates the history row by the feed's own date, which is the
                # stored date now that the feed is read as UTC (D575).
                if event_dt is not None:
                    ff_date = event_dt.date()
                break
        if event_url and ff_date:
            try:
                scraped = await self._scrape_event_page(event_url, ff_date)
                if scraped:
                    actual = scraped.get("actual")
                    latest = scraped
            except Exception:
                logger.debug("Event page scrape failed for %s", event_url)

        if actual:
            updated_event: dict | None = None
            for idx, ev in enumerate(self._events):
                if self._event_key(ev) == event_key:
                    updated = dict(ev)
                    updated["actual"] = actual
                    if latest and latest.get("previous"):
                        updated["previous"] = latest.get("previous")
                    if latest and latest.get("forecast"):
                        updated["forecast"] = latest.get("forecast")
                    self._events[idx] = updated
                    updated_event = dict(updated)
                    logger.info(
                        "Calendar actual recorded: %s (%s) = %s",
                        updated.get("event_name"),
                        updated.get("country"),
                        actual,
                    )
                    break

            # Before the callback, not after: the callback is a Telegram send that
            # can block indefinitely, stranding the actual in the deque. Pinned by
            # ``test_the_store_write_lands_before_the_callback_runs``.
            if updated_event is not None:
                await self._persist_events([updated_event])

            if (
                updated_event is not None
                and self._on_actual_available is not None
                and not self.is_actual_posted(updated_event)
            ):
                try:
                    await self._on_actual_available(updated_event)
                except Exception:
                    logger.exception("Calendar actual callback failed for %s", event_key)

            self._pending_checks.pop(event_key, None)
            return

        max_wait_seconds = 20 * 60
        if elapsed > max_wait_seconds:
            # Names what actually failed. It used to assert "release likely
            # postponed", which a refused fetch is no evidence for (D477).
            logger.warning(
                "Actual check timed out for %s: %s",
                event_key,
                self._last_scrape_failure or "no actual published yet",
            )
            self._pending_checks.pop(event_key, None)
            return

        if attempt == 1:
            retry_delay = 60
        else:
            retry_delay = 5 * 60

        logger.debug(
            "Actual not yet available for %s (attempt %d), retrying in %d seconds",
            event_key,
            attempt,
            retry_delay,
        )
        self._schedule_check_task(event_key, retry_delay, attempt + 1)

    async def get_upcoming(self, hours: int = 4) -> list[dict]:
        """Get events within the next N hours."""
        now = datetime.now(timezone.utc)
        cutoff = now + timedelta(hours=hours)
        result = []
        for ev in self._events:
            event_dt = self._parse_event_time(ev)
            if event_dt and now <= event_dt <= cutoff:
                ev_copy = dict(ev)
                ev_copy["minutes_until"] = int((event_dt - now).total_seconds() / 60)
                result.append(ev_copy)
        return result

    async def get_today(self) -> list[dict]:
        """Get all events for today."""
        today = datetime.now(timezone.utc).date()
        return [ev for ev in self._events if ev.get("event_date") == today.isoformat()]

    async def sweep_actuals_for_day(self, day: date | str | None = None) -> int:
        """Start a polling check for each of the day's events that is due and holds no actual.

        This is a restart-safe safety-net sweep. It complements the per-event
        scheduled checks by forcing an immediate re-check for the specified day.
        """
        if day is None:
            target_day = datetime.now(timezone.utc).date().isoformat()
        elif isinstance(day, date):
            target_day = day.isoformat()
        else:
            target_day = str(day)

        now = datetime.now(timezone.utc)
        checked = 0
        for ev in list(self._events):
            if str(ev.get("event_date") or "") != target_day:
                continue
            if ev.get("actual"):
                continue
            event_key = self._event_key(ev)
            if event_key is None:
                continue
            # An unreleased event belongs to its scheduled check, and a datetime
            # means a chain is already polling.
            event_dt = self._parse_event_time(ev)
            if event_dt is not None and event_dt > now:
                continue
            if self._pending_checks.get(event_key) is not None:
                continue
            self._pending_checks.setdefault(event_key, None)
            await self._check_single_actual(event_key, attempt=1)
            checked += 1
        return checked

    async def _fetch_ff_xml(self) -> list[dict]:
        """Fetch and parse the Forex Factory weekly XML calendar feed.

        Returns a list of normalised event dicts with keys:
        event_date, event_time, event_name, country, impact, forecast,
        previous, actual (always None from XML), url.
        The feed's date and time are UTC wall times and are stored as such.
        """
        # Bounded retry (S27). A 429 here used to cost a FULL DAY of calendar
        # data, and the delays are minutes because FF limits per-IP over a
        # WINDOW, so spacing cannot fix it. 429/5xx only: S27 has the numbers.
        for delay in (60.0, 300.0, None):
            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.get(self.FF_XML_URL)
            if resp.status_code != 429 and resp.status_code < 500:
                break
            if delay is None:
                break
            logger.warning(
                "Calendar fetch got HTTP %d — retrying in %.0fs",
                resp.status_code,
                delay,
            )
            await asyncio.sleep(delay)
        resp.raise_for_status()

        root = ET.fromstring(resp.content)
        events: list[dict] = []

        for node in root.iter("event"):
            title = (node.findtext("title") or "").strip()
            country = (node.findtext("country") or "").strip()
            date_str = (node.findtext("date") or "").strip()  # MM-DD-YYYY
            time_str = (node.findtext("time") or "").strip()  # e.g. "2:00pm"
            impact_str = (node.findtext("impact") or "").strip()
            forecast = (node.findtext("forecast") or "").strip() or None
            previous = (node.findtext("previous") or "").strip() or None
            url = (node.findtext("url") or "").strip() or None

            impact = self._IMPACT_MAP.get(impact_str, 0)

            # Parse FF date (MM-DD-YYYY) and time (h:MMam/pm), both UTC
            utc_dt = self._ff_to_utc(date_str, time_str)
            if not utc_dt:
                continue

            events.append(
                {
                    "event_date": utc_dt.date().isoformat(),
                    "event_time": utc_dt.strftime("%H:%M"),
                    "event_name": title,
                    "country": country,
                    "impact": impact,
                    "forecast": forecast,
                    "previous": previous,
                    "actual": None,
                    "url": url,
                }
            )

        return events

    @classmethod
    def _ff_to_utc(cls, date_str: str, time_str: str) -> datetime | None:
        """Convert FF date + time strings to a UTC datetime.

        FF dates are ``MM-DD-YYYY``, times are ``h:MMam`` / ``h:MMpm``, or
        special strings like ``All Day`` / ``Tentative``. Both are UTC wall
        times in the XML feed, in summer and in winter (D575).
        """
        try:
            month, day, year = date_str.split("-")
            event_date = date(int(year), int(month), int(day))
        except (ValueError, AttributeError):
            return None

        # Handle non-specific times
        time_str_lower = time_str.lower().strip()
        if not time_str or time_str_lower in ("all day", "tentative", ""):
            # Midnight UTC of the feed's date for "All Day" / "Tentative"
            return datetime.combine(event_date, time(0, 0), tzinfo=timezone.utc)

        # Parse "h:MMam" / "h:MMpm" format
        match = re.match(r"(\d{1,2}):(\d{2})(am|pm)", time_str_lower)
        if not match:
            return datetime.combine(event_date, time(0, 0), tzinfo=timezone.utc)

        hour = int(match.group(1))
        minute = int(match.group(2))
        ampm = match.group(3)

        if ampm == "am" and hour == 12:
            hour = 0
        elif ampm == "pm" and hour != 12:
            hour += 12

        return datetime.combine(event_date, time(hour, minute), tzinfo=timezone.utc)

    @classmethod
    def _history_row_for(cls, soup, ff_date) -> dict | None:
        """The event page's history row for one release, matched on its date.

        The table is newest-first and every row is dated, so row one is the
        PREVIOUS release until the print lands. Cells are read by class, never
        by position: a row with no forecast has three cells, not four (D478).

        Args:
            soup: the parsed event page.
            ff_date: the release's date as the feed gives it.

        Returns:
            A dict of the row's ``history``/``actual``/``forecast``/``previous``
            cells, or None when FF has published no row for that date.
        """
        for tr in soup.select("table.calendarhistory tr"):
            cells: dict[str, str | None] = {}
            for cell in tr.find_all(["th", "td"]):
                classes = cell.get("class") or []
                for field in ("history", "actual", "forecast", "previous"):
                    if f"calendarhistory__row--{field}" in classes:
                        cells[field] = cell.get_text(strip=True) or None
            stamp = cells.get("history")
            if not stamp:
                continue
            try:
                row_date = datetime.strptime(stamp, cls._FF_HISTORY_DATE).date()
            except ValueError:
                continue
            if row_date == ff_date:
                return cells
        return None

    async def _scrape_event_page(self, url: str, ff_date) -> dict | None:
        """Scrape one FF event page for the release dated ``ff_date``.

        Args:
            url: the event page.
            ff_date: the release's date as the feed gives it, which is what the
                history table is keyed on.

        Returns:
            A dict with 'actual', 'forecast' and 'previous', or None when the
            fetch was refused, FF has published no row for that date, or the
            row is there with its actual cell still empty.
        """
        self._last_scrape_failure = None
        try:
            from bs4 import BeautifulSoup

            headers = {"User-Agent": self._USER_AGENT}
            async with httpx.AsyncClient(timeout=20.0, follow_redirects=True) as client:
                resp = await client.get(url, headers=headers)
                if resp.status_code != 200:
                    self._last_scrape_failure = (
                        f"HTTP {resp.status_code} from {httpx.URL(url).host}"
                    )
                    logger.warning(
                        "Event page refused: %s (%s)", self._last_scrape_failure, url
                    )
                    return None

            row = self._history_row_for(BeautifulSoup(resp.text, "lxml"), ff_date)
            if row is None or not row.get("actual"):
                return None
            return {
                "actual": row.get("actual"),
                "forecast": row.get("forecast"),
                "previous": row.get("previous"),
            }
        except Exception:
            logger.debug("Event page scrape failed: %s", url)
            return None

    @staticmethod
    def _parse_event_time(ev: dict) -> datetime | None:
        try:
            date_str = ev.get("event_date", "")
            time_str = ev.get("event_time", "")
            if date_str and time_str:
                try:
                    return datetime.fromisoformat(f"{date_str}T{time_str}").replace(
                        tzinfo=timezone.utc
                    )
                except ValueError:
                    from datetime import datetime as dt

                    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"):
                        try:
                            return dt.strptime(f"{date_str} {time_str}", fmt).replace(
                                tzinfo=timezone.utc
                            )
                        except ValueError:
                            continue
            elif date_str:
                return datetime.fromisoformat(date_str).replace(tzinfo=timezone.utc)
        except (ValueError, TypeError):
            pass
        return None

    @staticmethod
    def _event_key(ev: dict) -> tuple[str, str, str, str] | None:
        date_str = ev.get("event_date")
        name = ev.get("event_name")
        country = ev.get("country")
        time_str = ev.get("event_time", "") or ""
        if not date_str or not name or not country:
            return None
        return (
            str(date_str),
            str(time_str),
            str(country).upper(),
            str(name).lower(),
        )

    @staticmethod
    def _nth_weekday_of_month(year: int, month: int, weekday: int, n: int) -> date:
        """Compute nth weekday of month. n=-1 means last occurrence."""
        import calendar

        if n == -1:
            last_day = calendar.monthrange(year, month)[1]
            d = date(year, month, last_day)
            while d.weekday() != weekday:
                d -= timedelta(days=1)
            return d

        first = date(year, month, 1)
        first_weekday = first.weekday()
        days_until = (weekday - first_weekday) % 7
        first_occurrence = first + timedelta(days=days_until)
        return first_occurrence + timedelta(weeks=n - 1)

    @staticmethod
    def _easter_date(year: int) -> date:
        """Anonymous Gregorian algorithm for Easter Sunday."""
        a = year % 19
        b = year // 100
        c = year % 100
        d = b // 4
        e = b % 4
        f = (b + 8) // 25
        g = (b - f + 1) // 3
        h = (19 * a + b - d - g + 15) % 30
        i = c // 4
        k = c % 4
        ll = (32 + 2 * e + 2 * i - h - k) % 7
        m = (a + 11 * h + 22 * ll) // 451
        month = (h + ll - 7 * m + 114) // 31
        day = ((h + ll - 7 * m + 114) % 31) + 1
        return date(year, month, day)

    @classmethod
    def _good_friday(cls, year: int) -> date:
        """Good Friday is Easter Sunday minus 2 days."""
        return cls._easter_date(year) - timedelta(days=2)

    def _compute_holidays_for_year(self, year: int) -> list[dict]:
        """Generate all CME holidays for a given year."""
        holidays = []

        for h in self.CME_HOLIDAYS:
            if "day" in h:
                d = date(year, h["month"], h["day"])
            else:
                d = self._nth_weekday_of_month(year, h["month"], h["weekday"], h["n"])

            if d.weekday() == 5:
                d -= timedelta(days=1)
            elif d.weekday() == 6:
                d += timedelta(days=1)

            holidays.append(
                {
                    "date": d.isoformat(),
                    "name": h["name"],
                    "type": h["type"],
                    "close_time": h.get("close_time"),
                    "reason": f"CME {h['type'].replace('_', ' ').title()}: {h['name']}",
                    "exchange": "CME",
                }
            )

        good_friday = self._good_friday(year)
        holidays.append(
            {
                "date": good_friday.isoformat(),
                "name": "Good Friday",
                "type": "CLOSED",
                "close_time": None,
                "reason": "CME Closed: Good Friday",
                "exchange": "CME",
            }
        )

        holidays.sort(key=lambda x: x["date"])
        return holidays

    def _init_holidays(self) -> None:
        """Populate _holidays list for current and next year."""
        current_year = date.today().year
        self._holidays = self._compute_holidays_for_year(
            current_year
        ) + self._compute_holidays_for_year(current_year + 1)
        logger.debug("Initialized %d holidays", len(self._holidays))

    def get_holidays_in_range(self, start: date, end: date) -> list[dict]:
        """Query holidays within a date range (inclusive)."""
        start_str = start.isoformat()
        end_str = end.isoformat()
        return [h for h in self._holidays if start_str <= h["date"] <= end_str]

    def get_holiday_today(self) -> dict | None:
        """Return today's holiday or None."""
        today_str = date.today().isoformat()
        for h in self._holidays:
            if h["date"] == today_str:
                return h
        return None

    def is_trading_restricted(self) -> tuple[bool, str | None]:
        """Check if trading is restricted today. Returns (restricted, reason)."""
        holiday = self.get_holiday_today()
        if not holiday:
            return (False, None)
        return (True, holiday["reason"])

    @staticmethod
    def _normalise_news_url(href: str) -> str | None:
        value = (href or "").strip()
        if not value or "/news/" not in value:
            return None
        if value.startswith("/"):
            return f"https://www.forexfactory.com{value}"
        if value.startswith(("http://", "https://")):
            return value
        return None

    @staticmethod
    def _is_news_candidate_title(title: str) -> bool:
        text = (title or "").strip()
        if not text or len(text) < 15:
            return False
        lowered = text.lower()
        if lowered.startswith("from "):
            return False
        if lowered.endswith((" comments", " comment")):
            return False
        if lowered in {"more", "older stories"}:
            return False
        return True

    @staticmethod
    def _nearest_heading_text(link) -> str:
        for idx, element in enumerate(link.previous_elements):
            if idx > 300:
                break
            if getattr(element, "name", None) in {"h1", "h2", "h3", "h4", "h5", "h6"}:
                text = element.get_text(" ", strip=True)
                if text:
                    return text
        return ""

    def _classify_news_section(self, link) -> str | None:
        heading = self._nearest_heading_text(link)
        if not heading:
            return None

        heading_lower = heading.lower()
        if any(term in heading_lower for term in self._NEWS_EXCLUDED_SECTIONS):
            return None
        if "breaking news" in heading_lower:
            return "breaking"
        if "latest stories" in heading_lower and "news" in heading_lower:
            return "latest"
        return None

    @staticmethod
    def _extract_impact_hint(link) -> str | None:
        nodes = [link]
        nodes.extend(list(link.parents)[:4])

        for node in nodes:
            if not hasattr(node, "get"):
                continue

            parts: list[str] = []
            for attr in ("class", "id", "title", "aria-label", "data-impact"):
                value = node.get(attr)
                if value is None:
                    continue
                if isinstance(value, list):
                    parts.extend(str(item) for item in value)
                else:
                    parts.append(str(value))

            blob = " ".join(parts).lower()
            if not blob:
                continue
            if "high impact" in blob or "impact-high" in blob or "high-impact" in blob:
                return "high"
            if "medium impact" in blob or "impact-medium" in blob or "medium-impact" in blob:
                return "medium"
            if "low impact" in blob or "impact-low" in blob or "low-impact" in blob:
                return "low"
        return None

    def _extract_news_candidates(self, soup) -> list[dict[str, str | None]]:
        raw_candidates: list[dict[str, str | None]] = []
        for link in soup.select("a[href*='/news/']"):
            title = link.get_text(strip=True)
            if not self._is_news_candidate_title(title):
                continue

            section = self._classify_news_section(link)
            if section is None:
                continue

            href = link.get("href", "")
            url = self._normalise_news_url(href)
            if url is None:
                continue

            raw_candidates.append(
                {
                    "title": title,
                    "url": url,
                    "section": section,
                    "impact": self._extract_impact_hint(link),
                }
            )

        raw_candidates.sort(
            key=lambda item: self._NEWS_SECTION_PRIORITY.get(str(item.get("section")), 99)
        )

        candidates: list[dict[str, str | None]] = []
        seen_urls: set[str] = set()
        seen_titles: set[str] = set()
        for item in raw_candidates:
            url = str(item.get("url") or "")
            title_key = str(item.get("title") or "").lower()
            if not url or not title_key:
                continue
            if url in seen_urls or title_key in seen_titles:
                continue
            seen_urls.add(url)
            seen_titles.add(title_key)
            candidates.append(item)

        return candidates

    @staticmethod
    def _parse_story_datetime(value: str, now: datetime) -> datetime | None:
        raw = (value or "").strip()
        if not raw:
            return None

        relative_match = re.search(
            r"(\d+)\s*(min|mins|minute|minutes|hr|hrs|hour|hours|day|days)\s+ago",
            raw.lower(),
        )
        if relative_match:
            qty = int(relative_match.group(1))
            unit = relative_match.group(2)
            if unit.startswith("min"):
                return now - timedelta(minutes=qty)
            if unit.startswith(("hr", "hour")):
                return now - timedelta(hours=qty)
            return now - timedelta(days=qty)

        iso_candidate = raw.replace("Z", "+00:00")
        try:
            parsed = datetime.fromisoformat(iso_candidate)
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            return parsed.astimezone(timezone.utc)
        except ValueError:
            pass

        formats = (
            "%B %d, %Y",
            "%b %d, %Y",
            "%B %d, %Y %I:%M%p",
            "%B %d, %Y %I:%M %p",
            "%b %d, %Y %I:%M%p",
            "%b %d, %Y %I:%M %p",
        )
        for candidate in (raw, raw.title()):
            for fmt in formats:
                try:
                    parsed = datetime.strptime(candidate, fmt)
                    return parsed.replace(tzinfo=timezone.utc)
                except ValueError:
                    continue
        return None

    def _extract_story_published_at(self, soup, now: datetime) -> datetime | None:
        selectors = (
            ("meta[property='article:published_time']", "content"),
            ("meta[name='pubdate']", "content"),
            ("meta[name='date']", "content"),
            ("meta[property='og:updated_time']", "content"),
        )
        for selector, attr in selectors:
            node = soup.select_one(selector)
            if not node:
                continue
            parsed = self._parse_story_datetime(str(node.get(attr) or ""), now)
            if parsed:
                return parsed.astimezone(timezone.utc)

        for node in soup.select("time"):
            raw = str(node.get("datetime") or node.get_text(" ", strip=True) or "")
            parsed = self._parse_story_datetime(raw, now)
            if parsed:
                return parsed.astimezone(timezone.utc)

        preview = soup.get_text(" ", strip=True)[:2500]
        month_pattern = (
            r"(?:January|February|March|April|May|June|July|August|September|October|"
            r"November|December)\s+\d{1,2},\s+\d{4}(?:\s+\d{1,2}:\d{2}\s*(?:am|pm))?"
        )
        month_match = re.search(month_pattern, preview, flags=re.IGNORECASE)
        if month_match:
            parsed = self._parse_story_datetime(month_match.group(0), now)
            if parsed:
                return parsed.astimezone(timezone.utc)

        relative_pattern = r"\b\d+\s*(?:min|mins|minute|minutes|hr|hrs|hour|hours|day|days)\s+ago\b"
        relative_match = re.search(relative_pattern, preview, flags=re.IGNORECASE)
        if relative_match:
            parsed = self._parse_story_datetime(relative_match.group(0), now)
            if parsed:
                return parsed.astimezone(timezone.utc)

        return None

    @staticmethod
    def _extract_story_description(soup) -> str:
        for selector in ("meta[name='description']", "meta[property='og:description']"):
            node = soup.select_one(selector)
            if not node:
                continue
            content = str(node.get("content") or "").strip()
            if content:
                return content

        for paragraph in soup.select("p"):
            text = paragraph.get_text(" ", strip=True)
            if len(text) >= 40:
                return text[:300]
        return ""

    @staticmethod
    def _contains_term(text: str, term: str) -> bool:
        token = term.lower()
        if re.search(r"[^\w]", token):
            return token in text
        return re.search(rf"\b{re.escape(token)}\b", text) is not None

    @classmethod
    def _term_hit_count(cls, text: str, terms: tuple[str, ...]) -> int:
        return sum(1 for term in terms if cls._contains_term(text, term))

    def _is_relevant_market_moving_story(
        self,
        title: str,
        description: str,
        section: str,
        impact_hint: str | None,
    ) -> bool:
        text = f"{title} {description}".lower()

        topic_hits = (
            self._term_hit_count(text, self._NEWS_US_TERMS)
            + self._term_hit_count(text, self._NEWS_JAPAN_TERMS)
            + self._term_hit_count(text, self._NEWS_CHINA_TERMS)
            + self._term_hit_count(text, self._NEWS_GEOPOLITICAL_TERMS)
            + self._term_hit_count(text, self._NEWS_OIL_TERMS)
        )
        if topic_hits == 0:
            return False

        market_moving_hits = self._term_hit_count(text, self._NEWS_MARKET_MOVING_TERMS)
        if market_moving_hits == 0:
            return False

        return (
            section == "breaking"
            or impact_hint == "high"
            or (section == "latest" and market_moving_hits >= 2)
        )

    async def fetch_breaking_news(self) -> None:
        """Fetch breaking news from Forex Factory news page.

        Scrapes the FF breaking-news and latest-stories sections, then filters
        for same-day, market-moving, high-impact stories relevant to US/Japan/
        China, geopolitics, or oil.

        Called after session close to capture the day's market-moving headlines.
        """
        try:
            from bs4 import BeautifulSoup

            headers = {"User-Agent": self._USER_AGENT}
            now_utc = datetime.now(timezone.utc)

            async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
                resp = await client.get(self.FF_NEWS_URL, headers=headers)
                if resp.status_code != 200:
                    logger.warning("Breaking news fetch failed: HTTP %d", resp.status_code)
                    return

                soup = BeautifulSoup(resp.text, "lxml")
                candidates = self._extract_news_candidates(soup)

                self._breaking_news.clear()
                for candidate in candidates[: self._NEWS_MAX_CANDIDATES]:
                    title = str(candidate.get("title") or "").strip()
                    url = str(candidate.get("url") or "").strip()
                    section = str(candidate.get("section") or "")
                    impact_value = candidate.get("impact")
                    impact_hint = str(impact_value) if impact_value else None
                    if not title or not url:
                        continue

                    if not self._is_relevant_market_moving_story(title, "", section, impact_hint):
                        continue

                    try:
                        story_resp = await client.get(url, headers=headers)
                    except Exception:
                        logger.debug("Breaking news story fetch failed: %s", url, exc_info=True)
                        continue

                    if story_resp.status_code != 200:
                        logger.debug("Skipping story (%s) HTTP %d", url, story_resp.status_code)
                        continue

                    story_soup = BeautifulSoup(story_resp.text, "lxml")
                    published_at = self._extract_story_published_at(story_soup, now_utc)
                    if published_at is None or published_at.date() != now_utc.date():
                        continue

                    description = self._extract_story_description(story_soup)
                    if not self._is_relevant_market_moving_story(
                        title, description, section, impact_hint
                    ):
                        continue

                    self._breaking_news.append(
                        {
                            "title": title,
                            "description": description,
                            "date": published_at.isoformat(),
                            "url": url,
                            "category": "breaking",
                            "source_section": section,
                            "impact": impact_hint or ("high" if section == "breaking" else None),
                        }
                    )
                    if len(self._breaking_news) >= self._NEWS_MAX_ITEMS:
                        break

            logger.info(
                "Breaking news fetched: %d items (from %d candidates)",
                len(self._breaking_news),
                len(candidates),
            )

        except Exception:
            logger.exception("Breaking news fetch failed")

        try:
            await self._persist_headlines(list(self._breaking_news))
        except Exception:
            # Its OWN handler, outside the fetch's: inside, a store problem logs
            # as "Breaking news fetch failed" for a scrape that worked; unguarded,
            # it escapes into the job and skips the broadcast of headlines in hand.
            logger.exception("Breaking news persist failed")

    def get_breaking_news(self) -> list[dict]:
        """Return the current session's breaking news."""
        return list(self._breaking_news)
