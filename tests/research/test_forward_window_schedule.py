"""Forward-window completeness against the product's trading schedule (D567).

ES on Wednesday 2026-09-09, EDT: the halt runs 20:15 to 20:30Z and the daily
break 21:00 to 22:00Z.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from booksmart.products.registry import get_product
from booksmart.research.episode_outcomes import Bar, forward_window

ES_HOURS = get_product("ES").market_hours
MINUTE = timedelta(minutes=1)
HOUR = timedelta(minutes=60)


def _at(hour: int, minute: int, second: int = 0) -> datetime:
    return datetime(2026, 9, 9, hour, minute, second, tzinfo=timezone.utc)


def _tape(
    *spans: tuple[datetime, datetime],
    skip: tuple[datetime, ...] = (),
    extra: tuple[datetime, ...] = (),
) -> tuple[list[Bar], list[datetime]]:
    stamps = set(extra)
    for first, last in spans:
        minute = first
        while minute <= last:
            stamps.add(minute)
            minute += MINUTE
    series = [
        Bar(at=m, high=5001.0, low=4999.0, close=5000.0)
        for m in sorted(stamps - set(skip))
    ]
    return series, [b.at for b in series]


def _complete(tape, at: datetime, horizon: timedelta, **kw) -> bool:
    series, stamps = tape
    _, _, complete = forward_window(series, stamps, at, horizon, **kw)
    return complete


class TestAcrossTheEquityHalt:
    AT = _at(20, 0, 30)
    SPANS = ((_at(20, 0), _at(20, 14)), (_at(20, 30), _at(20, 59)))

    def test_complete_when_every_open_minute_has_a_bar(self):
        tape = _tape(*self.SPANS)
        assert _complete(tape, self.AT, HOUR, hours=ES_HOURS) is True, (
            "every open minute of (20:00:30Z, 21:00:30Z] holds a bar"
        )

    def test_incomplete_when_an_open_minute_is_missing(self):
        tape = _tape(*self.SPANS, skip=(_at(20, 40),))
        assert _complete(tape, self.AT, HOUR, hours=ES_HOURS) is False, (
            "20:40Z is open and has no bar"
        )

    def test_incomplete_when_the_minute_the_halt_ends_is_missing(self):
        tape = _tape(*self.SPANS, skip=(_at(20, 30),))
        assert _complete(tape, self.AT, HOUR, hours=ES_HOURS) is False, (
            "20:30Z reopens the market and has no bar"
        )

    def test_incomplete_when_the_first_minute_after_the_signal_is_missing(self):
        tape = _tape(*self.SPANS, skip=(_at(20, 1),))
        assert _complete(tape, self.AT, HOUR, hours=ES_HOURS) is False, (
            "20:01Z is the first minute of the window and has no bar"
        )

    def test_a_bar_stamped_inside_the_halt_is_allowed(self):
        tape = _tape(*self.SPANS, extra=(_at(20, 20),))
        assert _complete(tape, self.AT, HOUR, hours=ES_HOURS) is True, (
            "a bar at 20:20Z, inside the halt, hides no missing open minute"
        )

    def test_without_hours_the_wall_clock_count_still_decides(self):
        tape = _tape(*self.SPANS)
        assert _complete(tape, self.AT, HOUR) is False, (
            "with no hours given, the 15 halted minutes still count as missing"
        )


class TestTheIntervalEdges:
    def test_complete_when_the_horizon_minute_has_a_bar(self):
        tape = _tape((_at(19, 0), _at(20, 0)))
        assert _complete(tape, _at(19, 0), HOUR, hours=ES_HOURS) is True, (
            "every minute of (19:00Z, 20:00Z] is open and holds a bar"
        )

    def test_incomplete_when_the_horizon_minute_is_missing(self):
        tape = _tape((_at(19, 0), _at(20, 0)), skip=(_at(20, 0),))
        assert _complete(tape, _at(19, 0), HOUR, hours=ES_HOURS) is False, (
            "20:00Z closes the interval, is open, and has no bar"
        )

    def test_an_interval_with_no_open_minute_is_incomplete(self):
        tape = _tape(extra=(_at(20, 59), _at(21, 30)))
        horizon = timedelta(minutes=59)
        assert _complete(tape, _at(21, 0), horizon, hours=ES_HOURS) is False, (
            "(21:00Z, 21:59Z] lies inside the break, so it measured nothing"
        )
