"""Window readers behind the chart's NEWS_STATE snapshot.

Separate from ``test_news_store.py``: that file pins the write path and the
calendar-consumer reader, these pin the two window readers the WebSocket
snapshot calls. The shapes differ on purpose -- the wire payload carries
``natural_key``, which the calendar shape drops.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from freezegun import freeze_time

from booksmart.news.store import (
    KIND_ECON_EVENT,
    KIND_HEADLINE,
    fetch_econ_events_between,
    fetch_headlines_between,
    news_window_snapshot,
    upsert_news_item,
)

T0 = datetime(2026, 8, 26, 12, 0, tzinfo=timezone.utc)


async def _econ(key: str, *, at: datetime, name: str = "Core PCE m/m", **kw) -> None:
    await upsert_news_item(
        kind=KIND_ECON_EVENT,
        natural_key=key,
        title=name,
        source="forexfactory_xml",
        event_time=at,
        country=kw.pop("country", "USD"),
        impact="3",
        **kw,
    )


async def _headline(key: str, *, at: datetime | None, fetched: datetime, title: str = "Fed cuts") -> None:
    await upsert_news_item(
        kind=KIND_HEADLINE,
        natural_key=key,
        title=title,
        source="forexfactory_news",
        event_time=at,
        fetched_at=fetched,
    )


# -- econ window --------------------------------------------------------------


async def test_econ_window_is_start_inclusive_end_exclusive(bd_session):
    await _econ("before", at=T0 - timedelta(seconds=1))
    await _econ("at-start", at=T0)
    await _econ("inside", at=T0 + timedelta(hours=1))
    await _econ("at-end", at=T0 + timedelta(hours=2))
    await _econ("after", at=T0 + timedelta(hours=3))

    rows = await fetch_econ_events_between(T0, T0 + timedelta(hours=2))

    assert [r["key"] for r in rows] == ["at-start", "inside"]


async def test_econ_window_orders_oldest_first(bd_session):
    await _econ("c", at=T0 + timedelta(hours=3))
    await _econ("a", at=T0 + timedelta(hours=1))
    await _econ("b", at=T0 + timedelta(hours=2))

    rows = await fetch_econ_events_between(T0, T0 + timedelta(hours=9))

    assert [r["key"] for r in rows] == ["a", "b", "c"]


async def test_econ_window_excludes_headlines(bd_session):
    await _econ("event", at=T0 + timedelta(minutes=5))
    await _headline("headline|https://x/1", at=T0 + timedelta(minutes=5), fetched=T0)

    rows = await fetch_econ_events_between(T0, T0 + timedelta(hours=1))

    assert [r["key"] for r in rows] == ["event"]


async def test_econ_window_skips_rows_with_no_event_time(bd_session):
    await _econ("timeless", at=None)
    await _econ("timed", at=T0 + timedelta(minutes=5))

    rows = await fetch_econ_events_between(T0, T0 + timedelta(hours=1))

    assert [r["key"] for r in rows] == ["timed"]


async def test_econ_payload_shape_is_exactly_the_wire_fields(bd_session):
    await _econ(
        "2026-08-26|16:30|USD|core pce price index m/m",
        at=T0,
        name="Core PCE Price Index m/m",
        forecast="0.1%",
        previous="0.2%",
        actual="0.3%",
    )

    (row,) = await fetch_econ_events_between(T0, T0 + timedelta(minutes=1))

    assert row == {
        "key": "2026-08-26|16:30|USD|core pce price index m/m",
        "name": "Core PCE Price Index m/m",
        "country": "USD",
        "ts": int(T0.timestamp()),
        "actual": "0.3%",
        "forecast": "0.1%",
        "previous": "0.2%",
        "impact": 3,
    }


async def test_econ_unreleased_event_carries_a_null_actual(bd_session):
    await _econ("pending", at=T0, forecast="0.1%", previous="0.2%")

    (row,) = await fetch_econ_events_between(T0, T0 + timedelta(minutes=1))

    assert row["actual"] is None
    assert row["forecast"] == "0.1%"


async def test_econ_reader_is_empty_when_the_store_is_degraded(bd_session):
    await _econ("event", at=T0)

    with patch("booksmart.news.store.bd_ready", return_value=False):
        rows = await fetch_econ_events_between(T0, T0 + timedelta(hours=1))

    assert rows == []


# -- headline window ----------------------------------------------------------


async def test_headline_window_orders_newest_first_and_caps(bd_session):
    for i in range(5):
        await _headline(
            f"headline|https://x/{i}",
            at=T0 + timedelta(minutes=i),
            fetched=T0,
            title=f"story {i}",
        )

    rows = await fetch_headlines_between(T0, T0 + timedelta(hours=1), limit=3)

    assert [r["title"] for r in rows] == ["story 4", "story 3", "story 2"]


async def test_headline_falls_back_to_fetched_at_when_undated(bd_session):
    # The scrape's ``date`` field is optional, so ``event_time`` is nullable for
    # a headline. Such a row must still place on the axis, at the fetch time.
    await _headline("headline|https://x/undated", at=None, fetched=T0 + timedelta(minutes=7))

    (row,) = await fetch_headlines_between(T0, T0 + timedelta(hours=1))

    assert row["ts"] == int((T0 + timedelta(minutes=7)).timestamp())


async def test_headline_window_is_start_inclusive_end_exclusive(bd_session):
    await _headline("headline|https://x/before", at=T0 - timedelta(seconds=1), fetched=T0)
    await _headline("headline|https://x/at-start", at=T0, fetched=T0)
    await _headline("headline|https://x/at-end", at=T0 + timedelta(hours=1), fetched=T0)

    rows = await fetch_headlines_between(T0, T0 + timedelta(hours=1))

    assert [r["key"] for r in rows] == ["headline|https://x/at-start"]


async def test_headline_window_excludes_econ_events(bd_session):
    await _econ("event", at=T0)
    await _headline("headline|https://x/1", at=T0, fetched=T0)

    rows = await fetch_headlines_between(T0, T0 + timedelta(hours=1))

    assert [r["key"] for r in rows] == ["headline|https://x/1"]


async def test_headline_payload_shape_is_exactly_the_wire_fields(bd_session):
    await _headline("headline|https://x/1", at=T0, fetched=T0, title="Fed holds rates")

    (row,) = await fetch_headlines_between(T0, T0 + timedelta(hours=1))

    assert row == {"key": "headline|https://x/1", "title": "Fed holds rates", "ts": int(T0.timestamp())}


async def test_headline_reader_is_empty_when_the_store_is_degraded(bd_session):
    await _headline("headline|https://x/1", at=T0, fetched=T0)

    with patch("booksmart.news.store.bd_ready", return_value=False):
        rows = await fetch_headlines_between(T0, T0 + timedelta(hours=1))

    assert rows == []


# -- the composed window the chart polls --------------------------------------


@freeze_time("2026-08-26 12:00:00")
async def test_window_spans_fourteen_days_back_and_a_day_ahead(bd_session):
    await _econ("too-old", at=T0 - timedelta(days=14, seconds=1))
    await _econ("oldest-kept", at=T0 - timedelta(days=14) + timedelta(seconds=1))
    await _econ("scheduled", at=T0 + timedelta(hours=23))
    await _econ("too-far-ahead", at=T0 + timedelta(hours=24, seconds=1))

    snap = await news_window_snapshot()

    assert [e["key"] for e in snap["events"]] == ["oldest-kept", "scheduled"]


@freeze_time("2026-08-26 12:00:00")
async def test_window_takes_headlines_only_up_to_now(bd_session):
    # A headline is something that HAS happened, so the lookahead is econ-only:
    # a future-dated headline row is a scrape artefact, not a scheduled event.
    await _headline("headline|https://x/past", at=T0 - timedelta(hours=1), fetched=T0)
    await _headline("headline|https://x/future", at=T0 + timedelta(hours=1), fetched=T0)

    snap = await news_window_snapshot()

    assert [h["key"] for h in snap["headlines"]] == ["headline|https://x/past"]


async def test_window_is_none_not_empty_when_the_store_is_degraded(bd_session):
    # None is "could not read", which the poller holds. An empty dict here would
    # be broadcast as "no news", wiping the layer on every client.
    await _econ("event", at=datetime.now(timezone.utc))

    with patch("booksmart.news.store.bd_ready", return_value=False):
        assert await news_window_snapshot() is None
