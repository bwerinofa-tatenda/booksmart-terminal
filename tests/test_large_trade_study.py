from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.ai.mech_dimensions import classify_large_trades
from booksmart.core.types import Side, TradeEvent
from booksmart.indicators.concentration import ConcentrationConfig
from booksmart.indicators.large_trades import LargeTradeConfig, LargeTradeTracker
from booksmart.indicators.large_trades.study import build_study
from booksmart.indicators.large_trades.types import LargeTradeAlert

NOW = datetime(2026, 10, 6, 15, 0, tzinfo=timezone.utc)
SESSION_START = datetime(2026, 10, 5, 22, 0, tzinfo=timezone.utc)
SESSION_MINUTES = 17 * 60
DAY_OLD = 25 * 60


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


def _trade(
    minutes_ago: float,
    side: Side = Side.BUY,
    volume: int = 30,
    price: float = 100.0,
    instrument: str = "ESZ6",
) -> TradeEvent:
    return TradeEvent(
        instrument=instrument,
        exchange_timestamp=NOW - timedelta(minutes=minutes_ago),
        price=price,
        volume=volume,
        side=side,
        trade_id=f"t-{minutes_ago}",
    )


def _tracker(**config) -> LargeTradeTracker:
    return LargeTradeTracker(LargeTradeConfig(threshold_contracts=25, **config))


def _tracker_study(tracker: LargeTradeTracker, instrument: str = "ESZ6:CME") -> dict:
    return tracker.get_state(instrument, now=NOW)["study"]


def test_the_tracker_studies_its_prints_at_its_floor_and_its_last_price():
    tracker = _tracker()
    tracker.on_trade(_trade(20, volume=40))
    tracker.on_trade(_trade(10, volume=5, price=101.25))

    study = _tracker_study(tracker)

    assert _window(study, "30m")["buy_count"] == 1
    assert study["floor"] == 25
    assert study["last_price"] == 101.25


def test_the_study_counts_a_print_the_last_ten_list_has_dropped():
    tracker = _tracker()
    for minutes_ago in (200, *range(25, 15, -1)):
        tracker.on_trade(_trade(minutes_ago))

    state = tracker.get_state("ESZ6:CME", now=NOW)

    assert _window(state["study"], "4h")["buy_count"] == 11
    assert len(state["recent_alerts"]) == 10


def test_a_session_reset_leaves_the_study_of_the_prints():
    tracker = _tracker()
    tracker.on_trade(_trade(50, Side.SELL, 60))
    tracker.on_trade(_trade(10, volume=40))

    tracker.reset_session()

    state = tracker.get_state("ESZ6:CME", now=NOW)
    row = _window(state["study"], "1h")
    assert (row["buy_count"], row["sell_count"], row["net_volume"]) == (1, 1, -20)
    assert state["recent_alerts"] == []


@pytest.mark.parametrize(("minutes_ago", "kept"), [(24 * 60 - 1, True), (24 * 60, False)])
def test_the_study_forgets_a_print_once_it_is_a_day_old(minutes_ago, kept):
    tracker = _tracker()
    tracker.on_trade(_trade(minutes_ago))

    assert (_tracker_study(tracker)["last_print"] is not None) is kept


def test_the_tracker_opens_the_session_window_at_the_evening_open_in_new_york():
    tracker = _tracker()
    tracker.on_trade(_trade(SESSION_MINUTES + 1))
    tracker.on_trade(_trade(SESSION_MINUTES))

    row = _window(_tracker_study(tracker), "session")

    assert row["buy_count"] == 1
    assert row["seconds"] == SESSION_MINUTES * 60


def test_the_study_holds_only_the_contract_asked_for():
    tracker = _tracker()
    tracker.on_trade(_trade(20, instrument="ESZ6"))
    tracker.on_trade(_trade(15, Side.SELL, instrument="ESH7"))
    tracker.on_trade(_trade(10, Side.SELL, instrument="ESH7"))

    assert _window(_tracker_study(tracker, "ESZ6:CME"), "30m")["sell_count"] == 0
    assert _window(_tracker_study(tracker, "ESH7:CME"), "30m")["sell_count"] == 2


