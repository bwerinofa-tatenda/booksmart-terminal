from datetime import datetime, timedelta, timezone

from booksmart.research.acceptance_replay import Close, Judged, Print, Run
from booksmart.research.acceptance_scoring import (
    Cell,
    Tally,
    absolute_floors,
    base_rate,
    best_cell,
    direction,
    hourly_up_rate,
    kind_verdict,
    minute_volume_medians,
    ny_minute_of_day,
    product_verdict,
    race_table,
    reclaims,
    scored_runs,
    share_floor_at,
    tally,
)
from booksmart.research.episode_outcomes import Bar, RaceVerdict

T0 = datetime(2026, 9, 10, 14, 0, tzinfo=timezone.utc)


def _at(minute):
    return T0 + timedelta(minutes=minute)


def _c(minute, cum_closes, cum_volume):
    return Close(at=_at(minute), edge_now=3310.0, cum_closes=cum_closes, cum_volume=cum_volume)


def _r(side, end, ended_at, *closes, session=0):
    return Run(session=session, side=side, edge=3310.0, closes=closes, end=end, ended_at=ended_at)


def _j(minute, *volumes):
    return Judged(
        start=_at(minute),
        close=3310.0,
        val=3290.0,
        vah=3310.0,
        prints=tuple(Print(3310.0, volume) for volume in volumes),
    )


def _cell(min_closes, q, floor, form="absolute"):
    return Cell(rule="session", form=form, min_closes=min_closes, q=q, floor=floor)


def _flat(_close):
    return 150.0


def test_the_four_sides_map_to_two_directions():
    assert direction("above") == "UP"
    assert direction("LONG") == "UP"
    assert direction("below") == "DOWN"
    assert direction("SHORT") == "DOWN"


def test_a_tally_decides_an_up_or_a_down_and_counts_the_continuation():
    races = {
        _at(0): RaceVerdict.UP,
        _at(1): RaceVerdict.DOWN,
        _at(2): RaceVerdict.NEITHER,
        _at(3): RaceVerdict.AMBIGUOUS,
    }
    events = [(_at(0), "UP"), (_at(1), "UP"), (_at(2), "UP"), (_at(3), "UP"), (_at(4), "UP")]

    assert tally(events, races) == Tally(2, 1)


def test_an_hour_rate_counts_up_over_what_it_decided():
    races = {
        _at(0): RaceVerdict.UP,
        _at(1): RaceVerdict.UP,
        _at(2): RaceVerdict.DOWN,
        _at(3): RaceVerdict.NEITHER,
        _at(60): RaceVerdict.AMBIGUOUS,
    }

    assert hourly_up_rate(races) == {14: 2 / 3}


def test_a_down_event_is_worth_the_remainder_of_its_hour():
    assert base_rate([(_at(0), "DOWN")], {14: 0.75}) == (0.25, 0)


def test_a_base_rate_leaves_out_an_event_whose_hour_is_absent():
    events = [(_at(0), "UP"), (_at(60), "UP")]

    assert base_rate(events, {14: 0.5}) == (0.5, 1)


def test_a_new_york_minute_of_day_is_read_before_the_offset():
    assert ny_minute_of_day(_at(0)) == 600
    assert ny_minute_of_day(datetime(2026, 11, 10, 22, 0, tzinfo=timezone.utc)) == 1020


def test_a_tally_has_no_rate_before_anything_is_decided():
    assert Tally(0, 0).rate is None
    assert Tally(4, 1).rate == 0.25


def test_the_absolute_floors_are_the_grid_rounded_over_the_median():
    assert absolute_floors(100.0) == (0, 25, 50, 100, 150, 200, 400, 800)


def test_a_share_floor_uses_the_slot_it_saw_and_the_overall_otherwise():
    floor_at = share_floor_at(0.25, {600: 200.0}, 50.0)

    assert floor_at(_c(0, 2, 300)) == 50.0
    assert floor_at(_c(1, 3, 300)) == 12.5


def test_a_minute_median_sums_the_prints_and_keys_on_new_york():
    minutes = [_j(0, 5, 5), _j(1, 20), _j(2, 30), _j(3, 100), _j(4, 5)]

    overall, by_slot = minute_volume_medians(minutes)

    assert overall == 20.0
    assert by_slot == {600: 10.0, 601: 20.0, 602: 30.0, 603: 100.0, 604: 5.0}


def test_scored_runs_ignores_a_gone_a_reset_and_a_toward_side_run():
    runs = [
        _r("above", "inside", _at(3), _c(0, 1, 100), _c(1, 2, 200)),
        _r("above", "flip", _at(6), _c(3, 1, 100)),
        _r("above", "gone", _at(7), _c(4, 1, 100)),
        _r("above", "reset", None, _c(5, 1, 100)),
        _r("below", "inside", _at(9), _c(6, 1, 100), _c(7, 2, 200)),
    ]

    assert scored_runs(runs, "pvah", 2, _flat) == ([(_at(1), "UP")], [(_at(6), "UP")])


