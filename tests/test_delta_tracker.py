"""Regression tests for DeltaTracker (Phases 1–6 fixes)."""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core import runtime_flags
from booksmart.core.event_bus import EventBus
from booksmart.core.types import DeltaUpdate, Side, TradeEvent
from booksmart.indicators.delta.tracker import DeltaTracker, _SecondBucket

# ── Helpers ──────────────────────────────────────────────────────────────────

_BASE_TS = datetime(2026, 4, 14, 12, 0, 0, tzinfo=timezone.utc)


def _trade(
    side: Side,
    volume: int = 10,
    price: float = 2000.0,
    instrument: str = "GCM6",
    ts: datetime | None = None,
) -> TradeEvent:
    return TradeEvent(
        instrument=instrument,
        exchange_timestamp=ts or _BASE_TS,
        price=price,
        volume=volume,
        side=side,
    )


def _tracker(event_bus: EventBus | None = None) -> DeltaTracker:
    eb = event_bus or EventBus()
    return DeltaTracker(event_bus=eb)


# ── Phase 1 — Double-Flush Fix ────────────────────────────────────────────────


class TestDoubleFlushing:
    """Phase 1 regression: get_state must not double-count."""

    @pytest.mark.asyncio
    async def test_get_state_does_not_double_flush(self):
        """Feeding trades in two consecutive seconds then checking state must not double-count."""
        tracker = _tracker()
        t1 = _BASE_TS
        t2 = _BASE_TS + timedelta(seconds=1)

        # Second 1: feed 3 buy trades of volume 5 each = 15 buy volume
        for _ in range(3):
            await tracker.on_trade(_trade(Side.BUY, volume=5, ts=t1))

        # Call get_state between seconds (this must NOT flush to deques)
        state_mid = tracker.get_state("GCM6")
        # In-flight data visible
        assert state_mid["timeframes"]["5m"]["buy_volume"] == 15

        # Second 2: one sell trade — this triggers flush of second 1
        await tracker.on_trade(_trade(Side.SELL, volume=3, ts=t2))

        state_after = tracker.get_state("GCM6")
        tf = state_after["timeframes"]["5m"]
        # Second 1 bucket (15 buy) flushed once + current in-flight (3 sell)
        assert tf["buy_volume"] == 15
        assert tf["sell_volume"] == 3

    @pytest.mark.asyncio
    async def test_get_state_does_not_emit_events(self):
        """get_state() must not publish DeltaUpdate."""
        received: list[DeltaUpdate] = []
        eb = EventBus()
        eb.subscribe(DeltaUpdate, received.append)
        tracker = _tracker(event_bus=eb)

        await tracker.on_trade(_trade(Side.BUY, ts=_BASE_TS))

        received.clear()
        # get_state should produce zero events
        tracker.get_state("GCM6")
        # Give event loop a chance to run any pending tasks
        await asyncio.sleep(0)
        assert received == []

    @pytest.mark.asyncio
    async def test_get_state_includes_inflight_bucket(self):
        """In-flight (unflushed) bucket data must appear in get_state()."""
        tracker = _tracker()
        await tracker.on_trade(_trade(Side.BUY, volume=7, ts=_BASE_TS))
        # No second rollover yet — bucket not flushed
        state = tracker.get_state("GCM6")
        assert state["timeframes"]["5m"]["buy_volume"] == 7
        assert state["timeframes"]["5m"]["trade_count"] == 1

    @pytest.mark.asyncio
    async def test_flush_is_idempotent(self):
        """Calling _flush_second() twice must only add the bucket once."""
        tracker = _tracker()
        await tracker.on_trade(_trade(Side.BUY, volume=10, ts=_BASE_TS))

        await tracker._flush_second()
        await tracker._flush_second()  # second call must be a no-op

        count = len(tracker._states["5m"].buckets)
        assert count == 1


# ── Phase 2 — Instrument Tracking ────────────────────────────────────────────


class TestInstrumentTracking:
    """Phase 2 regression: instrument from trades, not hardcoded."""

    @pytest.mark.asyncio
    async def test_instrument_from_first_trade(self):
        """DeltaUpdate.instrument must match trade.instrument, not 'GC'."""
        received: list[DeltaUpdate] = []
        eb = EventBus()
        eb.subscribe(DeltaUpdate, received.append)
        tracker = _tracker(event_bus=eb)

        t1 = _BASE_TS
        t2 = _BASE_TS + timedelta(seconds=1)

        await tracker.on_trade(_trade(Side.BUY, instrument="GCM6", ts=t1))
        # Trigger flush by rolling to second 2
        await tracker.on_trade(_trade(Side.BUY, instrument="GCM6", ts=t2))
        await asyncio.sleep(0)

        assert len(received) >= 1
        assert received[0].instrument == "GCM6"
        assert received[0].instrument != "GC"


