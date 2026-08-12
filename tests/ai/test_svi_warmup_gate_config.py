"""T11: the SVI warm-up gate reads config, it does not carry its own literal.

WHAT this pins: ``_compute_freshness_meta`` grades SVI warm-up against the
``warm_up_buckets`` the tracker publishes, and the tracker publishes it on both
snapshot branches. Before this, ``context_engine.py`` held a bare ``buckets >= 20``
while ``SVIConfig.warm_up_buckets`` sat unread, so a template that moved the
threshold left the real gate exactly where it was and the edit read as a refuted
hypothesis rather than as an inert one.

WHY it is worth pinning even though it changes nothing that runs today. The
literal's consumers are all dark in the shipped configuration: specialists are off
on all three products, no LLM leg runs, and ``classify_svi`` deliberately declines
to apply the warm-up arm at all (``mech_dimensions``). Measured over the 7 days to
2026-08-12, no SVI failure class is attributable to this literal: the 216 degraded
findings split ``stale_clock`` 102 / ``warmup`` 114, and that ``warmup`` is the
tracker publishing WARMING_UP below ``directional_min_buckets``, which a threshold
of 20 cannot reach. So this is a duplication fix, not a degrade-rate fix. It is
pinned because the duplication is what makes the NEXT threshold change silently
inert, and that trap has already cost one session.

Red-first note, stated rather than glossed: two of the three cases below were red
before the change. The third (the absent-key fallback) was green by construction,
because holding the 20 boundary when nothing publishes a threshold is exactly the
old behaviour. It is kept because it guards new code, and its mutation kills it.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.ai.context_engine import ContextEngine
from booksmart.core.event_bus import EventBus
from booksmart.core.types import Side, TradeEvent
from booksmart.indicators.svi.config import SVIConfig
from booksmart.indicators.svi.tracker import SVITracker


class FakeSVITracker:
    """SVI stub returning one fixed state dict, clock healthy.

    ``bucket_duration_seconds`` and the update stamp are pinned inside the live
    band on purpose, so every assertion below isolates the warm-up arm from the
    stale-clock arm that shares this meta block.
    """

    def __init__(self, state: dict) -> None:
        self._state = {
            "bucket_duration_seconds": 60.0,
            "last_update_timestamp": datetime.now(timezone.utc).isoformat(),
            **state,
        }

    async def get_current_state(self, instrument: str) -> dict:
        return self._state


async def _svi_meta(**state) -> dict:
    engine = ContextEngine(svi_tracker=FakeSVITracker(state))
    ctx = await engine.build_context("GCQ6")
    return ctx["_freshness_meta"]["svi"]


@pytest.mark.asyncio
async def test_a_lowered_threshold_is_honoured():
    """10 buckets against a published threshold of 5 is a complete warm-up.

    This is the case the literal got wrong: 10 is below 20, so the old gate
    reported ``incomplete`` no matter what the product's config said.
    """
    meta = await _svi_meta(buckets_completed=10, warm_up_buckets=5)

    assert meta["warmup"] == "complete"
    assert meta["coverage_complete"] is True


@pytest.mark.asyncio
async def test_a_raised_threshold_is_honoured():
    """The mirror, so the guard cannot pass by ignoring the threshold downward.

    25 buckets against a published threshold of 40 is still warming. Without
    this arm, a mutation that read the key and then took ``min(key, 20)`` would
    survive.
    """
    meta = await _svi_meta(buckets_completed=25, warm_up_buckets=40)

    assert meta["warmup"] == "incomplete"
    assert meta["coverage_complete"] is False


@pytest.mark.asyncio
async def test_absent_threshold_falls_back_to_the_config_default():
    """A snapshot with no threshold holds the boundary at the config default.

    The fallback is ``SVIConfig.warm_up_buckets`` rather than a second literal,
    so there is no number in ``context_engine`` to drift. Green before the
    change by construction; kept because zeroing the fallback kills it.
    """
    default = SVIConfig.warm_up_buckets

    assert (await _svi_meta(buckets_completed=default))["warmup"] == "complete"
    assert (await _svi_meta(buckets_completed=default - 1))["warmup"] == "incomplete"


def _trade(price: float, volume: int, ts: datetime) -> TradeEvent:
    return TradeEvent(
        instrument="GCQ6",
        exchange_timestamp=ts,
        price=price,
        volume=volume,
        side=Side.BUY,
    )


@pytest.mark.asyncio
async def test_tracker_publishes_the_threshold_before_any_trade():
    """The cold branch, taken while ``_last_update`` is None.

    Separate from the warm branch below because the two build their dict from
    different sources, so one can carry the key while the other does not, and
    the cold branch is the one a freshly reset tracker serves.
    """
    tracker = SVITracker(event_bus=EventBus(), config=SVIConfig(warm_up_buckets=12))

    state = await tracker.get_current_state("GCQ6")

    assert state["warm_up_buckets"] == 12


@pytest.mark.asyncio
async def test_tracker_publishes_the_threshold_once_a_bucket_has_closed():
    """The warm branch, taken once ``_last_update`` exists.

    Fed through the real ``on_trade`` path rather than by setting the attribute,
    so the test resolves the same way production does.
    """
    tracker = SVITracker(
        event_bus=EventBus(), config=SVIConfig(bucket_volume=10, warm_up_buckets=12)
    )
    start = datetime(2026, 8, 12, tzinfo=timezone.utc)
    for index in range(4):
        await tracker.on_trade(
            _trade(100.0 + index, 10, start + timedelta(seconds=index))
        )

    state = await tracker.get_current_state("GCQ6")

    assert state["buckets_completed"] > 0, "warm branch not reached"
    assert state["warm_up_buckets"] == 12
