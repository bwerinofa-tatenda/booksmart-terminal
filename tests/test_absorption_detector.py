import asyncio
import logging
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from booksmart.core.event_bus import EventBus
from booksmart.core.types import AbsorptionEvent, Side, SweepEvent, TradeEvent
from booksmart.indicators.absorption.config import AbsorptionConfig
from booksmart.indicators.absorption.detector import AbsorptionDetector

_BASE_TS = datetime(2026, 5, 15, 8, 0, tzinfo=timezone.utc)


def _trade(side: Side, volume: int, ts: datetime, price: float = 3350.0) -> TradeEvent:
    return TradeEvent(
        instrument="GCM6",
        exchange_timestamp=ts,
        price=price,
        volume=volume,
        side=side,
    )


class _StubOrderBook:
    """Minimal order book stub: controllable mid and level volume.

    ``mid`` of None makes get_bbo return None (BBO-gap simulation). Per-side
    volumes can be overridden via ``bid_volume``/``ask_volume``; when left None
    both sides fall back to ``level_volume``.
    """

    def __init__(
        self, mid: float | None = 3350.0, level_volume: int = 100,
        bid_volume: int | None = None, ask_volume: int | None = None,
    ) -> None:
        self.mid = mid
        self.level_volume = level_volume
        self.bid_volume = bid_volume
        self.ask_volume = ask_volume

    def get_bbo(self):
        if self.mid is None:
            return None
        return SimpleNamespace(bid=self.mid - 0.05, ask=self.mid + 0.05)

    def get_level_volume(self, price: float, side: str) -> int:
        if side == "BUY" and self.bid_volume is not None:
            return self.bid_volume
        if side == "SELL" and self.ask_volume is not None:
            return self.ask_volume
        return self.level_volume


@pytest.mark.asyncio
async def test_held_absorption_emits_only_after_window():
    """One-sided pinned burst resolves HELD on finalise, not on the trigger trade."""
    bus = EventBus()
    received: list[AbsorptionEvent] = []
    bus.subscribe(AbsorptionEvent, received.append)
    cfg = AbsorptionConfig(
        trigger_volume=50,
        confirmation_window_ms=1000,
        cooldown_ms=0,
        hold_band_ticks=3.0,
        break_band_ticks=5.0,
        sweep_min_volume=10_000,
        tick_size=0.10,
    )
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    # Trigger trade opens a PENDING candidate but emits nothing yet.
    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    assert received == []

    # A trade past the deadline finalises the candidate.
    event = await detector.on_trade(
        _trade(Side.BUY, 1, _BASE_TS + timedelta(seconds=2), price=3360.0)
    )
    await asyncio.sleep(0)

    assert event is not None
    assert isinstance(event, AbsorptionEvent)
    assert event.detection_method == "ABSORPTION"
    assert event.outcome == "HELD"
    assert event.one_sided is True
    assert abs(event.displacement_ticks) <= cfg.hold_band_ticks
    assert event.aggressor_side == Side.BUY
    assert event.absorbing_side == Side.SELL
    # Promotion-anchored: actual span from promote (t0) to finalise (t0+2s).
    assert event.confirmation_window_s == pytest.approx(2.0)
    assert received[-1] is event


@pytest.mark.asyncio
async def test_balanced_flow_fizzles():
    """A balanced two-sided burst emits no event after the deadline."""
    bus = EventBus()
    absorptions: list[AbsorptionEvent] = []
    sweeps: list[SweepEvent] = []
    bus.subscribe(AbsorptionEvent, absorptions.append)
    bus.subscribe(SweepEvent, sweeps.append)
    cfg = AbsorptionConfig(
        trigger_volume=50,
        confirmation_window_ms=1000,
        cooldown_ms=0,
        min_one_sided_ratio=0.60,
        break_band_ticks=5.0,
        sweep_min_volume=10_000,
        tick_size=0.10,
    )
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 30, _BASE_TS)) is None
    assert await detector.on_trade(_trade(Side.SELL, 30, _BASE_TS + timedelta(seconds=0.1))) is None

    finalize = await detector.on_trade(
        _trade(Side.BUY, 1, _BASE_TS + timedelta(seconds=2), price=3360.0)
    )
    await asyncio.sleep(0)

    assert finalize is None
    assert absorptions == []
    assert sweeps == []
    assert len(detector._candidates) == 0


@pytest.mark.asyncio
async def test_impact_early_exit_emits_sweep_before_deadline():
    """A mid jump beyond the break band emits an IMPACT sweep before the window closes."""
    bus = EventBus()
    sweeps: list[SweepEvent] = []
    absorptions: list[AbsorptionEvent] = []
    bus.subscribe(SweepEvent, sweeps.append)
    bus.subscribe(AbsorptionEvent, absorptions.append)
    cfg = AbsorptionConfig(
        trigger_volume=50,
        confirmation_window_ms=60_000,
        cooldown_ms=0,
        break_band_ticks=5.0,
        sweep_min_volume=10_000,
        tick_size=0.10,
    )
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    book.mid = 3351.0  # 10 ticks above anchor -> beyond 5-tick break band
    event = await detector.on_trade(_trade(Side.BUY, 5, _BASE_TS + timedelta(seconds=1)))
    await asyncio.sleep(0)

    assert event is not None
    assert isinstance(event, SweepEvent)
    assert event.detection_method == "IMPACT"
    assert event.outcome == "BROKEN"
    assert event.displacement_ticks == pytest.approx(10.0)
    assert sweeps[-1] is event
    assert absorptions == []
    assert len(detector._candidates) == 0


@pytest.mark.asyncio
async def test_ratio_sweep_requires_break_band_displacement():
    """RATIO needs the SAME displacement evidence a sweep label claims.

    This test used to assert the opposite: that +4 ticks against a 5-tick break
    band emitted RATIO. That is a sweep whose displacement sits INSIDE the band
    the sprint calibrated as "what ordinary sub-minute tape does anyway", so the
    label carried no information. Gating RATIO on the hold band also meant the
    Phase 3 recalibration moved it as a side effect: it left GC firing at 7
    ticks while IMPACT needed 41.
    """
    bus = EventBus()
    sweeps: list[SweepEvent] = []
    bus.subscribe(SweepEvent, sweeps.append)
    cfg = AbsorptionConfig(
        trigger_volume=50,
        confirmation_window_ms=60_000,
        cooldown_ms=0,
        sweep_min_volume=100,
        sweep_ratio_threshold=0.70,
        hold_band_ticks=3.0,
        break_band_ticks=5.0,
        tick_size=0.10,
    )
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    # Open a candidate anchored at 3350 (below sweep_min_volume so no early sweep).
    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    # Mid drifts to +4 ticks (past hold 3, still inside break 5) and one-sided
    # flow crosses sweep_min_volume. Volume evidence alone is not a sweep.
    book.mid = 3350.4
    event = await detector.on_trade(_trade(Side.BUY, 50, _BASE_TS + timedelta(seconds=1)))
    await asyncio.sleep(0)

    assert event is None
    assert sweeps == []
    # Still pending: it can yet break, be rejected, or hold.
    assert 3350.0 in detector._candidates


@pytest.mark.asyncio
async def test_adaptive_trigger_raises_floor_after_warm_history():
    """Once the volume history is warm, a trigger_volume-sized burst no longer arms."""
    cfg = AbsorptionConfig(
        trigger_volume=50,
        confirmation_window_ms=60_000,
        cooldown_ms=0,
        sd_multiplier=2.0,
        volume_history_warm=60,
        sweep_min_volume=10_000,  # keep the RATIO early-exit out of this test
        tick_size=0.10,
    )
    detector = AbsorptionDetector(EventBus(), cfg)

    # Warm the history with bursts far above trigger_volume so the adaptive
    # floor (mean + 2*std) climbs well past 50.
    for _ in range(60):
        detector._volume_history.append(500.0)

    # A burst the size of trigger_volume must NOT open a candidate now.
    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    assert len(detector._candidates) == 0

    # A burst above the adaptive floor opens one.
    assert await detector.on_trade(_trade(Side.BUY, 600, _BASE_TS + timedelta(seconds=1))) is None
    assert len(detector._candidates) == 1


@pytest.mark.asyncio
async def test_per_level_cooldown_blocks_immediate_reemission():
    """After an emission the level is cooled down: an immediate repeat emits nothing."""
    bus = EventBus()
    sweeps: list[SweepEvent] = []
    bus.subscribe(SweepEvent, sweeps.append)
    cfg = AbsorptionConfig(
        trigger_volume=50,
        confirmation_window_ms=60_000,
        cooldown_ms=30_000,
        sweep_min_volume=100,
        sweep_ratio_threshold=0.70,
        break_band_ticks=5.0,
        tick_size=0.10,
    )
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    # First: an IMPACT break emits a sweep and starts the cooldown at the level.
    assert await detector.on_trade(_trade(Side.BUY, 100, _BASE_TS)) is None
    book.mid = 3351.0  # 10 ticks -> IMPACT
    first = await detector.on_trade(_trade(Side.BUY, 5, _BASE_TS + timedelta(seconds=1)))
    assert isinstance(first, SweepEvent)

    second = await detector.on_trade(_trade(Side.BUY, 100, _BASE_TS + timedelta(seconds=2)))
    assert second is None
    assert len(sweeps) == 1


@pytest.mark.asyncio
async def test_out_of_order_timestamps_are_safe():
    """Decreasing timestamps must not crash or produce a negative window."""
    bus = EventBus()
    received: list[AbsorptionEvent] = []
    bus.subscribe(AbsorptionEvent, received.append)
    cfg = AbsorptionConfig(
        trigger_volume=50,
        confirmation_window_ms=1000,
        cooldown_ms=0,
        hold_band_ticks=3.0,
        break_band_ticks=5.0,
        sweep_min_volume=10_000,
        tick_size=0.10,
    )
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    # An earlier-stamped trade at the same price must not corrupt the window.
    assert await detector.on_trade(_trade(Side.BUY, 5, _BASE_TS - timedelta(seconds=5))) is None

    event = await detector.on_trade(
        _trade(Side.BUY, 1, _BASE_TS + timedelta(seconds=2), price=3360.0)
    )
    await asyncio.sleep(0)

    assert event is not None
    assert isinstance(event, AbsorptionEvent)
    assert event.time_window_ms >= 0


