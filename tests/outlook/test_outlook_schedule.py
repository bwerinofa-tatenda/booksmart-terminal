"""Unit tests for the outlook's refresh cadence (pure functions)."""

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from booksmart.outlook import schedule
from booksmart.products.registry import get_product_by_root

NY = ZoneInfo("America/New_York")
MH = get_product_by_root("GC").market_hours


def ny(*args):
    """A New York wall-clock moment: the clock the candles are cut on."""
    return datetime(*args, tzinfo=NY)


def utc(*args):
    return datetime(*args, tzinfo=timezone.utc)


def test_frame_of_normalises_and_defaults():
    assert schedule.frame_of("4h") == "4h"
    assert schedule.frame_of(" 4H ") == "4h"
    assert schedule.frame_of("30m") == "30m"
    assert schedule.frame_of("weekly") == "30m"
    assert schedule.frame_of(None) == "30m"


def test_the_4h_frame_still_waits_for_the_close_plus_the_settle_window():
    now = ny(2026, 9, 30, 11, 31)
    assert schedule.next_refresh(now, "4h", tz=NY) == ny(2026, 9, 30, 14, 2, 30)


def test_the_30m_frame_answers_one_minute_before_the_half_hour_chime():
    """The desk bell rings on the half hour; the 30m frame answers 1,740 s past its close."""
    assert schedule.next_refresh(ny(2026, 9, 30, 11, 31), "30m", tz=NY) == ny(2026, 9, 30, 11, 59)


def test_the_pre_chime_run_still_binds_the_close_it_answers():
    """A run at 11:29 answers the 11:00 candle, the way the settle run answered it."""
    assert schedule.next_refresh(ny(2026, 10, 2, 11, 0), "30m", tz=NY) == ny(2026, 10, 2, 11, 29)
    assert schedule.latest_close(ny(2026, 10, 2, 11, 29), "30m", tz=NY) == ny(2026, 10, 2, 11, 0)


def test_the_30m_walks_land_on_the_one_minute_to_the_marks():
    moment = ny(2026, 10, 2, 11, 0)
    seen = []
    for _ in range(3):
        moment = schedule.next_refresh(moment, "30m", tz=NY)
        seen.append(moment)
    assert seen == [
        ny(2026, 10, 2, 11, 29),
        ny(2026, 10, 2, 11, 59),
        ny(2026, 10, 2, 12, 29),
    ]


def test_next_refresh_is_always_strictly_in_the_future():
    due = schedule.next_refresh(ny(2026, 9, 30, 11, 59), "30m", tz=NY)
    assert due == ny(2026, 9, 30, 12, 29)


def test_four_hour_refresh_follows_the_exchange_candles_not_a_clock_grid():
    """Candles run 18-22, 22-02, 02-06, 06-10, 10-14, 14-17 New York: close, then settle."""
    moment = ny(2026, 9, 30, 0, 0)
    seen = []
    for _ in range(7):
        moment = schedule.next_refresh(moment, "4h", tz=NY)
        seen.append(moment)
    assert [(m.day, m.hour, m.minute, m.second) for m in seen] == [
        (30, 2, 2, 30),
        (30, 6, 2, 30),
        (30, 10, 2, 30),
        (30, 14, 2, 30),
        (30, 17, 2, 30),  # the short last candle of the day closes at 17:00
        (30, 22, 2, 30),
        (1, 2, 2, 30),
    ]


def test_four_hour_refresh_tracks_new_york_through_daylight_saving():
    """The same exchange close lands an hour apart in UTC either side of the clock change."""
    summer = schedule.next_refresh(ny(2026, 10, 1, 19, 0), "4h", tz=NY)  # EDT
    winter = schedule.next_refresh(ny(2026, 11, 2, 19, 0), "4h", tz=NY)  # EST
    assert (summer.hour, summer.minute) == (22, 2) and (winter.hour, winter.minute) == (22, 2)
    assert summer.utcoffset() == timedelta(hours=-4) and winter.utcoffset() == timedelta(hours=-5)


def test_the_answer_is_the_same_instant_in_any_zone():
    now = ny(2026, 10, 1, 19, 53)
    south_africa = timezone(timedelta(hours=2))
    assert schedule.next_refresh(now, "4h", tz=NY) == schedule.next_refresh(
        now.astimezone(south_africa), "4h", tz=NY
    )


def test_a_naive_clock_is_local_time_and_the_answer_comes_back_local():
    now = datetime(2026, 9, 30, 11, 31)
    due = schedule.next_refresh(now, "30m", tz=NY)
    assert due.tzinfo is None and due > now
    exchange = due.astimezone().astimezone(NY)
    assert (exchange.minute % 30, exchange.second) == (29, 0)


