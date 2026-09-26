"""The first screen's cells, pass rule, timing test, runs, guards and report (P11 to P14).

The rules are the CONTRACT in ``tasks/first-screen-2026-09-25.md``. The module is loaded with
``importlib`` so the red commit passes ruff's import sort (Decision 20).
"""

from __future__ import annotations

import csv
import importlib
import io
from dataclasses import replace
from datetime import date, datetime, time, timedelta, timezone

import numpy as np
import pytest

from booksmart.products.registry import get_product
from scripts.first_screen_data import MinuteBar, session_start
from scripts.first_screen_scoring import Trade
from scripts.score_state_expectancy import CellStats

fs = importlib.import_module("scripts.first_screen")

TZ = get_product("GC").market_hours.tz
KEY = ("A4", "GC", "ALL")


def _weekdays(start, count):
    days, day = [], start
    while len(days) < count:
        if day.weekday() < 5:
            days.append(day)
        day += timedelta(days=1)
    return days


DAYS = _weekdays(date(2026, 6, 1), 26)


def _trade(day, net, control=0.0, minute=950):
    at = datetime.combine(day, time(14, 0), tzinfo=timezone.utc)
    return Trade(
        arm="A4",
        product="GC",
        day=day,
        side="LONG",
        key=0,
        entry_at=at,
        minute=minute,
        d=6.0,
        reach=12.0,
        kind="TIMEOUT",
        gross=net,
        net=net,
        exit_at=at,
        control=control,
    )


def _stats(n=30, sessions=5, e_net=0.5, e_ctrl=0.1):
    return CellStats(
        n=n,
        sessions=sessions,
        win_rate=0.5,
        avg_win=None,
        avg_loss=None,
        e_gross=e_net,
        e_net=e_net,
        e_ctrl=e_ctrl,
        z0=0.0,
        zc=0.0,
        ambiguous=0,
    )


def _session_bars(day):
    start = session_start(day, TZ)
    bars = []
    for m in range(900, 1380):
        price = 100.0 if m < 990 else 101.9
        values = (price, price, price, price, 10.0, 0.0)
        if m == 990:
            values = (100.0, 102.0, 99.9, 101.9, 100.0, -10.0)
        bars.append(MinuteBar(start + timedelta(minutes=m), "GCQ6", *values))
    return bars


@pytest.fixture(scope="module")
def synthetic():
    bars = [bar for day in DAYS for bar in _session_bars(day)]
    admitted = [(day, "GCQ6") for day in DAYS]
    return {half: fs.score_sessions("GC", bars, admitted, half) for half in ("discovery", "holdout")}


def test_the_family_is_132_and_each_arm_has_ten_cells():
    assert (fs.FAMILY, len(fs.CELLS)) == (132, 10)


def test_the_holdout_family_is_the_number_of_passed_cells():
    assert fs.family_of(None) == 132
    assert fs.family_of({KEY, ("A5", "ES", "Mon")}) == 2


def test_bucket_edges_follow_p11():
    minutes = (0, 929, 930, 989, 990, 1259, 1260, 1379)
    assert [fs.bucket(m) for m in minutes] == [
        "overnight",
        "overnight",
        "cash_open",
        "cash_open",
        "midday",
        "midday",
        "close",
        "close",
    ]


def test_a_trade_counts_in_all_its_bucket_and_its_trading_weekday():
    evening = datetime(2026, 6, 4, 23, 40, tzinfo=timezone.utc)
    trade = replace(_trade(date(2026, 6, 5), 0.0, minute=100), entry_at=evening)
    assert fs.cells_of(trade) == ("ALL", "overnight", "Fri")


def test_the_bar_is_bonferroni_over_the_family():
    bars = [fs.pass_bar(sessions, 132) for sessions in (5, 28, 64)]
    assert bars == pytest.approx([9.256, 3.796, 3.540], abs=1e-3)