@pytest.mark.asyncio
async def test_refill_ratio_captured_from_book():
    """refill_ratio = end level volume / anchor level volume from the stub book."""
    bus = EventBus()
    received: list[AbsorptionEvent] = []
    bus.subscribe(AbsorptionEvent, received.append)
    cfg = AbsorptionConfig(
        trigger_volume=50,
        confirmation_window_ms=1000,
        cooldown_ms=0,
        hold_band_ticks=3.0,
        break_band_ticks=5.0,
        sweep_min_volume=10_000,
        tick_size=0.10,
    )
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    book.level_volume = 60  # passive level refilled to 60% of the anchor

    event = await detector.on_trade(
        _trade(Side.BUY, 1, _BASE_TS + timedelta(seconds=2), price=3360.0)
    )
    await asyncio.sleep(0)

    assert event is not None
    assert isinstance(event, AbsorptionEvent)
    assert event.outcome == "HELD"
    assert event.refill_ratio == pytest.approx(0.6)


@pytest.mark.asyncio
async def test_session_reset_clears_candidates():
    cfg = AbsorptionConfig(trigger_volume=50, confirmation_window_ms=60_000, cooldown_ms=0)
    detector = AbsorptionDetector(EventBus(), cfg)

    await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS))
    assert len(detector._candidates) == 1

    detector.reset_session()
    assert len(detector._candidates) == 0
    assert len(detector._accumulators) == 0
    assert len(detector._volume_history) == 0
    assert len(detector._cooldowns) == 0
    assert len(detector._recent_events) == 0
    assert len(detector._recent_sweeps) == 0


