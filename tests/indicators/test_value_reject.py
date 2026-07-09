"""P4 — ephemeral VAH/VAL value-edge tracking + VALUE_REJECT_CONFIRMED / VALUE_BREAK.

Drives :class:`LevelReactionMonitor` with ``value_reject_enabled`` and confirms a
value edge routes through the size-independent naked path to the new terminals:
a hold/reject emits ``VALUE_REJECT_CONFIRMED`` (feeds ``last_confirmation``,
carries the SVI ``flow_regime`` as context irrespective of the regime — Decision
6), a break emits ``VALUE_BREAK`` (data-collection only, excluded from
``last_confirmation``), and a drifted value key is force-evicted mid-interaction.
Flag off ⇒ the value pass is inert and the plain ``NAKED_*`` terminals fire.

Harness mirrors ``tests/test_level_reaction.py`` (real EventBus, list-appender
subscriber, scripted FakeBook, explicit ``now_mono`` so the acceptance clock steps
deterministically). pytest-asyncio auto mode runs the ``publish_sync`` tasks.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from booksmart.core.event_bus import EventBus
from booksmart.core.types import LevelReactionEvent, Side, TradeEvent
from booksmart.indicators.liquidity.config import HeatmapConfig
from booksmart.indicators.liquidity.level_reaction import (
    APPROACH,
    NAKED_BREAK,
    NAKED_HOLD,
    TRACKING,
    VALUE_BREAK,
    VALUE_REJECT_CONFIRMED,
    LevelReactionMonitor,
)

TICK = 0.10
ZONE_W = 5  # half-bin = $0.25
LEVEL = 4450.0
INSTR = "GCM6"


class _BBO:
    def __init__(self, bid: float, ask: float) -> None:
        self.bid = bid
        self.ask = ask
        self.bid_size = 1
        self.ask_size = 1
        self.timestamp = datetime.now(timezone.utc)


class FakeBook:
    """Empty-bin book (value edges are naked: no resting block)."""

    def __init__(self) -> None:
        self.mid = LEVEL
        self.size = 0
        self.spread = 0.10

    def get_bbo(self) -> _BBO:
        half = self.spread / 2.0
        return _BBO(self.mid - half, self.mid + half)

    def get_resting_levels(self):
        return []


def _config(**overrides) -> HeatmapConfig:
    cfg = HeatmapConfig.for_gold()
    cfg.tick_size = TICK
    cfg.cluster_ticks = ZONE_W
    cfg.approach_ticks = 15
    cfg.acceptance_window_s = 5.0
    cfg.acceptance_min_volume = 150
    cfg.level_reaction_wake_debounce_s = 30.0
    for k, v in overrides.items():
        setattr(cfg, k, v)
    return cfg


def _val_row(price_zone: float = LEVEL, **overrides) -> dict:
    """A Tier-C VAL structure row (support value edge below price, naked)."""
    row = {
        "price_zone": price_zone,
        "zone_width_ticks": ZONE_W,
        "above_price": False,
        "role": "support",
        "tier": "C",
        "level_type": "structure",
        "block_age_s": None,
        "distance_ticks": 10,
        "block_flag": False,
        "largest_resting_level": 0,
        "sources": ["val"],
    }
    row.update(overrides)
    return row


def _vah_row(price_zone: float = LEVEL, **overrides) -> dict:
    """A Tier-C VAH structure row (resistance value edge above price, naked)."""
    row = _val_row(price_zone=price_zone)
    row.update({"above_price": True, "role": "resistance", "sources": ["vah"]})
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


class _Driver:
    def __init__(self, monitor: LevelReactionMonitor, book: FakeBook, events: list) -> None:
        self.m = monitor
        self.book = book
        self.events = events
        self.t = 100.0

    async def book_tick(self, mid: float | None = None, dt: float = 1.0):
        if mid is not None:
            self.book.mid = mid
        self.t += dt
        self.m.on_book(self.book, now_mono=self.t)
        await _drain()

    async def trade(self, volume: int, side: Side, price: float = LEVEL):
        self.m.on_trade(_trade(price, volume, side))
        await _drain()

    def scenarios(self) -> list[str]:
        return [e.scenario for e in self.events if e.scenario]


async def _drain() -> None:
    await asyncio.sleep(0)
    await asyncio.sleep(0)


def _make(row: dict, *, value_reject_enabled: bool, regime: str | None = None, **cfg) -> _Driver:
    bus = EventBus()
    events: list[LevelReactionEvent] = []
    bus.subscribe(LevelReactionEvent, lambda e: events.append(e))
    m = LevelReactionMonitor(
        bus, _config(**cfg), instrument=INSTR, value_reject_enabled=value_reject_enabled
    )
    if regime is not None:
        m.on_svi(SimpleNamespace(flow_regime=regime, sign_flip_rate=0.1))
    m.update_tracked_levels([row])
    return _Driver(m, FakeBook(), events)


async def _drive_support_reject(d: _Driver) -> None:
    """Support value edge: sellers test it, buyers reclaim, mid departs upward."""
    await d.book_tick(mid=LEVEL + 1.0)  # APPROACH (mid above the support edge)
    await d.trade(50, Side.SELL)  # first sell print -> TEST
    await d.trade(80, Side.BUY)  # flow flips positive
    await d.book_tick(mid=LEVEL + 1.5)  # departs the safe side >= 10 ticks -> reject


async def _drive_support_break(d: _Driver) -> None:
    await d.book_tick(mid=LEVEL + 1.0)  # APPROACH
    await d.trade(50, Side.SELL)  # TEST
    await d.book_tick(mid=LEVEL - 1.0)  # mid beyond (below support) -> BREAK_TEST
    await d.trade(200, Side.SELL, price=LEVEL - 1.0)  # acceptance volume beyond
    await d.book_tick(mid=LEVEL - 1.5, dt=6.0)  # clock elapses -> break


# ── tracking gate ────────────────────────────────────────────────────────────


def test_flag_on_value_row_tracked_tier_c() -> None:
    d = _make(_val_row(), value_reject_enabled=True)
    tracked = d.m.get_state()["tracked"]
    assert len(tracked) == 1
    assert tracked[0]["price"] == LEVEL
    assert tracked[0]["tier"] == "C"


def test_flag_off_value_row_not_tracked() -> None:
    # Pure vah/val (no hi/lo tag) is invisible to the naked pass; with the value
    # flag off there is no value pass either ⇒ inert.
    d = _make(_val_row(), value_reject_enabled=False)
    assert d.m.get_state()["tracked"] == []


# ── reject terminal ──────────────────────────────────────────────────────────


async def test_value_reject_confirmed_feeds_last_confirmation() -> None:
    d = _make(_val_row(), value_reject_enabled=True, regime="TRENDING_LONG")
    await _drive_support_reject(d)

    assert VALUE_REJECT_CONFIRMED in d.scenarios()
    ev = [e for e in d.events if e.scenario == VALUE_REJECT_CONFIRMED][0]
    assert ev.role == "support"
    assert ev.tier == "C"
    assert ev.confidence == pytest.approx(0.6)
    assert ev.evidence["flow_regime"] == "TRENDING_LONG"
    assert "signed_flow" in ev.evidence

    lc = d.m.get_state()["last_confirmation"]
    assert lc is not None
    assert lc["scenario"] == VALUE_REJECT_CONFIRMED
    assert lc["role"] == "support"
    assert lc["price"] == LEVEL
    assert lc["flow_regime"] == "TRENDING_LONG"
    assert isinstance(lc["evidence"], dict) and lc["evidence"]

    # Terminal recycles to TRACKING (like the naked terminals).
    assert d.m.get_state()["tracked"][0]["state"] == TRACKING


@pytest.mark.parametrize("regime", ["TRENDING_LONG", "DRIFT_SHORT", "NEUTRAL"])
async def test_value_reject_fires_regardless_of_flow_regime(regime: str) -> None:
    # Decision 6: NO code regime-gate — the reject fires the same under any SVI
    # regime, only the flow_regime context string differs.
    d = _make(_val_row(), value_reject_enabled=True, regime=regime)
    await _drive_support_reject(d)
    assert VALUE_REJECT_CONFIRMED in d.scenarios()
    ev = [e for e in d.events if e.scenario == VALUE_REJECT_CONFIRMED][0]
    assert ev.evidence["flow_regime"] == regime
    assert d.m.get_state()["last_confirmation"]["flow_regime"] == regime


# ── confluence -> pure-value downgrade (stale block-size clearance) ───────────


async def test_confluence_to_pure_value_downgrade_routes_value_reject() -> None:
    # A VAL confluence (Tier-B with a resting block) tracks with a non-zero
    # block_size_at_track. When the block fully vanishes and the level refreshes as
    # a bare Tier-C vah/val edge (largest_resting_level == 0), the stale size MUST be
    # cleared — exactly like the hi/lo confluence->naked flip — so _is_naked routes
    # the touch through the value path to VALUE_REJECT_CONFIRMED. Without the clear,
    # block_size_at_track stays stale and the reject is silently lost.
    d = _make(
        _val_row(tier="B", largest_resting_level=300),
        value_reject_enabled=True,
        regime="TRENDING_LONG",
    )
    # Block pulled: the level reappears as a pure Tier-C VAL (size 0).
    d.m.update_tracked_levels([_val_row()])

    await _drive_support_reject(d)

    assert VALUE_REJECT_CONFIRMED in d.scenarios()
    assert d.m.get_state()["last_confirmation"]["scenario"] == VALUE_REJECT_CONFIRMED


# ── break terminal ───────────────────────────────────────────────────────────


async def test_value_break_excluded_from_last_confirmation() -> None:
    d = _make(_val_row(), value_reject_enabled=True, regime="TRENDING_SHORT")
    await _drive_support_break(d)

    assert VALUE_BREAK in d.scenarios()
    ev = [e for e in d.events if e.scenario == VALUE_BREAK][0]
    assert ev.tier == "C"
    assert ev.evidence["flow_regime"] == "TRENDING_SHORT"
    # Data-collection-only: it must NOT clobber the global confirmation.
    assert d.m.get_state()["last_confirmation"] is None


# ── drift eviction ───────────────────────────────────────────────────────────


async def test_value_key_drift_evicts_old_mid_interaction() -> None:
    d = _make(_vah_row(price_zone=LEVEL), value_reject_enabled=True)
    # Bring the VAH into a mid-interaction (APPROACH) state so the standard
    # eviction would KEEP it — proving the drift guard force-evicts.
    await d.book_tick(mid=LEVEL - 1.0)  # resistance approached from below
    assert d.m.get_state()["tracked"][0]["state"] == APPROACH

    # VAH migrates one dollar up: the old bin is no longer a value bin.
    d.m.update_tracked_levels([_vah_row(price_zone=LEVEL + 2.0, distance_ticks=10)])
    tracked = d.m.get_state()["tracked"]
    prices = [t["price"] for t in tracked]
    assert LEVEL not in prices  # stale key force-evicted mid-interaction
    assert LEVEL + 2.0 in prices
    assert len(tracked) == 1


async def test_drift_guard_spares_tier_a_confluence_block_mid_interaction() -> None:
    # A2: a Tier-A confluence block that ALSO carries a value tag must NOT be
    # force-evicted mid-interaction when it drifts out of the value bins — the
    # block being consumed IS the evidence. The drift guard is Tier-C size-0 only.
    d = _make(
        _vah_row(price_zone=LEVEL, tier="A", largest_resting_level=200,
                 sources=["resting", "vah"]),
        value_reject_enabled=True,
    )
    await d.book_tick(mid=LEVEL - 1.0)  # resistance approached from below
    assert d.m.get_state()["tracked"][0]["state"] == APPROACH

    # The row disappears this cycle and no value bin sits at that zone.
    d.m.update_tracked_levels([])
    prices = [t["price"] for t in d.m.get_state()["tracked"]]
    assert LEVEL in prices  # spared: Tier-A confluence retained mid-interaction


async def test_drift_guard_evicts_pure_value_edge() -> None:
    # Pre-existing behavior pinned: a PURE Tier-C value edge (size 0) that drifts
    # out of the value bins IS force-evicted mid-interaction.
    d = _make(_vah_row(price_zone=LEVEL), value_reject_enabled=True)
    await d.book_tick(mid=LEVEL - 1.0)
    assert d.m.get_state()["tracked"][0]["state"] == APPROACH

    d.m.update_tracked_levels([])
    prices = [t["price"] for t in d.m.get_state()["tracked"]]
    assert LEVEL not in prices  # evicted: pure value edge drifted


# ── flag gating vs the naked path (confluence bin) ───────────────────────────


async def test_flag_off_val_hilo_confluence_emits_naked_not_value() -> None:
    # A bin tagged BOTH a hi/lo family AND val: with the flag off it tracks via the
    # naked (hi/lo) pass and emits the plain NAKED terminal — byte-identical to pre-P4.
    row = _val_row(sources=["dlo:0610", "val"])
    d = _make(row, value_reject_enabled=False)
    assert len(d.m.get_state()["tracked"]) == 1
    await _drive_support_reject(d)
    assert NAKED_HOLD in d.scenarios()
    assert VALUE_REJECT_CONFIRMED not in d.scenarios()
    assert d.m.get_state()["last_confirmation"] is None


async def test_flag_on_val_hilo_confluence_emits_value_terminal() -> None:
    # Same bin, flag on: the value tag takes precedence and the value terminal fires.
    row = _val_row(sources=["dlo:0610", "val"])
    d = _make(row, value_reject_enabled=True, regime="NEUTRAL")
    await _drive_support_reject(d)
    assert VALUE_REJECT_CONFIRMED in d.scenarios()
    assert NAKED_HOLD not in d.scenarios()
    assert d.m.get_state()["last_confirmation"]["scenario"] == VALUE_REJECT_CONFIRMED


async def test_flag_off_break_emits_naked_break() -> None:
    # Confluence bin, flag off, break path ⇒ NAKED_BREAK (not VALUE_BREAK).
    row = _val_row(sources=["dlo:0610", "val"])
    d = _make(row, value_reject_enabled=False)
    await _drive_support_break(d)
    assert NAKED_BREAK in d.scenarios()
    assert VALUE_BREAK not in d.scenarios()