# ── Phase 3 — Delta Rate Accuracy ────────────────────────────────────────────


class TestDeltaRate:
    """Phase 3 regression: wall-clock delta rate (via the production trimmed path)."""

    @pytest.mark.asyncio
    async def test_delta_rate_uses_wall_clock(self):
        """delta_rate must use trimmed elapsed wall-clock time, not bucket count."""
        tracker = _tracker()

        # Feed 5 buy trades within the 5m window (one every 30s = 120s span).
        for i in range(5):
            ts = _BASE_TS + timedelta(seconds=i * 30)
            await tracker.on_trade(_trade(Side.BUY, volume=20, ts=ts))
            # Flush each second immediately by advancing time one second.
            next_ts = ts + timedelta(seconds=1)
            await tracker.on_trade(_trade(Side.SELL, volume=0, ts=next_ts))

        # Production path: trimmed stats drive delta_rate from trimmed elapsed.
        tf = tracker._compute_state("GCM6")["timeframes"]["5m"]
        trimmed = tracker._states["5m"].trimmed_stats()
        elapsed_min = trimmed["elapsed_seconds"] / 60.0
        expected_rate = round(trimmed["delta"] / elapsed_min, 2)
        assert tf["delta_rate"] == expected_rate

    @pytest.mark.asyncio
    async def test_delta_rate_zero_with_one_bucket(self):
        """delta_rate is 0.0 when only one bucket (can't compute elapsed span)."""
        tracker = _tracker()
        await tracker.on_trade(_trade(Side.BUY, volume=10, ts=_BASE_TS))
        await tracker._flush_second()
        tf = tracker._compute_state("GCM6")["timeframes"]["5m"]
        assert tf["delta_rate"] == 0.0


# ── Phase 4 — Session Reset ───────────────────────────────────────────────────


class TestSessionReset:
    """Phase 4 regression: session reset clears everything."""

    @pytest.mark.asyncio
    async def test_reset_clears_cvd(self):
        """reset_session() must zero session_cvd."""
        tracker = _tracker()
        await tracker.on_trade(_trade(Side.BUY, volume=50, ts=_BASE_TS))
        assert tracker._session_cvd > 0
        tracker.reset_session()
        assert tracker._session_cvd == 0

    @pytest.mark.asyncio
    async def test_reset_clears_timeframe_buckets(self):
        """reset_session() must empty all timeframe deques."""
        tracker = _tracker()
        t1 = _BASE_TS
        t2 = _BASE_TS + timedelta(seconds=1)
        await tracker.on_trade(_trade(Side.BUY, volume=10, ts=t1))
        await tracker.on_trade(_trade(Side.BUY, volume=10, ts=t2))

        assert any(len(s.buckets) > 0 for s in tracker._states.values())
        tracker.reset_session()
        assert all(len(s.buckets) == 0 for s in tracker._states.values())

    @pytest.mark.asyncio
    async def test_reset_clear_windows_false_preserves_windows(self):
        """reset_session(clear_windows=False) zeroes CVD but keeps timeframe windows."""
        tracker = _tracker()
        t1 = _BASE_TS
        t2 = _BASE_TS + timedelta(seconds=1)
        await tracker.on_trade(_trade(Side.BUY, volume=50, ts=t1))
        await tracker.on_trade(_trade(Side.BUY, volume=30, ts=t2))

        assert tracker._session_cvd > 0
        assert any(len(s.buckets) > 0 for s in tracker._states.values())

        tracker.reset_session(clear_windows=False)

        # CVD accumulators reset
        assert tracker._session_cvd == 0
        assert tracker._session_buy_volume == 0
        assert tracker._session_sell_volume == 0
        # In-flight bucket and current second reset
        assert tracker._current_bucket.trade_count == 0
        assert tracker._current_second == 0
        # Timeframe windows survive — trailing delta/volume intact
        assert any(len(s.buckets) > 0 for s in tracker._states.values())

    @pytest.mark.asyncio
    async def test_reset_session_cvd_zeroes_cvd_preserves_windows(self):
        """reset_session_cvd() zeroes the session CVD but preserves timeframe buckets."""
        tracker = _tracker()
        t1 = _BASE_TS
        t2 = _BASE_TS + timedelta(seconds=1)
        await tracker.on_trade(_trade(Side.BUY, volume=50, ts=t1))
        await tracker.on_trade(_trade(Side.BUY, volume=30, ts=t2))

        assert tracker._session_cvd != 0
        assert any(len(s.buckets) > 0 for s in tracker._states.values())

        tracker.reset_session_cvd("LONDON")

        assert tracker._session_cvd == 0
        assert tracker._session_buy_volume == 0
        assert tracker._session_sell_volume == 0
        # Timeframe buckets must be preserved (only the running CVD is reset)
        assert any(len(s.buckets) > 0 for s in tracker._states.values())


