"""#68 / D147 â€” name the await the feed consumer is parked on.

D147 measured the ES feed consumer taking ZERO events for seven consecutive
minutes while the event loop stayed alive (lag 1.1-4.0 s): the queue filled at
the full arrival rate until the NATS server shed the client as a slow consumer.
So the consumer is not slow, it is suspended â€” and a duration alone does not
say on what. This reports the frame.

``asyncio.Task.get_stack()`` is NOT sufficient here, and the difference was
measured rather than assumed. It starts at the task's outermost coroutine frame
and walks ``f_back``, which for a *suspended* task is empty â€” so on a consumer
parked two coroutines deep it returns ONE frame (``process_feed``, which is
already known) plus that frame's source line. The chain of awaits hangs off
``cr_await``; walking it returns all three frames on the same task, ending at
``asyncio/locks.py:212 in wait`` â€” the point actually holding the consumer.
The DEEPEST frame is the answer, so it is reported last.
"""

from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Callable
from typing import Any

logger = logging.getLogger(__name__)

# The consumer ticks at >= 1 Hz even when the tape is silent, because
# `stream_with_idle_ticks` yields None on a 1 s timeout. Ten seconds without a
# tick is therefore unambiguous suspension, not quiet.
_DEFAULT_STALL_SECONDS = 10.0
_DEFAULT_POLL_SECONDS = 2.0
_DEFAULT_FRAME_LIMIT = 40


class FeedConsumerWatchdog:
    """Watches one task's forward progress and reports where it parks."""

    def __init__(
        self,
        *,
        stall_seconds: float = _DEFAULT_STALL_SECONDS,
        poll_seconds: float = _DEFAULT_POLL_SECONDS,
        frame_limit: int = _DEFAULT_FRAME_LIMIT,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._stall_seconds = stall_seconds
        self._poll_seconds = poll_seconds
        self._frame_limit = frame_limit
        self._clock = clock

        self._ticks = 0
        self._last_tick_count = 0
        self._last_progress_at = clock()
        self._stalled = False

        self.stalls_detected = 0
        self.longest_stall_seconds = 0.0

    def tick(self) -> None:
        """Called by the consumer once per loop iteration."""
        self._ticks += 1

    def format_stack(self, task: Any) -> str:
        """The await chain, outermost first â€” the LAST line is where it parks."""
        try:
            coro = task.get_coro()
            lines: list[str] = []
            seen: set[int] = set()
            while coro is not None and len(lines) < self._frame_limit:
                if id(coro) in seen:
                    break
                seen.add(id(coro))
                frame = (
                    getattr(coro, "cr_frame", None)
                    or getattr(coro, "gi_frame", None)
                    or getattr(coro, "ag_frame", None)
                )
                if frame is None:
                    break
                lines.append(
                    f'  File "{frame.f_code.co_filename}", line {frame.f_lineno}, '
                    f"in {frame.f_code.co_name}"
                )
                coro = (
                    getattr(coro, "cr_await", None)
                    or getattr(coro, "ag_await", None)
                    or getattr(coro, "gi_yieldfrom", None)
                )
            if not lines:
                return "<no coroutine frames â€” task not suspended in a coroutine>"
            return "\n".join(lines)
        except Exception as e:  # a probe must never take down what it watches
            return f"<stack unavailable: {e!r}>"

    def observe(self, task: Any) -> None:
        """One poll. Separated from :meth:`watch` so it is testable on a clock."""
        now = self._clock()

        if self._ticks != self._last_tick_count:
            if self._stalled:
                parked_for = now - self._last_progress_at
                self.longest_stall_seconds = max(self.longest_stall_seconds, parked_for)
                logger.warning(
                    "Feed consumer resumed after %.1fs parked", parked_for
                )
                self._stalled = False
            self._last_tick_count = self._ticks
            self._last_progress_at = now
            return

        if self._stalled:
            return

        parked_for = now - self._last_progress_at
        if parked_for < self._stall_seconds:
            return

        self._stalled = True
        self.stalls_detected += 1
        self.longest_stall_seconds = max(self.longest_stall_seconds, parked_for)
        logger.error(
            "Feed consumer has taken no events for %.1fs â€” the NATS queue is "
            "filling at the full arrival rate and will be shed as a slow "
            "consumer (#68/D147). Parked at, deepest await LAST:\n%s",
            parked_for,
            self.format_stack(task),
        )

    async def watch(self, task: Any) -> None:
        # Announced before the first poll, and unconditionally. Everything else
        # here is silent until a stall, so without this line a quiet log is
        # indistinguishable from a watchdog that never started — which is
        # exactly the ambiguity the first 20 minutes after the 271cbba deploy
        # produced. The thresholds are echoed so the line describes THIS
        # instance rather than the module defaults.
        logger.info(
            "Feed consumer watchdog armed: will report the parked await after "
            "%.1fs without a tick, polling every %.1fs (#68/D147)",
            self._stall_seconds,
            self._poll_seconds,
        )
        while not task.done():
            await asyncio.sleep(self._poll_seconds)
            try:
                self.observe(task)
            except Exception:
                logger.exception("Feed consumer watchdog poll failed")
