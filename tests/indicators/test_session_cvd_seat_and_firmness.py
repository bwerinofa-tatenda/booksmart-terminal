"""The day-anchored CVD gets a seat (DLT.2) and every window reports firmness (DLT.3).

Two facts the tracker already computes and the decision path cannot see.

**DLT.2.** ``_full_session_cvd`` accumulates all day and survives the killzone
boundary that resets ``_session_cvd``, but it never leaves the tracker except on
the ``DeltaUpdate`` event, which goes to the websocket. ``get_state`` does not
carry it, so it is absent from ``context["delta"]`` and therefore from the prompt
and from every classifier. What the prompt DOES carry, labelled "Session CVD", is
the killzone-scoped one, which resets four times a day. That is the double count
Q-DLT.2 rejected: it measures roughly what the rolling windows already measure.

**DLT.3.** Each window carries ``delta`` and ``returns_points`` side by side, and
``_format_reward_check`` reduces the pair to which side of a floor it landed on.
The ratio itself is never reported, so the same 800 lots that move gold four
points in Asia and one point into a New York wall read identically once the
verdict is stamped.

P1 adds and never rewires, so the arms that must stay green through the change
are as load-bearing as the red ones: the existing ``session_cvd`` value, its
rendered line, and every field already on a window row.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from booksmart.ai.prompt_builder import PromptBuilder
from booksmart.core.event_bus import EventBus
from booksmart.core.types import DeltaUpdate, Side, TradeEvent
from booksmart.indicators.delta.tracker import TIMEFRAMES, DeltaTracker

_BASE_TS = datetime(2026, 4, 14, 12, 0, 0, tzinfo=timezone.utc)


class _FakeProvider:
    """Duck-typed returns provider, keyed by window seconds. Same shape the
    price-regime tests use."""

    def __init__(self, by_window: dict[int, dict[str, float] | None]) -> None:
        self._by_window = by_window

    def get_returns(self, window_seconds: int, *, now_epoch: int | None = None):
        return self._by_window.get(window_seconds)


def _trade(side: Side, volume: int, ts: datetime) -> TradeEvent:
    return TradeEvent(
        instrument="GCM6", exchange_timestamp=ts, price=2000.0, volume=volume, side=side,
    )


# 5m carries a plain read, 15m a divergent one, 30m an exactly flat window and 1h
# no bar coverage at all. The rest of the ladder is silent, which is the shape a
# cold window really has.
_RETURNS = {
    TIMEFRAMES["5m"]: {"returns_points": 3.0, "returns_pct": 0.15},
    TIMEFRAMES["15m"]: {"returns_points": -2.0, "returns_pct": -0.1},
    TIMEFRAMES["30m"]: {"returns_points": 0.0, "returns_pct": 0.0},
}


async def _fed(**kwargs) -> DeltaTracker:
    """A tracker holding +800 of delta: 802 bought, then 2 sold a second later so
    the first bucket flushes into the deques."""
    tracker = DeltaTracker(event_bus=EventBus(), **kwargs)
    await tracker.on_trade(_trade(Side.BUY, 802, _BASE_TS))
    await tracker.on_trade(_trade(Side.SELL, 2, _BASE_TS + timedelta(seconds=1)))
    return tracker


# ── DLT.2: the day-anchored CVD gets a seat ──────────────────────────────────


async def test_get_state_carries_the_day_anchored_cvd():
    state = (await _fed()).get_state("GCM6")
    assert state["full_session_cvd"] == 800


async def test_a_killzone_reset_leaves_the_day_cvd_standing():
    """The whole reason the day-anchored one is the answer. A killzone reset
    erases exactly the accumulation the input exists to carry, so after one the
    two numbers must disagree."""
    tracker = await _fed()
    tracker.reset_session_cvd("LONDON")
    state = tracker.get_state("GCM6")
    assert state["session_cvd"] == 0
    assert state["full_session_cvd"] == 800


async def test_the_day_reset_clears_it():
    """Day-anchored means anchored to something. `main.py` calls this once a day
    at the Sydney open."""
    tracker = await _fed()
    tracker.reset_full_session_cvd()
    assert tracker.get_state("GCM6")["full_session_cvd"] == 0


async def test_the_prompt_renders_both_cvds_and_distinguishes_them():
    """Two numbers named "session" would be worse than one. The rendered lines
    have to say which anchor each carries."""
    tracker = await _fed()
    tracker.reset_session_cvd("LONDON")
    context = {
        "timestamp": "2026-04-14T12:00:00Z",
        "session": "US",
        "delta": tracker.get_state("GCM6"),
    }
    _, user = PromptBuilder().build_signal_prompt(context, macro_brief="Macro brief.")
    assert "- Session CVD: +0\n" in user
    assert "+800" in user
    day_line = [ln for ln in user.splitlines() if "+800" in ln and "CVD" in ln]
    assert len(day_line) == 1, user
    assert "day" in day_line[0].lower()


async def test_the_existing_session_cvd_line_is_untouched():
    """P1 adds, never rewires. The killzone line keeps its exact label and value,
    because a prompt the model has been reading for months is a consumer."""
    tracker = await _fed()
    context = {
        "timestamp": "2026-04-14T12:00:00Z",
        "session": "US",
        "delta": tracker.get_state("GCM6"),
    }
    _, user = PromptBuilder().build_signal_prompt(context, macro_brief="Macro brief.")
    assert "- Session CVD: +800\n" in user


# ── DLT.3: firmness on the window row ────────────────────────────────────────


async def test_a_window_reports_delta_per_point():
    """800 lots against 3.00 points is 266.67 lots per point. The value is
    asserted exactly rather than as a band: a band pins the direction of the
    ratio and nothing about its resolution, and this number's whole job is to be
    compared against the same window in another session."""
    tfs = (await _fed(returns_provider=_FakeProvider(_RETURNS))).get_state("GCM6")["timeframes"]
    assert tfs["5m"]["firmness"] == 266.67


async def test_firmness_is_unsigned_so_a_divergent_window_still_has_one():
    """Sign is already carried twice over, by `delta` and by the reward check's
    DIVERGENT verdict. What firmness adds is the magnitude, and delta spent
    moving price the wrong way is exactly as firm as delta spent moving it the
    right way."""
    tfs = (await _fed(returns_provider=_FakeProvider(_RETURNS))).get_state("GCM6")["timeframes"]
    assert tfs["15m"]["firmness"] == 400.0


async def test_selling_is_exactly_as_firm_as_buying():
    """Unsigned means unsigned on BOTH sides of the ratio. The divergent arm
    above only varies the denominator's sign, so on its own it leaves the
    numerator free to carry a sign that would flip every short read negative."""
    tracker = DeltaTracker(
        event_bus=EventBus(), returns_provider=_FakeProvider(_RETURNS)
    )
    await tracker.on_trade(_trade(Side.SELL, 802, _BASE_TS))
    await tracker.on_trade(_trade(Side.BUY, 2, _BASE_TS + timedelta(seconds=1)))
    row = tracker.get_state("GCM6")["timeframes"]["5m"]
    assert row["delta"] == -800
    assert row["firmness"] == 266.67


async def test_the_emitted_update_carries_a_settled_firmness():
    """``get_state`` merges the in-flight bucket and recomputes firmness there.
    ``_emit_delta_update`` does not merge, because it fires from inside the flush
    with the bucket already in the deques, so the row build is the ONLY thing
    that sets firmness on the wire. Without this arm that call site is pinned
    only for the zero case, where delta and buy volume happen to agree."""
    events: list = []
    bus = EventBus()
    bus.subscribe(DeltaUpdate, events.append)
    tracker = DeltaTracker(event_bus=bus, returns_provider=_FakeProvider(_RETURNS))
    await tracker.on_trade(_trade(Side.BUY, 802, _BASE_TS))
    await tracker.on_trade(_trade(Side.SELL, 2, _BASE_TS + timedelta(seconds=1)))
    # The third trade rolls the second again, which flushes the 2-lot sell and
    # emits a snapshot with nothing left in flight.
    await tracker.on_trade(_trade(Side.BUY, 1, _BASE_TS + timedelta(seconds=2)))
    row = events[-1].timeframes["5m"]
    assert row["delta"] == 800
    assert row["buy_volume"] == 802
    assert row["firmness"] == 266.67


async def test_a_window_with_no_flow_at_all_is_zero_firm_not_unknown():
    """The None comes from the denominator, never the numerator. Price that moved
    three points on no net delta is a real and readable answer: nobody had to
    spend anything to get it. Reporting that as "no read" would hide the one
    shape the ratio exists to expose.

    This is also the arm that reaches the row build with the in-flight merge
    skipped, because an empty bucket has nothing to merge."""
    tracker = DeltaTracker(event_bus=EventBus(), returns_provider=_FakeProvider(_RETURNS))
    tfs = tracker.get_state("GCM6")["timeframes"]
    assert tfs["5m"]["delta"] == 0
    assert tfs["5m"]["firmness"] == 0.0
    assert tfs["1h"]["firmness"] is None


async def test_a_flat_window_has_no_firmness():
    """An exactly flat window is the one the reward check calls UNREWARDED, so it
    is a real shape and not a defensive branch. Lots per zero points is not a
    large number, it is no number."""
    tfs = (await _fed(returns_provider=_FakeProvider(_RETURNS))).get_state("GCM6")["timeframes"]
    assert tfs["30m"]["returns_points"] == 0.0
    assert tfs["30m"]["firmness"] is None


async def test_a_window_with_no_bar_coverage_has_no_firmness():
    """None is not zero. The spec forbids conflating "no read" with "flat", which
    is the same rule `_format_reward_check` follows when it skips the window."""
    tfs = (await _fed(returns_provider=_FakeProvider(_RETURNS))).get_state("GCM6")["timeframes"]
    assert tfs["1h"]["returns_points"] is None
    assert tfs["1h"]["firmness"] is None


async def test_a_tracker_with_no_returns_provider_still_reports_the_key():
    """Every window row carries the field, so a consumer reads one shape. A key
    that appears only when a provider is wired is a key every reader has to
    guard."""
    tfs = (await _fed()).get_state("GCM6")["timeframes"]
    for name in TIMEFRAMES:
        assert tfs[name]["firmness"] is None, name


async def test_the_returns_only_rows_carry_no_firmness_key():
    """12h and 24h have no delta at all, because per-trade aggressor sign is not
    recoverable from bars. A firmness there could only be fabricated."""
    tracker = await _fed(
        returns_provider=_FakeProvider(_RETURNS), price_regime_enabled=True
    )
    tfs = tracker.get_state("GCM6")["timeframes"]
    assert "firmness" not in tfs["12h"]
    assert "firmness" not in tfs["24h"]


async def test_every_field_already_on_a_row_keeps_its_value():
    """The other half of P1 adds, never rewires, and the half a mutation cannot
    reach from the new arms above."""
    tfs = (await _fed(returns_provider=_FakeProvider(_RETURNS))).get_state("GCM6")["timeframes"]
    row = tfs["5m"]
    assert row["delta"] == 800
    assert row["buy_volume"] == 802
    assert row["sell_volume"] == 2
    assert row["returns_points"] == 3.0
    assert row["returns_pct"] == 0.15
    assert row["window_seconds"] == 300
    # 300s falls in the 60..1800 band, so SESSION, not a scalp label.
    assert row["signal_horizon"] == "SESSION"