@pytest.mark.asyncio
async def test_get_recent_includes_outcome_fields():
    """get_recent rows must carry the new lifecycle fields."""
    cfg = AbsorptionConfig(
        trigger_volume=50,
        confirmation_window_ms=1000,
        cooldown_ms=0,
        hold_band_ticks=3.0,
        break_band_ticks=5.0,
        sweep_min_volume=10_000,
        tick_size=0.10,
    )
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(EventBus(), cfg, order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    event = await detector.on_trade(
        _trade(Side.BUY, 1, _BASE_TS + timedelta(seconds=2), price=3360.0)
    )
    assert event is not None

    rows = await detector.get_recent("GCM6", minutes=30, now=_BASE_TS + timedelta(minutes=1))
    assert len(rows) >= 1
    row = rows[0]
    for key in (
        "outcome", "displacement_ticks", "refill_ratio", "one_sided",
        "confirmation_window_s", "aggressor_side", "absorbing_side",
        "signal_horizon", "window_seconds", "window_fill_pct",
    ):
        assert key in row
    assert row["outcome"] == "HELD"
    assert row["aggressor_side"] == "BUY"
    assert row["absorbing_side"] == "SELL"


@pytest.mark.asyncio
async def test_get_recent_matches_an_exchange_qualified_instrument():
    """S06/B22: stored events carry the bare contract, callers pass qualified.

    ``ContextEngine.build_context`` hands these methods the exchange-qualified
    instrument (``GCM6:COMEX``) while every stored event carries the bare
    contract (``GCM6``). A raw ``==`` therefore returned ``[]`` on EVERY call —
    and an empty list reads as "no absorption happened", not as an error, so it
    was invisible for weeks while permanently blinding mech rules R1/R2/R7.

    Existing coverage missed it because every test queried with the same bare
    form it stored.
    """
    cfg = AbsorptionConfig(
        trigger_volume=50,
        confirmation_window_ms=1000,
        cooldown_ms=0,
        hold_band_ticks=3.0,
        break_band_ticks=5.0,
        sweep_min_volume=10_000,
        tick_size=0.10,
    )
    detector = AbsorptionDetector(
        EventBus(), cfg, order_book=_StubOrderBook(mid=3350.0, level_volume=100)
    )

    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    assert await detector.on_trade(
        _trade(Side.BUY, 1, _BASE_TS + timedelta(seconds=2), price=3360.0)
    ) is not None

    now = _BASE_TS + timedelta(minutes=1)
    bare = await detector.get_recent("GCM6", minutes=30, now=now)
    qualified = await detector.get_recent("GCM6:COMEX", minutes=30, now=now)
    assert bare, "precondition: the bare form must match"
    assert qualified == bare, "the qualified form must resolve to the same events"

    # A DIFFERENT contract must still not match — normalising to the product
    # root would collapse the roll-contamination guard (S07/S26).
    assert await detector.get_recent("GCV6:COMEX", minutes=30, now=now) == []


@pytest.mark.asyncio
async def test_get_recent_sweeps_includes_outcome_fields():
    cfg = AbsorptionConfig(
        trigger_volume=50,
        confirmation_window_ms=60_000,
        cooldown_ms=0,
        sweep_min_volume=100,
        sweep_ratio_threshold=0.70,
        break_band_ticks=5.0,
        tick_size=0.10,
    )
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(EventBus(), cfg, order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    book.mid = 3351.0  # 10 ticks -> IMPACT
    event = await detector.on_trade(_trade(Side.BUY, 5, _BASE_TS + timedelta(seconds=1)))
    assert isinstance(event, SweepEvent)

    rows = await detector.get_recent_sweeps("GCM6", minutes=30, now=_BASE_TS + timedelta(minutes=1))
    assert len(rows) >= 1
    row = rows[0]
    for key in ("displacement_ticks", "outcome", "one_sided"):
        assert key in row
    assert row["outcome"] == "BROKEN"


@pytest.mark.asyncio
async def test_exchange_timestamp_used_not_wallclock():
    """Event timestamps come from the exchange feed, not datetime.now()."""
    cfg = AbsorptionConfig(
        trigger_volume=50,
        confirmation_window_ms=1000,
        cooldown_ms=0,
        hold_band_ticks=3.0,
        break_band_ticks=5.0,
        sweep_min_volume=10_000,
        tick_size=0.10,
    )
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(EventBus(), cfg, order_book=book)

    ts = datetime(2026, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
    assert await detector.on_trade(_trade(Side.BUY, 60, ts)) is None
    finalize_ts = ts + timedelta(seconds=2)
    event = await detector.on_trade(_trade(Side.BUY, 1, finalize_ts, price=3360.0))

    assert event is not None
    assert event.timestamp == finalize_ts


def _impact_cfg(**overrides) -> AbsorptionConfig:
    base = {
        "trigger_volume": 50,
        "confirmation_window_ms": 60_000,
        "cooldown_ms": 0,
        "hold_band_ticks": 3.0,
        "break_band_ticks": 5.0,
        "sweep_min_volume": 10_000,
        "tick_size": 0.10,
    }
    base.update(overrides)
    return AbsorptionConfig(**base)


@pytest.mark.asyncio
async def test_away_print_sweep_emits_impact_before_deadline():
    """A sweep that walks the mid AWAY from the level still emits IMPACT promptly.

    Regression for the audit probe: prints at OTHER prices used to leave the
    candidate stranded because displacement was only checked on same-price trades.
    """
    bus = EventBus()
    sweeps: list[SweepEvent] = []
    absorptions: list[AbsorptionEvent] = []
    bus.subscribe(SweepEvent, sweeps.append)
    bus.subscribe(AbsorptionEvent, absorptions.append)
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, _impact_cfg(), order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS, price=3350.0)) is None
    book.mid = 3351.0  # +10 ticks, beyond the 5-tick break band
    # Print walks AWAY from the candidate price (3345, not 3350).
    event = await detector.on_trade(
        _trade(Side.BUY, 5, _BASE_TS + timedelta(seconds=1), price=3345.0)
    )
    await asyncio.sleep(0)

    assert isinstance(event, SweepEvent)
    assert event.detection_method == "IMPACT"
    assert event.outcome == "BROKEN"
    assert event.price_level == pytest.approx(3350.0)
    assert event.displacement_ticks == pytest.approx(10.0)
    assert event.confirmation_window_s == pytest.approx(1.0)
    assert 3350.0 not in detector._candidates
    assert absorptions == []


@pytest.mark.asyncio
async def test_pinned_one_sided_holds_not_ratio_sweep():
    """A pinned 100-lot one-sided accumulation with a flat mid becomes HELD.

    Regression for the audit probe: RATIO used to fire on accumulated volume
    alone, emitting a bogus disp=0 sweep instead of reaching HELD.
    """
    bus = EventBus()
    sweeps: list[SweepEvent] = []
    absorptions: list[AbsorptionEvent] = []
    bus.subscribe(SweepEvent, sweeps.append)
    bus.subscribe(AbsorptionEvent, absorptions.append)
    cfg = _impact_cfg(confirmation_window_ms=1000, sweep_min_volume=100)
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    # 10 x 10-lot one-sided prints, mid stays flat -> no RATIO sweep.
    for i in range(10):
        out = await detector.on_trade(
            _trade(Side.BUY, 10, _BASE_TS + timedelta(milliseconds=10 * i))
        )
        assert out is None
    assert sweeps == []
    assert 3350.0 in detector._candidates

    # Past the deadline the quiet candidate finalises as HELD.
    await detector.finalize_overdue(_BASE_TS + timedelta(seconds=2))
    await asyncio.sleep(0)

    assert sweeps == []
    assert len(absorptions) == 1
    assert absorptions[0].outcome == "HELD"
    assert absorptions[0].one_sided is True


@pytest.mark.asyncio
async def test_in_band_drift_fizzles_with_counter():
    """A one-sided burst that drifts 4 ticks (hold 3 < x < break 5) fizzles."""
    bus = EventBus()
    sweeps: list[SweepEvent] = []
    absorptions: list[AbsorptionEvent] = []
    bus.subscribe(SweepEvent, sweeps.append)
    bus.subscribe(AbsorptionEvent, absorptions.append)
    cfg = _impact_cfg(confirmation_window_ms=1000)
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    book.mid = 3350.4  # +4 ticks: past hold band, short of break band
    await detector.finalize_overdue(_BASE_TS + timedelta(seconds=2))
    await asyncio.sleep(0)

    assert sweeps == []
    assert absorptions == []
    assert detector._fizzle_counts["in-band-no-hold"] == 1


@pytest.mark.asyncio
async def test_a_fizzle_reaches_production_logs_carrying_its_peak(caplog):
    """A fizzle has to be observable in production, and carry its excursion.

    ``_record_fizzle`` says it counts non-emissions "so silent drops are
    observable". They are not: nothing reads ``_fizzle_counts``, and the line
    it wrote was DEBUG, which is off in production. So the only candidates
    visible to a band calibration are the ones that DID emit, which is the
    censored half.

    The peak is the field that matters rather than the final displacement.
    A break band is a threshold on how far a candidate travels, so the
    calibration needs the excursion of the candidates that travelled and
    then emitted nothing.
    """
    bus = EventBus()
    cfg = _impact_cfg(confirmation_window_ms=1000)
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    with caplog.at_level(
        logging.INFO, logger="booksmart.indicators.absorption.detector"
    ):
        assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
        book.mid = 3350.4  # +4 ticks: past hold band, short of break band
        # An away-price print drives the scan that advances the peak. Without
        # it the peak stays 0.0 and this test would assert a value the code
        # never computes. It has to land INSIDE the confirmation window: on
        # the deadline itself the same call finalises the candidate through
        # _scan_deadlines and pops it before the assertion below.
        await detector.on_trade(
            _trade(Side.BUY, 1, _BASE_TS + timedelta(milliseconds=500), price=3345.0)
        )
        assert detector._candidates[3350.0].peak_displacement_ticks == pytest.approx(4.0)
        # Settle back to +3.5 ticks, still past the hold band. The peak and the
        # final displacement now DIFFER, which is what makes this test able to
        # tell them apart: with both at 4.0 a mutation logging final_disp under
        # the name peak would survive, and the peak is the whole point.
        book.mid = 3350.35
        await detector.finalize_overdue(_BASE_TS + timedelta(seconds=2))
        await asyncio.sleep(0)

    fizzled = [r.getMessage() for r in caplog.records if "fizzled" in r.getMessage()]
    at_level = [m for m in fizzled if "3350.00" in m]
    assert len(at_level) == 1, f"no INFO fizzle record for the candidate: {fizzled}"
    assert "in-band-no-hold" in at_level[0]
    assert "disp=3.5t" in at_level[0]
    assert "peak=4.0t" in at_level[0]


@pytest.mark.asyncio
async def test_finalize_time_displacement_emits_impact_safety_net():
    """A clean break reached only by a quiet drift surfaces via the safety net."""
    bus = EventBus()
    sweeps: list[SweepEvent] = []
    bus.subscribe(SweepEvent, sweeps.append)
    cfg = _impact_cfg(confirmation_window_ms=1000)
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    book.mid = 3350.6  # +6 ticks, beyond break band, with NO further trades
    await detector.finalize_overdue(_BASE_TS + timedelta(seconds=2))
    await asyncio.sleep(0)

    assert len(sweeps) == 1
    assert sweeps[0].detection_method == "IMPACT"
    assert sweeps[0].displacement_ticks == pytest.approx(6.0)
    assert sweeps[0].confirmation_window_s == pytest.approx(2.0)


@pytest.mark.asyncio
async def test_finalize_overdue_emits_held_on_quiet_tape():
    """finalize_overdue resolves a candidate that never sees another trade."""
    bus = EventBus()
    absorptions: list[AbsorptionEvent] = []
    bus.subscribe(AbsorptionEvent, absorptions.append)
    cfg = _impact_cfg(confirmation_window_ms=1000)
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    assert 3350.0 in detector._candidates

    await detector.finalize_overdue(_BASE_TS + timedelta(seconds=2))
    await asyncio.sleep(0)

    assert len(absorptions) == 1
    assert absorptions[0].outcome == "HELD"
    assert 3350.0 not in detector._candidates


@pytest.mark.asyncio
async def test_bbo_gap_at_open_recovers_via_anchor_retry():
    """No BBO at open: anchor is captured on the first subsequent candidate trade."""
    bus = EventBus()
    absorptions: list[AbsorptionEvent] = []
    bus.subscribe(AbsorptionEvent, absorptions.append)
    cfg = _impact_cfg(confirmation_window_ms=1000)
    book = _StubOrderBook(mid=None, level_volume=100)  # BBO gap at open
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    candidate = detector._candidates[3350.0]
    assert candidate.anchor_mid is None  # gap recorded at open

    # BBO recovers; a subsequent candidate trade captures the anchor.
    book.mid = 3350.0
    assert await detector.on_trade(
        _trade(Side.BUY, 5, _BASE_TS + timedelta(milliseconds=100))
    ) is None
    assert detector._candidates[3350.0].anchor_mid == pytest.approx(3350.0)

    await detector.finalize_overdue(_BASE_TS + timedelta(seconds=2))
    await asyncio.sleep(0)
    assert len(absorptions) == 1
    assert absorptions[0].outcome == "HELD"


@pytest.mark.asyncio
async def test_bbo_gap_at_finalize_drops_with_log(caplog):
    """No BBO at finalise: the candidate is dropped with an info log + counter."""
    import logging

    bus = EventBus()
    absorptions: list[AbsorptionEvent] = []
    bus.subscribe(AbsorptionEvent, absorptions.append)
    cfg = _impact_cfg(confirmation_window_ms=1000)
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    book.mid = None  # BBO gap at finalise -> no displacement evidence

    with caplog.at_level(logging.INFO, logger="booksmart.indicators.absorption.detector"):
        await detector.finalize_overdue(_BASE_TS + timedelta(seconds=2))
    await asyncio.sleep(0)

    assert absorptions == []
    assert detector._fizzle_counts["no_mid"] == 1
    assert any("BBO unavailable" in r.message for r in caplog.records)


@pytest.mark.asyncio
async def test_dominance_flip_refill_uses_final_absorbing_side():
    """When SELL flow overtakes BUY, refill uses the BUY (bid) anchor it absorbs."""
    bus = EventBus()
    absorptions: list[AbsorptionEvent] = []
    bus.subscribe(AbsorptionEvent, absorptions.append)
    cfg = _impact_cfg(confirmation_window_ms=1000)
    # Asymmetric book: bid (BUY) anchor 80, ask (SELL) anchor 200.
    book = _StubOrderBook(mid=3350.0, bid_volume=80, ask_volume=200)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    # Open BUY-dominant.
    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    # Heavier SELL flow flips dominance: aggressor=SELL, absorbing=BUY (bid).
    assert await detector.on_trade(
        _trade(Side.SELL, 120, _BASE_TS + timedelta(milliseconds=100))
    ) is None

    # Bid refills to 60 (60/80 = 0.75); ask anchor (200) must NOT be used.
    book.bid_volume = 60
    await detector.finalize_overdue(_BASE_TS + timedelta(seconds=2))
    await asyncio.sleep(0)

    assert len(absorptions) == 1
    event = absorptions[0]
    assert event.outcome == "HELD"
    assert event.aggressor_side == Side.SELL
    assert event.absorbing_side == Side.BUY
    assert event.refill_ratio == pytest.approx(0.75)


@pytest.mark.asyncio
async def test_peak_displacement_recorded_on_held_event():
    """An in-band 2-tick excursion that returns is carried as the event peak."""
    bus = EventBus()
    absorptions: list[AbsorptionEvent] = []
    bus.subscribe(AbsorptionEvent, absorptions.append)
    cfg = _impact_cfg(confirmation_window_ms=1000)
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    book.mid = 3350.2  # +2 ticks excursion, within hold band
    assert await detector.on_trade(
        _trade(Side.BUY, 5, _BASE_TS + timedelta(milliseconds=100))
    ) is None
    book.mid = 3350.0  # mid returns to the anchor before the deadline

    await detector.finalize_overdue(_BASE_TS + timedelta(seconds=2))
    await asyncio.sleep(0)

    assert len(absorptions) == 1
    assert absorptions[0].outcome == "HELD"
    assert absorptions[0].peak_displacement_ticks == pytest.approx(2.0)

    rows = await detector.get_recent("GCM6", minutes=30, now=_BASE_TS + timedelta(minutes=1))
    assert rows[0]["peak_displacement_ticks"] == pytest.approx(2.0)


@pytest.mark.asyncio
async def test_refill_ratio_clamped_to_ceiling():
    """A refill far above the anchor is clamped to fit NUMERIC(8,4)."""
    bus = EventBus()
    absorptions: list[AbsorptionEvent] = []
    bus.subscribe(AbsorptionEvent, absorptions.append)
    cfg = _impact_cfg(confirmation_window_ms=1000)
    # BUY-dominant -> absorbing side is SELL (ask). Ask anchor = 1.
    book = _StubOrderBook(mid=3350.0, bid_volume=100, ask_volume=1)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    book.ask_volume = 50_000  # absurd refill -> 50000/1 = 50000

    await detector.finalize_overdue(_BASE_TS + timedelta(seconds=2))
    await asyncio.sleep(0)

    assert len(absorptions) == 1
    assert absorptions[0].outcome == "HELD"
    assert absorptions[0].refill_ratio == pytest.approx(9999.0)


# --- A-1: accumulation age cap + promotion-anchored confirmation window ---


@pytest.mark.asyncio
async def test_slow_drip_never_promotes_under_age_cap():
    """1 lot every 10s for 10 minutes never promotes: the age cap keeps resetting.

    60 one-lot prints total 60 lots, ABOVE the 50-lot trigger, so without the
    age cap the accumulation would promote. The cap retires the over-aged
    accumulator (every ~50s here) before it ever reaches the trigger.
    """
    bus = EventBus()
    absorptions: list[AbsorptionEvent] = []
    sweeps: list[SweepEvent] = []
    bus.subscribe(AbsorptionEvent, absorptions.append)
    bus.subscribe(SweepEvent, sweeps.append)
    cfg = AbsorptionConfig(
        trigger_volume=50,
        confirmation_window_ms=45_000,
        accumulation_max_age_ms=45_000,
        cooldown_ms=0,
        sweep_min_volume=10_000,
        tick_size=0.10,
    )
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    for i in range(60):
        out = await detector.on_trade(
            _trade(Side.BUY, 1, _BASE_TS + timedelta(seconds=10 * i))
        )
        assert out is None

    assert detector._candidates == {}
    assert absorptions == []
    assert sweeps == []


@pytest.mark.asyncio
async def test_over_aged_accumulation_restarts_instead_of_promoting():
    """30 lots at t0 + 25 lots at t0+50s (> 45s cap) must NOT promote.

    The discriminating case for the age cap: 30 + 25 = 55 lots would clear the
    50-lot trigger, but the second print arrives past the cap, so the
    accumulator is retired (30 lots to history) and restarted at 25 lots.
    """
    bus = EventBus()
    absorptions: list[AbsorptionEvent] = []
    sweeps: list[SweepEvent] = []
    bus.subscribe(AbsorptionEvent, absorptions.append)
    bus.subscribe(SweepEvent, sweeps.append)
    cfg = AbsorptionConfig(
        trigger_volume=50,
        confirmation_window_ms=45_000,
        accumulation_max_age_ms=45_000,
        cooldown_ms=0,
        sweep_min_volume=10_000,
        tick_size=0.10,
    )
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 30, _BASE_TS)) is None
    assert await detector.on_trade(
        _trade(Side.BUY, 25, _BASE_TS + timedelta(seconds=50))
    ) is None

    assert detector._candidates == {}
    assert absorptions == []
    assert sweeps == []
    # The restarted accumulator carries only the post-reset 25 lots.
    assert detector._accumulators[3350.0].total_volume == 25


