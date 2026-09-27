from datetime import date, datetime, timedelta, timezone

import pytest

from booksmart.research.acceptance_replay import (
    ArmEvent,
    Judged,
    Print,
    accepted_at,
    cme_day,
    counted_volume,
    expected_events,
    prints_from_bar,
    segment_runs,
)

T0 = datetime(2026, 9, 10, 14, 0, tzinfo=timezone.utc)


def _at(minute):
    return T0 + timedelta(minutes=minute)


def _j(minute, close, prints=(), va=(3290.0, 3310.0)):
    return Judged(start=_at(minute), close=close, val=va[0], vah=va[1], prints=tuple(prints))


def _run_totalling_100_then_150():
    """A run whose cumulative volume is 100 at one close and 150 at the next."""
    return segment_runs(
        [
            [
                _j(0, 3315.0, [Print(3315.0, 100)]),
                _j(1, 3316.0, [Print(3316.0, 50)]),
                _j(2, 3316.0),
            ]
        ],
        "minute",
    )[0]


def test_cme_day_is_the_rollover_in_summer_time():
    assert cme_day(datetime(2026, 9, 10, 21, 0, tzinfo=timezone.utc)) == date(2026, 9, 11)
    assert cme_day(datetime(2026, 9, 10, 20, 59, tzinfo=timezone.utc)) == date(2026, 9, 10)


def test_cme_day_is_the_rollover_in_winter_time():
    assert cme_day(datetime(2026, 11, 10, 22, 0, tzinfo=timezone.utc)) == date(2026, 11, 11)
    assert cme_day(datetime(2026, 11, 10, 21, 59, tzinfo=timezone.utc)) == date(2026, 11, 10)


def test_counted_volume_follows_the_rule_and_refuses_an_unknown_one():
    prints = (Print(3309.0, 10), Print(3310.0, 20), Print(3311.0, 30))

    assert counted_volume(prints, "above", 3310.0, "minute") == 60
    assert counted_volume(prints, "above", 3310.0, "beyond") == 30
    assert counted_volume(prints, "below", 3310.0, "beyond") == 10
    with pytest.raises(ValueError, match="count rule"):
        counted_volume(prints, "above", 3310.0, "bogus")


def test_a_close_back_inside_ends_the_run_at_that_minute():
    runs = segment_runs(
        [
            [
                _j(0, 3315.0, [Print(3315.0, 100)]),
                _j(1, 3316.0, [Print(3316.0, 100)]),
                _j(2, 3300.0, [Print(3300.0, 5)]),
                _j(3, 3300.0),
            ]
        ],
        "minute",
    )

    (run,) = runs
    assert (run.side, run.edge, run.end, run.ended_at) == ("above", 3310.0, "inside", _at(2))
    assert [(c.at, c.edge_now, c.cum_closes, c.cum_volume) for c in run.closes] == [
        (_at(0), 3310.0, 1, 100),
        (_at(1), 3310.0, 2, 200),
    ]


def test_the_other_side_is_a_new_run_and_not_a_continuation():
    runs = segment_runs(
        [
            [
                _j(0, 3315.0, [Print(3315.0, 100)]),
                _j(1, 3285.0, [Print(3285.0, 50)]),
                _j(2, 3300.0),
                _j(3, 3300.0),
            ]
        ],
        "minute",
    )

    first, second = runs
    assert (first.side, first.edge, first.end, first.ended_at) == ("above", 3310.0, "flip", _at(1))
    assert (second.side, second.edge, second.end, second.ended_at) == (
        "below",
        3290.0,
        "inside",
        _at(2),
    )
    assert [(c.cum_closes, c.cum_volume) for c in second.closes] == [(1, 50)]


def test_a_value_area_that_goes_away_ends_the_run_and_starts_nothing():
    runs = segment_runs(
        [
            [
                _j(0, 3315.0),
                _j(1, 3316.0, va=(None, None)),
                _j(2, 3316.0),
            ]
        ],
        "minute",
    )

    (run,) = runs
    assert (run.side, run.edge, run.end, run.ended_at) == ("above", 3310.0, "gone", _at(1))
    assert len(run.closes) == 1


def test_a_run_still_open_at_a_session_end_resets_and_the_last_session_stays_open():
    # The two sessions restart the minute count, which segmentation tolerates
    # because it keys on the session index and never on the clock.
    runs = segment_runs(
        [
            [_j(0, 3315.0), _j(1, 3316.0)],
            [_j(0, 3300.0), _j(1, 3315.0), _j(2, 3316.0)],
        ],
        "minute",
    )

    first, second = runs
    assert (first.session, first.end, first.ended_at) == (0, "reset", None)
    assert (second.session, second.end, second.ended_at) == (1, "open", None)
    assert (len(first.closes), len(second.closes)) == (1, 1)
    assert second.closes[0].at == _at(1)


def test_a_close_exactly_on_the_edge_is_inside():
    assert segment_runs([[_j(0, 3310.0), _j(1, 3310.0)]], "minute") == []


def test_each_close_carries_the_edge_of_its_own_minute():
    (run,) = segment_runs(
        [
            [
                _j(0, 3315.0, va=(3290.0, 3310.0)),
                _j(1, 3316.0, va=(3290.0, 3312.0)),
                _j(2, 3316.0),
            ]
        ],
        "minute",
    )

    assert run.edge == 3310.0
    assert [c.edge_now for c in run.closes] == [3310.0, 3312.0]


