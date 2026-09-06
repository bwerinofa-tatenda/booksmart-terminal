"""Pin the expected-minutes half of the tape coverage instrument.

The instrument exists so that an absent bar is read against what the calendar
says should be there. Its only error-prone part is the schedule, so that is what
is pinned here: the daily break, the equity-futures break that only ES and NQ
carry, the weekend, the Sunday reopen, and a holiday whose UTC day starts while
the previous ET day is still trading.

The numbers are not invented. A full weekday measured 4,111 to 4,112 bars across
the three instruments against the 4,110 these cases sum to, and Sunday 08-30
measured 360 against the 120 that the Sunday case gives per instrument.
Reasoning: tasks/absence-checks-2026-09-06.md.
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_SCRIPTS = _ROOT / "scripts"


def _load(name: str):
    if str(_SCRIPTS) not in sys.path:
        sys.path.insert(0, str(_SCRIPTS))
    spec = importlib.util.spec_from_file_location(name, _SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _utc_day(year: int, month: int, day: int) -> tuple[datetime, datetime]:
    start = datetime(year, month, day, tzinfo=timezone.utc)
    return start, start + timedelta(days=1)


def _hours(product_id: str):
    from booksmart.products.registry import get_product

    return get_product(product_id).market_hours


def test_full_weekday_is_the_day_less_the_daily_break():
    mod = _load("tape_coverage")
    start, end = _utc_day(2026, 9, 2)  # Wednesday

    assert mod.expected_open_minutes(_hours("gc"), start, end) == 1380


def test_equity_products_lose_a_further_quarter_hour_to_their_own_halt():
    mod = _load("tape_coverage")
    start, end = _utc_day(2026, 9, 2)  # Wednesday

    assert mod.expected_open_minutes(_hours("es"), start, end) == 1365
    assert mod.expected_open_minutes(_hours("nq"), start, end) == 1365


def test_saturday_expects_nothing_at_all():
    mod = _load("tape_coverage")
    start, end = _utc_day(2026, 9, 5)  # Saturday

    assert mod.expected_open_minutes(_hours("gc"), start, end) == 0


def test_sunday_expects_only_the_two_hours_after_the_reopen():
    mod = _load("tape_coverage")
    start, end = _utc_day(2026, 8, 30)  # Sunday, reopen 18:00 ET = 22:00Z

    assert mod.expected_open_minutes(_hours("gc"), start, end) == 120


def test_a_holiday_still_expects_the_previous_evening_that_bleeds_into_its_utc_day():
    """Labor Day 2026-09-07. Its UTC day opens while Sunday ET is still trading.

    A holiday that expected zero would under-predict by four hours and read the
    Sunday evening tape as a surplus, which is the same error in the other
    direction.
    """
    mod = _load("tape_coverage")
    start, end = _utc_day(2026, 9, 7)  # Monday, CME holiday

    assert mod.expected_open_minutes(_hours("gc"), start, end) == 240