@pytest.mark.asyncio
async def test_burst_finalizes_on_promotion_anchored_deadline():
    """A burst promotes at t0+5s; deadline is promotion+window, span ~= 45s."""
    bus = EventBus()
    absorptions: list[AbsorptionEvent] = []
    bus.subscribe(AbsorptionEvent, absorptions.append)
    cfg = AbsorptionConfig(
        trigger_volume=50,
        confirmation_window_ms=45_000,
        accumulation_max_age_ms=45_000,
        cooldown_ms=0,
        hold_band_ticks=3.0,
        break_band_ticks=5.0,
        sweep_min_volume=10_000,
        tick_size=0.10,
    )
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    # 25 lots at t0, 25 lots at t0+5s -> crosses the trigger at t0+5s.
    assert await detector.on_trade(_trade(Side.BUY, 25, _BASE_TS)) is None
    assert await detector.on_trade(
        _trade(Side.BUY, 25, _BASE_TS + timedelta(seconds=5))
    ) is None
    candidate = detector._candidates[3350.0]
    assert candidate.promoted_at == _BASE_TS + timedelta(seconds=5)
    assert candidate.deadline == _BASE_TS + timedelta(seconds=50)

    # At t0+46s the promotion-anchored deadline (t0+50s) has NOT passed.
    await detector.finalize_overdue(_BASE_TS + timedelta(seconds=46))
    await asyncio.sleep(0)
    assert absorptions == []
    assert 3350.0 in detector._candidates

    # At t0+50s it finalises; the observed span is ~45s (allowing scan granularity).
    await detector.finalize_overdue(_BASE_TS + timedelta(seconds=50))
    await asyncio.sleep(0)
    assert len(absorptions) == 1
    assert absorptions[0].outcome == "HELD"
    assert 44.0 <= absorptions[0].confirmation_window_s <= 60.0


@pytest.mark.asyncio
async def test_late_trade_within_age_cap_promotes_and_anchors_deadline():
    """30 lots at t0 + 25 lots at t0+40s (within cap) promote at t0+40s."""
    cfg = AbsorptionConfig(
        trigger_volume=50,
        confirmation_window_ms=45_000,
        accumulation_max_age_ms=45_000,
        cooldown_ms=0,
        sweep_min_volume=10_000,
        tick_size=0.10,
    )
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(EventBus(), cfg, order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 30, _BASE_TS)) is None
    assert len(detector._candidates) == 0  # 30 < trigger, still accumulating

    # 40s later (< 45s cap) the accumulation is NOT reset; 30+25 crosses trigger.
    assert await detector.on_trade(
        _trade(Side.BUY, 25, _BASE_TS + timedelta(seconds=40))
    ) is None
    candidate = detector._candidates[3350.0]
    assert candidate.promoted_at == _BASE_TS + timedelta(seconds=40)
    assert candidate.deadline == _BASE_TS + timedelta(seconds=85)


# --- A-2: direction-aware REJECTED vs BROKEN ---


@pytest.mark.asyncio
async def test_adverse_break_one_sided_emits_rejected_absorption():
    """Buy-dominant flow pushed back 6 ticks adversely -> REJECTED, not a sweep."""
    bus = EventBus()
    absorptions: list[AbsorptionEvent] = []
    sweeps: list[SweepEvent] = []
    bus.subscribe(AbsorptionEvent, absorptions.append)
    bus.subscribe(SweepEvent, sweeps.append)
    cfg = _impact_cfg(cooldown_ms=30_000)
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    book.mid = 3349.4  # -6 ticks: adverse for BUY aggressor, beyond break band
    event = await detector.on_trade(_trade(Side.BUY, 5, _BASE_TS + timedelta(seconds=1)))
    await asyncio.sleep(0)

    assert isinstance(event, AbsorptionEvent)
    assert event.outcome == "REJECTED"
    assert event.detection_method == "ABSORPTION"
    assert event.aggressor_side == Side.BUY
    assert event.absorbing_side == Side.SELL
    assert event.one_sided is True
    assert event.displacement_ticks == pytest.approx(-6.0)
    assert sweeps == []
    assert 3350.0 not in detector._candidates
    # Cooldown applied at the level.
    assert detector._cooldowns.get(3350.0) is not None


@pytest.mark.asyncio
async def test_adverse_break_mixed_flow_emits_nothing():
    """Mixed (55/45) flow pushed back 6 ticks emits NOTHING.

    Was ``test_adverse_break_mixed_flow_emits_impact_sweep``, which pinned the
    legacy branch that labelled an adverse mixed break an IMPACT sweep with
    one_sided=False. Retired 2026-08-25: a sweep is a claim about one-sided
    flow, so this case is neither a sweep nor a rejection. The 55/45 split is
    kept because it sits just under the 0.60 gate, pinning which side of the
    boundary a near-miss falls on.
    """
    bus = EventBus()
    absorptions: list[AbsorptionEvent] = []
    sweeps: list[SweepEvent] = []
    bus.subscribe(AbsorptionEvent, absorptions.append)
    bus.subscribe(SweepEvent, sweeps.append)
    cfg = _impact_cfg(min_one_sided_ratio=0.60)
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    # 55 BUY + 45 SELL: dominant BUY but share 0.55 < 0.60 -> mixed.
    assert await detector.on_trade(_trade(Side.BUY, 55, _BASE_TS)) is None
    assert await detector.on_trade(
        _trade(Side.SELL, 45, _BASE_TS + timedelta(milliseconds=10))
    ) is None
    book.mid = 3349.4  # -6 ticks adverse for the BUY-dominant side
    event = await detector.on_trade(_trade(Side.BUY, 1, _BASE_TS + timedelta(seconds=1)))
    await asyncio.sleep(0)

    assert event is None
    assert sweeps == []
    assert absorptions == []
    # Still pending: flow that later turns one-sided can still resolve it.
    assert 3350.0 in detector._candidates


@pytest.mark.asyncio
async def test_break_at_the_one_sided_boundary_emits():
    """60/40 is exactly the 0.60 gate and must emit; 59/41 must not.

    The boundary arm: every other test here straddles the gate, which pins
    which side each case falls on but not where the gate itself sits.
    """
    async def _run(buy: int, sell: int):
        bus = EventBus()
        sweeps: list[SweepEvent] = []
        bus.subscribe(SweepEvent, sweeps.append)
        book = _StubOrderBook(mid=3350.0, level_volume=100)
        detector = AbsorptionDetector(
            bus, _impact_cfg(min_one_sided_ratio=0.60), order_book=book
        )
        await detector.on_trade(_trade(Side.BUY, buy, _BASE_TS))
        await detector.on_trade(
            _trade(Side.SELL, sell, _BASE_TS + timedelta(milliseconds=10))
        )
        book.mid = 3350.6  # +6 ticks favourable for the BUY-dominant side
        # The trade that drives the scan must land AWAY from the candidate, or
        # it accumulates into it and moves the share off the boundary: a 1-lot
        # BUY at 3350.0 makes 60/40 into 61/101 = 0.604, which passes a strict
        # ">" gate and so leaves the boundary untested. _scan_impact sweeps
        # every candidate whatever the incoming price, so 3345.0 still scans it.
        await detector.on_trade(
            _trade(Side.BUY, 1, _BASE_TS + timedelta(seconds=1), price=3345.0)
        )
        await asyncio.sleep(0)
        return sweeps

    assert len(await _run(60, 40)) == 1  # share exactly 0.60
    assert await _run(59, 41) == []      # share 0.59


