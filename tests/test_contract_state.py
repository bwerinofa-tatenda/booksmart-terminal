"""Phase 1 of the volume-crossover roll gate: remembering the confirmed contract.

The gate decides which contract is front month; this module remembers the answer
across a restart. That is the whole point of the sprint. Today the runtime adopts
Rithmic's front-month flag verbatim, the flag carries no liquidity gate, and a
process restart is what applied the premature GC roll that stranded loaded GCQ6
history against GCV6 live bars.

Two behaviours are pinned here and they fail in opposite directions.

**The seed order**, override then persisted then recorded-volume then
async-resolve (D8, and the phase-1 line of the plan). Each tier exists because
the one below it can be wrong at boot: the bridge can be inside a maintenance
window, the DB can be dark on a fresh deploy, and the operator can be holding a
pin. The test that matters most is the one asserting the override is NOT
persisted: if the seed wrote the pin into the table, removing the pin would leave
it in force forever through tier 2, and the operator's one-word disarm would be
silently inert.

**Which contract "recorded volume" means.** It is the most-traded contract in the
most recent session that has live tape, not the most-traded contract in the whole
lookback and not the newest bar. Summing across a window that spans a roll hands
back the contract that just died, because it owned the volume for most of the
window. That is the exact failure the sprint exists to fix, so it gets its own
guard rather than a comment.

These resolve through a real engine, so a query that compiles and selects the
wrong rows fails here. SQLite has no native timezone and reads a
``DateTime(timezone=True)`` column back naive, so nothing below asserts an
absolute wall-clock time; the assertions are on which contract comes back, which
is what the shift cannot touch.

That shift does reach one thing and it is worth naming, because it looks like a
bug in the code under test. The anchor comes back through
``latest_epoch_for_root`` as an epoch, and on this backend that epoch is the
stored value minus the host's UTC offset, so the window it opens starts up to
fourteen hours earlier than it would in production. Nothing here is closer than
that to a boundary: the roll case below separates its two contracts by twelve
days, deliberately.
"""

from __future__ import annotations

from datetime import datetime, timezone

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from booksmart.core.active_instrument import ActiveInstrumentProvider
from booksmart.core.contract_state import (
    CONTRACT_SOURCE_CROSSOVER,
    CONTRACT_SOURCE_OVERRIDE,
    CONTRACT_SOURCE_PERSISTED,
    CONTRACT_SOURCE_RECORDED,
    CONTRACT_SOURCE_RESOLVED,
    ContractStateStore,
    recorded_max_volume_contract,
    seed_active_contract,
)
from booksmart.core.models import ActiveContractModel
from booksmart.feeds.bars.repository import BarRepository, MinuteBarModel

BASE = 1_700_000_000
DAY = 86_400


def _bar(instrument: str, offset: int, *, volume: int, source: str = "live"):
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


@pytest.fixture
async def engine():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", poolclass=StaticPool)
    async with engine.begin() as conn:
        await conn.run_sync(ActiveContractModel.__table__.create)
        await conn.run_sync(MinuteBarModel.__table__.create)
    try:
        yield engine
    finally:
        await engine.dispose()


@pytest.fixture
def maker(engine):
    return async_sessionmaker(engine, expire_on_commit=False)


@pytest.fixture
def store(maker):
    return ContractStateStore(session_factory=maker)


@pytest.fixture
def bars(maker):
    return BarRepository(session_factory=maker)


async def _seed_bars(maker, rows):
    async with maker() as session:
        session.add_all(rows)
        await session.commit()


def _provider(override: str | None = None) -> ActiveInstrumentProvider:
    return ActiveInstrumentProvider(root_symbol="GC", contract_override=override)


# -- the store -----------------------------------------------------------------


async def test_load_returns_none_before_anything_was_ever_confirmed(store):
    assert await store.load("GC") is None


async def test_save_then_load_round_trips_the_qualified_instrument(store):
    await store.save("GC", "GCZ6:COMEX", source=CONTRACT_SOURCE_RECORDED)

    row = await store.load("GC")

    # D7: the full instrument string, not the bare symbol. The exchange is what
    # the bridge subscription needs and re-deriving it per read is a second
    # place for a product to acquire a COMEX default it never asked for.
    assert row is not None
    assert row.instrument == "GCZ6:COMEX"
    assert row.source == CONTRACT_SOURCE_RECORDED


