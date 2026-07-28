import asyncio
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.event_bus import EventBus
from booksmart.core.types import DeltaUpdate, FlowAbsorptionEvent, Side, TradeEvent
from booksmart.indicators.absorption.config import FlowAbsorptionConfig
from booksmart.indicators.absorption.flow_absorption import FlowAbsorptionDetector
from booksmart.indicators.large_trades.types import LargeTradeFollowThroughAlert

_BASE_TS = datetime(2026, 5, 15, 8, 0, tzinfo=timezone.utc)


def _delta_update(
    *,
    ts: datetime,
    delta_5m: int | None = 0,
    returns_5m: float | None = 0.0,
    fill_5m: float | None = 1.0,
    delta_10m: int | None = None,
    returns_10m: float | None = None,
    fill_10m: float | None = None,
    instrument: str = "GCM6",
    include_5m: bool = True,
    include_10m: bool = False,
) -> DeltaUpdate:
    timeframes: dict[str, dict] = {}
    if include_5m:
        timeframes["5m"] = {
            "delta": delta_5m,
            "returns_points": returns_5m,
            "window_fill_pct": fill_5m,
        }
    if include_10m:
        timeframes["10m"] = {
            "delta": delta_10m,
            "returns_points": returns_10m,
            "window_fill_pct": fill_10m,
        }
    return DeltaUpdate(instrument=instrument, timestamp=ts, timeframes=timeframes)


class _StubReturnsProvider:
    """Duck-typed returns provider: returns a fixed dict (or None) for any window."""

    def __init__(self, returns_points: float | None) -> None:
        self._returns_points = returns_points

    def set(self, returns_points: float | None) -> None:
        self._returns_points = returns_points

    def get_returns(self, window_seconds: int) -> dict | None:
        if self._returns_points is None:
            return None
        return {"returns_points": self._returns_points, "returns_pct": 0.0}


def _make_detector(bus: EventBus, returns_provider=None, **cfg_overrides):
    cfg = FlowAbsorptionConfig(**cfg_overrides)
    return FlowAbsorptionDetector(bus, config=cfg, returns_provider=returns_provider)


def _ft_alert(
    *,
    side: Side,
    window_end: datetime,
    stage: str = "5m",
    volume_total: int = 600,
    threshold: int = 100,
    trade_id: str = "T1",
    instrument: str = "GCM6",
) -> LargeTradeFollowThroughAlert:
    return LargeTradeFollowThroughAlert(
        instrument=instrument,
        side=side,
        stage=stage,
        window_start=window_end - timedelta(seconds=300),
        window_end=window_end,
        triggered_at=window_end - timedelta(seconds=300),
        threshold=threshold,
        volume_total=volume_total,
        opposite_volume_total=0,
        net_volume=volume_total,
        contributing_trades=5,
        originating_trade_id=trade_id,
    )


# ── 1. 5m fires once; identical follow-ups do not re-emit (latched) ──────────


@pytest.mark.asyncio
async def test_5m_fires_once_then_latched():
    bus = EventBus()
    received: list[FlowAbsorptionEvent] = []
    bus.subscribe(FlowAbsorptionEvent, received.append)
    det = _make_detector(bus)

    # delta +250 (>= 200), returns +1.2 -> directional 1.2 < 5 floor.
    await det.on_delta_update(_delta_update(ts=_BASE_TS, delta_5m=250, returns_5m=1.2))
    await asyncio.sleep(0)
    assert len(received) == 1
    ev = received[0]
    assert ev.detection_method == "FLOW_DELTA"
    assert ev.timeframe == "5m"
    assert ev.window_seconds == 300
    assert ev.side == Side.BUY
    assert ev.delta == 250
    assert ev.directional_return_points == pytest.approx(1.2)
    assert ev.returns_floor_points == 5.0
    assert ev.delta_threshold == 200

    # Identical follow-up updates do not re-emit while latched.
    await det.on_delta_update(
        _delta_update(ts=_BASE_TS + timedelta(seconds=1), delta_5m=250, returns_5m=1.2)
    )
    await det.on_delta_update(
        _delta_update(ts=_BASE_TS + timedelta(seconds=2), delta_5m=300, returns_5m=2.0)
    )
    await asyncio.sleep(0)
    assert len(received) == 1


# ── 2. Re-arm + cooldown suppression ─────────────────────────────────────────