# ── Phase 5 — Async Publish ───────────────────────────────────────────────────


class TestAsyncPublish:
    """Phase 5 regression: DeltaUpdate published via async publish."""

    @pytest.mark.asyncio
    async def test_delta_update_received_by_async_subscriber(self):
        """Async DeltaUpdate subscriber must be awaited and receive events."""
        received: list[DeltaUpdate] = []

        async def async_handler(event: DeltaUpdate) -> None:
            received.append(event)

        eb = EventBus()
        eb.subscribe(DeltaUpdate, async_handler)
        tracker = _tracker(event_bus=eb)

        t1 = _BASE_TS
        t2 = _BASE_TS + timedelta(seconds=1)

        await tracker.on_trade(_trade(Side.BUY, ts=t1))
        # Roll second to trigger flush → _emit_delta_update → await publish
        await tracker.on_trade(_trade(Side.BUY, ts=t2))
        # Flush second 2 as well
        await tracker._flush_second()
        await asyncio.sleep(0)

        assert len(received) >= 1
        assert isinstance(received[0], DeltaUpdate)


# ── Sprint 2 Phase 4 — Timeframe Divergence Regression ───────────────────────


class TestTimeframeDivergence:
    """Verification that different timeframes produce different values.

    All timeframes share the same _SecondBucket objects, so divergence comes
    from wall-clock TRIMMING in the production path (`_compute_state` /
    `trimmed_stats`), not from maxlen eviction. With sparse trades a deque holds
    far fewer buckets than its maxlen, yet each timeframe still sums only the
    buckets inside its own window — so a 5m read can exclude early flow that a
    10m read still includes, even though no eviction has occurred.
    """

    @pytest.mark.asyncio
    async def test_trimming_drives_divergence_sparse_window(self):
        """Sparse tape: early BUY-heavy flow falls outside 5m but inside 10m.

        Buckets are well under each deque's maxlen (no eviction), so the only
        reason 5m and 10m disagree is timestamp trimming.
        """
        tracker = _tracker()

        # t=0: heavy BUY (>5m ago by the end). Sits inside the 10m window.
        await tracker.on_trade(_trade(Side.BUY, volume=300, ts=_BASE_TS))
        # t=8m: balanced flow inside both 5m and 10m windows.
        balanced_ts = _BASE_TS + timedelta(minutes=8)
        await tracker.on_trade(_trade(Side.BUY, volume=50, ts=balanced_ts))
        await tracker.on_trade(_trade(Side.SELL, volume=50, ts=balanced_ts))
        # t=8m+1s: roll to flush the balanced bucket; "now" = 8m1s.
        roll_ts = balanced_ts + timedelta(seconds=1)
        await tracker.on_trade(_trade(Side.SELL, volume=50, ts=roll_ts))
        await tracker.on_trade(_trade(Side.BUY, volume=50, ts=roll_ts))
        await tracker._flush_second()

        # No eviction: each deque holds far fewer buckets than its maxlen.
        assert len(tracker._states["5m"].buckets) < tracker._states["5m"].buckets.maxlen
        assert len(tracker._states["10m"].buckets) < tracker._states["10m"].buckets.maxlen

        tfs = tracker._compute_state("GCM6")["timeframes"]
        # 5m window (now-5m .. now) excludes the t=0 BUY-heavy bucket → ~0.
        # 10m window still includes it → strongly positive.
        assert tfs["10m"]["delta"] > tfs["5m"]["delta"], (
            f"Expected 10m delta ({tfs['10m']['delta']}) > 5m delta "
            f"({tfs['5m']['delta']}) — trimming should exclude early flow from 5m"
        )

    @pytest.mark.asyncio
    async def test_all_timeframes_identical_during_warmup(self):
        """During warmup (<300s), all timeframes share the same bucket set → identical deltas."""
        tracker = _tracker()

        # Feed 30 seconds of trades (well within 5m/300s window)
        for s in range(30):
            ts = _BASE_TS + timedelta(seconds=s)
            await tracker.on_trade(_trade(Side.BUY, volume=10, ts=ts))
        # Roll to trigger final flush
        final_ts = _BASE_TS + timedelta(seconds=31)
        await tracker.on_trade(_trade(Side.BUY, volume=1, ts=final_ts))

        tfs = tracker._compute_state("GCM6")["timeframes"]
        deltas = {name: tf["delta"] for name, tf in tfs.items()}

        # During warmup all deques have the same buckets → same delta
        assert len(set(deltas.values())) == 1, (
            f"Expected all timeframes identical during warmup, got: {deltas}"
        )

    @pytest.mark.asyncio
    async def test_flush_accumulates_not_clears(self):
        """Phase 3 confirmation: delta must grow monotonically on pure BUY feed.

        This proves _flush_second is NOT clearing  on each tick — delta
        accumulates across multiple seconds as expected.
        """
        tracker = _tracker()
        prev_delta = 0

        for s in range(5):
            ts = _BASE_TS + timedelta(seconds=s)
            await tracker.on_trade(_trade(Side.BUY, volume=10, ts=ts))
            # Trigger flush at s+1
            next_ts = ts + timedelta(seconds=1)
            await tracker.on_trade(_trade(Side.BUY, volume=10, ts=next_ts))
            current_delta = tracker._compute_state("GCM6")["timeframes"]["5m"]["delta"]
            assert current_delta >= prev_delta, (
                f"Delta decreased from {prev_delta} to {current_delta} at second {s} — "
                "this would indicate clearing behavior"
            )
            prev_delta = current_delta


