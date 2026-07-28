"""A feed gap must not wipe delta's timeframe windows (#117).

WHAT this pins: a reconnect calls ``DeltaTracker.on_feed_gap()``, which retains
every accumulator. A genuine session boundary still calls ``reset_session()``
and a contract roll still calls ``reset()``, and both still clear.

WHY it matters, measured on 2026-07-27: a NATS blip at 19:56:12 (10 seconds of
downtime) took GC's 8h delta window from **14,948 trades to 1**. Half an hour
after data resumed it had recovered to 373 — 2.5% of its former depth — and the
8h delta would have been reading over ~25 minutes of tape for the following
eight hours. The log chain was ``NATS reconnected`` → ``Feed reconnected —
resetting indicator state`` → ``DeltaTracker session reset``, one second apart.

The inversion this fixes is the giveaway: the SCHEDULED hour-long CME break
already preserved the windows (``clear_delta_windows=False`` in
``disconnect_market_feeds``), while a ten-second network blip cleared them,
because ``on_feed_reconnected`` took the ``clear_delta_windows=True`` default
and so classified itself as a session end.

WHY the fix differs from SVI's, which is the same defect one indicator over:
``SVITracker.on_feed_gap`` drops its in-flight bucket, because SVI buckets are
VOLUME-keyed and an open one really does straddle the gap. Delta's are keyed on
the wall-clock second (``tracker.py`` ``on_trade``: ``if second !=
self._current_second``), so every trade in the open bucket landed before the gap
and the next trade — being in a later second — flushes it through the normal
path. Nothing straddles, so delta drops nothing.

Assertions drive the REAL tracker through its REAL ``on_trade`` path rather than
poking ``_states`` directly, because the thing under test is what survives a gap
in the state the live tape actually builds.
"""

from __future__ import annotations

import ast
import inspect
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.event_bus import EventBus
from booksmart.core.types import Side, TradeEvent
from booksmart.indicators.delta.tracker import DeltaTracker

_BASE_TS = datetime(2026, 7, 27, 12, 0, 0, tzinfo=timezone.utc)

# The count is arbitrary and small; the live regression was 14,948. Held as a
# local literal so it cannot be confused with anything the tracker computes.
_SECONDS_OF_TAPE = 40


async def _warmed_tracker(
    n_seconds: int = _SECONDS_OF_TAPE, base: datetime = _BASE_TS
) -> DeltaTracker:
    """A tracker carrying ``n_seconds`` of flushed one-second buckets.

    One trade per distinct second, so each new second flushes the previous one.
    A final trailing trade leaves the last second in flight, exactly as a live
    tape does at any instant.

    ``base`` is overridable because ``window_fill_pct`` is measured against the
    wall clock: tape pinned to a fixed date is one window-wide hole, which would
    satisfy a "the hole is visible" assertion without the hole under test.
    """
    tracker = DeltaTracker(event_bus=EventBus())
    for index in range(n_seconds + 1):
        await tracker.on_trade(
            TradeEvent(
                instrument="GCQ6",
                exchange_timestamp=base + timedelta(seconds=index),
                price=2000.0 + index,
                volume=10,
                side=Side.BUY if index % 2 == 0 else Side.SELL,
            )
        )
    # n_seconds flushed, the (n+1)th still open.
    assert len(tracker._states["8h"].buckets) == n_seconds
    return tracker


def _window_depths(tracker: DeltaTracker) -> dict[str, int]:
    return {name: len(state.buckets) for name, state in tracker._states.items()}


class TestFeedGapRetainsState:
    @pytest.mark.asyncio
    async def test_every_timeframe_window_survives(self):
        """THE defect. A ten-second blip must not cost eight hours of tape."""
        tracker = await _warmed_tracker()
        before = _window_depths(tracker)
        assert before["8h"] == _SECONDS_OF_TAPE

        tracker.on_feed_gap()

        assert _window_depths(tracker) == before

    @pytest.mark.asyncio
    async def test_session_cvd_survives(self):
        """The session did not end, so its running total must not restart.

        ``session_monitor`` owns this accumulator and resets it on the killzone
        boundary; zeroing it on a network event desynchronises it from the
        killzone it is supposed to measure.
        """
        tracker = await _warmed_tracker()
        cvd = tracker._session_cvd
        buys, sells = tracker._session_buy_volume, tracker._session_sell_volume
        full = tracker._full_session_cvd
        assert buys and sells  # the fixture must actually have moved them

        tracker.on_feed_gap()

        assert tracker._session_cvd == cvd
        assert tracker._session_buy_volume == buys
        assert tracker._session_sell_volume == sells
        assert tracker._full_session_cvd == full

    @pytest.mark.asyncio
    async def test_the_in_flight_second_is_kept_and_still_flushes(self):
        """The divergence from SVI, stated as behaviour rather than as a comment.

        The open bucket holds a COMPLETE second — every trade in it landed
        before the gap — so dropping it the way SVI does would discard a real
        second of tape. It must survive the gap and then flush normally when the
        next trade arrives in a later second.
        """
        tracker = await _warmed_tracker()
        open_bucket = tracker._current_bucket
        assert open_bucket.trade_count == 1
        depth_before = len(tracker._states["8h"].buckets)

        tracker.on_feed_gap()

        assert tracker._current_bucket is open_bucket
        assert tracker._current_bucket.trade_count == 1

        # Feed resumes well after the gap; the pre-gap second must land.
        await tracker.on_trade(
            TradeEvent(
                instrument="GCQ6",
                exchange_timestamp=_BASE_TS + timedelta(seconds=9999),
                price=2100.0,
                volume=7,
                side=Side.BUY,
            )
        )
        assert len(tracker._states["8h"].buckets) == depth_before + 1
        assert tracker._states["8h"].buckets[-1] is open_bucket

    @pytest.mark.asyncio
    async def test_gap_does_not_invent_data(self):
        """Safety property: retaining state must not fabricate post-gap tape.

        The windows keep their pre-gap depth and nothing more — the outage
        reads as a hole, which is what it was. If this ever shows growth, the
        gap handler has started synthesising buckets.
        """
        tracker = await _warmed_tracker()
        before = _window_depths(tracker)

        tracker.on_feed_gap()
        tracker.on_feed_gap()  # a flapping feed must be idempotent

        assert _window_depths(tracker) == before