@pytest.mark.asyncio
async def test_rearm_then_cooldown_suppresses_then_emits_again():
    bus = EventBus()
    received: list[FlowAbsorptionEvent] = []
    bus.subscribe(FlowAbsorptionEvent, received.append)
    det = _make_detector(bus)

    # First emit at t0 (cooldown_until = t0 + 300s).
    await det.on_delta_update(_delta_update(ts=_BASE_TS, delta_5m=250, returns_5m=1.0))
    assert len(received) == 1

    # Delta dips to 150 (< 200) -> re-arms (un-latch), no emit.
    await det.on_delta_update(
        _delta_update(ts=_BASE_TS + timedelta(seconds=30), delta_5m=150, returns_5m=1.0)
    )
    assert len(received) == 1

    # Back to 260 within cooldown -> condition true, re-armed, but cooldown suppresses.
    await det.on_delta_update(
        _delta_update(ts=_BASE_TS + timedelta(seconds=60), delta_5m=260, returns_5m=1.0)
    )
    assert len(received) == 1

    # After cooldown (t0 + 300s) with re-arm dip then a fresh trigger -> emits again.
    await det.on_delta_update(
        _delta_update(ts=_BASE_TS + timedelta(seconds=305), delta_5m=150, returns_5m=1.0)
    )
    await det.on_delta_update(
        _delta_update(ts=_BASE_TS + timedelta(seconds=310), delta_5m=260, returns_5m=1.0)
    )
    await asyncio.sleep(0)
    assert len(received) == 2


# ── 3. Directional floor boundary: exactly 5.0 no event, 4.99 event ──────────


@pytest.mark.asyncio
async def test_directional_boundary_exact_floor_no_event():
    bus = EventBus()
    received: list[FlowAbsorptionEvent] = []
    bus.subscribe(FlowAbsorptionEvent, received.append)
    det = _make_detector(bus)

    # directional exactly 5.0 -> NOT absorption (strict <).
    await det.on_delta_update(_delta_update(ts=_BASE_TS, delta_5m=250, returns_5m=5.0))
    assert received == []

    # directional 4.99 -> event.
    await det.on_delta_update(
        _delta_update(ts=_BASE_TS + timedelta(seconds=1), delta_5m=250, returns_5m=4.99)
    )
    await asyncio.sleep(0)
    assert len(received) == 1
    assert received[0].directional_return_points == pytest.approx(4.99)


# ── 4. Directional semantics for SELL flow ───────────────────────────────────


@pytest.mark.asyncio
async def test_directional_semantics_sell_flow():
    bus = EventBus()
    received: list[FlowAbsorptionEvent] = []
    bus.subscribe(FlowAbsorptionEvent, received.append)
    det = _make_detector(bus)

    # delta -250 / returns -6.0 -> directional +6 (rewarded) -> NO event.
    await det.on_delta_update(_delta_update(ts=_BASE_TS, delta_5m=-250, returns_5m=-6.0))
    assert received == []

    # delta -250 / returns -3.0 -> directional +3 < 5 -> SELL event.
    await det.on_delta_update(
        _delta_update(ts=_BASE_TS + timedelta(seconds=1), delta_5m=-250, returns_5m=-3.0)
    )
    await asyncio.sleep(0)
    assert len(received) == 1
    assert received[0].side == Side.SELL
    assert received[0].directional_return_points == pytest.approx(3.0)


@pytest.mark.asyncio
async def test_directional_semantics_sell_adverse_emits():
    bus = EventBus()
    received: list[FlowAbsorptionEvent] = []
    bus.subscribe(FlowAbsorptionEvent, received.append)
    det = _make_detector(bus)

    # delta -250 / returns +2.0 (price up while selling = adverse) -> directional -2 < 5 -> SELL event.
    await det.on_delta_update(_delta_update(ts=_BASE_TS, delta_5m=-250, returns_5m=2.0))
    await asyncio.sleep(0)
    assert len(received) == 1
    assert received[0].side == Side.SELL
    assert received[0].directional_return_points == pytest.approx(-2.0)


# ── 5. Gates freeze the timeframe (no emit, latch unchanged) ─────────────────


