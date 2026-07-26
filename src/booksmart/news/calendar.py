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

    # S41 — the country scope, and the RULING on how much weight non-USD events
    # carry. This was `{"USD"}`, which is why the desk ran the 2026-07-23 ECB
    # rate decision with an empty calendar: measured on the live feed, that
    # week's 71 events held 11 High and 12 USD entries with ZERO overlap — the
    # 11 High were CAD/NZD/GBP/AUD and EUR x3 (Main Refinancing Rate, Monetary
    # Policy Statement, Press Conference). `Calendar refreshed: 0 high-impact
    # events` was correct output, not a fetch bug.
    #
    # WHY THESE FOUR, and not more:
    #   USD — the Fed, CPI, NFP. Gold is priced in dollars; the indices are US.
    #   EUR — the ECB. EUR is ~58% of the dollar index, so an ECB surprise moves
    #         the dollar leg of the gold price directly. This is the measured
    #         miss and the reason the list had to widen at all.
    #   GBP — the BoE. 12% of DXY, and London (LBMA) is the physical gold market.
    #   JPY — the BoJ. A policy shift there is one of the few non-US events that
    #         reliably moves the whole global rates complex, and gold trades off
    #         real yields.
    # EXCLUDED ON PURPOSE:
    #   CNY — China is the largest physical gold consumer, but that transmission
    #         is slow-moving demand, not a 60-minute volatility event. FF's High
    #         CNY entries are monthly data prints around 01:00-02:00 UTC, and
    #         admitting them would raise the CAUTION rate without adding hazard.
    #   CAD/AUD/NZD/CHF — commodity and funding crosses. They move their own
    #         pairs, not COMEX gold or the US indices, on a 60-minute horizon.
    #         They were 6 of the 11 High events in the measured week, so this
    #         exclusion is what keeps the widening from doubling the event rate.
    #
    # RULING — non-USD events carry the SAME weight as USD events, not a reduced
    # one. The register asked whether they should, on the grounds that the mech
    # directive's news gate "was tuned against a US-only stream". Checked, and
    # the premise does not hold: that gate is `minutes_until <= 60 and name is
    # not None` (ai/mech_directive.py). It never reads `impact`, there is no
    # threshold, and the 60 carries no US-specific calibration — so there is
    # nothing a widened stream de-tunes. `calendar_next` also feeds no
    # mechanical rule anywhere: not R1-R8, not `_select_regime`, not conviction,
    # not `primary_p`. It renders one advisory sentence. Inventing a weighting
    # mechanism to soften one sentence would be machinery with no decision
    # attached to it. And on the merits an ECB or BoJ decision is at least as
    # much of a 60-minute volatility event for gold as a US retail-sales print,
    # so a discount would be wrong even if it were free.
    #
    # Weight IS applied — at ADMISSION, which is the only place it can be
    # applied without lying about the data: FF-High only (the `impact >= 3` gate
    # in `daily_refresh` is unchanged), and only these four currencies. Demoting
    # a non-USD event's `impact` instead would corrupt the column against FF,
    # and would fall foul of that very gate.
    COUNTRIES = {"USD", "EUR", "GBP", "JPY"}
    FF_XML_URL = "https://nfs.faireconomy.media/ff_calendar_thisweek.xml"
    FF_NEWS_URL = "https://www.forexfactory.com/news"
    _ET = ZoneInfo("America/New_York")
    _IMPACT_MAP = {"High": 3, "Medium": 2, "Low": 1, "Holiday": 0}
    _USER_AGENT = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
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

    def __init__(
        self,
        state_file: str | None = None,
        product: str | None = None,
        *,
        news_broadcast: bool = True,
    ) -> None:
        # Does THIS instance broadcast news (profile ``features.news ==
        # "broadcast"``)? Injected because ``main`` has already computed exactly
        # this five lines before it constructs us, and it is bound before any
        # refresh can run. Defaults True so the 40-odd test call sites and the
        # holiday-only instance in ``news.store`` keep the previous
        # unconditional behaviour.
        self._news_broadcast = news_broadcast
        self._product = product
        self._events: deque[dict] = deque(maxlen=200)
        self._holidays: list[dict] = []
        self._breaking_news: list[dict] = []
        self._pending_checks: dict[tuple[str, str, str, str], datetime] = {}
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
            for ev in events:
                if ev.get("impact", 0) >= 3 and ev.get("country", "") in self.COUNTRIES:
                    self._events.append(ev)

            logger.info("Calendar refreshed: %d high-impact events", len(self._events))

            # Scheduling first, and over a SNAPSHOT: the persist awaits per event,
            # and a concurrent refresh clearing the deque mid-iteration would raise
            # "deque mutated during iteration" — which would skip scheduling
            # entirely and log "Calendar refresh failed" for a fetch that worked.
            self._schedule_upcoming_checks()
            await self._persist_events(list(self._events))
        except Exception:
            logger.exception("Calendar refresh failed")

    @classmethod
    def _tentative_twin_key(cls, ev: dict) -> str | None:
        """The natural key this event carried while FF still listed it Tentative.

        ``_ff_to_utc`` collapses ``Tentative`` / ``All Day`` / unparseable times
        onto midnight ET, so a Tentative event and the same event once FF
        publishes a real time differ in the ``event_time`` component of their
        identity — and used to land as two rows. Reconstructing the placeholder
        key lets the persist move the row instead.

        The FF calendar date is recovered by converting back to ET, which is
        exact: ``_ff_to_utc`` built the UTC instant from an ET wall time, so the
        round trip returns the same FF day even when the UTC day differs.

        Returns ``None`` for an event that IS at the sentinel time — it has no
        earlier self to supersede.

        NOT sufficient on its own. The sentinel is also where ``_ff_to_utc``
        puts ``All Day``, blank and unparseable times, so this key can name a
        SIBLING entry rather than an earlier form of ``ev``. The caller must
        check it against the entries FF currently lists — see
        :meth:`_persist_events`.
        """
        from .store import econ_event_natural_key

        event_dt = cls._parse_event_time(ev)
        if event_dt is None:
            return None
        ff_date = event_dt.astimezone(cls._ET).date()
        sentinel = datetime.combine(ff_date, time(0, 0), tzinfo=cls._ET).astimezone(
            timezone.utc
        )
        twin = dict(ev)
        twin["event_date"] = sentinel.date().isoformat()
        twin["event_time"] = sentinel.strftime("%H:%M")
        key = econ_event_natural_key(twin)
        return None if key == econ_event_natural_key(ev) else key

    async def _persist_events(self, events) -> int:
        """Write fetched events to the shared ``news_items`` store (S05).

        The store was built, tested, and never called — ``upsert_news_item`` had
        ZERO production callers, which is why ``news_items`` sat at 0 rows
        forever and every read surface over it silently returned nothing. This
        is the missing call.

        Best-effort by construction: ``upsert_news_item`` never raises, and this
        is wrapped anyway. Persisting the calendar must never be able to break
        the calendar — an in-memory refresh that succeeded is still useful even
        if the write fails.

        The return value is "did THIS call insert", which is the insert-wins
        arbitration the store was designed for: with more than one instance
        fetching, exactly one wins each row. Logged at debug because on a
        healthy day the second and third instances legitimately insert nothing.
        ``update_on_conflict`` does not disturb that — it is a second statement
        on the losing path, not ``DO UPDATE``; see the store's docstring.

        FETCH-OWNERSHIP RULING (S05, the ruling this was blocked on):
        **single-owner fetch, shared read.** The ForexFactory limiter is per-IP
        over a window measured in MINUTES — live on 2026-07-25 the third product
        was rejected at +0s, +5s AND +30s with the fetches already spaced 10s
        apart — so N concurrent fetchers cannot be made to work by spacing them,
        only by there being one. The owner is the ``news: broadcast`` instance;
        every other instance reads the table it fills. That flip is a profile
        change (``news: fetch`` → ``off``, at which point ``NewsStoreReader``
        replaces this class and the ownership enforces itself with no extra
        code) and it is NOT made here: populating the table is a prerequisite
        for reading it, and until it is populated a flipped instance would have
        no calendar at all.

        So this writer is deliberately built to be correct under BOTH the
        current all-fetch topology and the single-owner one it is heading for.
        That is what the revision path costs: it must not assume one writer.
        Hence the store's coalescing merge — three instances writing the same
        row converge on the same content instead of racing each other to erase
        it, and the only per-instance column, ``first_seen_by``, is never
        rewritten.

        REMAINING GAP (S05 stays open on this one): the identity move only
        handles ``sentinel -> concrete``. A ``concrete -> concrete`` revision —
        FF really does move a scheduled speech from 12:15 to 13:00 — still mints
        a SECOND row, because ``_tentative_twin_key`` can only reconstruct the
        midnight-ET placeholder, not the previous concrete time (nothing here
        knows what it was). Both rows then sit in ``news_items``, and once the
        read half flips to ``NewsStoreReader`` the phantom is served by
        ``get_upcoming`` — where ``mech_inputs`` takes the NEAREST by
        ``minutes_until``, so the stale time can become ``calendar_next``.
        Closing it needs the writer to diff against what it stored last refresh
        (or FF's own event id), which is more than a persist call.
        """
        from .store import KIND_ECON_EVENT, econ_event_natural_key, upsert_news_item

        events = list(events)
        # Sibling guard for the identity move. ``_ff_to_utc`` collapses
        # ``All Day``, ``Tentative``, blank AND unparseable times onto the same
        # midnight-ET sentinel, so the twin key of ANY timed event names
        # whatever FF listed at the sentinel for that title/country/day — which
        # is very often a genuinely separate entry, not this event's earlier
        # self. Re-keying onto it would steal its row and, because the store's
        # merge COALESCES, graft its ``actual`` onto this event permanently.
        # If FF still lists that entry, it is a SIBLING: don't supersede it.
        # ``self._events`` is included so the single-event persist from
        # ``_check_single_actual`` sees the same FF listing the batch does.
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
                    # The FULL event dict, not a fragment: _row_to_event PREFERS
                    # payload whenever it is a non-empty dict and only falls back
                    # to the columns otherwise. A partial payload here (e.g. just
                    # the url) silently wins that branch and every read-back loses
                    # the name, country, impact and times.
                    payload=dict(ev),
                    # A later fetch knows more than the first one did: the XML
                    # revises forecast/previous, and _check_single_actual arrives
                    # with the actual. Without this the row froze at whatever the
                    # very first refresh saw.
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

        BROADCASTER ONLY (bug register S27). Each scheduled check used to
        re-fetch the per-IP rate-limited ``FF_XML_URL`` at roughly
        event +10s / +60s / +5min, for every high-impact event — and
        ``daily_refresh`` runs in EVERY product process, so this was three
        simultaneous requests per release, dozens of times a week: the largest
        recurring load of the three fetch sites. This gate removed two thirds of
        it; deleting the re-fetch itself (see :meth:`_check_single_actual`)
        removed the rest, leaving one GET of the event's own page per attempt.

        Nothing outside the broadcaster consumes the result. ``actual`` is
        published by ``_on_actual_available``, which ``main`` installs only under
        its ``news_broadcast_enabled`` gate, and the day sweeps that back it up
        (``sweep_actuals_for_day``) are likewise only scheduled on that path.

        No AI context is lost by skipping this on a ``fetch`` instance. The only
        context consumer is ``ContextEngine`` → ``get_upcoming(hours=4)``, which
        admits an event only while ``now <= event_time``; an ``actual`` is never
        attached before ``event_time + 10s``, so a released event has already
        dropped out of that window. ``prompt_builder``'s ``actual`` clause and
        ``mech_inputs.calendar_next`` both read that same future-only list.

        The shared ``news_items`` store still receives actuals — from the
        broadcaster's own ``_persist_events`` — which is exactly the single-owner
        fetch / shared read topology :meth:`_persist_events` documents for S05.
        ⚠ Read that as single-owner, NOT as redundancy: after this gate the
        broadcaster's ``_check_single_actual`` page scrape is the ONLY writer of
        a non-null ``actual`` anywhere in the system, because ``_fetch_ff_xml``
        hardcodes ``actual: None`` (the feed carries no ``<actual>`` element at
        all). Harmless while nothing reads ``news_items.actual``; it becomes a
        genuine single point of failure the moment S05 Phase 2 lands.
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

            self._pending_checks[key] = now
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
        # Decorrelating jitter (bug register S27). _check_single_actual used to
        # re-fetch the SAME rate-limited FF_XML_URL, and this once fired in
        # every product process at once for every high-impact release (dozens a
        # week) — a far more frequent burst than the daily cron. Two fixes since
        # narrowed it: only the broadcaster schedules these (see
        # _schedule_upcoming_checks), and the dead XML re-fetch is gone, so a
        # check now costs ONE GET of the event's own page.
        #
        # The jitter still earns its place: those pages are the same
        # forexfactory.com host behind the same per-IP window, and what is left
        # to spread is one instance's own co-timed releases — a 12:30 UTC print
        # is routinely three or four separate FF entries, which would otherwise
        # fire on the same clock tick. Random, not per-product deterministic
        # like the cron — this calendar has no product identity to key off, and
        # the events being spread share one process.
        jitter = random.uniform(0, 20)

        async def _delayed_check() -> None:
            await asyncio.sleep(delay_seconds + jitter)
            await self._check_single_actual(event_key, attempt)

        task = asyncio.create_task(_delayed_check())
        self._check_tasks.add(task)
        task.add_done_callback(self._check_tasks.discard)

    async def _check_single_actual(
        self, event_key: tuple[str, str, str, str], attempt: int
    ) -> None:
        """Check for actual value of a single event.

        The individual FF **event page** is the only source of an ``actual``.

        ⚠ There used to be a "primary, cheap" ``_fetch_ff_xml`` re-fetch ahead of
        the scrape, described as the fast path with the scrape as its fallback.
        It was **unconditionally dead** and is removed. Two independent reasons,
        both structural rather than feed-dependent:

        * :meth:`_fetch_ff_xml` hardcodes ``"actual": None`` and never looks for
          an ``<actual>`` node, so ``actual`` came back ``None`` on every call —
          the ``if not actual`` fallback therefore always ran.
        * Reaching the update block below requires a truthy ``actual``, which
          only :meth:`_scrape_event_page` can supply, and that branch reassigns
          ``latest = scraped`` — so the XML row could not reach the
          ``previous``/``forecast`` graft either. Nothing it produced was
          reachable.

        The cost was real: one GET of the per-IP rate-limited ``FF_XML_URL`` per
        attempt per event — and ``_fetch_ff_xml``'s own S27 backoff means a
        throttled call sleeps up to 60 s + 300 s *before* the scrape it was
        supposedly saving. That made it a larger share of the S27 429 exposure
        than the scheduling gate D46 fixed. Restoring the feed's ``actual``
        would take a parser change in :meth:`_fetch_ff_xml` first; re-add this
        call site deliberately at that point, not before.

        Retry logic:
        - If actual found: update event, remove from pending, done
        - If elapsed > 20 min since first attempt: give up
        - If attempt == 1: retry in 60 seconds
        - If attempt >= 2: retry in 5 minutes
        """
        if event_key not in self._pending_checks:
            return

        first_attempt_time = self._pending_checks[event_key]
        elapsed = (datetime.now(timezone.utc) - first_attempt_time).total_seconds()

        actual = None
        latest = None

        event_url = None
        for ev in self._events:
            if self._event_key(ev) == event_key:
                event_url = ev.get("url")
                break
        if event_url:
            try:
                scraped = await self._scrape_event_page(event_url)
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

            # Before the callback, not after. The callback is operator-supplied
            # and its body is a Telegram send: it may block for as long as the
            # send takes (and on a wedged connection, indefinitely) before it
            # either returns or raises. Ordered after it, the store write would
            # inherit that latency, and a hung callback would strand the actual
            # in the deque, where it dies with the process — S05 gap 2's other
            # half. Swallowing the callback's exception below is NOT what makes
            # this ordering necessary; it is only what makes the failure quiet.
            # Pinned by ``test_the_store_write_lands_before_the_callback_runs``.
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
            logger.warning(
                "Actual check timed out for %s — release likely postponed",
                event_key,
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
        """Run immediate actual checks for all unreleased events on one day.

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
            if event_key not in self._pending_checks:
                self._pending_checks[event_key] = now
            await self._check_single_actual(event_key, attempt=1)
            checked += 1
        return checked

    async def _fetch_ff_xml(self) -> list[dict]:
        """Fetch and parse the Forex Factory weekly XML calendar feed.

        Returns a list of normalised event dicts with keys:
        event_date, event_time, event_name, country, impact, forecast,
        previous, actual (always None from XML), url.
        Times are converted from FF Eastern Time to UTC ISO format.
        """
        # Bounded retry (bug register S27). Three product processes share this
        # one endpoint, and a 429 here used to cost a FULL DAY of calendar data:
        # daily_refresh swallows the exception whole and nothing re-fetches
        # until the next cron.
        #
        # Delays measured, not guessed. A first attempt used (5s, 30s) on the
        # theory that the 429 came from a sub-second three-way burst. Live on
        # 2026-07-25 that was refuted: with the three products already spaced
        # 10s apart, the third still got 429 at +0s, +5s AND +30s and gave up.
        # So ForexFactory limits per-IP over a WINDOW well longer than 35s, not
        # per burst — spacing alone can never fix it, and only a backoff on the
        # order of minutes clears it. Retries ONLY on 429/5xx: a 404 or a parse
        # error will not fix itself, and retrying those just multiplies the load
        # that caused the problem.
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

            # Parse FF date (MM-DD-YYYY) and time (h:MMam/pm ET) → UTC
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

        FF dates are ``MM-DD-YYYY``, times are ``h:MMam`` / ``h:MMpm`` in
        Eastern Time, or special strings like ``All Day`` / ``Tentative``.
        """
        try:
            month, day, year = date_str.split("-")
            event_date = date(int(year), int(month), int(day))
        except (ValueError, AttributeError):
            return None

        # Handle non-specific times
        time_str_lower = time_str.lower().strip()
        if not time_str or time_str_lower in ("all day", "tentative", ""):
            # Default to midnight ET for "All Day" / "Tentative"
            et_dt = datetime.combine(event_date, time(0, 0), tzinfo=cls._ET)
            return et_dt.astimezone(timezone.utc)

        # Parse "h:MMam" / "h:MMpm" format
        match = re.match(r"(\d{1,2}):(\d{2})(am|pm)", time_str_lower)
        if not match:
            et_dt = datetime.combine(event_date, time(0, 0), tzinfo=cls._ET)
            return et_dt.astimezone(timezone.utc)

        hour = int(match.group(1))
        minute = int(match.group(2))
        ampm = match.group(3)

        if ampm == "am" and hour == 12:
            hour = 0
        elif ampm == "pm" and hour != 12:
            hour += 12

        et_dt = datetime.combine(event_date, time(hour, minute), tzinfo=cls._ET)
        return et_dt.astimezone(timezone.utc)

    async def _scrape_event_page(self, url: str) -> dict | None:
        """Scrape an individual FF event page for actual/forecast/previous.

        Returns a dict with 'actual', 'forecast', 'previous' keys, or None.
        """
        try:
            from bs4 import BeautifulSoup

            headers = {"User-Agent": self._USER_AGENT}
            async with httpx.AsyncClient(timeout=20.0, follow_redirects=True) as client:
                resp = await client.get(url, headers=headers)
                if resp.status_code != 200:
                    return None

            soup = BeautifulSoup(resp.text, "lxml")
            result: dict[str, str | None] = {
                "actual": None,
                "forecast": None,
                "previous": None,
            }

            # FF event pages have spans with class "calendar__actual",
            # "calendar__forecast", "calendar__previous" or similar
            # data attributes. Try multiple selectors.
            for field in ("actual", "forecast", "previous"):
                el = (
                    soup.select_one(f".calendar__{field} span")
                    or soup.select_one(f".calendar__{field}")
                    or soup.select_one(f"[class*='{field}'] span")
                    or soup.select_one(f"td.calendar__{field}")
                )
                if el:
                    text = el.get_text(strip=True)
                    if text:
                        result[field] = text

            if result["actual"]:
                return result
            return None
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
        if value.startswith("http://") or value.startswith("https://"):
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
        if lowered.endswith(" comments") or lowered.endswith(" comment"):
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
            if unit.startswith("hr") or unit.startswith("hour"):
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

        is_high_impact = (
            section == "breaking"
            or impact_hint == "high"
            or (section == "latest" and market_moving_hits >= 2)
        )
        return is_high_impact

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
            # Its OWN handler, outside the fetch's. Inside, a store problem
            # would be logged as "Breaking news fetch failed" for a scrape that
            # worked; unguarded, it would escape into the scheduled job and skip
            # the broadcast of headlines we already have in hand.
            logger.exception("Breaking news persist failed")

    def get_breaking_news(self) -> list[dict]:
        """Return the current session's breaking news."""
        return list(self._breaking_news)
