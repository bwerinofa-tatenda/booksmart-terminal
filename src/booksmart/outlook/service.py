"""Runs the outlook for one product: load, build the sheet, ask, store, announce."""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any

import structlog

from booksmart.core.types import OutlookRunCompleted

from . import models, schedule
from .facts import OutlookUnavailable, build
from .loader import load_inputs
from .store import save_run

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

    from booksmart.core.event_bus import EventBus
    from booksmart.products.base import MarketHoursSpec

    from .facts import FactSheet

logger = structlog.get_logger(__name__)

SCHEDULE_ERROR_WAIT_S = 30


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _model_id(label: str | None) -> str | None:
    return next((model["id"] for model in models.MODELS if model["label"] == label), None)


def _stored_facts(sheet: FactSheet, facts_text: str) -> dict[str, Any]:
    return {
        "head": facts_text.split("\n", 1)[0],
        "facts": [{"id": fact.id, "lean": fact.lean, "text": fact.text} for fact in sheet.facts],
    }


class OutlookService:
    """One product's outlook runs, one at a time."""

    def __init__(
        self,
        *,
        root: str,
        bar_repo: Any,
        pg_session_factory: Any,
        market_hours: MarketHoursSpec,
        event_bus: EventBus,
        load: Callable[..., Awaitable[Any]] = load_inputs,
        ask: Callable[..., dict] = models.ask,
        clock: Callable[[], datetime] = _utc_now,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> None:
        self._root = root
        self._bar_repo = bar_repo
        self._pg_session_factory = pg_session_factory
        self._market_hours = market_hours
        self._event_bus = event_bus
        self._load = load
        self._ask = ask
        self._clock = clock
        self._sleep = sleep
        self._lock = asyncio.Lock()
        self._in_flight: str | None = None
        # A request holds its claim here from its acceptance until its run takes the lock.
        self._requested: str | None = None
        self._armed: dict[str, datetime] | None = None
        self._tasks: set[asyncio.Task] = set()

    async def run_scheduled(self, frame: str, close_at: datetime) -> None:
        """One run for a candle close or a session open. It waits for a run in flight to end."""
        await self._run(frame, "scheduled", close_at)

    def request_run(self, frame: str) -> tuple[bool, str | None]:
        """Start one run on demand, or name the frame of the run that is in the way.

        Not a coroutine: the check and the claim can't be split by another task.
        """
        busy = self._in_flight or self._requested
        if busy:
            return False, busy
        self._requested = frame
        task = asyncio.create_task(self._run(frame, "on_demand", None))
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)
        return True, None

    async def tick(self, now: datetime) -> datetime:
        """Run the frames due at ``now`` and return the next time a frame is due."""
        if self._armed is None:
            tz = self._market_hours.tz
            self._armed = {
                frame: schedule.next_refresh(now, frame, tz=tz) for frame in schedule.SCHEDULED
            }
            logger.info(
                "outlook.schedule_armed",
                root=self._root,
                **{f"due_{frame}": due.isoformat() for frame, due in self._armed.items()},
            )
        else:
            runs, self._armed = schedule.due_runs(now, self._armed, self._market_hours)
            for frame, close_at in runs:
                await self.run_scheduled(frame, close_at)
        return min(self._armed.values())

    async def schedule_loop(self) -> None:
        """Tick at each armed time until cancelled."""
        while True:
            try:
                now = self._clock()
                wake = await self.tick(now)
                wait = max(0, (wake - now).total_seconds())
            except Exception:
                logger.warning("outlook.schedule_error", root=self._root, exc_info=True)
                wait = SCHEDULE_ERROR_WAIT_S
            await self._sleep(wait)

    async def _run(self, frame: str, trigger: str, close_at: datetime | None) -> None:
        try:
            await self._lock.acquire()
        finally:
            if trigger == "on_demand":
                self._requested = None
        try:
            self._in_flight = frame
            run_id, status, generated_at = await self._once(frame, trigger, close_at)
        finally:
            self._in_flight = None
            self._lock.release()
        await self._event_bus.publish(
            OutlookRunCompleted(
                id=run_id, frame=frame, trigger=trigger, status=status, timestamp=generated_at
            )
        )
        logger.info(
            "outlook.run_completed",
            root=self._root,
            frame=frame,
            trigger=trigger,
            status=status,
            id=run_id,
        )

    async def _once(
        self, frame: str, trigger: str, close_at: datetime | None
    ) -> tuple[int | None, str, datetime]:
        as_of = self._clock()
        sheet: FactSheet | None = None
        facts_text: str | None = None
        result: dict | None = None
        error: str | None = None
        try:
            inputs = await self._load(
                root=self._root,
                as_of=as_of,
                frame=frame,
                bar_repo=self._bar_repo,
                pg_session_factory=self._pg_session_factory,
                market_hours=self._market_hours,
            )
            sheet = await asyncio.to_thread(build, self._root, inputs, frame)
            facts_text = await asyncio.to_thread(sheet.render)
            result = await asyncio.to_thread(
                self._ask, sheet.product, facts_text, sheet.ids(), frame, **sheet.checks
            )
            status = "answered" if result["answer"] is not None else "no_answer"
        except OutlookUnavailable as exc:
            status, error = "unavailable", str(exc)
        except Exception:
            status = "failed"
            logger.warning("outlook.run_failed", root=self._root, frame=frame, exc_info=True)

        generated_at = self._clock()
        answer = result.get("answer") if result else None
        answered = status == "answered" and answer is not None
        run_id = await save_run(
            instrument=self._root,
            contract=sheet.contract if sheet else None,
            generated_at=generated_at,
            as_of=as_of,
            frame=frame,
            close_at=close_at,
            trigger=trigger,
            status=status,
            permission=answer.get("permission") if answered else None,
            confidence=answer.get("confidence") if answered else None,
            answer=answer,
            facts=_stored_facts(sheet, facts_text) if sheet and facts_text is not None else None,
            model=_model_id(result.get("model")) if result else None,
            attempts=result.get("attempts") if result else None,
            error=error,
        )
        return run_id, status, generated_at
