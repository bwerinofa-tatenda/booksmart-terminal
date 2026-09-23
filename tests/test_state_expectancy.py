from dataclasses import replace
from datetime import date, datetime, timedelta, timezone

import pytest

from booksmart.research.episode_outcomes import Bar
from scripts.score_dimension_states import StateObservation
from scripts.score_state_expectancy import (
    GEOMETRIES,
    CellRow,
    CellStats,
    Geometry,
    Scored,
    assign_halves,
    bracket_outcome,
    cell_stats,
    cells_from,
    chance_expectation,
    clustered_se,
    control_minutes,
    cost_r,
    discovery_pass,
    findings_from,
    holdout_pass,
    is_excluded,
    momentum_side,
    rule_side,
    score_population,
    select_geometry,
    session_date,
    trade_net,
    z_stat,
)

UTC = timezone.utc
T0 = datetime(2026, 9, 15, 12, 0, tzinfo=UTC)  # a Tuesday, GC open all afternoon
AT = T0 + timedelta(minutes=120)


def _bar(minute: int, high: float, low: float, close: float) -> Bar:
    return Bar(T0 + timedelta(minutes=minute), high, low, close)


def _series(closes: dict[int, float]) -> tuple[list[Bar], list[datetime]]:
    series = [_bar(m, c, c, c) for m, c in sorted(closes.items())]
    return series, [bar.at for bar in series]


def _line(count: int, start: float, step: float) -> list[Bar]:
    return [_bar(m, start + step * m, start + step * m, start + step * m) for m in range(count)]


def _stats(**overrides: float) -> CellStats:
    base = {
        "n": 30,
        "sessions": 5,
        "win_rate": 0.5,
        "avg_win": 1.0,
        "avg_loss": -1.0,
        "e_gross": 0.2,
        "e_net": 0.10,
        "e_ctrl": 0.0,
        "z0": 2.0,
        "zc": 2.0,
        "ambiguous": 0,
    }
    base.update(overrides)
    return CellStats(**base)


def _row(instrument: str = "GCZ6:COMEX", bias: str = "LONG", **overrides: str) -> dict[str, str]:
    row = {
        "instrument": instrument,
        "specialist_key": "svi",
        "state": "DRIFT_LONG",
        "bias": bias,
        "degraded": "f",
        "generated_at": "2026-09-15 14:00:03+00",
    }
    row.update(overrides)
    return row


def _finding(**overrides: object) -> StateObservation:
    base = StateObservation(
        instrument="GCZ6",
        side="LONG",
        resolved_at=T0 + timedelta(minutes=180, seconds=3),
        specialist_key="svi",
        state="DRIFT_LONG",
        product="GC",
        directional=True,
    )
    return replace(base, **overrides)


class TestBracketOutcome:
    def test_target_first_pays_k(self) -> None:
        bars = [_bar(1, 104, 99, 103)]
        assert bracket_outcome("LONG", 100.0, 2.0, 2.0, bars, True) == ("TARGET", 2.0)

    def test_stop_first_costs_one_r(self) -> None:
        bars = [_bar(1, 101, 98, 99)]
        assert bracket_outcome("LONG", 100.0, 2.0, 2.0, bars, True) == ("STOP", -1.0)

    def test_both_in_one_minute_is_a_loss(self) -> None:
        bars = [_bar(1, 104, 98, 100)]
        assert bracket_outcome("LONG", 100.0, 2.0, 2.0, bars, True) == ("AMBIGUOUS", -1.0)

    def test_untouched_complete_window_marks_to_the_last_close(self) -> None:
        bars = [_bar(1, 101, 99, 100.5), _bar(2, 101.5, 99.5, 101)]
        assert bracket_outcome("LONG", 100.0, 2.0, 2.0, bars, True) == ("TIMEOUT", 0.5)

    def test_untouched_incomplete_window_is_unscorable(self) -> None:
        bars = [_bar(1, 101, 99, 100.5), _bar(2, 101.5, 99.5, 101)]
        assert bracket_outcome("LONG", 100.0, 2.0, 2.0, bars, False) is None

    def test_a_touch_in_an_incomplete_window_stands(self) -> None:
        bars = [_bar(1, 101, 98, 99)]
        assert bracket_outcome("LONG", 100.0, 2.0, 2.0, bars, False) == ("STOP", -1.0)

    def test_short_timeout_is_signed_for_the_short(self) -> None:
        bars = [_bar(1, 101, 99, 99)]
        assert bracket_outcome("SHORT", 100.0, 2.0, 1.0, bars, True) == ("TIMEOUT", 0.5)


