"""Pin the capture measurement: how much of the move ran past the last target.

The subject is ``booksmart.research.signal_capture``. Every assertion is on a
returned value, never on private state, and the side arms are written so that
reading the same bars on the other side gives a different answer rather than
the same one by luck.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import pytest

from booksmart.research.episode_outcomes import Bar
from booksmart.research.signal_capture import (
    Candidate,
    atr_candidates,
    candidate_races,
    ladder_score,
    mfe_before_stop,
    parse_key_levels,
    parse_trigger_levels,
    prior_cash_session_extremes,
    prior_day_extremes,
)
from booksmart.research.signal_outcomes import (
    TargetVerdict,
    excursion_r,
    score_constructed,
)

T0 = datetime(2026, 9, 3, 14, 0, tzinfo=timezone.utc)

BRIEF_478 = (
    "## KEY EVIDENCE\n"
    "- [FLOW-SVI] Signed volume imbalance shows a modest long drift.\n"
    "\n"
    "## KEY LEVELS & TRIGGERS\n"
    "- 4470.0 (liquidity, SUPPORT)\n"
    "- 4538.0 (VAH)\n"
    "- 4516.0 (POC)\n"
    "- 4471.0 (VAL)\n"
    "- 4500.0 (call_wall)\n"
    "- 4400.0 (put_wall)\n"
    "\n"
    "## ACTION WINDOW\n"
    "Next scheduled read in ~60 min."
)

TRIGGER_478 = (
    "LARGE_TRADE:SELL:20 + STACKING_AT_LEVEL:4485.0 "
    "+ PULLING_AT_LEVEL:4469.900000000001"
)


def _bars(specs: list[tuple[int, float, float, float]]) -> list[Bar]:
    return [
        Bar(at=T0 + timedelta(minutes=m), high=h, low=lo, close=c)
        for m, h, lo, c in specs
    ]


def _at(minute: int) -> datetime:
    return T0 + timedelta(minutes=minute)


class TestMfeBeforeStop:
    """The best excursion up to but excluding the bar that touches the stop."""

    def test_long_stops_at_the_stop_bar(self):
        bars = _bars([(1, 103, 99, 102), (2, 108, 101, 107), (3, 110, 94, 96)])
        capped = mfe_before_stop("LONG", 100.0, 95.0, bars)
        assert capped.mfe_points == pytest.approx(8.0)
        assert capped.mfe_r == pytest.approx(1.6)
        assert capped.at == _at(2)
        assert capped.stopped is True
        assert capped.bars_used == 2

    def test_the_unconditional_reading_of_the_same_bars_differs(self):
        bars = _bars([(1, 103, 99, 102), (2, 108, 101, 107), (3, 110, 94, 96)])
        assert excursion_r("LONG", 100.0, 95.0, bars).mfe_r == pytest.approx(2.0)
        assert mfe_before_stop("LONG", 100.0, 95.0, bars).mfe_r == pytest.approx(1.6)

    def test_the_stop_bar_is_excluded_even_when_it_holds_the_high(self):
        bars = _bars([(1, 103, 99, 102), (2, 140, 94, 96)])
        capped = mfe_before_stop("LONG", 100.0, 95.0, bars)
        assert capped.mfe_points == pytest.approx(3.0)
        assert capped.bars_used == 1

    def test_no_stop_touch_uses_the_whole_window(self):
        bars = _bars([(1, 103, 99, 102), (2, 108, 101, 107)])
        capped = mfe_before_stop("LONG", 100.0, 95.0, bars)
        assert capped.mfe_points == pytest.approx(8.0)
        assert capped.stopped is False
        assert capped.bars_used == 2

    def test_a_stop_on_the_first_bar_leaves_nothing_to_measure(self):
        capped = mfe_before_stop("LONG", 100.0, 95.0, _bars([(1, 110, 94, 96)]))
        assert capped.mfe_points is None
        assert capped.mfe_r is None
        assert capped.at is None
        assert capped.stopped is True
        assert capped.bars_used == 0

    def test_short_mirrors(self):
        bars = _bars([(1, 101, 97, 98), (2, 100, 92, 93), (3, 106, 90, 105)])
        capped = mfe_before_stop("SHORT", 100.0, 105.0, bars)
        assert capped.mfe_points == pytest.approx(8.0)
        assert capped.mfe_r == pytest.approx(1.6)
        assert capped.at == _at(2)
        assert capped.stopped is True

    def test_the_long_reading_of_the_short_bars_is_a_different_answer(self):
        bars = _bars([(1, 101, 97, 98), (2, 100, 92, 93), (3, 106, 90, 105)])
        capped = mfe_before_stop("LONG", 100.0, 95.0, bars)
        assert capped.mfe_points == pytest.approx(1.0)
        assert capped.bars_used == 1

    def test_the_excursion_is_signed_not_floored(self):
        capped = mfe_before_stop("LONG", 100.0, 95.0, _bars([(1, 99, 97, 98)]))
        assert capped.mfe_points == pytest.approx(-1.0)
        assert capped.mfe_r == pytest.approx(-0.2)

    def test_bars_are_read_by_stamp_not_by_list_order(self):
        ordered = [(1, 103, 99, 102), (2, 108, 101, 107), (3, 110, 94, 96)]
        shuffled = _bars([ordered[2], ordered[0], ordered[1]])
        assert mfe_before_stop("LONG", 100.0, 95.0, shuffled).mfe_points == (
            pytest.approx(8.0)
        )

    def test_an_empty_window_measures_nothing(self):
        capped = mfe_before_stop("LONG", 100.0, 95.0, [])
        assert capped.mfe_points is None
        assert capped.stopped is False
        assert capped.bars_used == 0

    def test_an_unknown_side_is_refused(self):
        with pytest.raises(ValueError, match="LONG or SHORT"):
            mfe_before_stop("FLAT", 100.0, 95.0, [])

    def test_a_zero_r_is_refused(self):
        with pytest.raises(ValueError, match="R must be positive"):
            mfe_before_stop("LONG", 100.0, 100.0, [])


class TestLadderScore:
    """A ladder scored the way the mechanical one is: the last rung reached."""

    def test_the_last_rung_reached_before_the_stop_sets_the_r(self):
        bars = _bars([(1, 106, 99, 105), (2, 111, 104, 110), (3, 112, 94, 96)])
        scored = ladder_score("LONG", 100.0, 95.0, (105.0, 110.0, 115.0), bars)
        assert scored.last_index == 1
        assert scored.r == pytest.approx(2.0)
        assert scored.verdicts == (
            TargetVerdict.HIT_BEFORE_STOP,
            TargetVerdict.HIT_BEFORE_STOP,
            TargetVerdict.STOP_FIRST,
        )

    def test_a_first_rung_lost_to_the_stop_scores_minus_one(self):
        bars = _bars([(1, 101, 94, 95)])
        scored = ladder_score("LONG", 100.0, 95.0, (105.0, 110.0, 115.0), bars)
        assert scored.last_index == -1
        assert scored.r == pytest.approx(-1.0)

    def test_the_rung_r_comes_from_the_price_not_from_its_index(self):
        bars = _bars([(1, 104, 99, 103), (2, 105, 94, 96)])
        scored = ladder_score("LONG", 100.0, 95.0, (103.0, 110.0, 115.0), bars)
        assert scored.last_index == 0
        assert scored.r == pytest.approx(0.6)

    def test_rungs_are_ordered_by_distance_from_entry(self):
        bars = _bars([(1, 106, 99, 105), (2, 111, 104, 110), (3, 112, 94, 96)])
        scored = ladder_score("LONG", 100.0, 95.0, (115.0, 105.0, 110.0), bars)
        assert scored.rungs == (105.0, 110.0, 115.0)
        assert scored.r == pytest.approx(2.0)

    def test_short_mirrors(self):
        bars = _bars([(1, 101, 94, 95), (2, 99, 89, 90), (3, 106, 88, 105)])
        scored = ladder_score("SHORT", 100.0, 105.0, (95.0, 90.0, 85.0), bars)
        assert scored.last_index == 1
        assert scored.r == pytest.approx(2.0)

    def test_the_long_reading_of_the_short_ladder_is_a_different_answer(self):
        bars = _bars([(1, 101, 94, 95), (2, 99, 89, 90), (3, 106, 88, 105)])
        scored = ladder_score("LONG", 100.0, 95.0, (105.0, 110.0, 115.0), bars)
        assert scored.last_index == -1

    def test_a_ladder_with_no_rungs_scores_nothing(self):
        scored = ladder_score("LONG", 100.0, 95.0, (), _bars([(1, 106, 99, 105)]))
        assert scored.r is None
        assert scored.verdicts == ()
        assert scored.last_index == -1

    def test_an_undecided_first_rung_is_not_scored_as_a_loss(self):
        bars = _bars([(1, 101, 99, 100)])
        scored = ladder_score(
            "LONG", 100.0, 95.0, (105.0,), bars, window_complete=False
        )
        assert scored.verdicts == (TargetVerdict.UNSCORABLE,)
        assert scored.last_index == -1
        assert scored.r is None


class TestCandidateRaces:
    """Every level on the signal side beyond the entry, raced against the stop."""

    CANDIDATES = (
        Candidate(price=105.0, name="VAH", family="key_level"),
        Candidate(price=96.0, name="VAL", family="key_level"),
        Candidate(price=100.0, name="POC", family="key_level"),
        Candidate(price=120.0, name="call_wall", family="key_level"),
    )
    BARS = [(1, 106, 99, 105), (2, 121, 104, 120), (3, 112, 94, 96)]

    def test_long_keeps_only_the_levels_above_the_entry(self):
        races = candidate_races(
            "LONG", 100.0, 95.0, 115.0, self.CANDIDATES, _bars(self.BARS)
        )
        assert [r.price for r in races] == [105.0, 120.0]

    def test_short_keeps_only_the_levels_below_the_entry(self):
        races = candidate_races(
            "SHORT", 100.0, 105.0, 85.0, self.CANDIDATES, _bars(self.BARS)
        )
        assert [r.price for r in races] == [96.0]

    def test_a_level_on_the_entry_is_not_beyond_it(self):
        races = candidate_races(
            "LONG", 100.0, 95.0, 115.0, self.CANDIDATES, _bars(self.BARS)
        )
        assert 100.0 not in [r.price for r in races]

    def test_the_distance_is_in_r(self):
        races = candidate_races(
            "LONG", 100.0, 95.0, 115.0, self.CANDIDATES, _bars(self.BARS)
        )
        assert races[0].distance_r == pytest.approx(1.0)
        assert races[1].distance_r == pytest.approx(4.0)

    def test_beyond_t3_is_strict_at_the_boundary(self):
        candidates = (Candidate(price=115.0, name="VAH", family="key_level"),)
        races = candidate_races(
            "LONG", 100.0, 95.0, 115.0, candidates, _bars(self.BARS)
        )
        assert races[0].beyond_t3 is False

    def test_beyond_t3_holds_past_the_boundary(self):
        races = candidate_races(
            "LONG", 100.0, 95.0, 115.0, self.CANDIDATES, _bars(self.BARS)
        )
        assert [r.beyond_t3 for r in races] == [False, True]

    def test_short_beyond_t3_mirrors(self):
        candidates = (Candidate(price=80.0, name="VAL", family="key_level"),)
        races = candidate_races(
            "SHORT", 100.0, 105.0, 85.0, candidates, _bars(self.BARS)
        )
        assert races[0].beyond_t3 is True

    def test_the_verdict_is_the_scorer_own_race(self):
        bars = _bars(self.BARS)
        races = candidate_races("LONG", 100.0, 95.0, 115.0, self.CANDIDATES, bars)
        for race in races:
            expected = score_constructed("LONG", 100.0, 95.0, [race.price], bars)
            assert race.verdict is expected.targets[0]

    def test_the_first_touch_stands_after_the_stop(self):
        bars = _bars([(1, 101, 94, 95), (2, 130, 96, 129)])
        candidates = (Candidate(price=120.0, name="VAH", family="key_level"),)
        races = candidate_races("LONG", 100.0, 95.0, 115.0, candidates, bars)
        assert races[0].verdict is TargetVerdict.STOP_FIRST
        assert races[0].first_touch_at == _at(2)

    def test_the_name_and_family_survive(self):
        races = candidate_races(
            "LONG", 100.0, 95.0, 115.0, self.CANDIDATES, _bars(self.BARS)
        )
        assert (races[0].name, races[0].family) == ("VAH", "key_level")


class TestParseKeyLevels:
    """The ``KEY LEVELS & TRIGGERS`` block, on the text the brief really wrote."""

    def test_the_real_block_parses_whole(self):
        parsed = parse_key_levels(BRIEF_478)
        assert [c.price for c in parsed.levels] == [
            4470.0,
            4538.0,
            4516.0,
            4471.0,
            4500.0,
            4400.0,
        ]
        assert parsed.unparsed == ()

    def test_a_role_is_kept_beside_the_name(self):
        parsed = parse_key_levels(BRIEF_478)
        assert parsed.levels[0].name == "liquidity, SUPPORT"
        assert parsed.levels[1].name == "VAH"

    def test_every_level_is_labelled_as_a_key_level(self):
        parsed = parse_key_levels(BRIEF_478)
        assert {c.family for c in parsed.levels} == {"key_level"}

    def test_the_block_ends_at_the_next_heading(self):
        parsed = parse_key_levels(BRIEF_478)
        assert all("ACTION" not in c.name for c in parsed.levels)
        assert len(parsed.levels) == 6

    def test_an_unparsable_line_is_counted_not_dropped(self):
        text = "## KEY LEVELS & TRIGGERS\n- 4470.0 (VAL)\n- nothing numeric here\n"
        parsed = parse_key_levels(text)
        assert [c.price for c in parsed.levels] == [4470.0]
        assert parsed.unparsed == ("- nothing numeric here",)

    def test_a_brief_with_no_block_yields_nothing(self):
        parsed = parse_key_levels("## PRIMARY HYPOTHESIS\nSomething.")
        assert parsed.levels == ()
        assert parsed.unparsed == ()

    def test_an_empty_brief_yields_nothing(self):
        assert parse_key_levels(None).levels == ()
        assert parse_key_levels("").levels == ()


class TestParseTriggerLevels:
    """The ``STACKING_AT_LEVEL`` and ``PULLING_AT_LEVEL`` prices."""

    def test_the_real_trigger_yields_both(self):
        parsed = parse_trigger_levels(TRIGGER_478)
        assert [(c.name, c.price) for c in parsed] == [
            ("STACKING_AT_LEVEL", 4485.0),
            ("PULLING_AT_LEVEL", 4469.900000000001),
        ]

    def test_the_family_is_the_trigger(self):
        assert {c.family for c in parse_trigger_levels(TRIGGER_478)} == {"trigger"}

    def test_a_trigger_with_only_stacking_yields_one(self):
        parsed = parse_trigger_levels("LARGE_TRADE:BUY:15 + STACKING_AT_LEVEL:29186.75")
        assert [(c.name, c.price) for c in parsed] == [
            ("STACKING_AT_LEVEL", 29186.75)
        ]

    def test_a_bare_trigger_yields_nothing(self):
        assert parse_trigger_levels("LARGE_TRADE:SELL:40") == ()
        assert parse_trigger_levels(None) == ()


class TestAtrCandidates:
    """Multiples of the hourly average true range, from the entry."""

    def test_long_places_them_above_the_entry(self):
        candidates = atr_candidates("LONG", 100.0, 4.0)
        assert [c.price for c in candidates] == [104.0, 106.0, 108.0, 112.0]

    def test_short_places_them_below_the_entry(self):
        candidates = atr_candidates("SHORT", 100.0, 4.0)
        assert [c.price for c in candidates] == [96.0, 94.0, 92.0, 88.0]

    def test_the_name_carries_the_multiple(self):
        assert [c.name for c in atr_candidates("LONG", 100.0, 4.0)] == [
            "1 ATR",
            "1.5 ATR",
            "2 ATR",
            "3 ATR",
        ]

    def test_a_missing_atr_yields_nothing(self):
        assert atr_candidates("LONG", 100.0, None) == ()
        assert atr_candidates("LONG", 100.0, 0.0) == ()


class TestPriorDayExtremes:
    """The prior day, which is never the day the signal was generated on."""

    SERIES = [
        Bar(
            at=datetime(2026, 9, 1, 15, 0, tzinfo=timezone.utc),
            high=300.0,
            low=10.0,
            close=200.0,
        ),
        Bar(
            at=datetime(2026, 9, 2, 15, 0, tzinfo=timezone.utc),
            high=110.0,
            low=100.0,
            close=105.0,
        ),
        Bar(
            at=datetime(2026, 9, 2, 19, 0, tzinfo=timezone.utc),
            high=112.0,
            low=98.0,
            close=101.0,
        ),
        Bar(
            at=datetime(2026, 9, 3, 14, 0, tzinfo=timezone.utc),
            high=200.0,
            low=50.0,
            close=120.0,
        ),
    ]
    AT = datetime(2026, 9, 3, 16, 0, tzinfo=timezone.utc)

    def test_the_generation_day_is_excluded(self):
        found = prior_day_extremes(self.SERIES, self.AT)
        assert (found.high, found.low) == (112.0, 98.0)

    def test_it_is_the_most_recent_prior_day_not_the_whole_history(self):
        found = prior_day_extremes(self.SERIES, self.AT)
        assert found.session_date == date(2026, 9, 2)

    def test_a_gap_falls_back_to_the_last_day_with_tape(self):
        at = datetime(2026, 9, 7, 16, 0, tzinfo=timezone.utc)
        found = prior_day_extremes(self.SERIES, at)
        assert found.session_date == date(2026, 9, 3)
        assert (found.high, found.low) == (200.0, 50.0)

    def test_no_prior_tape_measures_nothing(self):
        at = datetime(2026, 9, 1, 16, 0, tzinfo=timezone.utc)
        assert prior_day_extremes(self.SERIES, at) is None

    def test_bars_after_the_generation_are_ignored(self):
        series = [
            *self.SERIES,
            Bar(
                at=datetime(2026, 9, 4, 14, 0, tzinfo=timezone.utc),
                high=999.0,
                low=1.0,
                close=500.0,
            ),
        ]
        found = prior_day_extremes(series, self.AT)
        assert found.session_date == date(2026, 9, 2)
        assert (found.high, found.low) == (112.0, 98.0)


class TestPriorCashSessionExtremes:
    """09:30 to 16:00 New York, and only a session that has already closed."""

    SERIES = [
        Bar(
            at=datetime(2026, 9, 2, 11, 0, tzinfo=timezone.utc),
            high=150.0,
            low=90.0,
            close=120.0,
        ),
        Bar(
            at=datetime(2026, 9, 2, 14, 0, tzinfo=timezone.utc),
            high=120.0,
            low=105.0,
            close=110.0,
        ),
        Bar(
            at=datetime(2026, 9, 2, 19, 30, tzinfo=timezone.utc),
            high=118.0,
            low=100.0,
            close=112.0,
        ),
        Bar(
            at=datetime(2026, 9, 2, 21, 0, tzinfo=timezone.utc),
            high=160.0,
            low=80.0,
            close=140.0,
        ),
        Bar(
            at=datetime(2026, 9, 3, 14, 0, tzinfo=timezone.utc),
            high=130.0,
            low=95.0,
            close=100.0,
        ),
    ]

    def test_the_overnight_tape_is_outside_the_cash_session(self):
        at = datetime(2026, 9, 3, 16, 0, tzinfo=timezone.utc)
        found = prior_cash_session_extremes(self.SERIES, at)
        assert (found.high, found.low) == (120.0, 100.0)
        assert found.session_date == date(2026, 9, 2)

    def test_a_session_still_open_is_not_the_prior_one(self):
        at = datetime(2026, 9, 3, 16, 0, tzinfo=timezone.utc)
        assert prior_cash_session_extremes(self.SERIES, at).session_date == (
            date(2026, 9, 2)
        )

    def test_a_closed_session_the_same_day_is_the_prior_one(self):
        at = datetime(2026, 9, 3, 21, 0, tzinfo=timezone.utc)
        found = prior_cash_session_extremes(self.SERIES, at)
        assert found.session_date == date(2026, 9, 3)
        assert (found.high, found.low) == (130.0, 95.0)

    def test_no_closed_session_measures_nothing(self):
        at = datetime(2026, 9, 2, 16, 0, tzinfo=timezone.utc)
        assert prior_cash_session_extremes(self.SERIES, at) is None

    def test_the_open_minute_is_inside_the_session(self):
        series = [
            *self.SERIES,
            Bar(
                at=datetime(2026, 9, 2, 13, 30, tzinfo=timezone.utc),
                high=121.0,
                low=99.0,
                close=110.0,
            ),
        ]
        at = datetime(2026, 9, 3, 16, 0, tzinfo=timezone.utc)
        found = prior_cash_session_extremes(series, at)
        assert (found.high, found.low) == (121.0, 99.0)

    def test_the_close_minute_is_outside_the_session(self):
        series = [
            *self.SERIES,
            Bar(
                at=datetime(2026, 9, 2, 20, 0, tzinfo=timezone.utc),
                high=121.0,
                low=99.0,
                close=110.0,
            ),
        ]
        at = datetime(2026, 9, 3, 16, 0, tzinfo=timezone.utc)
        found = prior_cash_session_extremes(series, at)
        assert (found.high, found.low) == (120.0, 100.0)
