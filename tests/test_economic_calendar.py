"""Tests for EconomicCalendar — Forex Factory XML feed integration."""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from textwrap import dedent
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest
from bs4 import BeautifulSoup
from freezegun import freeze_time

from booksmart.news.calendar import EconomicCalendar

# ── Sample FF XML fixture ─────────────────────────────────────────────────

SAMPLE_FF_XML = b"""\
<?xml version="1.0" encoding="windows-1252"?>
<weeklyevents>
    <event>
        <title>ISM Services PMI</title>
        <country>USD</country>
        <date><![CDATA[04-06-2026]]></date>
        <time><![CDATA[2:00pm]]></time>
        <impact><![CDATA[High]]></impact>
        <forecast><![CDATA[54.8]]></forecast>
        <previous><![CDATA[56.1]]></previous>
        <url><![CDATA[https://www.forexfactory.com/calendar/253-us-ism-services-pmi]]></url>
    </event>
    <event>
        <title>Core PCE Price Index m/m</title>
        <country>USD</country>
        <date><![CDATA[04-09-2026]]></date>
        <time><![CDATA[12:30pm]]></time>
        <impact><![CDATA[High]]></impact>
        <forecast><![CDATA[0.4%]]></forecast>
        <previous><![CDATA[0.4%]]></previous>
        <url><![CDATA[https://www.forexfactory.com/calendar/85-us-core-pce-price-index-mm]]></url>
    </event>
    <event>
        <title>Spanish Unemployment Change</title>
        <country>EUR</country>
        <date><![CDATA[04-06-2026]]></date>
        <time><![CDATA[7:00am]]></time>
        <impact><![CDATA[Low]]></impact>
        <forecast><![CDATA[10.3K]]></forecast>
        <previous><![CDATA[3.6K]]></previous>
        <url><![CDATA[https://www.forexfactory.com/calendar/561-sp-unemployment-change]]></url>
    </event>
    <event>
        <title>Bank Holiday</title>
        <country>GBP</country>
        <date><![CDATA[04-06-2026]]></date>
        <time><![CDATA[7:00am]]></time>
        <impact><![CDATA[Holiday]]></impact>
        <forecast />
        <previous />
        <url><![CDATA[https://www.forexfactory.com/calendar/390-uk-bank-holiday]]></url>
    </event>
    <event>
        <title>OPEC-JMMC Meetings</title>
        <country>All</country>
        <date><![CDATA[04-05-2026]]></date>
        <time><![CDATA[All Day]]></time>
        <impact><![CDATA[High]]></impact>
        <forecast />
        <previous />
        <url><![CDATA[https://www.forexfactory.com/calendar/798-opec-jmmc-meetings]]></url>
    </event>
</weeklyevents>
"""


def _mock_http_response(*, text: str, status_code: int = 200) -> MagicMock:
    resp = MagicMock()
    resp.status_code = status_code
    resp.text = text
    resp.content = text.encode("utf-8")
    resp.raise_for_status = MagicMock()
    return resp


async def _news_rows():
    """Every ``news_items`` row currently in the (sqlite) test store."""
    from sqlalchemy import select

    from booksmart.core.booksmart_data import get_bd_session
    from booksmart.core.booksmart_data_models import NewsItemModel

    async with get_bd_session() as db:
        return (await db.execute(select(NewsItemModel))).scalars().all()


def _news_story_html(*, description: str, published: str) -> str:
    return dedent(
        f"""
        <html>
          <head>
            <meta name="description" content="{description}" />
          </head>
          <body>
            <time>{published}</time>
            <p>{description}</p>
          </body>
        </html>
        """
    )


