from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest
from booksmart.indicators.large_trades.study import build_study

from booksmart.core.types import Side
from booksmart.indicators.large_trades.types import LargeTradeAlert

NOW = datetime(2026, 10, 6, 15, 0, tzinfo=timezone.utc)
SESSION_START = datetime(2026, 10, 5, 22, 0, tzinfo=timezone.utc)
SESSION_MINUTES = 17 * 60


def _print(
    minutes_ago: float,
    side: Side = Side.BUY,
    volume: int = 30,
    price: float = 100.0,
) -> LargeTradeAlert:
    return LargeTradeAlert(
        instrument="ESZ6",
        alert_timestamp=NOW - timedelta(minutes=minutes_ago),
        threshold_contracts=25,
        trade_volume=volume,
        side=side,
        price=price,
    )


def _study(prints: list[LargeTradeAlert], **overrides) -> dict:
    kwargs = {
        "now": NOW,
        "session_start": SESSION_START,
        "last_price": 100.0,
        "floor": 25,
        "min_prints": 3,
        "lean_share": 0.33,
        "burst_gap_seconds": 5.0,
    }
    kwargs.update(overrides)
    return build_study(prints, **kwargs)


def _window(study: dict, name: str) -> dict:
    return next(row for row in study["windows"] if row["name"] == name)


def test_the_four_windows_come_back_shortest_first_with_the_session_last():
    study = _study([])

    assert [row["name"] for row in study["windows"]] == ["30m", "1h", "4h", "session"]


def test_a_print_is_counted_by_every_window_that_reaches_back_to_it():
    before_the_session = SESSION_MINUTES + 60
    study = _study([_print(m) for m in (before_the_session, 600, 200, 45, 10)])

    counts = {row["name"]: row["buy_count"] for row in study["windows"]}
    assert counts == {"30m": 1, "1h": 2, "4h": 3, "session": 4}


def test_a_print_exactly_one_window_length_old_has_left_that_window():
    study = _study([_print(30)])

    assert _window(study, "30m")["buy_count"] == 0
    assert _window(study, "1h")["buy_count"] == 1


def test_a_print_at_the_session_open_belongs_to_the_session():
    study = _study([_print(SESSION_MINUTES)])

    assert _window(study, "session")["buy_count"] == 1


def test_a_print_stamped_just_after_now_counts_as_new():
    study = _study([_print(-0.05)])

    assert _window(study, "30m")["buy_count"] == 1
    assert study["last_print"]["age_seconds"] == 0.0


def test_volume_and_net_are_split_by_side_and_signed_toward_the_buyers():
    study = _study([_print(20, volume=30), _print(15, volume=50), _print(5, Side.SELL, 40)])

    row = _window(study, "30m")
    assert (row["buy_count"], row["sell_count"]) == (2, 1)
    assert (row["buy_volume"], row["sell_volume"]) == (80, 40)
    assert row["net_volume"] == 40
    assert row["net_share"] == pytest.approx(40 / 120)


def test_net_and_share_are_negative_when_the_sellers_carry_the_volume():
    study = _study([_print(20, Side.SELL, 90), _print(5, volume=30)])

    row = _window(study, "30m")
    assert row["net_volume"] == -60
    assert row["net_share"] == pytest.approx(-0.5)


def test_an_empty_window_reports_no_share_no_largest_and_no_prices():
    row = _window(_study([_print(90)]), "30m")

    assert (row["buy_count"], row["sell_count"], row["net_volume"]) == (0, 0, 0)
    assert row["net_share"] is None
    assert row["largest"] is None
    assert row["buy_avg_price"] is None
    assert row["sell_avg_price"] is None
    assert row["change"] is None


def test_rate_is_prints_per_hour_of_the_window():
    study = _study([_print(25), _print(15, Side.SELL), _print(5)])

    assert _window(study, "30m")["rate_per_hour"] == pytest.approx(6.0)
    assert _window(study, "session")["rate_per_hour"] == pytest.approx(3 / 17)


def test_the_largest_print_carries_its_side_age_and_multiple_of_the_floor():
    study = _study([_print(20, volume=30), _print(12, Side.SELL, 100), _print(5, volume=60)])

    largest = _window(study, "30m")["largest"]
    assert largest["side"] == "SELL"
    assert largest["volume"] == 100
    assert largest["age_seconds"] == pytest.approx(720.0)
    assert largest["floor_multiple"] == pytest.approx(4.0)


