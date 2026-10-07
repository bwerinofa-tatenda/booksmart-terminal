"""The loader's reads, against rows the half-hour chime application's own readers returned."""

import gzip
import json
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from booksmart.core.models import LargeTradeAlertModel, LiquidityKeyLevelModel
from booksmart.feeds.bars import SOURCE_HISTORY, SOURCE_LIVE, Bar
from booksmart.news.store import upsert_news_item
from booksmart.outlook.facts import OutlookUnavailable
from booksmart.outlook.loader import SheetInputs, load_inputs, session_fields
from booksmart.products.registry import get_product_by_root

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "outlook"
AS_OF = datetime(2026, 10, 2, 14, 2, 30, tzinfo=timezone.utc)
REF = 1790949750
MH = get_product_by_root("GC").market_hours
CONTRACT = "GCZ6"
NO_BARS = "No GC minute bars in the 24 hours before the request."

INT_KEYS = {
    "epoch", "ny_min", "sess_start", "sess_end", "volume", "bid_volume", "ask_volume",
    "avg_volume", "max_volume", "trade_volume", "threshold_contracts", "ref_epoch",
    "last_bar_epoch",
}
FLOAT_KEYS = {
    "open", "high", "low", "close", "price_zone", "bucket_start", "bucket_end",
    "persistence_pct", "price",
}
TEXT_KEYS = {"ny", "ny_hm", "role", "trend", "side", "instrument", "ref_ny"}


def _at(offset: int) -> datetime:
    return AS_OF + timedelta(seconds=offset)


def _bar(epoch: int, *, volume: int = 10, bid_volume: int = 4, ask_volume: int = 6) -> Bar:
    return Bar(epoch, 4170.0, 4171.0, 4169.0, 4170.5, volume, bid_volume, ask_volume, 3, SOURCE_LIVE)


class _FakeBarRepo:
    """Returns what the test gave it and records what it was asked for."""

    def __init__(self, contract: str | None = CONTRACT, bars: list[Bar] | None = None) -> None:
        self.contract = contract
        self.bars = [_bar(REF - 150), _bar(REF - 90)] if bars is None else bars
        self.resolve_calls: list[tuple] = []
        self.load_calls: list[tuple] = []

    async def resolve_front_month_instrument(self, root, start_epoch, end_epoch, *, sources):
        self.resolve_calls.append((root, start_epoch, end_epoch, set(sources)))
        return self.contract

    async def load_range(self, instrument, start_epoch, end_epoch, *, sources):
        self.load_calls.append((instrument, start_epoch, end_epoch, set(sources)))
        return self.bars


@pytest.fixture
async def store():
    from booksmart.core import booksmart_data as bd
    from booksmart.core import (
        booksmart_data_models,  # noqa: F401
        models,  # noqa: F401
    )
    from booksmart.core.database import Base

    await bd.init_booksmart_data("sqlite+aiosqlite://")
    async with bd.get_bd_engine().begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    try:
        yield bd
    finally:
        await bd.close_booksmart_data()


async def _add(bd, *rows) -> None:
    async with bd.get_bd_session() as session:
        for row in rows:
            session.add(row)
        await session.commit()


async def _load(bd, repo: _FakeBarRepo, *, frame: str = "30m", as_of: datetime = AS_OF) -> SheetInputs:
    return await load_inputs(
        root="GC",
        as_of=as_of,
        frame=frame,
        bar_repo=repo,
        pg_session_factory=bd.get_bd_session,
        market_hours=MH,
    )


def _level(offset: int, price_zone: float, avg_volume: int, **over) -> LiquidityKeyLevelModel:
    values = {
        "timestamp": _at(offset),
        "instrument": CONTRACT,
        "price_zone": price_zone,
        "zone_width_ticks": 10,
        "avg_volume": avg_volume,
        "role": "support",
        "event_type": "SNAPSHOT",
    }
    values.update(over)
    return LiquidityKeyLevelModel(**values)


def _print(offset: int, trade_id: str, **over) -> LargeTradeAlertModel:
    values = {
        "ts": _at(offset),
        "instrument": CONTRACT,
        "trade_id": trade_id,
        "threshold_contracts": 20,
        "trade_volume": 25,
        "side": "BUY",
        "price": 4171.5,
    }
    values.update(over)
    return LargeTradeAlertModel(**values)


@pytest.mark.parametrize("stem", ("gc_30m", "gc_4h", "es_30m"))
def test_session_fields_equal_the_applications_for_every_captured_bar(stem):
    with gzip.open(FIXTURES / f"{stem}.json.gz", "rt", encoding="utf-8") as handle:
        fixture = json.load(handle)
    market_hours = get_product_by_root(fixture["product"]).market_hours
    for bar in fixture["bars"]:
        got = session_fields(datetime.fromtimestamp(bar["epoch"], tz=timezone.utc), market_hours)
        for key in ("ny", "ny_min", "sess_start", "sess_end"):
            assert got[key] == bar[key], (
                f"{stem}: the bar at epoch {bar['epoch']} has {key} {bar[key]!r} in the "
                f"application and {got[key]!r} in the port"
            )


