"""The four session windows inside one trading day."""

from datetime import datetime, timezone

from booksmart.outlook.sessions import NAMES, UTC_OPEN_HOURS, sessions_of
from booksmart.websocket import hello


def epoch(*args: int) -> int:
    return int(datetime(*args, tzinfo=timezone.utc).timestamp())


def _windows(day_start: int, day_end: int) -> list[tuple[str, int, int]]:
    return [(s.name, s.start, s.end) for s in sessions_of(day_start, day_end)]


def test_a_summer_day_has_a_two_hour_sydney_and_new_york_to_the_close():
    # 18:00 New York is 22:00 UTC on daylight time; the day ends at 17:00, 21:00 UTC.
    assert _windows(epoch(2026, 9, 30, 22), epoch(2026, 10, 1, 21)) == [
        ("Sydney", epoch(2026, 9, 30, 22), epoch(2026, 10, 1, 0)),
        ("Asia", epoch(2026, 10, 1, 0), epoch(2026, 10, 1, 7)),
        ("London", epoch(2026, 10, 1, 7), epoch(2026, 10, 1, 13)),
        ("New York", epoch(2026, 10, 1, 13), epoch(2026, 10, 1, 21)),
    ]


def test_a_winter_day_has_a_one_hour_sydney_and_a_later_close():
    assert _windows(epoch(2026, 11, 2, 23), epoch(2026, 11, 3, 22)) == [
        ("Sydney", epoch(2026, 11, 2, 23), epoch(2026, 11, 3, 0)),
        ("Asia", epoch(2026, 11, 3, 0), epoch(2026, 11, 3, 7)),
        ("London", epoch(2026, 11, 3, 7), epoch(2026, 11, 3, 13)),
        ("New York", epoch(2026, 11, 3, 13), epoch(2026, 11, 3, 22)),
    ]


def test_the_sessions_tile_the_trading_day_with_no_gap():
    day_start, day_end = epoch(2026, 9, 30, 22), epoch(2026, 10, 1, 21)
    sessions = sessions_of(day_start, day_end)
    assert sessions[0].start == day_start and sessions[-1].end == day_end
    for earlier, later in zip(sessions, sessions[1:], strict=False):
        assert earlier.end == later.start, f"{earlier.name} doesn't end where {later.name} starts"


def test_the_utc_opens_are_the_clients_session_table():
    table = {row["name"]: int(row["start_utc"][:2]) for row in hello.SESSIONS}
    opens = dict(zip(NAMES[1:], UTC_OPEN_HOURS, strict=True))
    assert opens == {
        "Asia": table["ASIA"],
        "London": table["LONDON"],
        "New York": table["NEW_YORK"],
    }