@pytest.mark.asyncio
async def test_favourable_break_emits_impact_sweep():
    """Buy-dominant flow that runs +6 ticks WITH the aggressor -> IMPACT sweep."""
    bus = EventBus()
    absorptions: list[AbsorptionEvent] = []
    sweeps: list[SweepEvent] = []
    bus.subscribe(AbsorptionEvent, absorptions.append)
    bus.subscribe(SweepEvent, sweeps.append)
    cfg = _impact_cfg()
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    book.mid = 3350.6  # +6 ticks favourable for BUY aggressor
    event = await detector.on_trade(_trade(Side.BUY, 5, _BASE_TS + timedelta(seconds=1)))
    await asyncio.sleep(0)

    assert isinstance(event, SweepEvent)
    assert event.detection_method == "IMPACT"
    assert event.outcome == "BROKEN"
    assert event.displacement_ticks == pytest.approx(6.0)
    assert absorptions == []


@pytest.mark.asyncio
async def test_ratio_sweep_only_on_favourable_displacement():
    """RATIO fires on favourable directional displacement, not adverse.

    Both arms move the mid 6 ticks, one tick past the 5-tick break band, so the
    ONLY difference between them is the sign. Holding the magnitude equal is
    what makes this a test of direction; the arms used to sit at 4 ticks, where
    the adverse one failed on magnitude as well and proved less than it looked.

    Driven through ``_check_ratio_exit`` rather than ``on_trade`` because at a
    break-band displacement ``_scan_impact`` reaches the candidate first and
    resolves it as IMPACT or REJECTED.
    """
    cfg = _impact_cfg(
        sweep_min_volume=100, sweep_ratio_threshold=0.70, hold_band_ticks=3.0
    )
    ts = _BASE_TS + timedelta(seconds=1)

    # Adverse: sell-dominant flow, mid +6 ticks (directional -6) -> NO sweep.
    bus_adv = EventBus()
    book_adv = _StubOrderBook(mid=3350.0, level_volume=100)
    det_adv = AbsorptionDetector(bus_adv, cfg, order_book=book_adv)
    assert await det_adv.on_trade(_trade(Side.SELL, 200, _BASE_TS)) is None
    assert await det_adv._check_ratio_exit(
        det_adv._candidates[3350.0], "GCM6", 3350.6, ts
    ) is None

    # Favourable: sell-dominant flow, mid -6 ticks (directional +6) -> RATIO.
    bus_fav = EventBus()
    book_fav = _StubOrderBook(mid=3350.0, level_volume=100)
    det_fav = AbsorptionDetector(bus_fav, cfg, order_book=book_fav)
    assert await det_fav.on_trade(_trade(Side.SELL, 200, _BASE_TS)) is None
    event = await det_fav._check_ratio_exit(
        det_fav._candidates[3350.0], "GCM6", 3349.4, ts
    )
    await asyncio.sleep(0)
    assert isinstance(event, SweepEvent)
    assert event.detection_method == "RATIO"
    assert event.displacement_ticks == pytest.approx(-6.0)


# --- A-3: HELD peak guard ---


@pytest.mark.asyncio
async def test_held_tolerates_transient_excursion_within_break_band():
    """A 4.5-tick excursion that returns to 0.5 by the deadline is HELD with peak 4.5."""
    bus = EventBus()
    absorptions: list[AbsorptionEvent] = []
    sweeps: list[SweepEvent] = []
    bus.subscribe(AbsorptionEvent, absorptions.append)
    bus.subscribe(SweepEvent, sweeps.append)
    cfg = _impact_cfg(confirmation_window_ms=1000, hold_band_ticks=3.0, break_band_ticks=5.0)
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    book.mid = 3350.45  # +4.5 ticks: within (hold 3, break 5], transient
    assert await detector.on_trade(
        _trade(Side.BUY, 5, _BASE_TS + timedelta(milliseconds=100))
    ) is None
    assert sweeps == []  # excursion short of the break band emits nothing
    book.mid = 3350.05  # returns to +0.5 ticks before the deadline

    await detector.finalize_overdue(_BASE_TS + timedelta(seconds=2))
    await asyncio.sleep(0)

    assert len(absorptions) == 1
    assert absorptions[0].outcome == "HELD"
    assert absorptions[0].peak_displacement_ticks == pytest.approx(4.5)


def _mixed_burst(ts: datetime, price: float = 3350.0):
    """30 BUY + 30 SELL at one level: 0.50 one-sided share, under the 0.60 gate."""
    return (
        _trade(Side.BUY, 30, ts, price=price),
        _trade(Side.SELL, 30, ts + timedelta(milliseconds=10), price=price),
    )


@pytest.mark.asyncio
async def test_mixed_flow_favourable_break_emits_nothing():
    """Balanced two-way churn that drifts past the break band is NOT a sweep.

    Measured 2026-08-25: 81% of emitted ES sweeps were mixed flow (median
    volume-delta ratio 0.10). A sweep is one-sided flow overwhelming a level;
    two-way volume at a busy level that happens to drift is churn.
    """
    bus = EventBus()
    sweeps: list[SweepEvent] = []
    absorptions: list[AbsorptionEvent] = []
    bus.subscribe(SweepEvent, sweeps.append)
    bus.subscribe(AbsorptionEvent, absorptions.append)
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, _impact_cfg(), order_book=book)

    for t in _mixed_burst(_BASE_TS):
        await detector.on_trade(t)
    assert 3350.0 in detector._candidates
    book.mid = 3351.0  # +10 ticks, favourable to the BUY-dominant side
    event = await detector.on_trade(
        _trade(Side.BUY, 5, _BASE_TS + timedelta(seconds=1), price=3345.0)
    )
    await asyncio.sleep(0)

    assert event is None
    assert sweeps == []
    assert absorptions == []


@pytest.mark.asyncio
async def test_mixed_flow_adverse_break_emits_nothing():
    """The legacy adverse-mixed branch emitted an IMPACT sweep; it must not."""
    bus = EventBus()
    sweeps: list[SweepEvent] = []
    absorptions: list[AbsorptionEvent] = []
    bus.subscribe(SweepEvent, sweeps.append)
    bus.subscribe(AbsorptionEvent, absorptions.append)
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, _impact_cfg(), order_book=book)

    for t in _mixed_burst(_BASE_TS):
        await detector.on_trade(t)
    book.mid = 3349.0  # -10 ticks, adverse to the BUY-dominant side
    event = await detector.on_trade(
        _trade(Side.BUY, 5, _BASE_TS + timedelta(seconds=1), price=3345.0)
    )
    await asyncio.sleep(0)

    assert event is None
    assert sweeps == []
    assert absorptions == []


@pytest.mark.asyncio
async def test_one_sided_adverse_break_still_emits_rejected():
    """Positive control for the gate: one-sided flow rejected by the level."""
    bus = EventBus()
    absorptions: list[AbsorptionEvent] = []
    bus.subscribe(AbsorptionEvent, absorptions.append)
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, _impact_cfg(), order_book=book)

    await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS))
    book.mid = 3349.0  # -10 ticks, adverse to a 100% BUY aggressor
    event = await detector.on_trade(
        _trade(Side.BUY, 5, _BASE_TS + timedelta(seconds=1), price=3345.0)
    )
    await asyncio.sleep(0)

    assert isinstance(event, AbsorptionEvent)
    assert event.outcome == "REJECTED"


@pytest.mark.asyncio
async def test_mixed_break_is_counted_as_a_fizzle_reason():
    """A mixed break must be observable, not a silent drop."""
    bus = EventBus()
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, _impact_cfg(), order_book=book)

    for t in _mixed_burst(_BASE_TS):
        await detector.on_trade(t)
    book.mid = 3351.0
    await detector.on_trade(_trade(Side.BUY, 5, _BASE_TS + timedelta(seconds=1), price=3345.0))
    await detector.finalize_overdue(_BASE_TS + timedelta(seconds=90))
    await asyncio.sleep(0)

    assert detector._fizzle_counts["mixed-break"] == 1
    # A mixed burst was never an absorption attempt, so it must not inflate the
    # per-level base rate that HELD events report as prior_fizzles_at_level.
    assert detector._level_fizzles.get(3350.0, 0) == 0


@pytest.mark.asyncio
async def test_cooldown_covers_the_hold_band_not_one_price():
    """One push emits across adjacent levels; the cooldown must span the band.

    Measured 2026-08-25: 34% of NQ sweeps arrived within 5s of the prior one.
    """
    bus = EventBus()
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(
        bus, _impact_cfg(cooldown_ms=30_000, hold_band_ticks=3.0), order_book=book
    )

    await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS))
    book.mid = 3351.0
    assert isinstance(
        await detector.on_trade(
            _trade(Side.BUY, 5, _BASE_TS + timedelta(seconds=1), price=3345.0)
        ),
        SweepEvent,
    )

    # Both arms sit ON the boundary rather than straddling it, so they pin where
    # the band ends and not merely which side each level falls on: exactly
    # hold_band_ticks away is the last cooled level, and one tick further is the
    # first free one. Probing at 2 and 6 left `band - 1` alive.
    await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS + timedelta(seconds=2), price=3350.3))
    assert 3350.3 not in detector._candidates
    await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS + timedelta(seconds=3), price=3350.4))
    assert 3350.4 in detector._candidates


async def _emit_impact(bus, book) -> AbsorptionDetector:
    detector = AbsorptionDetector(bus, _impact_cfg(cooldown_ms=30_000), order_book=book)
    await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS))
    book.mid = 3351.0  # +10 ticks favourable, past the 5-tick break band
    out = await detector.on_trade(_trade(Side.BUY, 5, _BASE_TS + timedelta(seconds=1)))
    assert isinstance(out, SweepEvent)
    return detector


async def _emit_rejected(bus, book) -> AbsorptionDetector:
    detector = AbsorptionDetector(bus, _impact_cfg(cooldown_ms=30_000), order_book=book)
    await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS))
    book.mid = 3349.4  # -6 ticks: adverse for a BUY aggressor
    out = await detector.on_trade(_trade(Side.BUY, 5, _BASE_TS + timedelta(seconds=1)))
    assert isinstance(out, AbsorptionEvent) and out.outcome == "REJECTED"
    return detector


