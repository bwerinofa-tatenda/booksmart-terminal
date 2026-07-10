"""Tests for the DB-backed news/econ store (WP5).

Exercises the insert-wins upsert and the store-backed calendar-consumer reader
on the in-memory sqlite ``bd_session`` backend.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from booksmart.news.store import (
    KIND_ECON_EVENT,
    KIND_HEADLINE,
    NewsStoreReader,
    econ_event_natural_key,
    upsert_news_item,
)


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
