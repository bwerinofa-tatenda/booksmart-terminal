"""The P5 outcome scorer's arithmetic.

The scorer seeds a calibration table, so a defect here does not crash: it
produces a number that gets recorded as *measured* and then argued from. These
arms exist because that failure is silent.

Red before green: written and run against a module that does not exist yet.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.research.episode_outcomes import (
    Bar,
    OutcomeVerdict,
    RaceVerdict,
    cell_key,
    favourable_excursion,
    first_touch_race,
    local_rate,
    local_span,
    score_episode,
    t3_distance,
)

_AT = datetime(2026, 8, 25, 19, 30, tzinfo=timezone.utc)


def _bar(minute: int, *, high: float, low: float, close: float | None = None) -> Bar:
    return Bar(
        at=_AT + timedelta(minutes=minute),
        high=high,
        low=low,
        close=close if close is not None else (high + low) / 2,
    )


class TestT3Distance:
    """T3 is the shipped minimum-T1 distance tripled, per product."""

    @pytest.mark.parametrize(
        ("product", "expected"),
        [("GC", 9.00), ("ES", 7.50), ("NQ", 56.25)],
    )
    def test_the_three_shipped_products(self, product: str, expected: float) -> None:
        assert t3_distance(product) == pytest.approx(expected)

    def test_an_unknown_product_raises(self) -> None:
        # Silently returning a default would score an unknown product against
        # gold's distance and report it as measured.
        with pytest.raises(KeyError):
            t3_distance("CL")

    def test_the_instrument_resolves_to_its_product(self) -> None:
        assert t3_distance("GCZ6") == pytest.approx(9.00)
        assert t3_distance("ESU6") == pytest.approx(7.50)
        assert t3_distance("NQU6") == pytest.approx(56.25)


class TestFavourableExcursion:
    """Maximum favourable excursion, not the close.

    A target is hit on touch, so a move that reaches T3 and comes all the way
    back is a HIT. Measuring the close would call it a miss.
    """

    def test_long_reads_the_highest_high(self) -> None:
        bars = [_bar(1, high=10.0, low=9.0), _bar(2, high=14.0, low=9.5)]
        assert favourable_excursion("LONG", 10.0, bars) == pytest.approx(4.0)

    def test_short_reads_the_lowest_low(self) -> None:
        bars = [_bar(1, high=10.0, low=9.0), _bar(2, high=10.5, low=6.0)]
        assert favourable_excursion("SHORT", 10.0, bars) == pytest.approx(4.0)

    def test_a_move_that_reaches_and_retraces_keeps_its_excursion(self) -> None:
        bars = [_bar(1, high=20.0, low=10.0, close=10.0)]
        assert favourable_excursion("LONG", 10.0, bars) == pytest.approx(10.0)

    def test_an_adverse_move_only_is_zero_not_negative(self) -> None:
        # The excursion is favourable by definition; the adverse side is a
        # separate statistic and this one must not go under zero, or a mean
        # over it stops meaning "how far it got".
        bars = [_bar(1, high=9.0, low=8.0)]
        assert favourable_excursion("LONG", 10.0, bars) == pytest.approx(0.0)

    def test_no_bars_is_none_not_zero(self) -> None:
        # Zero is a measurement. None is the absence of one, and the two must
        # not pool: an episode with no forward bars did not fail to move.
        assert favourable_excursion("LONG", 10.0, []) is None

    def test_an_unknown_side_raises(self) -> None:
        with pytest.raises(ValueError, match="side"):
            favourable_excursion("FLAT", 10.0, [_bar(1, high=11.0, low=9.0)])


class TestScoreEpisode:
    """The hit rule, on the boundary and one step either side."""

    def test_exactly_at_t3_is_a_hit(self) -> None:
        # Touch is a hit, so the boundary belongs to HIT.
        bars = [_bar(1, high=2009.0, low=2000.0)]
        verdict = score_episode("GCZ6", "LONG", 2000.0, bars)
        assert verdict.excursion == pytest.approx(9.0)
        assert verdict.outcome is OutcomeVerdict.HIT

    def test_one_tick_under_t3_is_a_miss(self) -> None:
        bars = [_bar(1, high=2008.9, low=2000.0)]
        assert score_episode("GCZ6", "LONG", 2000.0, bars).outcome is OutcomeVerdict.MISS

    def test_one_tick_over_t3_is_a_hit(self) -> None:
        bars = [_bar(1, high=2009.1, low=2000.0)]
        assert score_episode("GCZ6", "LONG", 2000.0, bars).outcome is OutcomeVerdict.HIT

    def test_no_forward_bars_is_unscorable(self) -> None:
        verdict = score_episode("GCZ6", "LONG", 2000.0, [])
        assert verdict.outcome is OutcomeVerdict.UNSCORABLE
        assert verdict.excursion is None

    def test_a_truncated_window_that_already_hit_is_still_a_hit(self) -> None:
        # The target was touched inside the bars that exist. Nothing the
        # missing tail could contain takes that back.
        bars = [_bar(1, high=2009.5, low=2000.0)]
        score = score_episode("GCZ6", "LONG", 2000.0, bars, window_complete=False)
        assert score.outcome is OutcomeVerdict.HIT

    def test_a_truncated_window_that_has_not_hit_is_unscorable_not_a_miss(self) -> None:
        # This is the arm that stops the last hour of tape reading as failure.
        # An episode resolved 20 minutes ago has 40 minutes of its horizon
        # still ahead of it, so calling it a MISS scores the clock, not the
        # market, and it biases every recent cell downward.
        bars = [_bar(1, high=2001.0, low=2000.0)]
        score = score_episode("GCZ6", "LONG", 2000.0, bars, window_complete=False)
        assert score.outcome is OutcomeVerdict.UNSCORABLE
        assert score.excursion == pytest.approx(1.0)

    def test_a_complete_window_that_has_not_hit_is_a_miss(self) -> None:
        bars = [_bar(1, high=2001.0, low=2000.0)]
        score = score_episode("GCZ6", "LONG", 2000.0, bars, window_complete=True)
        assert score.outcome is OutcomeVerdict.MISS

    def test_the_window_defaults_to_complete(self) -> None:
        bars = [_bar(1, high=2001.0, low=2000.0)]
        assert score_episode("GCZ6", "LONG", 2000.0, bars).outcome is OutcomeVerdict.MISS

    def test_nq_uses_its_own_distance_not_golds(self) -> None:
        # 10 points is a hit on gold and nowhere near one on NQ. A scorer that
        # pooled the products would report this as a hit.
        bars = [_bar(1, high=20010.0, low=20000.0)]
        assert score_episode("NQU6", "LONG", 20000.0, bars).outcome is OutcomeVerdict.MISS


class TestLocalRate:
    """The control has to be time-matched or it reports the day's one move.

    Measured 2026-08-26 on the first 104 episodes: 18 of the 19 gold short
    episodes resolved inside the two hours gold fell 44 points, and a target
    9 points away. Against a baseline averaged over the whole session, which
    includes hours whose entire range was 1.2 points, that bucket reads +37
    points of lift. Against the minutes around it, it reads like the move it
    was standing in. The window is the difference between a finding and an
    artifact.
    """

    def test_the_rate_is_the_mean_of_the_neighbourhood(self) -> None:
        samples = [(_AT + timedelta(minutes=i), i < 3) for i in range(4)]
        assert local_rate(samples, _AT, timedelta(minutes=10)) == pytest.approx(0.75)

    def test_a_sample_outside_the_window_is_excluded(self) -> None:
        # The far sample would move the mean from 1.0 to 0.5 if it counted.
        samples = [
            (_AT, True),
            (_AT + timedelta(minutes=61), False),
        ]
        assert local_rate(samples, _AT, timedelta(minutes=60)) == pytest.approx(1.0)

    def test_the_window_boundary_is_inclusive_on_both_sides(self) -> None:
        samples = [
            (_AT - timedelta(minutes=60), False),
            (_AT + timedelta(minutes=60), False),
            (_AT, True),
        ]
        assert local_rate(samples, _AT, timedelta(minutes=60)) == pytest.approx(1 / 3)

    def test_an_empty_neighbourhood_is_none_not_zero(self) -> None:
        # Zero would say the market could not move there. None says nothing
        # is known, and an episode with no control must not be scored as lift.
        samples = [(_AT + timedelta(hours=5), True)]
        assert local_rate(samples, _AT, timedelta(minutes=60)) is None
        assert local_rate([], _AT, timedelta(minutes=60)) is None


class TestLocalSpan:
    """How wide the neighbourhood a rate was averaged over actually was.

    P5 review finding P5-4. ``local_rate`` returns a number whatever the
    neighbourhood looked like, so an episode resolving near either end of the
    tape is scored against minutes drawn from one side of it only, at half the
    intended width, and nothing in the output says so. F4 closed the artificial
    version of this by padding the minutes sampled; the real bound is the tape
    running out, and padding cannot reach past the end of it.

    Offsets rather than a single width, because the two answer different
    questions at the same cost: the width says how much was lost and the signs
    say which side lost it.
    """

    def test_a_full_neighbourhood_spans_the_window_both_ways(self) -> None:
        samples = [(_AT + timedelta(minutes=i), False) for i in range(-60, 61)]
        assert local_span(samples, _AT, timedelta(minutes=60)) == (
            timedelta(minutes=-60),
            timedelta(minutes=60),
        )

    def test_a_neighbourhood_that_ran_out_of_tape_reports_the_side_it_lost(
        self,
    ) -> None:
        samples = [(_AT + timedelta(minutes=i), False) for i in range(-60, 1)]
        assert local_span(samples, _AT, timedelta(minutes=60)) == (
            timedelta(minutes=-60),
            timedelta(0),
        )
        # And this is why it is needed: the rate over that half window is a
        # number of exactly the same kind as one averaged over a full one.
        assert local_rate(samples, _AT, timedelta(minutes=60)) == pytest.approx(0.0)

    def test_an_empty_neighbourhood_is_none_on_the_same_terms_as_the_rate(
        self,
    ) -> None:
        assert local_span([], _AT, timedelta(minutes=60)) is None
        assert local_rate([], _AT, timedelta(minutes=60)) is None


class TestCellKey:
    """The matrix axes: type, regime, session, position in value."""

    def test_the_four_axes_are_carried(self) -> None:
        key = cell_key(
            episode_type="BREAK_ACCEPT",
            confirmed_regime="TRENDING",
            session_bucket="NY",
            value_position="ABOVE",
        )
        assert key == ("BREAK_ACCEPT", "TRENDING", "NY", "ABOVE")

    def test_a_missing_axis_becomes_unknown_rather_than_none(self) -> None:
        # None would collapse into whatever a groupby does with nulls; UNKNOWN
        # stays visible as its own cell and can be counted.
        key = cell_key(
            episode_type="BREAK_ACCEPT",
            confirmed_regime=None,
            session_bucket="NY",
            value_position=None,
        )
        assert key == ("BREAK_ACCEPT", "UNKNOWN", "NY", "UNKNOWN")


class TestFirstTouchRace:
    """Which bar the tape reached first, for scoring a directive (D504 item 3).

    A directive names a side and the resolving event is that side's bar being
    touched before the opposite one. Excursion cannot answer it: a move that
    reaches both bars has a favourable excursion on whichever side you ask
    about, and the question is which came first.
    """

    def test_the_up_bar_touched_first_is_up(self) -> None:
        bars = [_bar(1, high=99.0, low=98.0), _bar(2, high=105.0, low=98.0)]
        assert first_touch_race(100.0, 5.0, bars) is RaceVerdict.UP

    def test_the_down_bar_touched_first_is_down(self) -> None:
        bars = [_bar(1, high=101.0, low=95.0), _bar(2, high=105.0, low=95.0)]
        assert first_touch_race(100.0, 5.0, bars) is RaceVerdict.DOWN

    def test_neither_bar_touched_in_a_complete_window_is_neither(self) -> None:
        bars = [_bar(1, high=104.0, low=96.0), _bar(2, high=104.9, low=95.1)]
        assert first_touch_race(100.0, 5.0, bars) is RaceVerdict.NEITHER

    def test_both_bars_inside_one_minute_is_ambiguous(self) -> None:
        # Minute resolution cannot order them, so the row is excluded from
        # scoring and counted rather than assigned to a side.
        bars = [_bar(1, high=106.0, low=94.0)]
        assert first_touch_race(100.0, 5.0, bars) is RaceVerdict.AMBIGUOUS

    def test_a_later_minute_cannot_make_an_earlier_touch_ambiguous(self) -> None:
        bars = [_bar(1, high=105.0, low=98.0), _bar(2, high=106.0, low=94.0)]
        assert first_touch_race(100.0, 5.0, bars) is RaceVerdict.UP

    def test_the_touch_is_ordered_by_time_not_by_list_position(self) -> None:
        # A read without ORDER BY hands the rows back in whatever order the
        # planner chose, and nothing downstream would say so.
        bars = [_bar(2, high=105.0, low=98.0), _bar(1, high=101.0, low=95.0)]
        assert first_touch_race(100.0, 5.0, bars) is RaceVerdict.DOWN

    def test_a_bar_reached_exactly_counts_as_touched(self) -> None:
        # The boundary belongs to the touch, as it does in score_episode.
        assert first_touch_race(100.0, 5.0, [_bar(1, high=105.0, low=99.0)]) is RaceVerdict.UP
        assert first_touch_race(100.0, 5.0, [_bar(1, high=101.0, low=95.0)]) is RaceVerdict.DOWN

    def test_no_bars_is_unscorable_not_neither(self) -> None:
        # NEITHER is a measurement that the tape stayed inside both bars.
        # Nothing is known about a directive with no forward tape.
        assert first_touch_race(100.0, 5.0, []) is RaceVerdict.UNSCORABLE

    def test_an_untouched_incomplete_window_is_unscorable(self) -> None:
        # Every directive inside the last horizon of stored tape lands here, and
        # calling those NEITHER would bias the stand-aside cell the report is about.
        bars = [_bar(1, high=104.0, low=96.0)]
        assert (
            first_touch_race(100.0, 5.0, bars, window_complete=False)
            is RaceVerdict.UNSCORABLE
        )

    def test_a_touch_stands_even_when_the_window_is_incomplete(self) -> None:
        # Nothing the missing tail could contain takes a touch back.
        bars = [_bar(1, high=105.0, low=98.0)]
        assert (
            first_touch_race(100.0, 5.0, bars, window_complete=False)
            is RaceVerdict.UP
        )

    def test_a_non_positive_distance_raises(self) -> None:
        # At zero every bar touches both sides, so every row would be AMBIGUOUS
        # and the report would read as a property of the market.
        with pytest.raises(ValueError):
            first_touch_race(100.0, 0.0, [_bar(1, high=101.0, low=99.0)])
