"""The weekly signal review's arithmetic, for constructed signals and EP rows.

A defect here does not crash. It produces a verdict that reads like every other
verdict and is then argued from in a report, so these arms exist because the
failure is silent.

Red before green: written and run against a module that does not exist yet.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.research.episode_outcomes import Bar, RaceVerdict
from booksmart.research.signal_outcomes import (
    TargetVerdict,
    excursion_r,
    score_constructed,
    score_emission,
)

_AT = datetime(2026, 9, 2, 2, 10, tzinfo=timezone.utc)

_LONG_TARGETS = (105.0, 110.0, 115.0)
_SHORT_TARGETS = (95.0, 90.0, 85.0)


def _bar(minute: int, *, high: float, low: float, close: float | None = None) -> Bar:
    return Bar(
        at=_AT + timedelta(minutes=minute),
        high=high,
        low=low,
        close=close if close is not None else (high + low) / 2,
    )


def _long(bars: list[Bar], *, window_complete: bool = True):
    return score_constructed(
        "LONG", 100.0, 95.0, _LONG_TARGETS, bars, window_complete=window_complete
    )


def _short(bars: list[Bar], *, window_complete: bool = True):
    return score_constructed(
        "SHORT", 100.0, 105.0, _SHORT_TARGETS, bars, window_complete=window_complete
    )


class TestLongRace:
    """Stop touched on the low, target on the high, first one in time wins."""

    def test_the_target_reached_first_is_hit_before_stop(self) -> None:
        score = _long([_bar(1, high=101.0, low=99.0), _bar(2, high=106.0, low=100.0)])
        assert score.targets[0] is TargetVerdict.HIT_BEFORE_STOP
        assert score.target_hit_at[0] == _AT + timedelta(minutes=2)
        assert score.stop_hit_at is None

    def test_the_stop_reached_first_is_stop_first_for_every_target(self) -> None:
        score = _long([_bar(1, high=101.0, low=94.0), _bar(2, high=120.0, low=94.0)])
        assert score.targets == (TargetVerdict.STOP_FIRST,) * 3
        assert score.stop_hit_at == _AT + timedelta(minutes=1)

    def test_a_target_reached_after_the_stop_still_records_its_stamp(self) -> None:
        # The verdict is the race; the stamp is the plain first touch, and the
        # two disagreeing is what a live TARGET_HIT after a stop looks like.
        score = _long([_bar(1, high=101.0, low=94.0), _bar(2, high=106.0, low=94.0)])
        assert score.targets[0] is TargetVerdict.STOP_FIRST
        assert score.target_hit_at[0] == _AT + timedelta(minutes=2)

    def test_touching_the_level_exactly_counts_as_touched(self) -> None:
        assert _long([_bar(1, high=105.0, low=99.0)]).targets[0] is (
            TargetVerdict.HIT_BEFORE_STOP
        )
        assert _long([_bar(1, high=101.0, low=95.0)]).targets[0] is (
            TargetVerdict.STOP_FIRST
        )

    def test_a_complete_window_touching_nothing_is_neither(self) -> None:
        score = _long([_bar(1, high=104.9, low=95.1)])
        assert score.targets == (TargetVerdict.NEITHER,) * 3

    def test_an_incomplete_window_touching_nothing_is_unscorable(self) -> None:
        # Every signal inside the last horizon of stored tape lands here.
        # NEITHER would score the clock rather than the market.
        score = _long([_bar(1, high=104.9, low=95.1)], window_complete=False)
        assert score.targets == (TargetVerdict.UNSCORABLE,) * 3

    def test_a_touch_stands_even_when_the_window_is_incomplete(self) -> None:
        score = _long([_bar(1, high=106.0, low=99.0)], window_complete=False)
        assert score.targets[0] is TargetVerdict.HIT_BEFORE_STOP
        assert score.targets[1] is TargetVerdict.UNSCORABLE

    def test_the_race_is_ordered_by_time_not_by_list_position(self) -> None:
        # A read without ORDER BY hands rows back in whatever order the planner
        # chose, and nothing downstream would say so.
        bars = [_bar(2, high=106.0, low=99.0), _bar(1, high=101.0, low=94.0)]
        assert _long(bars).targets[0] is TargetVerdict.STOP_FIRST


class TestShortRace:
    """The mirror: stop touched on the high, target on the low."""

    def test_the_target_reached_first_is_hit_before_stop(self) -> None:
        score = _short([_bar(1, high=101.0, low=99.0), _bar(2, high=100.0, low=94.0)])
        assert score.targets[0] is TargetVerdict.HIT_BEFORE_STOP
        assert score.stop_hit_at is None

    def test_the_stop_reached_first_is_stop_first(self) -> None:
        score = _short([_bar(1, high=105.0, low=99.0)])
        assert score.targets == (TargetVerdict.STOP_FIRST,) * 3
        assert score.stop_hit_at == _AT + timedelta(minutes=1)

    def test_a_complete_window_touching_nothing_is_neither(self) -> None:
        assert _short([_bar(1, high=104.9, low=95.1)]).targets == (
            (TargetVerdict.NEITHER,) * 3
        )


class TestSideControl:
    """A side-blind read gives a different verdict on both of these.

    The control the P5 lesson asks for, in its wrong-key form: a comparator
    applied on the wrong side lands on a legitimate verdict and announces
    nothing, so each arm pins a bar set whose two readings disagree.
    """

    def test_a_short_stopped_out_would_read_as_ambiguous_on_long_comparators(
        self,
    ) -> None:
        # high 105 touches the SHORT stop and nothing touches target 95. Read
        # with LONG comparators the same bar touches both, giving AMBIGUOUS.
        score = _short([_bar(1, high=105.0, low=100.5)])
        assert score.targets[0] is TargetVerdict.STOP_FIRST

    def test_a_short_that_hit_would_read_as_ambiguous_on_long_comparators(
        self,
    ) -> None:
        # low 94 touches target 95 and high 96 is nowhere near stop 105. Read
        # with LONG comparators both are touched, giving AMBIGUOUS again.
        score = _short([_bar(1, high=96.0, low=94.0)])
        assert score.targets[0] is TargetVerdict.HIT_BEFORE_STOP
        assert score.stop_hit_at is None


class TestAbsentTapeControl:
    """Absent tape is UNSCORABLE for absence, not for an open horizon.

    The pair the 2026-09-04 lesson requires. A lookup that misses every key
    returns no bars, which is correctly UNSCORABLE, so without the resolved arm
    beside it the cheapest way to pass is to score nothing at all.
    """

    def test_bars_that_resolve_produce_a_decided_verdict(self) -> None:
        assert _long([_bar(1, high=106.0, low=99.0)]).targets[0] is (
            TargetVerdict.HIT_BEFORE_STOP
        )

    def test_no_bars_is_unscorable_even_with_a_complete_window(self) -> None:
        score = _long([], window_complete=True)
        assert score.targets == (TargetVerdict.UNSCORABLE,) * 3
        assert score.stop_hit_at is None
        assert score.excursion.mfe_r is None


class TestAmbiguity:
    """One minute holding both levels cannot be ordered at minute resolution."""

    def test_one_bar_holding_the_target_and_the_stop_is_ambiguous(self) -> None:
        score = _long([_bar(1, high=105.0, low=95.0)])
        assert score.targets[0] is TargetVerdict.AMBIGUOUS
        assert score.targets[1] is TargetVerdict.STOP_FIRST

    def test_a_later_ambiguous_minute_leaves_an_earlier_touch_alone(self) -> None:
        # T1 clears in minute 1; minute 2 holds T2 and the stop together. Each
        # target races the stop on its own, so one row carries both verdicts.
        bars = [_bar(1, high=106.0, low=99.0), _bar(2, high=111.0, low=95.0)]
        score = _long(bars)
        assert score.targets == (
            TargetVerdict.HIT_BEFORE_STOP,
            TargetVerdict.AMBIGUOUS,
            TargetVerdict.STOP_FIRST,
        )
        assert score.target_hit_at[2] is None
        assert score.stop_hit_at == _AT + timedelta(minutes=2)


class TestRArithmetic:
    """R is the risk the signal printed, so everything scales by it."""

    def test_r_is_the_distance_from_entry_to_stop_on_either_side(self) -> None:
        assert _long([_bar(1, high=101.0, low=99.0)]).r_points == pytest.approx(5.0)
        assert _short([_bar(1, high=101.0, low=99.0)]).r_points == pytest.approx(5.0)

    def test_a_zero_r_raises_rather_than_dividing(self) -> None:
        # Every excursion would be infinite and the row would still print.
        with pytest.raises(ValueError, match="R"):
            score_constructed("LONG", 100.0, 100.0, _LONG_TARGETS, [])

    def test_a_stop_on_the_wrong_side_of_entry_still_has_positive_r(self) -> None:
        score = score_constructed("LONG", 100.0, 105.0, _LONG_TARGETS, [])
        assert score.r_points == pytest.approx(5.0)

    def test_an_unknown_side_raises(self) -> None:
        with pytest.raises(ValueError, match="side"):
            score_constructed("FLAT", 100.0, 95.0, _LONG_TARGETS, [])


class TestExcursion:
    """MFE and MAE in R, signed, over whatever window the caller sliced."""

    def test_long_reads_the_high_for_mfe_and_the_low_for_mae(self) -> None:
        bars = [_bar(1, high=104.0, low=98.0), _bar(2, high=110.0, low=96.0)]
        found = excursion_r("LONG", 100.0, 95.0, bars)
        assert found.mfe_r == pytest.approx(2.0)
        assert found.mae_r == pytest.approx(0.8)

    def test_short_mirrors_both(self) -> None:
        bars = [_bar(1, high=104.0, low=98.0), _bar(2, high=110.0, low=96.0)]
        found = excursion_r("SHORT", 100.0, 105.0, bars)
        assert found.mfe_r == pytest.approx(0.8)
        assert found.mae_r == pytest.approx(2.0)

    def test_a_shorter_horizon_reads_less_of_the_move(self) -> None:
        # This is the whole of how the driver reports 60, 240 and 1440 minutes:
        # it slices the window and asks again, so the slice must matter.
        bars = [_bar(1, high=104.0, low=98.0), _bar(2, high=110.0, low=96.0)]
        early = excursion_r("LONG", 100.0, 95.0, bars[:1])
        assert early.mfe_r == pytest.approx(0.8)
        assert early.mae_r == pytest.approx(0.4)

    def test_a_move_that_never_traded_against_entry_has_a_negative_mae(self) -> None:
        # Not floored at zero, unlike favourable_excursion. A negative MAE says
        # the low never reached the entry, which is a fact about the fill.
        found = excursion_r("LONG", 100.0, 95.0, [_bar(1, high=110.0, low=101.0)])
        assert found.mae_r == pytest.approx(-0.2)

    def test_no_bars_is_none_not_zero(self) -> None:
        found = excursion_r("LONG", 100.0, 95.0, [])
        assert found.mfe_r is None
        assert found.mae_r is None

    def test_the_constructed_score_carries_the_excursion_of_its_own_bars(self) -> None:
        score = _long([_bar(1, high=110.0, low=96.0)])
        assert score.excursion.mfe_r == pytest.approx(2.0)
        assert score.excursion.mae_r == pytest.approx(0.8)


class TestScoreEmission:
    """An EP row names a side and a level, so it is a race with excursions."""

    def test_the_up_bar_first_is_up_with_the_long_excursions(self) -> None:
        bars = [_bar(1, high=99.0, low=98.0), _bar(2, high=105.0, low=98.0)]
        score = score_emission("LONG", 100.0, 5.0, bars)
        assert score.verdict is RaceVerdict.UP
        assert score.mfe_points == pytest.approx(5.0)
        assert score.mae_points == pytest.approx(2.0)

    def test_a_short_emission_reads_its_excursions_downward(self) -> None:
        bars = [_bar(1, high=102.0, low=99.0), _bar(2, high=102.0, low=95.0)]
        score = score_emission("SHORT", 100.0, 5.0, bars)
        assert score.verdict is RaceVerdict.DOWN
        assert score.mfe_points == pytest.approx(5.0)
        assert score.mae_points == pytest.approx(2.0)

    def test_an_untouched_incomplete_window_is_unscorable(self) -> None:
        bars = [_bar(1, high=104.0, low=96.0)]
        score = score_emission("LONG", 100.0, 5.0, bars, window_complete=False)
        assert score.verdict is RaceVerdict.UNSCORABLE
        assert score.mfe_points == pytest.approx(4.0)

    def test_a_complete_untouched_window_is_neither(self) -> None:
        bars = [_bar(1, high=104.0, low=96.0)]
        assert score_emission("LONG", 100.0, 5.0, bars).verdict is RaceVerdict.NEITHER

    def test_an_unknown_side_raises(self) -> None:
        with pytest.raises(ValueError, match="side"):
            score_emission("FLAT", 100.0, 5.0, [_bar(1, high=101.0, low=99.0)])
