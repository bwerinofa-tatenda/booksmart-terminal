"""Medium USD releases are stored for the chart and reach no calendar surface (S41)."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, patch

from freezegun import freeze_time

from booksmart.news.calendar import EconomicCalendar
from booksmart.news.store import (
    KIND_ECON_EVENT,
    NewsStoreReader,
    fetch_econ_events_between,
    upsert_news_item,
)

DAY = "2026-10-06"
MIDNIGHT = datetime(2026, 10, 6, tzinfo=timezone.utc)
HIGH = "JOLTS Job Openings"
MEDIUM = "Trade Balance"


def _release(name: str, hhmm: str, *, impact: int, country: str = "USD") -> dict:
    return {
        "event_date": DAY,
        "event_time": hhmm,
        "event_name": name,
        "country": country,
        "impact": impact,
        "forecast": "1.0",
        "previous": "0.9",
        "actual": None,
        "url": "https://www.forexfactory.com/calendar/" + name.lower().replace(" ", "-"),
    }


FEED = [
    _release(MEDIUM, "12:30", impact=2),
    _release(HIGH, "14:00", impact=3),
    _release("Factory Orders m/m", "06:00", impact=2, country="EUR"),
    _release("Economic Optimism", "14:10", impact=1),
]
HIGH_URL = FEED[1]["url"]


async def _refreshed() -> EconomicCalendar:
    """A calendar that has read FEED. Not a broadcaster, so no check is scheduled."""
    cal = EconomicCalendar(news_broadcast=False)
    feed = AsyncMock(return_value=[dict(ev) for ev in FEED])
    with patch.object(cal, "_fetch_ff_xml", feed):
        await cal.daily_refresh()
    return cal


async def _wire() -> list[dict]:
    """The chart's rows for DAY, as the news snapshot reads them."""
    return await fetch_econ_events_between(MIDNIGHT, MIDNIGHT + timedelta(days=1))


async def _row(name: str, hhmm: str, impact: str | None) -> None:
    hour, minute = (int(part) for part in hhmm.split(":"))
    await upsert_news_item(
        kind=KIND_ECON_EVENT,
        natural_key=f"{DAY}|{hhmm}|USD|{name.lower()}",
        title=name,
        source="forexfactory_xml",
        event_time=MIDNIGHT.replace(hour=hour, minute=minute),
        country="USD",
        impact=impact,
    )


async def test_the_wire_row_carries_the_level_as_an_integer(bd_session):
    await _row(HIGH, "14:00", "3")
    await _row(MEDIUM, "12:30", "2")

    levels = {r["name"]: r.get("impact") for r in await _wire()}

    assert levels == {HIGH: 3, MEDIUM: 2}, (
        f"the chart reads each release's level off its wire row, as an integer; got {levels}"
    )


async def test_a_row_with_no_level_stays_on_the_wire_with_none(bd_session):
    await _row(HIGH, "14:00", None)

    rows = [(r["name"], r.get("impact", "no impact key")) for r in await _wire()]

    assert rows == [(HIGH, None)], (
        f"a row stored with no level must reach the chart with impact None; got {rows}"
    )


async def test_the_store_reader_leaves_a_medium_release_out_of_upcoming(bd_session):
    await _row(MEDIUM, "12:30", "2")
    await _row(HIGH, "14:00", "3")

    with freeze_time("2026-10-06 11:00:00"):
        got = [ev["event_name"] for ev in await NewsStoreReader().get_upcoming(hours=4)]

    assert got == [HIGH], (
        f"get_upcoming feeds the CAUTION line, which admits High releases only (S41); got {got}"
    )


async def test_the_store_reader_leaves_a_medium_release_out_of_today(bd_session):
    await _row(MEDIUM, "12:30", "2")
    await _row(HIGH, "14:00", "3")

    with freeze_time("2026-10-06 11:00:00"):
        got = [ev["event_name"] for ev in await NewsStoreReader().get_today()]

    assert got == [HIGH], (
        f"get_today feeds the brief context, which admits High releases only (S41); got {got}"
    )


async def test_a_refresh_stores_a_medium_usd_release_beside_the_high_one(bd_session):
    with freeze_time("2026-10-06 05:00:00"):
        await _refreshed()

    levels = {r["name"]: r.get("impact") for r in await _wire()}

    assert levels == {HIGH: 3, MEDIUM: 2}, (
        "a refresh stores High releases and Medium USD releases, and neither a Medium release "
        f"of another currency nor a Low one; the chart's rows were {levels}"
    )


async def test_a_medium_release_reaches_no_calendar_surface(bd_session):
    with freeze_time("2026-10-06 11:00:00"):
        cal = await _refreshed()
        upcoming = [ev["event_name"] for ev in await cal.get_upcoming(hours=4)]
        today = [ev["event_name"] for ev in await cal.get_today()]

    assert upcoming == [HIGH], f"get_upcoming admits High releases only (S41); got {upcoming}"
    assert today == [HIGH], f"get_today admits High releases only (S41); got {today}"


async def test_a_sweep_checks_and_posts_the_high_release_only(bd_session):
    posted = AsyncMock()
    page = AsyncMock(return_value={"actual": "1.1", "forecast": "1.0", "previous": "0.9"})
    with freeze_time("2026-10-06 15:00:00"):
        cal = await _refreshed()
        cal.set_actual_available_callback(posted)
        with patch.object(cal, "_scrape_event_page", page):
            await cal.sweep_actuals_for_day(DAY)

    requested = [call.args[0] for call in page.await_args_list]
    names = [call.args[0]["event_name"] for call in posted.await_args_list]
    assert requested == [HIGH_URL], (
        f"a sweep requests a page for High releases only (S41); it requested {requested}"
    )
    assert names == [HIGH], f"only a High release's actual is posted (S41); posted {names}"