@pytest.mark.asyncio
async def test_returns_none_freezes_no_emit_latch_unchanged():
    bus = EventBus()
    received: list[FlowAbsorptionEvent] = []
    bus.subscribe(FlowAbsorptionEvent, received.append)
    det = _make_detector(bus)

    # returns None -> frozen: no emit.
    await det.on_delta_update(_delta_update(ts=_BASE_TS, delta_5m=250, returns_5m=None))
    assert received == []
    # Latch unchanged (still un-latched): a valid trigger next still fires.
    await det.on_delta_update(
        _delta_update(ts=_BASE_TS + timedelta(seconds=1), delta_5m=250, returns_5m=1.0)
    )
    await asyncio.sleep(0)
    assert len(received) == 1


@pytest.mark.asyncio
async def test_window_fill_below_min_freezes():
    bus = EventBus()
    received: list[FlowAbsorptionEvent] = []
    bus.subscribe(FlowAbsorptionEvent, received.append)
    det = _make_detector(bus)

    # window_fill 0.4 < 0.5 default -> frozen.
    await det.on_delta_update(
        _delta_update(ts=_BASE_TS, delta_5m=250, returns_5m=1.0, fill_5m=0.4)
    )
    assert received == []


# ── 6. 5m and 10m both true -> two independent events ────────────────────────


@pytest.mark.asyncio
async def test_5m_and_10m_independent_events():
    bus = EventBus()
    received: list[FlowAbsorptionEvent] = []
    bus.subscribe(FlowAbsorptionEvent, received.append)
    det = _make_detector(bus)

    # 5m: delta +250 returns +1.0 (dir 1 < 5). 10m: delta +450 returns +2.0 (dir 2 < 10).
    await det.on_delta_update(
        _delta_update(
            ts=_BASE_TS,
            delta_5m=250,
            returns_5m=1.0,
            include_10m=True,
            delta_10m=450,
            returns_10m=2.0,
            fill_10m=1.0,
        )
    )
    await asyncio.sleep(0)
    assert len(received) == 2
    by_tf = {e.timeframe: e for e in received}
    assert set(by_tf) == {"5m", "10m"}
    assert by_tf["5m"].window_seconds == 300
    assert by_tf["5m"].delta_threshold == 200
    assert by_tf["10m"].window_seconds == 600
    assert by_tf["10m"].delta_threshold == 400


@pytest.mark.asyncio
async def test_10m_below_double_threshold_no_event():
    bus = EventBus()
    received: list[FlowAbsorptionEvent] = []
    bus.subscribe(FlowAbsorptionEvent, received.append)
    det = _make_detector(bus)

    # 10m needs |delta| >= 400; 350 must not fire even though 5m would.
    await det.on_delta_update(
        _delta_update(
            ts=_BASE_TS,
            include_5m=False,
            include_10m=True,
            delta_10m=350,
            returns_10m=2.0,
            fill_10m=1.0,
        )
    )
    await asyncio.sleep(0)
    assert received == []


# ── 7. Sign flip inside cooldown is suppressed ───────────────────────────────


@pytest.mark.asyncio
async def test_sign_flip_inside_cooldown_suppressed():
    bus = EventBus()
    received: list[FlowAbsorptionEvent] = []
    bus.subscribe(FlowAbsorptionEvent, received.append)
    det = _make_detector(bus)

    # BUY-flow absorption at t0 (cooldown 300s).
    await det.on_delta_update(_delta_update(ts=_BASE_TS, delta_5m=250, returns_5m=1.0))
    assert len(received) == 1

    # Opposite direction (SELL flow) within cooldown: re-arms (sign flip) but
    # the per-tf cooldown suppresses the new episode.
    await det.on_delta_update(
        _delta_update(ts=_BASE_TS + timedelta(seconds=60), delta_5m=-250, returns_5m=2.0)
    )
    await asyncio.sleep(0)
    assert len(received) == 1


# ── 8. Large-trade follow-through path ───────────────────────────────────────


@pytest.mark.asyncio
async def test_ft_path_absorbed_emits():
    bus = EventBus()
    received: list[FlowAbsorptionEvent] = []
    bus.subscribe(FlowAbsorptionEvent, received.append)
    provider = _StubReturnsProvider(-2.0)  # SELL side: directional +2 < 5 floor.
    det = _make_detector(bus, returns_provider=provider)

    window_end = _BASE_TS + timedelta(seconds=300)
    await det.on_followthrough(_ft_alert(side=Side.SELL, window_end=window_end))

    # Does not resolve before resolve_at.
    await det.resolve_due(window_end - timedelta(seconds=1))
    assert received == []

    await det.resolve_due(window_end)
    await asyncio.sleep(0)
    assert len(received) == 1
    ev = received[0]
    assert ev.detection_method == "LARGE_TRADE_FT"
    assert ev.timeframe == "5m"
    assert ev.window_seconds == 300
    assert ev.side == Side.SELL
    assert ev.delta is None
    assert ev.ft_volume_total == 600
    assert ev.delta_threshold == 100
    assert ev.originating_trade_id == "T1"
    assert ev.directional_return_points == pytest.approx(2.0)


