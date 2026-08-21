"""Refill episodes reach the batch writer and the table they claim (D358, plan 9.4).

Two halves, and the second is the one that catches the expensive failure.

The first is routing: a published `LiquidityRefillEvent` lands in the batch
writer under `refill_episodes`, and is suppressed while the seeder is running,
which is the same contract every other indicator output here holds.

The second is that the row dict and the SQLAlchemy model agree. A key the model
has no column for does not fail in the test suite and does not fail at startup.
It fails at the first flush, in production, as `recorder.batch_write_failed`,
and it takes the whole batch with it. This repo has already shipped that shape
once: migration 0028 had to be applied WITH its rebuild or every fusion INSERT
failed. A set comparison here is free and closes the code half of it.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone

import pytest

import booksmart.core.runtime_flags as runtime_flags
from booksmart.core.event_bus import EventBus
from booksmart.core.models import (
    LiquidityRefillEpisodeModel,
    liquidity_refill_event_to_row_dict,
)
from booksmart.core.types import LiquidityRefillEvent
from booksmart.main import register_indicator_output_handlers
from booksmart.recorder.batch_writer import TABLE_MODELS

_BASE_TS = datetime(2026, 6, 14, 12, 0, tzinfo=timezone.utc)


@pytest.fixture(autouse=True)
def _reset_seeding_flag():
    runtime_flags.set_seeding_active(False)
    yield
    runtime_flags.set_seeding_active(False)


class _FakeBatchWriter:
    def __init__(self) -> None:
        self.rows: list[tuple[str, dict]] = []

    def add(self, table_key: str, row: dict) -> None:
        self.rows.append((table_key, row))


class _FakeBot:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []

    def __getattr__(self, name: str):
        async def _noop(*args, **kwargs) -> None:
            self.calls.append((name, args[0] if args else ""))

        return _noop


class _FakeLevelReactionMonitor:
    def on_key_level(self, *args, **kwargs) -> None:
        return None


def _event(**overrides) -> LiquidityRefillEvent:
    params = {
        "instrument": "GCM6",
        "timestamp": _BASE_TS,
        "price_level": 3349.5,
        "side": "BUY",
        "phase": "EXTEND",
        "refill_windows": 3,
        "consumed_total": 1200,
        "consumed_window": 400,
        "display_size": 100,
        "replenishment_ratio": 4.0,
        "max_replenishment_ratio": 6.5,
        "book_oscillation": True,
        "stacking_count": 2,
        "pulling_count": 1,
        "modal_clip_share": 0.82,
        "mode_size": 50,
        "distinct_sizes": 3,
        "distance_ticks": 12,
        "at_key_level": True,
        "mid_price": 3350.7,
        "duration_seconds": 27.5,
        "end_reason": "",
        "near_max_ticks": 100,
        "window_seconds": 10.0,
    }
    params.update(overrides)
    return LiquidityRefillEvent(**params)


def _build_harness():
    event_bus = EventBus()
    writer = _FakeBatchWriter()
    register_indicator_output_handlers(
        event_bus,
        batch_writer=writer,
        bot=_FakeBot(),
        market_data_allowed=lambda *_a, **_kw: True,
        level_reaction_monitor=_FakeLevelReactionMonitor(),
        uoa_signal_provider=None,
    )
    return event_bus, writer


# -- The row and the model agree ----------------------------------------------


def test_the_row_dict_writes_only_columns_the_model_has():
    """The failure this closes is invisible until the first flush in production."""
    row = liquidity_refill_event_to_row_dict(_event())
    columns = {c.name for c in LiquidityRefillEpisodeModel.__table__.columns}
    unknown = set(row) - columns
    assert not unknown, f"row keys with no column on refill_episodes: {sorted(unknown)}"


def test_the_table_key_resolves_to_the_model():
    """`batch_writer.add` takes a key, not a model, so an unmapped key drops rows."""
    assert TABLE_MODELS["refill_episodes"] is LiquidityRefillEpisodeModel
    assert LiquidityRefillEpisodeModel.__tablename__ == "refill_episodes"


def test_the_row_carries_every_reading_the_episode_measured():
    """The point of persisting at all: calibration cannot come from stored history.

    The marker path's flush gates on net book change, and a refilling level nets
    to about zero, so `liquidity_dynamics` holds no refill-shaped windows. These
    rows are the only place the distributions can be measured from, so a reading
    dropped here is a reading that has to be re-collected in live time.
    """
    row = liquidity_refill_event_to_row_dict(_event())
    assert row["phase"] == "EXTEND"
    assert row["side"] == "BUY"
    assert row["refill_windows"] == 3
    assert row["consumed_total"] == 1200
    assert row["consumed_window"] == 400
    assert row["display_size"] == 100
    assert row["replenishment_ratio"] == 4.0
    assert row["max_replenishment_ratio"] == 6.5
    assert row["book_oscillation"] is True
    assert row["modal_clip_share"] == 0.82
    assert row["mode_size"] == 50
    assert row["distinct_sizes"] == 3
    assert row["distance_ticks"] == 12
    assert row["near_max_ticks"] == 100
    assert row["at_key_level"] is True
    assert row["mid_price"] == 3350.7
    assert row["duration_seconds"] == 27.5
    assert row["end_reason"] == ""


# -- Routing ------------------------------------------------------------------


@pytest.mark.asyncio
async def test_a_published_episode_reaches_the_batch_writer():
    event_bus, writer = _build_harness()
    event_bus.publish_sync(_event())
    await asyncio.sleep(0.05)
    assert [key for key, _ in writer.rows] == ["refill_episodes"]
    assert writer.rows[0][1]["price_level"] == 3349.5


@pytest.mark.asyncio
async def test_seeding_suppresses_the_episode():
    """The seeder replays history at speed, and those are not live readings."""
    event_bus, writer = _build_harness()
    runtime_flags.set_seeding_active(True)
    event_bus.publish_sync(_event())
    await asyncio.sleep(0.05)
    assert writer.rows == []


@pytest.mark.asyncio
async def test_the_end_phase_persists_its_reason():
    """All three phases are persisted, because the time series is what calibrates."""
    event_bus, writer = _build_harness()
    event_bus.publish_sync(_event(phase="END", end_reason="CONSUMED_THROUGH"))
    await asyncio.sleep(0.05)
    assert len(writer.rows) == 1
    assert writer.rows[0][1]["phase"] == "END"
    assert writer.rows[0][1]["end_reason"] == "CONSUMED_THROUGH"
