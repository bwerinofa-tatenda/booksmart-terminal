"""P1.1: the F16 marker state becomes an event when it CHANGES, not only when polled.

``LiquidityMarkerEvent`` already carries ``marker_state``, so a consumer can read
what a level is right now. What it cannot see is the moment the label changed,
and the change is the tradeable half: DEFENDED_LEVEL to ABSORPTION is a defence
that started getting eaten, and MAGNET_TARGET to DEFENDED_LEVEL is a far target
price walked up to and found defended. Recovering either from the marker stream
requires every consumer to keep its own per-price history, which is the
"memory lives in the indicators, not in the judgment" gap that workspace plan 5.2
names.

These tests are written against the requirement rather than against an
implementation: at the time they were committed no transition event existed.

The load-bearing arm is ``test_a_repeated_state_emits_no_transition``. Without it
a transition event that simply mirrored every marker would pass everything else,
and it would carry no information the marker did not already have. The probe that
established the drive shows markers keep flowing on a repeat, so that assertion
is not vacuous.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone

from booksmart.core.event_bus import EventBus
from booksmart.core.types import LiquidityMarkerEvent, LiquidityStateTransitionEvent
from booksmart.indicators.liquidity.config import HeatmapConfig
from booksmart.indicators.liquidity.dynamics import (
    DEFENDED_LEVEL,
    PULL_UNFILLED,
    LiquidityMarker,
)

_MID = 3300.0
_BELOW, _ABOVE = _MID - 1.0, _MID + 1.0


def _config() -> HeatmapConfig:
    return HeatmapConfig(
        tick_size=0.10,
        cluster_ticks=5,
        min_cluster_persistence_pct=0.30,
        min_cluster_volume=1,
        min_persistence_frames=10,
        trend_shift_lookback_frames=20,
        frame_interval_ms=100,
    )


def _harness():
    """Both streams off one bus, so ordering between them is production ordering."""
    bus = EventBus()
    markers: list[LiquidityMarkerEvent] = []
    transitions: list[LiquidityStateTransitionEvent] = []

    async def _on_marker(event: LiquidityMarkerEvent) -> None:
        markers.append(event)

    async def _on_transition(event: LiquidityStateTransitionEvent) -> None:
        transitions.append(event)

    bus.subscribe(LiquidityMarkerEvent, _on_marker)
    bus.subscribe(LiquidityStateTransitionEvent, _on_transition)
    dyn = LiquidityMarker(_config(), bus)
    # Zeroed so every frame flushes; going through on_frame is what sets
    # _last_mid_price the way production sets it.
    dyn._sub_comparison_seconds = 0.0
    dyn._comparison_window_seconds = 0.0
    return dyn, markers, transitions


async def _frame(dyn: LiquidityMarker, size: int) -> None:
    ts = datetime.now(timezone.utc)
    dyn.on_frame({_BELOW: size}, {_ABOVE: size}, _MID, ts, [], "GCZ6")
    await asyncio.sleep(0.02)


async def test_the_first_observation_of_a_level_is_not_a_transition():
    """There is nothing to transition FROM, so a first sighting must stay quiet."""
    dyn, markers, transitions = _harness()
    await _frame(dyn, 100)
    await _frame(dyn, 900)

    assert markers, "no marker emitted, so this proves nothing about transitions"
    assert {m.marker_state for m in markers} == {DEFENDED_LEVEL}
    assert transitions == [], (
        "the first time a level is seen it has no previous state; emitting a "
        "transition here would make every new level look like a change"
    )


async def test_a_state_change_emits_a_transition_carrying_both_states():
    dyn, markers, transitions = _harness()
    await _frame(dyn, 100)
    await _frame(dyn, 900)  # STACKING near the mid -> DEFENDED_LEVEL
    transitions.clear()
    await _frame(dyn, 100)  # PULLING near the mid, untraded -> PULL_UNFILLED

    assert len(transitions) == 2, "one per price level, above and below the mid"
    for event in transitions:
        assert event.previous_state == DEFENDED_LEVEL
        assert event.state == PULL_UNFILLED
        assert event.price_level in (_BELOW, _ABOVE)
        assert event.instrument == "GCZ6"


async def test_a_repeated_state_emits_no_transition():
    """The arm that makes the event worth having.

    Sizes climb monotonically, so every flush is STACKING and every marker is
    DEFENDED_LEVEL. Markers keep arriving; a transition must not, or the event is
    a duplicate of the marker stream under a different name.
    """
    dyn, markers, transitions = _harness()
    for size in (100, 900, 1700, 2500):
        await _frame(dyn, size)

    assert len(markers) >= 6, "expected markers on three flushes, two prices each"
    assert {m.marker_state for m in markers} == {DEFENDED_LEVEL}
    assert transitions == [], (
        f"state never changed, but {len(transitions)} transitions were emitted"
    )


async def test_reset_session_forgets_the_state_history():
    """After a session reset the next sighting is a first sighting again."""
    dyn, _markers, transitions = _harness()
    await _frame(dyn, 100)
    await _frame(dyn, 900)
    await _frame(dyn, 100)
    assert transitions, "precondition: the pre-reset drive produced a transition"

    dyn.reset_session()
    transitions.clear()
    await _frame(dyn, 100)
    await _frame(dyn, 900)

    assert transitions == [], (
        "state carried across reset_session, so the first level seen in a new "
        "session reports a transition from the previous session's label"
    )


async def test_the_transition_carries_the_geometry_its_state_was_decided_by():
    """A stored transition must be re-labelable, the same rule migrations 0030 to
    0033 applied to the marker row: keep the mid and the cut the label turned on."""
    dyn, _markers, transitions = _harness()
    await _frame(dyn, 100)
    await _frame(dyn, 900)
    transitions.clear()
    await _frame(dyn, 100)

    assert transitions
    for event in transitions:
        assert event.distance_ticks == 10
        assert event.near_max_ticks == 100
        assert event.mid_price == _MID
        assert event.dominant == "PULLING"
        # The direction the new state publishes, carried so a consumer does not
        # have to re-run the classifier to learn it.
        assert event.implication in ("BULLISH", "BEARISH", "NEUTRAL")