class TestCost:
    def test_cost_is_two_ticks_over_the_stop(self) -> None:
        assert cost_r("ES", 0.33) == pytest.approx(2 * 0.25 / (0.33 * 7.5))
        assert cost_r("GC", 0.67) == pytest.approx(2 * 0.10 / (0.67 * 9.0))

    def test_trade_net_subtracts_the_cost(self) -> None:
        geometry = Geometry(stop_t3=0.67, k=1.0, horizon_min=60)
        result = trade_net("GC", "LONG", 100.0, [_bar(1, 106.1, 99.0, 106.0)], True, geometry)
        assert result is not None
        assert result.kind == "TARGET"
        assert result.gross_r == pytest.approx(1.0)
        assert result.net_r == pytest.approx(1.0 - 0.2 / 6.03)


class TestMomentumSide:
    @pytest.mark.parametrize(
        ("closes", "expected"),
        [
            ({60: 100.0, 120: 101.0}, "LONG"),
            ({60: 100.0, 120: 99.0}, "SHORT"),
            ({60: 100.0, 120: 100.0, 121: 105.0}, "FLAT"),
            ({61: 100.0, 120: 101.0}, None),
            ({0: 100.0, 120: 101.0}, "LONG"),
            ({-1: 100.0, 120: 101.0}, None),
        ],
        ids=["up", "down", "no-lookahead", "no-bar-an-hour-back", "oldest-allowed", "too-old"],
    )
    def test_momentum_side(self, closes: dict[int, float], expected: str | None) -> None:
        series, stamps = _series(closes)
        assert momentum_side(series, stamps, AT) == expected


class TestRuleSide:
    def test_with_and_fade_follow_the_bias(self) -> None:
        assert rule_side("WITH", "LONG", None) == "LONG"
        assert rule_side("FADE", "LONG", None) == "SHORT"

    def test_momentum_and_reversion_follow_the_tape(self) -> None:
        assert rule_side("MOMENTUM", "NEUTRAL", "SHORT") == "SHORT"
        assert rule_side("REVERSION", "NEUTRAL", "SHORT") == "LONG"

    @pytest.mark.parametrize(
        ("rule", "bias", "momentum"),
        [
            ("WITH", "NEUTRAL", "LONG"),
            ("FADE", "NEUTRAL", None),
            ("MOMENTUM", "NEUTRAL", "FLAT"),
            ("REVERSION", "NEUTRAL", None),
        ],
    )
    def test_a_rule_without_its_input_raises(
        self, rule: str, bias: str, momentum: str | None
    ) -> None:
        with pytest.raises(ValueError):
            rule_side(rule, bias, momentum)


class TestSplit:
    def test_session_date_rolls_at_the_cme_open(self) -> None:
        assert session_date(datetime(2026, 9, 14, 21, 59, 59, tzinfo=UTC)) == date(2026, 9, 14)
        assert session_date(datetime(2026, 9, 14, 22, 0, tzinfo=UTC)) == date(2026, 9, 15)

    def test_sorted_dates_alternate_discovery_and_holdout(self) -> None:
        dates = [date(2026, 9, d) for d in (4, 1, 2, 3, 2)]
        assert assign_halves(dates) == {
            date(2026, 9, 1): "D",
            date(2026, 9, 2): "H",
            date(2026, 9, 3): "D",
            date(2026, 9, 4): "H",
        }