# ── Window Fill (Trimmed Sparse Window) ──────────────────────────────────────


class TestWindowFill:
    def test_window_fill_pct_uses_trimmed_sparse_window(self):
        """window_fill_pct is TIME-COVERAGE (warmth), not trade density.

        Sparse buckets one per minute: the 5m window trims to the last 6
        buckets, which cover the whole window → fill 1.0, even though only 6 of
        300 seconds traded (density would read 6/300).

        60s spacing is deliberately the ``_GAP_FLOOR_SECONDS`` boundary: one
        print a minute is the sparsest tape that still counts as continuous, so
        this is the case that pins where quiet stops and a hole begins.

        Anchored on the wall clock because ``_compute_state`` measures coverage
        against ``time.time()``; buckets pinned to a fixed date would be one
        window-wide hole.
        """
        tracker = _tracker()
        state_5m = tracker._states["5m"]

        newest = datetime.now(timezone.utc).replace(microsecond=0)
        for i in range(70):
            state_5m.buckets.append(
                _SecondBucket(
                    timestamp=newest - timedelta(minutes=69 - i),
                    buy_volume=1,
                    trade_count=1,
                    flushed=True,
                )
            )

        stats = state_5m.trimmed_stats()

        # Trimmed to 6 buckets spanning the last 5 minutes = the full window.
        assert stats["bucket_count"] == 6
        assert stats["elapsed_seconds"] == 300.0
        assert stats["window_fill_pct"] == 1.0
        # And the production state surfaces the same time-coverage value.
        tf = tracker._compute_state("GCM6")["timeframes"]["5m"]
        assert tf["window_fill_pct"] == 1.0

    def test_window_fill_pct_partial_span_is_time_coverage(self):
        """A cold start covers only the part of the window it has reached."""
        tracker = _tracker()
        state_5m = tracker._states["5m"]

        # 75s of continuous tape ending now: the remaining 225s of the window
        # predates the first trade and is uncovered.
        newest = datetime.now(timezone.utc).replace(microsecond=0)
        for i in range(76):
            state_5m.buckets.append(
                _SecondBucket(
                    timestamp=newest - timedelta(seconds=75 - i),
                    buy_volume=1,
                    trade_count=1,
                    flushed=True,
                )
            )

        stats = state_5m.trimmed_stats(now_epoch=int(newest.timestamp()))
        assert stats["bucket_count"] == 76
        assert stats["window_fill_pct"] == 75 / 300

    def test_window_fill_pct_zero_with_single_bucket(self):
        """Fewer than 2 buckets → 0.0 time-coverage (no span)."""
        tracker = _tracker()
        state_5m = tracker._states["5m"]
        state_5m.buckets.append(
            _SecondBucket(timestamp=_BASE_TS, buy_volume=1, trade_count=1, flushed=True)
        )
        assert state_5m.trimmed_stats()["window_fill_pct"] == 0.0

    def test_get_state_includes_signal_horizon(self):
        """Each timeframe in get_state must include signal_horizon mapped from window_seconds."""
        tracker = _tracker()
        state = tracker.get_state("GCM6")
        for name, tf in state["timeframes"].items():
            assert "signal_horizon" in tf, f"{name} missing signal_horizon"
        # 5m (300s) → SESSION; 1h (3600s) → STRUCTURAL
        assert state["timeframes"]["5m"]["signal_horizon"] == "SESSION"
        assert state["timeframes"]["10m"]["signal_horizon"] == "SESSION"
        assert state["timeframes"]["15m"]["signal_horizon"] == "SESSION"
        assert state["timeframes"]["30m"]["signal_horizon"] == "SESSION"
        assert state["timeframes"]["1h"]["signal_horizon"] == "STRUCTURAL"
        assert state["timeframes"]["4h"]["signal_horizon"] == "STRUCTURAL"
        assert state["timeframes"]["8h"]["signal_horizon"] == "STRUCTURAL"


