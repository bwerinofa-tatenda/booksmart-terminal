"""The first screen's pull, admission and split (tasks/first-screen-2026-09-25.md, P2 to P6).

The module is loaded with ``importlib`` so the red commit passes ruff's import sort (Decision 20).
"""

from __future__ import annotations

import importlib
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

import pytest

from booksmart.products.registry import get_product

data = importlib.import_module("scripts.first_screen_data")

ET = ZoneInfo("America/New_York")
UTC = timezone.utc


def _day_bars(day, instrument, volume, missing=()):
    start = datetime.combine(day - timedelta(days=1), time(18, 0), tzinfo=ET).astimezone(UTC)
    skipped = set(missing)
    return [
        data.MinuteBar(
            start + timedelta(minutes=m), instrument, 100.0, 100.25, 99.75, 100.0, volume, 0.0
        )
        for m in data.grid_minutes(get_product("ES").market_hours)
        if m not in skipped
    ]


def test_frozen_lists_hold_the_measured_counts():
    counts = {product: len(data.frozen_admitted(product)) for product in ("GC", "ES", "NQ")}
    assert counts == {"GC": 115, "ES": 61, "NQ": 62}


def test_nq_list_is_the_es_list_plus_july_31():
    es = {(day, contract[2:]) for day, contract in data.frozen_admitted("ES")}
    nq = {(day, contract[2:]) for day, contract in data.frozen_admitted("NQ")}
    assert nq - es == {(date(2026, 7, 31), "U6")}
    assert es - nq == set()


@pytest.mark.parametrize(
    ("product", "discovery", "holdout", "first_discovery", "first_holdout"),
    [
        ("GC", 64, 31, date(2026, 5, 1), date(2026, 8, 11)),
        ("ES", 28, 13, date(2026, 7, 20), date(2026, 8, 28)),
        ("NQ", 28, 14, date(2026, 7, 20), date(2026, 8, 27)),
    ],
)
def test_split_matches_p6(product, discovery, holdout, first_discovery, first_holdout):
    split = data.split_sessions([day for day, _ in data.frozen_admitted(product)])
    assert (len(split.warmup), len(split.discovery), len(split.holdout)) == (20, discovery, holdout)
    assert (split.discovery[0], split.holdout[0]) == (first_discovery, first_holdout)
    assert split.holdout[-1] == date(2026, 9, 24)


def test_half_days_keeps_the_halves_apart():
    split = data.split_sessions([day for day, _ in data.frozen_admitted("GC")])
    assert data.half_days(split, "discovery") == split.discovery
    assert data.half_days(split, "holdout") == split.holdout
    assert set(split.discovery) & set(split.holdout) == set()
    with pytest.raises(ValueError, match="half"):
        data.half_days(split, "both")


def test_pull_reads_only_rows_written_by_data_as_of():
    sql = data.pull_sql("GC")
    assert sql.startswith("COPY (SELECT ")
    assert f"created_at <= '{data.DATA_AS_OF.isoformat()}'" in sql
    assert f"timestamp < '{data.PULL_END.isoformat()}'" in sql
    assert "timestamp >= '2026-03-31T22:00:00+00:00'" in sql
    assert "left(instrument, 2) = 'GC'" in sql


def test_es_pull_starts_at_the_session_before_june_1():
    assert "timestamp >= '2026-05-31T22:00:00+00:00'" in data.pull_sql("ES")


def test_trading_date_and_session_minute():
    stamps = [
        datetime(2026, 4, 1, 22, 0, tzinfo=UTC),
        datetime(2026, 4, 2, 13, 30, tzinfo=UTC),
        datetime(2026, 4, 2, 20, 59, tzinfo=UTC),
    ]
    assert [data.trading_date(at, ET) for at in stamps] == [date(2026, 4, 2)] * 3
    assert [data.session_minute(at, ET) for at in stamps] == [0, 930, 1379]


def test_parse_bars_reads_delta_as_bid_minus_ask():
    (bar,) = data.parse_bars("2026-04-01 22:00:00+00,GCM6,100.5,101.0,100.0,100.8,120,70,50\n")
    assert bar.at == datetime(2026, 4, 1, 22, 0, tzinfo=UTC)
    assert (bar.instrument, bar.open, bar.high, bar.low, bar.close) == (
        "GCM6", 100.5, 101.0, 100.0, 100.8
    )
    assert (bar.volume, bar.delta) == (120.0, 20.0)


def test_es_grid_skips_the_halt_and_a_hole_runs_across_it():
    grid = data.grid_minutes(get_product("ES").market_hours)
    assert len(grid) == 1365
    assert [m in grid for m in (1334, 1335, 1349, 1350)] == [True, False, False, True]
    present = set(grid) - set(range(1330, 1335)) - set(range(1350, 1360))
    assert data.longest_hole(present, grid) == 15


def test_gc_grid_is_the_whole_session():
    assert data.grid_minutes(get_product("GC").market_hours) == list(range(1380))


def test_admission_applies_the_hole_the_volume_and_the_expiry_week():
    full, hole_15, hole_16 = date(2026, 7, 20), date(2026, 7, 21), date(2026, 7, 22)
    thin, expiry = date(2026, 7, 23), date(2026, 9, 15)
    bars = (
        _day_bars(full, "ESU6", 10.0)
        + _day_bars(full, "ESZ6", 1.0)
        + _day_bars(hole_15, "ESU6", 10.0, missing=range(600, 615))
        + _day_bars(hole_16, "ESU6", 10.0, missing=range(600, 616))
        + _day_bars(thin, "ESU6", 4.0)
        + _day_bars(expiry, "ESU6", 10.0)
    )
    assert data.admitted_sessions(bars, "ES") == [(full, "ESU6"), (hole_15, "ESU6")]


def test_check_admitted_stops_on_one_changed_date_or_contract():
    frozen = data.frozen_admitted("GC")
    assert data.check_admitted("GC", frozen) is None
    with pytest.raises(SystemExit, match="2026-09-24"):
        data.check_admitted("GC", frozen[:-1])
    with pytest.raises(SystemExit, match="GCQ6"):
        data.check_admitted("GC", [*frozen[:-1], (date(2026, 9, 24), "GCQ6")])


def test_session_bars_keep_the_contract_from_the_evening_before():
    day, following = date(2026, 7, 21), date(2026, 7, 22)
    bars = (
        _day_bars(day, "ESU6", 10.0)
        + _day_bars(day, "ESZ6", 1.0)
        + _day_bars(following, "ESU6", 10.0)
    )
    grouped = data.session_bars(bars, [(day, "ESU6")], ET)
    assert list(grouped) == [(day, "ESU6")]
    kept = grouped[(day, "ESU6")]
    assert len(kept) == 1365
    assert (kept[0].at, kept[-1].at) == (
        datetime(2026, 7, 20, 22, 0, tzinfo=UTC),
        datetime(2026, 7, 21, 20, 59, tzinfo=UTC),
    )
