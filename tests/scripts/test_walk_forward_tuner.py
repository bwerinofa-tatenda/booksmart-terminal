"""The walk-forward tuner's grid, folds, choice, series, difference test, stability and guards.

The rules are the CONTRACT in ``tasks/walk-forward-tuner-2026-09-26.md``. The module is loaded
with ``importlib`` so the red commit passes ruff's import sort, as in the first screen's tests.
"""

from __future__ import annotations

import importlib
from dataclasses import replace
from datetime import date, datetime, time, timedelta, timezone

import pytest

from booksmart.products.registry import get_product
from scripts import first_screen as fs
from scripts.first_screen_arms import ArmParams, Context, detect_a4, detect_f1, detect_f4
from scripts.first_screen_data import MinuteBar, session_start
from scripts.first_screen_features import METRICS, Norms, Session, features_of, norms_for
from scripts.first_screen_scoring import Trade, geometry

wf = importlib.import_module("scripts.walk_forward_tuner")

TZ = get_product("GC").market_hours.tz
START = datetime(2026, 7, 19, 22, 0, tzinfo=timezone.utc)


def _weekdays(start, count):
    days, day = [], start
    while len(days) < count:
        if day.weekday() < 5:
            days.append(day)
        day += timedelta(days=1)
    return days


DAYS = _weekdays(date(2026, 6, 3), 30)
ALL_POINTS = [(i, j) for i in range(3) for j in range(3)]


def _trade(day, net, key=0, hour=14, hours=0.5):
    at = datetime.combine(day, time(hour, 0), tzinfo=timezone.utc)
    return Trade(
        arm="A4",
        product="GC",
        day=day,
        side="LONG",
        key=key,
        entry_at=at,
        minute=950,
        d=6.0,
        reach=12.0,
        kind="TIMEOUT",
        gross=net,
        net=net,
        exit_at=at + timedelta(hours=hours),
    )


def _grid(net_of):
    """One trade per day at every grid point; ``key`` is the point's index ``3 * i + j``."""
    return {
        (i, j): [_trade(day, net_of((i, j), k), key=3 * i + j) for k, day in enumerate(DAYS)]
        for i, j in ALL_POINTS
    }


def _series(shift):
    return [
        _trade(DAYS[g], base + shift * (1 + 0.2 * (-1) ** g), hour=hour)
        for g in range(6)
        for hour, base in zip(range(8, 14), (0.5, -0.5, 1.0, -1.0, 0.2, -0.2), strict=True)
    ]


def _bar(minute, o, h, lo, c, volume=1.0, delta=0.0):
    return MinuteBar(START + timedelta(minutes=minute), "GCZ6", o, h, lo, c, volume, delta)


def _flat(minutes, price):
    return {m: _bar(m, price, price, price, price) for m in minutes}


def _ctx(bars_by_minute, d15=50.0, params=None):
    grid = [None] * 1380
    for minute, bar in bars_by_minute.items():
        grid[minute] = bar
    session = Session(date(2026, 7, 20), "GCZ6", START, tuple(grid))
    median = {"d15": [d15] * 46, "d60": [100.0] * 46, "r60": [1.0] * 46, "rng60": [1.0] * 46}
    p90 = {"d15": [100.0] * 46, "d60": [None] * 46, "r60": [None] * 46, "rng60": [None] * 46}
    norms = Norms(median, p90)
    return Context(session, features_of(session), norms, None, 930, 0.1, 9.0, params)


def _f1_bars():
    bars = _flat(range(480), 101.0)
    bars[480] = _bar(480, 101.0, 101.0, 99.5, 100.0)
    for m in range(481, 601):
        close = 100.0 + 0.1 * (m - 480)
        bars[m] = _bar(m, close - 0.1, close, close - 0.1, close, 20.0, 10.0 if m <= 540 else 20.0)
    bars.update(_flat(range(601, 675), 111.5))
    bars[675] = _bar(675, 111.5, 111.6, 109.5, 109.6, 100.0, -50.0)
    return bars