class TestExclusion:
    @pytest.mark.parametrize(
        ("key", "at", "expected"),
        [
            ("ESU6", datetime(2026, 9, 13, 23, 59, 59, tzinfo=UTC), False),
            ("ESU6", datetime(2026, 9, 14, tzinfo=UTC), True),
            ("NQU6", datetime(2026, 9, 20, tzinfo=UTC), True),
            ("ESZ6", datetime(2026, 9, 20, tzinfo=UTC), False),
            ("GCZ6", datetime(2026, 9, 20, tzinfo=UTC), False),
        ],
    )
    def test_dying_contract_boundary(self, key: str, at: datetime, expected: bool) -> None:
        assert is_excluded(key, at) is expected

    def test_findings_from_counts_each_drop(self) -> None:
        rows = [
            _row(),
            _row(degraded="t"),
            _row(bias="UP"),
            _row(instrument="ESU6:CME"),
            _row(instrument="ESZ6:CME"),
        ]
        kept, dropped = findings_from(rows)
        assert [f.instrument for f in kept] == ["GCZ6", "ESZ6"]
        assert dict(dropped) == {"degraded": 1, "unknown bias": 1, "dying contract": 1}


class TestControlMinutes:
    def test_grid_is_every_fifth_minute_within_an_hour(self) -> None:
        stamps = [T0 + timedelta(minutes=m) for m in range(201)]
        grid = control_minutes(stamps, T0 + timedelta(minutes=90, seconds=30))
        assert (grid[0], grid[-1], len(grid)) == (
            T0 + timedelta(minutes=35),
            T0 + timedelta(minutes=150),
            24,
        )


class TestClusteredStatistics:
    def test_se_sums_residuals_within_a_session(self) -> None:
        se = clustered_se([1.0, 1.0, -1.0, -1.0], ["a", "a", "b", "b"])
        assert se == pytest.approx(0.70710678)

    def test_zero_se_gives_zero_z(self) -> None:
        assert z_stat([1.0, -1.0, 1.0, -1.0], ["a", "a", "b", "b"]) == 0.0

    def test_z_is_mean_over_clustered_se(self) -> None:
        z = z_stat([1.0, 2.0, 3.0, 4.0], ["a", "a", "b", "b"])
        assert z == pytest.approx(3.5355, rel=1e-3)

    def test_cell_stats(self) -> None:
        d1, d2 = date(2026, 9, 15), date(2026, 9, 16)
        stats = cell_stats(
            [
                CellRow(d1, "TARGET", 2.0, 1.9, 0.1),
                CellRow(d1, "STOP", -1.0, -1.1, -0.2),
                CellRow(d2, "AMBIGUOUS", -1.0, -1.1, 0.0),
                CellRow(d2, "TIMEOUT", 0.5, 0.4, 0.3),
            ]
        )
        assert (stats.n, stats.sessions, stats.ambiguous) == (4, 2, 1)
        assert stats.win_rate == pytest.approx(0.5)
        assert stats.avg_win == pytest.approx(1.25)
        assert stats.avg_loss == pytest.approx(-1.0)
        assert stats.e_gross == pytest.approx(0.125)
        assert stats.e_net == pytest.approx(0.025)
        assert stats.e_ctrl == pytest.approx(0.05)
        assert stats.z0 == pytest.approx(0.0943, abs=1e-4)
        assert stats.zc == pytest.approx(-0.0744, abs=1e-4)


class TestPromotionRules:
    def test_discovery_boundary_passes(self) -> None:
        assert discovery_pass(_stats())

    @pytest.mark.parametrize(
        "override",
        [{"n": 29}, {"sessions": 4}, {"e_net": 0.0999}, {"z0": 1.99}, {"zc": 1.99}],
    )
    def test_discovery_fails_below_each_bound(self, override: dict[str, float]) -> None:
        assert not discovery_pass(_stats(**override))

    def test_baseline_discovery_ignores_the_control(self) -> None:
        assert discovery_pass(_stats(zc=-5.0), baseline=True)
        assert not discovery_pass(_stats(z0=1.99), baseline=True)

    def test_holdout_boundary_passes(self) -> None:
        assert holdout_pass(_stats(e_net=0.01, e_ctrl=0.0, z0=1.65))

    @pytest.mark.parametrize(
        "override",
        [
            {"e_net": 0.05, "e_ctrl": 0.05},
            {"e_net": 0.0, "e_ctrl": -1.0},
            {"z0": 1.64},
            {"n": 29},
        ],
    )
    def test_holdout_fails_below_each_bound(self, override: dict[str, float]) -> None:
        assert not holdout_pass(_stats(**{"e_net": 0.01, "e_ctrl": 0.0, "z0": 1.65, **override}))

    def test_baseline_holdout_ignores_the_control(self) -> None:
        assert holdout_pass(_stats(e_net=0.05, e_ctrl=0.05, z0=1.65), baseline=True)

    def test_chance_counts_only_eligible_cells(self) -> None:
        stats = [_stats(sessions=8), _stats(sessions=8), _stats(n=10, sessions=8)]
        assert chance_expectation(stats) == pytest.approx(2 * 0.0715, abs=1e-3)


