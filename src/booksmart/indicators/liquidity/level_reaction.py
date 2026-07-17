"""Level-reaction monitor — classifies what the book does when price hits a wall.

A big resting block being tested is not one event: it is six different events
that look identical on a price chart until the order flow around the touch is
read (playbook Part 2). This module drives the 2.4 state machine: it tracks
Tier-A/B target levels, watches price approach them, reads the touch, and emits
a :class:`LevelReactionEvent` on every transition — terminal transitions carry a
scenario label (S1 rejection / S2 break / S3 trap / S4 balance / S5 grind /
S6 phantom).

The discriminators (eaten vs pulled vs refilled vs re-stacked-behind) come from
existing system events: trade prints at the level, displayed-size deltas from
the order book, STACKING/PULLING markers, absorption HELD/BROKEN, sweep events,
and SVI flow regime.

Documented simplifications (deliberate, to keep the monitor a leaf with no extra
indicator dependencies):
    - VP-fattening evidence for S4 is approximated by two-sided stacking markers
      plus balanced monitor-local flow — there is no Volume Profile dependency.
    - Delta evidence is the monitor's own signed aggressor volume accumulated at
      the level, not a DeltaTracker dependency.
    - Retest role-flip (broken support holding as resistance) is treated as
      confidence-boosting evidence, not a hard S2 acceptance gate.
"""

from __future__ import annotations

import logging
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from time import monotonic

from ...core.event_bus import EventBus
from ...core.types import LevelReactionEvent, SignalHorizon
from .config import HeatmapConfig
from .historical_levels import hilo_provenance, parse_hilo_tag

logger = logging.getLogger(__name__)

# State labels (exact strings — shared Phase-C contract).
TRACKING = "TRACKING"
APPROACH = "APPROACH"
TEST = "TEST"
REVERSAL_WATCH = "REVERSAL_WATCH"
BREAK_TEST = "BREAK_TEST"
S1_CONFIRMED = "S1_CONFIRMED"
S2_CONFIRMED = "S2_CONFIRMED"
S3_CONFIRMED = "S3_CONFIRMED"
S4_BALANCE = "S4_BALANCE"
S5_WATCH = "S5_WATCH"
S6_PHANTOM = "S6_PHANTOM"
# Naked-level outcomes (Tier-C hi/lo touch with no resting block — no S1/S2
# size-transition signature, so they carry distinct labels to keep the
# calibration buckets honest).
NAKED_HOLD = "NAKED_HOLD"
NAKED_BREAK = "NAKED_BREAK"
# Ephemeral value-edge (VAH/VAL) outcomes (P4). Same size-independent geometry as
# the naked path, but a value REJECT is a bias-feeding terminal (it populates
# last_confirmation and arms the VALUE_REJECT trigger, carrying the SVI
# flow_regime as context), whereas a value BREAK is data-collection only (like
# the naked terminals: excluded from last_confirmation). Gated on the flag.
VALUE_REJECT_CONFIRMED = "VALUE_REJECT_CONFIRMED"
VALUE_BREAK = "VALUE_BREAK"

# Source tags that mark a tracked level as an ephemeral value edge (VAH/VAL).
_VALUE_TAGS = frozenset({"vah", "val"})

_TERMINAL_STATES = frozenset(
    {
        S1_CONFIRMED,
        S2_CONFIRMED,
        S3_CONFIRMED,
        S4_BALANCE,
        S5_WATCH,
        S6_PHANTOM,
        NAKED_HOLD,
        NAKED_BREAK,
        VALUE_REJECT_CONFIRMED,
        VALUE_BREAK,
    }
)
# Deliberately NOT extended with the value terminals: VAH/VAL are Tier-C and must
# never wake the signal loop (dark-safe, thread-noise control).
_WAKE_SCENARIOS = frozenset({S1_CONFIRMED, S2_CONFIRMED, S3_CONFIRMED})

_MAX_TRACKED_PER_SIDE = 8
_MAX_NAKED_TRACKED_PER_SIDE = 4  # naked hi/lo levels tracked, on top of confluence
_DEPART_TICKS = 10  # mid must leave the level by this for S1/S2 confirmation
_REFILL_FRACTION = 0.5  # size recovering to this fraction of pre-test = refill
_PULL_COLLAPSE_FRACTION = 0.8  # size dropping by this with ~no prints = a pull


@dataclass
class _TrackedLevel:
    """Per-level interaction state."""

    price_zone: float
    role: str  # "support" / "resistance"
    above_price: bool
    tier: str
    zone_width_ticks: int
    block_size_at_track: int
    block_flag: bool
    block_age_s: float | None
    distance_ticks: int
    source_tags: list[str] | None = None  # fusion provenance (hi/lo families)

    state: str = TRACKING
    entered_state_mono: float = field(default_factory=monotonic)

    last_block_size: int = 0  # most recent displayed size in the bin
    pre_test_size: int = 0  # displayed size captured when TEST began
    prints_at_level: int = 0  # total executed contracts in the bin this interaction
    prints_at_test_start: int = 0  # prints snapshot when last size reading was taken
    signed_aggressor_volume: int = 0  # +buy / -sell aggressor volume in the bin
    flow_at_watch_start: int = 0  # signed flow snapshot when REVERSAL_WATCH begins
    test_count: int = 0
    acceptance_volume_beyond: int = 0
    break_clock_mono: float | None = None  # set when BREAK_TEST entered
    refill_seen: bool = False

    # Histories / counters.
    refill_history: deque = field(default_factory=lambda: deque(maxlen=6))
    test_times_mono: deque = field(default_factory=lambda: deque(maxlen=12))
    pull_on_approach_count: int = 0
    pull_on_approach_armed: bool = True
    pull_on_approach_rearm_size: int = 0

    # Marker-derived evidence counters.
    stack_behind: int = 0
    pull_at_level: int = 0
    restack_inside: int = 0
    both_sides_stacking: int = 0
    mbo_delete_at_level: int = 0
    mbo_add_at_level: int = 0
    last_marker_mono: float | None = None

    # Absorption / sweep / svi evidence.
    absorption_volume: int = 0
    last_absorption_outcome: str = ""
    sweep_at_level: bool = False
    reclaim_prints: int = 0  # opposing prints back through the level (S3)
    last_scenario: str | None = None
    last_scenario_ts: str | None = None
    last_scenario_confidence: float = 0.0
    # Plan 4 §1.5: copied terminal evidence retained per tracked level (survives
    # the recycle to TRACKING, unlike the per-interaction evidence counters).
    last_scenario_evidence: dict | None = None
    # Furthest mid beyond the level during BREAK_TEST (trap geometry). Seeded on
    # BREAK_TEST entry, extended max on an upside break / min on a downside break,
    # cleared on interaction reset.
    break_extreme_price: float | None = None

    def half_bin(self, tick_size: float) -> float:
        return max(self.zone_width_ticks, 1) * tick_size / 2.0

    def in_bin(self, price: float, tick_size: float) -> bool:
        return abs(price - self.price_zone) <= self.half_bin(tick_size)