def _f4_bars():
    bars = _flat(range(600), 100.0)
    for m in range(600, 610):
        o = 100.0 + 0.5 * (m - 600)
        bars[m] = _bar(m, o, o + 0.5, o, o + 0.5, 20.0, 20.0)
    bars.update(_flat(range(610, 651), 105.0))
    bars[635] = _bar(635, 105.0, 105.2, 105.0, 105.0)
    bars[646] = _bar(646, 105.0, 105.25, 105.0, 105.0)
    return bars


def _a4_bars():
    bars = _flat(range(990), 97.0)
    bars[990] = _bar(990, 100.0, 102.0, 99.9, 101.9, 100.0, -10.0)
    return bars


def test_the_family_is_twelve_tests_for_each_of_four_arms():
    assert wf.FAMILY == 48


def test_the_frozen_point_is_the_first_screen():
    assert wf.FROZEN == ArmParams(3.0, 0.25, 3, 2 / 3, 2.0)
    for arm in ("F1", "F4", "A4", "A5"):
        (centre,) = [v for v in wf.variants(arm) if v.cell == (1, 1)]
        assert (centre.upper, centre.params) == (90, wf.FROZEN)


@pytest.mark.parametrize(
    ("arm", "first", "second"),
    [
        ("F1", ("f1_k", (2.5, 3.0, 3.5)), ("stop_floor_t3", (0.5, 2 / 3, 1.0))),
        ("F4", ("upper", (80, 90, 95)), ("give_back_parts", (4, 3, 2))),
        ("A4", ("level_reach_t3", (0.125, 0.25, 0.5)), ("target_r", (1.5, 2.0, 3.0))),
        ("A5", ("level_reach_t3", (0.125, 0.25, 0.5)), ("target_r", (1.5, 2.0, 3.0))),
    ],
)
def test_each_arm_has_the_planned_three_by_three_grid(arm, first, second):
    def value(variant, name):
        return variant.upper if name == "upper" else getattr(variant.params, name)

    grid = wf.variants(arm)
    assert [v.cell for v in grid] == ALL_POINTS
    assert [value(v, first[0]) for v in grid[::3]] == list(first[1])
    assert [value(v, second[0]) for v in grid[:3]] == list(second[1])


def test_folds_train_on_every_earlier_session_and_test_the_next_five():
    days = tuple(_weekdays(date(2026, 5, 1), 64))
    plan = wf.folds(days)
    assert [len(f.train) for f in plan] == [20, 25, 30, 35, 40, 45, 50, 55, 60]
    assert all(f.train == days[: len(f.train)] for f in plan)
    assert [len(f.test) for f in plan] == [5] * 8 + [4]
    assert tuple(day for f in plan for day in f.test) == days[20:]


def test_the_objective_is_the_mean_shrunk_by_thirty_and_needs_ten_trades():
    assert wf.objective([_trade(DAYS[0], 1.0)] * 9) is None
    assert wf.objective([_trade(DAYS[0], 1.0)] * 10) == pytest.approx(0.25)


def test_smoothing_averages_each_point_with_its_neighbours_counting_missing_as_zero():
    scores = dict.fromkeys(ALL_POINTS)
    scores[(0, 0)], scores[(1, 1)] = 0.9, 0.3
    smooth = wf.smoothed(scores)
    assert smooth[(0, 0)] == pytest.approx(0.3)
    assert smooth[(0, 1)] == pytest.approx(0.3)
    assert smooth[(1, 1)] == pytest.approx(0.06)


def test_a_broad_plateau_beats_an_isolated_peak():
    scores = dict.fromkeys(ALL_POINTS, 0.0)
    scores[(0, 0)], scores[(0, 1)], scores[(1, 0)] = 0.9, -0.5, -0.5
    scores[(2, 2)], scores[(2, 1)], scores[(1, 2)] = 0.2, 0.2, 0.2
    assert wf.choose(scores) == (2, 2)


def test_with_no_eligible_point_the_frozen_point_is_chosen():
    assert wf.choose(dict.fromkeys(ALL_POINTS)) == (1, 1)


def test_a_tie_goes_to_the_point_nearest_the_frozen_one():
    scores = dict.fromkeys(ALL_POINTS)
    scores[(0, 0)], scores[(2, 1)] = 0.225, 0.3
    assert wf.choose(scores) == (2, 1)


