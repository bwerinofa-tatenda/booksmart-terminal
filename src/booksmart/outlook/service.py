"""Runs the outlook for one product: load, build the sheet, ask, store, announce."""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any

import structlog

from booksmart.core.types import OutlookRunCompleted

from . import models
from .facts import OutlookUnavailable, build
from .loader import load_inputs
from .store import save_run

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

    from booksmart.core.event_bus import EventBus
    from booksmart.products.base import MarketHoursSpec

    from .facts import FactSheet

logger = structlog.get_logger(__name__)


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

    async def run_scheduled(self, frame: str, close_at: datetime) -> None:
        """One run for a candle close. It waits for a run in flight to end first."""
        await self._run(frame, "scheduled", close_at)

    async def _run(self, frame: str, trigger: str, close_at: datetime | None) -> None:
        async with self._lock:
            self._in_flight = frame
            try:
                run_id, status, generated_at = await self._once(frame, trigger, close_at)
            finally:
                self._in_flight = None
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
            sheet = build(self._root, inputs, frame)
            facts_text = sheet.render()
            result = await asyncio.to_thread(
                self._ask, sheet.product, facts_text, sheet.ids(), frame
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
