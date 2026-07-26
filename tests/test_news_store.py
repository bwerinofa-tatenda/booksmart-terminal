"""Tests for the DB-backed news/econ store (WP5).

Exercises the insert-wins upsert and the store-backed calendar-consumer reader
on the in-memory sqlite ``bd_session`` backend.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from booksmart.news.store import (
    KIND_ECON_EVENT,
    KIND_HEADLINE,
    NewsStoreReader,
    econ_event_natural_key,
    headline_natural_key,
    upsert_news_item,
)


async def _rows():
    from sqlalchemy import select

    from booksmart.core.booksmart_data import get_bd_session
    from booksmart.core.booksmart_data_models import NewsItemModel

    async with get_bd_session() as db:
        return (await db.execute(select(NewsItemModel))).scalars().all()


def _event(minutes_ahead: int, name: str = "CPI m/m") -> dict:
    dt = datetime.now(timezone.utc) + timedelta(minutes=minutes_ahead)
    return {
        "event_date": dt.date().isoformat(),
        "event_time": dt.strftime("%H:%M"),
        "event_name": name,
        "country": "USD",
        "impact": 3,
        "forecast": "0.3%",
        "previous": "0.2%",
        "actual": None,
    }


# ── Natural key ───────────────────────────────────────────────────────────────


def test_econ_event_natural_key_shape():
    ev = {"event_date": "2026-07-10", "event_time": "12:30", "country": "usd", "event_name": "CPI m/m"}
    assert econ_event_natural_key(ev) == "2026-07-10|12:30|USD|cpi m/m"


def test_econ_event_natural_key_none_when_incomplete():
    assert econ_event_natural_key({"event_date": "2026-07-10"}) is None


def test_headline_natural_key_is_namespaced_by_kind():
    # natural_key is UNIQUE across every kind, so a headline key must not be
    # able to collide with an econ-event key.
    key = headline_natural_key({"url": "https://www.forexfactory.com/news/100-fed"})
    assert key == "headline|https://www.forexfactory.com/news/100-fed"


def test_headline_natural_key_none_without_a_url():
    assert headline_natural_key({"title": "Fed cuts"}) is None
    assert headline_natural_key({"title": "Fed cuts", "url": "  "}) is None


# ── Upsert (insert-wins) ──────────────────────────────────────────────────────


async def test_upsert_inserts_then_conflicts(bd_session):
    inserted = await upsert_news_item(
        kind=KIND_ECON_EVENT,
        natural_key="k1",
        title="CPI m/m",
        source="forexfactory",
        first_seen_by="gc",
        event_time=datetime.now(timezone.utc),
    )
    assert inserted is True

    # A second instance upserting the same natural_key loses the race.
    again = await upsert_news_item(
        kind=KIND_ECON_EVENT,
        natural_key="k1",
        title="CPI m/m",
        source="forexfactory",
        first_seen_by="es",
        event_time=datetime.now(timezone.utc),
    )
    assert again is False


async def test_upsert_distinct_keys_both_insert(bd_session):
    assert await upsert_news_item(
        kind=KIND_ECON_EVENT, natural_key="a", title="A", source="ff"
    ) is True
    assert await upsert_news_item(
        kind=KIND_ECON_EVENT, natural_key="b", title="B", source="ff"
    ) is True


async def test_upsert_returns_false_when_store_down():
    from booksmart.core.booksmart_data import close_booksmart_data

    await close_booksmart_data()
    assert await upsert_news_item(
        kind=KIND_ECON_EVENT, natural_key="x", title="X", source="ff"
    ) is False


# ── Upsert: revisions (S05 gap 2 — the store used to be insert-only) ──────────


async def _seed(natural_key: str = "k1", **overrides) -> None:
    values = {
        "kind": KIND_ECON_EVENT,
        "natural_key": natural_key,
        "title": "ISM Services PMI",
        "source": "forexfactory_xml",
        "forecast": "54.8",
        "previous": "56.1",
        "actual": None,
        "payload": {"event_name": "ISM Services PMI", "forecast": "54.8", "actual": None},
    }
    values.update(overrides)
    assert await upsert_news_item(**values) is True


async def test_conflict_does_nothing_by_default(bd_session):
    """The default MUST stay insert-only — every existing caller relies on it."""
    await _seed()
    assert await upsert_news_item(
        kind=KIND_ECON_EVENT,
        natural_key="k1",
        title="ISM Services PMI",
        source="forexfactory_xml",
        actual="55.2",
    ) is False

    rows = await _rows()
    assert [r.actual for r in rows] == [None]


async def test_conflict_update_applies_the_revision(bd_session):
    await _seed()
    assert await upsert_news_item(
        kind=KIND_ECON_EVENT,
        natural_key="k1",
        title="ISM Services PMI",
        source="forexfactory_xml",
        forecast="54.9",
        actual="55.2",
        payload={"event_name": "ISM Services PMI", "forecast": "54.9", "actual": "55.2"},
        update_on_conflict=True,
    ) is False

    rows = await _rows()
    assert len(rows) == 1, "a revision must UPDATE, never mint a second row"
    assert rows[0].actual == "55.2"
    assert rows[0].forecast == "54.9"
    # _row_to_event PREFERS payload over the columns, so the payload has to move
    # too or the read path keeps serving the pre-revision value.
    assert rows[0].payload["actual"] == "55.2"
    assert rows[0].payload["forecast"] == "54.9"


async def test_conflict_update_never_overwrites_a_value_with_none(bd_session):
    """daily_refresh re-persists the weekly XML with ``actual=None`` on EVERY
    event, so a blind assignment would erase every actual already recorded."""
    await _seed(
        actual="55.2",
        payload={"event_name": "ISM Services PMI", "actual": "55.2", "previous": "56.1"},
    )
    assert await upsert_news_item(
        kind=KIND_ECON_EVENT,
        natural_key="k1",
        title="ISM Services PMI",
        source="forexfactory_xml",
        forecast="54.9",
        actual=None,
        payload={"event_name": "ISM Services PMI", "forecast": "54.9", "actual": None},
        update_on_conflict=True,
    ) is False

    rows = await _rows()
    assert rows[0].actual == "55.2", "a None must not clobber a stored actual"
    assert rows[0].forecast == "54.9", "but a real revision must still land"
    assert rows[0].payload["actual"] == "55.2", "the same rule applies INSIDE payload"
    assert rows[0].payload["previous"] == "56.1", "payload merges, it does not replace"
    assert rows[0].payload["forecast"] == "54.9"


async def test_conflict_update_moves_the_event_time(bd_session):
    """event_time is mutable because ``supersedes_natural_key`` re-keys a row
    onto a new time — the column has to follow the key."""
    old = datetime(2026, 7, 23, 4, 0, tzinfo=timezone.utc)
    new = datetime(2026, 7, 23, 18, 0, tzinfo=timezone.utc)
    await _seed(event_time=old)
    await upsert_news_item(
        kind=KIND_ECON_EVENT,
        natural_key="k1",
        title="ISM Services PMI",
        source="forexfactory_xml",
        event_time=new,
        update_on_conflict=True,
    )
    rows = await _rows()
    assert rows[0].event_time.replace(tzinfo=timezone.utc) == new


async def test_conflict_update_is_inert_when_the_row_is_absent(bd_session):
    """No row and no insert (store down mid-flight) must not raise."""
    assert await upsert_news_item(
        kind=KIND_ECON_EVENT,
        natural_key="never-seen",
        title="X",
        source="ff",
        update_on_conflict=True,
    ) is True
    assert len(await _rows()) == 1


# ── Upsert: identity moves (S05 gap 3 — Tentative → concrete time) ────────────


async def test_supersedes_rekeys_the_existing_row_instead_of_duplicating(bd_session):
    tentative = datetime(2026, 7, 23, 4, 0, tzinfo=timezone.utc)
    concrete = datetime(2026, 7, 23, 18, 0, tzinfo=timezone.utc)
    await _seed("2026-07-23|04:00|EUR|main refinancing rate", event_time=tentative)

    won = await upsert_news_item(
        kind=KIND_ECON_EVENT,
        natural_key="2026-07-23|18:00|EUR|main refinancing rate",
        title="Main Refinancing Rate",
        source="forexfactory_xml",
        event_time=concrete,
        update_on_conflict=True,
        supersedes_natural_key="2026-07-23|04:00|EUR|main refinancing rate",
    )

    rows = await _rows()
    assert len(rows) == 1, "a time revision must move the row, not mint a second one"
    assert rows[0].natural_key == "2026-07-23|18:00|EUR|main refinancing rate"
    assert rows[0].event_time.replace(tzinfo=timezone.utc) == concrete
    assert won is False, "re-keying is not an insert — insert-wins must still say no"


async def test_supersedes_leaves_both_rows_when_the_new_key_is_taken(bd_session):
    """Two rows under both keys are two GENUINE events (same-day Fed speakers).
    Collapsing them would silently delete one.

    Unguarded, the re-key hits the UNIQUE constraint instead — so the ROW COUNT
    alone proves nothing, the database enforces that either way. What the guard
    buys is that the write still completes: the IntegrityError rolls the whole
    session back, so an event with a same-day namesake would silently stop
    receiving revisions for good. Hence the forecast assertion.
    """
    await _seed("2026-07-23|14:00|USD|fed speaks", event_time=datetime(2026, 7, 23, 14, 0, tzinfo=timezone.utc))
    await _seed("2026-07-23|18:00|USD|fed speaks", event_time=datetime(2026, 7, 23, 18, 0, tzinfo=timezone.utc))

    await upsert_news_item(
        kind=KIND_ECON_EVENT,
        natural_key="2026-07-23|18:00|USD|fed speaks",
        title="Fed Speaks",
        source="forexfactory_xml",
        forecast="55.0",
        update_on_conflict=True,
        supersedes_natural_key="2026-07-23|14:00|USD|fed speaks",
    )

    rows = {r.natural_key: r for r in await _rows()}
    assert sorted(rows) == [
        "2026-07-23|14:00|USD|fed speaks",
        "2026-07-23|18:00|USD|fed speaks",
    ]
    assert rows["2026-07-23|18:00|USD|fed speaks"].forecast == "55.0"
    assert rows["2026-07-23|14:00|USD|fed speaks"].forecast == "54.8"


async def test_supersedes_is_inert_when_nothing_matches(bd_session):
    won = await upsert_news_item(
        kind=KIND_ECON_EVENT,
        natural_key="new",
        title="X",
        source="ff",
        supersedes_natural_key="no-such-key",
    )
    assert won is True
    assert [r.natural_key for r in await _rows()] == ["new"]


async def test_a_lost_rekey_race_costs_the_rekey_and_nothing_else(bd_session):
    """The guard on ``new_key`` is a bare SELECT with no lock, so a concurrent
    insert landing between it and the UPDATE still hits the unique constraint —
    and with every product process writing this table that race is live.

    Simulated by blinding the guard (the only way to make the window
    deterministic). What must survive is the rest of the write: without a
    SAVEPOINT the ``IntegrityError`` invalidates the session,
    ``upsert_news_item``'s broad handler swallows it, and the caller's whole
    upsert is discarded — the scraped ``actual`` included, which
    ``_fetch_ff_xml`` never re-derives because it does not parse ``<actual>``.
    The loss is also permanent: the guard sees ``new_key`` taken on every later
    refresh, so the stale row keeps the actual for good and the live row never
    gets one.
    """
    from sqlalchemy import false
    from sqlalchemy import select as real_select

    from booksmart.core.booksmart_data_models import NewsItemModel

    await _seed("2026-07-23|04:00|USD|fed speaks")
    await _seed("2026-07-23|18:00|USD|fed speaks")

    def _blind_guard(*args, **kwargs):
        stmt = real_select(*args, **kwargs)
        if args and args[0] is NewsItemModel.id:
            # The re-key guard, and only it: pretend new_key is still free.
            return stmt.where(false())
        return stmt

    with patch("booksmart.news.store.select", _blind_guard):
        won = await upsert_news_item(
            kind=KIND_ECON_EVENT,
            natural_key="2026-07-23|18:00|USD|fed speaks",
            title="Fed Speaks",
            source="forexfactory_xml",
            actual="55.2",
            update_on_conflict=True,
            supersedes_natural_key="2026-07-23|04:00|USD|fed speaks",
        )

    assert won is False
    rows = {r.natural_key: r for r in await _rows()}
    assert sorted(rows) == [
        "2026-07-23|04:00|USD|fed speaks",
        "2026-07-23|18:00|USD|fed speaks",
    ], "a failed re-key must not destroy either row"
    assert rows["2026-07-23|18:00|USD|fed speaks"].actual == "55.2", (
        "the collision must cost the re-key, not the write that carried the actual"
    )


# ── Upsert: what a later writer is NOT allowed to move ────────────────────────


async def test_provenance_and_identity_columns_are_never_rewritten(bd_session):
    """``_MUTABLE_FIELDS`` is the whole enforcement, and two docstrings lean on
    it: ``first_seen_by`` is the audit trail of which instance won the insert
    (meaningless if the losers overwrite it), and ``title``/``country``/``kind``
    are identity — an FF event whose name changed is a different event and gets
    its own row. A revised title still reaches readers through ``payload``,
    which both read paths prefer, so that compensation is pinned here too.
    """
    await _seed(first_seen_by="gc", country="USD", kind=KIND_ECON_EVENT)

    assert await upsert_news_item(
        kind=KIND_HEADLINE,
        natural_key="k1",
        title="ISM Services PMI (revised name)",
        source="some_other_source",
        country="EUR",
        first_seen_by="es",
        forecast="54.9",
        payload={"event_name": "ISM Services PMI (revised name)"},
        update_on_conflict=True,
    ) is False

    row = (await _rows())[0]
    assert row.first_seen_by == "gc", "a later writer must not claim the insert"
    assert row.source == "forexfactory_xml"
    assert row.title == "ISM Services PMI"
    assert row.country == "USD"
    assert row.kind == KIND_ECON_EVENT
    assert row.forecast == "54.9", "but a real revision must still land"
    assert row.payload["event_name"] == "ISM Services PMI (revised name)", (
        "the revised title reaches readers via payload — that is why the column "
        "is allowed to stay frozen"
    )


# ── Reader: econ events ───────────────────────────────────────────────────────


async def test_get_upcoming_returns_window_events_calendar_shaped(bd_session):
    ev = _event(90)  # 1.5h ahead — inside a 4h window
    key = econ_event_natural_key(ev)
    await upsert_news_item(
        kind=KIND_ECON_EVENT,
        natural_key=key,
        title=ev["event_name"],
        source="forexfactory",
        event_time=datetime.fromisoformat(f"{ev['event_date']}T{ev['event_time']}").replace(
            tzinfo=timezone.utc
        ),
        country=ev["country"],
        payload=ev,
    )

    reader = NewsStoreReader(holiday_source=_FakeHolidays())
    upcoming = await reader.get_upcoming(hours=4)
    assert len(upcoming) == 1
    got = upcoming[0]
    assert got["event_name"] == "CPI m/m"
    assert got["country"] == "USD"
    assert got["forecast"] == "0.3%"
    assert 0 <= got["minutes_until"] <= 240


async def test_get_upcoming_excludes_events_outside_window(bd_session):
    far = _event(60 * 10)  # 10h ahead — outside a 4h window
    await upsert_news_item(
        kind=KIND_ECON_EVENT,
        natural_key=econ_event_natural_key(far),
        title=far["event_name"],
        source="ff",
        event_time=datetime.fromisoformat(f"{far['event_date']}T{far['event_time']}").replace(
            tzinfo=timezone.utc
        ),
        payload=far,
    )
    reader = NewsStoreReader(holiday_source=_FakeHolidays())
    assert await reader.get_upcoming(hours=4) == []


async def test_get_upcoming_empty_when_store_down():
    from booksmart.core.booksmart_data import close_booksmart_data

    await close_booksmart_data()
    reader = NewsStoreReader(holiday_source=_FakeHolidays())
    assert await reader.get_upcoming(hours=4) == []


# ── Reader: headlines ─────────────────────────────────────────────────────────


async def test_fetch_and_get_breaking_news(bd_session):
    await upsert_news_item(
        kind=KIND_HEADLINE,
        natural_key="h1",
        title="Fed surprises with a cut",
        source="forexfactory",
        payload={"title": "Fed surprises with a cut", "category": "breaking"},
    )
    reader = NewsStoreReader(holiday_source=_FakeHolidays())
    assert reader.get_breaking_news() == []  # not loaded yet
    await reader.fetch_breaking_news()
    news = reader.get_breaking_news()
    assert len(news) == 1
    assert news[0]["title"] == "Fed surprises with a cut"


# ── Reader: holidays delegated + inert post surface ───────────────────────────


class _FakeHolidays:
    def get_holiday_today(self):
        return {"name": "Independence Day", "type": "CLOSED"}

    def get_holidays_in_range(self, start, end):
        return [{"name": "Independence Day", "date": "2026-07-03"}]

    def is_trading_restricted(self):
        return (True, "CME Closed: Independence Day")


async def test_holiday_methods_delegate(bd_session):
    reader = NewsStoreReader(holiday_source=_FakeHolidays())
    assert reader.get_holiday_today()["name"] == "Independence Day"
    assert reader.get_holidays_in_range(None, None)[0]["date"] == "2026-07-03"
    assert reader.is_trading_restricted() == (True, "CME Closed: Independence Day")


async def test_off_instance_inert_post_surface(bd_session):
    reader = NewsStoreReader(holiday_source=_FakeHolidays())
    assert reader.get_unposted_actual_events() == []
    assert await reader.daily_refresh() is None


def test_default_holiday_source_is_local_calendar():
    # No holiday_source injected → a local EconomicCalendar (deterministic, no network).
    reader = NewsStoreReader()
    from booksmart.news.calendar import EconomicCalendar

    assert isinstance(reader._holidays, EconomicCalendar)