@pytest.mark.asyncio
async def test_ft_path_rewarded_no_event():
    bus = EventBus()
    received: list[FlowAbsorptionEvent] = []
    bus.subscribe(FlowAbsorptionEvent, received.append)
    provider = _StubReturnsProvider(-7.0)  # SELL: directional +7 >= 5 floor -> rewarded.
    det = _make_detector(bus, returns_provider=provider)

    window_end = _BASE_TS + timedelta(seconds=300)
    await det.on_followthrough(_ft_alert(side=Side.SELL, window_end=window_end))
    await det.resolve_due(window_end)
    await asyncio.sleep(0)
    assert received == []
    # Pending was popped (rewarded), not retried.
    await det.resolve_due(window_end + timedelta(seconds=120))
    assert received == []


@pytest.mark.asyncio
async def test_ft_path_returns_none_through_deadline_dropped():
    bus = EventBus()
    received: list[FlowAbsorptionEvent] = []
    bus.subscribe(FlowAbsorptionEvent, received.append)
    provider = _StubReturnsProvider(None)
    det = _make_detector(bus, returns_provider=provider)

    window_end = _BASE_TS + timedelta(seconds=300)
    await det.on_followthrough(_ft_alert(side=Side.SELL, window_end=window_end))

    # At resolve_at, returns None but before deadline (grace 60s) -> kept.
    await det.resolve_due(window_end)
    assert received == []
    assert det._dropped_no_returns == 0

    # Past the grace deadline, still None -> dropped, counter increments.
    await det.resolve_due(window_end + timedelta(seconds=61))
    assert received == []
    assert det._dropped_no_returns == 1


@pytest.mark.asyncio
async def test_ft_path_stage_not_5m_ignored():
    bus = EventBus()
    received: list[FlowAbsorptionEvent] = []
    bus.subscribe(FlowAbsorptionEvent, received.append)
    provider = _StubReturnsProvider(-2.0)
    det = _make_detector(bus, returns_provider=provider)

    window_end = _BASE_TS + timedelta(seconds=60)
    await det.on_followthrough(_ft_alert(side=Side.SELL, window_end=window_end, stage="1m"))
    await det.resolve_due(window_end + timedelta(seconds=120))
    await asyncio.sleep(0)
    assert received == []


@pytest.mark.asyncio
async def test_ft_path_dedupes_on_trade_id():
    bus = EventBus()
    received: list[FlowAbsorptionEvent] = []
    bus.subscribe(FlowAbsorptionEvent, received.append)
    provider = _StubReturnsProvider(-2.0)
    det = _make_detector(bus, returns_provider=provider)

    window_end = _BASE_TS + timedelta(seconds=300)
    await det.on_followthrough(_ft_alert(side=Side.SELL, window_end=window_end, trade_id="T1"))
    await det.on_followthrough(_ft_alert(side=Side.SELL, window_end=window_end, trade_id="T1"))
    await det.resolve_due(window_end)
    await asyncio.sleep(0)
    assert len(received) == 1


@pytest.mark.asyncio
async def test_ft_path_concurrent_resolve_due_no_duplicate():
    # Re-entrancy guard: the slow subscriber suspends inside event_bus.publish
    # (mirrors the Telegram round-trip in on_flow_absorption) while a second
    # resolve_due runs concurrently. The pending is popped before that await, so
    # the concurrent resolver must not re-read it and emit a duplicate event.
    bus = EventBus()
    received: list[FlowAbsorptionEvent] = []
    gate = asyncio.Event()

    async def slow_handler(event: FlowAbsorptionEvent) -> None:
        received.append(event)
        await gate.wait()

    bus.subscribe(FlowAbsorptionEvent, slow_handler)
    provider = _StubReturnsProvider(-2.0)  # SELL: directional +2 < 5 floor.
    det = _make_detector(bus, returns_provider=provider)

    window_end = _BASE_TS + timedelta(seconds=300)
    await det.on_followthrough(_ft_alert(side=Side.SELL, window_end=window_end))

    # Resolver A suspends inside publish (slow_handler blocks on the gate).
    resolver_a = asyncio.create_task(det.resolve_due(window_end))
    await asyncio.sleep(0)
    await asyncio.sleep(0)
    assert len(received) == 1
    assert det._pendings == []  # popped before the publish await

    # Resolver B runs fully while A is suspended: nothing left to resolve.
    await det.resolve_due(window_end)
    gate.set()
    await resolver_a
    await asyncio.sleep(0)
    assert len(received) == 1


