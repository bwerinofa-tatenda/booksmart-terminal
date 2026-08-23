"""Per-level fizzle base rate (ABS.3).

The detector already counts bursts that died, but ``_fizzle_counts`` is keyed by
REASON and pooled across the whole book, so nothing could answer the question the
AI context needs: how many one-sided bursts died at THIS level before the one
being reported.

Half these arms pin what does NOT go into it, because the counter earns its place
only by surfacing the INVISIBLE half of the level's history. Every other outcome
already reaches the reader as an event, so a count that swept them in would show
those twice and leave the silent deaths at one apiece. A balanced burst was never
an absorption attempt, and a burst that lost the BBO is our own blindness; a
denominator mixing either of those in is not a base rate.
"""

import asyncio
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from booksmart.core.event_bus import EventBus
from booksmart.core.types import AbsorptionEvent, Side, TradeEvent
from booksmart.indicators.absorption.config import AbsorptionConfig
from booksmart.indicators.absorption.detector import AbsorptionDetector

_BASE_TS = datetime(2026, 5, 15, 8, 0, tzinfo=timezone.utc)
_LEVEL = 3350.0
_OTHER = 3360.0
_FLUSH = 3900.0  # far enough away that the finalising trade never accumulates here


def _trade(side: Side, volume: int, ts: datetime, price: float) -> TradeEvent:
    return TradeEvent(
        instrument="GCM6",
        exchange_timestamp=ts,
        price=price,
        volume=volume,
        side=side,
    )


class _StubOrderBook:
    def __init__(self, mid: float | None = _LEVEL, level_volume: int = 100) -> None:
        self.mid = mid
        self.level_volume = level_volume

    def get_bbo(self):
        if self.mid is None:
            return None
        return SimpleNamespace(bid=self.mid - 0.05, ask=self.mid + 0.05)

    def get_level_volume(self, price: float, side: str) -> int:
        return self.level_volume


def _detector() -> tuple[AbsorptionDetector, _StubOrderBook, list[AbsorptionEvent]]:
    bus = EventBus()
    received: list[AbsorptionEvent] = []
    bus.subscribe(AbsorptionEvent, received.append)
    cfg = AbsorptionConfig(
        trigger_volume=50,
        confirmation_window_ms=1000,
        cooldown_ms=0,
        hold_band_ticks=3.0,
        break_band_ticks=5.0,
        min_one_sided_ratio=0.60,
        sweep_min_volume=10_000,
        tick_size=0.10,
    )
    book = _StubOrderBook()
    return AbsorptionDetector(bus, cfg, order_book=book), book, received


async def _burst(
    detector: AbsorptionDetector,
    book: _StubOrderBook,
    *,
    price: float,
    end_mid: float | None,
    ts: datetime,
    side: Side = Side.BUY,
    volume: int = 60,
):
    """Drive one trigger-to-finalise burst at ``price``, ending with the mid at ``end_mid``.

    The finalising trade sits 2s past a 1s confirmation window and away from the
    level, so every resolution runs through the deadline scan rather than the
    intra-window impact scan. ``end_mid`` alone decides the outcome:
    ``price`` holds, +0.4 fizzles in-band, -0.7 is an adverse break (REJECTED),
    +0.7 is a favourable one (one-sided sweep), and None removes the BBO.
    """
    book.mid = price
    await detector.on_trade(_trade(side, volume, ts, price=price))
    book.mid = end_mid
    event = await detector.on_trade(_trade(side, 1, ts + timedelta(seconds=2), price=_FLUSH))
    await asyncio.sleep(0)
    return event


def _ts(i: int) -> datetime:
    return _BASE_TS + timedelta(seconds=10 * i)


@pytest.mark.asyncio
async def test_a_level_with_no_history_reports_zero_prior_failures():
    """The first burst at a level has nothing behind it, and says so."""
    detector, book, _ = _detector()

    event = await _burst(detector, book, price=_LEVEL, end_mid=_LEVEL, ts=_ts(0))

    assert event is not None
    assert event.outcome == "HELD"
    assert event.prior_fizzles_at_level == 0


@pytest.mark.asyncio
async def test_failures_at_a_level_accumulate_into_the_next_held_event():
    """Three bursts die at the level; the fourth holds and carries the base rate."""
    detector, book, _ = _detector()

    for i in range(3):
        fizzled = await _burst(detector, book, price=_LEVEL, end_mid=_LEVEL + 0.4, ts=_ts(i))
        assert fizzled is None  # in-band-no-hold emits nothing

    event = await _burst(detector, book, price=_LEVEL, end_mid=_LEVEL, ts=_ts(3))

    assert event is not None
    assert event.outcome == "HELD"
    assert event.prior_fizzles_at_level == 3


@pytest.mark.asyncio
async def test_failures_at_another_level_are_not_counted():
    """The count is PER LEVEL.

    This is the arm that separates the new counter from the existing
    ``_fizzle_counts``, which is keyed by reason and pooled across the book: a
    pooled counter would report 3 here.
    """
    detector, book, _ = _detector()

    for i in range(3):
        await _burst(detector, book, price=_OTHER, end_mid=_OTHER + 0.4, ts=_ts(i))

    event = await _burst(detector, book, price=_LEVEL, end_mid=_LEVEL, ts=_ts(3))

    assert event is not None
    assert event.prior_fizzles_at_level == 0