@pytest.mark.parametrize(
    ("changes", "t0", "tc", "expected"),
    [
        ({}, 4.0, 4.0, True),
        ({}, 4.0, 3.9, False),
        ({}, 3.9, 4.0, False),
        ({"e_net": -0.1, "e_ctrl": -0.5}, 4.0, 4.0, False),
        ({"e_ctrl": 0.6}, 4.0, 4.0, False),
        ({"n": 29}, 4.0, 4.0, False),
        ({"sessions": 4}, 4.0, 4.0, False),
    ],
)
def test_a_cell_passes_only_when_every_clause_holds(changes, t0, tc, expected):
    assert fs.passes(_stats(**changes), t0, tc, 4.0) is expected


@pytest.mark.parametrize(("spread", "expected"), [(0.25, False), (0.125, True)])
def test_the_cr1_factor_decides_a_cell_just_over_the_bar(spread, expected):
    means = [1.0, 1.0 + spread, 1.0 - spread, 1.0 + spread, 1.0 - spread]
    trades = [_trade(DAYS[g], mean) for g, mean in enumerate(means) for _ in range(6)]
    result = fs.cell_result("A4", "GC", "ALL", trades, fs.FAMILY)
    assert result.passed is expected
    assert result.bar == pytest.approx(9.256, abs=1e-3)


def test_the_slot_statistic_weights_each_slot_by_its_count():
    values = np.array([1.0, 1.0, 1.0, -3.0])
    assert fs.slot_statistic(values, np.array([0, 0, 0, 1])) == pytest.approx(12.0)


def test_the_permutation_p_is_one_when_each_session_trades_in_one_slot():
    values = np.array([1.0, -1.0, 0.8, -0.6, 0.5, 0.2])
    slots = np.array([0, 1, 0, 1, 2, 2])
    sessions = np.array([1, 2, 1, 2, 3, 3])
    assert fs.permutation_p(values, slots, sessions) == 1.0


def test_a_slot_test_passes_at_the_permutation_floor():
    trades = [_trade(DAYS[0], 1.0, minute=5)] * 15 + [_trade(DAYS[0], -1.0, minute=35)] * 15
    result = fs.slot_test("A4", "GC", trades, fs.FAMILY)
    assert result.n == 30
    assert result.p == pytest.approx(1 / 20_000)
    assert result.passed is True


def test_a_slot_test_fails_between_the_bonferroni_level_and_five_percent():
    pairs = ((1.0, 5), (-1.0, 35))
    trades = [_trade(DAYS[g], net, minute=m) for g in range(10) for net, m in pairs]
    result = fs.slot_test("A4", "GC", trades, fs.FAMILY)
    assert 0.05 / 132 < result.p < 0.05
    assert result.passed is False


def test_slots_under_30_trades_are_reported_and_not_tested():
    trades = [_trade(DAYS[g % 5], 0.1 * g, minute=5) for g in range(30)]
    trades += [_trade(DAYS[g % 5], 0.0, minute=35) for g in range(29)]
    rows = fs.slot_rows(trades)
    assert [(row[0], row[1], row[-1]) for row in rows] == [
        ("0", "30", "candidate"),
        ("1", "29", "not tested"),
    ]


def test_runs_count_the_runs_the_streaks_and_z():
    result = fs.runs_summary([True, True, False, False, False, True])
    counts = (result.sessions, result.wins, result.runs, result.longest_win, result.longest_loss)
    assert counts == (6, 3, 3, 2, 3)
    assert result.z == pytest.approx(-0.9129, abs=1e-4)


@pytest.mark.parametrize("wins", [[], [True, True], [True, False]])
def test_runs_have_no_z_without_a_variance(wins):
    assert fs.runs_summary(wins).z is None


def test_a_session_wins_when_its_mean_net_r_is_above_zero():
    trades = [
        _trade(DAYS[1], 0.5),
        _trade(DAYS[0], -0.1),
        _trade(DAYS[1], -0.2),
        _trade(DAYS[2], 0.0),
    ]
    assert fs.session_wins(trades) == [False, True, False]