@pytest.mark.asyncio
async def test_multi_due_pendings_no_duplicate_across_stale_snapshot():
    # Claim gate: resolver A snapshots [T1, T2], claims+emits T1 and suspends at
    # publish; resolver B claims and emits T2 during the suspension. When A
    # resumes and reaches T2 in its STALE snapshot, the failed claim must make
    # it skip — never emit T2 a second time.
    bus = EventBus()
    received: list[FlowAbsorptionEvent] = []
    gate = asyncio.Event()

    async def slow_handler(event: FlowAbsorptionEvent) -> None:
        received.append(event)
        await gate.wait()

    bus.subscribe(FlowAbsorptionEvent, slow_handler)
    provider = _StubReturnsProvider(-2.0)  # SELL: directional +2 < 5 floor.
    det = _make_detector(bus, returns_provider=provider)

    window_end = _BASE_TS + timedelta(seconds=300)
    await det.on_followthrough(_ft_alert(side=Side.SELL, window_end=window_end, trade_id="T1"))
    await det.on_followthrough(_ft_alert(side=Side.SELL, window_end=window_end, trade_id="T2"))
    assert len(det._pendings) == 2

    # Resolver A claims T1 and suspends inside publish (slow_handler blocks).
    resolver_a = asyncio.create_task(det.resolve_due(window_end))
    await asyncio.sleep(0)
    await asyncio.sleep(0)
    assert [e.originating_trade_id for e in received] == ["T1"]

    # Resolver B runs during A's suspension: claims and emits T2.
    resolver_b = asyncio.create_task(det.resolve_due(window_end))
    await asyncio.sleep(0)
    await asyncio.sleep(0)
    assert [e.originating_trade_id for e in received] == ["T1", "T2"]
    assert det._pendings == []

    gate.set()
    await resolver_a
    await resolver_b
    await asyncio.sleep(0)

    ids = [e.originating_trade_id for e in received]
    assert ids.count("T1") == 1
    assert ids.count("T2") == 1, f"duplicate LARGE_TRADE_FT emission from stale snapshot: {ids}"


# ── Lifecycle / read ─────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_get_recent_and_reset_session():
    bus = EventBus()
    det = _make_detector(bus)

    await det.on_delta_update(_delta_update(ts=_BASE_TS, delta_5m=250, returns_5m=1.0))
    recent = det.get_recent("GCM6", now=_BASE_TS + timedelta(minutes=1))
    assert len(recent) == 1
    assert recent[0]["detection_method"] == "FLOW_DELTA"
    assert recent[0]["side"] == "BUY"
    assert recent[0]["timeframe"] == "5m"

    # Outside the window is excluded.
    assert det.get_recent("GCM6", minutes=30, now=_BASE_TS + timedelta(minutes=45)) == []
    # Other instruments excluded.
    assert det.get_recent("ESM6", now=_BASE_TS + timedelta(minutes=1)) == []

    det.reset_session()
    assert det.get_recent("GCM6", now=_BASE_TS + timedelta(minutes=1)) == []
    assert det._dropped_no_returns == 0


def test_config_validation_rejects_nonpositive():
    with pytest.raises(ValueError):
        FlowAbsorptionConfig(delta_threshold_5m=0)
    with pytest.raises(ValueError):
        FlowAbsorptionConfig(min_window_fill_pct=0.0)
    with pytest.raises(ValueError):
        FlowAbsorptionConfig(min_window_fill_pct=1.5)