def test_a_floor_update_keeps_the_prints_and_the_study_thresholds():
    tracker = _tracker(study_min_prints=5, study_lean_share=0.5)
    tracker.on_trade(_trade(10))

    tracker.set_threshold_contracts(15)

    study = _tracker_study(tracker)
    assert (study["floor"], study["min_prints"], study["lean_share"]) == (15, 5, 0.5)
    assert _window(study, "30m")["buy_count"] == 1


def test_a_raised_floor_drops_the_smaller_prints_from_the_study():
    tracker = _tracker()
    tracker.on_trade(_trade(20, volume=30))
    tracker.on_trade(_trade(10, volume=60))

    tracker.set_threshold_contracts(50)

    row = _window(_tracker_study(tracker), "30m")
    assert row["buy_count"] == 1
    assert row["largest"]["floor_multiple"] == pytest.approx(1.2)


@pytest.mark.parametrize(("gap_seconds", "orders"), [(5.0, 1), (2.0, 2)])
def test_the_tracker_joins_bursts_at_its_clusterer_gap(gap_seconds, orders):
    tracker = LargeTradeTracker(
        LargeTradeConfig(threshold_contracts=25),
        ConcentrationConfig(burst_timeout_seconds=gap_seconds),
    )
    tracker.on_trade(_trade(10))
    tracker.on_trade(_trade(10 - 3 / 60))

    assert _window(_tracker_study(tracker), "30m")["buy_orders"] == orders


def test_a_seed_adds_only_the_stored_prints_older_than_the_ones_already_held():
    tracker = _tracker()
    tracker.on_trade(_trade(5, volume=40))

    tracker.seed_prints([_print(50, Side.SELL), _print(5, volume=40)])

    study = _tracker_study(tracker)
    row = _window(study, "1h")
    assert (row["buy_count"], row["sell_count"]) == (1, 1)
    assert study["last_print"]["side"] == "BUY"


def test_a_seed_into_an_empty_tracker_restores_every_print():
    tracker = _tracker()

    tracker.seed_prints([_print(50, Side.SELL), _print(20), _print(5)])

    row = _window(_tracker_study(tracker), "1h")
    assert (row["buy_count"], row["sell_count"]) == (2, 1)


def _study_a_minute_after_the_day_old_sell(tracker: LargeTradeTracker) -> dict:
    return tracker.get_state("ESZ6:CME", now=NOW - timedelta(minutes=DAY_OLD - 1))["study"]


def test_a_new_print_drops_the_held_prints_a_day_older_than_it():
    tracker = _tracker()
    tracker.on_trade(_trade(DAY_OLD, Side.SELL))

    tracker.on_trade(_trade(10))

    study = _study_a_minute_after_the_day_old_sell(tracker)
    assert study["seconds_since_sell"] is None, "the store still holds the day-old sell"


def test_a_new_print_drops_the_seeded_prints_a_day_older_than_it():
    tracker = _tracker()
    tracker.seed_prints([_print(DAY_OLD, Side.SELL), _print(60)])

    tracker.on_trade(_trade(10))

    study = _study_a_minute_after_the_day_old_sell(tracker)
    assert study["seconds_since_sell"] is None, "the store still holds the seeded day-old sell"


def test_the_study_takes_no_last_price_from_another_contract():
    tracker = _tracker()
    for minutes_ago in (20, 15, 10):
        tracker.on_trade(_trade(minutes_ago, instrument="ESH7"))
    tracker.on_trade(_trade(5, volume=5, price=250.0, instrument="ESZ6"))

    state = tracker.get_state("ESH7:CME", now=NOW)

    assert state["study"]["last_price"] is None
    assert classify_large_trades({"large_trades": state}, None, NOW).bias == "NEUTRAL"