async def _emit_held(bus, book) -> AbsorptionDetector:
    detector = AbsorptionDetector(
        bus,
        _impact_cfg(confirmation_window_ms=1000, sweep_min_volume=100, cooldown_ms=30_000),
        order_book=book,
    )
    for i in range(10):
        await detector.on_trade(_trade(Side.BUY, 10, _BASE_TS + timedelta(milliseconds=10 * i)))
    await detector.finalize_overdue(_BASE_TS + timedelta(seconds=2))
    await asyncio.sleep(0)
    return detector


@pytest.mark.parametrize(
    "emit", [_emit_impact, _emit_rejected, _emit_held], ids=["IMPACT", "REJECTED", "HELD"]
)
@pytest.mark.asyncio
async def test_every_emission_site_cools_the_whole_band(emit):
    """All three sites route through ``_apply_cooldown``, not just the sweep.

    The band was wired into ``_emit_sweep``, ``_emit_rejected`` and
    ``_emit_absorption`` in one commit and asserted at the sweep site alone, so
    either of the other two could have been left keyed to the single emitted
    price and every cooldown test would still pass. HELD is the one that matters
    most in practice: it is the most common outcome, so a HELD that cooled one
    price would leak the burst the band exists to suppress.
    """
    bus = EventBus()
    book = _StubOrderBook(mid=3350.0, level_volume=100)

    detector = await emit(bus, book)

    assert 3350.0 in detector._cooldowns
    assert 3350.3 in detector._cooldowns  # exactly hold_band_ticks away
    assert 3349.7 in detector._cooldowns  # and on the other side
    assert 3350.4 not in detector._cooldowns  # one tick past the band


@pytest.mark.asyncio
async def test_an_overlapping_cooldown_never_shortens_an_existing_one():
    """A later expiry survives a second emission that would write an earlier one.

    Two emissions a few ticks apart have overlapping bands, so the second one
    rewrites levels the first already cooled. With a constant ``cooldown_ms`` and
    trade timestamps in order the second expiry is always the later of the two
    and the guard never bites, which is why nothing reached it before. It bites
    on OUT-OF-ORDER timestamps: trades carry ``exchange_timestamp``, the feed
    does not guarantee arrival order, and one late-delivered trade would
    otherwise cut a live cooldown short and re-open the burst the band exists to
    suppress.
    """
    bus = EventBus()
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(
        bus, _impact_cfg(cooldown_ms=30_000, hold_band_ticks=3.0), order_book=book
    )

    # First emission at 3350.0, timestamped 10s in: cools 3349.7-3350.3 to +40s.
    late = _BASE_TS + timedelta(seconds=10)
    await detector.on_trade(_trade(Side.BUY, 60, late))
    book.mid = 3351.0
    assert isinstance(
        await detector.on_trade(_trade(Side.BUY, 5, late, price=3345.0)), SweepEvent
    )
    assert detector._cooldowns[3350.2] == late + timedelta(seconds=30)

    # Second emission at 3350.4, outside that band so it can still arm, but its
    # own band reaches back to 3350.1 and it is timestamped 10s EARLIER.
    book.mid = 3350.0
    await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS, price=3350.4))
    book.mid = 3351.4
    assert isinstance(
        await detector.on_trade(_trade(Side.BUY, 5, _BASE_TS, price=3345.0)), SweepEvent
    )

    assert detector._cooldowns[3350.2] == late + timedelta(seconds=30)
    assert detector._cooldowns[3350.4] == _BASE_TS + timedelta(seconds=30)


@pytest.mark.asyncio
async def test_tiny_accumulator_does_not_feed_the_adaptive_floor():
    """The adaptive floor is mean+2sd of BURST sizes, not of every level touched.

    A level grazed by a couple of lots is not evidence about burst size;
    admitting those pinned the floor to the manual trigger (measured
    2026-08-25: GC threshold_used was exactly 50 on every emission).

    Negative arm only. This test carried a 60-lot positive arm that resolved
    through promotion and ``_finalize``, which appends on its own path, so it
    never reached the guard it was meant to exercise; the real positive arm is
    ``test_the_accumulator_floor_admits_the_qualifying_side`` below.
    """
    bus = EventBus()
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(
        bus, _impact_cfg(accumulation_max_age_ms=1_000), order_book=book
    )

    # 2 lots, then a trade past the age cap retires the window.
    await detector.on_trade(_trade(Side.BUY, 2, _BASE_TS, price=3352.0))
    await detector.on_trade(_trade(Side.BUY, 2, _BASE_TS + timedelta(seconds=2), price=3352.0))
    assert list(detector._volume_history) == []


@pytest.mark.asyncio
async def test_the_accumulator_floor_admits_the_qualifying_side():
    """Both arms of the 10 percent gate, on a retired PRE-CANDIDATE accumulator.

    The negative arm above proves a two-lot window is excluded, but its positive
    counterpart went through promotion and ``_finalize``, which appends to
    ``_volume_history`` on its own path: ``_record_accumulator_volume`` could
    have rejected every total and stayed green. Here both arms retire below
    ``trigger_volume`` so neither ever promotes, and the boundary is exact at
    ``50 * 0.10 = 5``: four lots out, five lots in.
    """
    bus = EventBus()
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(
        bus, _impact_cfg(trigger_volume=50, accumulation_max_age_ms=1_000), order_book=book
    )

    # Each level accumulates, then a trade past the age cap retires that window.
    await detector.on_trade(_trade(Side.BUY, 4, _BASE_TS, price=3352.0))
    await detector.on_trade(_trade(Side.BUY, 1, _BASE_TS + timedelta(seconds=2), price=3352.0))
    assert list(detector._volume_history) == []

    await detector.on_trade(_trade(Side.BUY, 5, _BASE_TS, price=3353.0))
    await detector.on_trade(_trade(Side.BUY, 1, _BASE_TS + timedelta(seconds=2), price=3353.0))
    assert list(detector._volume_history) == [5.0]


@pytest.mark.asyncio
async def test_zero_absorbing_anchor_is_recaptured_within_the_window():
    """A 0 level read is absence of evidence, not evidence of an empty level.

    ``order_book.get_level_volume`` returns 0 for a level it cannot see, and 0
    both when the level is genuinely empty and when the burst consumed it just
    before the candidate opened. Treating 0 as "captured" left refill_ratio
    NULL on 63-74% of HELD emissions (measured 2026-08-25), and NULL passes the
    HELD gate by default, so the refill half of HELD went unverified.
    """
    bus = EventBus()
    absorptions: list[AbsorptionEvent] = []
    bus.subscribe(AbsorptionEvent, absorptions.append)
    # BUY aggressor absorbs against the ASK, which reads 0 at open.
    book = _StubOrderBook(mid=3350.0, level_volume=100, ask_volume=0)
    detector = AbsorptionDetector(bus, _impact_cfg(), order_book=book)

    await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS))
    assert detector._candidates[3350.0].anchor_ask_volume in (0, None)
    book.ask_volume = 80  # the level refills while the candidate is open
    await detector.on_trade(_trade(Side.BUY, 5, _BASE_TS + timedelta(milliseconds=100)))
    await detector.finalize_overdue(_BASE_TS + timedelta(seconds=90))
    await asyncio.sleep(0)

    assert len(absorptions) == 1
    assert absorptions[0].outcome == "HELD"
    assert absorptions[0].refill_ratio is not None


@pytest.mark.asyncio
async def test_cooled_level_keeps_feeding_a_pending_candidate():
    """A cooldown suppresses NEW candidates; it must not starve an open one.

    The mixed-break branch leaves a candidate PENDING on an explicit promise,
    written at the branch itself: "if the flow later turns one-sided the
    candidate can still resolve". A band-wide cooldown lands on the neighbours
    of every emission, so gating accumulation on it withdrew that promise for
    exactly those levels. The candidate stops taking volume and stops retrying
    its anchor, and can then only fizzle.
    """
    bus = EventBus()
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(
        bus, _impact_cfg(cooldown_ms=30_000, hold_band_ticks=3.0), order_book=book
    )

    # Mixed 30/30 at 3350.2: promotes on total volume, share 0.50 < 0.60.
    await detector.on_trade(_trade(Side.BUY, 30, _BASE_TS, price=3350.2))
    await detector.on_trade(_trade(Side.SELL, 30, _BASE_TS, price=3350.2))
    assert 3350.2 in detector._candidates

    # One-sided at 3350.0 breaks favourably and cools 3349.7-3350.3.
    await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS, price=3350.0))
    book.mid = 3351.0
    assert isinstance(
        await detector.on_trade(
            _trade(Side.BUY, 5, _BASE_TS + timedelta(seconds=1), price=3345.0)
        ),
        SweepEvent,
    )
    assert 3350.2 in detector._cooldowns
    assert 3350.2 in detector._candidates, "the mixed neighbour must survive the break"

    # 10 more BUY lots: 40/30 keeps share at 0.571, so it stays pending and the
    # only thing under test is whether the volume landed.
    await detector.on_trade(_trade(Side.BUY, 10, _BASE_TS + timedelta(seconds=2), price=3350.2))

    assert detector._candidates[3350.2].total_volume == 70


@pytest.mark.asyncio
async def test_cooled_candidate_that_turns_one_sided_still_resolves():
    """The end of the same promise: a cooled candidate can still emit.

    Starving accumulation did not merely lose volume, it removed the only route
    by which a mixed-break candidate reaches a verdict. Under the defect this
    candidate can reach nothing but the deadline fizzle.
    """
    bus = EventBus()
    sweeps: list[SweepEvent] = []
    bus.subscribe(SweepEvent, sweeps.append)
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(
        bus, _impact_cfg(cooldown_ms=30_000, hold_band_ticks=3.0), order_book=book
    )

    await detector.on_trade(_trade(Side.BUY, 30, _BASE_TS, price=3350.2))
    await detector.on_trade(_trade(Side.SELL, 30, _BASE_TS, price=3350.2))
    await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS, price=3350.0))
    book.mid = 3351.0
    await detector.on_trade(_trade(Side.BUY, 5, _BASE_TS + timedelta(seconds=1), price=3345.0))
    assert 3350.2 in detector._cooldowns

    # 40 more BUY lots: 70/30 takes share to 0.70, past the 0.60 gate.
    event = await detector.on_trade(
        _trade(Side.BUY, 40, _BASE_TS + timedelta(seconds=2), price=3350.2)
    )
    await asyncio.sleep(0)

    assert isinstance(event, SweepEvent)
    assert event.price_level == pytest.approx(3350.2)
    assert event.one_sided is True
    assert 3350.2 not in detector._candidates


