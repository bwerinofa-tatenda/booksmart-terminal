"""#68 / D147 — the probe that names the await the feed consumer is parked on.

D147 measured the ES consumer taking ZERO events for seven consecutive minutes
while the event loop stayed alive (lag 1.1-4.0 s). A duration alone would leave
the diagnosis exactly where it is, so the load-bearing behaviour is not "it
noticed" — it is "the report names the frame, and the frame is the right one".

The stack tests drive REAL suspended tasks rather than a stand-in with a
``print_stack`` method, because a mock cannot tell the two implementations
apart. Measured against the stdlib on the same parked task,
``Task.print_stack()`` emits ONE frame and the ``cr_await`` walk emits three —
but print_stack also prints that one frame's *source line*, which in a
two-deep chain happens to contain the callee's name. So "the inner name
appears somewhere" is satisfied by both and pins nothing;
``test_the_chain_descends_past_the_outermost_frame`` is the assertion that
actually separates them.
"""

from __future__ import annotations

import asyncio

import pytest

from booksmart.monitoring.consumer_stall import FeedConsumerWatchdog


class _Clock:
    """Hand-advanced monotonic clock — no sleeping, no wall-time flake."""

    def __init__(self) -> None:
        self.now = 1_000.0

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


def _watchdog(clock: _Clock, **kw) -> FeedConsumerWatchdog:
    return FeedConsumerWatchdog(stall_seconds=10.0, clock=clock, **kw)


async def _park_a_task():
    """A task suspended two coroutines deep, both named for the assertions."""
    never = asyncio.Event()

    async def parked_on_a_named_await() -> None:
        await never.wait()

    async def consumer_body() -> None:
        await parked_on_a_named_await()

    task = asyncio.create_task(consumer_body())
    for _ in range(3):  # let it run up to the await and suspend there
        await asyncio.sleep(0)
    return task


async def _release(task) -> None:
    task.cancel()
    await asyncio.gather(task, return_exceptions=True)


class TestItDistinguishesParkedFromIdle:
    def test_a_consumer_that_keeps_ticking_is_never_reported(self):
        clock = _Clock()
        wd = _watchdog(clock)
        for _ in range(20):
            wd.tick()
            clock.advance(5.0)
            wd.observe(None)
        assert wd.stalls_detected == 0

    def test_no_tick_past_the_threshold_is_reported(self):
        clock = _Clock()
        wd = _watchdog(clock)
        wd.tick()
        wd.observe(None)
        clock.advance(11.0)
        wd.observe(None)
        assert wd.stalls_detected == 1

    def test_no_tick_below_the_threshold_is_not_reported(self):
        # 9.0 < 10.0, pinned as its own case so the threshold cannot drift
        # upward unnoticed and start swallowing real stalls.
        clock = _Clock()
        wd = _watchdog(clock)
        wd.tick()
        wd.observe(None)
        clock.advance(9.0)
        wd.observe(None)
        assert wd.stalls_detected == 0

    def test_one_episode_reports_once_not_once_per_poll(self):
        clock = _Clock()
        wd = _watchdog(clock)
        wd.tick()
        wd.observe(None)
        for _ in range(30):
            clock.advance(11.0)
            wd.observe(None)
        assert wd.stalls_detected == 1

    def test_resuming_re_arms_it_for_the_next_episode(self):
        clock = _Clock()
        wd = _watchdog(clock)
        wd.tick()
        wd.observe(None)
        clock.advance(11.0)
        wd.observe(None)
        wd.tick()  # consumer comes back
        clock.advance(1.0)
        wd.observe(None)
        clock.advance(11.0)
        wd.observe(None)
        assert wd.stalls_detected == 2

    def test_the_reported_duration_is_the_time_since_the_last_tick(self):
        # 47.0 because that is how long it was parked — not the poll interval
        # and not the 10.0 threshold.
        clock = _Clock()
        wd = _watchdog(clock)
        wd.tick()
        wd.observe(None)
        clock.advance(47.0)
        wd.observe(None)
        assert wd.longest_stall_seconds == pytest.approx(47.0)