def test_repeated_refreshes_step_one_candle_at_a_time():
    moment = ny(2026, 9, 30, 9, 0)
    seen = []
    for _ in range(4):
        moment = schedule.next_refresh(moment, "30m", tz=NY)
        seen.append(moment)
    assert seen == [
        ny(2026, 9, 30, 9, 29),
        ny(2026, 9, 30, 9, 59),
        ny(2026, 9, 30, 10, 29),
        ny(2026, 9, 30, 10, 59),
    ]


def test_a_settle_window_of_zero_aims_at_the_next_close():
    assert schedule.next_refresh(ny(2026, 9, 30, 11, 29), "30m", tz=NY, settle_seconds=0) == (
        ny(2026, 9, 30, 11, 30)
    )
    # 11:30 has already gone by at 11:31, so the next close is the one to aim at.
    assert schedule.next_refresh(ny(2026, 9, 30, 11, 31), "30m", tz=NY, settle_seconds=0) == (
        ny(2026, 9, 30, 12, 0)
    )


def test_every_refresh_lands_the_chime_lead_after_a_grid_point():
    """A full day of half-hour triggers, each one exactly a minute to the mark: no drift."""
    moment = ny(2026, 9, 30, 0, 0)
    for _ in range(48):
        moment = schedule.next_refresh(moment, "30m", tz=NY)
        midnight = moment.replace(hour=0, minute=0, second=0, microsecond=0)
        assert (moment - midnight).total_seconds() % 1800 == 1_740, moment


def test_a_close_inside_the_daily_break_is_not_scheduled():
    assert not schedule.is_scheduled_close(utc(2026, 10, 1, 21, 30), MH)
    assert not schedule.is_scheduled_close(utc(2026, 10, 1, 22, 0), MH)
    assert schedule.is_scheduled_close(utc(2026, 10, 1, 21, 0), MH)
    assert schedule.is_scheduled_close(utc(2026, 10, 1, 22, 30), MH)


def test_the_weekend_schedules_nothing_until_sunday_1830():
    assert schedule.is_scheduled_close(utc(2026, 10, 2, 21, 0), MH)
    assert not schedule.is_scheduled_close(utc(2026, 10, 2, 21, 30), MH)
    assert not schedule.is_scheduled_close(utc(2026, 10, 3, 12, 0), MH)
    assert not schedule.is_scheduled_close(utc(2026, 10, 4, 22, 0), MH)
    assert schedule.is_scheduled_close(utc(2026, 10, 4, 22, 30), MH)


def test_a_full_session_schedules_46_half_hour_closes_and_6_four_hour_closes():
    counts = {}
    for frame in ("30m", "4h"):
        moment, scheduled = utc(2026, 10, 1, 22, 0), 0
        while True:
            moment = schedule.next_refresh(moment, frame, tz=NY, settle_seconds=0)
            if moment > utc(2026, 10, 2, 22, 0):
                break
            scheduled += schedule.is_scheduled_close(moment, MH)
        counts[frame] = scheduled
    assert counts == {"30m": 46, "4h": 6}


def test_latest_close_is_the_newest_close_whose_trigger_has_passed():
    settled, early = utc(2026, 10, 2, 14, 2, 30), utc(2026, 10, 2, 14, 2, 29)
    assert schedule.latest_close(settled, "30m", tz=NY) == utc(2026, 10, 2, 13, 30)
    assert schedule.latest_close(early, "30m", tz=NY) == utc(2026, 10, 2, 13, 30)
    assert schedule.latest_close(settled, "4h", tz=NY) == utc(2026, 10, 2, 14, 0)
    assert schedule.latest_close(early, "4h", tz=NY) == utc(2026, 10, 2, 10, 0)
    # The pre-bell tick binds its own close: at 14:29 the 14:00 candle is the one to answer.
    assert schedule.latest_close(utc(2026, 10, 2, 14, 29), "30m", tz=NY) == utc(2026, 10, 2, 14, 0)


def test_a_due_frame_is_returned_once_and_rearmed_for_its_next_trigger():
    now = utc(2026, 10, 2, 14, 2, 30)
    runs, armed = schedule.due_runs(now, {"30m": now, "4h": now}, MH)
    assert runs == [("30m", utc(2026, 10, 2, 13, 30)), ("4h", utc(2026, 10, 2, 14, 0))]
    assert armed == {"30m": utc(2026, 10, 2, 14, 29), "4h": utc(2026, 10, 2, 18, 2, 30)}
    again, _ = schedule.due_runs(now, armed, MH)
    assert again == []


def test_nothing_is_due_before_the_armed_time():
    armed = {"30m": utc(2026, 10, 2, 14, 29), "4h": utc(2026, 10, 2, 18, 2, 30)}
    runs, after = schedule.due_runs(utc(2026, 10, 2, 14, 10), armed, MH)
    assert runs == []
    assert after == armed


def test_an_unscheduled_close_rearms_without_a_run():
    now = utc(2026, 10, 1, 21, 59)
    four_hour = utc(2026, 10, 2, 2, 2, 30)
    runs, armed = schedule.due_runs(now, {"30m": now, "4h": four_hour}, MH)
    assert runs == []
    assert armed == {"30m": utc(2026, 10, 1, 22, 29), "4h": four_hour}