@pytest.mark.asyncio
async def test_a_rejection_carries_the_count_without_joining_it():
    """REJECTED is the level WINNING, so it is not a death at the level.

    The name reads the other way round at a glance, but ``directional`` is the
    displacement signed in the AGGRESSOR's favour, so an adverse break means the
    level pushed price back against the flow. It is also an emitted event, which
    is the second reason it stays out of a counter for what nobody can see.
    """
    detector, book, _ = _detector()

    for i in range(2):
        await _burst(detector, book, price=_LEVEL, end_mid=_LEVEL + 0.4, ts=_ts(i))

    rejected = await _burst(detector, book, price=_LEVEL, end_mid=_LEVEL - 0.7, ts=_ts(2))

    assert rejected is not None
    assert rejected.outcome == "REJECTED"
    assert rejected.prior_fizzles_at_level == 2

    held = await _burst(detector, book, price=_LEVEL, end_mid=_LEVEL, ts=_ts(3))
    assert held is not None
    assert held.outcome == "HELD"
    assert held.prior_fizzles_at_level == 2  # still 2: the rejection did not join


@pytest.mark.asyncio
async def test_a_one_sided_sweep_is_not_counted():
    """A sweep IS the level failing, and is still excluded, on purpose.

    The counter exists to surface the invisible half. A sweep is published as a
    SweepEvent and reaches context["absorption_sweeps"] already, so counting it
    here would show the same failure to the reader twice while the silent ones
    stayed at one apiece.
    """
    detector, book, _ = _detector()

    swept = await _burst(detector, book, price=_LEVEL, end_mid=_LEVEL + 0.7, ts=_ts(0))
    assert swept is not None
    assert swept.outcome == "BROKEN"

    event = await _burst(detector, book, price=_LEVEL, end_mid=_LEVEL, ts=_ts(1))

    assert event is not None
    assert event.prior_fizzles_at_level == 0


@pytest.mark.asyncio
async def test_a_balanced_burst_is_not_a_level_failure():
    """Two-sided flow is not an absorption attempt, so it has no place in the denominator.

    A busy balanced level would otherwise accrue a high count that says nothing
    about whether the level can absorb.
    """
    detector, book, _ = _detector()

    book.mid = _LEVEL
    await detector.on_trade(_trade(Side.BUY, 30, _ts(0), price=_LEVEL))
    await detector.on_trade(
        _trade(Side.SELL, 30, _ts(0) + timedelta(seconds=0.1), price=_LEVEL)
    )
    fizzled = await detector.on_trade(
        _trade(Side.BUY, 1, _ts(0) + timedelta(seconds=2), price=_FLUSH)
    )
    await asyncio.sleep(0)
    assert fizzled is None
    assert detector._fizzle_counts["mixed"] == 1  # it DID fizzle, just not as a failure

    event = await _burst(detector, book, price=_LEVEL, end_mid=_LEVEL, ts=_ts(1))

    assert event is not None
    assert event.prior_fizzles_at_level == 0


@pytest.mark.asyncio
async def test_a_burst_with_no_bbo_is_not_a_level_failure():
    """Losing the BBO is our blindness, not the level's failure.

    Counting it would mix an observability gap into a market statistic.
    """
    detector, book, _ = _detector()

    fizzled = await _burst(detector, book, price=_LEVEL, end_mid=None, ts=_ts(0))
    assert fizzled is None
    assert detector._fizzle_counts["no_mid"] == 1

    event = await _burst(detector, book, price=_LEVEL, end_mid=_LEVEL, ts=_ts(1))

    assert event is not None
    assert event.prior_fizzles_at_level == 0


@pytest.mark.asyncio
async def test_a_session_reset_clears_the_base_rate():
    """Yesterday's failures are not this session's base rate."""
    detector, book, _ = _detector()

    for i in range(3):
        await _burst(detector, book, price=_LEVEL, end_mid=_LEVEL + 0.4, ts=_ts(i))

    detector.reset_session()

    event = await _burst(detector, book, price=_LEVEL, end_mid=_LEVEL, ts=_ts(3))

    assert event is not None
    assert event.prior_fizzles_at_level == 0


@pytest.mark.asyncio
async def test_the_base_rate_reaches_the_ai_context_dict():
    """get_recent is what context_engine puts in context["absorption"], so the
    field has to survive that projection or the whole item delivers nothing."""
    detector, book, _ = _detector()

    for i in range(2):
        await _burst(detector, book, price=_LEVEL, end_mid=_LEVEL + 0.4, ts=_ts(i))
    await _burst(detector, book, price=_LEVEL, end_mid=_LEVEL, ts=_ts(2))

    recent = await detector.get_recent("GCM6", minutes=30, now=_ts(3))

    assert len(recent) == 1
    assert recent[0]["prior_fizzles_at_level"] == 2


@pytest.mark.asyncio
async def test_the_existing_per_reason_fizzle_counts_are_untouched():
    """P1 adds, never rewires: the old counter keeps its keys and its arithmetic."""
    detector, book, _ = _detector()

    for i in range(3):
        await _burst(detector, book, price=_LEVEL, end_mid=_LEVEL + 0.4, ts=_ts(i))

    assert dict(detector._fizzle_counts) == {"in-band-no-hold": 3}