class TestItNamesTheFrame:
    """The whole point of the probe."""

    @pytest.mark.asyncio
    async def test_the_stack_names_the_function_holding_the_await(self):
        wd = _watchdog(_Clock())
        task = await _park_a_task()
        try:
            assert "parked_on_a_named_await" in wd.format_stack(task)
        finally:
            await _release(task)

    @pytest.mark.asyncio
    async def test_the_stack_keeps_the_caller_too_so_the_path_is_readable(self):
        wd = _watchdog(_Clock())
        task = await _park_a_task()
        try:
            assert "consumer_body" in wd.format_stack(task)
        finally:
            await _release(task)

    @pytest.mark.asyncio
    async def test_the_deepest_await_is_reported_LAST(self):
        # The log says "deepest await LAST", and an operator reads the bottom
        # line first. If the order flips, the report points at the wrong frame.
        wd = _watchdog(_Clock())
        task = await _park_a_task()
        try:
            lines = wd.format_stack(task).splitlines()
            outer = next(i for i, ln in enumerate(lines) if "consumer_body" in ln)
            inner = next(
                i for i, ln in enumerate(lines) if "parked_on_a_named_await" in ln
            )
            assert outer < inner
        finally:
            await _release(task)

    @pytest.mark.asyncio
    async def test_the_chain_descends_past_the_outermost_frame(self):
        # THE discriminating assertion. `Task.get_stack()` walks `f_back` from
        # the outermost coroutine frame, which is empty while suspended, so it
        # yields exactly ONE line here. Anything that reports only the outermost
        # frame reports `process_feed` in production — the thing already known.
        # Three frames: the two coroutines below, plus the primitive they park
        # in, which is the answer the probe exists to give.
        wd = _watchdog(_Clock())
        task = await _park_a_task()
        try:
            lines = wd.format_stack(task).splitlines()
            assert len(lines) >= 3
            assert "consumer_body" not in lines[-1]
            assert "parked_on_a_named_await" not in lines[-1]
        finally:
            await _release(task)

    @pytest.mark.asyncio
    async def test_a_task_that_is_not_suspended_says_so_rather_than_lying(self):
        wd = _watchdog(_Clock())

        async def finishes_immediately() -> None:
            return None

        task = asyncio.create_task(finishes_immediately())
        await task
        assert "no coroutine frames" in wd.format_stack(task)

    def test_a_stack_that_cannot_be_read_degrades_instead_of_raising(self):
        # The probe must never be able to take down the process it watches.
        class _Hostile:
            def get_coro(self):
                raise RuntimeError("no stack for you")

        wd = _watchdog(_Clock())
        assert "no stack for you" in wd.format_stack(_Hostile())


class TestItReportsWhatItSaw:
    @pytest.mark.asyncio
    async def test_the_stall_report_carries_the_frame(self, caplog):
        clock = _Clock()
        wd = _watchdog(clock)
        task = await _park_a_task()
        try:
            wd.tick()
            wd.observe(task)
            clock.advance(11.0)
            with caplog.at_level("ERROR"):
                wd.observe(task)
            assert "parked_on_a_named_await" in caplog.text
        finally:
            await _release(task)

    def test_the_stall_report_carries_the_duration(self, caplog):
        clock = _Clock()
        wd = _watchdog(clock)
        wd.tick()
        wd.observe(None)
        clock.advance(63.0)
        with caplog.at_level("ERROR"):
            wd.observe(None)
        assert "63" in caplog.text


class TestItSaysItStarted:
    """The probe is silent by design until a stall, which makes "armed and
    quiet" indistinguishable from "never started" — and the live 20-minute
    window after the 271cbba deploy produced exactly that ambiguity. One line
    at startup resolves it.
    """

    @pytest.mark.asyncio
    async def test_watch_announces_itself_before_it_polls(self, caplog):
        # Both values differ from the module defaults (10.0 / 2.0) AND survive
        # the "%.1f" the message formats them with. An earlier version passed
        # poll_seconds=0.01, which renders as "0.0" and so could not be told
        # apart from a hardcoded default — the poll mutation survived it.
        wd = FeedConsumerWatchdog(stall_seconds=7.5, poll_seconds=3.5)
        done = asyncio.create_task(asyncio.sleep(0))
        await done

        with caplog.at_level("INFO"):
            await wd.watch(done)  # returns immediately: the task is done

        # It must announce even when the loop body never runs, or the line is
        # not evidence that the watchdog was armed. Exactly once, so announcing
        # from inside the poll loop cannot pass by arriving late or repeatedly.
        armed = [r for r in caplog.records if "watchdog" in r.getMessage().lower()]
        assert len(armed) == 1
        message = armed[0].getMessage()

        # BOTH thresholds it reports must be the ones in force, not the module
        # defaults, or the line cannot be trusted to describe THIS instance.
        # The negatives are scoped to this record: asserted over caplog.text an
        # unrelated INFO line carrying "2.0" would fail this for the wrong reason.
        assert "10.0" not in message and "2.0" not in message

        # Each number must be attached to ITS OWN label. Asserting only that both
        # appear somewhere lets the two logger arguments be swapped -- the message
        # still carries "7.5" and "3.5", still omits both defaults, and reads
        # "after 3.5s ... every 7.5s", i.e. it passes while describing a watchdog
        # that does not exist. The stall is the bigger number here so the swap is
        # visible rather than merely wrong.
        assert "after 7.5s without a tick" in message
        assert "polling every 3.5s" in message