def test_training_leaves_out_a_trade_still_open_when_the_test_sessions_begin():
    fold = wf.Fold(tuple(DAYS[:20]), tuple(DAYS[20:25]))
    held = _trade(DAYS[19], 1.0, hour=20, hours=20)
    kept = _trade(DAYS[18], 1.0)
    assert wf.training_trades([kept, held], fold, session_start(DAYS[20], TZ)) == [kept]


def test_each_fold_trades_the_point_its_own_training_chose():
    def net(cell, k):
        if cell == (2, 2) and k < 20:
            return 1.0
        if cell == (0, 0) and 20 <= k < 25:
            return 6.0
        return 0.0

    tuned, choices = wf.walk_forward(_grid(net), wf.folds(tuple(DAYS)), TZ)
    assert [(c.cell, c.trades) for c in choices] == [((2, 2), 20), ((0, 0), 25)]
    expected = [(day, 8) for day in DAYS[20:25]] + [(day, 0) for day in DAYS[25:]]
    assert [(t.day, t.key) for t in tuned] == expected


def test_one_trade_at_a_time_holds_across_a_fold_boundary():
    raw = _grid(lambda cell, k: 0.0)
    late = _trade(DAYS[24], 0.0, key=4, hour=20, hours=20)
    raw[(1, 1)] = [t for t in raw[(1, 1)] if t.day != DAYS[24]] + [late]
    tuned, _ = wf.walk_forward(raw, wf.folds(tuple(DAYS)), TZ)
    assert late in tuned
    assert DAYS[25] not in {t.day for t in tuned}


def test_the_fixed_series_is_the_frozen_point_on_the_tested_sessions():
    fixed = wf.fixed_series(_grid(lambda cell, k: 0.0), wf.folds(tuple(DAYS)))
    assert [(t.day, t.key) for t in fixed] == [(day, 4) for day in DAYS[20:]]


def test_the_difference_se_is_clustered_by_session_with_the_cr1_factor():
    tuned = [_trade(DAYS[0], 1.0), _trade(DAYS[0], 0.0, hour=16), _trade(DAYS[1], 0.0)]
    fixed = [_trade(DAYS[0], 0.0), _trade(DAYS[1], 0.0), _trade(DAYS[1], 0.0, hour=16)]
    result = wf.difference("A4", tuned, fixed)
    assert result.diff == pytest.approx(1 / 3)
    assert result.t == pytest.approx(1.5)
    assert (result.bar, result.passed) == (None, False)


@pytest.mark.parametrize(("shift", "expected"), [(0.5, True), (-0.5, False), (0.0, False)])
def test_the_difference_passes_only_when_tuned_is_better_by_the_bar(shift, expected):
    result = wf.difference("A4", _series(shift), _series(0.0))
    assert result.bar == pytest.approx(fs.pass_bar(6, 48))
    assert result.passed is expected


def test_the_difference_needs_thirty_trades_and_five_sessions_in_each_series():
    result = wf.difference("A4", _series(0.5)[:29], _series(0.0))
    assert (result.bar, result.passed) == (None, False)


def test_stability_reads_unstable_when_the_point_moves_at_over_half_the_refits():
    fold = wf.Fold((), ())
    steady = [wf.Choice(fold, cell, 0.1, 20) for cell in [(1, 1), (1, 1), (2, 1), (2, 1)]]
    jumpy = [wf.Choice(fold, cell, 0.1, 20) for cell in [(1, 1), (0, 2), (2, 1), (2, 1)]]
    assert "moved at 1 of 3 refits; frozen point chosen in 2 of 4" in wf.stability(steady)
    assert wf.stability(steady).endswith("; stable")
    assert wf.stability(jumpy).endswith("; unstable: no single parameter set is supported")


@pytest.mark.parametrize(
    ("done", "dirty", "expected"),
    [
        (True, [], "tuner spent"),
        (False, [" M scripts/walk_forward_tuner.py"], "code uncommitted"),
        (False, [], None),
    ],
)
def test_the_tuner_runs_once_on_committed_code(done, dirty, expected):
    assert wf.refusal(done, dirty) == expected


def test_the_code_guard_covers_the_harness_and_the_tuner():
    assert set(wf.CODE) == {*fs.CODE, "scripts/walk_forward_tuner.py"}