def test_a_break_tick_binds_the_last_traded_candle_and_the_reopen_bell():
    """The 21:29 trigger answers the 17:00 New York close; the break bells run nothing."""
    runs, armed = schedule.due_runs(utc(2026, 10, 1, 21, 29), {"30m": utc(2026, 10, 1, 21, 29)}, MH)
    assert runs == [("30m", utc(2026, 10, 1, 21, 0))]
    runs, armed = schedule.due_runs(utc(2026, 10, 1, 21, 59), armed, MH)
    assert runs == []
    assert armed == {"30m": utc(2026, 10, 1, 22, 29)}


def test_a_late_tick_answers_the_newest_close_once():
    four_hour = utc(2026, 10, 2, 18, 2, 30)
    armed = {"30m": utc(2026, 10, 2, 14, 29), "4h": four_hour}
    runs, after = schedule.due_runs(utc(2026, 10, 2, 14, 40), armed, MH)
    assert runs == [("30m", utc(2026, 10, 2, 14, 0))]
    assert after == {"30m": utc(2026, 10, 2, 14, 59), "4h": four_hour}


def test_the_session_frame_is_scheduled_and_the_day_frame_is_not():
    assert schedule.SCHEDULED == ("30m", "4h", "session")
    assert schedule.frame_of(" Session ") == "session"
    assert schedule.frame_of("day") == "30m", "the day frame runs only on request"


def test_the_session_frame_refreshes_after_each_session_open():
    """Asia, London and New York open on the UTC clock; Sydney opens with the trading day."""
    moment = utc(2026, 10, 1, 0, 0)
    seen = []
    for _ in range(5):
        moment = schedule.next_refresh(moment, "session", tz=NY)
        seen.append(moment)
    assert seen == [
        utc(2026, 10, 1, 0, 2, 30),
        utc(2026, 10, 1, 7, 2, 30),
        utc(2026, 10, 1, 13, 2, 30),
        utc(2026, 10, 1, 22, 2, 30),  # 18:00 New York on daylight time
        utc(2026, 10, 2, 0, 2, 30),
    ]


def test_the_sydney_open_follows_new_york_through_daylight_saving():
    winter = schedule.next_refresh(utc(2026, 11, 3, 13, 2, 30), "session", tz=NY)
    assert winter == utc(2026, 11, 3, 23, 2, 30), "18:00 New York is 23:00 UTC on standard time"


def test_the_newest_session_open_is_the_one_whose_settle_has_passed():
    assert schedule.latest_close(utc(2026, 10, 1, 13, 2, 30), "session", tz=NY) == (
        utc(2026, 10, 1, 13, 0)
    )
    assert schedule.latest_close(utc(2026, 10, 1, 13, 2, 29), "session", tz=NY) == (
        utc(2026, 10, 1, 7, 0)
    )
    assert schedule.latest_close(utc(2026, 10, 1, 0, 2, 30), "session", tz=NY) == (
        utc(2026, 10, 1, 0, 0)
    )


def test_a_session_open_is_scheduled_only_into_an_open_market():
    marks = {
        "Friday 18:00 New York, after the week's close": (utc(2026, 10, 2, 22, 0), False),
        "Saturday 00:00 UTC": (utc(2026, 10, 3, 0, 0), False),
        "Sunday 13:00 UTC, before the reopen": (utc(2026, 10, 4, 13, 0), False),
        "Sunday 18:00 New York, the reopen": (utc(2026, 10, 4, 22, 0), True),
        "Monday 00:00 UTC": (utc(2026, 10, 5, 0, 0), True),
    }
    for label, (mark, scheduled) in marks.items():
        got = schedule.is_scheduled_mark("session", mark, MH)
        assert got is scheduled, f"{label}: expected scheduled={scheduled}, got {got}"


def test_a_candle_frames_mark_is_still_judged_by_the_candle_that_closed():
    in_break = utc(2026, 10, 1, 21, 30)
    assert not schedule.is_scheduled_mark("30m", in_break, MH)
    assert schedule.is_scheduled_mark("4h", utc(2026, 10, 1, 21, 0), MH)


def test_a_due_session_open_runs_once_and_rearms_for_the_next_open():
    now = utc(2026, 10, 1, 13, 2, 30)
    runs, armed = schedule.due_runs(now, {"session": now}, MH)
    assert runs == [("session", utc(2026, 10, 1, 13, 0))]
    assert armed == {"session": utc(2026, 10, 1, 22, 2, 30)}


def test_fridays_sydney_open_rearms_without_a_run():
    now = utc(2026, 10, 2, 22, 2, 30)
    runs, armed = schedule.due_runs(now, {"session": now}, MH)
    assert runs == []
    assert armed == {"session": utc(2026, 10, 3, 0, 2, 30)}
