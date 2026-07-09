import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from booksmart.briefs.scheduling import (
    PRE_KILLZONE_BRIEF_JOB_PREFIX,
    build_pre_killzone_brief_job_id,
    parse_pre_killzone_brief_job_id,
    rebuild_pre_killzone_brief_jobs,
)
from booksmart.core.scheduler import Scheduler
from booksmart.killzones.scheduler import PreKillzoneBriefRun, get_pre_killzone_brief_runs


async def _noop_brief_job(killzone_name: str, killzone_start_iso: str) -> None:
    del killzone_name, killzone_start_iso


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

    scheduler.add_date_job(
        lambda: None,
        run_date=run_date,
        job_id=f"{PRE_KILLZONE_BRIEF_JOB_PREFIX}NY2_202604251237",
    )
    scheduler.add_date_job(
        lambda: None,
        run_date=run_date,
        job_id=f"{PRE_KILLZONE_BRIEF_JOB_PREFIX}NY3_202604251337",
    )
    scheduler.add_date_job(lambda: None, run_date=run_date, job_id="weekly_brief_std")

    removed = scheduler.remove_jobs_with_prefix(PRE_KILLZONE_BRIEF_JOB_PREFIX)

    assert removed == 2
    assert {job.id for job in scheduler.get_jobs()} == {"weekly_brief_std"}


def test_get_pre_killzone_brief_runs_standard_time_offsets_correctly():
    now = datetime(2026, 1, 15, 11, 0, tzinfo=timezone.utc)

    runs = get_pre_killzone_brief_runs(now, lead_seconds=300, horizon_hours=2)
    ny2 = next(run for run in runs if run.killzone == "NY2")

    assert ny2.killzone_start.hour == 11
    assert ny2.killzone_start.minute == 40
    assert ny2.run_at.hour == 11
    assert ny2.run_at.minute == 35


def test_get_pre_killzone_brief_runs_dst_offsets_correctly():
    now = datetime(2026, 7, 15, 10, 0, tzinfo=timezone.utc)

    runs = get_pre_killzone_brief_runs(now, lead_seconds=300, horizon_hours=2)
    ny2 = next(run for run in runs if run.killzone == "NY2")

    assert ny2.killzone_start.hour == 11
    assert ny2.killzone_start.minute == 40
    assert ny2.run_at.hour == 11
    assert ny2.run_at.minute == 35


def test_get_pre_killzone_brief_runs_filters_saturday_closed_market():
    now = datetime(2026, 5, 2, 8, 0, tzinfo=timezone.utc)

    runs = get_pre_killzone_brief_runs(now, lead_seconds=300, horizon_hours=12)

    assert runs == []


def test_get_pre_killzone_brief_runs_keeps_monday_jobs_from_sunday():
    now = datetime(2026, 5, 3, 20, 0, tzinfo=timezone.utc)

    runs = get_pre_killzone_brief_runs(now, lead_seconds=300, horizon_hours=12)

    assert any(run.killzone == "ASIA1" for run in runs)
    assert all(run.killzone_start.weekday() != 5 for run in runs)


def test_get_pre_killzone_brief_runs_includes_asia1_during_standard_time():
    now = datetime(2026, 1, 11, 20, 0, tzinfo=timezone.utc)  # Sunday 20:00 UTC (standard time)

    runs = get_pre_killzone_brief_runs(now, lead_seconds=300, horizon_hours=12)

    asia1_runs = [run for run in runs if run.killzone == "ASIA1"]
    assert len(asia1_runs) >= 1
    assert asia1_runs[0].killzone_start.hour == 22
    assert asia1_runs[0].run_at.hour == 21
    assert asia1_runs[0].run_at.minute == 55


def test_rebuild_pre_killzone_brief_jobs_builds_date_jobs(monkeypatch):
    scheduler = Scheduler()
    now = datetime(2026, 4, 25, 12, 0, tzinfo=timezone.utc)
    runs = [
        PreKillzoneBriefRun(
            killzone="NY2",
            run_at=datetime(2026, 4, 25, 13, 37, tzinfo=timezone.utc),
            killzone_start=datetime(2026, 4, 25, 13, 40, tzinfo=timezone.utc),
        ),
        PreKillzoneBriefRun(
            killzone="NY3",
            run_at=datetime(2026, 4, 25, 14, 37, tzinfo=timezone.utc),
            killzone_start=datetime(2026, 4, 25, 14, 40, tzinfo=timezone.utc),
        ),
    ]

    monkeypatch.setattr("booksmart.briefs.scheduling.get_pre_killzone_brief_runs", lambda *args, **kwargs: runs)

    removed, scheduled = rebuild_pre_killzone_brief_jobs(
        scheduler,
        _noop_brief_job,
        now=now,
    )

    assert removed == 0
    assert scheduled == 2
    assert {job.id for job in scheduler.get_jobs()} == {
        build_pre_killzone_brief_job_id("NY2", runs[0].run_at),
        build_pre_killzone_brief_job_id("NY3", runs[1].run_at),
    }