# The fixtures below date their stories relatively ("2 hr ago"), and
# `fetch_breaking_news` keeps same-UTC-day stories only (calendar.py:1485). Against
# the wall clock that makes the whole class fail during the first hours of any UTC
# day — a "2 hr ago" story resolves to yesterday at 00:53 UTC and is dropped, which
# is exactly how this surfaced (2026-07-29 00:53 UTC: only the 45-min story
# survived). Noon leaves room for every relative age used here while keeping the
# "2 days ago" case genuinely stale.
@freeze_time("2026-07-29 12:00:00")
class TestBreakingNewsFiltering:
    async def test_fetch_breaking_news_uses_breaking_plus_latest_with_scope_filters(self):
        cal = EconomicCalendar()

        news_page = dedent(
            """
            <html><body>
              <h2>Breaking News / Most Viewed 12H</h2>
              <a href="/news/100-fed-signals-policy-shift-amid-oil-supply-risk">
                Fed signals policy shift amid oil supply risk
              </a>
              <a href="/news/101-china-central-bank-guides-credit-policy">
                China central bank guides credit policy as growth outlook weakens
              </a>

              <h2>News / Latest Stories</h2>
              <a href="/news/101-china-central-bank-guides-credit-policy">
                China central bank guides credit policy as growth outlook weakens
              </a>
              <a href="/news/102-boj-warns-crude-oil-shock-could-hit-growth-outlook">
                BoJ warns crude oil shock could hit growth outlook
              </a>
              <a href="/news/103-local-sports-team-wins-championship-again">
                Local sports team wins championship again
              </a>

              <h2>Entertainment News / Latest Stories</h2>
              <a href="/news/104-fed-chair-appears-in-documentary-series">
                Fed chair appears in documentary series
              </a>
            </body></html>
            """
        )

        responses = {
            cal.FF_NEWS_URL: _mock_http_response(text=news_page),
            "https://www.forexfactory.com/news/100-fed-signals-policy-shift-amid-oil-supply-risk": _mock_http_response(
                text=_news_story_html(
                    description=(
                        "US Fed signals emergency monetary policy response as crude oil "
                        "supply risk raises volatility."
                    ),
                    published="45 min ago",
                )
            ),
            "https://www.forexfactory.com/news/101-china-central-bank-guides-credit-policy": _mock_http_response(
                text=_news_story_html(
                    description=(
                        "China PBOC and fiscal policy guidance aims to stabilise growth outlook."
                    ),
                    published="2 hr ago",
                )
            ),
            "https://www.forexfactory.com/news/102-boj-warns-crude-oil-shock-could-hit-growth-outlook": _mock_http_response(
                text=_news_story_html(
                    description=(
                        "BoJ warns crude oil shock may slow Japan growth and inflation outlook."
                    ),
                    published="1 hr ago",
                )
            ),
            "https://www.forexfactory.com/news/103-local-sports-team-wins-championship-again": _mock_http_response(
                text=_news_story_html(
                    description="Regional sports headline with no macro market relevance.",
                    published="20 min ago",
                )
            ),
        }

        async def _get(url, headers=None):
            return responses[url]

        with patch("httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.get = AsyncMock(side_effect=_get)
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_client_cls.return_value = mock_client

            await cal.fetch_breaking_news()

        headlines = cal.get_breaking_news()
        titles = [item["title"] for item in headlines]

        assert "Fed signals policy shift amid oil supply risk" in titles
        assert "China central bank guides credit policy as growth outlook weakens" in titles
        assert "BoJ warns crude oil shock could hit growth outlook" in titles
        assert "Local sports team wins championship again" not in titles
        assert "Fed chair appears in documentary series" not in titles

        # Deduped across breaking + latest
        assert titles.count("China central bank guides credit policy as growth outlook weakens") == 1

        sections = {item.get("source_section") for item in headlines}
        assert "breaking" in sections
        assert "latest" in sections

    async def test_fetch_breaking_news_keeps_same_day_only(self):
        cal = EconomicCalendar()

        news_page = dedent(
            """
            <html><body>
              <h2>Breaking News / Most Viewed 12H</h2>
              <a href="/news/201-us-treasury-yields-rise-on-fiscal-risk">
                US treasury yields rise on fiscal risk
              </a>
              <a href="/news/202-boj-oil-price-shock-warning">
                BoJ oil price shock warning on inflation outlook
              </a>
            </body></html>
            """
        )

        responses = {
            cal.FF_NEWS_URL: _mock_http_response(text=news_page),
            "https://www.forexfactory.com/news/201-us-treasury-yields-rise-on-fiscal-risk": _mock_http_response(
                text=_news_story_html(
                    description="US fiscal policy shock drives treasury yield volatility.",
                    published="2 days ago",
                )
            ),
            "https://www.forexfactory.com/news/202-boj-oil-price-shock-warning": _mock_http_response(
                text=_news_story_html(
                    description="Japan central bank warns oil shock could alter policy path.",
                    published="30 min ago",
                )
            ),
        }

        async def _get(url, headers=None):
            return responses[url]

        with patch("httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.get = AsyncMock(side_effect=_get)
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_client_cls.return_value = mock_client

            await cal.fetch_breaking_news()

        headlines = cal.get_breaking_news()
        titles = [item["title"] for item in headlines]
        assert "BoJ oil price shock warning on inflation outlook" in titles
        assert "US treasury yields rise on fiscal risk" not in titles

    async def test_fetch_breaking_news_latest_requires_high_impact_or_stronger_signal(self):
        cal = EconomicCalendar()

        news_page = dedent(
            """
            <html><body>
              <h2>News / Latest Stories</h2>
              <a class="impact-high" href="/news/301-china-policy-note">
                China policy note
              </a>
              <a href="/news/302-japan-policy-note">
                Japan policy note
              </a>
            </body></html>
            """
        )

        responses = {
            cal.FF_NEWS_URL: _mock_http_response(text=news_page),
            "https://www.forexfactory.com/news/301-china-policy-note": _mock_http_response(
                text=_news_story_html(
                    description="China policy update.",
                    published="10 min ago",
                )
            ),
            "https://www.forexfactory.com/news/302-japan-policy-note": _mock_http_response(
                text=_news_story_html(
                    description="Japan policy update.",
                    published="8 min ago",
                )
            ),
        }

        async def _get(url, headers=None):
            return responses[url]

        with patch("httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.get = AsyncMock(side_effect=_get)
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_client_cls.return_value = mock_client

            await cal.fetch_breaking_news()

        headlines = cal.get_breaking_news()
        titles = [item["title"] for item in headlines]
        assert "China policy note" in titles
        assert "Japan policy note" not in titles


# ── Time conversion tests ─────────────────────────────────────────────────


class TestFFToUTC:
    """The feed's date and time are UTC wall times, in summer and in winter."""

    def test_standard_pm_time(self):
        """2:00pm on Apr 6, 2026 is 14:00 UTC."""
        result = EconomicCalendar._ff_to_utc("04-06-2026", "2:00pm")
        assert result is not None
        assert result.tzinfo == timezone.utc
        assert result.hour == 14
        assert result.minute == 0

    def test_standard_am_time(self):
        """7:00am on Apr 6, 2026 is 07:00 UTC."""
        result = EconomicCalendar._ff_to_utc("04-06-2026", "7:00am")
        assert result is not None
        assert result.hour == 7
        assert result.minute == 0

    def test_12pm_noon(self):
        """12:30pm is 12:30 UTC."""
        result = EconomicCalendar._ff_to_utc("04-09-2026", "12:30pm")
        assert result is not None
        assert result.hour == 12
        assert result.minute == 30

    def test_12am_midnight(self):
        """12:00am is 00:00 UTC on the feed's own date."""
        result = EconomicCalendar._ff_to_utc("04-06-2026", "12:00am")
        assert result == datetime(2026, 4, 6, 0, 0, tzinfo=timezone.utc)

    def test_all_day_event(self):
        """'All Day' is stored at midnight UTC of the feed's date."""
        result = EconomicCalendar._ff_to_utc("04-05-2026", "All Day")
        assert result == datetime(2026, 4, 5, 0, 0, tzinfo=timezone.utc)

    def test_tentative_time(self):
        """'Tentative' is stored at midnight UTC of the feed's date."""
        result = EconomicCalendar._ff_to_utc("04-05-2026", "Tentative")
        assert result == datetime(2026, 4, 5, 0, 0, tzinfo=timezone.utc)

    def test_empty_time(self):
        """A blank time is stored at midnight UTC of the feed's date."""
        result = EconomicCalendar._ff_to_utc("04-05-2026", "")
        assert result == datetime(2026, 4, 5, 0, 0, tzinfo=timezone.utc)

    def test_unreadable_time(self):
        """A time that isn't h:MMam or h:MMpm is stored at midnight UTC too."""
        result = EconomicCalendar._ff_to_utc("04-05-2026", "after the close")
        assert result == datetime(2026, 4, 5, 0, 0, tzinfo=timezone.utc)

    def test_invalid_date(self):
        """Invalid date format returns None."""
        result = EconomicCalendar._ff_to_utc("2026-04-05", "2:00pm")
        assert result is None

    def test_winter_time_offset(self):
        """Jan 15 is in New York's winter time, and 2:00pm is still 14:00 UTC."""
        result = EconomicCalendar._ff_to_utc("01-15-2026", "2:00pm")
        assert result is not None
        assert result.hour == 14
        assert result.minute == 0


# ── XML parsing tests ─────────────────────────────────────────────────────


class TestFetchFFXMLRetry:
    """Bounded retry on the FF XML feed (bug register S27).

    Three product processes share this one rate-limited endpoint. A 429 used to
    cost a FULL DAY of calendar data: ``daily_refresh`` swallows the exception
    and nothing re-fetches until the next daily cron, so the instance ran on an
    empty calendar until tomorrow. This was observed live on 2026-07-25 — all
    three containers booted together, fired within 320 ms, and the third was
    rejected.
    """

    @pytest.fixture
    def calendar(self):
        return EconomicCalendar()

    @staticmethod
    def _patch_client(responses):
        """Serve `responses` in order from a patched httpx.AsyncClient."""
        client = AsyncMock()
        client.get = AsyncMock(side_effect=responses)
        client.__aenter__ = AsyncMock(return_value=client)
        client.__aexit__ = AsyncMock(return_value=False)
        cls = patch("httpx.AsyncClient")
        return cls, client

    async def test_429_then_success_recovers(self, calendar):
        """A transient 429 must NOT cost the whole day — retry and succeed."""
        ok = _mock_http_response(text=SAMPLE_FF_XML.decode("utf-8"))
        rate_limited = _mock_http_response(text="", status_code=429)
        cls, client = self._patch_client([rate_limited, ok])

        with cls as mock_cls, patch("asyncio.sleep", new=AsyncMock()) as slept:
            mock_cls.return_value = client
            events = await calendar._fetch_ff_xml()

        assert events, "retry should have recovered the calendar"
        assert client.get.await_count == 2
        slept.assert_awaited()  # backed off rather than hammering

    async def test_404_is_not_retried(self, calendar):
        """Only 429/5xx are transient. Retrying a 404 just triples the load
        that caused the problem, and it will never succeed."""
        missing = _mock_http_response(text="", status_code=404)
        missing.raise_for_status = MagicMock(side_effect=httpx.HTTPStatusError(
            "404", request=MagicMock(), response=missing
        ))
        cls, client = self._patch_client([missing, missing, missing])

        with cls as mock_cls, patch("asyncio.sleep", new=AsyncMock()):
            mock_cls.return_value = client
            with pytest.raises(httpx.HTTPStatusError):
                await calendar._fetch_ff_xml()

        assert client.get.await_count == 1, "404 must not be retried"

    async def test_retry_is_bounded(self, calendar):
        """A persistently rate-limited endpoint must give up, not loop."""
        rate_limited = _mock_http_response(text="", status_code=429)
        rate_limited.raise_for_status = MagicMock(side_effect=httpx.HTTPStatusError(
            "429", request=MagicMock(), response=rate_limited
        ))
        cls, client = self._patch_client([rate_limited] * 10)

        with cls as mock_cls, patch("asyncio.sleep", new=AsyncMock()):
            mock_cls.return_value = client
            with pytest.raises(httpx.HTTPStatusError):
                await calendar._fetch_ff_xml()

        assert client.get.await_count == 3, "expected initial try + 2 retries"


class TestFetchFFXML:
    """Test FF XML feed parsing."""

    @pytest.fixture
    def calendar(self):
        return EconomicCalendar()

    async def test_parse_xml_events(self, calendar):
        """XML events are parsed into normalised dicts."""
        mock_resp = MagicMock()
        mock_resp.content = SAMPLE_FF_XML
        mock_resp.status_code = 200
        mock_resp.raise_for_status = MagicMock()

        with patch("httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.get = AsyncMock(return_value=mock_resp)
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_client_cls.return_value = mock_client

            events = await calendar._fetch_ff_xml()

        assert len(events) == 5

        # Check ISM Services PMI
        ism = [e for e in events if e["event_name"] == "ISM Services PMI"][0]
        assert ism["country"] == "USD"
        assert ism["impact"] == 3
        assert ism["forecast"] == "54.8"
        assert ism["previous"] == "56.1"
        assert ism["actual"] is None
        assert ism["url"] == "https://www.forexfactory.com/calendar/253-us-ism-services-pmi"

    async def test_impact_mapping(self, calendar):
        """Impact strings are mapped to numeric values."""
        mock_resp = MagicMock()
        mock_resp.content = SAMPLE_FF_XML
        mock_resp.status_code = 200
        mock_resp.raise_for_status = MagicMock()

        with patch("httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.get = AsyncMock(return_value=mock_resp)
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_client_cls.return_value = mock_client

            events = await calendar._fetch_ff_xml()

        impacts = {e["event_name"]: e["impact"] for e in events}
        assert impacts["ISM Services PMI"] == 3  # High
        assert impacts["Spanish Unemployment Change"] == 1  # Low
        assert impacts["Bank Holiday"] == 0  # Holiday

    async def test_daily_refresh_filters_high_impact(self, calendar):
        """daily_refresh only keeps high-impact events from target countries."""
        mock_resp = MagicMock()
        mock_resp.content = SAMPLE_FF_XML
        mock_resp.status_code = 200
        mock_resp.raise_for_status = MagicMock()

        with patch("httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.get = AsyncMock(return_value=mock_resp)
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_client_cls.return_value = mock_client

            await calendar.daily_refresh()

        # Only High impact + USD should remain
        # ISM (USD, High), Core PCE (USD, High)
        names = [e["event_name"] for e in calendar._events]
        assert "ISM Services PMI" in names
        assert "Core PCE Price Index m/m" in names
        # Low impact should be filtered out
        assert "Spanish Unemployment Change" not in names
        # Holiday should be filtered out (impact 0)
        assert "Bank Holiday" not in names
        # "All" country not in COUNTRIES set
        assert "OPEC-JMMC Meetings" not in names
        # Exactly 2 USD high-impact events
        assert len(calendar._events) == 2


# ── Actual check retry logic tests ────────────────────────────────────────


class TestActualCheckRetry:
    """Test the actual-check retry and timeout logic."""

    @pytest.fixture
    def calendar(self):
        cal = EconomicCalendar()
        cal._events.append(
            {
                "event_date": "2026-04-06",
                "event_time": "18:00",
                "event_name": "ISM Services PMI",
                "country": "USD",
                "impact": 3,
                "forecast": "54.8",
                "previous": "56.1",
                "actual": None,
                "url": "https://www.forexfactory.com/calendar/253-us-ism-services-pmi",
            }
        )
        return cal

    async def test_an_actual_check_never_refetches_the_xml_feed(self, calendar):
        """The dead "primary, cheap" XML re-fetch is gone — pin that it stays gone.

        It was described as the fast path with the page scrape as its fallback,
        but ``_fetch_ff_xml`` hardcodes ``"actual": None`` and never parses an
        ``<actual>`` node, so it returned one on no call ever made. Its only
        effect was a GET of the per-IP rate-limited ``FF_XML_URL`` per attempt
        per event — and on a 429 that call sleeps 60 s then 300 s *before* the
        scrape it was meant to save.

        Restoring the block fails this test, which is the point: it was the
        predecessor test (``test_actual_found_via_xml_refetch``) that hid it —
        its name claimed the XML path worked, its own comment admitted it did
        not, and it ended on ``assert len(...) >= 0``, which is true of every
        list there has ever been.
        """
        event_key = calendar._event_key(calendar._events[0])
        calendar._pending_checks[event_key] = datetime.now(timezone.utc)

        with patch.object(
            calendar, "_fetch_ff_xml", new_callable=AsyncMock
        ) as xml, patch.object(
            calendar, "_scrape_event_page", new_callable=AsyncMock
        ) as scrape:
            scrape.return_value = {"actual": "55.2", "forecast": None, "previous": None}
            await calendar._check_single_actual(event_key, attempt=1)

        xml.assert_not_awaited()
        scrape.assert_awaited_once_with(
            calendar._events[0]["url"], date(2026, 4, 6)
        )
        assert calendar._events[0]["actual"] == "55.2"

    async def test_a_check_that_finds_nothing_still_makes_exactly_one_request(self, calendar):
        """The no-actual-yet path is the common one — it retries ~6× per event.

        Pinning the request count here is what keeps the S27 exposure bounded:
        one GET per attempt, not two, and none of them to the shared weekly feed.
        """
        event_key = calendar._event_key(calendar._events[0])
        calendar._pending_checks[event_key] = datetime.now(timezone.utc)

        with patch.object(
            calendar, "_fetch_ff_xml", new_callable=AsyncMock
        ) as xml, patch.object(
            calendar, "_scrape_event_page", new_callable=AsyncMock, return_value=None
        ) as scrape:
            await calendar._check_single_actual(event_key, attempt=1)

        assert xml.await_count == 0
        assert scrape.await_count == 1
        # Not found ⇒ still pending, and a retry was scheduled.
        assert event_key in calendar._pending_checks
        assert len(calendar._check_tasks) == 1
        for task in list(calendar._check_tasks):
            task.cancel()

    async def test_timeout_after_20_minutes(self, calendar):
        """After 20 min with no actual, check gives up."""
        event_key = calendar._event_key(calendar._events[0])
        calendar._pending_checks[event_key] = datetime.now(timezone.utc) - timedelta(minutes=25)

        mock_resp = MagicMock()
        mock_resp.content = SAMPLE_FF_XML
        mock_resp.status_code = 200
        mock_resp.raise_for_status = MagicMock()

        with patch("httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.get = AsyncMock(return_value=mock_resp)
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_client_cls.return_value = mock_client

            with patch.object(calendar, "_scrape_event_page", return_value=None):
                await calendar._check_single_actual(event_key, attempt=5)

        # Should have been removed from pending
        assert event_key not in calendar._pending_checks

    async def test_actual_found_via_page_scrape(self, calendar):
        """When XML has no actual but page scrape does, it updates the event."""
        event_key = calendar._event_key(calendar._events[0])
        calendar._pending_checks[event_key] = datetime.now(timezone.utc)

        mock_resp = MagicMock()
        mock_resp.content = SAMPLE_FF_XML
        mock_resp.status_code = 200
        mock_resp.raise_for_status = MagicMock()

        scraped = {"actual": "55.2", "forecast": "54.8", "previous": "56.1"}

        with patch("httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.get = AsyncMock(return_value=mock_resp)
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_client_cls.return_value = mock_client

            with patch.object(calendar, "_scrape_event_page", return_value=scraped):
                await calendar._check_single_actual(event_key, attempt=1)

        # Actual should be recorded
        assert calendar._events[0]["actual"] == "55.2"
        assert event_key not in calendar._pending_checks


# ── Constructor tests ─────────────────────────────────────────────────────


class TestConstructor:
    """Test that EconomicCalendar no longer requires api_key."""

    def test_no_args_required(self):
        cal = EconomicCalendar()
        assert not hasattr(cal, "api_key")

    def test_holidays_initialized(self):
        cal = EconomicCalendar()
        assert len(cal._holidays) > 0


# ── Event key and time parsing tests ──────────────────────────────────────


class TestEventKeyAndParsing:
    def test_event_key_structure(self):
        ev = {
            "event_date": "2026-04-06",
            "event_time": "18:00",
            "event_name": "ISM Services PMI",
            "country": "USD",
        }
        key = EconomicCalendar._event_key(ev)
        assert key == ("2026-04-06", "18:00", "USD", "ism services pmi")

    def test_event_key_missing_fields(self):
        assert EconomicCalendar._event_key({"event_date": "2026-04-06"}) is None

    def test_parse_event_time_utc(self):
        ev = {"event_date": "2026-04-06", "event_time": "18:00"}
        dt = EconomicCalendar._parse_event_time(ev)
        assert dt is not None
        assert dt.hour == 18
        assert dt.tzinfo == timezone.utc


class TestCalendarStatePersistence:
    def test_weekly_posted_state_survives_restart(self, tmp_path):
        state_file = tmp_path / "calendar_state.json"
        cal = EconomicCalendar(state_file=str(state_file))

        week_key = "2026-W18"
        assert not cal.has_weekly_posted(week_key)
        cal.mark_weekly_posted(week_key)
        assert cal.has_weekly_posted(week_key)

        reloaded = EconomicCalendar(state_file=str(state_file))
        assert reloaded.has_weekly_posted(week_key)

    def test_actual_posted_state_survives_restart(self, tmp_path):
        state_file = tmp_path / "calendar_state.json"
        event = {
            "event_date": "2026-04-06",
            "event_time": "18:00",
            "event_name": "ISM Services PMI",
            "country": "USD",
            "actual": "55.2",
        }

        cal = EconomicCalendar(state_file=str(state_file))
        assert cal.mark_actual_posted(event) is True
        assert cal.is_actual_posted(event) is True

        reloaded = EconomicCalendar(state_file=str(state_file))
        assert reloaded.is_actual_posted(event) is True


class TestActualPostingHelpers:
    async def test_get_unposted_actual_events_excludes_already_posted(self):
        cal = EconomicCalendar()
        posted = {
            "event_date": "2026-04-06",
            "event_time": "18:00",
            "event_name": "ISM Services PMI",
            "country": "USD",
            "actual": "55.2",
        }
        pending = {
            "event_date": "2026-04-09",
            "event_time": "12:30",
            "event_name": "Core PCE Price Index m/m",
            "country": "USD",
            "actual": "0.5%",
        }
        cal._events.append(dict(posted))
        cal._events.append(dict(pending))
        cal.mark_actual_posted(posted)

        unposted = cal.get_unposted_actual_events()

        assert len(unposted) == 1
        assert unposted[0]["event_name"] == "Core PCE Price Index m/m"

    async def test_actual_callback_is_invoked_when_actual_found(self):
        cal = EconomicCalendar()
        cal._events.append(
            {
                "event_date": "2026-04-06",
                "event_time": "18:00",
                "event_name": "ISM Services PMI",
                "country": "USD",
                "impact": 3,
                "forecast": "54.8",
                "previous": "56.1",
                "actual": None,
                "url": "https://www.forexfactory.com/calendar/253-us-ism-services-pmi",
            }
        )
        callback = AsyncMock()
        cal.set_actual_available_callback(callback)
        event_key = cal._event_key(cal._events[0])
        assert event_key is not None
        cal._pending_checks[event_key] = datetime.now(timezone.utc)

        mock_resp = MagicMock()
        mock_resp.content = SAMPLE_FF_XML
        mock_resp.status_code = 200
        mock_resp.raise_for_status = MagicMock()

        with patch("httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.get = AsyncMock(return_value=mock_resp)
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_client_cls.return_value = mock_client

            with patch.object(
                cal,
                "_scrape_event_page",
                return_value={"actual": "55.2", "forecast": "54.8", "previous": "56.1"},
            ):
                await cal._check_single_actual(event_key, attempt=1)

        callback.assert_awaited_once()

    async def test_sweep_actuals_for_day_checks_only_matching_day(self):
        cal = EconomicCalendar()
        cal._events.append(
            {
                "event_date": "2026-04-06",
                "event_time": "18:00",
                "event_name": "ISM Services PMI",
                "country": "USD",
                "actual": None,
            }
        )
        cal._events.append(
            {
                "event_date": "2026-04-07",
                "event_time": "12:30",
                "event_name": "Core PCE Price Index m/m",
                "country": "USD",
                "actual": None,
            }
        )

        with patch.object(cal, "_check_single_actual", new_callable=AsyncMock) as checker:
            checked = await cal.sweep_actuals_for_day("2026-04-06")

        assert checked == 1
        checker.assert_awaited_once()


class TestCalendarPersistsToNewsStore:
    """S05: the shared ``news_items`` store must actually be written.

    ``news/store.py:upsert_news_item`` was fully implemented, fully tested, and
    had ZERO production callers — so ``news_items`` sat at 0 rows forever and
    every read surface over it silently returned nothing. The defect was a
    missing CALL, which is why no unit test caught it: the writer's own tests
    passed the whole time. This pins the call site.
    """

    @pytest.fixture
    def calendar(self):
        return EconomicCalendar()

    async def _refresh_with(self, calendar, upsert):
        resp = _mock_http_response(text=SAMPLE_FF_XML.decode("utf-8"))
        client = AsyncMock()
        client.get = AsyncMock(return_value=resp)
        client.__aenter__ = AsyncMock(return_value=client)
        client.__aexit__ = AsyncMock(return_value=False)
        with patch("httpx.AsyncClient") as cls, \
                patch("booksmart.news.store.upsert_news_item", new=upsert):
            cls.return_value = client
            await calendar.daily_refresh()

    async def test_daily_refresh_writes_every_high_impact_event(self, calendar):
        upsert = AsyncMock(return_value=True)
        await self._refresh_with(calendar, upsert)

        assert upsert.await_count == len(calendar._events) > 0
        kinds = {c.kwargs["kind"] for c in upsert.await_args_list}
        assert kinds == {"econ_event"}
        # natural_key drives ON CONFLICT DO NOTHING, so it must be present and
        # distinct per event or instances would collide on one row.
        keys = [c.kwargs["natural_key"] for c in upsert.await_args_list]
        assert all(keys) and len(set(keys)) == len(keys)

        for call, ev in zip(upsert.await_args_list, calendar._events, strict=True):
            kw = call.kwargs
            # event_time is NOT optional: both reader queries filter on
            # `event_time IS NOT NULL`, so writing None here reproduces S05
            # exactly — rows present, none of them readable.
            assert kw["event_time"] is not None
            assert kw["title"] == ev["event_name"]
            # The FULL event dict. _row_to_event prefers `payload` whenever it
            # is a non-empty dict, so a fragment silently wins that branch and
            # every read-back loses name/country/impact/times.
            assert kw["payload"] == ev

    async def test_persisted_event_reads_back_with_the_full_shape(
        self, calendar, bd_session
    ):
        """End-to-end: persist → NewsStoreReader. The row must be READABLE.

        Write-side mocks cannot catch a bad payload — they assert what we passed,
        not what comes back. This goes through the real store and the real reader,
        which is the only place the payload-preference branch is exercised.
        """
        from booksmart.news.store import NewsStoreReader

        dt = datetime.now(timezone.utc) + timedelta(minutes=90)
        ev = {
            "event_date": dt.date().isoformat(),
            "event_time": dt.strftime("%H:%M"),
            "event_name": "CPI m/m",
            "country": "USD",
            "impact": 3,
            "forecast": "0.3%",
            "previous": "0.2%",
            "actual": None,
            "url": "https://www.forexfactory.com/calendar/85-us-cpi",
        }
        assert await calendar._persist_events([ev]) == 1

        got = await NewsStoreReader().get_upcoming(hours=4)
        assert len(got) == 1
        assert got[0]["event_name"] == "CPI m/m"
        assert got[0]["country"] == "USD"
        assert got[0]["impact"] == 3
        assert got[0]["forecast"] == "0.3%"
        assert got[0]["previous"] == "0.2%"
        assert 80 <= got[0]["minutes_until"] <= 90

    async def test_persist_records_which_instance_won_the_insert(
        self, bd_session
    ):
        """``first_seen_by`` is the audit trail for insert-wins arbitration."""
        from sqlalchemy import select

        from booksmart.core.booksmart_data import get_bd_session
        from booksmart.core.booksmart_data_models import NewsItemModel

        cal = EconomicCalendar(product="ES")
        dt = datetime.now(timezone.utc) + timedelta(minutes=30)
        await cal._persist_events([{
            "event_date": dt.date().isoformat(),
            "event_time": dt.strftime("%H:%M"),
            "event_name": "NFP",
            "country": "USD",
            "impact": 3,
        }])

        async with get_bd_session() as db:
            rows = (await db.execute(select(NewsItemModel))).scalars().all()
        assert [r.first_seen_by for r in rows] == ["ES"]

    async def test_one_failing_event_does_not_abort_the_rest(self, calendar):
        """The try/except sits INSIDE the loop on purpose — per-event isolation."""
        events = [
            {
                "event_date": "2026-07-30",
                "event_time": f"1{n}:00",
                "event_name": f"Event {n}",
                "country": "USD",
                "impact": 3,
            }
            for n in range(3)
        ]
        seen: list[str] = []

        async def flaky(**kw):
            seen.append(kw["natural_key"])
            if len(seen) == 2:
                raise RuntimeError("transient db error")
            return True

        with patch("booksmart.news.store.upsert_news_item", new=flaky):
            assert await calendar._persist_events(events) == 2
        assert len(seen) == 3, "a mid-loop failure must not abort the remaining events"

    async def test_store_outage_still_leaves_actual_checks_scheduled(
        self, calendar, caplog
    ):
        """A store outage must not cost us the actual-checks.

        This previously asserted only that ``calendar._events`` was non-empty —
        which is already true BEFORE the persist runs, so it passed with the
        persist call deleted outright AND with the defensive try/except removed.
        The behaviour actually worth protecting is that scheduling survived.
        """
        upsert = AsyncMock(side_effect=RuntimeError("db down"))
        with caplog.at_level("ERROR"):
            await self._refresh_with(calendar, upsert)

        assert upsert.await_count > 0, "the store must actually have been called"
        assert calendar._events, "in-memory refresh must survive a store outage"
        assert calendar._pending_checks, "actual-checks must still be scheduled"
        assert "Calendar refresh failed" not in caplog.text

    async def test_refresh_survives_a_concurrent_deque_clear(self, calendar, caplog):
        """The persist iterates a SNAPSHOT, not the live ``_events`` deque.

        A concurrent ``daily_refresh`` calling ``_events.clear()`` mid-persist
        raises "deque mutated during iteration". Handed the live deque, that
        exception escapes into ``daily_refresh``'s handler and logs
        "Calendar refresh failed" for a fetch that actually succeeded — turning
        the honest calendar-health counter into a liar.
        """
        async def clear_midway(**kw):
            calendar._events.clear()
            return True

        with caplog.at_level("ERROR"):
            await self._refresh_with(calendar, clear_midway)

        assert "Calendar refresh failed" not in caplog.text

    async def test_insert_wins_arbitration_is_reported(self, calendar):
        """The return value is 'did THIS call insert' — the arbitration the
        store was designed for when more than one instance fetches.

        Asserted INSIDE the patch: calling _persist_events outside it would hit
        the real upsert, which returns False merely because the DB is not ready
        under test, and the assertion would pass for the wrong reason.
        """
        await self._refresh_with(calendar, AsyncMock(return_value=True))
        events = list(calendar._events)
        assert events

        with patch("booksmart.news.store.upsert_news_item",
                   new=AsyncMock(return_value=False)):  # another instance won every row
            assert await calendar._persist_events(events) == 0

        with patch("booksmart.news.store.upsert_news_item",
                   new=AsyncMock(return_value=True)):   # this instance won them all
            assert await calendar._persist_events(events) == len(events)


# ── Country scope (S41) ───────────────────────────────────────────────────


MULTI_COUNTRY_FF_XML = b"""\
<?xml version="1.0" encoding="windows-1252"?>
<weeklyevents>
    <event>
        <title>Main Refinancing Rate</title>
        <country>EUR</country>
        <date><![CDATA[07-23-2026]]></date>
        <time><![CDATA[8:15am]]></time>
        <impact><![CDATA[High]]></impact>
        <forecast><![CDATA[2.15%]]></forecast>
        <previous><![CDATA[2.15%]]></previous>
        <url><![CDATA[https://www.forexfactory.com/calendar/168-eur-main-refinancing-rate]]></url>
    </event>
    <event>
        <title>ECB Press Conference</title>
        <country>EUR</country>
        <date><![CDATA[07-23-2026]]></date>
        <time><![CDATA[8:45am]]></time>
        <impact><![CDATA[High]]></impact>
        <forecast />
        <previous />
        <url><![CDATA[https://www.forexfactory.com/calendar/171-eur-ecb-press-conference]]></url>
    </event>
    <event>
        <title>German Ifo Business Climate</title>
        <country>EUR</country>
        <date><![CDATA[07-24-2026]]></date>
        <time><![CDATA[4:00am]]></time>
        <impact><![CDATA[Medium]]></impact>
        <forecast><![CDATA[88.4]]></forecast>
        <previous><![CDATA[88.4]]></previous>
        <url><![CDATA[https://www.forexfactory.com/calendar/72-eur-ifo-business-climate]]></url>
    </event>
    <event>
        <title>BOE Gov Bailey Speaks</title>
        <country>GBP</country>
        <date><![CDATA[07-22-2026]]></date>
        <time><![CDATA[9:00am]]></time>
        <impact><![CDATA[High]]></impact>
        <forecast />
        <previous />
        <url><![CDATA[https://www.forexfactory.com/calendar/393-gbp-boe-gov-bailey-speaks]]></url>
    </event>
    <event>
        <title>BOJ Policy Rate</title>
        <country>JPY</country>
        <date><![CDATA[07-24-2026]]></date>
        <time><![CDATA[11:00pm]]></time>
        <impact><![CDATA[High]]></impact>
        <forecast><![CDATA[0.75%]]></forecast>
        <previous><![CDATA[0.75%]]></previous>
        <url><![CDATA[https://www.forexfactory.com/calendar/113-jpy-boj-policy-rate]]></url>
    </event>
    <event>
        <title>Core CPI m/m</title>
        <country>CAD</country>
        <date><![CDATA[07-21-2026]]></date>
        <time><![CDATA[8:30am]]></time>
        <impact><![CDATA[High]]></impact>
        <forecast><![CDATA[0.2%]]></forecast>
        <previous><![CDATA[0.3%]]></previous>
        <url><![CDATA[https://www.forexfactory.com/calendar/45-cad-core-cpi-mm]]></url>
    </event>
    <event>
        <title>Cash Rate</title>
        <country>AUD</country>
        <date><![CDATA[07-21-2026]]></date>
        <time><![CDATA[12:30am]]></time>
        <impact><![CDATA[High]]></impact>
        <forecast><![CDATA[3.60%]]></forecast>
        <previous><![CDATA[3.60%]]></previous>
        <url><![CDATA[https://www.forexfactory.com/calendar/9-aud-cash-rate]]></url>
    </event>
    <event>
        <title>Official Cash Rate</title>
        <country>NZD</country>
        <date><![CDATA[07-22-2026]]></date>
        <time><![CDATA[10:00pm]]></time>
        <impact><![CDATA[High]]></impact>
        <forecast><![CDATA[3.00%]]></forecast>
        <previous><![CDATA[3.00%]]></previous>
        <url><![CDATA[https://www.forexfactory.com/calendar/149-nzd-official-cash-rate]]></url>
    </event>
    <event>
        <title>Core PCE Price Index m/m</title>
        <country>USD</country>
        <date><![CDATA[07-24-2026]]></date>
        <time><![CDATA[8:30am]]></time>
        <impact><![CDATA[High]]></impact>
        <forecast><![CDATA[0.3%]]></forecast>
        <previous><![CDATA[0.2%]]></previous>
        <url><![CDATA[https://www.forexfactory.com/calendar/85-usd-core-pce]]></url>
    </event>
</weeklyevents>
"""


class TestCountryScope:
    """S41: the calendar was US-only, so an ECB rate decision was invisible.

    Measured on the live feed 2026-07-25: that week's 71 events held 11 High and
    12 USD events with ZERO overlap — the 11 High were CAD/NZD/GBP/AUD and EUR×3
    (Main Refinancing Rate, Monetary Policy Statement, Press Conference). The
    desk therefore ran the whole ECB decision with an empty calendar.
    """

    async def _refresh(self, calendar):
        resp = _mock_http_response(text=MULTI_COUNTRY_FF_XML.decode("utf-8"))
        client = AsyncMock()
        client.get = AsyncMock(return_value=resp)
        client.__aenter__ = AsyncMock(return_value=client)
        client.__aexit__ = AsyncMock(return_value=False)
        with patch("httpx.AsyncClient") as cls, \
                patch("booksmart.news.store.upsert_news_item", new=AsyncMock(return_value=True)):
            cls.return_value = client
            await calendar.daily_refresh()
        return {ev["event_name"] for ev in calendar._events}

    async def test_ecb_policy_events_survive_the_refresh(self):
        kept = await self._refresh(EconomicCalendar())
        assert "Main Refinancing Rate" in kept
        assert "ECB Press Conference" in kept

    async def test_boe_and_boj_policy_events_survive_the_refresh(self):
        kept = await self._refresh(EconomicCalendar())
        assert "BOE Gov Bailey Speaks" in kept
        assert "BOJ Policy Rate" in kept

    async def test_us_events_are_unaffected(self):
        assert "Core PCE Price Index m/m" in await self._refresh(EconomicCalendar())

    async def test_commodity_currency_events_are_still_dropped(self):
        """Widening is deliberately narrow — CAD/AUD/NZD move their own crosses,
        not COMEX gold or the US indices, so admitting them would only inflate
        the CAUTION rate."""
        kept = await self._refresh(EconomicCalendar())
        assert "Core CPI m/m" not in kept
        assert "Cash Rate" not in kept
        assert "Official Cash Rate" not in kept

    async def test_the_impact_gate_still_applies_to_the_new_countries(self):
        """Widening the country set must not widen the impact set with it."""
        assert "German Ifo Business Climate" not in await self._refresh(EconomicCalendar())


# ── Store writes: revisions and identity moves (S05 phase 2) ──────────────


class TestCalendarPersistsRevisions:
    """S05 gap 2/3: the store was insert-only, so nothing a later refresh
    learned about an event ever reached the row it belonged to."""

    def _event(self, **overrides) -> dict:
        ev = {
            "event_date": "2026-07-24",
            "event_time": "12:30",
            "event_name": "Core PCE Price Index m/m",
            "country": "USD",
            "impact": 3,
            "forecast": "0.3%",
            "previous": "0.2%",
            "actual": None,
            "url": "https://www.forexfactory.com/calendar/85-usd-core-pce",
        }
        ev.update(overrides)
        return ev

    async def test_a_revised_forecast_reaches_the_stored_row(self, bd_session):
        cal = EconomicCalendar()
        assert await cal._persist_events([self._event()]) == 1
        assert await cal._persist_events([self._event(forecast="0.4%")]) == 0

        rows = await _news_rows()
        assert len(rows) == 1, "a revision must update, not duplicate"
        assert rows[0].forecast == "0.4%"
        # The reader prefers payload, so the revision has to land there too.
        assert rows[0].payload["forecast"] == "0.4%"

    async def test_a_recorded_actual_reaches_the_stored_row(self, bd_session):
        """``_check_single_actual`` updated only the in-memory deque, so the
        actual it worked so hard to scrape never left the process."""
        cal = EconomicCalendar()
        ev = self._event()
        cal._events.append(ev)
        assert await cal._persist_events([ev]) == 1

        key = cal._event_key(ev)
        cal._pending_checks[key] = datetime.now(timezone.utc)

        resp = MagicMock()
        resp.content = SAMPLE_FF_XML
        resp.status_code = 200
        resp.raise_for_status = MagicMock()
        client = AsyncMock()
        client.get = AsyncMock(return_value=resp)
        client.__aenter__ = AsyncMock(return_value=client)
        client.__aexit__ = AsyncMock(return_value=False)
        with patch("httpx.AsyncClient") as cls:
            cls.return_value = client
            with patch.object(
                cal, "_scrape_event_page",
                return_value={"actual": "0.35%", "forecast": "0.3%", "previous": "0.2%"},
            ):
                await cal._check_single_actual(key, attempt=1)

        assert cal._events[0]["actual"] == "0.35%"
        rows = await _news_rows()
        assert len(rows) == 1
        assert rows[0].actual == "0.35%"
        assert rows[0].payload["actual"] == "0.35%"

    async def test_the_next_daily_refresh_does_not_erase_a_recorded_actual(self, bd_session):
        """The weekly XML always carries ``actual=None`` — re-persisting it must
        not undo what the actual-check recorded."""
        cal = EconomicCalendar()
        await cal._persist_events([self._event()])
        await cal._persist_events([self._event(actual="0.35%")])
        await cal._persist_events([self._event()])  # tomorrow's refresh, actual=None

        rows = await _news_rows()
        assert rows[0].actual == "0.35%"
        assert rows[0].payload["actual"] == "0.35%"

    async def test_a_tentative_event_that_gets_a_time_moves_its_row(self, bd_session):
        """FF lists an event ``Tentative`` (parsed as midnight UTC) and later
        publishes a concrete time. ``event_time`` is part of the identity, so
        that used to mint a SECOND row for the same event."""
        tentative = self._event(
            event_date="2026-07-23", event_time="00:00",  # the midnight UTC sentinel
            event_name="Main Refinancing Rate", country="EUR",
        )
        concrete = self._event(
            event_date="2026-07-23", event_time="12:15",
            event_name="Main Refinancing Rate", country="EUR",
        )
        cal = EconomicCalendar()
        assert await cal._persist_events([tentative]) == 1
        await cal._persist_events([concrete])

        rows = await _news_rows()
        assert len(rows) == 1, "a time revision must move the row, not duplicate it"
        assert rows[0].natural_key == "2026-07-23|12:15|EUR|main refinancing rate"
        assert rows[0].event_time.replace(tzinfo=timezone.utc) == datetime(
            2026, 7, 23, 12, 15, tzinfo=timezone.utc
        )

    async def test_a_tentative_event_moves_on_the_feeds_date_not_new_yorks(self, bd_session):
        """The placeholder sits at midnight UTC on the feed's own date. A release
        early in the UTC day is still the evening before in New York, so a
        placeholder derived from the New York date would miss the row."""
        cal = EconomicCalendar()
        # BOJ Policy Rate, 07-24-2026: Tentative, then 3:00am, which is 23:00 on
        # the 23rd in New York.
        assert await cal._persist_events([
            self._event(event_date="2026-07-24", event_time="00:00",
                        event_name="BOJ Policy Rate", country="JPY")
        ]) == 1
        await cal._persist_events([
            self._event(event_date="2026-07-24", event_time="03:00",
                        event_name="BOJ Policy Rate", country="JPY")
        ])

        rows = await _news_rows()
        assert len(rows) == 1, "a time revision must move the row, not duplicate it"
        assert rows[0].natural_key == "2026-07-24|03:00|JPY|boj policy rate"

    async def test_the_actual_reaches_the_store_even_if_the_callback_fails(self, bd_session):
        """The persist runs BEFORE the broadcast callback, which is allowed to
        fail — otherwise a Telegram outage also costs us the stored actual."""
        cal = EconomicCalendar()
        ev = self._event()
        cal._events.append(ev)
        await cal._persist_events([ev])
        key = cal._event_key(ev)
        cal._pending_checks[key] = datetime.now(timezone.utc)

        async def _explode(_event):
            raise RuntimeError("telegram down")

        cal.set_actual_available_callback(_explode)
        resp = MagicMock()
        resp.content = SAMPLE_FF_XML
        resp.status_code = 200
        resp.raise_for_status = MagicMock()
        client = AsyncMock()
        client.get = AsyncMock(return_value=resp)
        client.__aenter__ = AsyncMock(return_value=client)
        client.__aexit__ = AsyncMock(return_value=False)
        with patch("httpx.AsyncClient") as cls:
            cls.return_value = client
            with patch.object(cal, "_scrape_event_page",
                              return_value={"actual": "0.35%"}):
                await cal._check_single_actual(key, attempt=1)

        assert (await _news_rows())[0].actual == "0.35%"

    async def test_two_same_day_repeats_of_one_event_stay_separate(self, bd_session):
        """The ruling that gap 3 was waiting on: FF genuinely lists the same
        speaker twice in a day. Neither carries the midnight-ET sentinel time,
        so neither can be re-keyed onto the other."""
        cal = EconomicCalendar()
        await cal._persist_events([
            self._event(event_time="14:00", event_name="FOMC Member Williams Speaks"),
            self._event(event_time="18:00", event_name="FOMC Member Williams Speaks"),
        ])
        assert len(await _news_rows()) == 2

    # ── The sentinel is shared, so the twin key can name a SIBLING ─────────

    def _sentinel_and_timed(self) -> tuple[dict, dict]:
        """One FF day, one title, one country — one entry at the midnight-UTC
        sentinel (All Day / Tentative / blank / unparseable all land there) and
        one at a real time. The sentinel entry carries an ``actual`` so any
        theft of its row is visible on the other event."""
        sentinel = self._event(
            event_date="2026-07-23", event_time="00:00",  # the midnight UTC sentinel
            event_name="BOJ Gov Ueda Speaks", country="JPY",
            actual="ALLDAY-ACTUAL", forecast=None, previous=None,
        )
        timed = self._event(
            event_date="2026-07-23", event_time="12:15",
            event_name="BOJ Gov Ueda Speaks", country="JPY",
            actual=None, forecast=None, previous=None,
        )
        return sentinel, timed

    @pytest.mark.parametrize("sentinel_first", [True, False], ids=["AD-first", "timed-first"])
    async def test_a_sentinel_sibling_is_not_stolen_by_a_timed_event(
        self, bd_session, sentinel_first
    ):
        """``_tentative_twin_key`` is computed for EVERY timed event, and the
        sentinel it reconstructs is shared by All Day / blank / unparseable
        entries — so it can name a SIBLING that FF is still listing rather than
        this event's earlier self. Superseding one costs three things: the
        sibling's row disappears for a refresh, the timed event inherits the
        sibling's ``actual`` PERMANENTLY (the merge COALESCEs, so no later
        refresh can undo it), and which of the two happens depends on FF's
        document order. Hence both orders here.
        """
        sentinel, timed = self._sentinel_and_timed()
        batch = [sentinel, timed] if sentinel_first else [timed, sentinel]

        cal = EconomicCalendar()
        await cal._persist_events([dict(ev) for ev in batch])
        first = {r.natural_key: r for r in await _news_rows()}
        assert sorted(first) == [
            "2026-07-23|00:00|JPY|boj gov ueda speaks",
            "2026-07-23|12:15|JPY|boj gov ueda speaks",
        ], "a sibling FF still lists must keep its own row"

        # Idempotent across refreshes, not just on the first one.
        await cal._persist_events([dict(ev) for ev in batch])
        rows = {r.natural_key: r for r in await _news_rows()}
        assert sorted(rows) == sorted(first)

        timed_row = rows["2026-07-23|12:15|JPY|boj gov ueda speaks"]
        assert timed_row.actual is None, "the sibling's actual must not migrate"
        assert timed_row.payload["actual"] is None, "nor via the payload merge"
        assert rows["2026-07-23|00:00|JPY|boj gov ueda speaks"].actual == "ALLDAY-ACTUAL"

    async def test_the_single_event_persist_also_respects_a_live_sibling(self, bd_session):
        """``_check_single_actual`` persists ONE event, so the batch alone
        cannot tell it a sentinel sibling exists — the deque it refreshed from
        can. This is the worse entry point of the two: it is the path that
        carries a real scraped ``actual``."""
        sentinel, timed = self._sentinel_and_timed()
        cal = EconomicCalendar()
        cal._events.extend([sentinel, timed])
        await cal._persist_events([sentinel, timed])

        await cal._persist_events([dict(timed, actual="0.35%")])

        rows = {r.natural_key: r for r in await _news_rows()}
        assert sorted(rows) == [
            "2026-07-23|00:00|JPY|boj gov ueda speaks",
            "2026-07-23|12:15|JPY|boj gov ueda speaks",
        ]
        assert rows["2026-07-23|12:15|JPY|boj gov ueda speaks"].actual == "0.35%"
        assert rows["2026-07-23|00:00|JPY|boj gov ueda speaks"].actual == "ALLDAY-ACTUAL"

    async def test_a_tentative_event_still_moves_when_ff_stopped_listing_it(
        self, bd_session
    ):
        """The sibling guard must not disarm the identity move itself: once FF
        replaces the Tentative entry with a concrete time, the sentinel key is
        no longer in the listing and the row has to follow."""
        cal = EconomicCalendar()
        sentinel, timed = self._sentinel_and_timed()
        assert await cal._persist_events([sentinel]) == 1
        await cal._persist_events([timed])  # FF now lists ONLY the concrete one

        rows = await _news_rows()
        assert len(rows) == 1
        assert rows[0].natural_key == "2026-07-23|12:15|JPY|boj gov ueda speaks"

    async def test_the_store_write_lands_before_the_callback_runs(self, bd_session):
        """Ordering, not just eventual arrival. The callback is an
        operator-supplied Telegram send: it may block for as long as the send
        takes before it returns or raises, and the actual must already be
        durable by then. ``test_the_actual_reaches_the_store_even_if_the_callback_fails``
        cannot pin this — the callback's exception is swallowed either way, so
        moving the persist after it changes nothing observable there.
        """
        cal = EconomicCalendar()
        ev = self._event()
        cal._events.append(ev)
        await cal._persist_events([ev])
        key = cal._event_key(ev)
        cal._pending_checks[key] = datetime.now(timezone.utc)

        seen: list[str | None] = []

        async def _capture(_event):
            seen.append((await _news_rows())[0].actual)

        cal.set_actual_available_callback(_capture)
        resp = MagicMock()
        resp.content = SAMPLE_FF_XML
        resp.status_code = 200
        resp.raise_for_status = MagicMock()
        client = AsyncMock()
        client.get = AsyncMock(return_value=resp)
        client.__aenter__ = AsyncMock(return_value=client)
        client.__aexit__ = AsyncMock(return_value=False)
        with patch("httpx.AsyncClient") as cls:
            cls.return_value = client
            with patch.object(cal, "_scrape_event_page",
                              return_value={"actual": "0.35%"}):
                await cal._check_single_actual(key, attempt=1)

        assert seen == ["0.35%"], "the callback must not be able to see a pre-persist row"



# Frozen for the same reason TestBreakingNewsFiltering is, and the comment above
# that class is the full account. This class dates its story "45 min ago" and
# `fetch_breaking_news` keeps same-UTC-day stories only, so against the wall clock
# all four tests fail for the 45 minutes after every UTC midnight, every day, on the
# precondition assertion rather than on anything they are about. Measured
# 2026-08-17 00:23 UTC: "45 min ago" resolved to 23:38 the previous day and was
# dropped. `4248bd0` put the guard on the sibling class on 2026-07-29, four days
# after `19562e5` added this one, and swept only the class it was looking at.
@freeze_time("2026-07-29 12:00:00")
class TestCalendarPersistsHeadlines:
    """S05 gap 1: ``KIND_HEADLINE`` had no writer ANYWHERE, so
    ``NewsStoreReader.fetch_breaking_news`` was guaranteed to return nothing."""

    NEWS_PAGE = dedent(
        """
        <html><body>
          <h2>Breaking News / Most Viewed 12H</h2>
          <a href="/news/100-fed-signals-policy-shift-amid-oil-supply-risk">
            Fed signals policy shift amid oil supply risk
          </a>
        </body></html>
        """
    )
    STORY_URL = (
        "https://www.forexfactory.com/news/100-fed-signals-policy-shift-amid-oil-supply-risk"
    )

    def _client(self):
        responses = {
            EconomicCalendar.FF_NEWS_URL: _mock_http_response(text=self.NEWS_PAGE),
            self.STORY_URL: _mock_http_response(
                text=_news_story_html(
                    description=(
                        "US Fed signals emergency monetary policy response as crude oil "
                        "supply risk raises volatility."
                    ),
                    published="45 min ago",
                )
            ),
        }

        async def _get(url, headers=None):
            return responses[url]

        client = AsyncMock()
        client.get = AsyncMock(side_effect=_get)
        client.__aenter__ = AsyncMock(return_value=client)
        client.__aexit__ = AsyncMock(return_value=False)
        return client

    async def test_headlines_are_written_and_read_back(self, bd_session):
        from booksmart.news.store import NewsStoreReader

        cal = EconomicCalendar(product="GC")
        with patch("httpx.AsyncClient") as cls:
            cls.return_value = self._client()
            await cal.fetch_breaking_news()

        assert cal.get_breaking_news(), "precondition: the scrape found a headline"
        rows = await _news_rows()
        assert [r.kind for r in rows] == ["headline"]
        assert rows[0].title == "Fed signals policy shift amid oil supply risk"
        assert rows[0].first_seen_by == "GC"
        assert rows[0].event_time is not None, "published_at must be stored"
        # The headline vocabulary ("high"), NOT the econ feed's numeric level.
        # The column is the reader's fallback when payload is missing.
        assert rows[0].impact == "high"

        # The whole point: an off instance can now see it.
        reader = NewsStoreReader()
        await reader.fetch_breaking_news()
        got = reader.get_breaking_news()
        assert len(got) == 1
        assert got[0]["title"] == "Fed signals policy shift amid oil supply risk"
        assert got[0]["url"] == self.STORY_URL

    async def test_rescraping_the_same_story_does_not_duplicate_it(self, bd_session):
        cal = EconomicCalendar()
        for _ in range(2):
            with patch("httpx.AsyncClient") as cls:
                cls.return_value = self._client()
                await cal.fetch_breaking_news()
        assert len(await _news_rows()) == 1

    async def test_a_store_outage_does_not_fail_the_scrape(self, caplog):
        cal = EconomicCalendar()
        with caplog.at_level("ERROR"):
            with patch("httpx.AsyncClient") as cls, \
                    patch("booksmart.news.store.upsert_news_item",
                          new=AsyncMock(side_effect=RuntimeError("db down"))):
                cls.return_value = self._client()
                await cal.fetch_breaking_news()

        assert cal.get_breaking_news(), "the in-memory scrape must survive"
        assert "Breaking news fetch failed" not in caplog.text

    async def test_a_broken_persist_is_neither_mislabelled_nor_fatal(self, caplog):
        """The persist gets its OWN handler outside the fetch's. Inside the
        fetch's, a store problem is logged as "Breaking news fetch failed" for a
        scrape that worked; with no handler at all it escapes into the scheduled
        job and skips the broadcast of headlines already in hand."""
        cal = EconomicCalendar()
        with caplog.at_level("ERROR"):
            with patch("httpx.AsyncClient") as cls, \
                    patch.object(cal, "_persist_headlines",
                                 new=AsyncMock(side_effect=RuntimeError("boom"))):
                cls.return_value = self._client()
                await cal.fetch_breaking_news()  # must not raise

        assert cal.get_breaking_news(), "the headlines must still be broadcastable"
        assert "Breaking news persist failed" in caplog.text
        assert "Breaking news fetch failed" not in caplog.text


# ── Actual checks are the broadcaster's job alone (S27 fetch load) ─────────


class TestActualChecksAreBroadcasterOnly:
    """Per-event actual checks re-fetch the rate-limited FF_XML_URL at roughly
    event +10s / +60s / +5min, and ``daily_refresh`` runs in EVERY product
    process — so this was three simultaneous requests per high-impact release,
    dozens of times a week. Only the ``features.news: broadcast`` instance has
    any use for the result: ``_on_actual_available`` is installed solely under
    main's ``news_broadcast_enabled`` gate.
    """

    _GC_P = "config/profiles/gc.yaml"      # features.news: broadcast
    _ES_P = "config/profiles/es-draft.yaml"  # features.news: fetch
    _NQ_P = "config/profiles/nq-draft.yaml"  # features.news: fetch

    _UNRELEASED = {
        "event_date": "2026-04-06",
        "event_time": "18:00",
        "event_name": "ISM Services PMI",
        "country": "USD",
        "impact": 3,
        "forecast": "54.8",
        "previous": "56.1",
        "actual": None,
        "url": "https://www.forexfactory.com/calendar/253-us-ism-services-pmi",
    }

    def _cal_with_one_unreleased_event(self, **kwargs) -> EconomicCalendar:
        cal = EconomicCalendar(**kwargs)
        cal._events.append(dict(self._UNRELEASED))
        return cal

    def test_a_non_broadcaster_schedules_no_actual_checks(self):
        cal = self._cal_with_one_unreleased_event(news_broadcast=False)

        with patch.object(cal, "_schedule_check_task") as scheduler:
            cal._schedule_upcoming_checks()

        assert scheduler.call_count == 0
        assert cal._pending_checks == {}

    async def test_the_deprecated_check_actuals_entry_point_is_gated_too(self):
        """``check_actuals`` is the second door onto the same scheduler."""
        cal = self._cal_with_one_unreleased_event(news_broadcast=False)

        with patch.object(cal, "_schedule_check_task") as scheduler:
            await cal.check_actuals()

        assert scheduler.call_count == 0

    def test_the_broadcast_instance_still_schedules_them(self):
        cal = self._cal_with_one_unreleased_event(news_broadcast=True)

        with patch.object(cal, "_schedule_check_task") as scheduler:
            cal._schedule_upcoming_checks()

        assert scheduler.call_count == 1
        assert cal._pending_checks, "the broadcaster must still track the event"

    def test_the_default_keeps_the_previous_unconditional_behaviour(self):
        """~40 call sites (tests, and ``news.store``'s holiday-only instance)
        construct with no flag at all. They must keep the old behaviour."""
        cal = self._cal_with_one_unreleased_event()

        with patch.object(cal, "_schedule_check_task") as scheduler:
            cal._schedule_upcoming_checks()

        assert scheduler.call_count == 1

    def test_the_profiles_still_map_to_the_flag_main_passes(self):
        """The gate is only correct if the profiles main reads still say what we
        think. This is the half that lives outside the class under test."""
        from booksmart.products import load_profile

        assert load_profile(self._GC_P).instance.features.news == "broadcast"
        for path in (self._ES_P, self._NQ_P):
            assert load_profile(path).instance.features.news != "broadcast"

    async def test_a_non_broadcaster_still_gets_its_full_calendar_context(self):
        """The gate must cost a non-broadcaster nothing it actually consumes:
        the refresh still populates ``_events`` (what ``get_upcoming`` — and so
        the AI context — reads), only the actuals re-fetches are skipped."""
        cal = EconomicCalendar(news_broadcast=False)

        resp = _mock_http_response(text=SAMPLE_FF_XML.decode("utf-8"))
        client = AsyncMock()
        client.get = AsyncMock(return_value=resp)
        client.__aenter__ = AsyncMock(return_value=client)
        client.__aexit__ = AsyncMock(return_value=False)
        with patch("httpx.AsyncClient") as cls, \
                patch("booksmart.news.store.upsert_news_item", new=AsyncMock(return_value=True)):
            cls.return_value = client
            await cal.daily_refresh()

        assert {ev["event_name"] for ev in cal._events} == {
            "ISM Services PMI",
            "Core PCE Price Index m/m",
        }
        assert cal._pending_checks == {}, "no actual checks on a non-broadcaster"
        # One fetch for the refresh itself, and no follow-up actuals fetches.
        assert client.get.await_count == 1


class TestForexFactoryAccess:
    """The Cloudflare 403 and what the log says when a fetch is refused."""

    # The floor is measured, not guessed: 2026-08-31 from inside the container,
    # three requests per version on both blocked URLs, 403 at Chrome/131 and 200
    # at Chrome/134. Part B, B0 probe 2 of tasks/news-mark-plan.md.
    FF_CHROME_FLOOR = 134

    def test_the_user_agent_claims_a_chrome_new_enough_to_be_served(self):
        major = int(
            re.search(r"Chrome/(\d+)\.", EconomicCalendar._USER_AGENT).group(1)
        )
        assert major >= self.FF_CHROME_FLOOR, (
            f"Chrome/{major} is below the measured Cloudflare floor of "
            f"{self.FF_CHROME_FLOOR}; www.forexfactory.com answers 403"
        )

    async def test_a_refused_event_page_logs_the_status_it_got(self, caplog):
        cal = EconomicCalendar()
        resp = MagicMock()
        resp.status_code = 403
        resp.text = ""
        client = AsyncMock()
        client.get = AsyncMock(return_value=resp)
        client.__aenter__ = AsyncMock(return_value=client)
        client.__aexit__ = AsyncMock(return_value=False)

        with patch("httpx.AsyncClient") as cls:
            cls.return_value = client
            with caplog.at_level("WARNING"):
                out = await cal._scrape_event_page(
                    "https://www.forexfactory.com/calendar/253-us-ism-services-pmi",
                    date(2026, 8, 5),
                )

        assert out is None
        assert "403" in caplog.text
        assert "www.forexfactory.com" in caplog.text

    async def test_the_give_up_line_names_the_failure_not_a_postponement(self, caplog):
        cal = EconomicCalendar()
        cal._events.append(
            {
                "event_date": "2026-04-06",
                "event_time": "18:00",
                "event_name": "ISM Services PMI",
                "country": "USD",
                "impact": 3,
                "forecast": "54.8",
                "previous": "56.1",
                "actual": None,
                "url": "https://www.forexfactory.com/calendar/253-us-ism-services-pmi",
            }
        )
        event_key = cal._event_key(cal._events[0])
        cal._pending_checks[event_key] = datetime.now(timezone.utc) - timedelta(minutes=25)

        resp = MagicMock()
        resp.status_code = 403
        resp.text = ""
        client = AsyncMock()
        client.get = AsyncMock(return_value=resp)
        client.__aenter__ = AsyncMock(return_value=client)
        client.__aexit__ = AsyncMock(return_value=False)

        with patch("httpx.AsyncClient") as cls:
            cls.return_value = client
            with caplog.at_level("WARNING"):
                await cal._check_single_actual(event_key, attempt=5)

        assert event_key not in cal._pending_checks
        assert "403" in caplog.text, "the give-up line must carry the last failure"
        assert "release likely postponed" not in caplog.text, (
            "a 403 is not evidence of a postponement"
        )

    @staticmethod
    def _pending_ism(cal) -> tuple[str, str, str, str]:
        """Queue an ISM event whose 20-minute give-up window has already run out."""
        cal._events.append(
            {
                "event_date": "2026-04-06",
                "event_time": "18:00",
                "event_name": "ISM Services PMI",
                "country": "USD",
                "impact": 3,
                "forecast": "54.8",
                "previous": "56.1",
                "actual": None,
                "url": "https://www.forexfactory.com/calendar/253-us-ism-services-pmi",
            }
        )
        event_key = cal._event_key(cal._events[0])
        cal._pending_checks[event_key] = datetime.now(timezone.utc) - timedelta(
            minutes=25
        )
        return event_key

    @staticmethod
    def _client_returning(status: int, text: str):
        """An httpx.AsyncClient stand-in whose single GET answers with status."""
        resp = MagicMock()
        resp.status_code = status
        resp.text = text
        client = AsyncMock()
        client.get = AsyncMock(return_value=resp)
        client.__aenter__ = AsyncMock(return_value=client)
        client.__aexit__ = AsyncMock(return_value=False)
        return client

    @staticmethod
    def _give_up_line(caplog) -> str:
        lines = [
            r.getMessage()
            for r in caplog.records
            if "Actual check timed out" in r.getMessage()
        ]
        assert lines, "the give-up line must be logged"
        return lines[0]

    async def test_the_give_up_line_names_the_host_that_refused(self, caplog):
        cal = EconomicCalendar()
        event_key = self._pending_ism(cal)
        client = self._client_returning(403, "")

        with patch("httpx.AsyncClient") as cls:
            cls.return_value = client
            with caplog.at_level("WARNING"):
                await cal._check_single_actual(event_key, attempt=5)

        assert "www.forexfactory.com" in self._give_up_line(caplog), (
            "the refusal line carries the url as a separate argument, so only "
            "the give-up line proves the host reached the failure string"
        )

    async def test_a_refusal_on_one_event_is_not_reported_against_the_next(
        self, caplog
    ):
        cal = EconomicCalendar()
        event_key = self._pending_ism(cal)
        cal._last_scrape_failure = "HTTP 403 from www.forexfactory.com"
        client = self._client_returning(200, "<html><body></body></html>")

        with patch("httpx.AsyncClient") as cls:
            cls.return_value = client
            with caplog.at_level("WARNING"):
                await cal._check_single_actual(event_key, attempt=5)

        assert cal._last_scrape_failure is None
        assert "403" not in caplog.text, (
            "this event's page was served; the 403 belongs to an earlier event"
        )

    async def test_a_genuine_no_print_says_so_rather_than_logging_none(self, caplog):
        cal = EconomicCalendar()
        event_key = self._pending_ism(cal)
        client = self._client_returning(200, "<html><body></body></html>")

        with patch("httpx.AsyncClient") as cls:
            cls.return_value = client
            with caplog.at_level("WARNING"):
                await cal._check_single_actual(event_key, attempt=5)

        line = self._give_up_line(caplog)
        assert "no actual published yet" in line
        assert "None" not in line, "a missing failure is not a failure named None"


class TestEventPageHistoryRow:
    """The scrape must read the row FF published for THIS release.

    The page carries a dated history table, newest first, so row one is the
    PREVIOUS release until the print lands. Reading it unconditionally is what
    made every actual a month stale. Measured 2026-08-31; see D478.
    """

    FIXTURES = Path(__file__).parent / "fixtures"
    URL = "https://www.forexfactory.com/calendar/253-us-ism-services-pmi"

    def _page(self, name: str) -> str:
        return (self.FIXTURES / name).read_text(encoding="utf-8")

    def _client(self, html: str):
        resp = MagicMock()
        resp.status_code = 200
        resp.text = html
        client = AsyncMock()
        client.get = AsyncMock(return_value=resp)
        client.__aenter__ = AsyncMock(return_value=client)
        client.__aexit__ = AsyncMock(return_value=False)
        return client

    async def _scrape(self, html: str, ff_date):
        cal = EconomicCalendar()
        with patch("httpx.AsyncClient") as cls:
            cls.return_value = self._client(html)
            return await cal._scrape_event_page(self.URL, ff_date)

    async def test_it_reads_the_row_whose_date_matches_the_release(self):
        out = await self._scrape(
            self._page("ff_event_released.html"), date(2026, 8, 5)
        )
        assert out == {"actual": "54.1", "forecast": "54.5", "previous": "54.0"}

    async def test_an_older_release_is_found_by_its_own_date(self):
        out = await self._scrape(
            self._page("ff_event_released.html"), date(2026, 6, 3)
        )
        assert out == {"actual": "54.5", "forecast": "53.7", "previous": "53.6"}

    async def test_an_unreleased_event_does_not_inherit_the_previous_print(self):
        html = self._page("ff_event_unreleased.html")
        assert "0.9%" in html, "fixture must still carry the previous print"
        out = await self._scrape(html, date(2026, 8, 31))
        assert out is None, "the Jul 28 row is not this release"

    async def test_a_matching_row_whose_actual_is_still_empty_yields_nothing(self):
        html = self._page("ff_event_released.html")
        assert html.count("54.1") == 1
        blanked = html.replace("54.1", "")

        soup = BeautifulSoup(blanked, "lxml")
        row = EconomicCalendar._history_row_for(soup, date(2026, 8, 5))
        assert row is not None, "the row for this release exists"
        assert not row.get("actual"), "its actual cell is empty"

        out = await self._scrape(blanked, date(2026, 8, 5))
        assert out is None

    async def test_the_forecast_is_read_by_class_and_not_by_position(self):
        html = self._page("ff_event_released.html")
        blanked = html.replace("54.1", "")
        row = EconomicCalendar._history_row_for(
            BeautifulSoup(blanked, "lxml"), date(2026, 8, 5)
        )
        assert row.get("forecast") == "54.5", (
            "with the actual cell empty, positional parsing reads the forecast "
            "as the actual and the previous as the forecast"
        )
        assert row.get("previous") == "54.0"


class TestActualCheckUsesTheFFDay:
    """The history row is looked up on the feed's own date, which is the stored date."""

    async def test_a_release_early_in_the_utc_day_is_matched_on_the_feeds_date(self):
        cal = EconomicCalendar()
        cal._events.append(
            {
                # 00:30Z on Sep 1 is still Aug 31 in New York. The feed dates it
                # Sep 1 and the history table follows the feed's date.
                "event_date": "2026-09-01",
                "event_time": "00:30",
                "event_name": "Late Evening Print",
                "country": "USD",
                "impact": 3,
                "forecast": "1.0",
                "previous": "0.9",
                "actual": None,
                "url": "https://www.forexfactory.com/calendar/1-late",
            }
        )
        event_key = cal._event_key(cal._events[0])
        # Past the 20-minute window, so the call gives up instead of leaving a
        # 60-second retry task pending at the end of the test.
        cal._pending_checks[event_key] = datetime.now(timezone.utc) - timedelta(
            minutes=25
        )

        with patch.object(
            cal, "_scrape_event_page", new_callable=AsyncMock, return_value=None
        ) as scrape:
            await cal._check_single_actual(event_key, attempt=5)

        assert scrape.await_count == 1
        assert scrape.await_args.args[1] == date(2026, 9, 1), (
            "the New York date 2026-08-31 would match no row on the FF page"
        )
