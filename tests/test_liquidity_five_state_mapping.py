"""F16 task B: the four-way sign flip becomes five states.

The producer used to answer one question, "is this price above or below the
mid", and turn the answer plus STACKING/PULLING into a direction. That encodes
the OBSTACLE model on all four arms and ignores two things the doctrine already
had. Doctrine 6: far depth is "noisy, frequently spoofed, and cannot be
delete-checked. Do not act on it until price approaches." Doctrine 4's
fill-versus-cancel question: a level that went away with trades against it was
consumed, one that went away with none was cancelled.

The ruled mapping, five states:

===================================  =========================  ==============
Situation                            Reading                    ``implication``
===================================  =========================  ==============
STACKING, far from price             magnet, a target           NEUTRAL
STACKING, near price                 obstacle, defended level   BULLISH below
                                                                / BEARISH above
PULLING, far from price              interest fading            NEUTRAL
PULLING, near, no trades at price    never real, high confidence BULLISH above
                                                                / BEARISH below
PULLING, near, trades at price       absorption                 INVERTS the row
                                                                above
===================================  =========================  ==============

Two arms keep today's sign, one inverts, two abstain, so the assertions below
are NOT all "different from before". The two that inverted and the two that
abstain are the load-bearing ones; the two unchanged arms are here so a mutation
that flattens the whole mapping to one answer cannot pass.

Every state is driven through ``on_frame``, the production entry point, rather
than by calling the classifier directly. A classifier tested in isolation proves
the table was transcribed; it does not prove the producer reaches it with the
right inputs, and distance and trades are exactly the inputs a producer can wire
up wrongly.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone

from booksmart.core.event_bus import EventBus
from booksmart.core.models import liquidity_marker_event_to_row_dict
from booksmart.core.types import LiquidityMarkerEvent, Side, TradeEvent
from booksmart.indicators.liquidity.config import HeatmapConfig
from booksmart.indicators.liquidity.dynamics import LiquidityMarker

_MID = 3300.0
_TICK = 0.10

# near_max_ticks below is 100, so 10 ticks is near and 200 ticks is far. The two
# distances are far apart on purpose: a boundary case here would test the
# comparison operator, and the operator has its own test at the bottom.
_NEAR_BELOW = 3299.0
_NEAR_ABOVE = 3301.0
_FAR_BELOW = 3280.0
_FAR_ABOVE = 3320.0

_ALL = (_FAR_BELOW, _NEAR_BELOW, _NEAR_ABOVE, _FAR_ABOVE)


def _config(near_max_ticks: int = 100) -> HeatmapConfig:
    return HeatmapConfig(
        tick_size=_TICK,
        cluster_ticks=5,
        min_cluster_persistence_pct=0.30,
        min_cluster_volume=1,
        min_persistence_frames=10,
        trend_shift_lookback_frames=20,
        frame_interval_ms=100,
        near_max_ticks=near_max_ticks,
    )


def _trade(price: float, volume: int, ts: datetime) -> TradeEvent:
    return TradeEvent(
        instrument="GCZ6",
        exchange_timestamp=ts,
        price=price,
        volume=volume,
        side=Side.BUY,
    )


async def _run(
    *,
    stacking: bool,
    trades: tuple[tuple[float, int], ...] = (),
    near_max_ticks: int = 100,
) -> dict[float, LiquidityMarkerEvent]:
    """One window over four levels, keyed by price.

    Async because ``EventBus.publish_sync`` schedules onto the running loop and
    silently drops the event when there is none, so a synchronous version
    captures nothing and every assertion below it passes vacuously.
    """
    bus = EventBus()
    seen: list[LiquidityMarkerEvent] = []

    async def _collect(event: LiquidityMarkerEvent) -> None:
        seen.append(event)

    bus.subscribe(LiquidityMarkerEvent, _collect)
    dyn = LiquidityMarker(_config(near_max_ticks), bus)
    dyn._sub_comparison_seconds = 0.0
    dyn._comparison_window_seconds = 0.0
    ts = datetime.now(timezone.utc)

    small, large = 100, 900
    first, second = (small, large) if stacking else (large, small)

    def frame(size: int) -> None:
        dyn.on_frame(
            {_FAR_BELOW: size, _NEAR_BELOW: size},
            {_NEAR_ABOVE: size, _FAR_ABOVE: size},
            _MID,
            ts,
            [],
            "GCZ6",
        )

    frame(first)
    for price, volume in trades:
        dyn.on_trade(_trade(price, volume, ts))
    frame(second)
    await asyncio.sleep(0.05)

    by_price = {e.price_level: e for e in seen}
    assert set(by_price) == set(_ALL), (
        f"expected a marker at each of {_ALL}, got {sorted(by_price)}; "
        "nothing below this proves anything if the window did not emit"
    )
    return by_price


def _read(event: LiquidityMarkerEvent) -> tuple[str, str]:
    return event.marker_state, event.implication


# ── STACKING ─────────────────────────────────────────────────────────────────


async def test_stacking_near_price_is_a_defended_level_and_keeps_todays_sign():
    """The obstacle arm, unchanged by the ruling.

    Here because a mapping that answered NEUTRAL to everything would satisfy the
    two abstaining tests below on its own.
    """
    m = await _run(stacking=True)
    assert _read(m[_NEAR_BELOW]) == ("DEFENDED_LEVEL", "BULLISH")
    assert _read(m[_NEAR_ABOVE]) == ("DEFENDED_LEVEL", "BEARISH")


async def test_stacking_far_from_price_is_a_target_and_emits_no_direction():
    """Changed. Today this emits a full direction off a level price cannot reach.

    The reading is not "no information", it is "information of a different kind":
    the level is a magnet, and the target it names is its own price, which is why
    the state has to be distinguishable from the other NEUTRAL rather than
    collapsed into it.
    """
    m = await _run(stacking=True)
    assert _read(m[_FAR_BELOW]) == ("MAGNET_TARGET", "NEUTRAL")
    assert _read(m[_FAR_ABOVE]) == ("MAGNET_TARGET", "NEUTRAL")


# ── PULLING ──────────────────────────────────────────────────────────────────


async def test_pulling_far_from_price_is_fading_interest_and_emits_no_direction():
    m = await _run(stacking=False)
    assert _read(m[_FAR_BELOW]) == ("INTEREST_FADING", "NEUTRAL")
    assert _read(m[_FAR_ABOVE]) == ("INTEREST_FADING", "NEUTRAL")


async def test_pulling_near_with_no_trades_is_a_cancel_and_keeps_todays_sign():
    """A level that went away untouched was never real. Same sign, now earned.

    Today's code reaches this sign by assumption; this reaches it having checked
    that nothing traded there.
    """
    m = await _run(stacking=False)
    assert _read(m[_NEAR_BELOW]) == ("PULL_UNFILLED", "BEARISH")
    assert _read(m[_NEAR_ABOVE]) == ("PULL_UNFILLED", "BULLISH")


async def test_pulling_near_with_trades_is_absorption_and_inverts_todays_sign():
    """The arm the whole task exists for.

    A bid that goes away with trades against it was eaten, not cancelled: buyers
    took the other side of real selling at that price and price is still here.
    That is BULLISH, and it is the exact opposite of what the same event is
    labelled today.
    """
    m = await _run(stacking=False, trades=((_NEAR_BELOW, 40), (_NEAR_ABOVE, 40)))
    assert _read(m[_NEAR_BELOW]) == ("ABSORPTION", "BULLISH")
    assert _read(m[_NEAR_ABOVE]) == ("ABSORPTION", "BEARISH")


async def test_the_absorption_split_is_read_off_trades_and_nothing_else():
    """Both branches from ONE run, so only the trade can explain the difference.

    Split across two runs, any difference in the harness could produce the same
    two answers.
    """
    m = await _run(stacking=False, trades=((_NEAR_BELOW, 40),))
    assert _read(m[_NEAR_BELOW]) == ("ABSORPTION", "BULLISH")
    assert _read(m[_NEAR_ABOVE]) == ("PULL_UNFILLED", "BULLISH")
    # Both read BULLISH here, from opposite sides and opposite states, which is
    # why the state has to be asserted and not only the direction.
    assert m[_NEAR_BELOW].marker_state != m[_NEAR_ABOVE].marker_state


async def test_trades_do_not_rescue_a_far_pull():
    """Distance is tested BEFORE fill. A print 200 ticks away is not absorption.

    Without this, a mapping that checked trades first would pass every other
    test in this file.
    """
    m = await _run(stacking=False, trades=((_FAR_BELOW, 40),))
    assert _read(m[_FAR_BELOW]) == ("INTEREST_FADING", "NEUTRAL")


async def test_trades_do_not_change_a_stack():
    """Fill-versus-cancel is a question about a level that went AWAY.

    A level that grew while prints crossed it is still a defended level, so the
    trade branch must not be reachable from the stacking arm.
    """
    m = await _run(stacking=True, trades=((_NEAR_BELOW, 40), (_FAR_BELOW, 40)))
    assert _read(m[_NEAR_BELOW]) == ("DEFENDED_LEVEL", "BULLISH")
    assert _read(m[_FAR_BELOW]) == ("MAGNET_TARGET", "NEUTRAL")


# ── The distance term ────────────────────────────────────────────────────────


async def test_distance_is_measured_in_ticks_from_the_mid():
    m = await _run(stacking=True)
    assert m[_NEAR_BELOW].distance_ticks == 10
    assert m[_NEAR_ABOVE].distance_ticks == 10
    assert m[_FAR_BELOW].distance_ticks == 200
    assert m[_FAR_ABOVE].distance_ticks == 200


async def test_the_near_boundary_comes_from_config_not_from_a_literal():
    """Same four prices, a wider ``near_max_ticks``, and far becomes near.

    This is what catches a hardcoded threshold, which is a defect this repo has
    shipped before: the SVI warm-up gate reads a literal 20 while its seeder
    reads config, so editing the yaml leaves the real gate unmoved.
    """
    m = await _run(stacking=True, near_max_ticks=250)
    assert _read(m[_FAR_BELOW]) == ("DEFENDED_LEVEL", "BULLISH")
    assert _read(m[_FAR_ABOVE]) == ("DEFENDED_LEVEL", "BEARISH")


# ── What reaches the consumers ───────────────────────────────────────────────


async def test_the_stored_row_carries_the_state_and_the_distance():
    """The event holding them is not enough; the row dict is what reaches the DB.

    Without both, a row written under the five-state scheme cannot be told from
    one written under the four-way flip, and no retrospective study of this
    change is possible.
    """
    m = await _run(stacking=True)
    row = liquidity_marker_event_to_row_dict(m[_FAR_BELOW])
    assert row["marker_state"] == "MAGNET_TARGET"
    assert row["distance_ticks"] == 200
    assert row["implication"] == "NEUTRAL"


async def test_the_stored_row_carries_the_threshold_it_was_labelled_against():
    """``marker_state`` is not readable without the cut that produced it.

    ``near_max_ticks`` is per-product config, ES 32 / GC 100 / NQ 250, and
    ``./config:/app/config`` is a bind mount, so it moves on a container restart
    with no code change and no schema change. A row that stores the distance but
    not the threshold cannot be re-labelled: pooling three products, or one
    product across a config edit, silently mixes rows decided by different cuts,
    and nothing in the row says so.

    Read at two thresholds rather than one, because a single reading passes
    just as well against a hardcoded default.
    """
    at_default = liquidity_marker_event_to_row_dict((await _run(stacking=True))[_FAR_BELOW])
    at_wide = liquidity_marker_event_to_row_dict(
        (await _run(stacking=True, near_max_ticks=250))[_FAR_BELOW]
    )
    assert at_default["near_max_ticks"] == 100
    assert at_wide["near_max_ticks"] == 250

    # The pair is what makes a row re-labelable, and this is the worked example:
    # one distance, two cuts, opposite states. Given only the first two columns a
    # reader recovers the third; given only the state, nothing.
    assert at_default["distance_ticks"] == at_wide["distance_ticks"] == 200
    assert at_default["marker_state"] == "MAGNET_TARGET"
    assert at_wide["marker_state"] == "DEFENDED_LEVEL"


async def test_the_recent_marker_entries_carry_the_state():
    """``active_stacking`` / ``active_pulling`` are what the AI path reads.

    ``ai/mech_dimensions.py`` consumes these dicts, and the prompt builder
    prints them. A state that never leaves the event object is invisible to both.
    """
    bus = EventBus()
    dyn = LiquidityMarker(_config(), bus)
    dyn._sub_comparison_seconds = 0.0
    dyn._comparison_window_seconds = 0.0
    ts = datetime.now(timezone.utc)
    for size in (100, 900):
        dyn.on_frame(
            {_FAR_BELOW: size, _NEAR_BELOW: size},
            {_NEAR_ABOVE: size, _FAR_ABOVE: size},
            _MID,
            ts,
            [],
            "GCZ6",
        )
    await asyncio.sleep(0.05)

    entries = {e["price"]: e for e in dyn._recent_stacking}
    assert set(entries) == set(_ALL), f"expected all four, got {sorted(entries)}"
    assert entries[_FAR_BELOW]["marker_state"] == "MAGNET_TARGET"
    assert entries[_FAR_BELOW]["implication"] == "NEUTRAL"
    assert entries[_NEAR_BELOW]["marker_state"] == "DEFENDED_LEVEL"
    assert entries[_NEAR_BELOW]["distance_ticks"] == 10