class TestSessionEndStillClears:
    @pytest.mark.asyncio
    async def test_reset_session_still_clears_windows(self):
        """THE CONTROL. If this ever matches the gap tests, ``on_feed_gap`` has
        stopped being a distinct thing and the session boundary is broken."""
        tracker = await _warmed_tracker()
        assert len(tracker._states["8h"].buckets) == _SECONDS_OF_TAPE

        tracker.reset_session()

        assert all(depth == 0 for depth in _window_depths(tracker).values())
        assert tracker._session_cvd == 0

    @pytest.mark.asyncio
    async def test_reset_session_without_clear_windows_still_zeroes_cvd(self):
        """The daily-break path is untouched by this change.

        ``disconnect_market_feeds`` passes ``clear_delta_windows=False`` on the
        routine CME break so the trailing windows survive it. That behaviour
        predates #117 and must not have moved.
        """
        tracker = await _warmed_tracker()

        tracker.reset_session(clear_windows=False)

        assert len(tracker._states["8h"].buckets) == _SECONDS_OF_TAPE
        assert tracker._session_cvd == 0

    @pytest.mark.asyncio
    async def test_contract_roll_still_clears_everything(self):
        tracker = await _warmed_tracker()

        tracker.reset("GCZ6")

        assert all(depth == 0 for depth in _window_depths(tracker).values())
        assert tracker._session_cvd == 0
        assert tracker._full_session_cvd == 0
        assert tracker._instrument == "GCZ6"


