"""Every ``minute_bars`` read must state which tape it wants (#153, half A).

``minute_bars`` pools two tapes behind one table: bars the live feed produced,
and bars a history replay wrote to heal a gap or backfill a window. Every writer
tags the row (``upsert_many(source=...)``), and until now **not one of the six
read methods mentioned it** — in ``repository.py`` the word ``source`` appeared
only in the column declaration, the row-builder and the upsert. So a caller that
wanted the live tape silently got both, and had no way to ask for anything else.

These resolve through the real ``BarRepository`` against a real engine, so a
filter that compiles into SQL but selects the wrong rows fails here.

**What this backend cannot check, stated rather than glossed.** SQLite has no
native timezone, so a ``DateTime(timezone=True)`` column round-trips to a
**naive** datetime and ``_model_to_bar``'s ``int(row.timestamp.timestamp())``
reads it as local time. Measured on this machine: 1700000000 comes back as
1699992800, a 7200 s shift that would follow the host's offset and its DST. So
nothing here asserts an absolute epoch. The assertions are on quantities the
shift cannot touch — which rows come back, which instrument wins, and the
*difference* between two epochs read through the same path. Absolute epoch and
timezone handling is already pinned in ``test_bar_repository.py`` against the
Postgres-shaped capturing session.
"""

from __future__ import annotations

from datetime import datetime, timezone

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from booksmart.feeds.bars.repository import BarRepository, MinuteBarModel

BASE = 1_700_000_000
# Comfortably past every seeded row, for the "before" style reads.
AFTER_ALL = BASE + 10_000


def _row(instrument: str, offset: int, *, volume: int, source: str) -> MinuteBarModel:
    price = 3400.0 + offset / 60
    return MinuteBarModel(
        timestamp=datetime.fromtimestamp(BASE + offset, tz=timezone.utc),
        instrument=instrument,
        exchange="COMEX",
        open=price,
        high=price + 1,
        low=price - 1,
        close=price,
        volume=volume,
        bid_volume=volume // 2,
        ask_volume=volume - volume // 2,
        num_trades=10,
        source=source,
    )


# GCZ6 carries a live block and then a healed block; GCM6 is healed only, with
# enough volume to win a pooled front-month race and none at all in a live one.
# So "which contract is front month" is itself provenance-sensitive here.
SEEDED = [
    _row("GCZ6", 0, volume=100, source="live"),
    _row("GCZ6", 60, volume=100, source="live"),
    _row("GCZ6", 120, volume=100, source="live"),
    _row("GCZ6", 180, volume=100, source="history"),
    _row("GCZ6", 240, volume=100, source="history"),
    _row("GCM6", 0, volume=5_000, source="history"),
    _row("GCM6", 60, volume=5_000, source="history"),
]

LIVE = ("live",)
BOTH = ("live", "history")


@pytest.fixture
async def repo():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", poolclass=StaticPool)
    async with engine.begin() as conn:
        await conn.run_sync(MinuteBarModel.__table__.create)
    maker = async_sessionmaker(engine, expire_on_commit=False)
    async with maker() as session:
        session.add_all(
            [
                _row(r.instrument, int(r.timestamp.timestamp()) - BASE, volume=int(r.volume), source=r.source)
                for r in SEEDED
            ]
        )
        await session.commit()
    try:
        yield BarRepository(session_factory=maker)
    finally:
        await engine.dispose()


# ── the argument is required, one arm per read ──────────────────────────────


@pytest.mark.parametrize(
    "call",
    [
        pytest.param(lambda r: r.load_range("GCZ6", BASE, AFTER_ALL), id="load_range"),
        pytest.param(lambda r: r.load_before("GCZ6", AFTER_ALL, 50), id="load_before"),
        pytest.param(
            lambda r: r.load_front_month_range("GC", BASE, AFTER_ALL),
            id="load_front_month_range",
        ),
        pytest.param(
            lambda r: r.resolve_front_month_instrument("GC", BASE, AFTER_ALL),
            id="resolve_front_month_instrument",
        ),
        pytest.param(lambda r: r.latest_epoch("GCZ6"), id="latest_epoch"),
        pytest.param(
            lambda r: r.latest_epoch_for_root("GC", AFTER_ALL), id="latest_epoch_for_root"
        ),
    ],
)
async def test_every_read_requires_sources(repo, call):
    """No default on any of the six, so no caller can inherit a blanket policy.

    The repository is built by the fixture, outside the raises block: a
    ``TypeError`` raised while constructing the arguments would satisfy this
    assertion and prove nothing.
    """
    with pytest.raises(TypeError):
        await call(repo)