class WakeGate:
    """Decide whether a level-reaction event should wake the signal loop.

    Wakes only for a terminal break/reversal scenario at a Tier-A level, and at
    most once per ``debounce_s`` (monotonic).
    """

    def __init__(self, debounce_s: float) -> None:
        self.debounce_s = float(debounce_s)
        self._last_wake_mono: float | None = None

    def should_wake(self, event: LevelReactionEvent, now_mono: float) -> bool:
        if event.scenario not in _WAKE_SCENARIOS:
            return False
        if event.tier != "A":
            return False
        if self._last_wake_mono is not None and (
            now_mono - self._last_wake_mono < self.debounce_s
        ):
            return False
        self._last_wake_mono = now_mono
        return True


class LevelReactionMonitor:
    """Classifies touches of high-resting-order levels into S1..S6 scenarios."""

    def __init__(
        self,
        event_bus: EventBus,
        config: HeatmapConfig,
        *,
        instrument: str,
        value_reject_enabled: bool = False,
    ) -> None:
        self.event_bus = event_bus
        self.config = config
        self.instrument = instrument
        self._value_reject_enabled = value_reject_enabled
        self._tick = config.tick_size
        self._tracked: dict[float, _TrackedLevel] = {}
        self._phantom_prices: set[float] = set()
        self._last_confirmation: dict | None = None
        self._last_mid: float | None = None
        self._last_book_eval_mono: float = 0.0
        self._clock: float = monotonic()  # latest evaluation clock (on_book now_mono)
        self._flow_regime: str = ""
        self._sign_flip_rate: float = 0.0

    # ── lifecycle ────────────────────────────────────────────────────────────

    def reset(self, new_instrument: str | None = None) -> None:
        if new_instrument is not None:
            self.instrument = new_instrument
        self._tracked.clear()
        self._phantom_prices.clear()
        self._last_confirmation = None
        self._last_mid = None
        self._last_book_eval_mono = 0.0
        self._flow_regime = ""
        self._sign_flip_rate = 0.0

    def reset_daily(self) -> None:
        """CME boundary / contract roll: stale old-contract prices must not leak."""
        self._tracked.clear()
        self._phantom_prices.clear()
        self._last_confirmation = None

    # ── track set management ─────────────────────────────────────────────────

    def update_tracked_levels(self, ranked_targets: list[dict]) -> None:
        """Track Tier-A/B rows, keyed by price_zone, nearest-first capped.

        In-flight interaction state is preserved for already-tracked prices
        (only tier/size metadata refreshes). A level that vanishes from the
        ranked set is dropped only while idle (TRACKING) or terminal — never
        mid-interaction, where the vanished block is itself evidence (a pull).
        """
        try:
            self._update_tracked_levels(ranked_targets)
        except Exception:
            logger.debug("update_tracked_levels failed", exc_info=True)

    def _update_tracked_levels(self, ranked_targets: list[dict]) -> None:
        candidates = [
            t
            for t in (ranked_targets or [])
            if t.get("tier") in ("A", "B") and t.get("price_zone") is not None
        ]
        # Nearest-first cap per side.
        above = [t for t in candidates if t.get("above_price")][:_MAX_TRACKED_PER_SIDE]
        below = [t for t in candidates if not t.get("above_price")][:_MAX_TRACKED_PER_SIDE]
        wanted = {t["price_zone"]: t for t in (above + below)}

        # Second pass: naked Tier-C hi/lo levels (D3/D4). Added AFTER confluence
        # under a separate cap and NEVER overwriting a confluence entry at the
        # same price_zone — confluence keeps priority for the track slot.
        max_near = self.config.naked_near_max_ticks
        naked = [
            t
            for t in (ranked_targets or [])
            if t.get("tier") == "C"
            and t.get("price_zone") is not None
            and self._row_has_hilo_tag(t)
            and int(t.get("distance_ticks", 0) or 0) <= max_near
        ]
        naked_above = [t for t in naked if t.get("above_price")][:_MAX_NAKED_TRACKED_PER_SIDE]
        naked_below = [t for t in naked if not t.get("above_price")][:_MAX_NAKED_TRACKED_PER_SIDE]
        naked_wanted = {
            t["price_zone"]: t
            for t in (naked_above + naked_below)
            if t["price_zone"] not in wanted
        }

        # Third pass (P4, flag-gated): ephemeral VAH/VAL value edges. Tier-C rows
        # whose sources carry a vah/val tag, distance-filtered + capped like the
        # naked pass, added on top and NEVER overwriting a confluence or naked
        # entry at the same price_zone. ``value_bins`` (all current value price
        # zones, pre-cap) drives the drift eviction below.
        value_wanted: dict[float, dict] = {}
        value_bins: set[float] = set()
        if self._value_reject_enabled:
            value_bins = {
                t["price_zone"]
                for t in (ranked_targets or [])
                if t.get("price_zone") is not None and self._row_has_value_tag(t)
            }
            value = [
                t
                for t in (ranked_targets or [])
                if t.get("tier") == "C"
                and t.get("price_zone") is not None
                and self._row_has_value_tag(t)
                and int(t.get("distance_ticks", 0) or 0) <= max_near
            ]
            value_above = [t for t in value if t.get("above_price")][:_MAX_NAKED_TRACKED_PER_SIDE]
            value_below = [t for t in value if not t.get("above_price")][:_MAX_NAKED_TRACKED_PER_SIDE]
            value_wanted = {
                t["price_zone"]: t
                for t in (value_above + value_below)
                if t["price_zone"] not in wanted and t["price_zone"] not in naked_wanted
            }

        for price_zone, row in {**wanted, **naked_wanted, **value_wanted}.items():
            existing = self._tracked.get(price_zone)
            if existing is None:
                self._tracked[price_zone] = self._new_tracked(row)
            else:
                # Refresh metadata only; never disturb in-flight interaction.
                existing.tier = row.get("tier", existing.tier)
                existing.distance_ticks = int(row.get("distance_ticks", existing.distance_ticks))
                size = int(row.get("largest_resting_level", 0) or 0)
                if size:
                    existing.block_size_at_track = size
                elif row.get("tier") == "C" and (
                    self._row_has_hilo_tag(row)
                    or (self._value_reject_enabled and self._row_has_value_tag(row))
                ):
                    # Confluence -> naked/value flip: the block fully vanished and
                    # the level reappeared as a bare Tier-C hi/lo OR (flag on) a pure
                    # vah/val value edge, so clear the stale size to let the live
                    # discriminator (_is_naked) read naked (D8) and route the refreshed
                    # level to the NAKED_* / VALUE_* terminals.
                    existing.block_size_at_track = 0
                existing.block_flag = bool(row.get("block_flag", existing.block_flag))
                if row.get("block_age_s") is not None:
                    existing.block_age_s = row.get("block_age_s")
                # Naked<->confluence transitions: refresh source tags so
                # hilo_provenance (horizon/level_age_days, read in _enter) reflects
                # the current fusion provenance.
                sources = row.get("sources")
                existing.source_tags = list(sources) if sources else None

        keep = set(wanted) | set(naked_wanted) | set(value_wanted)
        for price_zone in list(self._tracked):
            if price_zone in keep:
                continue
            lvl = self._tracked[price_zone]
            # Value-edge drift guard (P4): a VAH/VAL that migrated to a new bin
            # this cycle is stale, not evidence — force-evict even mid-interaction
            # (unlike a pulled block, whose disappearance IS the evidence). Only
            # active with the flag on; a still-present-but-capped value bin stays
            # in ``value_bins`` and is not treated as drifted.
            # Restricted to PURE Tier-C value edges: a Tier-A/B confluence block that also
            # carries a vah/val tag keeps the mid-interaction retention below (the block
            # being consumed IS the evidence; the migrating edge is not).
            if (
                self._value_reject_enabled
                and lvl.tier == "C"
                and lvl.block_size_at_track == 0
                and self._level_has_value_tag(lvl)
                and price_zone not in value_bins
            ):
                del self._tracked[price_zone]
                continue
            if lvl.state in (TRACKING,) or lvl.state in _TERMINAL_STATES:
                del self._tracked[price_zone]
            # else: mid-interaction — keep; the disappearance is fed as a pull.

    @staticmethod
    def _row_has_hilo_tag(row: dict) -> bool:
        return any(parse_hilo_tag(s) for s in (row.get("sources") or []))

    @staticmethod
    def _row_has_value_tag(row: dict) -> bool:
        return bool(_VALUE_TAGS & set(row.get("sources") or ()))

    def _level_has_value_tag(self, lvl: _TrackedLevel) -> bool:
        return bool(_VALUE_TAGS & set(lvl.source_tags or ()))

    def _is_value_level(self, lvl: _TrackedLevel) -> bool:
        """A tracked ephemeral value edge (VAH/VAL), under the value-reject flag.

        Gated on the flag so that with it OFF every value/naked touch keeps
        emitting the plain ``NAKED_*`` terminals (byte-identical to pre-P4) even
        for a bin that happens to carry a vah/val tag via confluence.
        """
        return self._value_reject_enabled and self._level_has_value_tag(lvl)

    def _new_tracked(self, row: dict) -> _TrackedLevel:
        size = int(row.get("largest_resting_level", 0) or 0)
        sources = row.get("sources")
        return _TrackedLevel(
            price_zone=float(row["price_zone"]),
            role=row.get("role", "unknown"),
            above_price=bool(row.get("above_price")),
            tier=row.get("tier", "B"),
            zone_width_ticks=int(row.get("zone_width_ticks", self.config.cluster_ticks)),
            block_size_at_track=size,
            block_flag=bool(row.get("block_flag")),
            block_age_s=row.get("block_age_s"),
            distance_ticks=int(row.get("distance_ticks", 0)),
            source_tags=list(sources) if sources else None,
            last_block_size=size,
        )

    # ── ingestion: order book ────────────────────────────────────────────────

    def on_book(self, order_book, now_mono: float | None = None) -> None:
        try:
            self._on_book(order_book, now_mono)
        except Exception:
            logger.debug("on_book failed", exc_info=True)

    def _on_book(self, order_book, now_mono: float | None) -> None:
        if now_mono is None:
            now_mono = monotonic()
        if now_mono - self._last_book_eval_mono < 1.0:
            return
        self._last_book_eval_mono = now_mono
        self._clock = now_mono

        bbo = order_book.get_bbo()
        if bbo is None or bbo.bid <= 0 or bbo.ask <= 0:
            return
        mid = (bbo.bid + bbo.ask) / 2.0
        self._last_mid = mid

        resting = order_book.get_resting_levels() or []
        approach = self.config.approach_ticks * self._tick
        leave = approach * 2.0  # hysteresis

        for lvl in list(self._tracked.values()):
            size = self._resting_size_in_bin(resting, lvl)
            self._book_step(lvl, mid, size, approach, leave, now_mono)

    def _resting_size_in_bin(self, resting: list, lvl: _TrackedLevel) -> int:
        half = lvl.half_bin(self._tick)
        side = "SELL" if lvl.above_price else "BUY"
        total = 0
        for price, lside, lsize, _age in resting:
            if lside != side:
                continue
            if abs(price - lvl.price_zone) <= half:
                total += lsize
        return total

    def _book_step(
        self,
        lvl: _TrackedLevel,
        mid: float,
        size: int,
        approach: float,
        leave: float,
        now_mono: float,
    ) -> None:
        dist = abs(mid - lvl.price_zone)
        prev_size = lvl.last_block_size
        prints_delta = lvl.prints_at_level - lvl.prints_at_test_start
        self._maybe_rearm_pull_on_approach(lvl, size)

        # ── TRACKING <-> APPROACH ────────────────────────────────────────────
        if lvl.state == TRACKING:
            if dist <= approach:
                self._reset_interaction_evidence(lvl)
                self._enter(lvl, APPROACH, mid, evidence={"dist_ticks": self._ticks(dist)})
            lvl.last_block_size = size
            return

        if lvl.state == APPROACH:
            # Phantom: size collapses on approach with no prints, never traded.
            if lvl.pull_on_approach_armed and self._is_pull(prev_size, size, prints_delta):
                lvl.pull_on_approach_count += 1
                lvl.pull_on_approach_armed = False
                lvl.pull_on_approach_rearm_size = prev_size
                if lvl.pull_on_approach_count >= self.config.phantom_pull_min_count:
                    self._phantom_prices.add(lvl.price_zone)
                    self._enter(
                        lvl,
                        S6_PHANTOM,
                        mid,
                        scenario=S6_PHANTOM,
                        confidence=0.8,
                        evidence={
                            "pull_on_approach": lvl.pull_on_approach_count,
                            "prints": lvl.prints_at_level,
                        },
                    )
                    lvl.pull_on_approach_count = 0
                    self._after_terminal(lvl)
                    return
            if dist > leave:
                self._enter(lvl, TRACKING, mid)
            lvl.last_block_size = size
            return

        # ── TEST: capture displacement, detect eaten/pulled/refilled ─────────
        if lvl.state == TEST:
            self._test_step(lvl, mid, size, prev_size, prints_delta, now_mono)
            # Abandon exit: price walked away (> leave) without producing a clean
            # break or a refill-and-hold, and no break is in flight. Return to
            # TRACKING so the level stays droppable and can re-arm on a fresh
            # approach (otherwise it sticks in TEST forever and never clears).
            if lvl.state == TEST and dist > leave and lvl.break_clock_mono is None:
                self._enter(lvl, TRACKING, mid)
            lvl.last_block_size = size
            lvl.prints_at_test_start = lvl.prints_at_level
            return

        if lvl.state == REVERSAL_WATCH:
            self._reversal_step(lvl, mid, size, prev_size, prints_delta, now_mono)
            # Abandon exit (same rationale as TEST): an unresolved watch whose
            # price has clearly left the zone with no in-flight break returns to
            # TRACKING. A genuine S1/S4/S5 resolution already moved state to a
            # terminal -> TRACKING via _after_terminal, so this only fires when
            # the watch fizzled out.
            if lvl.state == REVERSAL_WATCH and dist > leave and lvl.break_clock_mono is None:
                self._enter(lvl, TRACKING, mid)
            lvl.last_block_size = size
            lvl.prints_at_test_start = lvl.prints_at_level
            return

        if lvl.state == BREAK_TEST:
            self._break_step(lvl, mid, size, now_mono)
            lvl.last_block_size = size
            return

        # Terminal transitions normally recycle to TRACKING immediately via
        # _after_terminal; keep size fresh if a terminal state is ever observed.
        lvl.last_block_size = size

    def _is_naked(self, lvl: _TrackedLevel) -> bool:
        """A bare hi/lo touch — no resting block now and none captured at TEST.

        Compound check (D7): a momentary 0 read on a real Tier-A/B block does not
        flip it naked, because ``pre_test_size`` snapshots the displayed size when
        the TEST began. Naked levels only ever enter via the Tier-C+hilo pass.
        """
        return lvl.block_size_at_track == 0 and lvl.pre_test_size == 0

    def _test_step(
        self,
        lvl: _TrackedLevel,
        mid: float,
        size: int,
        prev_size: int,
        prints_delta: int,
        now_mono: float,
    ) -> None:
        if self._is_naked(lvl):
            self._naked_test_step(lvl, mid, now_mono)
            return

        beyond = self._mid_beyond_level(lvl, mid)

        # Refill: size recovers after prints landed.
        if prints_delta > 0 and lvl.pre_test_size > 0:
            if size >= lvl.pre_test_size * _REFILL_FRACTION and prev_size < size:
                lvl.refill_seen = True
                lvl.refill_history.append(size)

        # Eaten: prints roughly match the displayed decline AND price went beyond.
        eaten = (
            prints_delta > 0
            and (prev_size - size) > 0
            and prints_delta >= (prev_size - size) * 0.5
            and beyond
        )
        # Pulled: size collapsed with ~no prints while price moves through.
        pulled = self._is_pull(prev_size, size, prints_delta) and beyond

        if eaten or pulled:
            lvl.sweep_at_level = lvl.sweep_at_level or eaten
            self._enter(
                lvl,
                BREAK_TEST,
                mid,
                evidence={
                    "path": "eaten" if eaten else "pulled",
                    "prints_delta": prints_delta,
                    "size_drop": prev_size - size,
                },
            )
            lvl.break_clock_mono = now_mono
            lvl.acceptance_volume_beyond = 0
            return

        # Absorption-held signature: heavy prints, refill, price did NOT progress.
        held_signature = (
            lvl.prints_at_level > 0
            and lvl.refill_seen
            and not beyond
            and (lvl.last_absorption_outcome != "BROKEN")
        )
        if held_signature:
            self._enter(
                lvl,
                REVERSAL_WATCH,
                mid,
                evidence={
                    "prints": lvl.prints_at_level,
                    "refill": True,
                    "signed_flow": lvl.signed_aggressor_volume,
                },
            )

    def _naked_test_step(self, lvl: _TrackedLevel, mid: float, now_mono: float) -> None:
        """Classify a touch of a naked hi/lo level (no resting block).

        Size-INDEPENDENT geometry + flow only (D2): there is no displayed size to
        read as eaten/pulled/refilled. Break = mid pushed through -> enter
        BREAK_TEST and let the naked guard in ``_break_step`` resolve NAKED_BREAK
        on the acceptance clock. Hold = price did not progress, aggressor flow
        flipped against the test side, and mid retreated to the defended side by
        at least ``_DEPART_TICKS`` -> NAKED_HOLD. Otherwise no-op (TEST persists
        until the abandon exit returns it to TRACKING).
        """
        if self._mid_beyond_level(lvl, mid):
            self._enter(
                lvl,
                BREAK_TEST,
                mid,
                evidence={"path": "naked", "prints": lvl.prints_at_level},
            )
            lvl.break_clock_mono = now_mono
            lvl.acceptance_volume_beyond = 0
            return

        depart = abs(mid - lvl.price_zone) >= _DEPART_TICKS * self._tick
        if (
            self._flow_flipped_against_test(lvl)
            and depart
            and self._mid_departed_safe_side(lvl, mid)
        ):
            value = self._is_value_level(lvl)
            evidence = {
                "signed_flow": lvl.signed_aggressor_volume,
                "depart_ticks": self._ticks(abs(mid - lvl.price_zone)),
                "prints": lvl.prints_at_level,
            }
            # A value-edge reject carries the SVI flow_regime as context (Decision
            # 6: no code regime-gate — the macro arms, the micro weighs).
            if value:
                evidence["flow_regime"] = self._flow_regime
            terminal = VALUE_REJECT_CONFIRMED if value else NAKED_HOLD
            self._enter(
                lvl,
                terminal,
                mid,
                scenario=terminal,
                confidence=0.6,
                evidence=evidence,
            )
            self._after_terminal(lvl)

    def _reversal_step(
        self,
        lvl: _TrackedLevel,
        mid: float,
        size: int,
        prev_size: int,
        prints_delta: int,
        now_mono: float,
    ) -> None:
        # Re-test under the watch: a fresh dip-and-refill counts toward S5 decay.
        ref = lvl.pre_test_size or lvl.block_size_at_track
        if prints_delta > 0 and ref > 0 and prev_size < size and size >= ref * _REFILL_FRACTION:
            lvl.refill_history.append(size)
            lvl.test_times_mono.append(now_mono)

        # S4: both sides stacking, balanced flow, mid hugging level past window.
        hugging = abs(mid - lvl.price_zone) <= lvl.half_bin(self._tick)
        balanced_flow = abs(lvl.signed_aggressor_volume) <= max(1, lvl.prints_at_level // 2)
        in_state_s = now_mono - lvl.entered_state_mono
        if (
            lvl.both_sides_stacking > 0
            and balanced_flow
            and hugging
            and in_state_s >= self.config.acceptance_window_s
        ):
            self._enter(
                lvl,
                S4_BALANCE,
                mid,
                scenario=S4_BALANCE,
                confidence=0.6,
                evidence={
                    "both_sides_stacking": lvl.both_sides_stacking,
                    "signed_flow": lvl.signed_aggressor_volume,
                    "flow_regime": self._flow_regime,
                },
            )
            self._after_terminal(lvl)
            return

        # S5: too many rapid tests, or refill strictly decaying across last 3.
        self._prune_tests(now_mono)
        too_many = len(lvl.test_times_mono) >= self.config.test_decay_max_tests
        if too_many or self._refill_decaying(lvl):
            self._enter(
                lvl,
                S5_WATCH,
                mid,
                scenario=S5_WATCH,
                confidence=0.55,
                evidence={
                    "test_count": lvl.test_count,
                    "recent_tests": len(lvl.test_times_mono),
                    "refill_history": list(lvl.refill_history),
                },
            )
            self._after_terminal(lvl)
            return

        # S1: signed aggressor flow flips against the test side AND mid departs.
        depart = abs(mid - lvl.price_zone) >= _DEPART_TICKS * self._tick
        flipped = self._flow_flipped_against_test(lvl)
        departed_away = self._mid_departed_safe_side(lvl, mid)
        if flipped and depart and departed_away:
            self._enter(
                lvl,
                S1_CONFIRMED,
                mid,
                scenario=S1_CONFIRMED,
                confidence=0.8,
                evidence={
                    "signed_flow": lvl.signed_aggressor_volume,
                    "refill": lvl.refill_seen,
                    "depart_ticks": self._ticks(abs(mid - lvl.price_zone)),
                    "absorption": lvl.last_absorption_outcome or "n/a",
                },
            )
            self._after_terminal(lvl)
            return

        # Re-break out of the reversal watch (it was breaking after all).
        if self._is_pull(prev_size, size, prints_delta) and self._mid_beyond_level(lvl, mid):
            self._enter(lvl, BREAK_TEST, mid, evidence={"path": "pulled"})
            lvl.break_clock_mono = now_mono
            lvl.acceptance_volume_beyond = 0

    def _break_step(self, lvl: _TrackedLevel, mid: float, size: int, now_mono: float) -> None:
        if lvl.break_clock_mono is None:
            lvl.break_clock_mono = now_mono
        elapsed = now_mono - lvl.break_clock_mono

        # Plan 4 §1.5: extend the break extreme (trap geometry) — the furthest mid
        # beyond the level; max on an upside break, min on a downside break.
        if lvl.break_extreme_price is None:
            lvl.break_extreme_price = mid
        elif lvl.above_price:
            lvl.break_extreme_price = max(lvl.break_extreme_price, mid)
        else:
            lvl.break_extreme_price = min(lvl.break_extreme_price, mid)

        # Naked guard FIRST (R3): a naked level has no resting block, so the S3
        # restack/reclaim logic below must never run for it — a stray STACKING
        # marker at the bin would otherwise mis-emit S3. Early-return the naked
        # break on the acceptance clock with no S3 path reachable.
        if self._is_naked(lvl):
            if elapsed >= self.config.acceptance_window_s:
                met = lvl.acceptance_volume_beyond >= self.config.acceptance_min_volume
                terminal = VALUE_BREAK if self._is_value_level(lvl) else NAKED_BREAK
                self._enter(
                    lvl,
                    terminal,
                    mid,
                    scenario=terminal,
                    confidence=0.6 if met else 0.4,
                    evidence={
                        "path": "naked",
                        "acceptance_volume": lvl.acceptance_volume_beyond,
                        "elapsed_s": round(elapsed, 1),
                        "flow_regime": self._flow_regime,
                    },
                )
                self._after_terminal(lvl)
            return

        reclaimed = not self._mid_beyond_level(lvl, mid)
        # The trap is only a trap if the defence re-establishes promptly after the
        # break — a re-stack arriving many windows later is a fresh level, not a
        # snap-back. Grace = retest_grace_windows marker windows past the break.
        grace_s = self.config.retest_grace_windows * self.config.comparison_window_seconds
        within_grace = elapsed <= grace_s

        # S3: no acceptance, re-stack inside, opposing reclaim prints back through.
        if (
            within_grace
            and lvl.restack_inside > 0
            and lvl.reclaim_prints > 0
            and reclaimed
            and lvl.acceptance_volume_beyond < self.config.acceptance_min_volume
        ):
            self._enter(
                lvl,
                S3_CONFIRMED,
                mid,
                scenario=S3_CONFIRMED,
                confidence=0.85,
                evidence={
                    "restack_inside": lvl.restack_inside,
                    "reclaim_prints": lvl.reclaim_prints,
                    "acceptance_volume": lvl.acceptance_volume_beyond,
                    "break_extreme_price": lvl.break_extreme_price,
                },
            )
            self._after_terminal(lvl)
            return

        # S2: acceptance clock elapsed with enough volume beyond.
        if elapsed >= self.config.acceptance_window_s:
            if lvl.acceptance_volume_beyond >= self.config.acceptance_min_volume:
                confidence = 0.9 if lvl.sweep_at_level else 0.75
                path = "eaten" if lvl.sweep_at_level else "pulled"
            else:
                confidence = 0.5  # ambiguous at expiry — default to continuation
                path = "ambiguous"
            self._enter(
                lvl,
                S2_CONFIRMED,
                mid,
                scenario=S2_CONFIRMED,
                confidence=confidence,
                evidence={
                    "path": path,
                    "acceptance_volume": lvl.acceptance_volume_beyond,
                    "elapsed_s": round(elapsed, 1),
                    "flow_regime": self._flow_regime,
                },
            )
            self._after_terminal(lvl)

    # ── ingestion: trades ────────────────────────────────────────────────────

    def on_trade(self, ev) -> None:
        try:
            self._on_trade(ev)
        except Exception:
            logger.debug("on_trade failed", exc_info=True)

    def _on_trade(self, ev) -> None:
        price = getattr(ev, "price", None)
        volume = int(getattr(ev, "volume", 0) or 0)
        if price is None or volume <= 0:
            return
        side = getattr(ev, "side", None)
        side_name = getattr(side, "value", side)
        signed = volume if side_name == "BUY" else -volume

        for lvl in list(self._tracked.values()):
            if lvl.in_bin(price, self._tick):
                if lvl.state == TRACKING:
                    self._reset_interaction_evidence(lvl)
                    self._begin_test(lvl, side_name)
                lvl.prints_at_level += volume
                lvl.signed_aggressor_volume += signed
                # First prints while approaching start the TEST.
                if lvl.state == APPROACH:
                    self._begin_test(lvl, side_name)
                # Reclaim print: opposing aggressor back through during a break.
                if lvl.state in (BREAK_TEST, REVERSAL_WATCH) and self._is_reclaim(lvl, side_name):
                    lvl.reclaim_prints += volume
            elif lvl.state == BREAK_TEST and self._within_acceptance_band(lvl, price):
                lvl.acceptance_volume_beyond += volume

    def _begin_test(self, lvl: _TrackedLevel, side_name: str | None) -> None:
        lvl.test_count += 1
        lvl.test_times_mono.append(self._clock)
        lvl.pre_test_size = lvl.last_block_size or lvl.block_size_at_track
        lvl.prints_at_test_start = lvl.prints_at_level
        lvl.refill_seen = False
        self._enter(
            lvl,
            TEST,
            self._last_mid if self._last_mid is not None else lvl.price_zone,
            evidence={"test_count": lvl.test_count, "test_side": side_name or ""},
        )

    # ── ingestion: markers ───────────────────────────────────────────────────

    def on_marker(self, ev) -> None:
        try:
            self._on_marker(ev)
        except Exception:
            logger.debug("on_marker failed", exc_info=True)

    def _on_marker(self, ev) -> None:
        price = getattr(ev, "price_level", None)
        if price is None:
            return
        event_type = getattr(ev, "event_type", "")
        side = getattr(ev, "side", "")
        deletes = int(getattr(ev, "mbo_delete_count", 0) or 0)
        adds = int(getattr(ev, "mbo_add_count", 0) or 0)

        for lvl in list(self._tracked.values()):
            near = lvl.in_bin(price, self._tick)
            behind = self._is_behind(lvl, price)
            if not (near or behind):
                continue
            lvl.last_marker_mono = monotonic()
            lvl.mbo_delete_at_level += deletes
            lvl.mbo_add_at_level += adds

            if event_type == "STACKING":
                same_side = self._marker_same_side(lvl, side)
                if behind and same_side:
                    lvl.stack_behind += 1
                if near and lvl.state in (BREAK_TEST, REVERSAL_WATCH):
                    # Re-stack inside the broken level (S3 signature).
                    lvl.restack_inside += 1
                if not same_side and near:
                    lvl.both_sides_stacking += 1
            elif event_type == "PULLING" and near:
                lvl.pull_at_level += 1

    # ── ingestion: absorption / sweep / svi ──────────────────────────────────

    def on_absorption(self, ev) -> None:
        try:
            price = getattr(ev, "price_level", None)
            if price is None:
                return
            outcome = getattr(ev, "outcome", "")
            volume = int(getattr(ev, "volume", 0) or getattr(ev, "absorption_volume", 0) or 0)
            for lvl in self._tracked.values():
                if lvl.in_bin(price, self._tick):
                    lvl.absorption_volume += volume
                    if outcome:
                        lvl.last_absorption_outcome = outcome
        except Exception:
            logger.debug("on_absorption failed", exc_info=True)

    def on_sweep(self, ev) -> None:
        try:
            price = getattr(ev, "price_level", None)
            if price is None:
                return
            for lvl in self._tracked.values():
                if lvl.in_bin(price, self._tick) and lvl.state in (TEST, APPROACH, BREAK_TEST):
                    lvl.sweep_at_level = True
        except Exception:
            logger.debug("on_sweep failed", exc_info=True)

    def on_svi(self, ev) -> None:
        try:
            self._flow_regime = getattr(ev, "flow_regime", self._flow_regime) or self._flow_regime
            rate = getattr(ev, "sign_flip_rate", None)
            if rate is not None:
                self._sign_flip_rate = float(rate)
        except Exception:
            logger.debug("on_svi failed", exc_info=True)

    # ── discriminator helpers ────────────────────────────────────────────────

    def _is_pull(self, prev_size: int, size: int, prints_delta: int) -> bool:
        """Size collapsed by >= the pull fraction with ~no prints."""
        if prev_size <= 0:
            return False
        collapsed = (prev_size - size) >= prev_size * _PULL_COLLAPSE_FRACTION
        return collapsed and prints_delta <= max(1, prev_size // 20)

    def _mid_beyond_level(self, lvl: _TrackedLevel, mid: float) -> bool:
        """Has mid pushed through the level to the far side of the wall?

        Resistance is above price: beyond = mid above the bin top. Support is
        below price: beyond = mid below the bin bottom.
        """
        half = lvl.half_bin(self._tick)
        if lvl.above_price:
            return mid > lvl.price_zone + half
        return mid < lvl.price_zone - half

    def _beyond_level_price(self, lvl: _TrackedLevel, price: float) -> bool:
        half = lvl.half_bin(self._tick)
        if lvl.above_price:
            return price > lvl.price_zone + half
        return price < lvl.price_zone - half

    def _within_acceptance_band(self, lvl: _TrackedLevel, price: float) -> bool:
        half = lvl.half_bin(self._tick)
        if lvl.above_price:
            beyond_distance = price - (lvl.price_zone + half)
        else:
            beyond_distance = (lvl.price_zone - half) - price
        if beyond_distance <= 0:
            return False
        max_distance = self.config.acceptance_max_beyond_ticks * self._tick
        return beyond_distance <= max_distance + 1e-9

    def _mid_departed_safe_side(self, lvl: _TrackedLevel, mid: float) -> bool:
        """Mid retreated to the defended side (rejection), not through the wall."""
        half = lvl.half_bin(self._tick)
        if lvl.above_price:  # resistance held -> price departs downward
            return mid < lvl.price_zone - half
        return mid > lvl.price_zone + half  # support held -> price departs upward

    def _flow_flipped_against_test(self, lvl: _TrackedLevel) -> bool:
        """Aggressor flow now opposes the side that was testing the level.

        Support is tested by SELL aggressors -> flip = net positive flow.
        Resistance is tested by BUY aggressors -> flip = net negative flow.
        """
        if lvl.above_price:  # resistance tested by buyers
            return (
                lvl.signed_aggressor_volume - lvl.flow_at_watch_start
                <= -self.config.s1_flip_min_volume
            )
        return (
            lvl.signed_aggressor_volume - lvl.flow_at_watch_start
            >= self.config.s1_flip_min_volume
        )  # support tested by sellers

    def _is_reclaim(self, lvl: _TrackedLevel, side_name: str | None) -> bool:
        """An opposing-side aggressor reclaiming through the level."""
        if lvl.above_price:  # break was up; reclaim is selling back down
            return side_name == "SELL"
        return side_name == "BUY"  # break was down; reclaim is buying back up

    def _is_behind(self, lvl: _TrackedLevel, price: float) -> bool:
        """Price sits 1-3 bins behind the wall (reinforcement zone)."""
        half = lvl.half_bin(self._tick)
        reach = half + 3 * self._tick
        if lvl.above_price:  # resistance: behind = above the wall
            return lvl.price_zone + half < price <= lvl.price_zone + reach
        return lvl.price_zone - reach <= price < lvl.price_zone - half

    def _marker_same_side(self, lvl: _TrackedLevel, side: str) -> bool:
        want = "SELL" if lvl.above_price else "BUY"
        return side == want

    def _prune_tests(self, now_mono: float) -> None:
        window = self.config.test_decay_lookback_min * 60.0
        for lvl in self._tracked.values():
            while lvl.test_times_mono and now_mono - lvl.test_times_mono[0] > window:
                lvl.test_times_mono.popleft()

    def _refill_decaying(self, lvl: _TrackedLevel) -> bool:
        h = list(lvl.refill_history)
        if len(h) < 3:
            return False
        last3 = h[-3:]
        return last3[0] > last3[1] > last3[2]

    def _ticks(self, price_distance: float) -> int:
        return int(round(price_distance / self._tick)) if self._tick else 0

    def _maybe_rearm_pull_on_approach(self, lvl: _TrackedLevel, size: int) -> None:
        if lvl.pull_on_approach_armed:
            return
        if lvl.pull_on_approach_rearm_size <= 0:
            lvl.pull_on_approach_armed = True
            return
        if size >= lvl.pull_on_approach_rearm_size * _REFILL_FRACTION:
            lvl.pull_on_approach_armed = True
            lvl.pull_on_approach_rearm_size = 0

    # ── transitions ──────────────────────────────────────────────────────────

    def _enter(
        self,
        lvl: _TrackedLevel,
        new_state: str,
        mid: float,
        *,
        scenario: str | None = None,
        confidence: float = 0.0,
        evidence: dict | None = None,
    ) -> None:
        previous = lvl.state
        lvl.state = new_state
        lvl.entered_state_mono = self._clock
        if new_state == BREAK_TEST and lvl.break_clock_mono is None:
            lvl.break_clock_mono = lvl.entered_state_mono
        if new_state == BREAK_TEST and lvl.break_extreme_price is None:
            lvl.break_extreme_price = mid
        if new_state == REVERSAL_WATCH:
            lvl.flow_at_watch_start = lvl.signed_aggressor_volume

        distance_ticks = self._ticks(abs(mid - lvl.price_zone))
        block_size = lvl.block_size_at_track or lvl.last_block_size
        horizon, level_age_days = hilo_provenance(lvl.source_tags)
        event = LevelReactionEvent(
            instrument=self.instrument,
            timestamp=datetime.now(timezone.utc),
            price=lvl.price_zone,
            role=lvl.role,
            state=new_state,
            previous_state=previous,
            tier=lvl.tier,
            scenario=scenario,
            confidence=confidence,
            block_size=block_size,
            block_age_s=lvl.block_age_s,
            distance_ticks=distance_ticks,
            evidence=evidence or {},
            signal_horizon=SignalHorizon.SESSION,
            window_seconds=self.config.acceptance_window_s,
            source_tags=lvl.source_tags,
            horizon=horizon,
            level_age_days=level_age_days,
        )
        if scenario is not None:
            timestamp = event.timestamp.isoformat()
            lvl.last_scenario = scenario
            lvl.last_scenario_ts = timestamp
            lvl.last_scenario_confidence = confidence
            # Plan 4 §1.5: retain a copy of the terminal evidence per tracked level
            # (a consumer mutating it cannot corrupt the emitted event or state).
            lvl.last_scenario_evidence = dict(evidence or {})
            # Data-collection-only terminals (the naked pair + the value BREAK)
            # must not clobber the global confirmation that trigger/bias read,
            # where a non-token scenario could mask a still-fresh S1/S2/S3 or a
            # value REJECT. VALUE_REJECT_CONFIRMED is deliberately NOT excluded —
            # it is a bias-feeding terminal. The per-level last_scenario stays.
            if scenario not in (NAKED_HOLD, NAKED_BREAK, VALUE_BREAK):
                confirmation = {
                    "scenario": scenario,
                    "price": lvl.price_zone,
                    "role": lvl.role,
                    "tier": lvl.tier,
                    "timestamp": timestamp,
                    "confidence": confidence,
                    # Plan 4 §1.5: construction provenance on every confirmation.
                    # Distinct key from the VALUE_REJECT-only ``evidence`` below so
                    # the P4 dark-default (no top-level flow_regime/evidence on
                    # S1-S6/absorption) and prompt rendering stay byte-identical.
                    "source_tags": (
                        list(lvl.source_tags) if lvl.source_tags else None
                    ),
                    "zone_width_ticks": lvl.zone_width_ticks,
                    "last_scenario_evidence": dict(evidence or {}),
                }
                # Only the value-reject terminal carries the SVI flow_regime + the
                # terminal evidence (Decision 6) so get_state() consumers (and the
                # reject trigger) can read the regime the reject fired under.
                # Scoping them here keeps every other confirmation (S1-S6,
                # absorption) byte-identical — with no flow_regime key the prompt
                # builder renders no `regime:` suffix — preserving the P4 flag's
                # dark-default contract. Copy the evidence so a consumer mutating it
                # cannot corrupt the emitted event.
                if scenario == VALUE_REJECT_CONFIRMED:
                    confirmation["flow_regime"] = self._flow_regime
                    confirmation["evidence"] = dict(evidence or {})
                self._last_confirmation = confirmation
        try:
            self.event_bus.publish_sync(event)
        except Exception:
            logger.debug("publish_sync failed for LevelReactionEvent", exc_info=True)

    def _after_terminal(self, lvl: _TrackedLevel) -> None:
        """Return a level to TRACKING after a terminal scenario.

        test_count and the test-time history persist (S5 logic spans
        interactions); per-interaction interaction evidence is cleared.
        """
        lvl.state = TRACKING
        lvl.entered_state_mono = self._clock
        self._reset_interaction_evidence(lvl)

    def _reset_interaction_evidence(self, lvl: _TrackedLevel) -> None:
        """Clear per-interaction evidence while preserving scenario histories."""
        lvl.prints_at_level = 0
        lvl.prints_at_test_start = 0
        lvl.signed_aggressor_volume = 0
        lvl.flow_at_watch_start = 0
        lvl.acceptance_volume_beyond = 0
        lvl.break_clock_mono = None
        lvl.refill_seen = False
        lvl.pre_test_size = 0
        lvl.stack_behind = 0
        lvl.pull_at_level = 0
        lvl.restack_inside = 0
        lvl.both_sides_stacking = 0
        lvl.reclaim_prints = 0
        lvl.sweep_at_level = False
        lvl.absorption_volume = 0
        lvl.last_absorption_outcome = ""
        lvl.break_extreme_price = None

    # ── consumers ────────────────────────────────────────────────────────────

    def get_state(self, instrument: str | None = None) -> dict:
        try:
            tracked = []
            for lvl in self._tracked.values():
                tracked.append(
                    {
                        "price": lvl.price_zone,
                        "role": lvl.role,
                        "tier": lvl.tier,
                        "state": lvl.state,
                        "scenario": lvl.last_scenario,
                        "confidence": lvl.last_scenario_confidence,
                        "last_scenario": lvl.last_scenario,
                        "last_scenario_ts": lvl.last_scenario_ts,
                        "block_size": lvl.block_size_at_track or lvl.last_block_size,
                        "block_age_s": lvl.block_age_s,
                        "distance_ticks": lvl.distance_ticks,
                        "test_count": lvl.test_count,
                        "evidence": self._level_evidence(lvl),
                        # Plan 4 §1.5: construction provenance (copied on output).
                        "source_tags": (
                            list(lvl.source_tags) if lvl.source_tags else None
                        ),
                        "zone_width_ticks": lvl.zone_width_ticks,
                        "last_scenario_evidence": (
                            dict(lvl.last_scenario_evidence)
                            if lvl.last_scenario_evidence is not None
                            else None
                        ),
                    }
                )
            return {
                "tracked": tracked,
                "phantom_prices": sorted(self._phantom_prices),
                # Copy so a consumer mutating the returned dict cannot corrupt the
                # monitor's internal confirmation record.
                "last_confirmation": (
                    dict(self._last_confirmation)
                    if self._last_confirmation is not None
                    else None
                ),
            }
        except Exception:
            logger.debug("get_state failed", exc_info=True)
            return {"tracked": [], "phantom_prices": [], "last_confirmation": None}

    def phantom_prices(self) -> set[float]:
        return set(self._phantom_prices)

    def _level_evidence(self, lvl: _TrackedLevel) -> dict:
        return {
            "prints_at_level": lvl.prints_at_level,
            "signed_flow": lvl.signed_aggressor_volume,
            "stack_behind": lvl.stack_behind,
            "pull_at_level": lvl.pull_at_level,
            "restack_inside": lvl.restack_inside,
            "both_sides_stacking": lvl.both_sides_stacking,
            "refill_seen": lvl.refill_seen,
            "acceptance_volume": lvl.acceptance_volume_beyond,
            "flow_regime": self._flow_regime,
        }