async def test_a_second_save_replaces_the_row_rather_than_adding_one(store, maker):
    await store.save("GC", "GCQ6:COMEX", source=CONTRACT_SOURCE_RECORDED)
    await store.save("GC", "GCZ6:COMEX", source="roll_gate")

    row = await store.load("GC")
    assert row is not None
    assert row.instrument == "GCZ6:COMEX"
    assert row.source == "roll_gate"

    # One row per product root. A history of rolls is what the gate's own audit
    # log is for; a second row here would make "the confirmed contract" a query
    # with an ordering, and an ordering is a thing that can be got wrong.
    async with maker() as session:
        from sqlalchemy import func, select

        count = await session.scalar(select(func.count()).select_from(ActiveContractModel))
    assert count == 1


async def test_one_root_never_reads_another_roots_contract(store):
    await store.save("ES", "ESU6:CME", source=CONTRACT_SOURCE_RECORDED)

    assert await store.load("GC") is None
    row = await store.load("ES")
    assert row is not None and row.instrument == "ESU6:CME"


# -- recorded volume -----------------------------------------------------------


async def test_recorded_contract_is_the_most_traded_not_the_newest(maker, bars):
    # GCV6 owns the newest bar; GCZ6 owns the volume, twenty hours earlier.
    # Volume wins, and the twenty hours are the point: they are inside the
    # window and far outside any timezone shift, so a window that collapsed
    # onto the newest bar would hand back GCV6 here rather than passing by
    # accident.
    await _seed_bars(
        maker,
        [
            _bar("GCZ6", -20 * 3600, volume=5_000),
            _bar("GCZ6", -20 * 3600 + 60, volume=5_000),
            _bar("GCV6", 0, volume=10),
        ],
    )

    found = await recorded_max_volume_contract(
        "GC", "COMEX", bars=bars, now_epoch=BASE + DAY
    )

    assert found == "GCZ6:COMEX"


async def test_recorded_contract_reads_the_last_session_not_the_whole_window(
    maker, bars
):
    # The contract that just rolled away still owns the window's volume by a
    # wide margin. Summing across the window hands back the dead contract, which
    # is the exact failure this sprint exists to fix.
    await _seed_bars(
        maker,
        [
            _bar("GCQ6", -12 * DAY, volume=1_000_000),
            _bar("GCQ6", -12 * DAY + 60, volume=1_000_000),
            _bar("GCZ6", 0, volume=100),
            _bar("GCZ6", 60, volume=100),
        ],
    )

    found = await recorded_max_volume_contract(
        "GC", "COMEX", bars=bars, now_epoch=BASE + DAY
    )

    assert found == "GCZ6:COMEX"


async def test_recorded_contract_ignores_replayed_history_rows(maker, bars):
    # A history replay writes bars for whatever contract was active when the
    # replay ran, and a 30-day replay runs on every startup. A live row is proof
    # the feed was subscribed to that contract at that moment, which is the
    # question being asked. A history row is not.
    await _seed_bars(
        maker,
        [
            _bar("GCV6", 0, volume=999_999, source="history"),
            _bar("GCV6", 60, volume=999_999, source="history"),
            _bar("GCZ6", 30, volume=100, source="live"),
        ],
    )

    found = await recorded_max_volume_contract(
        "GC", "COMEX", bars=bars, now_epoch=BASE + DAY
    )

    assert found == "GCZ6:COMEX"


async def test_recorded_contract_ignores_another_products_tape(maker, bars):
    await _seed_bars(
        maker,
        [
            _bar("ESU6", 120, volume=999_999),
            _bar("GCZ6", 0, volume=100),
        ],
    )

    found = await recorded_max_volume_contract(
        "GC", "COMEX", bars=bars, now_epoch=BASE + DAY
    )

    assert found == "GCZ6:COMEX"


async def test_recorded_contract_is_none_when_there_is_no_live_tape(bars):
    assert (
        await recorded_max_volume_contract(
            "GC", "COMEX", bars=bars, now_epoch=BASE + DAY
        )
        is None
    )


# -- the seed order ------------------------------------------------------------


async def test_seed_prefers_the_operator_override_over_everything(
    maker, store, bars, monkeypatch
):
    monkeypatch.setenv("NATS_INSTRUMENTS", "GCM7:COMEX")
    await store.save("GC", "GCQ6:COMEX", source=CONTRACT_SOURCE_RECORDED)
    await _seed_bars(maker, [_bar("GCV6", 0, volume=5_000)])

    seeded = await seed_active_contract(
        _provider("GCG7:COMEX"), store=store, bars=bars, now_epoch=BASE + DAY
    )

    assert seeded.instrument == "GCG7:COMEX"
    assert seeded.source == CONTRACT_SOURCE_OVERRIDE


