"""Capture of an actual at its release: a check's budget starts at its first attempt."""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, patch

from freezegun import freeze_time

from booksmart.news.calendar import EconomicCalendar

_REAL_SLEEP = asyncio.sleep


async def _settle() -> None:
    """Let every runnable task run until it parks again or ends."""
    for _ in range(20):
        await _REAL_SLEEP(0)


class _VirtualSleep:
    """Stands in for ``asyncio.sleep`` in the calendar: a sleeper wakes once the
    frozen clock has passed its due time."""

    def __init__(self) -> None:
        self._parked: list[tuple[datetime, asyncio.Event]] = []

    async def __call__(self, delay: float) -> None:
        gate = asyncio.Event()
        due = datetime.now(timezone.utc) + timedelta(seconds=delay)
        self._parked.append((due, gate))
        await gate.wait()

    async def run_due(self) -> None:
        while True:
            now = datetime.now(timezone.utc)
            due = [gate for when, gate in self._parked if when <= now]
            if not due:
                return
            self._parked = [p for p in self._parked if p[0] > now]
            for gate in due:
                gate.set()
            await _settle()


class TestActualCaptureOwnsItsOwnClock:
    """A check's 20-minute budget starts at its first attempt, not when it is scheduled."""

    _PRINT = {"actual": "0.2%", "forecast": "0.2%", "previous": "0.3%"}

    @staticmethod
    def _event(day: str, hhmm: str) -> dict:
        return {
            "event_date": day,
            "event_time": hhmm,
            "event_name": "Core PCE Price Index m/m",
            "country": "USD",
            "impact": 3,
            "forecast": "0.2%",
            "previous": "0.3%",
            "actual": None,
            "url": "https://www.forexfactory.com/calendar/85-us-core-pce-price-index-mm",
        }

    @staticmethod
    async def _refresh(cal: EconomicCalendar, event: dict) -> None:
        feed = AsyncMock(return_value=[dict(event)])
        with patch.object(cal, "_fetch_ff_xml", feed):
            await cal.daily_refresh()
        await _settle()

    @staticmethod
    async def _run_to(clock, sleeps: _VirtualSleep, stamp: str) -> None:
        """Walk the frozen clock to ``stamp`` in 10-second steps, waking what is due."""
        target = datetime.fromisoformat(stamp).replace(tzinfo=timezone.utc)
        await _settle()
        while datetime.now(timezone.utc) < target:
            clock.tick(timedelta(seconds=10))
            await sleeps.run_due()

    async def test_a_sweep_before_the_print_does_not_cost_the_capture_at_the_print(self):
        """2026-09-30: refresh 07:50Z, sweep 12:15Z, print 12:30Z."""
        posted = AsyncMock()
        cal = EconomicCalendar()
        cal.set_actual_available_callback(posted)
        sleeps = _VirtualSleep()
        page = AsyncMock(return_value=None)
        with patch("asyncio.sleep", sleeps), patch(
            "random.uniform", return_value=0.0
        ), patch.object(cal, "_scrape_event_page", page), freeze_time(
            "2026-09-30 07:50:00"
        ) as clock:
            await self._refresh(cal, self._event("2026-09-30", "12:30"))
            await self._run_to(clock, sleeps, "2026-09-30T12:15:00")
            await cal.sweep_actuals_for_day("2026-09-30")
            await self._run_to(clock, sleeps, "2026-09-30T12:29:50")
            page.return_value = dict(self._PRINT)
            await self._run_to(clock, sleeps, "2026-09-30T12:31:00")

        assert posted.await_count == 1, (
            "the 12:30Z print must be posted by 12:31Z, before the 18:15Z sweep; "
            f"posted {posted.await_count} times after {page.await_count} page requests"
        )
        assert posted.await_args.args[0]["actual"] == "0.2%"

    async def test_a_sweep_that_runs_before_the_print_requests_no_page(self):
        """An ordinary day: the 12:15Z sweep must leave a 14:00Z print to its own check."""
        posted = AsyncMock()
        cal = EconomicCalendar()
        cal.set_actual_available_callback(posted)
        sleeps = _VirtualSleep()
        page = AsyncMock(return_value=None)
        with patch("asyncio.sleep", sleeps), patch(
            "random.uniform", return_value=0.0
        ), patch.object(cal, "_scrape_event_page", page), freeze_time(
            "2026-10-05 12:10:00"
        ) as clock:
            await self._refresh(cal, self._event("2026-10-05", "14:00"))
            await self._run_to(clock, sleeps, "2026-10-05T12:15:00")
            await cal.sweep_actuals_for_day("2026-10-05")
            await self._run_to(clock, sleeps, "2026-10-05T13:59:50")
            before_print = page.await_count
            page.return_value = dict(self._PRINT)
            await self._run_to(clock, sleeps, "2026-10-05T14:01:00")

        assert before_print == 0, (
            f"the page was requested {before_print} times before the 14:00Z print"
        )
        assert posted.await_count == 1, (
            "the 14:00Z print must be posted by 14:01Z; "
            f"posted {posted.await_count} times after {page.await_count} page requests"
        )

    async def test_two_refreshes_before_one_print_start_one_polling_chain(self):
        """Each refresh leaves a first-attempt task; the print lands at the second attempt."""
        posted = AsyncMock()
        cal = EconomicCalendar()
        cal.set_actual_available_callback(posted)
        sleeps = _VirtualSleep()
        page = AsyncMock(return_value=None)
        with patch("asyncio.sleep", sleeps), patch(
            "random.uniform", return_value=0.0
        ), patch.object(cal, "_scrape_event_page", page), freeze_time(
            "2026-09-30 00:05:00"
        ) as clock:
            await self._refresh(cal, self._event("2026-09-30", "12:30"))
            await self._run_to(clock, sleeps, "2026-09-30T07:50:00")
            await self._refresh(cal, self._event("2026-09-30", "12:30"))
            await self._run_to(clock, sleeps, "2026-09-30T12:31:00")
            page.return_value = dict(self._PRINT)
            await self._run_to(clock, sleeps, "2026-09-30T12:32:00")

        assert posted.await_count == 1, (
            "the print published a minute late must be posted at the retry; "
            f"posted {posted.await_count} times after {page.await_count} page requests"
        )
        assert page.await_count == 2, (
            f"one chain makes two requests here, and {page.await_count} were made"
        )

    async def test_a_check_gives_up_twenty_minutes_after_its_first_attempt(self):
        """No print ever lands: six requests from the print on, then silence."""
        cal = EconomicCalendar()
        sleeps = _VirtualSleep()
        page = AsyncMock(return_value=None)
        with patch("asyncio.sleep", sleeps), patch(
            "random.uniform", return_value=0.0
        ), patch.object(cal, "_scrape_event_page", page), freeze_time(
            "2026-09-30 07:50:00"
        ) as clock:
            await self._refresh(cal, self._event("2026-09-30", "12:30"))
            await self._run_to(clock, sleeps, "2026-09-30T13:00:00")
            by_one_pm = page.await_count
            await self._run_to(clock, sleeps, "2026-09-30T14:00:00")

        assert by_one_pm == 6, (
            "attempts belong at +10s, +70s and then every 300s until 20 minutes "
            f"after the first; {by_one_pm} requests were made by 13:00Z"
        )
        assert page.await_count == 6, (
            f"the chain must stop; {page.await_count} requests were made by 14:00Z"
        )

    async def test_a_sweep_leaves_a_polling_chain_alone(self):
        """The 12:15Z sweep must not start a second chain for a 12:10Z print still polling."""
        cal = EconomicCalendar()
        sleeps = _VirtualSleep()
        page = AsyncMock(return_value=None)
        with patch("asyncio.sleep", sleeps), patch(
            "random.uniform", return_value=0.0
        ), patch.object(cal, "_scrape_event_page", page), freeze_time(
            "2026-09-30 07:50:00"
        ) as clock:
            await self._refresh(cal, self._event("2026-09-30", "12:10"))
            await self._run_to(clock, sleeps, "2026-09-30T12:15:00")
            before_sweep = page.await_count
            await cal.sweep_actuals_for_day("2026-09-30")
            after_sweep = page.await_count
            await self._run_to(clock, sleeps, "2026-09-30T13:00:00")

        assert after_sweep == before_sweep, (
            f"the sweep made {after_sweep - before_sweep} request for a print "
            "whose own check was still polling"
        )
        assert page.await_count == 6, (
            f"one chain makes six requests; {page.await_count} were made"
        )

    async def test_a_later_sweep_still_captures_a_print_the_check_gave_up_on(self):
        """The safety net: the print appears hours late and the 18:15Z sweep finds it."""
        posted = AsyncMock()
        cal = EconomicCalendar()
        cal.set_actual_available_callback(posted)
        sleeps = _VirtualSleep()
        page = AsyncMock(return_value=None)
        with patch("asyncio.sleep", sleeps), patch(
            "random.uniform", return_value=0.0
        ), patch.object(cal, "_scrape_event_page", page), freeze_time(
            "2026-09-30 07:50:00"
        ) as clock:
            await self._refresh(cal, self._event("2026-09-30", "12:10"))
            await self._run_to(clock, sleeps, "2026-09-30T18:15:00")
            page.return_value = dict(self._PRINT)
            await cal.sweep_actuals_for_day("2026-09-30")
            await _settle()

        assert posted.await_count == 1, (
            "the 18:15Z sweep must capture a print its check gave up on; "
            f"posted {posted.await_count} times"
        )

    async def test_the_next_refresh_captures_an_evening_print_no_sweep_follows(self):
        """A 19:00Z print has no sweep slot behind it; the 00:05Z refresh is its safety net."""
        posted = AsyncMock()
        cal = EconomicCalendar()
        cal.set_actual_available_callback(posted)
        sleeps = _VirtualSleep()
        page = AsyncMock(return_value=None)
        with patch("asyncio.sleep", sleeps), patch(
            "random.uniform", return_value=0.0
        ), patch.object(cal, "_scrape_event_page", page), freeze_time(
            "2026-12-16 18:30:00"
        ) as clock:
            await self._refresh(cal, self._event("2026-12-16", "19:00"))
            await self._run_to(clock, sleeps, "2026-12-17T00:05:00")
            page.return_value = dict(self._PRINT)
            await self._refresh(cal, self._event("2026-12-16", "19:00"))
            await self._run_to(clock, sleeps, "2026-12-17T00:06:00")

        assert posted.await_count == 1, (
            "the 00:05Z refresh must capture a 19:00Z print its check gave up on; "
            f"posted {posted.await_count} times after {page.await_count} page requests"
        )