@pytest.mark.asyncio
async def test_ratio_exit_boundary_sits_on_the_break_band():
    """Pins WHERE the RATIO threshold is, not merely that a far case passes.

    Asserted through the real seam on both sides of the boundary, because an
    arm that only straddles it pins which side each case falls on and not the
    boundary itself.
    """
    bus = EventBus()
    cfg = AbsorptionConfig(
        trigger_volume=50,
        confirmation_window_ms=60_000,
        cooldown_ms=0,
        sweep_min_volume=100,
        sweep_ratio_threshold=0.70,
        hold_band_ticks=3.0,
        break_band_ticks=5.0,
        tick_size=0.10,
    )
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 200, _BASE_TS)) is None
    candidate = detector._candidates[3350.0]
    ts = _BASE_TS + timedelta(seconds=1)

    # Exactly ON the break band is not past it.
    assert await detector._check_ratio_exit(candidate, "GCM6", 3350.5, ts) is None
    # One tick past it qualifies.
    event = await detector._check_ratio_exit(candidate, "GCM6", 3350.6, ts)
    assert isinstance(event, SweepEvent)
    assert event.detection_method == "RATIO"
    assert event.displacement_ticks == pytest.approx(6.0)


@pytest.mark.asyncio
async def test_break_band_displacement_is_claimed_by_impact_first():
    """Characterisation: once RATIO needs the break band, IMPACT always wins.

    ``_scan_impact`` runs across every candidate before the RATIO check, and
    RATIO's own ``sweep_ratio_threshold`` of 0.70 implies a dominant share above
    0.85, comfortably past the 0.60 one-sidedness gate. So any input that would
    satisfy RATIO has already satisfied IMPACT, and RATIO is unreachable through
    ``on_trade``. Green before and after the threshold change; it is here to
    keep that consequence visible rather than to pin the change.
    """
    bus = EventBus()
    cfg = AbsorptionConfig(
        trigger_volume=50,
        confirmation_window_ms=60_000,
        cooldown_ms=0,
        sweep_min_volume=100,
        sweep_ratio_threshold=0.70,
        hold_band_ticks=3.0,
        break_band_ticks=5.0,
        tick_size=0.10,
    )
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, cfg, order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 200, _BASE_TS)) is None
    book.mid = 3350.7  # +7 ticks, past the 5-tick break band
    event = await detector.on_trade(_trade(Side.BUY, 50, _BASE_TS + timedelta(seconds=1)))
    await asyncio.sleep(0)

    assert isinstance(event, SweepEvent)
    assert event.detection_method == "IMPACT"


# -- Band resolution: the three templates and the dataclass defaults -----------


def _resolved_bands(monkeypatch, tmp_path) -> dict:
    """Each product's bands through its PROFILE, with its own tick size injected.

    Guards the inert-edit trap, and by the route the runtime takes: the profile
    is what maps a product to a template, so a band that lands in the wrong file
    fails here instead of shipping inert and reading as a refuted hypothesis. ES
    and NQ resolve ``-draft.yaml`` while ``gc-draft.yaml`` does not exist, so
    GC's values have to live in ``gc-default.yaml`` — and reading the filenames
    off the profiles is what proves that rather than assuming it.

    ``tick_size`` is injected from the ProductSpec because it is an instrument
    fact the template is forbidden to carry, and omitting it silently resolves
    ES and NQ on GC's 0.10 (``load_absorption_config``'s own docstring says the
    omission is for tests). Keyed by profile stem, which is not the template
    stem: ``gc.yaml`` names ``gc-default.yaml``.
    """
    from booksmart.config import load_absorption_config
    from booksmart.products.profiles import PROFILES_DIR, load_profile, resolve_path
    from booksmart.products.registry import get_product
    from booksmart.products.templates import load_template

    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("ABSORPTION_BREAK_BAND_TICKS", raising=False)
    monkeypatch.delenv("ABSORPTION_HOLD_BAND_TICKS", raising=False)

    resolved = {}
    for stem in ("es-draft", "gc", "nq-draft"):
        profile = load_profile(PROFILES_DIR / f"{stem}.yaml")
        spec = get_product(profile.instance.product)
        resolved[stem] = load_absorption_config(
            load_template(resolve_path(profile.instance.template)),
            tick_size=spec.tick_size,
        )
    return resolved


def test_each_product_template_resolves_its_own_displacement_bands(
    monkeypatch, tmp_path
) -> None:
    """ES 18 / 2, GC 40 / 6, NQ 95 / 13, resolved through the runtime's loader.

    The bands are per product because they are cut from each product's own tape:
    break is p90 of the anchor excursion and hold is p25 of the final
    displacement, so one constant cannot serve all three (D392). Nothing pinned
    these three pairs before, which left the whole of D392's product visible only
    in a YAML file no test read; a band edited to the wrong value, or dropped
    into the wrong template, shipped silently.

    ES moved 13 to 18 under D425, and this arm is what caught the move being
    described as unpinned. D392 derived all three breaks from a one-minute-bar
    proxy scaled by sqrt(45/60); measured directly against 10 days of tape, that
    proxy is within 4% on GC and 2% on NQ and 28% LOW on ES, which had ES
    breaking at its own p81 rather than at the p90 the rule specifies. GC and NQ
    are deliberately not moved: their proxies were close enough that a retune
    would be noise, and GC's pair is additionally pinned to the dataclass
    default by the test below.

    ``hold_band_ticks`` also sets the width of the emission cooldown band (D393,
    ``_apply_cooldown``), so these literals decide how many neighbouring levels
    one emission suppresses: 27 on NQ, 13 on GC, 5 on ES.
    """
    resolved = _resolved_bands(monkeypatch, tmp_path)

    assert {
        n: (c.break_band_ticks, c.hold_band_ticks) for n, c in resolved.items()
    } == {"es-draft": (18, 2), "gc": (40, 6), "nq-draft": (95, 13)}


def test_each_product_resolves_its_own_tick_size_into_a_price_width(
    monkeypatch, tmp_path
) -> None:
    """The bands in TICKS are not comparable across products; the widths are.

    ES and NQ tick at 0.25 and GC at 0.10, so the same tick count is a
    different distance in each pit. Pinning the widths is what makes the
    ProductSpec tick injection load-bearing: drop the ``tick_size=`` argument
    and ES/NQ silently resolve on GC's 0.10, which every band assertion above
    still passes because it never multiplies.

    The widths are also the only form a trader reads. NQ tolerating 23.75 index
    points of excursion before it calls a break, against ES's 4.5, is the
    single most surprising number D392 produced, and it survives here in the
    unit it was surprising in. ES read 3.25 until D425 measured its break band
    directly and moved it 13 to 18 ticks.
    """
    resolved = _resolved_bands(monkeypatch, tmp_path)

    assert {n: c.tick_size for n, c in resolved.items()} == {
        "es-draft": 0.25, "gc": 0.10, "nq-draft": 0.25,
    }
    widths = {
        n: (
            round(c.break_band_ticks * c.tick_size, 4),
            round(c.hold_band_ticks * c.tick_size, 4),
        )
        for n, c in resolved.items()
    }
    assert widths == {
        "es-draft": (4.5, 0.5), "gc": (4.0, 0.6), "nq-draft": (23.75, 3.25),
    }


def test_the_dataclass_bands_are_still_gcs_own_values(monkeypatch, tmp_path) -> None:
    """Both bands move as a pair with ``gc-default.yaml``, which is the rule.

    ``tests/fixtures/golden_config_gc.json`` renders this config twice, once off
    the clean dataclass and once off the resolved GC template, and one fixture
    key cannot hold two answers. So a GC template value that moves takes the
    dataclass default with it; authorized moves 3 and 6 in
    ``tests/test_config_golden_snapshot.py`` both state that rule, and the
    volume-profile pair is pinned the same way. D392 moved GC to 40 / 6 and left
    the dataclass at 5.0 / 3.0, which is what the fixture exclusion in
    ``conftest.assert_absorption_matches_wp0`` was papering over.
    """
    from booksmart.config import load_absorption_config

    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("ABSORPTION_BREAK_BAND_TICKS", raising=False)
    monkeypatch.delenv("ABSORPTION_HOLD_BAND_TICKS", raising=False)

    defaults = load_absorption_config()
    gc = _resolved_bands(monkeypatch, tmp_path)["gc"]

    assert (defaults.break_band_ticks, defaults.hold_band_ticks) == (40, 6)
    assert defaults.break_band_ticks == gc.break_band_ticks
    assert defaults.hold_band_ticks == gc.hold_band_ticks


@pytest.mark.asyncio
async def test_safety_net_resolution_records_its_volume_once():
    """A candidate resolving through _finalize's safety net lands in history ONCE.

    O9. ``_finalize`` appends the total before the safety net runs, and the
    emit paths append again, so exactly the candidates that resolved slowly
    were double-weighted in the deque that feeds the adaptive trigger floor.
    The two controls below take the other two routes to the same outcome and
    each record one entry, which is what makes the doubling a defect rather
    than the convention.
    """
    bus = EventBus()
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, _impact_cfg(confirmation_window_ms=1000), order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    book.mid = 3350.6  # +6 ticks, beyond break, reached with NO further trades
    await detector.finalize_overdue(_BASE_TS + timedelta(seconds=2))
    await asyncio.sleep(0)

    assert list(detector._volume_history) == [60.0]