async def test_seed_does_not_persist_the_override(store, bars):
    # D10 says the override always wins and bypasses the gate. If the seed wrote
    # it into the table, tier 2 would keep serving it after the operator removed
    # the pin, and the disarm would be silently inert. The pin has to stay a pin.
    seeded = await seed_active_contract(
        _provider("GCG7:COMEX"), store=store, bars=bars, now_epoch=BASE + DAY
    )

    assert seeded.persisted is False
    assert await store.load("GC") is None


async def test_seed_prefers_the_persisted_contract_over_recorded_volume(
    maker, store, bars
):
    # After the first roll this is the tier that carries the decision, and the
    # tape below it still shows the old contract owning the volume for a while.
    await store.save("GC", "GCZ6:COMEX", source="roll_gate")
    await _seed_bars(maker, [_bar("GCQ6", 0, volume=999_999)])

    seeded = await seed_active_contract(
        _provider(), store=store, bars=bars, now_epoch=BASE + DAY
    )

    assert seeded.instrument == "GCZ6:COMEX"
    assert seeded.source == CONTRACT_SOURCE_PERSISTED


async def test_seed_carries_the_stamp_of_a_persisted_crossover(store):
    """D13's marker on a cold load.

    The roll happens on a 21:15 UTC cron with nobody watching, and the process
    that serves the chart the next morning has rolled nothing itself, so the
    only place its epoch can come from is the row.
    """
    await store.save("GC", "GCZ6:COMEX", source=CONTRACT_SOURCE_CROSSOVER)
    row = await store.load("GC")
    assert row is not None

    provider = _provider()
    await seed_active_contract(provider, store=store, bars=None)

    assert provider.confirmed_at == row.confirmed_at


async def test_a_seeded_first_observation_is_not_a_roll(store):
    """The other three sources are boot deciding where to START, and the row's
    ``confirmed_at`` for them is the moment the seed ran. Reading it back as a
    roll epoch would draw a marker on every fresh deploy, at a time nothing
    happened, and the trader cannot tell that line from a real one."""
    for source in (CONTRACT_SOURCE_RECORDED, CONTRACT_SOURCE_RESOLVED):
        await store.save("GC", "GCZ6:COMEX", source=source)

        provider = _provider()
        await seed_active_contract(provider, store=store, bars=None)

        assert provider.confirmed_at is None, source


async def test_seed_prefers_recorded_volume_over_an_async_resolve(
    maker, store, bars, monkeypatch
):
    monkeypatch.setenv("NATS_INSTRUMENTS", "GCM7:COMEX")
    await _seed_bars(maker, [_bar("GCZ6", 0, volume=5_000)])

    seeded = await seed_active_contract(
        _provider(), store=store, bars=bars, now_epoch=BASE + DAY
    )

    assert seeded.instrument == "GCZ6:COMEX"
    assert seeded.source == CONTRACT_SOURCE_RECORDED


async def test_seed_falls_through_to_the_provider_when_nothing_is_recorded(
    store, bars, monkeypatch
):
    monkeypatch.setenv("NATS_INSTRUMENTS", "GCM7:COMEX")

    seeded = await seed_active_contract(
        _provider(), store=store, bars=bars, now_epoch=BASE + DAY
    )

    assert seeded.instrument == "GCM7:COMEX"
    assert seeded.source == CONTRACT_SOURCE_RESOLVED


@pytest.mark.parametrize(
    ("has_tape", "expected"),
    [
        pytest.param(True, "GCZ6:COMEX", id="recorded"),
        pytest.param(False, "GCM7:COMEX", id="resolved"),
    ],
)
async def test_seed_persists_a_contract_it_had_to_derive(
    maker, store, bars, monkeypatch, has_tape, expected
):
    # Tiers 3 and 4 are derivations, and a derivation that is not written down is
    # re-derived on the next boot against a tape that has moved. Writing it is
    # what makes tier 2 the answer from the second boot onward.
    monkeypatch.setenv("NATS_INSTRUMENTS", "GCM7:COMEX")
    if has_tape:
        await _seed_bars(maker, [_bar("GCZ6", 0, volume=5_000)])

    seeded = await seed_active_contract(
        _provider(), store=store, bars=bars, now_epoch=BASE + DAY
    )

    assert seeded.persisted is True
    row = await store.load("GC")
    assert row is not None and row.instrument == expected


async def test_seed_primes_the_provider_with_what_it_chose(maker, store, bars):
    await _seed_bars(maker, [_bar("GCZ6", 0, volume=5_000)])
    provider = _provider()

    await seed_active_contract(provider, store=store, bars=bars, now_epoch=BASE + DAY)

    # ``prime_initial_instrument`` is what makes a later bridge push read as a
    # roll rather than as a first observation. A seed that resolves a contract
    # and does not prime it leaves the provider believing it has seen nothing.
    assert provider.last_instrument == "GCZ6:COMEX"
