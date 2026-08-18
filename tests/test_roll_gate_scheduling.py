"""D5: when the roll gate runs, and the once-a-day property the two crons must keep.

The gate is registered twice, at 21:15 and 22:15 UTC, because the CME settlement
hour moves with US daylight saving and this scheduler takes no timezone. Only one
of the two fires is the real one on any given day, so the guard inside the job is
what makes the pair behave as a single daily job. Registering twice and forgetting
the guard rolls the gate twice a day; guarding on the wrong side of the boundary
rolls it zero times. Both are silent, so both are pinned here.

Kept apart from ``tests/test_roll_gate.py`` on purpose: that file pins what the
gate decides, this one pins when it is asked. The repo already splits these the
same way for the news jobs (``tests/test_news_scheduling.py``).
"""

from datetime import datetime, timezone
from unittest.mock import Mock

from booksmart.main import _register_roll_gate_jobs, _roll_gate_due

# 2026-08-18 is inside US DST; 2026-12-15 is outside it. Both are Tuesdays, so
# neither is a weekend edge case.
SUMMER = datetime(2026, 8, 18, tzinfo=timezone.utc)
WINTER = datetime(2026, 12, 15, tzinfo=timezone.utc)


def _calls():
    scheduler = Mock()
    _register_roll_gate_jobs(scheduler, run_roll_gate=Mock())
    return scheduler.add_cron_job.call_args_list


def test_the_gate_is_registered_for_both_daylight_and_standard_time():
    calls = _calls()
    assert [item.kwargs["job_id"] for item in calls] == [
        "roll_gate_dst",
        "roll_gate_std",
    ]
    assert [item.kwargs["hour"] for item in calls] == [21, 22]


def test_both_registrations_call_the_same_job():
    calls = _calls()
    assert calls[0].args[0] is calls[1].args[0]


def test_the_gate_is_registered_clear_of_the_other_session_boundary_jobs():
    # The 21:00/22:00 svi and delta resets and the 21:05 UOA and 21:12 OI jobs
    # share this scheduler. A gate landing on one of their minutes would queue
    # behind whichever ran first and inherit its latency.
    assert {item.kwargs["minute"] for item in _calls()} == {15}


def test_only_the_daylight_fire_is_due_in_summer():
    assert _roll_gate_due(SUMMER.replace(hour=21, minute=15))
    assert not _roll_gate_due(SUMMER.replace(hour=22, minute=15))


def test_only_the_standard_fire_is_due_in_winter():
    assert _roll_gate_due(WINTER.replace(hour=22, minute=15))
    assert not _roll_gate_due(WINTER.replace(hour=21, minute=15))


def test_the_gate_is_not_due_at_an_unrelated_hour():
    for hour in (0, 9, 13, 20, 23):
        assert not _roll_gate_due(SUMMER.replace(hour=hour, minute=15))
        assert not _roll_gate_due(WINTER.replace(hour=hour, minute=15))