class TestSelection:
    def test_grid_is_sixteen_geometries(self) -> None:
        assert len(set(GEOMETRIES)) == 16
        assert {g.stop_t3 for g in GEOMETRIES} == {0.33, 0.67}
        assert {g.k for g in GEOMETRIES} == {0.5, 1.0, 2.0, 3.0}
        assert {g.horizon_min for g in GEOMETRIES} == {60, 240}

    def test_largest_zc_among_passing(self) -> None:
        a, b, c = GEOMETRIES[:3]
        cells = {a: _stats(zc=2.5), b: _stats(zc=3.0), c: _stats(zc=9.0, z0=1.0)}
        assert select_geometry(cells) == b

    def test_baseline_ranks_by_z0(self) -> None:
        a, b = GEOMETRIES[:2]
        cells = {a: _stats(z0=3.0), b: _stats(z0=2.5, zc=5.0)}
        assert select_geometry(cells, baseline=True) == a

    def test_tie_goes_to_larger_expectancy(self) -> None:
        a, b = GEOMETRIES[:2]
        cells = {a: _stats(zc=2.5, e_net=0.2), b: _stats(zc=2.5, e_net=0.3)}
        assert select_geometry(cells) == b

    def test_nothing_passing_selects_nothing(self) -> None:
        assert select_geometry({GEOMETRIES[0]: _stats(n=10)}) is None


class TestPopulation:
    def test_cells_pool_across_products_and_split_by_product(self) -> None:
        d = date(2026, 9, 15)
        row = CellRow(d, "TARGET", 1.0, 0.9, 0.0)
        g = GEOMETRIES[0]
        cells = cells_from([Scored("svi", "DRIFT_LONG", "directional", "GC", "WITH", g, row)], {d: "H"})
        assert cells == {
            ("H", ("svi", "DRIFT_LONG", "directional", "*"), "WITH", g): [row],
            ("H", ("svi", "DRIFT_LONG", "directional", "GC"), "WITH", g): [row],
        }

    def test_every_rule_scored_against_its_control_on_a_rising_tape(self) -> None:
        neutral = _finding(specialist_key="large_trades", state="NEUTRAL", directional=False)
        no_tape = _finding(instrument="ESZ6", product="ES")
        scored, dropped = score_population(
            [_finding(), neutral, no_tape], {"GCZ6": _line(481, 100.0, 0.5)}
        )
        assert len(scored) == 96
        by_class = {c: {s.rule for s in scored if s.bias_class == c} for c in ("directional", "neutral", "ALL")}
        assert by_class == {
            "directional": {"WITH", "FADE"},
            "neutral": {"MOMENTUM", "REVERSION"},
            "ALL": {"MOMENTUM", "REVERSION"},
        }
        for s in scored:
            expected = s.geometry.k if s.rule in ("WITH", "MOMENTUM") else -1.0
            assert s.row.gross_r == pytest.approx(expected), (s.bias_class, s.rule, s.geometry)
            assert s.row.control_r == pytest.approx(s.row.net_r), (s.bias_class, s.rule, s.geometry)
        assert dropped["no bar series"] == 2

    def test_flat_tape_drops_neutral_rows_as_zero_momentum(self) -> None:
        neutral = _finding(specialist_key="large_trades", state="NEUTRAL", directional=False)
        scored, dropped = score_population([neutral], {"GCZ6": _line(481, 100.0, 0.0)})
        assert scored == []
        assert dropped["zero momentum"] == 2
