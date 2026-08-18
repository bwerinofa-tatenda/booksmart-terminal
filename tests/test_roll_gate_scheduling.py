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


def test_the_startup_catch_up_runs_after_the_bar_feed_is_connected():
    """D5's catch-up must not roll while the bar feed is still unconnected.

    commit_roll dispatches _on_instrument_change, whose bar-feed leg calls
    BarFeed.on_instrument_change, which calls subscribe, which opens with
    "raise RuntimeError('Bar feed not connected to NATS')" unless connect() has
    already run. connect() is called exactly once in the whole of main(), inside
    the bar-feed warm-up block. So a catch-up placed before that block does not
    merely race it: every startup roll raises there, seed_from_db_and_heal is
    never reached, and the failure is swallowed into a bars.rollover_failed
    warning that the healthy path emits too.

    The damaging half is the race that follows. _on_instrument_change is
    dispatched, not awaited, and it rebinds main's active_instrument only at its
    very end after three further database round trips. The warm-up block reads
    that same variable to decide what to subscribe, so a listener starved on the
    connection pool by the replay seed leaves the bar feed and the bar repository
    on the rolled-off contract for the life of the process, with every indicator
    on the new one. Nothing re-points it: heal_current reuses its own symbol and
    the listener only fires again on a further roll.

    Read off the source because main() is some six thousand lines and no test
    constructs it. The same instrument is used for the same reason at
    tests/heatmap/test_store_wiring.py and tests/test_delta_feed_gap.py.
    """
    import inspect

    from booksmart import main as main_module

    source = inspect.getsource(main_module.main)
    catch_up = source.index('await run_roll_gate_once(trigger="startup")')
    subscribed = source.index("await bar_feed.subscribe(")
    assert catch_up > subscribed, (
        "the startup catch-up must sit after the bar-feed warm-up block, "
        "otherwise its roll cannot resubscribe the feed"
    )