def test_mean_size_and_average_price_are_per_side_and_weighted_by_volume():
    study = _study(
        [
            _print(20, volume=30, price=100.0),
            _print(10, volume=60, price=103.0),
            _print(5, Side.SELL, 40, 101.0),
        ]
    )

    row = _window(study, "30m")
    assert row["buy_mean_size"] == pytest.approx(45.0)
    assert row["buy_avg_price"] == pytest.approx(102.0)
    assert row["sell_mean_size"] == pytest.approx(40.0)
    assert row["sell_avg_price"] == pytest.approx(101.0)


def test_recency_names_the_newest_print_and_the_last_on_each_side():
    study = _study([_print(50, Side.SELL, 40, 99.0), _print(6, volume=42, price=101.5)])

    assert study["last_print"] == {
        "side": "BUY",
        "volume": 42,
        "price": 101.5,
        "age_seconds": pytest.approx(360.0),
    }
    assert study["seconds_since_buy"] == pytest.approx(360.0)
    assert study["seconds_since_sell"] == pytest.approx(3000.0)


def test_a_side_that_never_printed_has_no_time_since():
    study = _study([_print(6)])

    assert study["seconds_since_sell"] is None


def test_no_print_at_all_leaves_recency_and_the_run_empty():
    study = _study([])

    assert study["last_print"] is None
    assert study["run"] is None


def test_the_run_is_the_same_side_prints_that_end_at_the_newest():
    study = _study(
        [
            _print(90, Side.SELL, 40),
            _print(40, volume=30),
            _print(20, volume=35),
            _print(5, volume=45),
        ]
    )

    assert study["run"] == {
        "side": "BUY",
        "prints": 3,
        "volume": 110,
        "since_seconds": pytest.approx(2400.0),
        "after_flip": True,
    }


def test_a_run_with_no_opposite_print_before_it_did_not_follow_a_flip():
    study = _study([_print(40, Side.SELL), _print(5, Side.SELL)])

    assert study["run"]["prints"] == 2
    assert study["run"]["after_flip"] is False


@pytest.mark.parametrize(
    ("before", "now_", "expected"),
    [
        ([], [(Side.BUY, 30)], "BUILDING"),
        ([(Side.BUY, 30)], [(Side.BUY, 80)], "BUILDING"),
        ([(Side.SELL, 80)], [(Side.SELL, 30)], "FADING"),
        ([(Side.BUY, 80)], [(Side.BUY, 30), (Side.SELL, 30)], "FADING"),
        ([(Side.SELL, 50)], [(Side.BUY, 30)], "FLIPPED"),
        ([(Side.BUY, 30)], [(Side.SELL, 90)], "FLIPPED"),
        ([(Side.BUY, 40)], [(Side.BUY, 40)], "STEADY"),
    ],
)
def test_change_compares_a_window_with_the_equal_window_before_it(before, now_, expected):
    prints = [_print(45, side, volume) for side, volume in before]
    prints += [_print(10, side, volume) for side, volume in now_]

    row = _window(_study(prints), "30m")

    assert row["change"] == expected
    assert row["prior_net_volume"] == sum(
        volume if side is Side.BUY else -volume for side, volume in before
    )


def test_the_session_window_has_no_window_before_it():
    row = _window(_study([_print(10)]), "session")

    assert row["change"] is None
    assert row["prior_net_volume"] is None


def test_same_side_prints_seconds_apart_count_as_one_order():
    start = 20.0
    prints = [
        _print(start),
        _print(start - 3 / 60),
        _print(start - 2.5 / 60, Side.SELL),
        _print(start - 6 / 60),
        _print(start - 2),
    ]

    row = _window(_study(prints), "30m")

    assert row["buy_count"] == 4
    assert row["buy_orders"] == 2
    assert row["sell_orders"] == 1


@pytest.mark.parametrize(("gap_seconds", "orders"), [(5.0, 1), (5.001, 2)])
def test_the_burst_gap_is_the_longest_pause_inside_one_order(gap_seconds, orders):
    first = _print(20.0)
    second = replace(first, alert_timestamp=first.alert_timestamp + timedelta(seconds=gap_seconds))

    assert _window(_study([first, second]), "30m")["buy_orders"] == orders


def test_a_window_that_emptied_after_a_busy_one_is_fading():
    row = _window(_study([_print(45, Side.SELL, 60)]), "30m")

    assert row["change"] == "FADING"


def test_the_floor_the_thresholds_and_the_last_price_travel_with_the_study():
    study = _study([], last_price=4512.25, floor=15, min_prints=5, lean_share=0.5)

    assert study["floor"] == 15
    assert study["min_prints"] == 5
    assert study["lean_share"] == 0.5
    assert study["last_price"] == 4512.25
