import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from booksmart.core.scheduler import Scheduler
from booksmart.main import _MACRO_ACTUAL_SWEEP_JOB_PREFIX


def test_add_date_job_registers_one_off_run():
    scheduler = Scheduler()
    run_date = datetime(2026, 4, 25, 12, 0, tzinfo=timezone.utc)

    job_id = scheduler.add_date_job(lambda: None, run_date=run_date, job_id="one_off")

    jobs = scheduler.get_jobs()
    assert job_id == "one_off"
    assert len(jobs) == 1
    assert jobs[0].id == "one_off"
    assert jobs[0].trigger.run_date == run_date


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