@pytest.mark.asyncio
async def test_safety_net_rejection_records_its_volume_once():
    """The adverse half of O9: the REJECTED safety-net branch also appends once."""
    bus = EventBus()
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(bus, _impact_cfg(confirmation_window_ms=1000), order_book=book)

    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    book.mid = 3349.4  # -6 ticks: one-sided BUY flow pushed BACK past the break band
    await detector.finalize_overdue(_BASE_TS + timedelta(seconds=2))
    await asyncio.sleep(0)

    assert list(detector._volume_history) == [60.0]


@pytest.mark.asyncio
async def test_the_other_two_resolutions_already_record_once():
    """O9's control. _scan_impact IMPACT and HELD must stay at one entry each."""
    bus = EventBus()
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    impact = AbsorptionDetector(bus, _impact_cfg(), order_book=book)
    assert await impact.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    book.mid = 3351.0
    await impact.on_trade(_trade(Side.BUY, 5, _BASE_TS + timedelta(seconds=1), price=3345.0))
    await asyncio.sleep(0)
    assert list(impact._volume_history) == [60.0]

    held_book = _StubOrderBook(mid=3350.0, level_volume=100)
    held = AbsorptionDetector(
        EventBus(), _impact_cfg(confirmation_window_ms=1000), order_book=held_book
    )
    assert await held.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    await held.finalize_overdue(_BASE_TS + timedelta(seconds=2))
    await asyncio.sleep(0)
    assert list(held._volume_history) == [60.0]


@pytest.mark.asyncio
async def test_a_peak_excursion_fizzle_is_not_counted_as_a_refill_failure():
    """O10. The only failing HELD conjunct here is the peak, so say so.

    ``held`` has four conjuncts and ``_record_fizzle`` distinguishes three
    outcomes, which let a candidate that came back in band with a healthy
    refill be counted under ``refill-fail`` because its transient excursion
    had passed the break band. The 2e mini-diagnosis reads these buckets, and
    a bucket that means two things cannot answer it.

    The candidate opens MIXED so the excursion cannot emit, then takes
    one-sided volume and returns to the anchor, so at finalize it is
    one-sided, in band, and refilled — peak is the single failure.
    """
    bus = EventBus()
    sweeps: list[SweepEvent] = []
    absorptions: list[AbsorptionEvent] = []
    bus.subscribe(SweepEvent, sweeps.append)
    bus.subscribe(AbsorptionEvent, absorptions.append)
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(
        bus, _impact_cfg(confirmation_window_ms=10_000), order_book=book
    )

    await detector.on_trade(_trade(Side.BUY, 30, _BASE_TS))
    await detector.on_trade(_trade(Side.SELL, 30, _BASE_TS + timedelta(milliseconds=100)))
    candidate = detector._candidates[3350.0]

    book.mid = 3350.6  # +6 ticks, past break 5, but the flow is 50/50 so nothing emits
    await detector.on_trade(
        _trade(Side.BUY, 1, _BASE_TS + timedelta(seconds=1), price=3345.0)
    )
    assert candidate.peak_displacement_ticks == pytest.approx(6.0)
    assert 3350.0 in detector._candidates

    book.mid = 3350.0  # back on the anchor, and now the flow turns one-sided
    await detector.on_trade(_trade(Side.BUY, 200, _BASE_TS + timedelta(seconds=2)))
    await detector.finalize_overdue(_BASE_TS + timedelta(seconds=20))
    await asyncio.sleep(0)

    assert sweeps == []
    assert absorptions == []
    assert detector._fizzle_counts["peak-excursion"] == 1
    assert detector._fizzle_counts["refill-fail"] == 0


@pytest.mark.asyncio
async def test_a_fractional_hold_band_cools_the_rounded_width():
    """O12. int() narrows a band the P0.2 derivation produces by rounding.

    ``hold_band_ticks`` is typed float, ``AbsorptionSettings`` makes it
    env-overridable, and the derivation is a rounded percentile — so the one
    way a fractional value arrives is the way it is meant to. int(2.9) cools
    5 levels; round(2.9) cools the 7 the width asks for.
    """
    bus = EventBus()
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(
        bus, _impact_cfg(hold_band_ticks=2.9, cooldown_ms=30_000), order_book=book
    )

    assert await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS)) is None
    book.mid = 3351.0
    await detector.on_trade(_trade(Side.BUY, 5, _BASE_TS + timedelta(seconds=1), price=3345.0))
    await asyncio.sleep(0)

    assert 3350.3 in detector._cooldowns  # +3 ticks: round(2.9) reaches it, int(2.9) does not
    assert 3349.7 in detector._cooldowns
    assert 3350.4 not in detector._cooldowns


@pytest.mark.asyncio
async def test_a_mixed_break_can_still_resurrect_into_a_sweep():
    """O13. The load-bearing half of "emit nothing on a mixed break" has a test.

    ``_scan_impact`` lets a balanced candidate past the break band stay PENDING
    on an explicit promise in the comment there: "if the flow later turns
    one-sided the candidate can still resolve". Nothing exercised the
    resolution, so the whole justification for emitting nothing rested on an
    untested path — and O1 showed a cooldown could silently disable it.

    Note what the emitted statistic describes. ``volume_delta_ratio`` is
    life-cumulative, so the 0.7692 below is neither the churn that opened the
    candidate (0.0) nor the flow that broke it (1.0); it is the whole life. That
    is the shipped semantics (O14) and this test pins it as such.
    """
    bus = EventBus()
    sweeps: list[SweepEvent] = []
    bus.subscribe(SweepEvent, sweeps.append)
    book = _StubOrderBook(mid=3350.0, level_volume=100)
    detector = AbsorptionDetector(
        bus, _impact_cfg(confirmation_window_ms=10_000), order_book=book
    )

    await detector.on_trade(_trade(Side.BUY, 30, _BASE_TS))
    await detector.on_trade(_trade(Side.SELL, 30, _BASE_TS + timedelta(milliseconds=100)))

    book.mid = 3350.6  # past break 5, but 50/50 flow emits nothing and stays pending
    await detector.on_trade(
        _trade(Side.BUY, 1, _BASE_TS + timedelta(seconds=1), price=3345.0)
    )
    await asyncio.sleep(0)
    assert sweeps == []
    assert 3350.0 in detector._candidates

    # The flow turns one-sided while still broken: the candidate resurrects.
    await detector.on_trade(_trade(Side.BUY, 200, _BASE_TS + timedelta(seconds=2)))
    await asyncio.sleep(0)

    assert len(sweeps) == 1
    assert sweeps[0].detection_method == "IMPACT"
    assert sweeps[0].volume == 260
    assert sweeps[0].volume_delta_ratio == pytest.approx(0.7692, abs=1e-4)
    assert 3350.0 not in detector._candidates


@pytest.mark.asyncio
async def test_a_recaptured_anchor_stays_the_refill_denominator():
    """O13. Pin WHICH depth the ratio divides by, not merely that it is not None.

    The recapture test above ends at the same depth it recaptured (80 -> 80), so
    its ratio is 1.0 under any anchor semantics and it cannot tell a correct
    denominator from one that drifted to the finalise-time depth. Here the level
    recaptures at 80 and ends at 40, so the two readings separate: 0.5 divides by
    the recaptured anchor, 1.0 would mean the anchor had followed the level down.
    """
    bus = EventBus()
    absorptions: list[AbsorptionEvent] = []
    bus.subscribe(AbsorptionEvent, absorptions.append)
    book = _StubOrderBook(mid=3350.0, level_volume=100, ask_volume=0)
    detector = AbsorptionDetector(bus, _impact_cfg(), order_book=book)

    await detector.on_trade(_trade(Side.BUY, 60, _BASE_TS))
    book.ask_volume = 80  # recaptured here: this is the denominator
    await detector.on_trade(_trade(Side.BUY, 5, _BASE_TS + timedelta(milliseconds=100)))
    book.ask_volume = 40  # and the level is half gone by the deadline
    await detector.finalize_overdue(_BASE_TS + timedelta(seconds=90))
    await asyncio.sleep(0)

    assert len(absorptions) == 1
    assert absorptions[0].outcome == "HELD"
    assert absorptions[0].refill_ratio == pytest.approx(0.5)


@pytest.mark.asyncio
async def test_every_sweep_this_detector_publishes_is_one_sided():
    """O11. The field survives the parameter's deletion, on both live routes.

    ``_emit_sweep`` used to take ``one_sided`` and all three call sites passed
    the literal True, which made the parameter a way to get it wrong later
    rather than a way to vary it. It is set in the constructor now, and
    ``_eval_sweep`` refuses any row where it is not true, so the field is what
    needs pinning. RATIO is not covered because D398 left it unreachable
    through ``on_trade``; when DE-29 decides its fate this test is where a
    third route would be added.
    """
    bus = EventBus()
    sweeps: list[SweepEvent] = []
    bus.subscribe(SweepEvent, sweeps.append)
    book = _StubOrderBook(mid=3350.0, level_volume=100)

    scan = AbsorptionDetector(bus, _impact_cfg(), order_book=book)
    await scan.on_trade(_trade(Side.BUY, 60, _BASE_TS))
    book.mid = 3351.0
    await scan.on_trade(_trade(Side.BUY, 5, _BASE_TS + timedelta(seconds=1), price=3345.0))
    await asyncio.sleep(0)

    net_book = _StubOrderBook(mid=3350.0, level_volume=100)
    net = AbsorptionDetector(
        bus, _impact_cfg(confirmation_window_ms=1000), order_book=net_book
    )
    await net.on_trade(_trade(Side.BUY, 60, _BASE_TS))
    net_book.mid = 3350.6
    await net.finalize_overdue(_BASE_TS + timedelta(seconds=2))
    await asyncio.sleep(0)

    assert [s.detection_method for s in sweeps] == ["IMPACT", "IMPACT"]
    assert all(s.one_sided is True for s in sweeps)
