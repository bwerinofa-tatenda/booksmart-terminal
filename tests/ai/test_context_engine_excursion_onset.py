"""``volume_profile.excursion_started_at`` — the D1 onset producer, spec pins.

Design authority: ``docs/value-area-trigger-spec.md`` (Q2b: the candidate
timestamp is the first slot the *per-side* condition of §1 became true) plus the
build sheet's D1 closure and its two amendments — side-aware state, and CARRY on
a price-unknown slot.

Seam: the real ``ContextEngine.build_context``, with the collaborators production
injects; the construction leg goes through ``build_construction_menu`` so the
stamp is read the way the live path reads it. No private producer helper is
called.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.ai.context_engine import ContextEngine
from booksmart.core.types import Side, TradeEvent
from booksmart.indicators.volume_profile.tracker import VolumeProfileTracker
from booksmart.signals import construction as C

INSTRUMENT = "ESU6"

# Hand-picked ES geometry, same numbers as the construction-side pins.
VAH = 5300.0
VAL = 5290.0
POC = 5295.0
ABOVE = 5302.0   # 8 ticks above VAH
BELOW = 5288.0   # 8 ticks below VAL
INSIDE = 5295.0


def _es() -> C.ConstructionParams:
    return C.construction_params_for_product(
        "ES", tick=0.25, level_grid_ticks=16, min_t1_ticks=10,
        front_run_ticks=1, strong_front_run_ticks=2, block_min_size=2000,
    )


class FakeDelta:
    """``delta_tracker.get_state`` — price leg 1 of the replica."""

    def __init__(self, price: float | None) -> None:
        self.price = price

    def get_state(self, instrument: str) -> dict:
        return {"last_price": self.price}


class FakeLargeTrades:
    """``large_trade_tracker.get_state`` — price leg 2 of the replica."""

    def __init__(self, price: float | None) -> None:
        self.price = price

    def get_state(self, instrument: str, now=None) -> dict:
        return {"last_seen_trade_price": self.price}


class FakeVolumeProfile:
    """Publishes a fresh dict per call, as the real tracker does."""

    def __init__(self, vah: float | None = VAH, val: float | None = VAL) -> None:
        self.vah = vah
        self.val = val

    def get_state(self, instrument: str = "") -> dict:
        now = datetime.now(timezone.utc)
        return {
            "instrument": instrument,
            "poc": POC,
            "value_area_high": self.vah,
            "value_area_low": self.val,
            # A settled, mature profile: the construction-side maturity gate
            # declines a value area younger than one freshness window, and none
            # of the pins here are about that gate.
            "coverage_start": (now - timedelta(hours=6)).isoformat(),
            "coverage_end": now.isoformat(),
            "high_volume_nodes": [],
            "low_volume_nodes": [],
        }


def _engine(*, price=None, trade_price=None, vp=None) -> ContextEngine:
    return ContextEngine(
        delta_tracker=FakeDelta(price),
        large_trade_tracker=FakeLargeTrades(trade_price),
        volume_profile_tracker=vp if vp is not None else FakeVolumeProfile(),
    )


def _stamp(ctx: dict):
    return ctx["volume_profile"]["excursion_started_at"]


def _extreme(ctx: dict):
    return ctx["volume_profile"]["excursion_extreme"]


def _parse(ts: str) -> datetime:
    return datetime.fromisoformat(ts)


# ── producer purity (D1) ─────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_volume_profile_dict_minus_the_new_key_is_byte_identical() -> None:
    """D1: the producer may add the key and touch nothing else in the dict.

    The reference is captured straight off the real ``VolumeProfileTracker`` —
    the dict production publishes at the volume_profile site — before the engine
    ever runs, so it cannot have been shaped by the producer.
    """
    tracker = VolumeProfileTracker(bin_size=0.25)
    ts = datetime(2026, 8, 3, 14, 0, tzinfo=timezone.utc)
    for price, vol, side in (
        (5294.00, 40, Side.BUY), (5294.25, 90, Side.SELL),
        (5294.50, 30, Side.BUY), (5295.00, 120, Side.BUY),
        (5295.50, 25, Side.SELL), (5296.00, 60, Side.BUY),
    ):
        tracker.on_trade(TradeEvent(
            instrument=INSTRUMENT, exchange_timestamp=ts,
            price=price, volume=vol, side=side,
        ))

    reference = tracker.get_state(INSTRUMENT)
    for key in ("excursion_started_at", "excursion_extreme", "excursion_side"):
        assert key not in reference
    # Drive an active excursion so the keys carry values, not just None.
    outside = reference["value_area_high"] + 5.0

    engine = _engine(price=outside, vp=tracker)
    ctx = await engine.build_context(INSTRUMENT)
    published = ctx["volume_profile"]

    assert isinstance(published["excursion_started_at"], str)
    assert published["excursion_extreme"] == outside
    assert published["excursion_side"] == "above"
    # Appended in producer order, nothing reordered.
    assert list(published)[-3:] == [
        "excursion_started_at", "excursion_extreme", "excursion_side",
    ]

    trimmed = dict(published)
    trimmed.pop("excursion_started_at")
    trimmed.pop("excursion_extreme")
    trimmed.pop("excursion_side")
    assert list(trimmed.items()) == list(reference.items())
    assert repr(trimmed) == repr(reference)


@pytest.mark.asyncio
async def test_key_is_always_present_even_with_no_active_excursion() -> None:
    engine = _engine(price=INSIDE)
    ctx = await engine.build_context(INSTRUMENT)
    assert "excursion_started_at" in ctx["volume_profile"]
    assert _stamp(ctx) is None


@pytest.mark.asyncio
async def test_null_value_area_publishes_none_and_forgets_state() -> None:
    """Q6/D1: VAH/VAL null -> publish None, state unknown (not carried)."""
    vp = FakeVolumeProfile()
    engine = _engine(price=ABOVE, vp=vp)
    first = await engine.build_context(INSTRUMENT)
    assert _stamp(first) is not None

    vp.vah = None
    second = await engine.build_context(INSTRUMENT)
    assert _stamp(second) is None

    await asyncio.sleep(0.02)                 # so a re-stamp is distinguishable
    vp.vah = VAH
    third = await engine.build_context(INSTRUMENT)
    assert _stamp(third) is not None
    assert _stamp(third) != _stamp(first)   # state was forgotten, not carried


# ── side flip (D1 side-aware amendment) ──────────────────────────────────────


@pytest.mark.asyncio
async def test_above_to_below_flip_restamps_and_the_candidate_carries_the_flip_slot() -> None:
    """Spec §1's condition is per side, so a VAH->VAL flip is a NEW onset.

    No sample inside value is observed between the two builds. A side-blind
    carry republishes the first stamp: the opposite-side candidate is then
    mis-timestamped and, past 660s, suppressed entirely.
    """
    delta = FakeDelta(ABOVE)
    engine = ContextEngine(
        delta_tracker=delta,
        volume_profile_tracker=FakeVolumeProfile(),
    )

    ctx_above = await engine.build_context(INSTRUMENT)
    above_stamp = _stamp(ctx_above)
    assert isinstance(above_stamp, str)

    await asyncio.sleep(0.02)
    between = datetime.now(timezone.utc)
    await asyncio.sleep(0.02)

    delta.price = BELOW                       # straight through value, unobserved
    ctx_below = await engine.build_context(INSTRUMENT)
    below_stamp = _stamp(ctx_below)

    assert below_stamp != above_stamp
    assert _parse(above_stamp) < between < _parse(below_stamp)

    # And the construction candidate is stamped with the flip slot, not the
    # original above-VAH onset. Not at the flip slot itself: there the extreme
    # IS the live price, and a fade whose stop would sit one buffer off its own
    # entry is declined by ``_collect_value_edge_candidates``. The first slot
    # that can carry a candidate is the next one that retraces off the new
    # extreme, which is still inside this same below-VAL excursion.
    at_flip = C.build_construction_menu(
        ctx_below, datetime.now(timezone.utc), _es()
    )
    assert at_flip.status == "MENU_OK"
    assert not [c for c in at_flip.candidates if c.scenario == "VALUE_EXCURSION_FADE"]

    delta.price = BELOW + 0.75                # 3 ticks back up, still below VAL
    ctx_retraced = await engine.build_context(INSTRUMENT)
    assert _stamp(ctx_retraced) == below_stamp    # same side: no second restamp
    assert _extreme(ctx_retraced) == BELOW

    menu = C.build_construction_menu(
        ctx_retraced, datetime.now(timezone.utc), _es()
    )
    assert menu.status == "MENU_OK"
    fades = [c for c in menu.candidates if c.scenario == "VALUE_EXCURSION_FADE"]
    assert len(fades) == 1
    assert fades[0].direction == "LONG"
    assert fades[0].timestamp == below_stamp
    assert fades[0].timestamp != above_stamp


@pytest.mark.asyncio
async def test_same_side_excursion_carries_the_original_stamp() -> None:
    """Control for the flip pin: same side -> the onset is NOT refreshed."""
    delta = FakeDelta(ABOVE)
    engine = ContextEngine(
        delta_tracker=delta, volume_profile_tracker=FakeVolumeProfile()
    )
    first = _stamp(await engine.build_context(INSTRUMENT))
    await asyncio.sleep(0.02)
    delta.price = ABOVE + 3.0                 # deeper, still above VAH
    second = _stamp(await engine.build_context(INSTRUMENT))
    assert second == first


@pytest.mark.asyncio
async def test_reentry_clears_then_a_new_excursion_restamps() -> None:
    delta = FakeDelta(ABOVE)
    engine = ContextEngine(
        delta_tracker=delta, volume_profile_tracker=FakeVolumeProfile()
    )
    first = _stamp(await engine.build_context(INSTRUMENT))
    delta.price = INSIDE
    assert _stamp(await engine.build_context(INSTRUMENT)) is None
    await asyncio.sleep(0.02)
    delta.price = ABOVE
    third = _stamp(await engine.build_context(INSTRUMENT))
    assert third is not None and third != first


# ── carry vs clear (D1 price-unknown branch) ─────────────────────────────────


@pytest.mark.asyncio
async def test_price_unknown_slot_carries_the_stamp_unchanged() -> None:
    """Both price legs dark is 'construction may still resolve leg 3', not 're-entry'.

    Clearing here would dark the whole trigger for the ~26-32% of ES/NQ slots
    with no tick feed; re-stamping would refresh the 660s clock off a slot that
    saw no price at all.
    """
    delta = FakeDelta(ABOVE)
    large = FakeLargeTrades(None)
    engine = ContextEngine(
        delta_tracker=delta,
        large_trade_tracker=large,
        volume_profile_tracker=FakeVolumeProfile(),
    )
    first = _stamp(await engine.build_context(INSTRUMENT))
    assert isinstance(first, str)

    await asyncio.sleep(0.02)
    delta.price = None                        # leg 1 dark
    large.price = None                        # leg 2 dark
    carried = _stamp(await engine.build_context(INSTRUMENT))

    assert carried is not None                # not cleared
    assert carried == first                   # not re-stamped either


@pytest.mark.asyncio
async def test_price_unknown_with_no_prior_state_publishes_none() -> None:
    engine = _engine(price=None, trade_price=None)
    ctx = await engine.build_context(INSTRUMENT)
    assert "excursion_started_at" in ctx["volume_profile"]
    assert _stamp(ctx) is None


# ── leg-2 fallback (D1 P2 price replica) ─────────────────────────────────────


@pytest.mark.asyncio
@pytest.mark.parametrize("leg1", [None, 0.0, -1.0, "5302.0", True])
async def test_leg2_large_trade_price_still_stamps_when_leg1_is_unusable(leg1) -> None:
    """P2: the replica is delta.last_price THEN large_trades.last_seen_trade_price.

    ``_as_float`` semantics plus ``> 0`` — a None, a zero, a negative, a string
    and a bool all fall through to leg 2, exactly as ``_resolve_live_reference``
    falls through on the construction side.
    """
    engine = _engine(price=leg1, trade_price=ABOVE)
    ctx = await engine.build_context(INSTRUMENT)
    stamp = _stamp(ctx)

    assert isinstance(stamp, str)
    assert _parse(stamp) <= datetime.now(timezone.utc)


@pytest.mark.asyncio
async def test_leg1_wins_over_leg2_when_both_are_usable() -> None:
    """Precedence control: an inside leg-1 price is not overridden by leg 2."""
    engine = _engine(price=INSIDE, trade_price=ABOVE)
    ctx = await engine.build_context(INSTRUMENT)
    assert _stamp(ctx) is None


@pytest.mark.asyncio
async def test_leg2_price_drives_the_side_of_the_onset() -> None:
    """Leg 2 is a real price, not just a liveness token: below VAL is a below-side onset."""
    delta = FakeDelta(None)
    large = FakeLargeTrades(ABOVE)
    engine = ContextEngine(
        delta_tracker=delta,
        large_trade_tracker=large,
        volume_profile_tracker=FakeVolumeProfile(),
    )
    above_stamp = _stamp(await engine.build_context(INSTRUMENT))
    await asyncio.sleep(0.02)
    large.price = BELOW
    below_stamp = _stamp(await engine.build_context(INSTRUMENT))

    assert above_stamp is not None
    assert below_stamp is not None
    assert below_stamp != above_stamp


# ── excursion extreme (Q1) ───────────────────────────────────────────────────
#
# Q1 rules the fade's anchor and stop to the poke extreme. Nothing else in the
# tree publishes it: ``session_high``/``session_low`` are session-scoped and
# survive a re-entry, which is what makes them the wrong number.


@pytest.mark.asyncio
async def test_extreme_is_seeded_at_the_onset_slot() -> None:
    engine = _engine(price=ABOVE)
    assert _extreme(await engine.build_context(INSTRUMENT)) == ABOVE


@pytest.mark.asyncio
async def test_above_side_extreme_is_the_running_high() -> None:
    """Deeper slots raise it; a retrace must NOT lower it — that is the whole point.

    Mutation that must go red: publish the live price instead of the running
    max. The retrace assertion is what catches it.
    """
    delta = FakeDelta(ABOVE)
    engine = ContextEngine(
        delta_tracker=delta, volume_profile_tracker=FakeVolumeProfile()
    )
    assert _extreme(await engine.build_context(INSTRUMENT)) == ABOVE

    delta.price = ABOVE + 6.0                 # deeper poke
    assert _extreme(await engine.build_context(INSTRUMENT)) == ABOVE + 6.0

    delta.price = ABOVE + 1.0                 # retraced, still outside
    assert _extreme(await engine.build_context(INSTRUMENT)) == ABOVE + 6.0


@pytest.mark.asyncio
async def test_below_side_extreme_is_the_running_low() -> None:
    delta = FakeDelta(BELOW)
    engine = ContextEngine(
        delta_tracker=delta, volume_profile_tracker=FakeVolumeProfile()
    )
    assert _extreme(await engine.build_context(INSTRUMENT)) == BELOW

    delta.price = BELOW - 6.0
    assert _extreme(await engine.build_context(INSTRUMENT)) == BELOW - 6.0

    delta.price = BELOW - 1.0                 # retraced up, still below VAL
    assert _extreme(await engine.build_context(INSTRUMENT)) == BELOW - 6.0


@pytest.mark.asyncio
async def test_reentry_clears_the_extreme_and_a_new_excursion_reseeds_it() -> None:
    """The session fields cannot do this: they survive re-entry, the extreme must not."""
    delta = FakeDelta(ABOVE + 6.0)
    engine = ContextEngine(
        delta_tracker=delta, volume_profile_tracker=FakeVolumeProfile()
    )
    assert _extreme(await engine.build_context(INSTRUMENT)) == ABOVE + 6.0

    delta.price = INSIDE
    assert _extreme(await engine.build_context(INSTRUMENT)) is None

    delta.price = ABOVE
    assert _extreme(await engine.build_context(INSTRUMENT)) == ABOVE


@pytest.mark.asyncio
async def test_side_flip_reseeds_the_extreme_from_the_new_side() -> None:
    """A above->below flip with no inside sample: the old high must not survive.

    Mutation that must go red: carry the extreme across the flip — the below
    candidate would then anchor at a price above VAH.
    """
    delta = FakeDelta(ABOVE + 6.0)
    engine = ContextEngine(
        delta_tracker=delta, volume_profile_tracker=FakeVolumeProfile()
    )
    assert _extreme(await engine.build_context(INSTRUMENT)) == ABOVE + 6.0

    delta.price = BELOW
    assert _extreme(await engine.build_context(INSTRUMENT)) == BELOW


@pytest.mark.asyncio
async def test_price_unknown_slot_carries_the_extreme_unchanged() -> None:
    """Same carry branch as the stamp: a dark tick window is not a retrace."""
    delta = FakeDelta(ABOVE + 6.0)
    large = FakeLargeTrades(None)
    engine = ContextEngine(
        delta_tracker=delta,
        large_trade_tracker=large,
        volume_profile_tracker=FakeVolumeProfile(),
    )
    assert _extreme(await engine.build_context(INSTRUMENT)) == ABOVE + 6.0

    delta.price = None
    assert _extreme(await engine.build_context(INSTRUMENT)) == ABOVE + 6.0


@pytest.mark.asyncio
async def test_side_is_published_with_the_run_and_cleared_with_it() -> None:
    """The extreme is not self-describing; the side is what makes it checkable.

    Mutation that must go red: publish the side of the LIVE price instead of the
    run's side. The carry assertion is what separates them, because a carried
    slot has no live price at all.
    """
    delta = FakeDelta(ABOVE)
    large = FakeLargeTrades(None)
    engine = ContextEngine(
        delta_tracker=delta,
        large_trade_tracker=large,
        volume_profile_tracker=FakeVolumeProfile(),
    )
    ctx = await engine.build_context(INSTRUMENT)
    assert ctx["volume_profile"]["excursion_side"] == "above"

    delta.price = None                          # dark slot: the run carries
    assert (await engine.build_context(INSTRUMENT))["volume_profile"][
        "excursion_side"
    ] == "above"

    delta.price = BELOW                         # flip: the run is now below
    assert (await engine.build_context(INSTRUMENT))["volume_profile"][
        "excursion_side"
    ] == "below"

    delta.price = INSIDE                        # re-entry: no run, no side
    assert (await engine.build_context(INSTRUMENT))["volume_profile"][
        "excursion_side"
    ] is None


@pytest.mark.asyncio
async def test_null_value_area_publishes_a_null_extreme() -> None:
    engine = _engine(price=ABOVE, vp=FakeVolumeProfile(vah=None, val=None))
    ctx = await engine.build_context(INSTRUMENT)
    assert "excursion_extreme" in ctx["volume_profile"]
    assert _extreme(ctx) is None


# ── the daily session reset (2026-08-05) ───────────────────────────────────────


async def _fade_after_a_reset(*, rebuild_prints: int, rebuild_span_s: float):
    """Drive one excursion, reset the profile, and re-open on the other side.

    Real ``VolumeProfileTracker``, real ``ContextEngine``, real
    ``build_construction_menu``. The two knobs describe the REBUILT profile:
    how many prints drew it and over how much wall clock. Everything else is
    identical between calls, so they are the only things that can explain a
    difference in the menu.
    """
    now = datetime.now(timezone.utc)
    tracker = VolumeProfileTracker(bin_size=0.25)

    def feed(price, vol, side, ts):
        tracker.on_trade(TradeEvent(
            instrument=INSTRUMENT, exchange_timestamp=ts,
            price=price, volume=vol, side=side,
        ))

    def session(base, count, span_s, ends_at):
        """``count`` evenly weighted prints in half-point steps up from ``base``,
        evenly spread across ``span_s`` and finishing at ``ends_at``. Twenty-five
        of them draw an 8.5-wide value area, which is a normal ES shape and
        clears every product's width floor; three draw a degenerate one."""
        for i in range(count):
            offset = span_s * (i / (count - 1)) if count > 1 else span_s
            feed(base + 0.5 * i, 50, Side.BUY if i % 2 else Side.SELL,
                 ends_at - timedelta(seconds=span_s - offset))

    # A full session under the boundary: 25 prints across six hours.
    session(5290.0, 25, 6 * 3600, now - timedelta(hours=1))

    settled = tracker.get_state(INSTRUMENT)
    vah = settled["value_area_high"]
    delta = FakeDelta(vah + 3.0)
    engine = ContextEngine(delta_tracker=delta, volume_profile_tracker=tracker)

    await engine.build_context(INSTRUMENT)          # seeds the extreme at the poke
    delta.price = vah + 2.0                          # 4 ticks of retrace
    before = C.build_construction_menu(
        await engine.build_context(INSTRUMENT), datetime.now(timezone.utc), _es()
    )

    # ── the 22:00 UTC reset, exactly as ``main.py`` performs it ─────────────
    tracker.reset_session()

    # The new session's prints, starting at the price the market is already at
    # and stepping up from it, so the rebuilt value area lands ABOVE the price
    # the below-side run then opens from.
    session(vah + 1.50, rebuild_prints, rebuild_span_s, now)

    rebuilt = tracker.get_state(INSTRUMENT)
    # A below-side run: the extreme is the LOW, so it is seeded first and the
    # retrace is price coming back UP off it, still under the rebuilt VAL.
    delta.price = rebuilt["value_area_low"] - 1.25   # opens the run, seeds the low
    await engine.build_context(INSTRUMENT)
    delta.price = rebuilt["value_area_low"] - 0.25   # 4 ticks of retrace off it
    after = C.build_construction_menu(
        await engine.build_context(INSTRUMENT), datetime.now(timezone.utc), _es()
    )
    return before, after, rebuilt