def test_the_tuner_builds_contexts_at_each_upper_percentile(monkeypatch):
    seen = []
    monkeypatch.setattr(fs, "half_tape", lambda product, bars, admitted, half: bars)
    monkeypatch.setattr(fs, "half_contexts", lambda *args: seen.append(args[4]) or [])
    run = wf.tune([], [])
    assert seen == [80, 90, 95]
    assert run.plan == []


def test_the_upper_percentile_reaches_the_norms():
    values = [float(v) for v in range(1, 21)]
    window = [{metric: [values] + [[] for _ in range(45)] for metric in METRICS}]
    assert norms_for(window).p90["d15"][0] == 18.0
    assert norms_for(window, 80).p90["d15"][0] == 16.0


def test_f1_k_reaches_the_detector():
    firings = detect_f1(_ctx(_f1_bars()))
    assert firings != []
    assert detect_f1(_ctx(_f1_bars(), params=wf.FROZEN)) == firings
    assert detect_f1(_ctx(_f1_bars(), params=replace(wf.FROZEN, f1_k=40.0))) == []


def test_give_back_parts_sets_the_f4_target():
    params = replace(wf.FROZEN, give_back_parts=2)
    (firing,) = detect_f4(_ctx(_f4_bars(), d15=20.0, params=params))
    assert firing.target == pytest.approx(102.5)


def test_level_reach_widens_the_a4_level_test():
    assert detect_a4(_ctx(_a4_bars(), params=wf.FROZEN)) == []
    wide = replace(wf.FROZEN, level_reach_t3=0.5)
    assert [f.side for f in detect_a4(_ctx(_a4_bars(), params=wide))] == ["LONG"]


def test_geometry_takes_the_stop_floor_and_the_target_multiple():
    assert geometry("LONG", 100.0, 99.8, None, 9.0, 1.0, 3.0) == pytest.approx((9.0, 27.0))


def test_a_fold_ignores_a_training_trade_that_exits_inside_its_test_sessions():
    raw = _grid(lambda cell, k: 0.1)
    leak = _trade(DAYS[19], 50.0, key=0, hour=20, hours=20)
    raw[(0, 0)] = [t for t in raw[(0, 0)] if t.day != DAYS[19]] + [leak]
    _, choices = wf.walk_forward(raw, wf.folds(tuple(DAYS)), TZ)
    assert choices[0].cell == (1, 1)


def test_the_fixed_series_takes_one_trade_at_a_time():
    raw = _grid(lambda cell, k: 0.0)
    raw[(1, 1)].append(_trade(DAYS[20], 0.0, key=9))
    fixed = wf.fixed_series(raw, wf.folds(tuple(DAYS)))
    assert [(t.day, t.key) for t in fixed] == [(day, 4) for day in DAYS[20:]]


def test_the_difference_se_counts_the_fixed_residuals_over_both_series_sessions():
    tuned = [_trade(DAYS[0], 1.0), _trade(DAYS[1], 0.0)]
    fixed = [_trade(DAYS[0], 0.0), _trade(DAYS[0], 0.2, hour=16), _trade(DAYS[2], 1.0)]
    result = wf.difference("A4", tuned, fixed)
    # Each session's residual, tuned minus fixed: 0.25 - (-0.2), -0.25 - 0, 0 - 0.2.
    se = (3 / 2 * (0.45**2 + 0.25**2 + 0.2**2)) ** 0.5
    assert result.sessions == 3
    assert result.diff == pytest.approx(0.1)
    assert result.t == pytest.approx(0.1 / se, abs=1e-9)


def test_a_rerun_is_refused_once_the_trades_csv_exists(tmp_path, monkeypatch):
    written = tmp_path / wf.TRADES_CSV
    written.parent.mkdir()
    written.write_text("arm\n", encoding="utf-8")
    monkeypatch.setattr(wf, "ROOT_DIR", tmp_path)
    monkeypatch.setattr(fs, "git_lines", lambda *args: [])
    monkeypatch.setattr(wf, "run_psql", lambda sql: pytest.fail("the rerun read the database"))
    with pytest.raises(SystemExit, match="refused: tuner spent"):
        wf.main()
