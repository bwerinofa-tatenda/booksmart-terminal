"""The walk-forward tuner end to end on synthetic sessions: halves, frozen point and outputs.

The rules are the CONTRACT in ``tasks/walk-forward-tuner-2026-09-26.md``. The module is loaded
with ``importlib`` so the red commit passes ruff's import sort, as in the first screen's tests.
"""

from __future__ import annotations

import csv
import importlib
import io
from dataclasses import replace
from datetime import date, timedelta

import pytest

from booksmart.products.registry import get_product
from scripts import first_screen as fs
from scripts.first_screen_arms import Firing
from scripts.first_screen_data import MinuteBar, half_days, session_start, split_sessions

wf = importlib.import_module("scripts.walk_forward_tuner")

HOURS = get_product("GC").market_hours


def _weekdays(start, count):
    days, day = [], start
    while len(days) < count:
        if day.weekday() < 5:
            days.append(day)
        day += timedelta(days=1)
    return days


DAYS = _weekdays(date(2026, 6, 1), 24)


def _session_bars(day):
    start = session_start(day, HOURS.tz)
    bars = []
    for m in range(900, 1380):
        price = 100.0 if m < 990 else 101.9
        values = (price, price, price, price, 10.0, 0.0)
        if m == 990:
            values = (100.0, 102.0, 99.9, 101.9, 100.0, -10.0)
        bars.append(MinuteBar(start + timedelta(minutes=m), "GCQ6", *values))
    return bars


def _no_control(trades):
    return [replace(t, control=None) for t in trades]


@pytest.fixture(scope="module")
def synthetic():
    bars = [bar for day in DAYS for bar in _session_bars(day)]
    admitted = [(day, "GCQ6") for day in DAYS]
    patch = pytest.MonkeyPatch()
    patch.setattr(wf, "TRAIN", 1)
    patch.setattr(wf, "STEP", 1)
    try:
        run = wf.tune(bars, admitted)
    finally:
        patch.undo()
    first = fs.score_sessions("GC", bars, admitted, "discovery")
    return {"bars": bars, "admitted": admitted, "run": run, "first": first}


def test_the_tuner_scores_only_discovery_sessions(synthetic):
    run = synthetic["run"]
    discovery = half_days(split_sessions(DAYS), "discovery")
    assert run.days == discovery
    assert [f.test for f in run.plan] == [discovery[1:2], discovery[2:3]]
    traded = {t.day for r in run.arms.values() for t in r.tuned + r.fixed}
    assert traded != set()
    assert traded == set(discovery[1:])


def _flat(day, minutes):
    start = session_start(day, HOURS.tz)
    return [
        MinuteBar(start + timedelta(minutes=m), "GCQ6", 100.0, 100.0, 100.0, 100.0, 10.0, 0.0)
        for m in minutes
    ]


def test_a_discovery_trade_cannot_read_the_first_holdout_session(monkeypatch):
    days = _weekdays(date(2026, 6, 1), 26)
    admitted = [(day, "GCQ6") for day in days]
    bars = [bar for day in days for bar in _flat(day, range(900, 930))]
    bars += [bar for day in days[20:24] for bar in _flat(day, range(1300, 1380))]
    bars += [bar for day in days[21:25] for bar in _flat(day, range(200))]

    def late(ctx):
        return [Firing("A4", "LONG", 1300, 90.0, None, 1285)] if ctx.session.day == days[23] else []

    quiet = dict.fromkeys(fs.DETECTORS, lambda ctx: [])
    monkeypatch.setattr(fs, "DETECTORS", {**quiet, "A4": late})
    contexts = fs.half_contexts("GC", bars, admitted, "discovery")
    uncapped, _ = fs.scored_trades("A4", contexts, fs.tapes_of(bars), HOURS, "GC")
    assert [t.day for t in uncapped] == [days[23]]
    monkeypatch.setattr(wf, "TRAIN", 1)
    monkeypatch.setattr(wf, "STEP", 1)
    run = wf.tune(bars, admitted)
    assert days[23] in {day for fold in run.plan for day in fold.test}
    read_past = [t.day for t in run.arms["A4"].fixed + run.arms["A4"].tuned]
    assert read_past == [], "a discovery trade was scored on the first holdout session's bars"


def test_the_frozen_point_reproduces_the_first_screen(synthetic):
    run, first = synthetic["run"], synthetic["first"]
    tested = {day for fold in run.plan for day in fold.test}
    for arm in ("F1", "F4", "A4", "A5"):
        expected = [t for t in first.trades[arm] if t.day in tested]
        assert _no_control(run.arms[arm].fixed) == _no_control(expected)


def test_target_r_reaches_the_scored_trades(synthetic):
    contexts = fs.half_contexts("GC", synthetic["bars"], synthetic["admitted"], "discovery")
    params = replace(wf.FROZEN, target_r=3.0)
    tapes = fs.tapes_of(synthetic["bars"])
    tuned = [replace(c, params=params) for c in contexts]
    trades, _ = fs.scored_trades("A4", tuned, tapes, HOURS, "GC")
    assert trades != []
    assert all(t.reach == pytest.approx(3.0 * t.d) for t in trades)


def test_the_upper_percentile_reaches_each_context():
    bars = []
    for k, day in enumerate(DAYS):
        start = session_start(day, HOURS.tz)
        for m in range(985, 1001):
            delta = -(k + 1.0) if m == 990 else 0.0
            bars.append(MinuteBar(start + timedelta(minutes=m), "GCQ6", *[100.0] * 4, 10.0, delta))
    admitted = [(day, "GCQ6") for day in DAYS]
    low = fs.half_contexts("GC", bars, admitted, "discovery", 80)
    high = fs.half_contexts("GC", bars, admitted, "discovery", 95)
    assert (low[0].norms.p90["d15"][33], high[0].norms.p90["d15"][33]) == (16.0, 19.0)


def test_the_c1_cells_and_slot_tests_use_the_tuner_family(synthetic, monkeypatch):
    monkeypatch.setattr(fs, "eligible", lambda stats: True)
    monkeypatch.setattr(fs, "slot_test", lambda arm, product, trades, family: family)
    cells, tests = wf.c1_results(synthetic["run"])
    assert len(cells) == 40
    (a4,) = [r for r in cells if (r.arm, r.cell) == ("A4", "ALL")]
    assert a4.bar == pytest.approx(fs.pass_bar(a4.stats.sessions, 48))
    assert tests != []
    assert set(tests) == {48}


def test_the_outputs_hold_every_tested_trade_and_every_section(synthetic):
    run = synthetic["run"]
    rows = list(csv.DictReader(io.StringIO(wf.trades_csv(run))))
    expected = sum(len(r.tuned) + len(r.fixed) for r in run.arms.values())
    assert len(rows) == expected
    assert {row["series"] for row in rows} == {"tuned", "fixed"}
    assert {row["fold"] for row in rows} == {"1", "2"}
    text = wf.report(run, "abc1234")
    headings = [line for line in text.splitlines() if line.startswith("#")]
    assert headings == [
        "# Walk-forward tuner results",
        "## Tuned against its control",
        "## Tuned against fixed",
        "## Parameter stability",
    ]
