"""FAILED_AUCTION's references: the phase, the readiness check, and the provider read.

The census computed each reference from one contract's stored bars, so the
provider reads the live contract's own bars up to the phase boundary
(tasks/book1-route-a-plan-2026-09-27.md, D5, D20 and D22).
"""

from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from booksmart.core.market_hours import ET_TZ
from booksmart.feeds.bars.repository import BarRepository, MinuteBarModel
from booksmart.feeds.bars.series import SOURCE_HISTORY, Bar
from booksmart.indicators.liquidity.config import HeatmapConfig
from booksmart.indicators.liquidity.historical_levels import HistoricalLevelProvider
from booksmart.indicators.liquidity.session_references import (
    last_open_minute_before,
    phase_boundary,
    reference_phase,
    trading_day,
)
from booksmart.products.registry import get_product

_UTC = timezone.utc
_FRIDAY = date(2026, 9, 25)


def _et(day: date, hh: int, mm: int, ss: int = 0) -> datetime:
    return datetime.combine(day, time(hh, mm, ss), tzinfo=ET_TZ).astimezone(_UTC)


def _tape(product: str, start: datetime, end: datetime) -> list[Bar]:
    """One bar per open minute in [start, end); each trading day trades at its own price."""
    hours = get_product(product).market_hours
    bars, cursor = [], start
    while cursor < end:
        if hours.is_open(cursor):
            base = 1000.0 + (trading_day(cursor) - date(2026, 9, 1)).days
            bars.append(Bar(
                epoch=int(cursor.timestamp()), open=base, high=base + 0.5, low=base - 0.5,
                close=base, volume=10, bid_volume=5, ask_volume=5, num_trades=1,
                source=SOURCE_HISTORY,
            ))
        cursor += timedelta(minutes=1)
    return bars


class _TapeRepo:
    """The two ``BarRepository`` reads the provider makes, over a list in memory."""

    def __init__(self, bars_by_instrument: dict[str, list[Bar]]) -> None:
        self._bars = bars_by_instrument
        self.loaded: list[str] = []

    async def load_range(self, instrument, start_epoch, end_epoch, *, sources):
        self.loaded.append(instrument)
        return [b for b in self._bars.get(instrument, []) if start_epoch <= b.epoch <= end_epoch]

    async def latest_epoch(self, instrument, *, sources):
        bars = self._bars.get(instrument, [])
        return max((b.epoch for b in bars), default=None)


_TAPE_START = _et(date(2026, 9, 10), 18, 0)
_GC_TO_0929 = _tape("GC", _TAPE_START, _et(_FRIDAY, 9, 30))
_GC_TO_0928 = [b for b in _GC_TO_0929 if b.epoch < int(_et(_FRIDAY, 9, 29).timestamp())]


def _provider(repo, instrument: str = "GCZ6") -> HistoricalLevelProvider:
    return HistoricalLevelProvider(repo, instrument, HeatmapConfig())


def _names(refs) -> dict[str, float]:
    return {r.name: r.price for r in refs}


def test_the_cash_open_starts_the_second_phase_of_a_day():
    assert reference_phase(_et(_FRIDAY, 9, 29, 59)) == (_FRIDAY, False)
    assert reference_phase(_et(_FRIDAY, 9, 30)) == (_FRIDAY, True)


def test_the_session_start_opens_the_next_day():
    assert reference_phase(_et(date(2026, 9, 21), 18, 0)) == (date(2026, 9, 22), False)


def test_each_phase_goes_live_at_its_own_boundary():
    assert phase_boundary((_FRIDAY, True)) == _et(_FRIDAY, 9, 30)
    assert phase_boundary((_FRIDAY, False)) == _et(date(2026, 9, 24), 18, 0)


def test_the_last_open_minute_skips_the_daily_break_and_the_weekend():
    hours = get_product("GC").market_hours
    assert last_open_minute_before(hours, _et(date(2026, 9, 22), 18, 0)) == _et(date(2026, 9, 22), 16, 59)
    assert last_open_minute_before(hours, _et(date(2026, 9, 27), 18, 0)) == _et(date(2026, 9, 25), 16, 59)


async def test_gold_trades_the_pit_in_place_of_the_cash_session():
    provider = _provider(_TapeRepo({"GCZ6": _GC_TO_0929}))
    names = _names(await provider.session_references((_FRIDAY, True), _et(_FRIDAY, 9, 31, 30)))
    assert {"pit_high", "pit_low"} <= set(names)
    assert not {"prior_rth_high", "prior_rth_low"} & set(names)


async def test_the_equity_index_keeps_the_cash_session_and_has_no_pit():
    bars = _tape("ES", _TAPE_START, _et(_FRIDAY, 9, 30))
    provider = _provider(_TapeRepo({"ESZ6": bars}), "ESZ6")
    names = _names(await provider.session_references((_FRIDAY, True), _et(_FRIDAY, 9, 31, 30)))
    assert {"prior_rth_high", "prior_rth_low"} <= set(names)
    assert not {"pit_high", "pit_low"} & set(names)