async def test_empty_sources_is_rejected_rather_than_returning_nothing(repo):
    """``sources=()`` asks for no tape and can only be a caller bug.

    It must not degrade to an empty result, which is indistinguishable from a
    genuinely empty window and would be diagnosed as one. Raised before the
    method's own ``except`` so it cannot be swallowed into ``[]``.
    """
    with pytest.raises(ValueError):
        await repo.load_range("GCZ6", BASE, AFTER_ALL, sources=())


# ── each read filters to the requested tape ─────────────────────────────────


async def test_load_range_returns_only_the_requested_tape(repo):
    live = await repo.load_range("GCZ6", BASE, AFTER_ALL, sources=LIVE)
    both = await repo.load_range("GCZ6", BASE, AFTER_ALL, sources=BOTH)

    assert [b.source for b in live] == ["live"] * 3
    assert [b.source for b in both] == ["live"] * 3 + ["history"] * 2


async def test_load_before_returns_only_the_requested_tape(repo):
    live = await repo.load_before("GCZ6", AFTER_ALL, 50, sources=LIVE)
    both = await repo.load_before("GCZ6", AFTER_ALL, 50, sources=BOTH)

    assert [b.source for b in live] == ["live"] * 3
    assert [b.source for b in both] == ["live"] * 3 + ["history"] * 2


async def test_load_before_limit_counts_only_the_requested_tape(repo):
    """The count-based page must be filled from the tape asked for.

    A filter applied after the ``LIMIT`` would return the newest two rows and
    then drop the healed ones, yielding a short page that reads as
    start-of-history.
    """
    live = await repo.load_before("GCZ6", AFTER_ALL, 2, sources=LIVE)

    assert [b.source for b in live] == ["live", "live"]


async def test_front_month_resolution_respects_the_requested_tape(repo):
    """The volume race must be run over the tape asked for, not over both.

    GCM6 exists only as healed history and outweighs GCZ6 ten to one there, so a
    resolution that ignores provenance hands a live-tape caller a contract with
    no live bars at all.
    """
    live = await repo.resolve_front_month_instrument("GC", BASE, AFTER_ALL, sources=LIVE)
    both = await repo.resolve_front_month_instrument("GC", BASE, AFTER_ALL, sources=BOTH)

    assert live == "GCZ6"
    assert both == "GCM6"


async def test_load_front_month_range_resolves_and_loads_on_one_tape(repo):
    """Both of this method's two queries take the same tape.

    Filtering only the bars query would resolve GCM6 from pooled volume and then
    return nothing for it, an empty result that looks like a quiet window.
    """
    live = await repo.load_front_month_range("GC", BASE, AFTER_ALL, sources=LIVE)
    both = await repo.load_front_month_range("GC", BASE, AFTER_ALL, sources=BOTH)

    assert [b.source for b in live] == ["live"] * 3
    assert len(both) == 2 and all(b.source == "history" for b in both)


async def test_latest_epoch_reports_the_requested_tape(repo):
    """The newest live bar is two minutes behind the newest bar overall.

    Asserted as a difference, since SQLite's naive round-trip shifts both by the
    same host offset (see the module docstring).
    """
    live = await repo.latest_epoch("GCZ6", sources=LIVE)
    both = await repo.latest_epoch("GCZ6", sources=BOTH)

    assert live is not None and both is not None
    assert both - live == 120


async def test_latest_epoch_for_root_reports_the_requested_tape(repo):
    live = await repo.latest_epoch_for_root("GC", AFTER_ALL, sources=LIVE)
    both = await repo.latest_epoch_for_root("GC", AFTER_ALL, sources=BOTH)

    assert live is not None and both is not None
    assert both - live == 120


# ── the bridge to half B ────────────────────────────────────────────────────


async def test_loaded_bars_carry_their_provenance(repo):
    """A seeded bar must remember which tape it came from.

    ``feeds/bars/feed.py`` seeds the in-memory series from this method, so
    without provenance surviving the read every seeded bar would be
    indistinguishable in memory and the live-stop ATR could not filter them.
    """
    bars = await repo.load_range("GCZ6", BASE, AFTER_ALL, sources=BOTH)

    assert {b.source for b in bars} == {"live", "history"}