def _fades(menu):
    return [c for c in menu.candidates if c.scenario == "VALUE_EXCURSION_FADE"]


@pytest.mark.asyncio
async def test_the_value_area_rebuilt_after_a_session_reset_proposes_nothing() -> None:
    """The reset re-anchors "value" under the current price, at three prints.

    Measured before the gate existed: a handful of prints produced a 1.00-wide
    value area, and the price that had just traded through it read as a
    below-side excursion at confidence 1.0 (``confidence = 1.0 if width <= 0``,
    and depth over a near-zero width otherwise). That is a full-confidence fade
    anchored on a boundary drawn by three trades.

    Three arms, because the defect has two independent causes and the first
    version of this test only closed one of them. The SECOND arm is the one the
    2026-08-05 review found: three prints spread over 700 seconds clear the
    elapsed floor while drawing exactly the same degenerate band, so an
    elapsed-only gate lets the defect straight back through. That arm was this
    test's positive control until the review showed the control was itself an
    instance of what the test claims to stop.

    The real control is arm three: the SAME sequence with the rebuilt profile
    drawn by a full session's prints. It proposes. So the decline is the
    profile's maturity and not the reset, the side flip, the retrace or the
    geometry.
    """
    before, young, rebuilt = await _fade_after_a_reset(
        rebuild_prints=3, rebuild_span_s=120.0,
    )

    # Control 1: the trigger was working before the reset.
    assert _fades(before)
    # Control 2: the rebuilt value area really is the degenerate shape.
    assert rebuilt["value_area_high"] - rebuilt["value_area_low"] <= 1.0
    assert young.status == "MENU_OK"
    assert _fades(young) == []

    # Arm 2: the elapsed floor is satisfied and the band is still three prints.
    _, aged, aged_rebuilt = await _fade_after_a_reset(
        rebuild_prints=3, rebuild_span_s=700.0,
    )
    assert aged_rebuilt["value_area_high"] - aged_rebuilt["value_area_low"] <= 1.0
    assert aged.status == "MENU_OK"
    assert _fades(aged) == []

    # Arm 3: a genuinely rebuilt session. This is the positive control.
    _, mature, mature_rebuilt = await _fade_after_a_reset(
        rebuild_prints=25, rebuild_span_s=6 * 3600,
    )
    width = mature_rebuilt["value_area_high"] - mature_rebuilt["value_area_low"]
    assert width >= _es().entry_anchor_max_ticks * _es().tick
    assert [c.scenario for c in _fades(mature)] == ["VALUE_EXCURSION_FADE"]