async def test_the_cash_open_phase_carries_eight_references_and_the_overnight():
    provider = _provider(_TapeRepo({"GCZ6": _GC_TO_0929}))
    names = _names(await provider.session_references((_FRIDAY, True), _et(_FRIDAY, 9, 31, 30)))
    friday = 1000.0 + (_FRIDAY - date(2026, 9, 1)).days
    assert len(names) == 8
    assert names["overnight_high"] == friday + 0.5
    assert names["prior_day_high"] == friday - 1 + 0.5
    # The prior week is Monday 09-14 to Friday 09-18; its high is that Friday's.
    assert names["prior_week_high"] == 1000.0 + 17 + 0.5


async def test_the_session_start_phase_never_carries_the_overnight():
    provider = _provider(_TapeRepo({"GCZ6": _GC_TO_0929}))
    refs = await provider.session_references((_FRIDAY, False), _et(_FRIDAY, 9, 29, 30))
    assert refs is not None
    assert not {"overnight_high", "overnight_low"} & set(_names(refs))
    assert len(refs) == 6


async def test_the_store_is_ready_once_it_holds_the_last_minute_before_the_boundary():
    provider = _provider(_TapeRepo({"GCZ6": _GC_TO_0929}))
    assert await provider.session_references((_FRIDAY, True), _et(_FRIDAY, 9, 31, 30)) is not None


async def test_a_store_one_minute_short_is_not_ready():
    provider = _provider(_TapeRepo({"GCZ6": _GC_TO_0928}))
    assert await provider.session_references((_FRIDAY, True), _et(_FRIDAY, 9, 39, 59)) is None


async def test_ten_minutes_past_the_boundary_the_references_come_from_what_is_stored():
    provider = _provider(_TapeRepo({"GCZ6": _GC_TO_0928}))
    refs = await provider.session_references((_FRIDAY, True), _et(_FRIDAY, 9, 40))
    assert "overnight_high" in _names(refs)


async def test_an_empty_read_past_the_fallback_is_not_ready():
    provider = _provider(_TapeRepo({}))
    assert await provider.session_references((_FRIDAY, True), _et(_FRIDAY, 9, 40)) is None


async def test_a_friday_reads_back_far_enough_for_the_prior_week():
    provider = _provider(_TapeRepo({"GCZ6": _GC_TO_0929}))
    names = _names(await provider.session_references((_FRIDAY, True), _et(_FRIDAY, 9, 31, 30)))
    assert "prior_week_high" in names


async def test_one_computation_reads_one_contract_through_a_roll():
    class _RollingRepo(_TapeRepo):
        async def latest_epoch(self, instrument, *, sources):
            provider.repoint("GCG7")
            return await super().latest_epoch(instrument, sources=sources)

    repo = _RollingRepo({"GCZ6": _GC_TO_0929})
    provider = _provider(repo)
    refs = await provider.session_references((_FRIDAY, True), _et(_FRIDAY, 9, 31, 30))
    assert repo.loaded == ["GCZ6"]
    assert len(refs) == 8


# ---- the fake above against the real repository, on what the provider relies on

_E0 = 1_758_000_000
_CONTRACT_BARS = {
    "GCZ6": (_E0, _E0 + 60, _E0 + 120),
    "GCG7": (_E0 + 180,),
}


def _bar(epoch: int) -> Bar:
    return Bar(
        epoch=epoch, open=1.0, high=1.5, low=0.5, close=1.0, volume=10, bid_volume=5,
        ask_volume=5, num_trades=1, source=SOURCE_HISTORY,
    )


@pytest.fixture
async def sqlite_repo():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", poolclass=StaticPool)
    async with engine.begin() as conn:
        await conn.run_sync(MinuteBarModel.__table__.create)
    maker = async_sessionmaker(engine, expire_on_commit=False)
    async with maker() as session:
        session.add_all([
            MinuteBarModel(
                timestamp=datetime.fromtimestamp(epoch, tz=_UTC), instrument=instrument,
                exchange="COMEX", open=1.0, high=1.5, low=0.5, close=1.0, volume=10,
                bid_volume=5, ask_volume=5, num_trades=1, source=SOURCE_HISTORY,
            )
            for instrument, epochs in _CONTRACT_BARS.items()
            for epoch in epochs
        ])
        await session.commit()
    try:
        yield BarRepository(session_factory=maker)
    finally:
        await engine.dispose()


@pytest.fixture(params=["fake", "sqlite"])
def contract_repo(request):
    if request.param == "fake":
        return _TapeRepo({k: [_bar(e) for e in v] for k, v in _CONTRACT_BARS.items()})
    return request.getfixturevalue("sqlite_repo")


# SQLite reads a stored stamp back shifted by the host's UTC offset, so these
# assert differences between epochs read through one path, never an epoch.
@pytest.mark.medium
async def test_the_fake_repository_reads_as_the_real_one_does(contract_repo):
    sources = (SOURCE_HISTORY,)
    span = await contract_repo.load_range("GCZ6", _E0 + 60, _E0 + 120, sources=sources)
    exact = await contract_repo.load_range("GCZ6", _E0 + 60, _E0 + 60, sources=sources)
    everything = await contract_repo.load_range("GCZ6", _E0, _E0 + 120, sources=sources)
    latest = await contract_repo.latest_epoch("GCZ6", sources=sources)
    assert [b.epoch - span[0].epoch for b in span] == [0, 60]
    assert len(exact) == 1
    assert (latest - everything[0].epoch, latest) == (120, everything[-1].epoch)
    assert await contract_repo.latest_epoch("GCH7", sources=sources) is None