# ── Bar-Returns Provider Injection ───────────────────────────────────────────


class _FakeProvider:
    """Duck-typed returns provider: fixed dict per window_seconds, else None."""

    def __init__(self, by_window: dict[int, dict[str, float]]) -> None:
        self._by_window = by_window
        self.calls: list[int] = []

    def get_returns(
        self, window_seconds: int, *, now_epoch: int | None = None
    ) -> dict[str, float] | None:
        self.calls.append(window_seconds)
        return self._by_window.get(window_seconds)


async def _feed_two_seconds(tracker: DeltaTracker) -> None:
    """Feed two seconds of trades so the first bucket flushes into the deques."""
    await tracker.on_trade(_trade(Side.BUY, volume=10, ts=_BASE_TS))
    await tracker.on_trade(_trade(Side.SELL, volume=4, ts=_BASE_TS + timedelta(seconds=1)))


class TestReturnsProvider:
    """Returns are sourced from the injected provider; absent provider -> None."""

    @pytest.mark.asyncio
    async def test_provider_values_surface_in_state(self):
        provider = _FakeProvider({300: {"returns_points": 5.5, "returns_pct": 0.11}})
        tracker = DeltaTracker(event_bus=EventBus(), returns_provider=provider)
        await _feed_two_seconds(tracker)

        tf = tracker.get_state("GCM6")["timeframes"]["5m"]
        assert tf["returns_points"] == 5.5
        assert tf["returns_pct"] == 0.11

    @pytest.mark.asyncio
    async def test_provider_values_rounded_to_four_dp(self):
        provider = _FakeProvider({300: {"returns_points": 1.234567, "returns_pct": 0.987654}})
        tracker = DeltaTracker(event_bus=EventBus(), returns_provider=provider)
        await _feed_two_seconds(tracker)

        tf = tracker.get_state("GCM6")["timeframes"]["5m"]
        assert tf["returns_points"] == 1.2346
        assert tf["returns_pct"] == 0.9877

    @pytest.mark.asyncio
    async def test_provider_returning_none_yields_none(self):
        # Provider only knows the 5m window; every other window returns None.
        # Returns-unavailable must propagate as None, not be conflated with 0.0.
        provider = _FakeProvider({300: {"returns_points": 2.0, "returns_pct": 0.5}})
        tracker = DeltaTracker(event_bus=EventBus(), returns_provider=provider)
        await _feed_two_seconds(tracker)

        tfs = tracker.get_state("GCM6")["timeframes"]
        assert tfs["1h"]["returns_points"] is None
        assert tfs["1h"]["returns_pct"] is None
        # The window the provider DOES know still carries its real values.
        assert tfs["5m"]["returns_points"] == 2.0
        assert tfs["5m"]["returns_pct"] == 0.5

    @pytest.mark.asyncio
    async def test_no_provider_yields_none(self):
        tracker = _tracker()  # no returns_provider
        await _feed_two_seconds(tracker)

        tf = tracker.get_state("GCM6")["timeframes"]["5m"]
        assert tf["returns_points"] is None
        assert tf["returns_pct"] is None

    @pytest.mark.asyncio
    async def test_provider_presence_does_not_affect_delta_metrics(self):
        """Identical trade streams with/without a provider must agree on every
        non-returns field (delta, imbalance, window_fill_pct, CVD).

        ``firmness`` joined the ignored set with DLT.3 and is not a widening of
        this guard: it is delta PER POINT, so it is a returns field by
        construction and is None for every window whenever no provider is wired.
        That its absence is total rather than partial is asserted directly, in
        ``test_a_tracker_with_no_returns_provider_still_reports_the_key``."""
        provider = _FakeProvider(
            {seconds: {"returns_points": 9.0, "returns_pct": 1.0} for seconds in (300, 3600)}
        )
        with_provider = DeltaTracker(event_bus=EventBus(), returns_provider=provider)
        without_provider = _tracker()

        for s in range(5):
            ts = _BASE_TS + timedelta(seconds=s)
            for tracker in (with_provider, without_provider):
                await tracker.on_trade(_trade(Side.BUY, volume=10, ts=ts))
                await tracker.on_trade(_trade(Side.SELL, volume=3, ts=ts))
        # Roll one more second so the last bucket flushes in both.
        roll_ts = _BASE_TS + timedelta(seconds=5)
        for tracker in (with_provider, without_provider):
            await tracker.on_trade(_trade(Side.BUY, volume=1, ts=roll_ts))

        state_with = with_provider.get_state("GCM6")
        state_without = without_provider.get_state("GCM6")

        assert state_with["session_cvd"] == state_without["session_cvd"]
        ignored = {"returns_points", "returns_pct", "firmness"}
        for name in state_without["timeframes"]:
            tf_with = {k: v for k, v in state_with["timeframes"][name].items() if k not in ignored}
            tf_without = {
                k: v for k, v in state_without["timeframes"][name].items() if k not in ignored
            }
            assert tf_with == tf_without, f"timeframe {name} diverged ignoring returns"