def test_rebuild_pre_killzone_brief_jobs_replaces_previous_schedule(monkeypatch):
    scheduler = Scheduler()
    now = datetime(2026, 4, 25, 12, 0, tzinfo=timezone.utc)
    initial_runs = [
        PreKillzoneBriefRun(
            killzone="NY2",
            run_at=datetime(2026, 4, 25, 13, 37, tzinfo=timezone.utc),
            killzone_start=datetime(2026, 4, 25, 13, 40, tzinfo=timezone.utc),
        ),
        PreKillzoneBriefRun(
            killzone="NY3",
            run_at=datetime(2026, 4, 25, 14, 37, tzinfo=timezone.utc),
            killzone_start=datetime(2026, 4, 25, 14, 40, tzinfo=timezone.utc),
        ),
    ]
    replacement_runs = [
        PreKillzoneBriefRun(
            killzone="NY4",
            run_at=datetime(2026, 4, 25, 15, 47, tzinfo=timezone.utc),
            killzone_start=datetime(2026, 4, 25, 15, 50, tzinfo=timezone.utc),
        )
    ]
    run_sets = iter([initial_runs, replacement_runs])

    monkeypatch.setattr(
        "booksmart.briefs.scheduling.get_pre_killzone_brief_runs",
        lambda *args, **kwargs: next(run_sets),
    )

    removed_first, scheduled_first = rebuild_pre_killzone_brief_jobs(
        scheduler,
        _noop_brief_job,
        now=now,
    )
    assert removed_first == 0
    assert scheduled_first == 2
    assert len(scheduler.get_jobs()) == 2

    removed_second, scheduled_second = rebuild_pre_killzone_brief_jobs(
        scheduler,
        _noop_brief_job,
        now=now,
    )

    assert removed_second == 2
    assert scheduled_second == 1
    jobs = scheduler.get_jobs()
    assert len(jobs) == 1
    assert jobs[0].id == build_pre_killzone_brief_job_id("NY4", replacement_runs[0].run_at)


def test_parse_pre_killzone_brief_job_id_extracts_killzone():
    job_id = build_pre_killzone_brief_job_id(
        "LON1",
        datetime(2026, 4, 29, 3, 27, tzinfo=timezone.utc),
    )

    assert parse_pre_killzone_brief_job_id(job_id) == "LON1"


def test_parse_pre_killzone_brief_job_id_returns_none_for_unrelated_job_ids():
    assert parse_pre_killzone_brief_job_id("weekly_brief_std") is None
    assert parse_pre_killzone_brief_job_id("") is None
    assert parse_pre_killzone_brief_job_id(PRE_KILLZONE_BRIEF_JOB_PREFIX) is None
    assert parse_pre_killzone_brief_job_id(f"{PRE_KILLZONE_BRIEF_JOB_PREFIX}NOSUFFIX") is None


def test_missed_job_listener_invokes_sync_callback():
    scheduler = Scheduler()
    received: list[tuple[str, datetime]] = []

    def callback(job_id: str, scheduled: datetime) -> None:
        received.append((job_id, scheduled))

    scheduler.add_missed_job_listener(callback)

    fake_event = SimpleNamespace(
        job_id="pre_killzone_brief_LON1_202604290327",
        scheduled_run_time=datetime(2026, 4, 29, 3, 27, tzinfo=timezone.utc),
    )
    scheduler._on_job_missed(fake_event)

    assert received == [
        (
            "pre_killzone_brief_LON1_202604290327",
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
        job_id="pre_killzone_brief_LON1_202604290327",
        scheduled_run_time=datetime(2026, 4, 29, 3, 27, tzinfo=timezone.utc),
    )

    # Must not raise; the listener catches and logs the exception.
    scheduler._on_job_missed(fake_event)

    assert error_raised == ["pre_killzone_brief_LON1_202604290327"]


@pytest.mark.asyncio
async def test_missed_job_listener_dispatches_async_callback():
    scheduler = Scheduler()
    completed: list[str] = []

    async def async_callback(job_id: str, scheduled: datetime) -> None:
        await asyncio.sleep(0)
        completed.append(job_id)

    scheduler.add_missed_job_listener(async_callback)

    fake_event = SimpleNamespace(
        job_id="pre_killzone_brief_LON1_202604290327",
        scheduled_run_time=datetime(2026, 4, 29, 3, 27, tzinfo=timezone.utc),
    )
    scheduler._on_job_missed(fake_event)

    # Allow the scheduled task to run.
    await asyncio.sleep(0)
    await asyncio.sleep(0)

    assert completed == ["pre_killzone_brief_LON1_202604290327"]


@pytest.mark.asyncio
async def test_missed_job_listener_propagates_async_callback_errors_to_logger():
    scheduler = Scheduler()
    seen: list[str] = []

    async def async_callback(job_id: str, scheduled: datetime) -> None:
        seen.append(job_id)
        raise RuntimeError("async boom")

    scheduler.add_missed_job_listener(async_callback)

    fake_event = SimpleNamespace(
        job_id="pre_killzone_brief_LON1_202604290327",
        scheduled_run_time=datetime(2026, 4, 29, 3, 27, tzinfo=timezone.utc),
    )
    scheduler._on_job_missed(fake_event)

    await asyncio.sleep(0)
    await asyncio.sleep(0)

    # The async callback was invoked even though it raised; the wrapper
    # task swallows the exception via logger.exception.
    assert seen == ["pre_killzone_brief_LON1_202604290327"]
