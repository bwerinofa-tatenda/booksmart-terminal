"""``volume_profile.excursion_started_at``, the D1 onset producer, spec pins.

Design authority: ``docs/value-area-trigger-spec.md`` (Q2b: the candidate
timestamp is the first slot the *per-side* condition of §1 became true) plus the
build sheet's D1 closure and its two amendments: side-aware state, and CARRY on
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
from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.core.types import Side, TradeEvent
from booksmart.indicators.volume_profile.config import VolumeProfileConfig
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
    """``delta_tracker.get_state``, price leg 1 of the replica."""

    def __init__(self, price: float | None) -> None:
        self.price = price

    def get_state(self, instrument: str) -> dict:
        return {"last_price": self.price}


class FakeLargeTrades:
    """``large_trade_tracker.get_state``, price leg 2 of the replica."""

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

    The reference is captured straight off the real ``VolumeProfileTracker``,
    the dict production publishes at the volume_profile site, before the engine
    ever runs, so it cannot have been shaped by the producer.

    Nine prints, one per bin, because ``min_occupied_bins`` defaults to 8 and a
    profile under the floor publishes no value area for the excursion to open
    outside of. The count is the only thing that changed here.
    """
    tracker = VolumeProfileTracker(bin_size=0.25)
    ts = datetime(2026, 8, 3, 14, 0, tzinfo=timezone.utc)
    for price, vol, side in (
        (5294.00, 40, Side.BUY), (5294.25, 90, Side.SELL),
        (5294.50, 30, Side.BUY), (5294.75, 45, Side.SELL),
        (5295.00, 120, Side.BUY), (5295.25, 35, Side.BUY),
        (5295.50, 25, Side.SELL), (5295.75, 55, Side.SELL),
        (5296.00, 60, Side.BUY),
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

    ``_as_float`` semantics plus ``> 0``: a None, a zero, a negative, a string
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
    """Deeper slots raise it; a retrace must NOT lower it; that is the whole point.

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

    Mutation that must go red: carry the extreme across the flip; the below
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


_PRODUCT_ROWS = {
    "ES": {"tick": 0.25, "level_grid_ticks": 16, "min_t1_ticks": 10,
           "front_run_ticks": 1, "strong_front_run_ticks": 2, "block_min_size": 2000},
    "GC": {"tick": 0.10, "level_grid_ticks": 20, "min_t1_ticks": 30,
           "front_run_ticks": 2, "strong_front_run_ticks": 3, "block_min_size": 20},
    "NQ": {"tick": 0.25, "level_grid_ticks": 60, "min_t1_ticks": 75,
           "front_run_ticks": 4, "strong_front_run_ticks": 6, "block_min_size": 50},
}


def _params(product: str) -> C.ConstructionParams:
    return C.construction_params_for_product(product, **_PRODUCT_ROWS[product])


def _production_bin(product: str) -> float:
    """The bin size ``main.py`` actually builds the tracker with.

    ``main.py:1933`` uses ``VolumeProfileTracker.from_heatmap_config``, and
    ``tracker.py:77`` is ``bin_size = cluster_ticks * tick_size``. ``main.py:2576``
    feeds the SAME ``cluster_ticks`` in as ``level_grid_ticks``, which
    ``construction_params_for_product`` rejects unless it equals
    ``entry_anchor_max_ticks`` (``construction.py:207``). So the production bin is
    ES 4.00, GC 2.00, NQ 15.00.

    This helper used to hardcode 0.25, a SIXTEENTH of the production ES bin, which
    is why the test certifying the maturity fix never exercised the geometry the
    fix has to hold in. Found by the 2026-08-05 council.
    """
    row = _PRODUCT_ROWS[product]
    return row["level_grid_ticks"] * row["tick"]


def _production_floor(product: str) -> int:
    """``volume_profile.min_occupied_bins`` from the template that resolves.

    ES and NQ resolve ``{es,nq}-draft.yaml``; GC resolves ``gc-default.yaml``.
    ``test_each_product_template_resolves_its_own_floor`` in the tracker suite
    pins these three numbers against those files, so a drift there fails there
    rather than quietly re-tuning this suite.
    """
    return {"ES": 5, "GC": 8, "NQ": 6}[product]


async def _fade_after_a_reset(
    *,
    product: str,
    rebuild_bins: int,
    rebuild_span_s: float,
    rebuild_poc_lots: int = 50,
):
    """Drive one excursion, reset the profile, and re-open on the other side.

    Real ``VolumeProfileTracker`` at the PRODUCTION bin size AND the production
    participation floor, real ``ContextEngine``, real ``build_construction_menu``.
    The three knobs describe the REBUILT profile: how many distinct bins its
    prints occupy, over how much wall clock, and how much volume sits in the
    first of those bins. Everything else is identical between calls, so they are
    the only things that can explain a difference in the menu.
    """
    now = datetime.now(timezone.utc)
    params = _params(product)
    step = _production_bin(product)
    tracker = VolumeProfileTracker(
        bin_size=step,
        config=VolumeProfileConfig(min_occupied_bins=_production_floor(product)),
    )

    def feed(price, vol, side, ts):
        tracker.on_trade(TradeEvent(
            instrument=INSTRUMENT, exchange_timestamp=ts,
            price=price, volume=vol, side=side,
        ))

    def session(base, bins, span_s, ends_at, poc_lots=50):
        """``bins`` prints, one per bin, stepping up from ``base`` and evenly
        spread across ``span_s``.

        ``base`` is snapped onto the bin grid first. ``tracker._round_to_bin`` is
        ``round(price / bin_size)``, and Python rounds a halfway case to even, so
        a base sitting half a bin off the grid collapses the prints into PAIRS:
        thirteen ES prints stepping 4.00 from 5290.0 occupied SEVEN bins, not
        thirteen. Harmless while nothing counted bins, and the reason a "thirteen
        bin" arm slipped under an eight bin floor the moment one existed.

        Thirteen evenly weighted bins draw a value area several bins wide, which
        is a normal shape and clears both floors. One bin draws the band a
        session reset leaves behind. ``poc_lots`` far above the rest draws the
        degenerate band a single dominant print leaves behind at any bin count.
        """
        base = round(base / step) * step
        for i in range(bins):
            offset = span_s * (i / (bins - 1)) if bins > 1 else span_s
            feed(base + step * i, poc_lots if i == 0 else 50,
                 Side.BUY if i % 2 else Side.SELL,
                 ends_at - timedelta(seconds=span_s - offset))

    # A full session under the boundary: 13 bins across six hours.
    session(5290.0, 13, 6 * 3600, now - timedelta(hours=1))

    settled = tracker.get_state(INSTRUMENT)
    vah = settled["value_area_high"]
    retrace = 2 * params.entry_live_tolerance_ticks * params.tick
    delta = FakeDelta(vah + 2 * retrace)
    engine = ContextEngine(delta_tracker=delta, volume_profile_tracker=tracker)

    await engine.build_context(INSTRUMENT)          # seeds the extreme at the poke
    delta.price = vah + retrace
    before = C.build_construction_menu(
        await engine.build_context(INSTRUMENT), datetime.now(timezone.utc), params
    )

    # ── the 22:00 UTC reset, exactly as ``main.py`` performs it ─────────────
    tracker.reset_session()

    # The new session's prints, starting at the price the market is already at
    # and stepping up from it, so the rebuilt value area lands ABOVE the price
    # the below-side run then opens from.
    rebuild_base = vah + retrace
    session(rebuild_base, rebuild_bins, rebuild_span_s, now, poc_lots=rebuild_poc_lots)

    rebuilt = tracker.get_state(INSTRUMENT)
    # A below-side run: the extreme is the LOW, so it is seeded first and the
    # retrace is price coming back UP off it, still under the rebuilt VAL.
    # Under the participation floor there is no VAL to open a run beneath, so the
    # run opens beneath the rebuild's own base instead. The arm asserting that
    # case claims nothing is proposed WHEREVER the price is, so the anchor it
    # measures from only has to be on the correct side of the rebuilt prints.
    val = rebuilt["value_area_low"]
    anchor = val if val is not None else rebuild_base
    delta.price = anchor - 2 * retrace                # opens the run, seeds the low
    await engine.build_context(INSTRUMENT)
    delta.price = anchor - retrace                    # a clean retrace off it
    after = C.build_construction_menu(
        await engine.build_context(INSTRUMENT), datetime.now(timezone.utc), params
    )
    return before, after, rebuilt, params


def _fades(menu):
    return [c for c in menu.candidates if c.scenario == "VALUE_EXCURSION_FADE"]


@pytest.mark.parametrize("product", ["ES", "GC", "NQ"])
@pytest.mark.asyncio
async def test_the_value_area_rebuilt_after_a_session_reset_proposes_nothing(product) -> None:
    """The reset re-anchors "value" under the current price, at a handful of prints.

    Measured before either floor existed: a handful of prints produced a
    1.00-wide value area, and the price that had just traded through it read as
    a below-side excursion at confidence 1.0. A full-confidence fade anchored on
    a boundary drawn by three trades.

    Four arms, each isolating ONE thing, all at the production bin size and the
    product's own participation floor:

    1. Wide enough, too young. Thirteen bins over 120 seconds: both the width
       and the participation floors are satisfied and only the span floor can
       decline it.
    2. Old enough, one bin. A six-hour span across a single bin: the span floor
       is satisfied and the PARTICIPATION floor declines it, at the producer,
       before the menu is ever offered a band to measure.
    3. Old enough, thirteen bins, one of them dominant. Participation and span
       are both satisfied and only the WIDTH floor can decline it. This is the
       arm that keeps the width floor honest: a 70% band can close on a single
       bin at any bin count, so the participation floor does not subsume it.
    4. A genuinely rebuilt session, thirteen bins over six hours, evenly
       weighted. It proposes.

    Arm 2 used to be three prints spread over 700 seconds, asserted to decline.
    At the test grid of 0.25 that was true; at the production ES bin of 4.00
    those same prints straddle TWO bins, cleared both floors of the day and were
    OFFERED. The test certifying the fix was the one place the fix did not hold.
    That gap is what the participation floor closed;
    ``test_two_occupied_bins_no_longer_reach_the_live_stop_seam`` below pins the
    closure at the seam it used to reach.
    """
    before, young, rebuilt, params = await _fade_after_a_reset(
        product=product, rebuild_bins=13, rebuild_span_s=120.0,
    )
    floor = params.entry_anchor_max_ticks * params.tick

    # Control 1: the trigger was working before the reset.
    assert _fades(before)
    # Control 2: the young band is WIDE, so only the span floor can be declining.
    assert rebuilt["value_area_high"] - rebuilt["value_area_low"] >= floor
    assert young.status == "MENU_OK"
    assert _fades(young) == []

    # Arm 2: six hours of span across a single bin. The participation floor
    # bites first, and it bites at the producer: with one occupied bin the 70%
    # boundary can take exactly one value, so no band is published at all.
    _, thin, thin_rebuilt, _ = await _fade_after_a_reset(
        product=product, rebuild_bins=1, rebuild_span_s=6 * 3600,
    )
    assert thin_rebuilt["value_area_low"] is None
    assert thin_rebuilt["value_area_high"] is None
    assert thin.status == "MENU_OK"
    assert _fades(thin) == []

    # Arm 3: participation and span both satisfied, band still degenerate.
    # Thirteen bins over six hours, the first holding 40x the rest, so the 70%
    # band closes on that one bin and the WIDTH floor is all that is left to
    # decline it. Deleting the width floor as redundant would pass arms 1, 2
    # and 4 and fail here.
    _, flat, flat_rebuilt, _ = await _fade_after_a_reset(
        product=product, rebuild_bins=13, rebuild_span_s=6 * 3600,
        rebuild_poc_lots=2000,
    )
    assert flat_rebuilt["value_area_high"] - flat_rebuilt["value_area_low"] < floor
    assert flat.status == "MENU_OK"
    assert _fades(flat) == []

    # Arm 4: a genuinely rebuilt session. This is the positive control, and it
    # is a real one: thirteen occupied bins evenly weighted, not three prints
    # with a long gap.
    _, mature, mature_rebuilt, _ = await _fade_after_a_reset(
        product=product, rebuild_bins=13, rebuild_span_s=6 * 3600,
    )
    assert mature_rebuilt["value_area_high"] - mature_rebuilt["value_area_low"] >= floor
    assert [c.scenario for c in _fades(mature)] == ["VALUE_EXCURSION_FADE"]


@pytest.mark.asyncio
async def test_two_occupied_bins_no_longer_reach_the_live_stop_seam() -> None:
    """The gap the width floor left open, closed at the producer.

    The width floor is ``entry_anchor_max_ticks * tick``, and that is exactly one
    volume-profile bin: ``construction_params_for_product`` raises unless
    ``level_grid_ticks == entry_anchor_max_ticks`` (``construction.py:207``),
    ``main.py:2576`` passes ``cluster_ticks`` in as ``level_grid_ticks``, and
    ``tracker.py:77`` builds the profile with ``cluster_ticks * tick_size``. So
    the width floor says "at least two occupied bins" and nothing about
    participation.

    Three one-lot prints landing in two adjacent bins therefore cleared BOTH
    floors and handed a live ``required_stop`` to ``plan_trade_geometry``, where
    recipe stops outrank every structural and ATR stop. Found by the 2026-08-05
    council after the width floor shipped, and recorded here as an executable
    characterization pin whose docstring said it must go red when the decision
    landed.

    It landed. ``tasks/va-trigger-state-2026-08-05.md`` measured occupied-bin
    count as the discriminating quantity and ruled ES 5, GC 8, NQ 6. Two bins is
    under every one of them, so the producer now publishes no band and the same
    three prints reach nothing. This test replaces the pin: same prints, same
    real tracker, engine, menu and orchestrator, opposite assertion.
    """
    params = _params("ES")
    step = _production_bin("ES")
    assert step == params.entry_anchor_max_ticks * params.tick == 4.0

    now = datetime.now(timezone.utc)
    tracker = VolumeProfileTracker(
        bin_size=step,
        config=VolumeProfileConfig(min_occupied_bins=_production_floor("ES")),
    )
    for i, price in enumerate((5300.0, 5302.0, 5304.0)):     # two bins, one lot each
        tracker.on_trade(TradeEvent(
            instrument=INSTRUMENT, exchange_timestamp=now - timedelta(seconds=700 - i * 350),
            price=price, volume=1, side=Side.BUY if i % 2 else Side.SELL,
        ))

    state = tracker.get_state(INSTRUMENT)
    assert len(tracker._bins) == 2                # the shape that used to get through
    assert state["value_area_low"] is None        # ... now has no band to be faded
    assert state["value_area_high"] is None
    assert state["poc"] is None
    # The observations are NOT gated: a max, a min and a sum are honest at two
    # bins, and only the estimates drawn from them are withheld.
    assert state["total_volume"] == 3
    assert (state["session_low"], state["session_high"]) == (5300.0, 5304.0)

    # Price walks the same path the gap was reproduced on, measured off the band
    # that used to be published: VAL was the lower of the two bins.
    delta = FakeDelta(5300.0 - 3 * params.tick)
    engine = ContextEngine(delta_tracker=delta, volume_profile_tracker=tracker)
    await engine.build_context(INSTRUMENT)              # would seed the extreme
    delta.price = 5300.0 - params.tick                 # retrace back up off it
    ctx = await engine.build_context(INSTRUMENT)

    menu = C.build_construction_menu(ctx, datetime.now(timezone.utc), params)
    assert _fades(menu) == []

    stops = AIOrchestrator._recipe_stops(None, ctx, "LONG", params)
    assert stops == (), "no degenerate stop reaches the live seam"
