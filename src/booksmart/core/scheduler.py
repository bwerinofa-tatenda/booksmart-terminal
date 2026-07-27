"""APScheduler wrapper for managing scheduled jobs.

Manages: options fetch schedule, calendar refresh, AI analysis cycles,
         calendar broadcast.
"""

from __future__ import annotations

import asyncio
import inspect
import logging
from datetime import datetime, timedelta
from typing import Any, Awaitable, Callable

from apscheduler.events import EVENT_JOB_MISSED, JobExecutionEvent
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.date import DateTrigger
from apscheduler.triggers.interval import IntervalTrigger

logger = logging.getLogger(__name__)


MissedJobCallback = Callable[[str, datetime], Awaitable[None] | None]


class Scheduler:
    """Wraps APScheduler's ``AsyncIOScheduler`` with convenience methods.

    Features:
    - Graceful shutdown
    - Missed-job handling (coalesce = True so a job that misses its slot runs once, not N times)
    - Structured logging of add/remove/fire events
    - Optional missed-job callback so callers can react when APScheduler skips a
      job past its misfire grace (e.g. host suspend → wake).
    """

    def __init__(self, timezone: str = "UTC") -> None:
        self._scheduler = AsyncIOScheduler(
            timezone=timezone,
            job_defaults={
                "coalesce": True,  # missed runs → single catch-up
                "max_instances": 1,  # prevent overlapping runs
                "misfire_grace_time": 60,  # seconds of leeway
            },
        )
        self._missed_job_callbacks: list[MissedJobCallback] = []
        self._scheduler.add_listener(self._on_job_missed, EVENT_JOB_MISSED)

    def add_missed_job_listener(self, callback: MissedJobCallback) -> None:
        """Register a callback fired when APScheduler reports a missed job.

        The callback receives ``(job_id, scheduled_run_time_utc)``. It is
        invoked synchronously from APScheduler's listener thread, so async
        work must be dispatched via ``asyncio.run_coroutine_threadsafe`` or
        a thread-safe queue.
        """
        self._missed_job_callbacks.append(callback)

    def _on_job_missed(self, event: JobExecutionEvent) -> None:
        scheduled = event.scheduled_run_time
        logger.warning(
            "Scheduled job missed: id=%s scheduled_run_time=%s",
            event.job_id,
            scheduled.isoformat() if scheduled is not None else "<unknown>",
        )
        for callback in list(self._missed_job_callbacks):
            try:
                result = callback(event.job_id, scheduled)
            except Exception:
                logger.exception(
                    "Missed-job callback failed for job %s", event.job_id
                )
                continue
            if inspect.isawaitable(result):
                try:
                    loop = asyncio.get_running_loop()
                except RuntimeError:
                    logger.exception(
                        "Cannot dispatch async missed-job callback for %s: "
                        "no running event loop",
                        event.job_id,
                    )
                    continue
                loop.create_task(self._run_missed_job_coro(event.job_id, result))

    @staticmethod
    async def _run_missed_job_coro(job_id: str, awaitable: Awaitable[None]) -> None:
        try:
            await awaitable
        except Exception:
            logger.exception("Async missed-job callback failed for job %s", job_id)

    def start(self) -> None:
        """Start the scheduler."""
        self._scheduler.start()
        logger.info("Scheduler started (jobs: %d)", len(self._scheduler.get_jobs()))

    async def shutdown(self) -> None:
        """Gracefully shut down, waiting for running jobs to finish."""
        self._scheduler.shutdown(wait=True)
        logger.info("Scheduler shut down")

    # ── Job management ──────────────────────────────────────────────────────

    def add_interval_job(
        self,
        func: Callable,
        *,
        minutes: int = 0,
        seconds: int = 0,
        job_id: str | None = None,
        args: list | None = None,
        kwargs: dict | None = None,
        phase_offset_seconds: int = 0,
    ) -> str:
        """Schedule a function to run at a fixed interval.

        ``phase_offset_seconds`` shifts every fire later by that much; the
        interval itself is unchanged. Two processes started by one ``compose
        up`` share a boot instant, so an interval job added at boot has the
        SAME phase in both and collides on every fire — permanently, since
        equal intervals never drift apart. A per-process offset is what
        separates them. Left at 0 the trigger is built exactly as before.
        """
        trigger_kwargs: dict[str, Any] = {}
        if phase_offset_seconds:
            # IntervalTrigger's own default start_date is ``now + interval``, so
            # the first fire is one interval out. Reproduce that and add the
            # offset — ``now + offset`` would instead pull the first run forward
            # into boot, when everything else is still warming up.
            trigger_kwargs["start_date"] = datetime.now(self._scheduler.timezone) + timedelta(
                minutes=minutes, seconds=seconds + phase_offset_seconds
            )
        job = self._scheduler.add_job(
            func,
            IntervalTrigger(minutes=minutes, seconds=seconds, **trigger_kwargs),
            id=job_id,
            args=args or [],
            kwargs=kwargs or {},
            replace_existing=True,
        )
        phase = f", phase +{phase_offset_seconds}s" if phase_offset_seconds else ""
        logger.info("Added interval job %s (every %dm %ds%s)", job.id, minutes, seconds, phase)
        return job.id

    def add_cron_job(
        self,
        func: Callable,
        *,
        hour: int | str | None = None,
        minute: int | str | None = None,
        day_of_week: str | None = None,
        job_id: str | None = None,
        args: list | None = None,
        kwargs: dict | None = None,
    ) -> str:
        """Schedule a function with a cron-like trigger."""
        trigger_kwargs: dict[str, Any] = {}
        if hour is not None:
            trigger_kwargs["hour"] = hour
        if minute is not None:
            trigger_kwargs["minute"] = minute
        if day_of_week is not None:
            trigger_kwargs["day_of_week"] = day_of_week

        job = self._scheduler.add_job(
            func,
            CronTrigger(**trigger_kwargs),
            id=job_id,
            args=args or [],
            kwargs=kwargs or {},
            replace_existing=True,
        )
        logger.info("Added cron job %s (%s)", job.id, trigger_kwargs)
        return job.id

    def add_date_job(
        self,
        func: Callable,
        *,
        run_date: datetime,
        job_id: str | None = None,
        args: list | None = None,
        kwargs: dict | None = None,
    ) -> str:
        """Schedule a function to run once at an exact datetime."""
        job = self._scheduler.add_job(
            func,
            DateTrigger(run_date=run_date),
            id=job_id,
            args=args or [],
            kwargs=kwargs or {},
            replace_existing=True,
        )
        logger.info("Added date job %s (run_date=%s)", job.id, run_date.isoformat())
        return job.id

    def remove_job(self, job_id: str) -> None:
        try:
            self._scheduler.remove_job(job_id)
            logger.info("Removed job %s", job_id)
        except Exception:
            logger.warning("Job %s not found for removal", job_id)

    def remove_jobs_with_prefix(self, prefix: str) -> int:
        """Remove all jobs whose id starts with the provided prefix."""
        removed = 0
        for job in list(self._scheduler.get_jobs()):
            if job.id and job.id.startswith(prefix):
                try:
                    self._scheduler.remove_job(job.id)
                    removed += 1
                except Exception:
                    logger.warning("Job %s not found for removal", job.id)
        if removed:
            logger.info("Removed %d jobs with prefix %s", removed, prefix)
        return removed

    def get_jobs(self) -> list:
        return self._scheduler.get_jobs()
