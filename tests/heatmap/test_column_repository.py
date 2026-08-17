"""A-D24's statement, resolved through a real engine rather than a fake.

``tests/websocket/test_heatmap_history_action.py`` drives the real dispatcher
but injects a fake repository, so it pins the reply builder and leaves the query
itself unpinned. The A5 mutation round measured exactly that: opening the range
at the top (``ts < to_ms``) and ordering ascending under the same ``LIMIT`` were
the two mutants that survived, and both live in ``load_columns``. These tests
kill them.

**What this backend cannot check, stated rather than glossed.** SQLite has no
native timezone, so a ``DateTime(timezone=True)`` column round-trips to a naive
datetime and ``_to_epoch_ms`` then reads it as local time. So no ABSOLUTE ``ts``
is asserted here. What is asserted is the whole stored frame, byte for byte, and
the DELTAS between consecutive stamps, which a uniform local-time shift leaves
alone. The residue that leaves is exact and worth naming: a constant offset
applied to every ``ts`` is unkillable on this backend, and only that. A constant
zero, a dropped stamp or a reordering all fail. The two converters are pinned
separately below, where no database is involved and the shift cannot arise.

This paragraph used to say the assertions were "on the FRAMES, which are exact
bytes". They were on ``decode_header(frame)``, which reads the first 40 of a
frame's up-to-4,136 bytes, so truncating every frame to its header left the
suite green. The sentence was the compensation this module offers for what
SQLite cannot check, which makes it load-bearing, so it is now true.
"""

from __future__ import annotations

from datetime import datetime, timezone
from itertools import pairwise

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from booksmart.core.models import HeatmapColumnModel
from booksmart.heatmap.column import decode_header, encode_column
from booksmart.heatmap.repository import (
    HeatmapColumnRepository,
    _to_datetime,
    _to_epoch_ms,
)

BASE_MS = 1_700_000_000_000
STEP_MS = 1_000
COUNT = 10


def _frame(epoch_ms: int, *, tier: int) -> bytes:
    return encode_column(
        epoch_ms=epoch_ms,
        mid_tick=24_000,
        levels=[(0, 23_900, 7), (1, 24_100, 9)],
        tier=tier,
    )


def _stamps(rows: list[tuple[int, bytes]]) -> list[int]:
    """Read each frame's own epoch, which the SQLite round trip cannot shift."""
    return [decode_header(frame).epoch_ms for _ts, frame in rows]


@pytest.fixture
async def repo():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", poolclass=StaticPool)
    async with engine.begin() as conn:
        await conn.run_sync(HeatmapColumnModel.__table__.create)
    maker = async_sessionmaker(engine, expire_on_commit=False)
    async with maker() as session:
        for i in range(COUNT):
            epoch_ms = BASE_MS + i * STEP_MS
            for tier in (0, 1):
                for instrument in ("GCZ6", "NQZ6"):
                    session.add(
                        HeatmapColumnModel(
                            ts=_to_datetime(epoch_ms),
                            instrument=instrument,
                            tier=tier,
                            band_ticks=1024,
                            level_count=2,
                            dropped=0,
                            frame=_frame(epoch_ms, tier=tier),
                        )
                    )
        await session.commit()
    try:
        yield HeatmapColumnRepository(maker)
    finally:
        await engine.dispose()


async def test_window_is_closed_at_the_top_and_open_at_the_bottom(repo) -> None:
    """A-D17, A-D26, B8: ``ts > from_ms AND ts <= to_ms``, in the SQL itself.

    A-D17 partitions this reader against the live ring on this inequality. An
    open top drops the newest column of every window, which on a live-edge
    request is the column the client most wanted; a closed bottom repeats the
    join column on every page.
    """
    first = BASE_MS
    last = BASE_MS + (COUNT - 1) * STEP_MS

    rows = await repo.load_columns("GCZ6", 0, first, last, 100)

    stamps = _stamps(rows)
    assert last in stamps, "the top bound must be inclusive"
    assert first not in stamps, "the bottom bound must be exclusive"
    assert len(stamps) == COUNT - 1


async def test_the_limit_takes_the_newest_rows(repo) -> None:
    """A-D24: ``ORDER BY ts DESC LIMIT n``, so truncation loses the OLDEST.

    Ordering ascending under the same ``LIMIT`` also returns ``n`` rows and also
    passes any assertion about the count; what changes is which end of the
    window survives, and the surviving end has to be the live edge.

    This is also the only place the RETURN EXPRESSION at ``repository.py:113``
    is pinned, and it is pinned on both halves. A-D9 is that the whole frame is
    stored and the read path returns it byte for byte, and every other
    byte-identity assertion in the phase runs against the encoder or against a
    fake repository, so none of them resolves a real query. Truncating each
    frame to its 40-byte header discards the entire sparse payload of every
    column the archive will ever serve, and a header-only assertion stays green.
    """
    last = BASE_MS + (COUNT - 1) * STEP_MS

    rows = await repo.load_columns("GCZ6", 0, 0, last, 3)

    # Whole frames, in order. This subsumes the epoch and tier assertions the
    # header carries, so `_stamps` is not read here.
    assert [frame for _ts, frame in rows] == [
        _frame(last, tier=0),
        _frame(last - STEP_MS, tier=0),
        _frame(last - 2 * STEP_MS, tier=0),
    ]

    # The stamp half of the same expression. A constant zero passed before this.
    ts_values = [ts for ts, _frame in rows]
    assert [b - a for a, b in pairwise(ts_values)] == [-STEP_MS, -STEP_MS]


async def test_one_instrument_and_one_tier_per_call(repo) -> None:
    """A-D24: the reply carries a single ``tier``, so the query must too.

    The table pools all three products and all five tiers, so a missing
    predicate returns a set that is still ordered, still bounded and still
    plausible, and paints two resolutions or two products as one surface.
    """
    last = BASE_MS + (COUNT - 1) * STEP_MS

    rows = await repo.load_columns("GCZ6", 1, 0, last, 100)

    assert len(rows) == COUNT
    assert {decode_header(frame).tier for _ts, frame in rows} == {1}


def test_the_epoch_converters_round_trip_whole_milliseconds() -> None:
    """The pair the query bounds are built from, with no database in the way.

    Deliberately NOT a test that ``_to_datetime`` splits rather than divides.
    The A5 mutation round replaced the split with ``fromtimestamp(ms / 1000)``
    and nothing failed, so that was measured directly: over 700,000 epochs
    spanning 2017 to 2106 the two agree exactly, and they first diverge around
    2255. It is an equivalent mutant over every input this store can hold, and
    a test written to kill it would be a test written about a double's mantissa
    rather than about the contract. What the contract does require is that the
    bound is UTC and lands on the stored millisecond, and that is what is here.
    """
    for epoch_ms in (0, 1, 999, 1_000, BASE_MS, BASE_MS + 1, BASE_MS + 999):
        assert _to_epoch_ms(_to_datetime(epoch_ms)) == epoch_ms

    assert _to_datetime(BASE_MS + 1).tzinfo is timezone.utc
    assert _to_datetime(BASE_MS + 250) == datetime.fromtimestamp(
        BASE_MS / 1000, tz=timezone.utc
    ).replace(microsecond=250_000)