# ── Frontend v2 — full-session vs killzone CVD (§4.3) ─────────────────────────


class TestFullSessionCvd:
    """The full-trading-session CVD survives killzone boundaries and resets
    once per day at the SYDNEY open; the killzone CVD resets on every boundary."""

    @pytest.mark.asyncio
    async def test_full_session_survives_killzone_reset(self):
        tracker = _tracker()
        # +30 net over two flushed seconds (buy 10×2 + buy 10 − sell 0 …).
        await tracker.on_trade(_trade(Side.BUY, volume=20, ts=_BASE_TS))
        await tracker.on_trade(_trade(Side.SELL, volume=5, ts=_BASE_TS + timedelta(seconds=1)))
        # Roll a second so the earlier buckets flush.
        await tracker.on_trade(_trade(Side.BUY, volume=1, ts=_BASE_TS + timedelta(seconds=2)))

        state = tracker.get_state("GCM6")
        assert state["session_cvd"] == 16  # 20 − 5 + 1
        # full-session equals killzone before any boundary reset.
        assert tracker._full_session_cvd == 16

        # Killzone boundary (non-SYDNEY, e.g. ASIA→LONDON): killzone zeroes,
        # full-session retains the running total.
        tracker.reset_session_cvd("LONDON")
        assert tracker._session_cvd == 0
        assert tracker._full_session_cvd == 16

        # More flow after the boundary accrues to BOTH accumulators.
        await tracker.on_trade(_trade(Side.SELL, volume=6, ts=_BASE_TS + timedelta(seconds=3)))
        await tracker.on_trade(_trade(Side.BUY, volume=1, ts=_BASE_TS + timedelta(seconds=4)))
        assert tracker._session_cvd == -5  # post-boundary window: 1 − 6
        assert tracker._full_session_cvd == 11  # 16 − 6 + 1 (survives the reset)

    @pytest.mark.asyncio
    async def test_reset_full_session_cvd_zeroes_only_full(self):
        tracker = _tracker()
        await tracker.on_trade(_trade(Side.BUY, volume=20, ts=_BASE_TS))
        await tracker.on_trade(_trade(Side.BUY, volume=1, ts=_BASE_TS + timedelta(seconds=1)))
        assert tracker._full_session_cvd == 21
        assert tracker._session_cvd == 21

        # SYDNEY-open (trading-day) reset zeroes only the full-session total.
        tracker.reset_full_session_cvd()
        assert tracker._full_session_cvd == 0
        assert tracker._session_cvd == 21  # killzone total untouched

    @pytest.mark.asyncio
    async def test_emit_carries_distinct_full_and_killzone(self):
        bus = EventBus()
        captured: list[DeltaUpdate] = []

        async def _capture(ev):
            captured.append(ev)

        bus.subscribe(DeltaUpdate, _capture)
        tracker = DeltaTracker(event_bus=bus)

        await tracker.on_trade(_trade(Side.BUY, volume=30, ts=_BASE_TS))
        # Killzone boundary wipes the window CVD but not the full-session total.
        tracker.reset_session_cvd("LONDON")
        await tracker.on_trade(_trade(Side.SELL, volume=4, ts=_BASE_TS + timedelta(seconds=1)))
        # Roll a second to flush + emit.
        await tracker.on_trade(_trade(Side.BUY, volume=1, ts=_BASE_TS + timedelta(seconds=2)))

        assert captured, "expected at least one DeltaUpdate emit"
        # The last emit fires when trade3 rolls the second, flushing trade2's
        # bucket — its state is post-trade2 (killzone window = −4 after the
        # LONDON reset), while the full-session total still carries the 30 buys
        # from before the boundary.
        ev = captured[-1]
        # Legacy field byte-identical (= killzone value).
        assert ev.session_cvd == ev.killzone_cvd == -4
        # full_session_cvd is distinct — it retained the pre-boundary buys.
        assert ev.full_session_cvd == 26  # 30 − 4
        assert ev.full_session_cvd != ev.killzone_cvd

    @pytest.mark.asyncio
    async def test_contract_roll_clears_full_session(self):
        tracker = _tracker()
        await tracker.on_trade(_trade(Side.BUY, volume=20, ts=_BASE_TS))
        assert tracker._full_session_cvd == 20
        tracker.reset("GCN6")  # contract roll → new instrument, fresh totals
        assert tracker._full_session_cvd == 0
        assert tracker._session_cvd == 0