def test_volume_past_the_edge_is_measured_from_the_anchored_edge():
    (run,) = segment_runs(
        [
            [
                _j(0, 3315.0, [Print(3300.0, 100), Print(3315.0, 50)]),
                _j(1, 3316.0, [Print(3300.0, 100), Print(3316.0, 60)]),
                _j(2, 3316.0),
            ]
        ],
        "beyond",
    )

    assert [(c.cum_closes, c.cum_volume) for c in run.closes] == [(1, 50), (2, 110)]


def test_a_run_that_meets_both_gates_is_accepted_and_never_rejected():
    (run,) = segment_runs(
        [
            [
                _j(0, 3315.0, [Print(3315.0, 100)]),
                _j(1, 3316.0, [Print(3316.0, 100)]),
                _j(2, 3300.0, [Print(3300.0, 5)]),
                _j(3, 3300.0),
            ]
        ],
        "minute",
    )

    assert expected_events([run], 2, 150) == [
        ArmEvent("STARTED", "above", 3310.0, 1, 100, _at(0)),
        ArmEvent("ACCEPTED", "above", 3310.0, 2, 200, _at(1)),
    ]


def test_a_rejection_at_a_flip_publishes_before_the_run_it_killed():
    runs = segment_runs(
        [
            [
                _j(0, 3315.0, [Print(3315.0, 100)]),
                _j(1, 3285.0, [Print(3285.0, 50)]),
                _j(2, 3300.0),
                _j(3, 3300.0),
            ]
        ],
        "minute",
    )

    assert expected_events(runs, 2, 150) == [
        ArmEvent("STARTED", "above", 3310.0, 1, 100, _at(0)),
        ArmEvent("REJECTED", "above", 3310.0, 1, 100, _at(1)),
        ArmEvent("STARTED", "below", 3290.0, 1, 50, _at(1)),
        ArmEvent("REJECTED", "below", 3290.0, 1, 50, _at(2)),
    ]


def test_a_start_and_its_own_acceptance_publish_in_that_order():
    (run,) = segment_runs(
        [
            [
                _j(0, 3315.0, [Print(3315.0, 100)]),
                _j(1, 3316.0, [Print(3316.0, 100)]),
                _j(2, 3300.0, [Print(3300.0, 5)]),
                _j(3, 3300.0),
            ]
        ],
        "minute",
    )

    assert expected_events([run], 1, 0) == [
        ArmEvent("STARTED", "above", 3310.0, 1, 100, _at(0)),
        ArmEvent("ACCEPTED", "above", 3310.0, 1, 100, _at(0)),
    ]


def test_a_reset_is_not_a_verdict_and_publishes_no_rejection():
    runs = segment_runs(
        [
            [_j(0, 3315.0), _j(1, 3316.0)],
            [_j(0, 3300.0), _j(1, 3315.0), _j(2, 3316.0)],
        ],
        "minute",
    )

    assert [(e.kind, e.minute) for e in expected_events(runs, 2, 0)] == [
        ("STARTED", _at(0)),
        ("STARTED", _at(1)),
    ]


def test_an_acceptance_carries_the_edge_of_the_minute_that_accepted_it():
    (run,) = segment_runs(
        [
            [
                _j(0, 3315.0, va=(3290.0, 3310.0)),
                _j(1, 3316.0, va=(3290.0, 3312.0)),
                _j(2, 3316.0),
            ]
        ],
        "minute",
    )

    accepted = [e for e in expected_events([run], 2, 0) if e.kind == "ACCEPTED"]
    assert accepted == [ArmEvent("ACCEPTED", "above", 3312.0, 2, 0, _at(1))]


def test_accepted_at_takes_the_close_that_reaches_the_floor():
    run = _run_totalling_100_then_150()

    assert accepted_at(run, 2, lambda close: 150.0) is run.closes[1]


def test_accepted_at_is_none_when_the_run_never_carries_enough_closes():
    run = _run_totalling_100_then_150()

    assert accepted_at(run, 3, lambda close: 150.0) is None


def test_accepted_at_reads_the_floor_of_each_close():
    run = _run_totalling_100_then_150()

    def floor(close):
        return 100.0 if close.at == _at(0) else 1_000.0

    assert accepted_at(run, 1, floor) is run.closes[0]


def test_a_bar_with_no_remainder_spreads_evenly():
    prints = prints_from_bar(100.0, 101.0, 10, 101.0, 0.25)

    assert prints == (
        Print(100.0, 2),
        Print(100.25, 2),
        Print(100.5, 2),
        Print(100.75, 2),
        Print(101.0, 2),
    )
    assert sum(p.volume for p in prints) == 10


def test_a_remainder_lands_on_the_prices_nearest_the_close():
    prints = prints_from_bar(100.0, 101.0, 13, 101.0, 0.25)

    assert prints == (
        Print(100.0, 2),
        Print(100.25, 2),
        Print(100.5, 3),
        Print(100.75, 3),
        Print(101.0, 3),
    )
    assert sum(p.volume for p in prints) == 13


def test_a_tie_in_distance_lands_on_the_lower_price():
    prints = prints_from_bar(100.0, 101.0, 12, 100.5, 0.25)

    assert prints == (
        Print(100.0, 2),
        Print(100.25, 3),
        Print(100.5, 3),
        Print(100.75, 2),
        Print(101.0, 2),
    )
    assert sum(p.volume for p in prints) == 12


def test_prices_left_at_zero_are_omitted():
    prints = prints_from_bar(100.0, 101.0, 3, 100.0, 0.25)

    assert prints == (Print(100.0, 1), Print(100.25, 1), Print(100.5, 1))
    assert sum(p.volume for p in prints) == 3


def test_a_bar_of_one_price_keeps_all_of_its_volume():
    prints = prints_from_bar(100.0, 100.0, 7, 100.0, 0.25)

    assert prints == (Print(100.0, 7),)
    assert sum(p.volume for p in prints) == 7