def test_a_session_run_is_scored_on_either_side():
    runs = [
        _r("above", "flip", _at(3), _c(0, 1, 100)),
        _r("below", "flip", _at(6), _c(1, 1, 100)),
    ]

    assert scored_runs(runs, "session", 2, _flat) == ([], [(_at(3), "UP"), (_at(6), "DOWN")])


def test_a_tie_in_the_rate_gap_goes_to_the_fewer_closes():
    close_two = _cell(2, 0.0, 150)
    close_three = _cell(3, 0.0, 150)
    pair = (Tally(30, 20), Tally(30, 10))

    assert best_cell({close_two: pair, close_three: pair}) == close_two


def test_a_tie_on_closes_goes_to_the_smaller_absolute_floor():
    low = _cell(2, 0.0, 150)
    high = _cell(2, 0.0, 200)
    pair = (Tally(30, 20), Tally(30, 10))

    assert best_cell({low: pair, high: pair}) == low


def test_a_tie_on_closes_goes_to_the_smaller_share():
    low = _cell(2, 0.25, None, form="share")
    high = _cell(2, 0.5, None, form="share")
    pair = (Tally(30, 20), Tally(30, 10))

    assert best_cell({low: pair, high: pair}) == low


def test_a_cell_below_the_minimum_decided_is_not_a_candidate():
    thin = _cell(2, 0.0, 150)
    thick = _cell(3, 0.0, 150)
    scores = {
        thin: (Tally(29, 29), Tally(30, 0)),
        thick: (Tally(30, 1), Tally(30, 30)),
    }

    assert best_cell(scores) == thick


def test_a_product_passes_when_both_comparisons_clear():
    assert product_verdict(Tally(20, 10), Tally(20, 4), 0.4) == "pass"


def test_a_rate_equal_to_the_base_rate_does_not_pass():
    assert product_verdict(Tally(20, 10), Tally(20, 4), 0.5) == "fail"


def test_a_rejected_rate_matching_the_accepted_rate_does_not_pass():
    assert product_verdict(Tally(20, 10), Tally(20, 10), 0.4) == "fail"


def test_a_product_is_insufficient_below_the_minimum_decided():
    assert product_verdict(Tally(19, 19), Tally(20, 0), 0.1) == "insufficient"


def test_a_product_is_insufficient_without_a_base_rate():
    assert product_verdict(Tally(20, 10), Tally(20, 0), None) == "insufficient"


def test_a_kind_passes_only_when_every_product_passes():
    assert kind_verdict({"GC": "pass", "ES": "pass", "NQ": "pass"}) == "pass"
    assert kind_verdict({"GC": "pass", "ES": "insufficient", "NQ": "pass"}) == "insufficient"
    assert kind_verdict({"GC": "pass", "ES": "insufficient", "NQ": "fail"}) == "fail"


def test_a_reclaim_is_the_other_side_accepting_in_the_same_session():
    runs = [
        _r("above", "gone", _at(3), _c(0, 1, 100), _c(1, 2, 200)),
        _r("below", "gone", _at(6), _c(2, 1, 100), _c(3, 2, 200)),
    ]

    assert reclaims(runs, "pvah") == [(_at(3), "DOWN")]


def test_a_reclaim_does_not_cross_a_session():
    runs = [
        _r("above", "reset", None, _c(0, 1, 100), _c(1, 2, 200), session=0),
        _r("below", "gone", _at(6), _c(2, 1, 100), _c(3, 2, 200), session=1),
    ]

    assert reclaims(runs, "pvah") == []


def test_only_the_first_other_side_run_after_an_acceptance_is_a_reclaim():
    runs = [
        _r("above", "gone", _at(3), _c(0, 1, 100), _c(1, 2, 200)),
        _r("below", "gone", _at(6), _c(2, 1, 100), _c(3, 2, 200)),
        _r("below", "gone", _at(9), _c(4, 1, 100), _c(5, 2, 200)),
    ]

    assert reclaims(runs, "pvah") == [(_at(3), "DOWN")]


def test_a_reclaim_needs_both_runs_to_reach_two_closes_and_150():
    runs = [
        _r("above", "gone", _at(3), _c(0, 1, 100)),
        _r("below", "gone", _at(6), _c(1, 1, 100), _c(2, 2, 200)),
    ]

    assert reclaims(runs, "pvah") == []


def test_a_race_table_races_every_minute_from_its_own_close():
    bars = [
        Bar(at=_at(0), high=3301.0, low=3299.0, close=3300.0),
        Bar(at=_at(1), high=3301.0, low=3299.0, close=3300.0),
        Bar(at=_at(2), high=3306.5, low=3300.0, close=3306.0),
        Bar(at=_at(3), high=3310.0, low=3305.0, close=3309.0),
    ]
    stamps = [bar.at for bar in bars]

    assert race_table(bars, stamps, stamps, 6.1, None) == {
        _at(0): RaceVerdict.UP,
        _at(1): RaceVerdict.UP,
        _at(2): RaceVerdict.UNSCORABLE,
        _at(3): RaceVerdict.UNSCORABLE,
    }
