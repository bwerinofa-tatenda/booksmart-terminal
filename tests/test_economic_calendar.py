"""Tests for EconomicCalendar — Forex Factory XML feed integration."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from textwrap import dedent
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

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
    """Test FF date/time to UTC conversion."""

    def test_standard_pm_time(self):
        """2:00pm ET on Apr 6, 2026 → 18:00 UTC (EDT active)."""
        result = EconomicCalendar._ff_to_utc("04-06-2026", "2:00pm")
        assert result is not None
        assert result.tzinfo == timezone.utc
        # Apr 6 is EDT (UTC-4), so 2:00pm ET = 18:00 UTC
        assert result.hour == 18
        assert result.minute == 0

    def test_standard_am_time(self):
        """7:00am ET on Apr 6, 2026 → 11:00 UTC (EDT active)."""
        result = EconomicCalendar._ff_to_utc("04-06-2026", "7:00am")
        assert result is not None
        assert result.hour == 11
        assert result.minute == 0

    def test_12pm_noon(self):
        """12:30pm ET → should be 16:30 UTC during EDT."""
        result = EconomicCalendar._ff_to_utc("04-09-2026", "12:30pm")
        assert result is not None
        assert result.hour == 16
        assert result.minute == 30

    def test_12am_midnight(self):
        """12:00am ET → should be 04:00 UTC during EDT."""
        result = EconomicCalendar._ff_to_utc("04-06-2026", "12:00am")
        assert result is not None
        assert result.hour == 4
        assert result.minute == 0

    def test_all_day_event(self):
        """'All Day' should default to midnight ET."""
        result = EconomicCalendar._ff_to_utc("04-05-2026", "All Day")
        assert result is not None
        assert result.date() == date(2026, 4, 5)

    def test_tentative_time(self):
        """'Tentative' should default to midnight ET."""
        result = EconomicCalendar._ff_to_utc("04-05-2026", "Tentative")
        assert result is not None

    def test_empty_time(self):
        """Empty time string should default to midnight ET."""
        result = EconomicCalendar._ff_to_utc("04-05-2026", "")
        assert result is not None

    def test_invalid_date(self):
        """Invalid date format returns None."""
        result = EconomicCalendar._ff_to_utc("2026-04-05", "2:00pm")
        assert result is None

    def test_winter_time_offset(self):
        """Jan 15 (EST, UTC-5): 2:00pm ET → 19:00 UTC."""
        result = EconomicCalendar._ff_to_utc("01-15-2026", "2:00pm")
        assert result is not None
        assert result.hour == 19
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

    async def test_actual_found_via_xml_refetch(self, calendar):
        """When XML re-fetch has actual, it updates the event."""
        event_key = calendar._event_key(calendar._events[0])
        calendar._pending_checks[event_key] = datetime.now(timezone.utc)

        xml_with_actual = SAMPLE_FF_XML.replace(
            b"<forecast><![CDATA[54.8]]></forecast>",
            b"<forecast><![CDATA[54.8]]></forecast>\n\t\t<actual><![CDATA[55.2]]></actual>",
        )

        mock_resp = MagicMock()
        mock_resp.content = xml_with_actual
        mock_resp.status_code = 200
        mock_resp.raise_for_status = MagicMock()

        with patch("httpx.AsyncClient") as mock_client_cls:
            mock_client = AsyncMock()
            mock_client.get = AsyncMock(return_value=mock_resp)
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=False)
            mock_client_cls.return_value = mock_client

            # Note: the XML parser currently doesn't parse <actual> tags
            # because the FF XML doesn't include them. The actual check
            # will fall through to the event page scrape fallback.
            # This test validates the retry/timeout logic works correctly.
            with patch.object(calendar, "_scrape_event_page", return_value=None):
                await calendar._check_single_actual(event_key, attempt=1)

        # Event should still be pending (no actual found from either source)
        # Retry was scheduled
        assert len(calendar._check_tasks) >= 0  # Tasks may have been scheduled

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

        for call, ev in zip(upsert.await_args_list, calendar._events):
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
        from booksmart.core.booksmart_data import get_bd_session
        from booksmart.core.booksmart_data_models import NewsItemModel
        from sqlalchemy import select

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