# ── R2 (2026-07-27) — the startup replay accumulates but must not publish ─────


class TestSeedingSuppressesEmit:
    """``_emit_delta_update`` is silent while ``SEEDING_ACTIVE``.

    The emit is quadratic in flushed trade-seconds (``_compute_state`` rebuilds a
    per-timeframe list over a deque up to ``window_seconds`` long, once per
    flush). On the real ES 8h window that measured 32.23s of a 120s
    ``seed_timeout_seconds`` budget, so the ES and NQ seeds were cancelled every
    restart — truncating the volume profile, which is fed from the same replay
    loop and only received the prefix that streamed before the cancel.
    """

    @staticmethod
    async def _replay(*, seeding: bool) -> tuple[list[DeltaUpdate], DeltaTracker]:
        """Drive the REAL tracker through five trade-seconds under the real flag."""
        received: list[DeltaUpdate] = []

        async def handler(event: DeltaUpdate) -> None:
            received.append(event)

        eb = EventBus()
        eb.subscribe(DeltaUpdate, handler)
        tracker = _tracker(event_bus=eb)

        runtime_flags.set_seeding_active(seeding)
        try:
            for i in range(5):
                ts = _BASE_TS + timedelta(seconds=i)
                await tracker.on_trade(_trade(Side.BUY, volume=7, ts=ts))
                await tracker.on_trade(_trade(Side.SELL, volume=3, ts=ts))
            await asyncio.sleep(0)
        finally:
            # Process-global: never leak True into the next test.
            runtime_flags.set_seeding_active(False)
        return received, tracker

    @pytest.mark.asyncio
    async def test_nothing_is_published_while_seeding(self):
        received, _ = await self._replay(seeding=True)
        assert received == []

    @pytest.mark.asyncio
    async def test_the_guard_is_load_bearing(self):
        """The same replay with the flag CLEAR must publish.

        Without this the test above passes just as well against a tracker that
        never emits at all, which is the mistake that would hide a broken guard.
        Four publishes, not five: the first trade rolls an empty bucket, and
        ``_flush_second`` returns on ``trade_count == 0`` before reaching the emit.
        """
        received, _ = await self._replay(seeding=False)
        assert len(received) == 4

    @pytest.mark.asyncio
    async def test_the_seed_still_builds_identical_delta_state(self):
        """Skipping the emit must cost NO state — that is what makes it safe.

        The buckets are appended in ``_flush_second`` before the emit call, so a
        suppressed replay must land on exactly the state a published one does.
        """
        _, seeded = await self._replay(seeding=True)
        _, live = await self._replay(seeding=False)

        assert seeded.get_state("GCM6")["timeframes"] == live.get_state("GCM6")["timeframes"]
        assert seeded._full_session_cvd == live._full_session_cvd == 20  # 5 × (7 − 3)
        assert seeded._session_cvd == live._session_cvd == 20

    @pytest.mark.asyncio
    async def test_suppression_does_not_latch_past_the_seed(self):
        """Seed ends → the next live flush publishes, carrying the SEEDED state."""
        received, tracker = await self._replay(seeding=True)
        assert received == []

        # _replay's finally already cleared the flag: the seed is over.
        await tracker.on_trade(_trade(Side.BUY, volume=11, ts=_BASE_TS + timedelta(seconds=9)))
        await asyncio.sleep(0)

        assert len(received) == 1
        # 5 × 7 — the volume the SEED accumulated, not the 11 that just arrived
        # (still in the unflushed bucket). Proves the replay's work survived.
        assert received[0].timeframes["5m"]["buy_volume"] == 35