# ── 9. Sparse-tape DeltaTracker integration (F2 blast radius) ────────────────
#
# F2 redefined window_fill_pct from trade-density to time-coverage. FlowAbsorption
# gates FLOW_DELTA on `window_fill_pct >= min_window_fill_pct` (0.5). Confirmed-
# intended consequence: in sparse/overnight GC tape (a trade every ~10s) the OLD
# density fill (~0.08) kept this detector silent; under time-coverage a fully
# spanned window reads ~0.8 and the 0.5 gate now PASSES, so a heavy one-sided
# unrewarded delta fires FLOW_DELTA overnight. This drives a REAL DeltaTracker-
# produced DeltaUpdate (not a hand-built dict) through on_delta_update to pin it.


class _FixedReturnsProvider:
    """Duck-typed returns provider for DeltaTracker: same points for any window."""

    def __init__(self, returns_points: float) -> None:
        self._returns_points = returns_points

    def get_returns(
        self, window_seconds: int, *, now_epoch: int | None = None
    ) -> dict:
        return {"returns_points": self._returns_points, "returns_pct": 0.0}


@pytest.mark.asyncio
async def test_sparse_tape_real_delta_update_fires_flow_delta():
    from booksmart.indicators.delta.tracker import DeltaTracker

    delta_bus = EventBus()
    updates: list[DeltaUpdate] = []
    delta_bus.subscribe(DeltaUpdate, updates.append)
    # +1.0pt directional move: heavy BUY flow barely rewarded (< 5 floor).
    tracker = DeltaTracker(event_bus=delta_bus, returns_provider=_FixedReturnsProvider(1.0))

    # Sparse tape: 25 BUY trades of 10 contracts, one every 10s -> covers the
    # 5m window continuously (10s apart is well inside the gap floor, so no
    # hole is subtracted), delta +250 (>= 200). Anchored on the wall clock
    # because window_fill_pct is time-COVERAGE measured against it; tape pinned
    # to a fixed date is one window-wide hole.
    base = datetime.now(timezone.utc).replace(microsecond=0) - timedelta(seconds=250)
    for i in range(25):
        await tracker.on_trade(
            TradeEvent(
                instrument="GCM6",
                exchange_timestamp=base + timedelta(seconds=i * 10),
                price=2000.0,
                volume=10,
                side=Side.BUY,
            )
        )
    # Flush the in-flight second so the final bucket is emitted.
    await tracker.on_trade(
        TradeEvent(
            instrument="GCM6",
            exchange_timestamp=base + timedelta(seconds=250),
            price=2000.0,
            volume=10,
            side=Side.BUY,
        )
    )
    await asyncio.sleep(0)
    assert updates, "DeltaTracker produced no DeltaUpdate"

    latest = updates[-1]
    tf_5m = latest.timeframes["5m"]
    # Density would be ~26/300 = 0.087; time-coverage reads it as continuous.
    assert tf_5m["window_fill_pct"] >= 0.5
    assert tf_5m["delta"] >= 200

    bus = EventBus()
    received: list[FlowAbsorptionEvent] = []
    bus.subscribe(FlowAbsorptionEvent, received.append)
    det = _make_detector(bus)

    await det.on_delta_update(latest)
    await asyncio.sleep(0)

    assert len(received) == 1
    assert received[0].detection_method == "FLOW_DELTA"
    assert received[0].timeframe == "5m"
    assert received[0].side == Side.BUY


