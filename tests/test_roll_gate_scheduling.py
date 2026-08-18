"""D5: when the roll gate runs, whether it runs at all, and the once-a-day property.

The gate is registered twice, at 21:15 and 22:15 UTC, because the CME settlement
hour moves with US daylight saving and this scheduler takes no timezone. Only one
of the two fires is the real one on any given day, so the guard inside the job is
what makes the pair behave as a single daily job. Registering twice and forgetting
the guard rolls the gate twice a day; guarding on the wrong side of the boundary
rolls it zero times. Both are silent, so both are pinned here.

Kept apart from ``tests/test_roll_gate.py`` on purpose: that file pins what the
gate decides, this one pins when it is asked. The repo already splits these the
same way for the news jobs (``tests/test_news_scheduling.py``).

``ROLL_GATE_ENABLED`` belongs here for the same reason. It decides whether the
gate is asked at all, on either trigger, and it sits above every other question
this file covers: a disabled gate has no due hour and no switchover day.
"""

import ast
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import Mock

from booksmart.main import _register_roll_gate_jobs, _roll_gate_due

# 2026-08-18 is inside US DST; 2026-12-15 is outside it. Both are Tuesdays, so
# neither is a weekend edge case.
SUMMER = datetime(2026, 8, 18, tzinfo=timezone.utc)
WINTER = datetime(2026, 12, 15, tzinfo=timezone.utc)

# The two switchover days themselves, which the pair above steps over. Both are
# Sundays in 2026 and both are the first of their month, so the second Sunday in
# March is the 8th and the first Sunday in November is the 1st
# (``killzones/scheduler.py:29-40``). The switch lands at 07:00 and 06:00 UTC
# respectively, hours before either registered fire, so each day has exactly one
# due hour and it is the one the new season uses.
DST_STARTS = datetime(2026, 3, 8, tzinfo=timezone.utc)
DST_ENDS = datetime(2026, 11, 1, tzinfo=timezone.utc)


def _calls():
    scheduler = Mock()
    _register_roll_gate_jobs(scheduler, run_roll_gate=Mock())
    return scheduler.add_cron_job.call_args_list


def test_the_rollout_flag_is_off_by_default():
    """ROLL_GATE_ENABLED defaults OFF, which is the opposite of the other lever.

    ``book_reseed_enabled`` defaults to True, and
    ``tests/test_compose_rollout_flags.py`` records why that is a trap: a product
    with no compose line gets the lever ON. The same default here would arm a gate
    that moves the traded contract, so it is False and a forgotten line leaves the
    product inert.

    Read off the field rather than off an instance, so a stray ROLL_GATE_ENABLED
    in the environment cannot make this pass or fail for the wrong reason.
    """
    from booksmart.config import Settings

    assert Settings.model_fields["roll_gate_enabled"].default is False


def test_the_gate_is_skipped_first_when_the_rollout_flag_is_off():
    """The lever, pinned on the AST because nothing functional can reach the site.

    ``run_roll_gate_once`` is a closure inside a six-thousand-line ``main()`` that
    no test constructs, and it is the single point both the startup catch-up and
    the two crons pass through. Reading the AST rather than the text is the call
    ``tests/feeds/test_book_reseed_wiring.py::test_process_feed_sets_the_drain_first``
    made for the same reason: a decoy comment or a reflowed line cannot satisfy it.

    FIRST is half the guard. Every check below it costs something a disabled gate
    should not pay, and ``wait_for_bridge_ready`` costs fifteen seconds of it on a
    startup where the bridge is down.
    """
    from booksmart import main

    tree = ast.parse(Path(main.__file__).read_text(encoding="utf-8"))
    fns = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "run_roll_gate_once"
    ]
    assert len(fns) == 1, f"expected one run_roll_gate_once, found {len(fns)}"

    body = fns[0].body
    if (
        body
        and isinstance(body[0], ast.Expr)
        and isinstance(body[0].value, ast.Constant)
        and isinstance(body[0].value.value, str)
    ):
        body = body[1:]

    guard = body[0]
    assert isinstance(guard, ast.If), f"first statement is {type(guard).__name__}"
    assert isinstance(guard.test, ast.UnaryOp) and isinstance(guard.test.op, ast.Not), (
        "the guard must skip when the flag is FALSE; an un-negated test arms the "
        "gate exactly where the flag says to leave it alone"
    )
    flag = guard.test.operand
    assert isinstance(flag, ast.Attribute) and flag.attr == "roll_gate_enabled"
    assert isinstance(flag.value, ast.Name) and flag.value.id == "settings"
    assert not guard.orelse
    assert isinstance(guard.body[-1], ast.Return), (
        "the guard must RETURN; falling through leaves the flag looking wired "
        "while the gate still runs"
    )
    logged = {
        node.value
        for node in ast.walk(guard)
        if isinstance(node, ast.Constant) and isinstance(node.value, str)
    }
    assert "roll_gate.disabled trigger=%s" in logged, (
        "a silent skip cannot be told apart from a gate that ran and found no "
        "crossover, which is the confusion run_roll_gate_once's docstring is about"
    )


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


def test_each_switchover_day_still_fires_exactly_once():
    """The two days the file's own docstring is about, and neither was covered.

    A once-a-day guard built on a season boundary has exactly two days where it can
    be wrong, and the summer/winter pair above are three weeks clear of both. The
    failure this pins is the interesting one: an off-by-one in the boundary, or a
    comparison changed from ``<`` to ``<=``, moves the switch by a day and gives one
    day two fires or none, which is silent either way. That is the same pair of
    failures the file exists for, on the only dates they can happen.
    """
    for day, due_hour in ((DST_STARTS, 21), (DST_ENDS, 22)):
        fired = [h for h in (21, 22) if _roll_gate_due(day.replace(hour=h, minute=15))]
        assert fired == [due_hour], f"{day.date()} fired at {fired}"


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