# ── #107 — "window fully populated" is a FIRST-fill notice ────────────────────


class TestWindowFilledLogsOnce:
    """The line says "fully populated", so it must mark the transition.

    Measured live 2026-07-27: the GC container emitted **472 of these in one
    hour**, because the test was ``len(buckets) == window_seconds`` AFTER the
    append and the deque is ``maxlen=window_seconds`` — once full it stays full,
    so the equality holds on every subsequent flush forever.
    """

    async def _fill_5m(self, tracker: DeltaTracker, extra_seconds: int = 0) -> None:
        """Flush ``window_seconds`` distinct seconds, plus ``extra_seconds`` more.

        One trade per second, so each new second flushes the previous one; the
        (n+1)th trade is what flushes the nth bucket into the deques.
        """
        window = tracker._states["5m"].window_seconds
        for index in range(window + 1 + extra_seconds):
            await tracker.on_trade(_trade(Side.BUY, ts=_BASE_TS + timedelta(seconds=index)))

    @pytest.mark.asyncio
    async def test_logs_exactly_once_no_matter_how_long_the_feed_runs(self, caplog):
        tracker = _tracker()
        with caplog.at_level("INFO", logger="booksmart.indicators.delta.tracker"):
            await self._fill_5m(tracker, extra_seconds=120)

        lines = [r for r in caplog.records if "fully populated" in r.getMessage()]
        # Two hundred flushes past the fill; the pre-fix code logged 121 of them.
        assert len(lines) == 1
        assert len(tracker._states["5m"].buckets) == tracker._states["5m"].window_seconds

    @pytest.mark.asyncio
    async def test_it_still_fires_on_the_fill_itself(self, caplog):
        """The control: silencing the repeat must not silence the notice.

        Stops one flush SHORT of full, asserts silence, then delivers the trade
        that completes the window and asserts the line appears — so a fix that
        simply never logs cannot pass.
        """
        tracker = _tracker()
        window = tracker._states["5m"].window_seconds
        with caplog.at_level("INFO", logger="booksmart.indicators.delta.tracker"):
            for index in range(window):  # flushes window-1 buckets
                await tracker.on_trade(_trade(Side.BUY, ts=_BASE_TS + timedelta(seconds=index)))
            assert len(tracker._states["5m"].buckets) == window - 1
            assert not [r for r in caplog.records if "fully populated" in r.getMessage()]

            await tracker.on_trade(_trade(Side.BUY, ts=_BASE_TS + timedelta(seconds=window)))

        lines = [r for r in caplog.records if "fully populated" in r.getMessage()]
        assert len(lines) == 1

    @pytest.mark.asyncio
    async def test_a_cleared_window_re_arms_the_notice(self, caplog):
        """A genuine re-warm is worth one line — that is what the notice is for.

        The transition test re-arms itself because a clear drops the depth back
        below the bound; this pins that, so nobody replaces it with a one-shot
        flag that goes quiet forever after the first session.
        """
        tracker = _tracker()
        await self._fill_5m(tracker)
        tracker.reset_session()  # session boundary — windows cleared

        with caplog.at_level("INFO", logger="booksmart.indicators.delta.tracker"):
            await self._fill_5m(tracker)

        lines = [r for r in caplog.records if "fully populated" in r.getMessage()]
        assert len(lines) == 1