async def test_the_contract_is_asked_for_over_the_last_day_on_both_sources(store):
    repo = _FakeBarRepo()
    await _load(store, repo)
    assert repo.resolve_calls == [("GC", 1790863351, 1790949750, {SOURCE_LIVE, SOURCE_HISTORY})]


@pytest.mark.parametrize(("frame", "start"), (("30m", 1790517751), ("4h", 1790085751)))
async def test_bars_are_asked_for_over_the_frames_lookback(store, frame, start):
    repo = _FakeBarRepo()
    await _load(store, repo, frame=frame)
    assert repo.load_calls == [(CONTRACT, start, 1790949690, {SOURCE_LIVE, SOURCE_HISTORY})]


async def test_no_contract_is_refused_in_the_applications_words(store):
    repo = _FakeBarRepo(contract=None)
    with pytest.raises(OutlookUnavailable) as raised:
        await _load(store, repo)
    assert str(raised.value) == NO_BARS
    assert repo.load_calls == []


async def test_no_bar_before_the_last_minute_is_refused_the_same_way(store):
    with pytest.raises(OutlookUnavailable) as raised:
        await _load(store, _FakeBarRepo(bars=[]))
    assert str(raised.value) == NO_BARS


async def test_resolved_carries_the_reference_and_the_last_bar(store):
    inputs = await _load(store, _FakeBarRepo(bars=[_bar(1790949600), _bar(1790949660)]))
    assert inputs.resolved["instrument"] == CONTRACT
    assert inputs.resolved["ref_epoch"] == 1790949750
    assert inputs.resolved["ref_ny"] == "2026-10-02 10:02"
    assert inputs.resolved["last_bar_epoch"] == 1790949660


async def test_a_fraction_of_a_second_is_cut_from_the_reference(store):
    as_of = datetime(2026, 10, 2, 14, 2, 30, 900000, tzinfo=timezone.utc)
    inputs = await _load(store, _FakeBarRepo(), as_of=as_of)
    assert inputs.resolved["ref_epoch"] == 1790949750


async def test_a_bar_row_carries_the_applications_keys(store):
    bars = [_bar(1790949600, volume=12, bid_volume=7, ask_volume=5)]
    row = (await _load(store, _FakeBarRepo(bars=bars))).bars[0]
    assert row["epoch"] == 1790949600
    assert row["ny"] == "2026-10-02 10:00"
    assert row["ny_min"] == 600
    assert row["sess_start"] == 1790892000
    assert row["sess_end"] == 1790974800
    assert row["bid_volume"] == 7
    assert row["ask_volume"] == 5


async def test_the_bar_rows_are_made_off_the_event_loop(store, monkeypatch):
    threads: dict[int, int] = {}

    def recording_fields(ts, market_hours):
        threads[int(ts.timestamp())] = threading.get_ident()
        return session_fields(ts, market_hours)

    monkeypatch.setattr("booksmart.outlook.loader.session_fields", recording_fields)
    loop_thread = threading.get_ident()
    bar_epochs = [1790949600, 1790949660]
    await _load(store, _FakeBarRepo(bars=[_bar(epoch) for epoch in bar_epochs]))
    for epoch in bar_epochs:
        assert epoch in threads, f"the row for the bar at epoch {epoch} was never made"
        assert threads[epoch] != loop_thread, (
            f"the row for the bar at epoch {epoch} was made on the event loop's thread"
        )


async def test_the_book_is_the_newest_snapshot_and_only_it(store):
    await _add(
        store,
        _level(-600, 4150.0, 40),
        _level(-60, 4180.0, 50),
        _level(-60, 4160.0, 30),
        _level(-63, 4170.0, 20),
        _level(-65, 4175.0, 20),
        _level(-60, 4190.0, 0),
        _level(-60, 4200.0, 60, event_type="REMOVED"),
        _level(-30, 4230.0, 60, event_type="REMOVED"),
        _level(-60, 4210.0, 60, instrument="GCG7"),
        _level(30, 4220.0, 60),
    )
    book = (await _load(store, _FakeBarRepo())).book
    assert [row["price_zone"] for row in book] == [4160.0, 4170.0, 4180.0]
    assert [row["epoch"] for row in book] == [1790949690, 1790949687, 1790949690]


@pytest.mark.parametrize(("age", "rows"), ((90_000, 0), (86_400, 0), (86_399, 1)))
async def test_a_snapshot_a_day_old_is_not_read(store, age, rows):
    await _add(store, _level(-age, 4160.0, 30))
    book = (await _load(store, _FakeBarRepo())).book
    assert len(book) == rows, f"a snapshot {age} s old gave {len(book)} book rows"


@pytest.mark.parametrize(
    ("frame", "epochs"),
    (
        ("30m", [1790946151, 1790949740, 1790949750]),
        ("4h", [1790935351, 1790946150, 1790946151, 1790949740, 1790949750]),
    ),
)
async def test_prints_stop_at_the_reference_and_cover_the_frames_longest_window(
    store, frame, epochs
):
    offsets = (-14400, -14399, -3600, -3599, -10, 0, 1)
    await _add(
        store,
        *[_print(offset, f"t{number}") for number, offset in enumerate(offsets)],
        _print(-10, "other", instrument="GCG7"),
    )
    prints = (await _load(store, _FakeBarRepo(), frame=frame)).prints
    assert [row["epoch"] for row in prints] == epochs


