import asyncio
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from booksmart.core.scheduler import Scheduler
from booksmart.main import (
    _MACRO_ACTUAL_SWEEP_JOB_PREFIX,
    _options_poll_phase_offset_sec,
)


def test_add_date_job_registers_one_off_run():
    scheduler = Scheduler()
    run_date = datetime(2026, 4, 25, 12, 0, tzinfo=timezone.utc)

    job_id = scheduler.add_date_job(lambda: None, run_date=run_date, job_id="one_off")

    jobs = scheduler.get_jobs()
    assert job_id == "one_off"
    assert len(jobs) == 1
    assert jobs[0].id == "one_off"
    assert jobs[0].trigger.run_date == run_date


def test_add_interval_job_default_phase_is_one_interval_out():
    """No offset ⇒ the trigger is built exactly as before (IntervalTrigger's own
    default start_date is ``now + interval``)."""
    scheduler = Scheduler()
    before = datetime.now(timezone.utc)

    scheduler.add_interval_job(lambda: None, minutes=20, job_id="options_fetch")

    trigger = scheduler.get_jobs()[0].trigger
    assert trigger.interval == timedelta(minutes=20)
    assert (trigger.start_date - before).total_seconds() == pytest.approx(20 * 60, abs=5)


def test_add_interval_job_phase_offset_shifts_the_first_fire():
    scheduler = Scheduler()
    before = datetime.now(timezone.utc)

    scheduler.add_interval_job(
        lambda: None, minutes=20, job_id="options_fetch", phase_offset_seconds=600
    )

    trigger = scheduler.get_jobs()[0].trigger
    # The cadence is untouched — only the phase moves.
    assert trigger.interval == timedelta(minutes=20)
    assert (trigger.start_date - before).total_seconds() == pytest.approx(30 * 60, abs=5)


def test_phase_offset_separates_two_jobs_added_in_the_same_instant_forever():
    """The live case: ES and NQ boot from one ``compose up``, so both register
    options_fetch in the same second with the same interval. Equal intervals never
    drift apart, so the offset is the ONLY thing holding them apart — and it holds
    for every fire, not just the first."""
    scheduler = Scheduler()
    scheduler.add_interval_job(lambda: None, minutes=20, job_id="es_fetch")
    scheduler.add_interval_job(
        lambda: None, minutes=20, job_id="nq_fetch", phase_offset_seconds=600
    )

    jobs = {job.id: job for job in scheduler.get_jobs()}
    es = jobs["es_fetch"].trigger
    nq = jobs["nq_fetch"].trigger

    es_fire, nq_fire = es.start_date, nq.start_date
    gaps = []
    for _ in range(5):
        gaps.append((nq_fire - es_fire).total_seconds())
        es_fire = es.get_next_fire_time(es_fire, es_fire)
        nq_fire = nq.get_next_fire_time(nq_fire, nq_fire)

    assert gaps == [pytest.approx(600, abs=1)] * 5


@pytest.mark.parametrize(
    "offset_min,interval_min,expected",
    [
        (10, 20, 600),  # the live ES/NQ pair
        (0, 20, 0),
        (20, 20, 0),  # a whole interval is the same phase as no offset
        (25, 20, 300),  # wraps
        (10, 0, 0),  # interval unset — nothing to phase against
        (-5, 20, 0),
    ],
)
def test_options_poll_phase_offset_normalizes_against_the_interval(
    offset_min, interval_min, expected
):
    assert _options_poll_phase_offset_sec(offset_min, interval_min) == expected


def test_remove_jobs_with_prefix_cleans_matching_jobs():
    scheduler = Scheduler()
    run_date = datetime(2026, 4, 25, 12, 0, tzinfo=timezone.utc)

    # The live consumer is schedule_macro_actual_day_sweeps (main.py:3558), which
    # clears the previous day-sweep fan-out before rebuilding it.
    scheduler.add_date_job(
        lambda: None,
        run_date=run_date,
        job_id=f"{_MACRO_ACTUAL_SWEEP_JOB_PREFIX}2026-04-25_00",
    )
    scheduler.add_date_job(
        lambda: None,
        run_date=run_date,
        job_id=f"{_MACRO_ACTUAL_SWEEP_JOB_PREFIX}2026-04-25_06",
    )
    scheduler.add_date_job(lambda: None, run_date=run_date, job_id="weekly_brief_std")

    removed = scheduler.remove_jobs_with_prefix(_MACRO_ACTUAL_SWEEP_JOB_PREFIX)

    assert removed == 2
    assert {job.id for job in scheduler.get_jobs()} == {"weekly_brief_std"}


def test_missed_job_listener_invokes_sync_callback():
    scheduler = Scheduler()
    received: list[tuple[str, datetime]] = []

    def callback(job_id: str, scheduled: datetime) -> None:
        received.append((job_id, scheduled))

    scheduler.add_missed_job_listener(callback)

    fake_event = SimpleNamespace(
        job_id="macro_actual_sweep_2026-04-29_06",
        scheduled_run_time=datetime(2026, 4, 29, 3, 27, tzinfo=timezone.utc),
    )
    scheduler._on_job_missed(fake_event)

    assert received == [
        (
            "macro_actual_sweep_2026-04-29_06",
            datetime(2026, 4, 29, 3, 27, tzinfo=timezone.utc),
        )
    ]


def test_missed_job_listener_swallows_callback_exceptions():
    scheduler = Scheduler()
    error_raised = []

    def bad_callback(job_id: str, scheduled: datetime) -> None:
        error_raised.append(job_id)
        raise RuntimeError("boom")

    scheduler.add_missed_job_listener(bad_callback)

    fake_event = SimpleNamespace(
        job_id="macro_actual_sweep_2026-04-29_06",
        scheduled_run_time=datetime(2026, 4, 29, 3, 27, tzinfo=timezone.utc),
    )

    # Must not raise; the listener catches and logs the exception.
    scheduler._on_job_missed(fake_event)

    assert error_raised == ["macro_actual_sweep_2026-04-29_06"]


@pytest.mark.asyncio
async def test_missed_job_listener_dispatches_async_callback():
    scheduler = Scheduler()
    completed: list[str] = []

    async def async_callback(job_id: str, scheduled: datetime) -> None:
        await asyncio.sleep(0)
        completed.append(job_id)

    scheduler.add_missed_job_listener(async_callback)

    fake_event = SimpleNamespace(
        job_id="macro_actual_sweep_2026-04-29_06",
        scheduled_run_time=datetime(2026, 4, 29, 3, 27, tzinfo=timezone.utc),
    )
    scheduler._on_job_missed(fake_event)

    # Allow the scheduled task to run.
    await asyncio.sleep(0)
    await asyncio.sleep(0)

    assert completed == ["macro_actual_sweep_2026-04-29_06"]


@pytest.mark.asyncio
async def test_missed_job_listener_propagates_async_callback_errors_to_logger():
    scheduler = Scheduler()
    seen: list[str] = []

    async def async_callback(job_id: str, scheduled: datetime) -> None:
        seen.append(job_id)
        raise RuntimeError("async boom")

    scheduler.add_missed_job_listener(async_callback)

    fake_event = SimpleNamespace(
        job_id="macro_actual_sweep_2026-04-29_06",
        scheduled_run_time=datetime(2026, 4, 29, 3, 27, tzinfo=timezone.utc),
    )
    scheduler._on_job_missed(fake_event)

    await asyncio.sleep(0)
    await asyncio.sleep(0)

    # The async callback was invoked even though it raised; the wrapper
    # task swallows the exception via logger.exception.
    assert seen == ["macro_actual_sweep_2026-04-29_06"]
