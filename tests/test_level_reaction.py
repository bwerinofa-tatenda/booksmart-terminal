"""Synthetic-sequence tests for the level-reaction monitor (Phase C, Builder 1).

Each test drives :class:`LevelReactionMonitor` with a real :class:`EventBus`
(published events captured via a list-appender subscriber) and a fake order book
exposing ``get_bbo()`` / ``get_resting_levels()`` with scripted values per tick.
``now_mono`` is passed explicitly so the >= 1.0s book throttle and the
acceptance / decay clocks step deterministically — no sleeps for time.

Tests are async (pytest-asyncio auto mode) so the ``publish_sync`` fire-and-
forget tasks run; ``_drain`` awaits a zero-sleep after each driving action.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from booksmart.core.event_bus import EventBus
from booksmart.core.types import (
    AbsorptionAtLevelEvent,
    LevelReactionEvent,
    LiquidityMarkerEvent,
    Side,
    SweepEvent,
    TradeEvent,
)
from booksmart.indicators.liquidity.config import HeatmapConfig
from booksmart.indicators.liquidity.level_reaction import (
    APPROACH,
    BREAK_TEST,
    NAKED_BREAK,
    NAKED_HOLD,
    REVERSAL_WATCH,
    S1_CONFIRMED,
    S2_CONFIRMED,
    S3_CONFIRMED,
    S4_BALANCE,
    S5_WATCH,
    S6_PHANTOM,
    TEST,
    TRACKING,
    LevelReactionMonitor,
    WakeGate,
)

TICK = 0.10
ZONE_W = 5  # half-bin = $0.25
LEVEL = 4450.0
INSTR = "GCM6"


# ── fakes / helpers ──────────────────────────────────────────────────────────


class _BBO:
    def __init__(self, bid: float, ask: float) -> None:
        self.bid = bid
        self.ask = ask
        self.bid_size = 1
        self.ask_size = 1
        self.timestamp = datetime.now(timezone.utc)


class FakeBook:
    """Order book stub: swap ``mid`` and ``size`` between ticks."""

    def __init__(self) -> None:
        self.mid = LEVEL
        self.size = 0
        self.side = "BUY"  # side of the tracked resting level
        self.spread = 0.10

    def get_bbo(self) -> _BBO:
        half = self.spread / 2.0
        return _BBO(self.mid - half, self.mid + half)

    def get_resting_levels(self):
        if self.size <= 0:
            return []
        return [(LEVEL, self.side, self.size, 5.0)]


def _config(**overrides) -> HeatmapConfig:
    cfg = HeatmapConfig()
    cfg.tick_size = TICK
    cfg.cluster_ticks = ZONE_W
    cfg.approach_ticks = 15
    cfg.acceptance_window_s = 5.0  # short clock for tests
    cfg.acceptance_min_volume = 150
    cfg.test_decay_max_tests = 3
    cfg.test_decay_lookback_min = 45
    cfg.phantom_pull_min_count = 3
    cfg.level_reaction_wake_debounce_s = 30.0
    for k, v in overrides.items():
        setattr(cfg, k, v)
    return cfg


def _support_row(tier: str = "A", **overrides) -> dict:
    row = {
        "price_zone": LEVEL,
        "zone_width_ticks": ZONE_W,
        "above_price": False,
        "role": "support",
        "tier": tier,
        "tier_strong": False,
        "confluence": False,
        "block_age_s": 300.0,
        "placement_price": LEVEL + 0.20,
        "qualifies_t1": True,
        "distance_ticks": 40,
        "block_flag": True,
        "largest_resting_level": 200,
    }
    row.update(overrides)
    return row


def _resistance_row(tier: str = "A", **overrides) -> dict:
    row = _support_row(tier=tier)
    row.update(
        {
            "above_price": True,
            "role": "resistance",
            "placement_price": LEVEL - 0.20,
        }
    )
    row.update(overrides)
    return row


def _trade(price: float, volume: int, side: Side) -> TradeEvent:
    return TradeEvent(
        instrument=INSTR,
        exchange_timestamp=datetime.now(timezone.utc),
        price=price,
        volume=volume,
        side=side,
    )


def _marker(price: float, event_type: str, side: str, deletes: int = 0, adds: int = 0):
    return LiquidityMarkerEvent(
        instrument=INSTR,
        timestamp=datetime.now(timezone.utc),
        price_level=price,
        event_type=event_type,
        side=side,
        volume_delta=0,
        volume_before=0,
        volume_after=0,
        at_key_level=True,
        dominant=event_type,
        mbo_add_count=adds,
        mbo_delete_count=deletes,
    )


class _Driver:
    """Bundles a monitor + book + captured events with a mono clock."""

    def __init__(self, monitor: LevelReactionMonitor, book: FakeBook, events: list) -> None:
        self.m = monitor
        self.book = book
        self.events = events
        self.t = 100.0

    async def book_tick(self, mid: float | None = None, size: int | None = None, dt: float = 1.0):
        if mid is not None:
            self.book.mid = mid
        if size is not None:
            self.book.size = size
        self.t += dt
        self.m.on_book(self.book, now_mono=self.t)
        await _drain()

    async def trade(self, volume: int, side: Side, price: float = LEVEL):
        self.m.on_trade(_trade(price, volume, side))
        await _drain()

    async def marker(self, event_type: str, side: str, price: float = LEVEL, deletes=0, adds=0):
        self.m.on_marker(_marker(price, event_type, side, deletes, adds))
        await _drain()

    def states(self) -> list[str]:
        return [e.state for e in self.events]

    def scenarios(self) -> list[str]:
        return [e.scenario for e in self.events if e.scenario]


async def _drain() -> None:
    # Let publish_sync's create_task fire-and-forget handlers run.
    await asyncio.sleep(0)
    await asyncio.sleep(0)


def _make(tier: str = "A", row=None, **cfg_overrides):
    bus = EventBus()
    events: list[LevelReactionEvent] = []
    bus.subscribe(LevelReactionEvent, lambda e: events.append(e))
    m = LevelReactionMonitor(bus, _config(**cfg_overrides), instrument=INSTR)
    book = FakeBook()
    m.update_tracked_levels([row if row is not None else _support_row(tier=tier)])
    return _Driver(m, book, events)


# ── tracking / approach / test ───────────────────────────────────────────────


async def test_tracking_to_approach_to_test() -> None:
    d = _make()
    assert d.m.get_state()["tracked"][0]["state"] == TRACKING

    # Mid well away: stays TRACKING.
    await d.book_tick(mid=LEVEL + 5.0, size=200)
    assert d.m.get_state()["tracked"][0]["state"] == TRACKING

    # Mid within approach (15t = $1.5): APPROACH.
    await d.book_tick(mid=LEVEL + 1.0, size=200)
    assert d.m.get_state()["tracked"][0]["state"] == APPROACH
    assert APPROACH in d.states()

    # First sell print in bin: TEST.
    await d.trade(50, Side.SELL)
    assert d.m.get_state()["tracked"][0]["state"] == TEST
    assert d.m.get_state()["tracked"][0]["test_count"] == 1


async def test_approach_leaves_back_to_tracking() -> None:
    d = _make()
    await d.book_tick(mid=LEVEL + 1.0, size=200)
    assert d.m.get_state()["tracked"][0]["state"] == APPROACH
    # Leave beyond hysteresis (2x approach = 30t = $3.0).
    await d.book_tick(mid=LEVEL + 4.0, size=200)
    assert d.m.get_state()["tracked"][0]["state"] == TRACKING


# ── S1: defended reversal ────────────────────────────────────────────────────


async def _approach_and_test(d: _Driver) -> None:
    await d.book_tick(mid=LEVEL + 1.0, size=200)
    await d.trade(50, Side.SELL)  # APPROACH -> TEST


async def test_s1_reversal_confirmed() -> None:
    d = _make()
    await _approach_and_test(d)
    assert d.m.get_state()["tracked"][0]["state"] == TEST

    # Dent under selling (prints land, size dips), price stays in bin.
    await d.trade(100, Side.SELL)
    await d.book_tick(mid=LEVEL + 0.10, size=120)  # dent, not beyond, not refill
    assert d.m.get_state()["tracked"][0]["state"] == TEST

    # Refill: more prints + size recovers above last reading -> REVERSAL_WATCH.
    await d.trade(30, Side.SELL)
    await d.book_tick(mid=LEVEL + 0.10, size=190)
    assert d.m.get_state()["tracked"][0]["state"] == REVERSAL_WATCH

    # Buyers reclaim: flow flips positive, mid departs upward >= 10 ticks.
    await d.trade(300, Side.BUY)
    await d.book_tick(mid=LEVEL + 2.0, size=190)

    assert S1_CONFIRMED in d.scenarios()
    ev = [e for e in d.events if e.scenario == S1_CONFIRMED][0]
    assert ev.role == "support"
    assert ev.tier == "A"
    assert ev.confidence > 0.0
    assert "signed_flow" in ev.evidence
    # Returns to TRACKING with test_count preserved.
    st = d.m.get_state()["tracked"][0]
    assert st["state"] == TRACKING
    assert st["test_count"] >= 1
    assert d.m.get_state()["last_confirmation"]["scenario"] == S1_CONFIRMED


async def test_non_value_confirmation_omits_flow_regime_and_evidence() -> None:
    # P4 dark-default contract (Decision 6/8): only VALUE_REJECT_CONFIRMED carries
    # flow_regime + evidence in last_confirmation. Every other terminal (here an
    # S1 reversal) must stay byte-identical to pre-P4 even when SVI has published a
    # non-empty regime — otherwise prompt_builder appends a ", regime:" suffix to
    # S1-S6 / absorption confirmations with the P4 flag OFF. The golden ctx only
    # exercises a value reject, so this locks the S1 path at the source.
    d = _make()
    d.m.on_svi(SimpleNamespace(flow_regime="NEUTRAL"))
    await _approach_and_test(d)
    await d.trade(100, Side.SELL)
    await d.book_tick(mid=LEVEL + 0.10, size=120)
    await d.trade(30, Side.SELL)
    await d.book_tick(mid=LEVEL + 0.10, size=190)
    await d.trade(300, Side.BUY)
    await d.book_tick(mid=LEVEL + 2.0, size=190)

    assert S1_CONFIRMED in d.scenarios()
    lc = d.m.get_state()["last_confirmation"]
    assert lc["scenario"] == S1_CONFIRMED
    assert "flow_regime" not in lc
    assert "evidence" not in lc


async def test_s1_reversal_uses_watch_scoped_opposing_flow() -> None:
    d = _make()
    await _approach_and_test(d)

    # Heavy selling tests support first, so lifetime net flow remains negative.
    await d.trade(200, Side.SELL)
    await d.book_tick(mid=LEVEL + 0.10, size=80)
    await d.trade(30, Side.SELL)
    await d.book_tick(mid=LEVEL + 0.10, size=190)
    assert d.m.get_state()["tracked"][0]["state"] == REVERSAL_WATCH

    # A smaller buy burst since REVERSAL_WATCH began is enough for S1 even
    # though the lifetime interaction flow has not crossed above zero.
    await d.trade(25, Side.BUY)
    await d.book_tick(mid=LEVEL + 2.0, size=190)

    assert S1_CONFIRMED in d.scenarios()
    ev = [e for e in d.events if e.scenario == S1_CONFIRMED][0]
    assert ev.evidence["signed_flow"] < 0


# ── S2a: paid break (eaten + acceptance volume) ──────────────────────────────


async def test_s2a_paid_break_confirmed() -> None:
    d = _make()
    await _approach_and_test(d)

    # Sweep at the level, prints consume displayed size, price pushes beyond.
    d.m.on_sweep(
        SweepEvent(
            instrument=INSTR,
            timestamp=datetime.now(timezone.utc),
            price_level=LEVEL,
            volume=180,
            side=Side.SELL,
            time_window_ms=1000,
            aggressor_trades=5,
            first_trade_time=datetime.now(timezone.utc),
            last_trade_time=datetime.now(timezone.utc),
            detection_method="IMPACT",
        )
    )
    await d.trade(180, Side.SELL)  # prints ~ displayed
    await d.book_tick(mid=LEVEL - 1.0, size=20)  # eaten + beyond -> BREAK_TEST
    assert d.m.get_state()["tracked"][0]["state"] == BREAK_TEST

    # Acceptance: heavy volume trades beyond the level, clock elapses.
    await d.trade(200, Side.SELL, price=LEVEL - 1.5)  # beyond -> acceptance volume
    await d.book_tick(mid=LEVEL - 1.5, size=20, dt=6.0)  # clock (5s) elapses

    assert S2_CONFIRMED in d.scenarios()
    ev = [e for e in d.events if e.scenario == S2_CONFIRMED][0]
    assert ev.confidence == pytest.approx(0.9)  # eaten path
    assert ev.evidence["path"] == "eaten"


# ── S2b: vacuum break (pulled, no prints, stays gone) ────────────────────────


async def test_s2b_vacuum_break_confirmed() -> None:
    d = _make()
    await _approach_and_test(d)

    # Pull: size collapses with ~no prints, price falls through.
    await d.book_tick(mid=LEVEL - 1.0, size=10)  # 200->10 collapse, beyond -> BREAK_TEST
    assert d.m.get_state()["tracked"][0]["state"] == BREAK_TEST

    # Acceptance volume beyond, clock elapses; pulled-path confidence 0.75.
    await d.trade(200, Side.SELL, price=LEVEL - 1.5)
    await d.book_tick(mid=LEVEL - 1.5, size=0, dt=6.0)

    assert S2_CONFIRMED in d.scenarios()
    ev = [e for e in d.events if e.scenario == S2_CONFIRMED][0]
    assert ev.confidence == pytest.approx(0.75)  # pulled path
    assert ev.evidence["path"] == "pulled"


async def test_fast_break_starts_test_from_tracking_trade_then_confirms_s2() -> None:
    d = _make()
    assert d.m.get_state()["tracked"][0]["state"] == TRACKING

    # Stop-run prints in the bin before the 1 Hz book loop sees an approach.
    await d.trade(180, Side.SELL)
    assert d.m.get_state()["tracked"][0]["state"] == TEST

    await d.book_tick(mid=LEVEL - 1.0, size=20)
    assert d.m.get_state()["tracked"][0]["state"] == BREAK_TEST

    await d.trade(200, Side.SELL, price=LEVEL - 1.5)
    await d.book_tick(mid=LEVEL - 1.5, size=20, dt=6.0)

    assert S2_CONFIRMED in d.scenarios()
    ev = [e for e in d.events if e.scenario == S2_CONFIRMED][0]
    assert ev.evidence["path"] == "eaten"


async def test_acceptance_volume_only_counts_near_beyond_trades() -> None:
    d = _make()
    await _approach_and_test(d)
    await d.book_tick(mid=LEVEL - 0.60, size=10)
    assert d.m.get_state()["tracked"][0]["state"] == BREAK_TEST

    await d.trade(200, Side.SELL, price=LEVEL - 5.0)  # 50 ticks beyond center
    lvl = next(iter(d.m._tracked.values()))
    assert lvl.acceptance_volume_beyond == 0

    await d.trade(200, Side.SELL, price=LEVEL - 1.0)  # 10 ticks beyond center
    assert lvl.acceptance_volume_beyond == 200


# ── S3: trap (pull/poke, restack inside, reclaim, no acceptance) ─────────────


async def test_s3_trap_confirmed() -> None:
    d = _make()
    await _approach_and_test(d)

    # Poke through (pull, beyond) -> BREAK_TEST.
    await d.book_tick(mid=LEVEL - 0.60, size=10)
    assert d.m.get_state()["tracked"][0]["state"] == BREAK_TEST

    # Re-stack inside the broken level (STACKING marker at the level).
    await d.marker("STACKING", "BUY", price=LEVEL)
    # Reclaim prints back through (buyers), low acceptance volume beyond.
    await d.trade(120, Side.BUY, price=LEVEL)
    await d.book_tick(mid=LEVEL + 0.20, size=150)  # reclaimed (not beyond)

    assert S3_CONFIRMED in d.scenarios()
    ev = [e for e in d.events if e.scenario == S3_CONFIRMED][0]
    assert ev.evidence["restack_inside"] >= 1
    assert ev.evidence["reclaim_prints"] >= 1
    assert ev.evidence["acceptance_volume"] < d.m.config.acceptance_min_volume


# ── S2b-vs-S3 disambiguation (same start) ────────────────────────────────────


async def test_s2b_vs_s3_same_start_diverge() -> None:
    # Same opening: poke-through pull. S2b path = stays gone + acceptance.
    d_break = _make()
    await _approach_and_test(d_break)
    await d_break.book_tick(mid=LEVEL - 0.60, size=10)  # BREAK_TEST
    await d_break.trade(200, Side.SELL, price=LEVEL - 1.0)  # acceptance volume
    await d_break.book_tick(mid=LEVEL - 1.0, size=0, dt=6.0)
    assert S2_CONFIRMED in d_break.scenarios()
    assert S3_CONFIRMED not in d_break.scenarios()

    # S3 path = restack inside + reclaim + no acceptance.
    d_trap = _make()
    await _approach_and_test(d_trap)
    await d_trap.book_tick(mid=LEVEL - 0.60, size=10)  # BREAK_TEST
    await d_trap.marker("STACKING", "BUY", price=LEVEL)
    await d_trap.trade(120, Side.BUY, price=LEVEL)
    await d_trap.book_tick(mid=LEVEL + 0.20, size=150)
    assert S3_CONFIRMED in d_trap.scenarios()
    assert S2_CONFIRMED not in d_trap.scenarios()


# ── S4: balance (two-sided stacking + balanced flow + hugging) ───────────────


async def test_s4_balance_confirmed() -> None:
    d = _make()
    await _approach_and_test(d)

    # Reach REVERSAL_WATCH via held signature.
    await d.trade(100, Side.SELL)
    await d.book_tick(mid=LEVEL + 0.10, size=120)
    await d.trade(30, Side.SELL)
    await d.book_tick(mid=LEVEL + 0.10, size=190)
    assert d.m.get_state()["tracked"][0]["state"] == REVERSAL_WATCH

    # Two-sided stacking marker (opposite side stacks at the level) + balance.
    await d.marker("STACKING", "SELL", price=LEVEL)  # opposite of support's BUY side
    # Balance the flow with buys so |signed| small relative to prints.
    await d.trade(130, Side.BUY)
    # Hug the level past the acceptance window.
    await d.book_tick(mid=LEVEL + 0.10, size=190, dt=6.0)

    assert S4_BALANCE in d.scenarios()
    ev = [e for e in d.events if e.scenario == S4_BALANCE][0]
    assert ev.evidence["both_sides_stacking"] >= 1


# ── S5: grind (3 rapid tests with decaying refill) ───────────────────────────


async def test_s5_watch_on_decaying_refill() -> None:
    d = _make()
    await _approach_and_test(d)

    # Build a strictly decaying refill_history across tests, then trip S5.
    # refill values must be strictly decreasing over the last 3.
    for refill in (190, 160, 130):
        await d.trade(60, Side.SELL)  # dent prints
        await d.book_tick(mid=LEVEL + 0.10, size=80)  # dip (not refill, prev>size)
        await d.trade(20, Side.SELL)  # more prints
        await d.book_tick(mid=LEVEL + 0.10, size=refill)  # refill recorded

    # Now in REVERSAL_WATCH with decaying refills -> S5 on next eval.
    await d.book_tick(mid=LEVEL + 0.10, size=130)

    assert S5_WATCH in d.scenarios()
    ev = [e for e in d.events if e.scenario == S5_WATCH][0]
    assert ev.evidence["refill_history"][-3:] == [190, 160, 130]


async def test_s5_watch_on_too_many_tests() -> None:
    d = _make(test_decay_max_tests=3)
    await _approach_and_test(d)  # test #1

    # Reach REVERSAL_WATCH.
    await d.trade(100, Side.SELL)
    await d.book_tick(mid=LEVEL + 0.10, size=120)
    await d.trade(30, Side.SELL)
    await d.book_tick(mid=LEVEL + 0.10, size=190)
    assert d.m.get_state()["tracked"][0]["state"] == REVERSAL_WATCH

    # Manufacture extra recent tests so the rapid-test floor (3) trips.
    lvl = next(iter(d.m._tracked.values()))
    lvl.test_times_mono.append(d.t)
    lvl.test_times_mono.append(d.t)
    await d.book_tick(mid=LEVEL + 0.10, size=190)

    assert S5_WATCH in d.scenarios()


# ── S6: phantom (repeated pull-on-approach, never traded) ────────────────────


async def test_s6_phantom_after_repeated_pulls() -> None:
    d = _make()
    # Each approach: a pull (size collapse, no prints), then leave, then return.
    for _ in range(3):
        await d.book_tick(mid=LEVEL + 1.0, size=200)  # APPROACH (resets last_size=200)
        await d.book_tick(mid=LEVEL + 1.0, size=10)  # pull on approach (no prints)
        await d.book_tick(mid=LEVEL + 4.0, size=10)  # leave -> TRACKING (if not phantom yet)

    assert S6_PHANTOM in d.scenarios()
    assert LEVEL in d.m.phantom_prices()
    assert LEVEL in d.m.get_state()["phantom_prices"]


async def test_single_approach_collapse_counts_one_phantom_pull() -> None:
    d = _make()
    await d.book_tick(mid=LEVEL + 1.0, size=200)
    await d.book_tick(mid=LEVEL + 1.0, size=30)
    await d.book_tick(mid=LEVEL + 1.0, size=0)

    lvl = next(iter(d.m._tracked.values()))
    assert lvl.pull_on_approach_count == 1
    assert S6_PHANTOM not in d.scenarios()


async def test_s6_resets_counter_before_next_approach() -> None:
    d = _make()
    for _ in range(3):
        await d.book_tick(mid=LEVEL + 1.0, size=200)
        await d.book_tick(mid=LEVEL + 1.0, size=10)
        await d.book_tick(mid=LEVEL + 4.0, size=10)
    assert d.scenarios().count(S6_PHANTOM) == 1

    await d.book_tick(mid=LEVEL + 1.0, size=200)
    await d.book_tick(mid=LEVEL + 1.0, size=10)

    lvl = next(iter(d.m._tracked.values()))
    assert lvl.pull_on_approach_count == 1
    assert d.scenarios().count(S6_PHANTOM) == 1


# ── vanished-mid-TEST level not dropped ──────────────────────────────────────


async def test_vanished_mid_test_not_dropped() -> None:
    d = _make()
    await _approach_and_test(d)
    assert d.m.get_state()["tracked"][0]["state"] == TEST

    # Ranked set no longer carries this price — but it is mid-interaction.
    d.m.update_tracked_levels([])
    tracked = d.m.get_state()["tracked"]
    assert len(tracked) == 1
    assert tracked[0]["state"] == TEST


async def test_idle_level_dropped_when_absent() -> None:
    d = _make()
    # Still TRACKING (idle): absence drops it.
    d.m.update_tracked_levels([])
    assert d.m.get_state()["tracked"] == []


# ── abandon exit: TEST / REVERSAL_WATCH return to TRACKING when price leaves ──


async def test_test_abandoned_when_price_leaves_returns_to_tracking() -> None:
    # A poke into the level (-> TEST) then mid walks far away (> leave = 30t)
    # without a clean break or refill-hold must drop back to TRACKING so the
    # level stays droppable (otherwise it sticks in TEST forever).
    d = _make()
    await _approach_and_test(d)
    assert d.m.get_state()["tracked"][0]["state"] == TEST

    # Mid walks to LEVEL + 4.0 ($4 = 40t > leave 30t), size intact, no break.
    await d.book_tick(mid=LEVEL + 4.0, size=200)
    assert d.m.get_state()["tracked"][0]["state"] == TRACKING

    # And it is now droppable when it leaves the ranked set.
    d.m.update_tracked_levels([])
    assert d.m.get_state()["tracked"] == []


async def test_reversal_watch_abandoned_when_price_leaves_returns_to_tracking() -> None:
    # Reach REVERSAL_WATCH via the held signature, then drift far away without a
    # confirmed S1/S4/S5 -> back to TRACKING, droppable.
    d = _make()
    await _approach_and_test(d)
    await d.trade(100, Side.SELL)
    await d.book_tick(mid=LEVEL + 0.10, size=120)
    await d.trade(30, Side.SELL)
    await d.book_tick(mid=LEVEL + 0.10, size=190)
    assert d.m.get_state()["tracked"][0]["state"] == REVERSAL_WATCH

    # Drift far (40t > leave) with NO flow flip (still net-sell) -> no S1; abandon.
    await d.book_tick(mid=LEVEL + 4.0, size=190)
    assert d.m.get_state()["tracked"][0]["state"] == TRACKING
    assert S1_CONFIRMED not in d.scenarios()

    d.m.update_tracked_levels([])
    assert d.m.get_state()["tracked"] == []


async def test_interaction_evidence_resets_on_fresh_approach_after_abandoned_test() -> None:
    d = _make()
    await _approach_and_test(d)
    d.m.on_absorption(
        AbsorptionAtLevelEvent(
            instrument=INSTR,
            timestamp=datetime.now(timezone.utc),
            price_level=LEVEL,
            absorption_volume=100,
            liquidity_volume=200,
            level_role="support",
            outcome="BROKEN",
            side="SELL",
        )
    )
    await d.trade(100, Side.SELL)
    await d.book_tick(mid=LEVEL + 0.10, size=120)
    await d.trade(30, Side.SELL)
    await d.book_tick(mid=LEVEL + 0.10, size=190)
    assert d.m.get_state()["tracked"][0]["state"] == TEST

    await d.book_tick(mid=LEVEL + 4.0, size=190)
    assert d.m.get_state()["tracked"][0]["state"] == TRACKING

    watch_count = d.states().count(REVERSAL_WATCH)
    await d.book_tick(mid=LEVEL + 1.0, size=190)
    row = d.m.get_state()["tracked"][0]
    assert row["state"] == APPROACH
    assert row["evidence"]["prints_at_level"] == 0
    assert row["evidence"]["signed_flow"] == 0
    assert row["evidence"]["refill_seen"] is False

    await d.book_tick(mid=LEVEL + 1.0, size=190)
    assert d.states().count(REVERSAL_WATCH) == watch_count


async def test_s3_not_confirmed_when_restack_outside_grace() -> None:
    # retest_grace_windows gates S3: a re-stack/reclaim arriving after the grace
    # window (here 1 window * 1s = 1s) is too late to count as a trap, so the
    # break resolves via the acceptance clock (S2) instead of S3.
    d = _make(retest_grace_windows=1, comparison_window_seconds=1.0)
    await _approach_and_test(d)
    await d.book_tick(mid=LEVEL - 0.60, size=10)  # BREAK_TEST (break_clock set)
    assert d.m.get_state()["tracked"][0]["state"] == BREAK_TEST

    # Let the grace window lapse before the re-stack/reclaim lands.
    await d.book_tick(mid=LEVEL - 0.60, size=10, dt=3.0)  # elapsed 3s > grace 1s
    await d.marker("STACKING", "BUY", price=LEVEL)
    await d.trade(120, Side.BUY, price=LEVEL)
    await d.book_tick(mid=LEVEL + 0.20, size=150)  # reclaimed, but grace expired

    assert S3_CONFIRMED not in d.scenarios()


# ── terminal returns to TRACKING with test_count preserved ───────────────────


async def test_terminal_returns_to_tracking_preserving_test_count() -> None:
    d = _make()
    await _approach_and_test(d)
    await d.trade(100, Side.SELL)
    await d.book_tick(mid=LEVEL + 0.10, size=120)
    await d.trade(30, Side.SELL)
    await d.book_tick(mid=LEVEL + 0.10, size=190)
    await d.trade(300, Side.BUY)
    await d.book_tick(mid=LEVEL + 2.0, size=190)
    assert S1_CONFIRMED in d.scenarios()

    st = d.m.get_state()["tracked"][0]
    assert st["state"] == TRACKING
    assert st["test_count"] == 1
    # Per-interaction evidence cleared.
    assert st["evidence"]["prints_at_level"] == 0
    assert st["evidence"]["signed_flow"] == 0


async def test_terminal_row_exposes_last_scenario_after_recycle() -> None:
    d = _make()
    await _approach_and_test(d)
    await d.trade(100, Side.SELL)
    await d.book_tick(mid=LEVEL + 0.10, size=120)
    await d.trade(30, Side.SELL)
    await d.book_tick(mid=LEVEL + 0.10, size=190)
    await d.trade(300, Side.BUY)
    await d.book_tick(mid=LEVEL + 2.0, size=190)

    row = d.m.get_state()["tracked"][0]
    assert row["state"] == TRACKING
    assert row["scenario"] == S1_CONFIRMED
    assert row["last_scenario"] == S1_CONFIRMED
    assert row["last_scenario_ts"]
    assert row["confidence"] > 0


# ── reset_daily clears everything ────────────────────────────────────────────


async def test_reset_daily_clears_state() -> None:
    d = _make()
    # Drive to a phantom so phantom set + last_confirmation populate.
    for _ in range(3):
        await d.book_tick(mid=LEVEL + 1.0, size=200)
        await d.book_tick(mid=LEVEL + 1.0, size=10)
        await d.book_tick(mid=LEVEL + 4.0, size=10)
    assert d.m.phantom_prices()

    d.m.reset_daily()
    assert d.m.get_state()["tracked"] == []
    assert d.m.phantom_prices() == set()
    assert d.m.get_state()["last_confirmation"] is None


def test_reset_changes_instrument() -> None:
    bus = EventBus()
    m = LevelReactionMonitor(bus, _config(), instrument=INSTR)
    m.update_tracked_levels([_support_row()])
    m.reset(new_instrument="GCQ6")
    assert m.instrument == "GCQ6"
    assert m.get_state()["tracked"] == []


# ── get_state contract shape ─────────────────────────────────────────────────


async def test_get_state_shape_matches_contract() -> None:
    d = _make()
    await d.book_tick(mid=LEVEL + 1.0, size=200)
    state = d.m.get_state()
    assert set(state.keys()) == {"tracked", "phantom_prices", "last_confirmation"}
    assert isinstance(state["phantom_prices"], list)
    assert state["last_confirmation"] is None
    row = state["tracked"][0]
    assert set(row.keys()) == {
        "price",
        "role",
        "tier",
        "state",
        "scenario",
        "confidence",
        "last_scenario",
        "last_scenario_ts",
        "block_size",
        "block_age_s",
        "distance_ticks",
        "test_count",
        "evidence",
        # Plan 4 §1.5 construction provenance.
        "source_tags",
        "zone_width_ticks",
        "last_scenario_evidence",
    }
    assert row["price"] == LEVEL
    assert row["role"] == "support"
    assert row["tier"] == "A"
    assert row["block_size"] == 200


async def test_event_published_on_every_transition() -> None:
    d = _make()
    await d.book_tick(mid=LEVEL + 1.0, size=200)  # -> APPROACH
    await d.trade(50, Side.SELL)  # -> TEST
    # At least the APPROACH and TEST transitions emitted events.
    assert d.states().count(APPROACH) >= 1
    assert d.states().count(TEST) >= 1
    for e in d.events:
        assert e.instrument == INSTR
        assert e.price == LEVEL
        assert isinstance(e.evidence, dict)


async def test_absorption_broken_blocks_reversal_watch() -> None:
    # An absorption BROKEN reading prevents the held-signature reversal path.
    d = _make()
    await _approach_and_test(d)
    d.m.on_absorption(
        AbsorptionAtLevelEvent(
            instrument=INSTR,
            timestamp=datetime.now(timezone.utc),
            price_level=LEVEL,
            absorption_volume=100,
            liquidity_volume=200,
            level_role="support",
            outcome="BROKEN",
            side="SELL",
        )
    )
    await d.trade(30, Side.SELL)
    await d.book_tick(mid=LEVEL + 0.10, size=190)  # would be refill, but BROKEN blocks
    assert d.m.get_state()["tracked"][0]["state"] == TEST


# ── resistance mirror (above price) ──────────────────────────────────────────


async def test_resistance_approach_and_test() -> None:
    bus = EventBus()
    events: list[LevelReactionEvent] = []
    bus.subscribe(LevelReactionEvent, lambda e: events.append(e))
    m = LevelReactionMonitor(bus, _config(), instrument=INSTR)
    book = FakeBook()
    book.side = "SELL"  # resting ask
    m.update_tracked_levels([_resistance_row()])
    d = _Driver(m, book, events)

    await d.book_tick(mid=LEVEL - 1.0, size=200)  # approach from below
    assert d.m.get_state()["tracked"][0]["state"] == APPROACH
    await d.trade(50, Side.BUY)  # buyers test resistance -> TEST
    assert d.m.get_state()["tracked"][0]["state"] == TEST


# ── WakeGate ─────────────────────────────────────────────────────────────────


def _evt(scenario: str | None, tier: str, state: str | None = None) -> LevelReactionEvent:
    return LevelReactionEvent(
        instrument=INSTR,
        timestamp=datetime.now(timezone.utc),
        price=LEVEL,
        role="support",
        state=state or (scenario or TRACKING),
        previous_state=BREAK_TEST,
        tier=tier,
        scenario=scenario,
    )


def test_wakegate_wakes_on_s1_tier_a() -> None:
    gate = WakeGate(debounce_s=30.0)
    assert gate.should_wake(_evt(S1_CONFIRMED, "A"), now_mono=100.0)


def test_wakegate_wakes_on_s2_and_s3_tier_a() -> None:
    assert WakeGate(30.0).should_wake(_evt(S2_CONFIRMED, "A"), now_mono=10.0)
    assert WakeGate(30.0).should_wake(_evt(S3_CONFIRMED, "A"), now_mono=10.0)


def test_wakegate_ignores_tier_b() -> None:
    gate = WakeGate(debounce_s=30.0)
    assert not gate.should_wake(_evt(S1_CONFIRMED, "B"), now_mono=100.0)


def test_wakegate_ignores_non_terminal() -> None:
    gate = WakeGate(debounce_s=30.0)
    assert not gate.should_wake(_evt(None, "A", state=TEST), now_mono=100.0)
    assert not gate.should_wake(_evt(None, "A", state=APPROACH), now_mono=100.0)


def test_wakegate_ignores_non_wake_scenarios() -> None:
    gate = WakeGate(debounce_s=30.0)
    assert not gate.should_wake(_evt(S4_BALANCE, "A"), now_mono=100.0)
    assert not gate.should_wake(_evt(S5_WATCH, "A"), now_mono=100.0)
    assert not gate.should_wake(_evt(S6_PHANTOM, "A"), now_mono=100.0)


def test_wakegate_debounce_suppresses() -> None:
    gate = WakeGate(debounce_s=30.0)
    assert gate.should_wake(_evt(S1_CONFIRMED, "A"), now_mono=100.0)
    # Within debounce window: suppressed.
    assert not gate.should_wake(_evt(S1_CONFIRMED, "A"), now_mono=120.0)
    # After debounce elapses: wakes again.
    assert gate.should_wake(_evt(S1_CONFIRMED, "A"), now_mono=131.0)


# ── F1/E4: reaction provenance (hi/lo enters via confluence; no cap change) ──


async def test_event_carries_hilo_provenance_when_level_has_hilo_tag() -> None:
    # A Tier-A row whose fused sources include a daily-high tag: the emitted
    # transition event must carry source_tags + the derived horizon. Drive to
    # APPROACH (the first transition that emits an event).
    row = _support_row(tier="A", sources=["resting", "dhi:0610"])
    d = _make(row=row)
    await d.book_tick(mid=LEVEL + 1.0, size=200)

    approach_events = [e for e in d.events if e.state == APPROACH]
    assert approach_events
    ev = approach_events[0]
    assert ev.source_tags == ["resting", "dhi:0610"]
    assert ev.horizon == "daily"
    assert ev.level_age_days is not None


async def test_event_provenance_none_for_ordinary_level() -> None:
    d = _make(row=_support_row(tier="A"))  # no hi/lo sources
    await d.book_tick(mid=LEVEL + 1.0, size=200)

    ev = [e for e in d.events if e.state == APPROACH][0]
    assert ev.source_tags is None
    assert ev.horizon is None
    assert ev.level_age_days is None


def test_tracker_cap_unchanged_at_eight_per_side() -> None:
    # E4: hi/lo levels enter via the existing ranked A/B path; the per-side cap
    # is unchanged (8). Feed nine Tier-A rows per side; only eight track.
    bus = EventBus()
    m = LevelReactionMonitor(bus, _config(), instrument=INSTR)
    rows = []
    for i in range(9):
        rows.append(_support_row(price_zone=LEVEL - 1.0 - i, distance_ticks=10 + i))
        rows.append(_resistance_row(price_zone=LEVEL + 1.0 + i, distance_ticks=10 + i))
    m.update_tracked_levels(rows)
    tracked = m.get_state()["tracked"]
    above = [t for t in tracked if t["price"] > LEVEL]
    below = [t for t in tracked if t["price"] < LEVEL]
    assert len(above) == 8
    assert len(below) == 8


# ── Feature (2): naked-level touch tracking ──────────────────────────────────


def _naked_support_row(**overrides) -> dict:
    """A bare Tier-C hi/lo level on an empty bin (no resting block)."""
    row = {
        "price_zone": LEVEL,
        "zone_width_ticks": ZONE_W,
        "above_price": False,
        "role": "support",
        "tier": "C",
        "level_type": "structure",
        "block_age_s": None,
        "distance_ticks": 40,
        "block_flag": False,
        "largest_resting_level": 0,
        "sources": ["dlo:0610"],
    }
    row.update(overrides)
    return row


def _naked_resistance_row(**overrides) -> dict:
    row = _naked_support_row()
    row.update({"above_price": True, "role": "resistance", "sources": ["dhi:0610"]})
    row.update(overrides)
    return row


def test_naked_tier_c_hilo_is_tracked() -> None:
    bus = EventBus()
    m = LevelReactionMonitor(bus, _config(), instrument=INSTR)
    m.update_tracked_levels([_naked_support_row()])
    tracked = m.get_state()["tracked"]
    assert len(tracked) == 1
    assert tracked[0]["price"] == LEVEL
    assert tracked[0]["tier"] == "C"


def test_naked_tier_c_without_hilo_not_tracked() -> None:
    # A Tier-C structure row without any hi/lo source (plain POC/VAH) is ignored.
    bus = EventBus()
    m = LevelReactionMonitor(bus, _config(), instrument=INSTR)
    m.update_tracked_levels([_naked_support_row(sources=["POC", "VAH"])])
    assert m.get_state()["tracked"] == []


def test_naked_far_level_not_tracked() -> None:
    # Beyond naked_near_max_ticks: not tracked even with a hi/lo tag.
    bus = EventBus()
    m = LevelReactionMonitor(bus, _config(naked_near_max_ticks=100), instrument=INSTR)
    m.update_tracked_levels([_naked_support_row(distance_ticks=150)])
    assert m.get_state()["tracked"] == []


def test_naked_never_evicts_confluence_at_cap() -> None:
    # Eight confluence rows per side fill the cap; naked levels add on top under
    # their own cap and never evict a confluence entry at the same price_zone.
    bus = EventBus()
    m = LevelReactionMonitor(bus, _config(), instrument=INSTR)
    rows = []
    for i in range(8):
        rows.append(_support_row(price_zone=LEVEL - 1.0 - i, distance_ticks=10 + i))
        rows.append(_resistance_row(price_zone=LEVEL + 1.0 + i, distance_ticks=10 + i))
    # A naked level at an already-tracked confluence price must NOT overwrite it.
    rows.append(_naked_support_row(price_zone=LEVEL - 1.0, distance_ticks=10))
    # Plus a fresh naked level at a distinct price (tracks on top).
    rows.append(_naked_support_row(price_zone=LEVEL - 20.0, distance_ticks=50))
    m.update_tracked_levels(rows)
    tracked = m.get_state()["tracked"]
    # The shared price stays the confluence (Tier-A) row, not the naked one.
    shared = [t for t in tracked if t["price"] == LEVEL - 1.0]
    assert len(shared) == 1
    assert shared[0]["tier"] == "A"
    # The distinct naked level is present (separate cap, additive).
    assert any(t["price"] == LEVEL - 20.0 and t["tier"] == "C" for t in tracked)
    below = [t for t in tracked if t["price"] < LEVEL]
    assert len(below) == 8 + 1  # 8 confluence + 1 distinct naked


def test_naked_cap_four_per_side() -> None:
    bus = EventBus()
    m = LevelReactionMonitor(bus, _config(), instrument=INSTR)
    rows = []
    for i in range(6):
        rows.append(
            _naked_support_row(price_zone=LEVEL - 1.0 - i, distance_ticks=10 + i)
        )
        rows.append(
            _naked_resistance_row(price_zone=LEVEL + 1.0 + i, distance_ticks=10 + i)
        )
    m.update_tracked_levels(rows)
    tracked = m.get_state()["tracked"]
    above = [t for t in tracked if t["price"] > LEVEL]
    below = [t for t in tracked if t["price"] < LEVEL]
    assert len(above) == 4
    assert len(below) == 4


def test_naked_flip_from_confluence_clears_stale_block() -> None:
    # D8: a level tracked as confluence (Tier-A, 200-lot block) that loses its
    # block and reappears as a bare Tier-C hi/lo must flip to naked — otherwise
    # its touch runs the size-dependent S1/S2 path on an empty book and records
    # no calibration row.
    bus = EventBus()
    m = LevelReactionMonitor(bus, _config(), instrument=INSTR)
    m.update_tracked_levels([_support_row(price_zone=LEVEL, sources=["dlo:0610"])])
    assert not m._is_naked(m._tracked[LEVEL])
    m.update_tracked_levels([_naked_support_row(price_zone=LEVEL)])
    assert m._is_naked(m._tracked[LEVEL])


def _naked_make(row=None, **cfg_overrides) -> _Driver:
    bus = EventBus()
    events: list[LevelReactionEvent] = []
    bus.subscribe(LevelReactionEvent, lambda e: events.append(e))
    m = LevelReactionMonitor(bus, _config(**cfg_overrides), instrument=INSTR)
    book = FakeBook()
    book.size = 0  # naked: empty bin, no resting block
    m.update_tracked_levels([row if row is not None else _naked_support_row()])
    return _Driver(m, book, events)


async def _naked_approach_and_test(d: _Driver) -> None:
    await d.book_tick(mid=LEVEL + 1.0, size=0)  # APPROACH
    await d.trade(50, Side.SELL)  # first print -> TEST (naked)


async def test_naked_break_confirmed() -> None:
    d = _naked_make()
    await _naked_approach_and_test(d)
    assert d.m.get_state()["tracked"][0]["state"] == TEST

    # Mid pushes below the level (beyond) -> BREAK_TEST.
    await d.book_tick(mid=LEVEL - 1.0, size=0)
    assert d.m.get_state()["tracked"][0]["state"] == BREAK_TEST

    # Acceptance volume beyond, clock elapses -> NAKED_BREAK, conf 0.6.
    await d.trade(200, Side.SELL, price=LEVEL - 1.0)
    await d.book_tick(mid=LEVEL - 1.5, size=0, dt=6.0)

    assert NAKED_BREAK in d.scenarios()
    ev = [e for e in d.events if e.scenario == NAKED_BREAK][0]
    assert ev.confidence == pytest.approx(0.6)
    assert ev.role == "support"
    assert ev.tier == "C"
    # Provenance carried through.
    assert ev.source_tags == ["dlo:0610"]
    assert ev.horizon == "daily"
    assert ev.level_age_days is not None
    assert d.m.get_state()["tracked"][0]["state"] == TRACKING


async def test_naked_terminal_does_not_set_last_confirmation() -> None:
    # Nit3: naked terminals are data-collection only (like the broadcast/wake
    # gates) and must not set the global last_confirmation that trigger/bias
    # read — a non-token naked scenario could otherwise mask a fresh S1/S2/S3.
    d = _naked_make()
    await _naked_approach_and_test(d)
    await d.book_tick(mid=LEVEL - 1.0, size=0)
    await d.trade(200, Side.SELL, price=LEVEL - 1.0)
    await d.book_tick(mid=LEVEL - 1.5, size=0, dt=6.0)
    assert NAKED_BREAK in d.scenarios()
    assert d.m.get_state()["last_confirmation"] is None


async def test_naked_break_low_confidence_without_acceptance_volume() -> None:
    d = _naked_make()
    await _naked_approach_and_test(d)
    await d.book_tick(mid=LEVEL - 1.0, size=0)
    assert d.m.get_state()["tracked"][0]["state"] == BREAK_TEST

    # No acceptance volume beyond — clock elapses ambiguous -> conf 0.4.
    await d.book_tick(mid=LEVEL - 1.5, size=0, dt=6.0)

    assert NAKED_BREAK in d.scenarios()
    ev = [e for e in d.events if e.scenario == NAKED_BREAK][0]
    assert ev.confidence == pytest.approx(0.4)


async def test_naked_hold_confirmed() -> None:
    d = _naked_make()
    await _naked_approach_and_test(d)  # 50 sell tests support
    assert d.m.get_state()["tracked"][0]["state"] == TEST

    # Buyers reclaim: flow flips positive, price did NOT go beyond, mid departs
    # upward (safe side for a support) >= 10 ticks -> NAKED_HOLD.
    await d.trade(80, Side.BUY)
    await d.book_tick(mid=LEVEL + 1.5, size=0)

    assert NAKED_HOLD in d.scenarios()
    ev = [e for e in d.events if e.scenario == NAKED_HOLD][0]
    assert ev.confidence == pytest.approx(0.6)
    assert "signed_flow" in ev.evidence
    assert d.m.get_state()["tracked"][0]["state"] == TRACKING


async def test_naked_no_s3_on_stacking_and_reclaim() -> None:
    # R3: a stray STACKING marker + reclaim during a naked break must NEVER
    # emit S3 — the naked guard early-returns before the S3 branch.
    d = _naked_make()
    await _naked_approach_and_test(d)
    await d.book_tick(mid=LEVEL - 1.0, size=0)  # BREAK_TEST
    assert d.m.get_state()["tracked"][0]["state"] == BREAK_TEST

    await d.marker("STACKING", "BUY", price=LEVEL)
    await d.trade(120, Side.BUY, price=LEVEL)
    await d.book_tick(mid=LEVEL + 0.20, size=0)

    assert S3_CONFIRMED not in d.scenarios()
    # Still in BREAK_TEST (no acceptance clock elapsed yet); resolves naked only.
    assert d.m.get_state()["tracked"][0]["state"] == BREAK_TEST


async def test_naked_abandon_returns_to_tracking() -> None:
    # A naked test that neither breaks nor holds drifts far away -> TRACKING.
    d = _naked_make()
    await _naked_approach_and_test(d)
    assert d.m.get_state()["tracked"][0]["state"] == TEST

    # Mid walks above (not beyond a support) with no flow flip -> no hold; far
    # enough to abandon back to TRACKING.
    await d.book_tick(mid=LEVEL + 4.0, size=0)
    assert d.m.get_state()["tracked"][0]["state"] == TRACKING
    assert NAKED_HOLD not in d.scenarios()
    assert NAKED_BREAK not in d.scenarios()


async def test_naked_approach_event_carries_provenance() -> None:
    # A5 parity: the APPROACH-stage event also carries source_tags + horizon.
    d = _naked_make()
    await d.book_tick(mid=LEVEL + 1.0, size=0)

    approach_events = [e for e in d.events if e.state == APPROACH]
    assert approach_events
    ev = approach_events[0]
    assert ev.source_tags == ["dlo:0610"]
    assert ev.horizon == "daily"
    assert ev.level_age_days is not None


# ── Plan 4 §1.5: break-extreme provenance + copied terminal evidence ─────────


async def test_s3_downside_break_captures_min_extreme() -> None:
    # Support trap: price pokes BELOW the level, deeper, then reclaims. The break
    # extreme carried in S3 evidence is the furthest (minimum) mid beyond it.
    d = _make()
    await _approach_and_test(d)
    await d.book_tick(mid=LEVEL - 0.60, size=10)  # pull + beyond -> BREAK_TEST
    assert d.m.get_state()["tracked"][0]["state"] == BREAK_TEST
    await d.book_tick(mid=LEVEL - 1.20, size=10)  # deeper poke -> new min extreme
    await d.marker("STACKING", "BUY", price=LEVEL)
    await d.trade(120, Side.BUY, price=LEVEL)  # reclaim prints back through
    await d.book_tick(mid=LEVEL + 0.20, size=150)  # reclaimed (not beyond) -> S3

    assert S3_CONFIRMED in d.scenarios()
    ev = [e for e in d.events if e.scenario == S3_CONFIRMED][0]
    assert ev.evidence["break_extreme_price"] == pytest.approx(LEVEL - 1.20)


async def test_s3_upside_break_captures_max_extreme() -> None:
    # Resistance trap mirror: price pokes ABOVE the level, higher, then reclaims.
    # The break extreme is the maximum mid on an upside break.
    bus = EventBus()
    events: list[LevelReactionEvent] = []
    bus.subscribe(LevelReactionEvent, lambda e: events.append(e))
    m = LevelReactionMonitor(bus, _config(), instrument=INSTR)
    book = FakeBook()
    book.side = "SELL"  # resting ask (resistance)
    m.update_tracked_levels([_resistance_row()])
    d = _Driver(m, book, events)

    await d.book_tick(mid=LEVEL - 1.0, size=200)  # approach from below
    await d.trade(50, Side.BUY)  # buyers test resistance -> TEST
    assert d.m.get_state()["tracked"][0]["state"] == TEST

    await d.book_tick(mid=LEVEL + 0.60, size=10)  # pull + beyond up -> BREAK_TEST
    assert d.m.get_state()["tracked"][0]["state"] == BREAK_TEST
    await d.book_tick(mid=LEVEL + 1.30, size=10)  # higher poke -> new max extreme
    await d.marker("STACKING", "SELL", price=LEVEL)
    await d.trade(120, Side.SELL, price=LEVEL)  # reclaim (sell back down)
    await d.book_tick(mid=LEVEL - 0.20, size=150)  # reclaimed -> S3

    assert S3_CONFIRMED in d.scenarios()
    ev = [e for e in d.events if e.scenario == S3_CONFIRMED][0]
    assert ev.role == "resistance"
    assert ev.evidence["break_extreme_price"] == pytest.approx(LEVEL + 1.30)


async def test_break_extreme_cleared_on_reset_but_evidence_retained() -> None:
    # After a terminal, the per-interaction extreme is cleared on recycle, but the
    # copied terminal evidence is retained on the level and exposed in get_state.
    d = _make()
    await _approach_and_test(d)
    await d.book_tick(mid=LEVEL - 0.60, size=10)  # BREAK_TEST, extreme seeded
    await d.marker("STACKING", "BUY", price=LEVEL)
    await d.trade(120, Side.BUY, price=LEVEL)
    await d.book_tick(mid=LEVEL + 0.20, size=150)  # -> S3
    assert S3_CONFIRMED in d.scenarios()

    lvl = next(iter(d.m._tracked.values()))
    assert lvl.state == TRACKING
    assert lvl.break_extreme_price is None  # per-interaction field cleared on reset

    row = d.m.get_state()["tracked"][0]
    assert row["last_scenario_evidence"]["break_extreme_price"] == pytest.approx(
        LEVEL - 0.60
    )
    assert row["source_tags"] is None  # ordinary level (no hi/lo tags)
    assert row["zone_width_ticks"] == ZONE_W


async def test_last_confirmation_carries_construction_provenance() -> None:
    # Every last_confirmation now carries source_tags, zone_width_ticks, and the
    # copied terminal evidence — under keys distinct from the VALUE_REJECT-only
    # ``evidence`` / top-level ``flow_regime`` so the P4 dark-default is preserved.
    row = _support_row(tier="A", sources=["resting", "dlo:0610"])
    d = _make(row=row)
    await _approach_and_test(d)
    await d.book_tick(mid=LEVEL - 0.60, size=10)
    await d.marker("STACKING", "BUY", price=LEVEL)
    await d.trade(120, Side.BUY, price=LEVEL)
    await d.book_tick(mid=LEVEL + 0.20, size=150)
    assert S3_CONFIRMED in d.scenarios()

    lc = d.m.get_state()["last_confirmation"]
    assert lc["scenario"] == S3_CONFIRMED
    assert lc["zone_width_ticks"] == ZONE_W
    assert lc["source_tags"] == ["resting", "dlo:0610"]
    assert lc["last_scenario_evidence"]["break_extreme_price"] == pytest.approx(
        LEVEL - 0.60
    )
    assert "flow_regime" not in lc
    assert "evidence" not in lc