class TestFeedGapKeepsSuppression:
    """A feed gap must not clear the latch and cooldown (#123, ruled in D111).

    #117 made the delta timeframe windows survive a reconnect. That is the
    TRIGGER for this detector. Its SUPPRESSION lives here in ``_states``, and
    ``reset_market_runtime_state`` was still wiping it three lines below the
    line #117 changed — keeping the reason to emit and destroying the reason
    not to. Both legs of the D111 council sustained this independently.

    Option (d), "a post-gap re-emission is arguably correct, the flow condition
    is genuinely still true", was argued rather than dismissed and both legs
    rejected it on the same ground: ``config.py`` documents the cooldown as one
    window length, which is a turnover rule and not a rate limit. The post-gap
    window has not turned over — it is largely the same tape.
    """

    @pytest.mark.asyncio
    async def test_latch_survives_a_gap_so_the_same_flow_is_not_re_emitted(self):
        bus = EventBus()
        received: list[FlowAbsorptionEvent] = []
        bus.subscribe(FlowAbsorptionEvent, received.append)
        det = _make_detector(bus)

        # Absorption: heavy BUY delta, price refuses to reward it.
        update = _delta_update(ts=_BASE_TS, delta_5m=500, returns_5m=1.0)
        await det.on_delta_update(update)
        await asyncio.sleep(0)
        assert len(received) == 1, "expected the first window to emit"

        det.on_feed_gap()

        # The SAME window, re-delivered after the reconnect. Deliberately a
        # repeat rather than a fresh one: the defect is that the post-gap
        # DeltaUpdate replays pre-gap tape, so this is the shape production
        # produces, not a convenient one.
        await det.on_delta_update(_delta_update(ts=_BASE_TS, delta_5m=500, returns_5m=1.0))
        await asyncio.sleep(0)

        assert len(received) == 1, "the gap re-armed a latch it should have kept"

    @pytest.mark.asyncio
    async def test_reset_session_still_clears_the_latch(self):
        """The control: a genuine session boundary must still re-arm.

        Without this, ``on_feed_gap`` could be made to pass the test above by
        breaking emission outright.
        """
        bus = EventBus()
        received: list[FlowAbsorptionEvent] = []
        bus.subscribe(FlowAbsorptionEvent, received.append)
        det = _make_detector(bus)

        await det.on_delta_update(_delta_update(ts=_BASE_TS, delta_5m=500, returns_5m=1.0))
        await asyncio.sleep(0)
        assert len(received) == 1

        det.reset_session()

        await det.on_delta_update(_delta_update(ts=_BASE_TS, delta_5m=500, returns_5m=1.0))
        await asyncio.sleep(0)
        assert len(received) == 2, "a session boundary must re-arm the latch"

    @pytest.mark.asyncio
    async def test_pendings_and_dedupe_ids_survive_a_gap(self):
        """``_pendings`` was the one point the two council legs disagreed on.

        Resolved from the code rather than by preference: ``resolve_due`` reads
        ``get_returns(300)``, and the real provider already fails closed on a
        gap-shaped window, so a retained pending cannot resolve WRONGLY — it
        sits until ``deadline`` drops it. Clearing is the unbounded side, since
        it discards follow-throughs taken before a ten-second blip and drops
        ``_seen_ft_ids`` with them, re-arming a duplicate on any redelivery.
        """
        det = _make_detector(EventBus())
        await det.on_followthrough(
            _ft_alert(side=Side.BUY, window_end=_BASE_TS + timedelta(seconds=300))
        )
        assert len(det._pendings) == 1
        assert det._seen_ft_ids == {"T1"}

        det.on_feed_gap()

        assert len(det._pendings) == 1, "a blip discarded a legitimate pending"
        assert det._seen_ft_ids == {"T1"}, "dropping the dedupe ids re-arms a duplicate"


def test_feed_gap_is_wired_to_on_feed_gap_not_reset_session():
    """The line that actually has to change, pinned by AST.

    ``reset_market_runtime_state`` is a closure inside ``main()`` with no import
    seam, so the branch cannot be driven directly. A perfect ``on_feed_gap``
    that nothing calls fixes nothing — which is exactly how #117's own defect
    survived having a correct tracker.

    Structural, not textual: it finds the ``if feed_gap:`` branch and reads
    which method each arm calls, so reformatting does not fake a pass.
    """
    import ast
    import inspect

    from booksmart import main as main_module

    tree = ast.parse(inspect.getsource(main_module))

    fns = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name == "reset_market_runtime_state"
    ]
    assert len(fns) == 1, "expected exactly one reset_market_runtime_state"

    def _calls_on(node) -> set[str]:
        """``obj.method`` names called anywhere under ``node``."""
        return {
            f"{n.func.value.id}.{n.func.attr}"
            for n in ast.walk(node)
            if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute)
            and isinstance(n.func.value, ast.Name)
        }

    branches = [
        node
        for node in ast.walk(fns[0])
        if isinstance(node, ast.If)
        and isinstance(node.test, ast.Name)
        and node.test.id == "feed_gap"
    ]
    gap_arm: set[str] = set()
    normal_arm: set[str] = set()
    for branch in branches:
        for stmt in branch.body:
            gap_arm |= _calls_on(stmt)
        for stmt in branch.orelse:
            normal_arm |= _calls_on(stmt)

    assert "flow_absorption.on_feed_gap" in gap_arm, (
        "a reconnect must not wipe flow_absorption's latch and cooldown"
    )
    assert "flow_absorption.reset_session" not in gap_arm
    # The genuine session boundary must still clear it.
    assert "flow_absorption.reset_session" in normal_arm