def test_the_chance_expectation_counts_eligible_cells_and_tests_run():
    assert fs.chance_expectation(40, 5, 132) == pytest.approx(0.0170455, abs=1e-6)


@pytest.mark.parametrize(
    ("done", "dirty", "expected"),
    [
        (True, [], "discovery spent"),
        (False, [" M scripts/first_screen.py"], "code uncommitted"),
        (False, [], None),
    ],
)
def test_discovery_refuses_a_second_pass_and_uncommitted_code(done, dirty, expected):
    assert fs.discovery_refusal(done, dirty) == expected


@pytest.mark.parametrize(
    ("committed", "changed", "done", "passed", "expected"),
    [
        (False, [], False, {KEY}, "discovery uncommitted"),
        (True, ["scripts/first_screen_arms.py"], False, {KEY}, "code changed"),
        (True, [], True, {KEY}, "holdout spent"),
        (True, [], False, set(), "nothing passed"),
        (True, [], False, {KEY}, None),
    ],
)
def test_the_holdout_runs_once_on_committed_discovery_results(
    committed, changed, done, passed, expected
):
    assert fs.holdout_refusal(committed, changed, done, passed) == expected


def test_passed_cells_reads_back_what_the_csv_wrote():
    passed = fs.CellResult("A4", "GC", "ALL", _stats(), 4.0, 4.0, 3.9, True)
    failed = fs.CellResult("A5", "GC", "ALL", _stats(), 1.0, 1.0, 3.9, False)
    empty = fs.CellResult("F1", "ES", "Mon", None, 0.0, 0.0, None, False)
    assert fs.passed_cells(fs.cells_csv("discovery", [passed, failed, empty])) == {KEY}


def test_each_half_trades_only_its_own_sessions(synthetic):
    discovery, holdout = synthetic["discovery"], synthetic["holdout"]
    assert [t.day for t in discovery.trades["A4"]] == DAYS[20:24]
    assert [t.day for t in holdout.trades["A4"]] == DAYS[24:]
    assert {t.day for arm in fs.ARMS for t in discovery.trades[arm]} <= set(DAYS[20:24])
    assert {t.day for arm in fs.ARMS for t in holdout.trades[arm]} <= set(DAYS[24:])
    assert [t.minute for t in discovery.trades["A4"]] == [1005] * 4
    assert all(t.control is not None for t in discovery.trades["A4"] + holdout.trades["A4"])
    assert (discovery.sessions, holdout.sessions) == (4, 2)


def test_discovery_reports_every_cell_and_the_holdout_only_the_passed_ones(synthetic):
    section, text = fs.screen("discovery", [synthetic["discovery"]], None, "abc1234")
    rows = list(csv.DictReader(io.StringIO(text)))
    assert section.startswith("## Discovery\n")
    assert len(rows) == 40
    assert [r["n"] for r in rows if (r["arm"], r["cell"]) == ("A4", "ALL")] == ["4"]
    assert fs.passed_cells(text) == set()
    section, text = fs.screen("holdout", [synthetic["holdout"]], {KEY}, "abc1234")
    rows = list(csv.DictReader(io.StringIO(text)))
    assert section.startswith("## Holdout\n")
    assert [(r["arm"], r["product"], r["cell"], r["n"]) for r in rows] == [("A4", "GC", "ALL", "2")]


def test_permutation_tests_run_in_discovery_on_eligible_all_cells_only(synthetic, monkeypatch):
    tested = []
    real = fs.slot_test

    def recording(arm, product, trades, family):
        tested.append((arm, product, len(trades)))
        return real(arm, product, trades, family)

    monkeypatch.setattr(fs, "slot_test", recording)
    fs.screen("discovery", [synthetic["discovery"]], None, "abc1234")
    assert tested == []
    monkeypatch.setattr(fs, "eligible", lambda stats: True)
    fs.screen("discovery", [synthetic["discovery"]], None, "abc1234")
    assert tested == [("A4", "GC", 4)]
    tested.clear()
    fs.screen("holdout", [synthetic["holdout"]], {KEY}, "abc1234")
    assert tested == []