class TestWindowFillPctSeesTheHole:
    """A SECOND defect in the same scenario, found reviewing #117 (D103), now fixed.

    #117 made the windows SURVIVE a gap. That is right, and it exposed the next
    question: a survived window is mostly hole, and nothing downstream could
    tell.

    ``window_fill_pct`` is the field four live consumers use as exactly that
    warmth gate — ``flow_absorption.on_delta_update`` (``min_window_fill_pct``,
    default 0.5, and failing it freezes the timeframe entirely),
    ``prompt_builder._format_reward_check`` (the same 0.5, hardcoded), the same
    ``_format_reward_check`` reached a second way through
    ``specialists/adapters.py`` as the ``FlowRewardAdapter`` cross-input to the
    liquidity specialist (D112), and the persisted row itself. It WAS computed
    as a SPAN, ``(last_ts - first_ts) / window_seconds``, so tape at both ends
    of a window spanned the whole of it however large the hole between them.
    ``_flush_second`` returns early on ``trade_count == 0``, so a hole appends
    no buckets and leaves nothing to read the hole off.

    It is now time-COVERAGE: wall-clock reach MINUS every hole longer than
    ``_gap_threshold``. Both halves are load-bearing and each test below kills a
    different wrong repair, because both were measured and both are wrong alone:

    * WALL CLOCK alone still reads 0.7500 on the gap case. The hole is INTERIOR,
      and tape at both ends of a window spans the whole of it whatever the
      reference point is. It does fix the TRAILING hole (feed still down: 0.7500
      → 0.0027), which is a different shape. Killed by ``honest_ceiling`` below;
    * ``bucket_count / window_seconds`` reads the gap case right (0.0029) and
      healthy QUIET tape wrong — one trade every 5s across a complete 4h window
      scores 0.1999 and would be frozen out by the same 0.5 gate. Overnight GC
      (02:00–07:00 UTC, 7d) runs a p01 of 3 trades/min, so that is the live
      shape, not a synthetic one. Killed by
      ``test_quiet_but_connected_tape_still_reads_warm``.

    The field used to conflate REACH (does the window extend back far enough)
    with CONTINUITY (is there a hole), and computed only reach. See D108.

    ``elapsed_seconds`` is still wrong by the same span, which makes
    ``delta_rate`` (delta ÷ elapsed) read a gap-sized denominator — 2.32/min
    here for a delta that accrued inside 42 seconds. Left alone deliberately:
    repairing it moves ``delta_rate`` for every consumer and the persisted
    column, which is a separate blast radius from the gated field.
    """

    # Shorter than the 4h window under test, so the pre-gap buckets stay inside
    # the cutoff and the window spans the hole instead of dropping it.
    _GAP_SECONDS = 3 * 60 * 60
    # Local literals. The window length is asserted against the tracker below so
    # the ceiling cannot be computed from the same number the tracker used.
    _WINDOW_SECONDS = 14400
    _CONSUMER_GATE = 0.5

    @pytest.mark.asyncio
    async def test_a_window_that_is_mostly_hole_does_not_read_warm(self):
        # Anchored so the RESUMED tape lands on the wall clock the tracker reads.
        # Otherwise the window is stale end to end and reads empty for a reason
        # that has nothing to do with the interior hole under test.
        base = (
            datetime.now(timezone.utc).replace(microsecond=0)
            - timedelta(seconds=self._GAP_SECONDS + 1)
        )
        tracker = await _warmed_tracker(base=base)

        tracker.on_feed_gap()

        # TWO trades, in distinct seconds. window_fill_pct is computed from
        # FLUSHED buckets only (get_state folds the in-flight bucket into the
        # volumes but not into the fill), so one resume trade would leave the
        # newest bucket still pre-gap and the hole unmeasured.
        for offset in (self._GAP_SECONDS, self._GAP_SECONDS + 1):
            await tracker.on_trade(
                TradeEvent(
                    instrument="GCQ6",
                    exchange_timestamp=base + timedelta(seconds=offset),
                    price=2100.0,
                    volume=7,
                    side=Side.BUY,
                )
            )

        row = tracker.get_state("GCQ6")["timeframes"]["4h"]
        assert row["window_seconds"] == self._WINDOW_SECONDS

        # 40 pre-gap seconds, the second that was in flight across the gap, and
        # the first post-gap second — 42 one-second buckets. A bucket covers one
        # second, so the window cannot honestly claim more coverage than that,
        # ~0.3%. Written from the fixture's own literals, never from the row.
        seconds_of_tape = _SECONDS_OF_TAPE + 2
        honest_ceiling = seconds_of_tape / self._WINDOW_SECONDS

        assert row["window_fill_pct"] <= honest_ceiling
        assert row["window_fill_pct"] < self._CONSUMER_GATE

    @pytest.mark.asyncio
    async def test_quiet_but_connected_tape_still_reads_warm(self):
        """The other half of the contract: quiet is not the same as absent.

        One print every 30s for a full 4h window — sparser than the live
        overnight p01 — is CONTINUOUS tape with no hole in it, so coverage is
        total even though density is 1.7%. Without this, a density-based
        ``bucket_count / window_seconds`` would satisfy the gap test above and
        silently freeze the 0.5 gate shut all night.
        """
        spacing = 30
        base = (
            datetime.now(timezone.utc).replace(microsecond=0)
            - timedelta(seconds=self._WINDOW_SECONDS)
        )
        tracker = DeltaTracker(event_bus=EventBus())
        for offset in range(0, self._WINDOW_SECONDS + 1, spacing):
            await tracker.on_trade(
                TradeEvent(
                    instrument="GCQ6",
                    exchange_timestamp=base + timedelta(seconds=offset),
                    price=2000.0,
                    volume=10,
                    side=Side.BUY,
                )
            )

        row = tracker.get_state("GCQ6")["timeframes"]["4h"]
        assert row["window_seconds"] == self._WINDOW_SECONDS
        assert row["window_fill_pct"] == 1.0
        assert row["window_fill_pct"] >= self._CONSUMER_GATE
        # Density really is low — this is coverage, not a restatement of it.
        density = row["trade_count"] / self._WINDOW_SECONDS
        assert density < 0.05


def test_reconnect_is_wired_as_a_feed_gap():
    """The one line that actually regressed, pinned by AST.

    ``reset_market_runtime_state`` is a closure inside ``main()`` with no import
    seam, so the handler cannot be driven directly. That is exactly why this
    check exists rather than being skipped: the defect was NOT in any tracker,
    it was ``on_feed_reconnected`` taking a default argument and thereby
    declaring a network blip to be a session end. A perfect ``on_feed_gap`` that
    nothing calls fixes nothing.

    Structural, not textual — it walks the call node and reads the keyword, so
    reformatting or renaming the local does not fake a pass.
    """
    from booksmart import main as main_module

    tree = ast.parse(inspect.getsource(main_module))

    handlers = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "on_feed_reconnected"
    ]
    assert len(handlers) == 1, "expected exactly one on_feed_reconnected handler"

    calls = [
        node
        for node in ast.walk(handlers[0])
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "reset_market_runtime_state"
    ]
    assert len(calls) == 1, "expected on_feed_reconnected to reset runtime state once"

    keywords = {kw.arg: kw.value for kw in calls[0].keywords}
    assert "feed_gap" in keywords, (
        "on_feed_reconnected must pass feed_gap=True — without it the call takes "
        "the session-end default and wipes every delta timeframe window"
    )
    assert isinstance(keywords["feed_gap"], ast.Constant)
    assert keywords["feed_gap"].value is True