@pytest.mark.parametrize("frame", ("session", "day"))
async def test_the_session_and_day_frames_load_ten_days_of_bars(store, frame):
    repo = _FakeBarRepo()
    await _load(store, repo, frame=frame)
    assert repo.load_calls == [(CONTRACT, 1790085751, 1790949690, {SOURCE_LIVE, SOURCE_HISTORY})]


@pytest.mark.parametrize(("frame", "hours"), (("session", 72), ("day", 24)))
async def test_prints_reach_back_far_enough_for_the_frames_sessions(store, frame, hours):
    span = hours * 3600
    await _add(store, _print(-span, "at-the-edge"), _print(-span + 1, "inside"), _print(-10, "new"))
    prints = (await _load(store, _FakeBarRepo(), frame=frame)).prints
    assert [row["epoch"] for row in prints] == [REF - span + 1, REF - 10], (
        f"the {frame} frame reads prints over {hours} hours"
    )


async def _release(offset: int, title: str, *, impact: str = "3", country: str = "USD") -> None:
    await upsert_news_item(
        kind="econ_event",
        natural_key=f"{title}|{offset}",
        title=title,
        source="test",
        event_time=_at(offset),
        impact=impact,
        country=country,
    )


@pytest.mark.parametrize("frame", ("session", "day"))
async def test_the_calendar_read_keeps_high_impact_usd_releases_a_day_either_side(store, frame):
    await _release(-86400, "Day before, on the edge")
    await _release(-86401, "Too old")
    await _release(1650, "Unemployment Claims")
    await _release(1650, "Medium impact", impact="2")
    await _release(1650, "BOE Rate Decision", country="GBP")
    await _release(86399, "Tomorrow, inside")
    await _release(86400, "Too far ahead")
    events = (await _load(store, _FakeBarRepo(), frame=frame)).events
    assert [(row["name"], row["epoch"]) for row in events] == [
        ("Day before, on the edge", REF - 86400),
        ("Unemployment Claims", REF + 1650),
        ("Tomorrow, inside", REF + 86399),
    ]
    assert events[1]["ny_hm"] == "10:30"


@pytest.mark.parametrize("frame", ("session", "day"))
async def test_an_empty_calendar_is_an_empty_list(store, frame):
    assert (await _load(store, _FakeBarRepo(), frame=frame)).events == []


@pytest.mark.parametrize("frame", ("session", "day"))
async def test_a_calendar_store_that_isnt_ready_reads_as_not_read(store, frame, monkeypatch):
    await _release(1650, "Unemployment Claims")
    monkeypatch.setattr("booksmart.outlook.loader.bd_ready", lambda: False)
    events = (await _load(store, _FakeBarRepo(), frame=frame)).events
    assert events is None, "an unreadable calendar must not look like a calendar with no release"


@pytest.mark.parametrize("frame", ("30m", "4h"))
async def test_the_candle_frames_read_no_calendar(store, frame):
    await _release(1650, "Unemployment Claims")
    assert (await _load(store, _FakeBarRepo(), frame=frame)).events is None


async def test_a_print_row_carries_the_applications_keys(store):
    ts = datetime(2026, 10, 2, 13, 47, 10, tzinfo=timezone.utc)
    await _add(store, _print(0, "t1", ts=ts))
    (row,) = (await _load(store, _FakeBarRepo())).prints
    assert row["epoch"] == 1790948830
    assert row["ny_hm"] == "09:47"
    assert row["side"] == "BUY"
    assert row["trade_volume"] == 25
    assert row["price"] == 4171.5
    assert row["threshold_contracts"] == 20


async def test_numbers_arrive_as_numbers_and_a_null_text_as_an_empty_string(store):
    await _add(
        store,
        _level(-60, 4160.0, 30, persistence_pct=0.75, trend=None, max_volume=45,
               bucket_start=4159.0, bucket_end=4161.0),
        _print(-10, "t1", threshold_contracts=None),
    )
    inputs = await _load(store, _FakeBarRepo(bars=[_bar(REF - 90)]))
    assert inputs.book[0]["trend"] == ""
    assert inputs.prints[0]["threshold_contracts"] is None
    rows = {
        "resolved": inputs.resolved,
        "bar": inputs.bars[0],
        "book": inputs.book[0],
        "print": inputs.prints[0],
    }
    for name, row in rows.items():
        for key, value in row.items():
            if value is None:
                continue
            want = int if key in INT_KEYS else float if key in FLOAT_KEYS else str
            assert key in INT_KEYS | FLOAT_KEYS | TEXT_KEYS, f"{name}: {key} is not in the key table"
            assert type(value) is want, (
                f"{name}: {key} is {type(value).__name__}, and the key table says {want.__name__}"
            )
