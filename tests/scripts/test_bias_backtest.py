"""The 30m bias backtest's own tests (plan: tasks/bias-backtest-2026-10-19.md).

Synthetic 1m bars and runs only; ``query`` and ``load`` are the doors to the
container and nothing here calls them. Every test asserts on the returned
trades, outcomes or verdicts, never on the rendered report.

A 5m bucket built by ``bucket`` has a range of exactly ``rng`` and opens at the
previous close, so every true range, and so the ATR, equals ``rng``.
"""

from __future__ import annotations

import dataclasses
import importlib.util
import json
import sys
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path

import pytest

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "bias_backtest.py"
_spec = importlib.util.spec_from_file_location("bias_backtest", _SCRIPT)
assert _spec and _spec.loader
S = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = S
_spec.loader.exec_module(S)

B = 300
T0 = int(datetime(2026, 10, 14, 14, 0, tzinfo=timezone.utc).timestamp())
GREENS = ((100.0, 100.5), (100.5, 101.0))


# -- tape builders ------------------------------------------------------------


def _bar(epoch, o, h, lo, c):
    return S.Bar(epoch=epoch, open=o, high=h, low=lo, close=c)


def bucket(start, o, c, rng=2.0):
    """Five 1m bars forming one 5m bucket: open o, close c, range rng."""
    pad = (rng - abs(c - o)) / 2
    high, low = max(o, c) + pad, min(o, c) - pad
    return [
        _bar(start, o, o, o, o),
        _bar(start + 60, o, o, o, o),
        _bar(start + 120, o, high, low, o),
        _bar(start + 180, o, o, o, o),
        _bar(start + 240, o, max(o, c), min(o, c), c),
    ]


def flat_buckets(start, n, price, rng=2.0):
    bars = []
    for i in range(n):
        bars += bucket(start + i * B, price, price, rng)
    return bars


def with_bar(bars, epoch, o, h, lo, c):
    return [_bar(epoch, o, h, lo, c) if b.epoch == epoch else b for b in bars]


def tape(*, rng=2.0, greens=GREENS, tail=10, warm=16, start=T0, price=100.0):
    bars = flat_buckets(start - warm * B, warm, price, rng)
    t = start
    for o, c in greens:
        bars += bucket(t, o, c, rng)
        t += B
    return bars + flat_buckets(t, tail, greens[-1][1], rng)


def mirror(bars, centre=100.0):
    return [
        _bar(b.epoch, 2 * centre - b.open, 2 * centre - b.low, 2 * centre - b.high,
             2 * centre - b.close)
        for b in bars
    ]


def run(gen, as_of=T0, perm="LONG", status="answered"):
    return S.Run(generated_at=gen, as_of=as_of, status=status, permission=perm)


def sim(runs, bars, events=(), *, none_exits=False, product="ES"):
    return S.simulate(product, runs, bars, list(events), exit_on_none=none_exits)


def _stop_bucket(t, p, kind):
    """The bucket that follows a fill at its first minute, ending red."""
    flat = [_bar(t + 60 * i, p - 1, p - 1, p - 1, p - 1) for i in (1, 2, 3)]
    if kind == "stop":
        first = _bar(t, p, p + 0.2, p - 10, p - 1)
        last, close = _bar(t + 240, p - 1, p - 1, p - 3, p - 3), p - 3
    elif kind == "news":
        first = _bar(t, p, p + 0.2, p - 0.5, p - 1)
        last, close = _bar(t + 240, p - 1, p - 1, p - 3, p - 3), p - 3
    else:
        first = _bar(t, p, p + 0.2, p - 0.5, p - 0.5)
        flat = [
            _bar(t + 60, p - 8, p - 8, p - 9, p - 8.5),
            *[_bar(t + 60 * i, p - 8.5, p - 8.5, p - 8.5, p - 8.5) for i in (2, 3)],
        ]
        last, close = _bar(t + 240, p - 8.5, p - 8.5, p - 8.5, p - 8.5), p - 8.5
    return [first, *flat, last], close


def cycle_tape(t0, kinds):
    """Two greens, then one stopped-out cycle (red, green, green) per kind."""
    bars = flat_buckets(t0 - 16 * B, 16, 100.0) + bucket(t0, 100.0, 100.5)
    bars += bucket(t0 + B, 100.5, 101.0)
    t, p, events = t0 + 2 * B, 101.0, []
    for kind in kinds:
        stop, q = _stop_bucket(t, p, kind)
        if kind == "news":
            events.append(t + 360)
        bars += stop + bucket(t + B, q, q + 0.5) + bucket(t + 2 * B, q + 0.5, q + 1.0)
        t, p = t + 3 * B, q + 1.0
    return bars + flat_buckets(t, 6, p), events


def doji_stop_tape(after, *, early_red=False):
    """Greens, a bucket whose first minute stops the trade out and which closes
    flat, then the buckets in ``after`` as (open, close) pairs. ``early_red``
    puts a red close well before the trade."""
    if early_red:
        bars = flat_buckets(T0 - 16 * B, 12, 100.0) + bucket(T0 - 4 * B, 100.0, 99.5)
        bars += flat_buckets(T0 - 3 * B, 3, 100.0)
    else:
        bars = flat_buckets(T0 - 16 * B, 16, 100.0)
    bars += bucket(T0, *GREENS[0])
    bars += bucket(T0 + B, *GREENS[1])
    bars += [
        _bar(T0 + 2 * B, 101.0, 101.2, 97.0, 97.5),
        *[_bar(T0 + 2 * B + 60 * i, 97.5, 97.5, 97.5, 97.5) for i in (1, 2, 3)],
        _bar(T0 + 2 * B + 240, 97.5, 101.0, 97.5, 101.0),
    ]
    t = T0 + 3 * B
    for o, c in after:
        bars += bucket(t, o, c)
        t += B
    return bars + flat_buckets(t, 6, after[-1][1])


# -- 5m buckets ---------------------------------------------------------------


def test_a_bucket_with_four_of_five_minutes_exists_and_one_with_three_does_not():
    minutes = [_bar(T0 + 60 * i, i + 1, 20, 0, i + 11) for i in range(5)]
    four = S.five_minute_buckets(minutes[:4])
    assert [(b.start, b.open, b.close, b.high, b.low) for b in four] == [(T0, 1, 14, 20, 0)]
    assert S.five_minute_buckets(minutes[:3]) == [], "3 of 5 minutes must not form a bucket"


# -- entry --------------------------------------------------------------------


def test_two_greens_before_generated_at_fill_at_the_first_open_after_it_rounded_up():
    result = sim([run(T0 + 1230)], tape())
    (trade,) = result.trades
    assert trade.fill_time == T0 + 1260, "fill must wait for generated_at rounded up"
    assert trade.entry == pytest.approx(101.25), "open 101.0 plus one tick against"


def test_the_atr_is_read_as_of_the_signals_close_not_the_fill():
    bars = tape()
    wide = flat_buckets(T0 + 2 * B, 2, 101.0, rng=6.0)
    bars = [b for b in bars if not T0 + 2 * B <= b.epoch < T0 + 4 * B] + wide
    (trade,) = sim([run(T0 + 1230)], sorted(bars, key=lambda b: b.epoch)).trades
    assert trade.atr == pytest.approx(2.0)
    assert trade.stop_distance == pytest.approx(3.0)


def test_a_green_bucket_that_ends_before_the_horizon_close_does_not_count():
    assert sim([run(T0 + 660, as_of=T0 + 600)], tape()).trades == []
    assert len(sim([run(T0 + 660, as_of=T0 + 300)], tape()).trades) == 1


def test_two_greens_with_a_missing_bucket_between_them_are_not_adjacent():
    bars = flat_buckets(T0 - 16 * B, 16, 100.0) + bucket(T0, *GREENS[0])
    bars += bucket(T0 + 2 * B, *GREENS[1]) + flat_buckets(T0 + 3 * B, 10, 101.0)
    result = sim([run(T0 + 600)], bars)
    assert result.trades == []
    assert not result.skips, f"no signal should be raised, but skips were {dict(result.skips)}"


def test_the_horizon_is_the_5m_boundary_at_or_before_as_of():
    assert len(sim([run(T0 + 660, as_of=T0 + 310)], tape()).trades) == 1


def test_a_signal_after_the_60_minute_expiry_is_not_counted_at_all():
    result = sim([run(T0 + 600)], tape(start=T0 + 4500))
    assert result.trades == []
    assert result.skips["permission"] == 0, "the run had expired, so it raised no signal"


def test_a_signal_with_no_bar_to_fill_on_is_counted():
    result = sim([run(T0 + 600)], tape(tail=0))
    assert result.trades == []
    assert result.skips["no_bar"] == 1


def test_a_short_needs_two_reds_and_mirrors_the_long():
    bars = mirror(tape())
    bars = with_bar(bars, T0 + 600, 99.0, 102.0, 94.0, 99.0)
    (trade,) = sim([run(T0 + 600, perm="SHORT")], bars).trades
    assert trade.side == "SHORT"
    assert trade.entry == pytest.approx(98.75)
    assert [leg.price for leg in trade.legs] == [pytest.approx(102.0)] * 2
    assert trade.net == pytest.approx(-34.5)


def test_a_signal_whose_fill_finds_a_different_permission_is_skipped():
    runs = [run(T0 + 610), run(T0 + 630, as_of=T0 + 600, perm="NONE")]
    result = sim(runs, tape())
    assert result.trades == []
    assert result.skips["permission"] == 1


def test_signals_while_a_position_is_open_are_skipped():
    greens = ((100.0, 100.5), (100.5, 101.0), (101.0, 101.5), (101.5, 102.0))
    result = sim([run(T0 + 1230)], tape(greens=greens))
    assert len(result.trades) == 1
    assert result.skips["position_open"] == 2


def test_no_signal_is_taken_without_an_atr():
    result = sim([run(T0 + 600)], tape(warm=5))
    assert result.trades == []
    assert result.skips["no_atr"] == 1


# -- stop and targets ---------------------------------------------------------


def test_a_bar_that_reaches_both_the_stop_and_tp1_is_a_stop_for_both_contracts():
    bars = with_bar(tape(), T0 + 600, 101.0, 106.0, 98.0, 101.0)
    (trade,) = sim([run(T0 + 600)], bars).trades
    assert [leg.reason for leg in trade.legs] == ["stop", "stop"]
    assert [leg.price for leg in trade.legs] == [pytest.approx(98.0)] * 2
    assert trade.net == pytest.approx(-34.5), "2 contracts x 3.25 pts x $5, less $2"
    assert trade.r == pytest.approx(-1.15)
    assert trade.floor_bound is False


def test_after_tp1_the_second_contract_exits_at_entry_on_a_later_bar():
    bars = with_bar(tape(), T0 + 600, 101.0, 105.5, 100.0, 101.0)
    bars = with_bar(bars, T0 + 660, 101.5, 102.0, 101.0, 101.5)
    (trade,) = sim([run(T0 + 600)], bars).trades
    assert [(leg.reason, leg.price) for leg in trade.legs] == [
        ("tp1", pytest.approx(105.25)),
        ("breakeven", pytest.approx(101.0)),
    ]
    assert trade.exit_time == T0 + 720, "break-even must wait for the bar after TP1"


def test_an_open_beyond_the_stop_fills_at_the_open_not_the_stop():
    cycle, _ = cycle_tape(T0, ["gap"])
    (trade, *_) = sim([run(T0 + 600)], cycle).trades
    assert trade.legs[0].price == pytest.approx(92.75), "open 93.0 less one tick"
    assert trade.r == pytest.approx(-2.9)


def test_when_1p5_atr_is_under_8_ticks_the_stop_is_8_ticks_and_targets_stay_on_the_atr():
    bars = tape(rng=0.5, greens=((100.0, 100.25), (100.25, 100.5)))
    bars = with_bar(bars, T0 + 600, 100.5, 102.5, 100.4, 100.5)
    (trade,) = sim([run(T0 + 600)], bars).trades
    assert trade.stop_distance == pytest.approx(2.0)
    assert trade.floor_bound is True
    assert [(leg.reason, leg.price) for leg in trade.legs] == [
        ("tp1", pytest.approx(101.75)),
        ("tp2", pytest.approx(102.25)),
    ]
    assert trade.exit_time == T0 + 660, "a trade that finishes in a bar is out at that bar's close"


# -- bias flips ---------------------------------------------------------------


def test_an_opposite_run_exits_at_the_next_open_with_one_tick_against():
    runs = [run(T0 + 600), run(T0 + 1230, as_of=T0 + 1200, perm="SHORT")]
    (trade,) = sim(runs, tape()).trades
    assert [(leg.reason, leg.price) for leg in trade.legs] == [("flip", pytest.approx(100.75))] * 2
    assert trade.exit_time == T0 + 1260


def test_a_flip_that_lands_before_a_late_fill_bar_exits_on_the_bar_after_it():
    bars = [b for b in tape() if b.epoch != T0 + 600]
    runs = [run(T0 + 600), run(T0 + 610, as_of=T0 + 600, perm="SHORT")]
    (trade,) = sim(runs, bars).trades
    assert trade.fill_time == T0 + 660, "the minute at 600 is missing, so the fill is a minute late"
    assert trade.exit_time == T0 + 720, "a position can't be closed in the bar that opened it"


@pytest.mark.parametrize(
    ("second", "label"),
    [
        (run(T0 + 1230, as_of=T0 + 1200, perm="NONE"), "answered NONE"),
        (run(T0 + 1230, as_of=T0 + 1200, perm=None, status="failed"), "unanswered"),
    ],
)
def test_a_none_run_holds_in_the_base_case_and_exits_in_the_variant(second, label):
    runs = [run(T0 + 600), second]
    (held,) = sim(runs, tape()).trades
    assert [leg.reason for leg in held.legs] == ["data_end"] * 2, label
    assert held.data_end is True
    (out,) = sim(runs, tape(), none_exits=True).trades
    assert [(leg.reason, leg.price) for leg in out.legs] == [("none", pytest.approx(100.75))] * 2
    assert out.exit_time == T0 + 1260
    assert out.data_end is False


@pytest.mark.parametrize("later", [[], [run(T0 + 4800)]], ids=["last run", "gap before next"])
def test_a_bias_that_expires_after_60_minutes_counts_as_none(later):
    bars = tape(tail=14)
    (held,) = sim([run(T0 + 600), *later], bars).trades
    assert held.legs[0].reason == "data_end"
    (out,) = sim([run(T0 + 600), *later], bars, none_exits=True).trades
    assert out.legs[0].reason == "none"
    assert out.exit_time == T0 + 4200


def _hold_tape():
    bars = tape(greens=GREENS, tail=0) + flat_buckets(T0 + 600, 2, 101.0)
    bars += bucket(T0 + 1200, 101.0, 100.5) + bucket(T0 + 1500, 100.5, 100.0)
    return bars + flat_buckets(T0 + 1800, 8, 100.0)


_HOLD_RUNS = [run(T0 + 600), run(T0 + 1230, as_of=T0 + 1200, perm="SHORT")]


def test_with_the_flip_exit_off_an_opposite_run_neither_exits_nor_enters():
    held = S.simulate("ES", _HOLD_RUNS, _hold_tape(), [], exit_on_flip=False)
    (trade,) = held.trades
    assert trade.side == "LONG"
    assert [(leg.reason, leg.price) for leg in trade.legs] == [("data_end", pytest.approx(100.0))] * 2
    assert trade.exit_time == T0 + 4200
    assert trade.net == pytest.approx(-14.5)
    assert held.skips["position_open"] == 1

    flipped = S.simulate("ES", _HOLD_RUNS, _hold_tape(), [])
    long_trade, short_trade = flipped.trades
    assert [(leg.reason, leg.price) for leg in long_trade.legs] == [("flip", pytest.approx(100.75))] * 2
    assert long_trade.exit_time == T0 + 1260
    assert long_trade.net == pytest.approx(-7.0)
    assert (short_trade.side, short_trade.fill_time) == ("SHORT", T0 + 1800)
    assert short_trade.entry == pytest.approx(99.75)


def test_with_the_flip_exit_off_the_news_exit_still_fires():
    (trade,) = S.simulate("ES", [run(T0 + 600)], tape(), [T0 + 1500], exit_on_flip=False).trades
    assert [(leg.reason, leg.price) for leg in trade.legs] == [("news", pytest.approx(100.75))] * 2
    assert trade.exit_time == T0 + 1200


def test_analyse_carries_the_hold_case():
    data = S.Data(runs={"ES": _HOLD_RUNS}, bars={"ES": _hold_tape()}, events=[])
    analysis = S.analyse(data)
    assert analysis.hold["ES"].trades[0].legs[0].reason == "data_end"
    assert analysis.base["ES"].trades[0].legs[0].reason == "flip"


# -- re-arming ----------------------------------------------------------------


@pytest.mark.parametrize("early_red", [False, True], ids=["no red", "red before the trade"])
def test_after_an_exit_two_with_bias_closes_do_not_re_enter_without_a_counter_close(early_red):
    bars = doji_stop_tape([(101.0, 101.5), (101.5, 102.0)], early_red=early_red)
    assert len(sim([run(T0 + 600)], bars).trades) == 1


def test_a_counter_close_then_two_with_bias_closes_re_enter():
    bars = doji_stop_tape([(101.0, 100.5), (100.5, 101.0), (101.0, 101.5)])
    first, second = sim([run(T0 + 600)], bars).trades
    assert second.fill_time == T0 + 1800
    assert second.signal_end > first.exit_time


def test_a_permission_change_clears_the_re_arm_but_a_same_side_run_does_not():
    bars = doji_stop_tape([(101.0, 101.5), (101.5, 102.0)])
    through_none = [
        run(T0 + 600),
        run(T0 + 960, as_of=T0 + 900, perm="NONE"),
        run(T0 + 1020, as_of=T0 + 900),
    ]
    assert len(sim(through_none, bars).trades) == 2
    same_side = [run(T0 + 600), run(T0 + 960, as_of=T0 + 900)]
    assert len(sim(same_side, bars).trades) == 1


# -- news ---------------------------------------------------------------------


def test_no_fill_inside_five_minutes_of_an_event():
    blocked = sim([run(T0 + 600)], tape(), [T0 + 720])
    assert blocked.trades == []
    assert blocked.skips["news"] == 1
    assert len(sim([run(T0 + 600)], tape(), [T0 + 10000]).trades) == 1


@pytest.mark.parametrize(("event", "blocked"), [(T0 + 900, True), (T0 + 300, True), (T0 + 960, False)])
def test_the_five_minute_news_window_includes_both_ends(event, blocked):
    result = sim([run(T0 + 600)], tape(), [event])
    assert (result.trades == []) is blocked, f"event at T0+{event - T0}, fill at T0+600"


def test_an_open_position_exits_five_minutes_before_an_event():
    (trade,) = sim([run(T0 + 600)], tape(), [T0 + 1500]).trades
    assert [(leg.reason, leg.price) for leg in trade.legs] == [("news", pytest.approx(100.75))] * 2
    assert trade.exit_time == T0 + 1200


# -- daily limits -------------------------------------------------------------


def test_after_three_losing_trades_in_a_session_a_fourth_signal_is_skipped():
    bars, events = cycle_tape(T0, ["news"] * 4)
    result = sim([run(T0 + 600)], bars, events)
    assert [t.net < 0 for t in result.trades] == [True] * 3
    assert sum(t.r for t in result.trades) > -3, "the loss count alone must stop the fourth"
    assert result.skips["daily_limit"] == 1


def test_a_session_net_of_minus_three_r_stops_entries_before_a_third_loss():
    bars, events = cycle_tape(T0, ["gap", "stop"])
    result = sim([run(T0 + 600)], bars, events)
    assert len(result.trades) == 2
    assert result.skips["daily_limit"] == 1


def test_the_limits_reset_for_the_next_session():
    t0 = int(datetime(2026, 10, 14, 21, 10, tzinfo=timezone.utc).timestamp())
    bars, events = cycle_tape(t0, ["stop"] * 4)
    result = sim([run(t0 + 600, as_of=t0)], bars, events)
    assert [t.session for t in result.trades] == [date(2026, 10, 14)] * 3 + [date(2026, 10, 15)]


# -- add-ons ------------------------------------------------------------------


def _legs(trade):
    return [(leg.reason, leg.price) for leg in trade.legs]


def _add_legs(trade, k):
    return [(leg.reason, leg.price) for leg in trade.adds[k].legs]


def _add_tape_a():
    bars = tape(greens=GREENS, tail=0) + flat_buckets(T0 + 600, 4, 101.0)
    bars += bucket(T0 + 1800, 101.0, 101.5) + bucket(T0 + 2100, 101.5, 102.0)
    bars += flat_buckets(T0 + 2400, 2, 102.0)
    bars += bucket(T0 + 3000, 102.0, 101.5) + bucket(T0 + 3300, 101.5, 102.0)
    bars += bucket(T0 + 3600, 102.0, 102.5) + flat_buckets(T0 + 3900, 6, 102.5)
    return with_bar(bars, T0 + 2700, 102.0, 102.0, 99.0, 99.5)


_ADD_RUNS_A = [run(T0 + 600), run(T0 + 1830, as_of=T0 + 1800)]


def test_an_add_on_another_run_moves_every_stop_to_the_new_entrys_stop():
    (first, second) = S.simulate("ES", _ADD_RUNS_A, _add_tape_a(), [], adds=True).trades
    assert (first.entries, first.micros) == (2, 4)
    assert first.adds[0].entry == pytest.approx(102.25)
    assert _legs(first) == [("stop", pytest.approx(99.0))] * 2
    assert _add_legs(first, 0) == [("stop", pytest.approx(99.0))] * 2
    assert first.exit_time == T0 + 2760
    assert first.net == pytest.approx(-59.0)
    assert first.r == pytest.approx(-59.0 / 30)
    assert second.fill_time == T0 + 3900

    (alone,) = S.simulate("ES", _ADD_RUNS_A, _add_tape_a(), [], adds=False).trades
    assert _legs(alone) == [("data_end", pytest.approx(102.5))] * 2
    assert (alone.entries, alone.micros) == (1, 2)


def test_a_one_micro_add_has_a_tp1_leg_only_and_its_looser_stop_holds():
    bars = tape(greens=GREENS, tail=0) + flat_buckets(T0 + 600, 5, 101.0, rng=4.0)
    bars += bucket(T0 + 2100, 101.0, 101.5, rng=4.0) + bucket(T0 + 2400, 101.5, 102.0, rng=4.0)
    bars += flat_buckets(T0 + 2700, 8, 102.0)
    bars = with_bar(bars, T0 + 3000, 102.0, 102.0, 98.0, 98.5)
    bars = with_bar(bars, T0 + 3300, 102.0, 102.0, 97.5, 98.0)
    runs = [run(T0 + 600), run(T0 + 2430, as_of=T0 + 2400)]
    (trade,) = S.simulate("ES", runs, bars, [], adds=True).trades
    assert len(trade.adds[0].legs) == 1
    assert trade.adds[0].legs[0].micros == 1
    assert _legs(trade) == [("stop", pytest.approx(97.5))] * 2
    assert _add_legs(trade, 0) == [("stop", pytest.approx(97.5))]
    assert trade.exit_time == T0 + 3360
    assert trade.net == pytest.approx(-64.25)
    assert trade.micros == 3


def test_a_floor_bound_add_takes_three_micros_split_two_and_one_with_its_own_breakeven():
    bars = tape(greens=GREENS, tail=0) + flat_buckets(T0 + 600, 5, 101.0, rng=0.5)
    bars += bucket(T0 + 2100, 101.0, 101.25, rng=0.5) + bucket(T0 + 2400, 101.25, 101.5, rng=0.5)
    bars += flat_buckets(T0 + 2700, 8, 101.5, rng=0.5)
    bars = with_bar(bars, T0 + 3000, 101.5, 104.5, 101.5, 101.5)
    bars = with_bar(bars, T0 + 3300, 99.0, 99.0, 98.5, 98.5)
    runs = [run(T0 + 600), run(T0 + 2430, as_of=T0 + 2400)]
    (trade,) = S.simulate("ES", runs, bars, [], adds=True).trades
    assert trade.adds[0].floor_bound is True
    assert trade.adds[0].stop_distance == pytest.approx(2.0)
    assert [(leg.reason, leg.price, leg.micros) for leg in trade.adds[0].legs] == [
        ("tp1", pytest.approx(104.25), 2),
        ("breakeven", pytest.approx(101.25), 1),
    ]
    assert _legs(trade) == [("stop", pytest.approx(98.75))] * 2
    assert trade.exit_time == T0 + 3300
    assert trade.net == pytest.approx(-7.5)
    assert trade.r == pytest.approx(-0.25)
    assert trade.micros == 5


def test_an_add_moves_an_armed_breakeven_to_the_looser_shared_stop():
    bars = tape(greens=GREENS, tail=0) + flat_buckets(T0 + 600, 1, 101.0)
    bars += bucket(T0 + 900, 101.0, 102.5) + flat_buckets(T0 + 1200, 1, 102.5)
    bars += bucket(T0 + 1500, 102.5, 103.0) + bucket(T0 + 1800, 103.0, 103.5)
    bars += flat_buckets(T0 + 2100, 8, 103.5)
    bars = with_bar(bars, T0 + 1320, 102.5, 107.0, 101.5, 102.5)
    bars = with_bar(bars, T0 + 2400, 103.5, 103.5, 101.0, 101.5)
    bars = with_bar(bars, T0 + 2700, 103.5, 103.5, 100.0, 100.5)
    runs = [run(T0 + 600), run(T0 + 1830, as_of=T0 + 1800)]
    (trade,) = S.simulate("ES", runs, bars, [], adds=True).trades
    assert _legs(trade) == [("tp1", pytest.approx(105.25)), ("stop", pytest.approx(100.125))]
    assert _add_legs(trade, 0) == [("stop", pytest.approx(100.125))]
    assert trade.exit_time == T0 + 2760
    assert trade.net == pytest.approx(-6.75)
    assert trade.r == pytest.approx(-0.225)


def test_breakeven_armed_after_an_add_stays_on_a_tighter_shared_stop():
    bars = tape(greens=GREENS, tail=0) + flat_buckets(T0 + 600, 1, 101.0)
    bars += bucket(T0 + 900, 101.0, 102.5) + flat_buckets(T0 + 1200, 1, 102.5)
    bars += bucket(T0 + 1500, 102.5, 103.75) + flat_buckets(T0 + 1800, 1, 103.75)
    bars += bucket(T0 + 2100, 103.75, 104.0) + bucket(T0 + 2400, 104.0, 104.25)
    bars += flat_buckets(T0 + 2700, 8, 104.25)
    bars = with_bar(bars, T0 + 3000, 104.25, 104.25, 101.4, 101.6)
    runs = [run(T0 + 600), run(T0 + 2430, as_of=T0 + 2400)]
    (trade,) = S.simulate("ES", runs, bars, [], adds=True).trades
    assert _legs(trade) == [("tp1", pytest.approx(105.25)), ("stop", pytest.approx(101.25))]
    assert _add_legs(trade, 0) == [("stop", pytest.approx(101.25))] * 2
    assert trade.exit_time == T0 + 3060
    assert trade.net == pytest.approx(-16.5)
    assert trade.r == pytest.approx(-0.55)


def test_at_most_two_adds_per_position():
    bars = tape(greens=GREENS, tail=0) + flat_buckets(T0 + 600, 1, 101.0)
    bars += bucket(T0 + 900, 101.0, 101.5) + bucket(T0 + 1200, 101.5, 102.0)
    bars += flat_buckets(T0 + 1500, 1, 102.0)
    bars += bucket(T0 + 1800, 102.0, 102.5) + bucket(T0 + 2100, 102.5, 103.0)
    bars += flat_buckets(T0 + 2400, 1, 103.0)
    bars += bucket(T0 + 2700, 103.0, 103.5) + bucket(T0 + 3000, 103.5, 104.0)
    bars += flat_buckets(T0 + 3300, 6, 104.0)
    runs = [
        run(T0 + 600),
        run(T0 + 930, as_of=T0 + 900),
        run(T0 + 1830, as_of=T0 + 1800),
        run(T0 + 2730, as_of=T0 + 2700),
    ]
    result = S.simulate("ES", runs, bars, [], adds=True)
    (trade,) = result.trades
    assert trade.entries == 3
    assert result.skips["add_cap"] == 1


def test_a_second_signal_from_the_same_run_is_not_an_add():
    greens = ((100.0, 100.5), (100.5, 101.0), (101.0, 101.5), (101.5, 102.0))
    result = S.simulate("ES", [run(T0 + 600)], tape(greens=greens), [], adds=True)
    (trade,) = result.trades
    assert trade.entries == 1
    assert result.skips["same_run"] == 2
    assert "position_open" not in result.skips


def test_analyse_carries_the_add_on_case():
    data = S.Data(runs={"ES": _ADD_RUNS_A}, bars={"ES": _add_tape_a()}, events=[])
    analysis = S.analyse(data)
    assert analysis.adds["ES"].trades[0].entries == 2
    assert analysis.base["ES"].trades[0].entries == 1


def _add_tape_b():
    bars = tape(greens=GREENS, tail=0) + flat_buckets(T0 + 600, 5, 101.0, rng=4.0)
    bars += bucket(T0 + 2100, 101.0, 101.5, rng=4.0) + bucket(T0 + 2400, 101.5, 102.0, rng=4.0)
    bars += flat_buckets(T0 + 2700, 8, 102.0)
    bars = with_bar(bars, T0 + 3000, 102.0, 102.0, 98.0, 98.5)
    return with_bar(bars, T0 + 3300, 102.0, 102.0, 97.5, 98.0)


_ADD_RUNS_B = [run(T0 + 600), run(T0 + 2430, as_of=T0 + 2400)]


def _add_tape_d():
    bars = tape(greens=GREENS, tail=0) + flat_buckets(T0 + 600, 1, 101.0)
    bars += bucket(T0 + 900, 101.0, 102.5) + flat_buckets(T0 + 1200, 1, 102.5)
    bars += bucket(T0 + 1500, 102.5, 103.0) + bucket(T0 + 1800, 103.0, 103.5)
    bars += flat_buckets(T0 + 2100, 8, 103.5)
    bars = with_bar(bars, T0 + 1320, 102.5, 107.0, 101.5, 102.5)
    bars = with_bar(bars, T0 + 2400, 103.5, 103.5, 101.0, 101.5)
    return with_bar(bars, T0 + 2700, 103.5, 103.5, 100.0, 100.5)


_ADD_RUNS_D = [run(T0 + 600), run(T0 + 1830, as_of=T0 + 1800)]


def _add_tape_e():
    bars = tape(greens=GREENS, tail=0) + flat_buckets(T0 + 600, 1, 101.0)
    bars += bucket(T0 + 900, 101.0, 102.5) + flat_buckets(T0 + 1200, 1, 102.5)
    bars += bucket(T0 + 1500, 102.5, 103.75) + flat_buckets(T0 + 1800, 1, 103.75)
    bars += bucket(T0 + 2100, 103.75, 104.0) + bucket(T0 + 2400, 104.0, 104.25)
    bars += flat_buckets(T0 + 2700, 8, 104.25)
    return with_bar(bars, T0 + 3000, 104.25, 104.25, 101.4, 101.6)


def _tight(runs, bars):
    return S.simulate("ES", runs, bars, [], adds=True, never_loosen=True).trades[0]


def test_with_stops_that_never_loosen_an_add_keeps_an_armed_breakeven():
    trade = _tight(_ADD_RUNS_D, _add_tape_d())
    assert _legs(trade) == [("tp1", pytest.approx(105.25)), ("breakeven", pytest.approx(101.0))]
    assert _add_legs(trade, 0) == [("stop", pytest.approx(100.125))]
    assert trade.exit_time == T0 + 2760
    assert trade.net == pytest.approx(-2.375)
    assert trade.r == pytest.approx(-2.375 / 30)


def test_with_stops_that_never_loosen_a_looser_add_stop_leaves_the_first_entrys_stop():
    trade = _tight(_ADD_RUNS_B, _add_tape_b())
    assert _legs(trade) == [("stop", pytest.approx(98.0))] * 2
    assert _add_legs(trade, 0) == [("stop", pytest.approx(97.5))]
    assert trade.exit_time == T0 + 3360
    assert trade.net == pytest.approx(-59.25)
    assert trade.r == pytest.approx(-1.975)
    assert trade.micros == 3


def test_with_stops_that_never_loosen_a_tighter_shared_stop_still_applies():
    a = _tight(_ADD_RUNS_A, _add_tape_a())
    assert _legs(a) == [("stop", pytest.approx(99.0))] * 2
    assert a.net == pytest.approx(-59.0)

    e = _tight([run(T0 + 600), run(T0 + 2430, as_of=T0 + 2400)], _add_tape_e())
    assert _legs(e) == [("tp1", pytest.approx(105.25)), ("stop", pytest.approx(101.25))]
    assert _add_legs(e, 0) == [("stop", pytest.approx(101.25))] * 2
    assert e.net == pytest.approx(-16.5)


def test_analyse_carries_the_never_loosen_add_on_case():
    data = S.Data(runs={"ES": _ADD_RUNS_D}, bars={"ES": _add_tape_d()}, events=[])
    analysis = S.analyse(data)
    assert analysis.adds_tight["ES"].trades[0].legs[1].reason == "breakeven"
    assert analysis.adds["ES"].trades[0].legs[1].reason == "stop"


# -- the $400 account day limit -----------------------------------------------

T1 = int(datetime(2026, 10, 14, 21, 0, tzinfo=timezone.utc).timestamp())
DAY = date(2026, 10, 14)


def _held(product, entry, fill, closes, net, session=DAY):
    """A long of two contracts whose legs closed as ``closes``: (price, reason, time) twice."""
    legs = tuple(S.Leg(price, reason, time=when) for price, reason, when in closes)
    return S.Trade(
        product=product, side="LONG", signal_end=fill, fill_time=fill, entry=entry,
        stop_distance=10.0, atr=5.0, floor_bound=False, legs=legs,
        exit_time=max(leg.time for leg in legs), net=net, r=net / 100, session=session,
        data_end=False,
    )


def _bars_from(product_bars):
    return [_bar(epoch, o, h, lo, c) for epoch, o, h, lo, c in product_bars]


def test_a_blackout_flattens_open_legs_at_the_bars_adverse_extreme():
    bars = with_bar(tape(), T0 + 1200, 101.0, 101.5, 100.0, 100.5)
    result = S.simulate(
        "ES", [run(T0 + 600)], bars, [], daily_limit=False, blackouts={DAY: T0 + 1200}
    )
    (trade,) = result.trades
    assert _legs(trade) == [("account_limit", pytest.approx(99.75))] * 2
    assert trade.exit_time == T0 + 1260
    assert trade.net == pytest.approx(-17.0)


def test_no_entry_after_the_touch_in_the_same_session():
    bars = with_bar(tape(), T0 + 1200, 101.0, 101.5, 100.0, 100.5)
    result = S.simulate(
        "ES", [run(T0 + 600)], bars, [], daily_limit=False, blackouts={DAY: T0 + 300}
    )
    assert result.trades == []
    assert result.skips["account_limit"] == 1


def test_an_entry_on_the_touch_minute_is_flattened_in_its_fill_bar():
    bars = with_bar(tape(), T0 + 1200, 101.0, 101.5, 100.0, 100.5)
    result = S.simulate(
        "ES", [run(T0 + 600)], bars, [], daily_limit=False, blackouts={DAY: T0 + 600}
    )
    (trade,) = result.trades
    assert _legs(trade) == [("account_limit", pytest.approx(100.75))] * 2
    assert trade.exit_time == T0 + 660


def test_daily_limit_off_drops_three_losses_and_minus_three_r():
    bars, events = cycle_tape(T0, ["news"] * 4)
    result = S.simulate("ES", [run(T0 + 600)], bars, events, daily_limit=False)
    assert len(result.trades) == 4
    assert "daily_limit" not in result.skips


def _gc_five_minutes():
    return _bars_from(
        [
            (T0, 2000, 2000, 2000, 2000),
            (T0 + 60, 2000, 2000, 1990, 1995),
            (T0 + 120, 1995, 1995, 1987.5, 1990),
            (T0 + 180, 1990, 2000, 1990, 2000),
            (T0 + 240, 2000, 2000, 2000, 2000),
        ]
    )


def _es_five_minutes():
    lows = (6000, 5985, 5984, 6000, 6000)
    return _bars_from([(T0 + 60 * k, 6000, 6000, low, 6000) for k, low in enumerate(lows)])


def test_the_account_touch_sums_products_in_the_same_minute():
    news = [(2000.0, "news", T0 + 240)] * 2
    gc = S.Simulation([_held("GC", 2000.0, T0, news, -2.0)], Counter())
    es_news = [(6000.0, "news", T0 + 240)] * 2
    es = S.Simulation([_held("ES", 6000.0, T0, es_news, -2.0)], Counter())
    bars = {"GC": _gc_five_minutes(), "ES": _es_five_minutes()}
    assert S.account_touches({"GC": gc, "ES": es}, bars) == {DAY: T0 + 120}
    assert S.account_touches({"GC": gc}, bars) == {}, "GC alone reaches -252 only"
    assert S.account_touches({"ES": es}, bars) == {}, "ES alone reaches -162 only"


def test_a_carried_position_counts_only_its_loss_since_the_session_start():
    start = T1 + 3600
    flat = [(start - 600 + 60 * k, 2000, 2000, 2000, 2000) for k in range(9)]
    bars = _bars_from(
        [
            *flat,
            (start - 60, 2000, 2000, 1985, 1985),
            (start, 1985, 1985, 1978, 1980),
            (start + 60, 1980, 1980, 1965, 1970),
            (start + 120, 1970, 1970, 1970, 1970),
        ]
    )
    closes = [(1970.0, "news", start + 120)] * 2
    gc = S.Simulation([_held("GC", 2000.0, start - 600, closes, -602.0)], Counter())
    assert S.account_touches({"GC": gc}, {"GC": bars}) == {date(2026, 10, 15): start + 60}


def test_a_target_filled_in_the_touch_bar_counts_at_the_extreme():
    bars = _bars_from(
        [
            (T1, 2000, 2000, 2000, 2000),
            (T1 + 60, 2000, 2010, 1980, 2005),
            (T1 + 120, 2005, 2005, 2005, 2005),
        ]
    )
    closes = [(2010.0, "tp1", T1 + 120), (2005.0, "news", T1 + 120)]
    gc = S.Simulation([_held("GC", 2000.0, T1, closes, 148.0)], Counter())
    assert S.account_touches({"GC": gc}, {"GC": bars}) == {DAY: T1 + 60}


def _account_tapes():
    greens = ((100.0, 101.0), (101.0, 102.0))
    gc = with_bar(tape(rng=10.0, greens=greens, tail=30, start=T1), T1 + 1200, 102.0, 102.0, 85.0, 86.0)
    es = tape(rng=10.0, greens=greens, tail=0, start=T1) + flat_buckets(T1 + 600, 3, 102.0, rng=10.0)
    es += bucket(T1 + 1500, 102.0, 101.0, rng=10.0) + bucket(T1 + 1800, 101.0, 102.0, rng=10.0)
    es += bucket(T1 + 2100, 102.0, 103.0, rng=10.0) + flat_buckets(T1 + 2400, 4, 103.0, rng=10.0)
    es += bucket(T1 + 3600, 103.0, 104.0, rng=10.0) + bucket(T1 + 3900, 104.0, 105.0, rng=10.0)
    es += flat_buckets(T1 + 4200, 6, 105.0, rng=10.0)
    es = with_bar(es, T1 + 1200, 102.0, 102.0, 92.0, 93.0)
    runs = {
        "GC": [run(T1 + 600, as_of=T1)],
        "ES": [run(T1 + 600, as_of=T1), run(T1 + 3630, as_of=T1 + 3600)],
    }
    return runs, {"GC": gc, "ES": es}


def test_simulate_account_flattens_every_product_and_resumes_next_session():
    runs, bars = _account_tapes()
    sims, touches = S.simulate_account(runs, bars, [])
    assert touches == {DAY: T1 + 1200}
    assert _legs(sims["GC"].trades[0]) == [("stop", pytest.approx(87.0))] * 2
    es_first, es_second = sims["ES"].trades
    assert _legs(es_first) == [("account_limit", pytest.approx(91.75))] * 2
    assert es_first.exit_time == T1 + 1260
    assert es_first.net == pytest.approx(-107.0)
    assert sims["ES"].skips["account_limit"] == 1
    assert es_second.fill_time == T1 + 4200
    assert es_second.session == date(2026, 10, 15)
    assert S.account_touches(sims, bars) == touches

    analysis = S.analyse(S.Data(runs=runs, bars=bars, events=[]))
    assert analysis.touches == touches
    assert analysis.day_limit["ES"].trades[0].legs[0].reason == "account_limit"


def test_the_account_limit_can_keep_the_per_product_limit_on():
    bars, events = cycle_tape(T0, ["news"] * 4)
    runs = {"ES": [run(T0 + 600)]}
    sims, touches = S.simulate_account(runs, {"ES": bars}, events, daily_limit=True)
    assert len(sims["ES"].trades) == 3
    assert sims["ES"].skips["daily_limit"] == 1
    assert touches == {}
    sims_off, _ = S.simulate_account(runs, {"ES": bars}, events)
    assert len(sims_off["ES"].trades) == 4


def test_the_account_limit_on_top_still_flattens_and_resumes_next_session():
    runs, bars = _account_tapes()
    sims, touches = S.simulate_account(runs, bars, [], daily_limit=True)
    assert touches == {DAY: T1 + 1200}
    assert _legs(sims["GC"].trades[0]) == [("stop", pytest.approx(87.0))] * 2
    es_first, es_second = sims["ES"].trades
    assert _legs(es_first) == [("account_limit", pytest.approx(91.75))] * 2
    assert es_first.net == pytest.approx(-107.0)
    assert sims["ES"].skips["account_limit"] == 1
    assert es_second.fill_time == T1 + 4200


def test_analyse_carries_the_day_limit_on_top_case():
    bars, events = cycle_tape(T0, ["news"] * 4)
    analysis = S.analyse(S.Data(runs={"ES": [run(T0 + 600)]}, bars={"ES": bars}, events=events))
    assert len(analysis.daylimit_on_top["ES"].trades) == 3
    assert len(analysis.day_limit["ES"].trades) == 4
    assert analysis.touches_on_top == {}


# -- Part A -------------------------------------------------------------------


def _forward_tape():
    bars = flat_buckets(T0 - 16 * B, 16 + 120, 100.0)
    bars = with_bar(bars, T0 + 1200, 90.0, 100.5, 89.5, 100.0)
    bars = with_bar(bars, T0 + 1860, 100.0, 102.5, 99.5, 102.0)
    bars = with_bar(bars, T0 + 4740, 100.0, 101.0, 79.0, 80.0)
    bars = with_bar(bars, T0 + 4800, 100.0, 101.0, 96.0, 97.0)
    bars = with_bar(bars, T0 + 4860, 100.0, 120.0, 99.0, 120.0)
    bars = with_bar(bars, T0 + 5400, 100.0, 105.0, 99.0, 104.0)
    return with_bar(bars, T0 + 6000, 100.0, 101.0, 94.0, 95.0)


def test_part_a_signs_the_move_by_the_permission_and_measures_it_over_60_minutes():
    runs = [
        run(T0 + 1230, perm="SHORT"),
        run(T0 + 1830, perm="LONG"),
        run(T0 + 2430, perm="NONE"),
        run(T0 + 3030, perm=None, status="failed"),
    ]
    out = S.forward_outcomes("NQ", runs, _forward_tape())
    assert [(o.side, o.points) for o in out] == [
        ("SHORT", pytest.approx(3.0)),
        ("LONG", pytest.approx(4.0)),
        ("NONE", pytest.approx(5.0)),
    ]
    assert out[0].atr_units == pytest.approx(1.5), "3.0 points over an ATR of 2.0"


def test_part_a_skips_a_run_whose_hour_is_not_on_the_tape():
    bars = flat_buckets(T0 - 16 * B, 16 + 6, 100.0)
    assert S.forward_outcomes("NQ", [run(T0 + 1230, perm="LONG")], bars) == []


# -- statistics and clock -----------------------------------------------------


def test_session_clustered_t_uses_the_cluster_sums():
    t = S.clustered_t([1.0, 1.0, 3.0, 3.0], ["a", "a", "b", "b"])
    assert t == pytest.approx(2.0), "mean 2, cluster-robust se 1"
    assert S.clustered_t([1.0, 1.0], ["a", "a"]) is None, "one cluster has no se"


def test_the_session_date_rolls_at_1800_new_york():
    assert S.session_date(T0 + 8 * 3600 - 1) == date(2026, 10, 14)
    assert S.session_date(T0 + 8 * 3600) == date(2026, 10, 15)


@pytest.mark.parametrize(
    ("hour", "minute", "bucket", "slot"),
    [
        (13, 29, "overnight", "09:00"),
        (13, 30, "cash open", "09:30"),
        (14, 29, "cash open", "10:00"),
        (14, 30, "midday", "10:30"),
        (18, 59, "midday", "14:30"),
        (19, 0, "close", "15:00"),
        (19, 59, "close", "15:30"),
        (20, 0, "overnight", "16:00"),
    ],
)
def test_general_buckets_and_slots_follow_the_new_york_clock(hour, minute, bucket, slot):
    at = int(datetime(2026, 10, 14, hour, minute, tzinfo=timezone.utc).timestamp())
    assert S.general_bucket(at) == bucket
    assert S.slot_label(at) == slot


def _paired_obs(sessions, first, second):
    out = []
    for d in range(sessions):
        day = int(datetime(2026, 10, 7 + d, 14, 0, tzinfo=timezone.utc).timestamp())
        out += [S.Obs(day, first), S.Obs(day + 1800, second)]
    return out


def test_slot_permutation_passes_on_a_consistent_slot_effect():
    result = S.slot_test(_paired_obs(10, 1.0, -1.0), n_perm=2000, seed=1)
    assert result.stat == pytest.approx(20.0), "10 rows per slot, each 1.0 from the grand mean 0"
    assert result.p is not None
    assert result.p < 0.05, f"two slots separated in every session, got p={result.p}"


def test_slot_permutation_is_one_when_every_slot_looks_alike():
    result = S.slot_test(_paired_obs(10, 0.5, 0.5), n_perm=200, seed=1)
    assert result.stat == pytest.approx(0.0)
    assert result.p == pytest.approx(1.0)


def test_a_slot_under_five_rows_is_listed_and_not_tested():
    result = S.slot_test(_paired_obs(4, 1.0, -1.0), n_perm=100, seed=1)
    assert result.p is None
    assert result.tested == []
    assert sorted(label for label, _n in result.untested) == ["10:00", "10:30"]
    assert S.slot_test(_paired_obs(5, 1.0, -1.0), n_perm=100, seed=1).p is not None


def test_a_slot_effect_that_is_only_a_session_effect_does_not_pass():
    obs = []
    for d in range(10):
        day = int(datetime(2026, 10, 7 + d, 14, 0, tzinfo=timezone.utc).timestamp())
        value, offset = (1.0, 0) if d < 5 else (-1.0, 1800)
        obs += [S.Obs(day + offset, value), S.Obs(day + offset + 60, value)]
    result = S.slot_test(obs, n_perm=500, seed=1)
    assert result.stat > 0
    assert result.p == pytest.approx(1.0), "every session is uniform, so shuffling inside one changes nothing"


def _by_session(per_session):
    values, sessions = [], []
    for day, vals in per_session.items():
        values += vals
        sessions += [date(2026, 10, day)] * len(vals)
    return values, sessions


def test_edge_needs_t_two_and_a_positive_mean_in_both_halves():
    good = {
        7: [1.0, 1.2, 0.8],
        8: [1.2, 1.4, 1.0],
        9: [0.8, 1.0, 0.6],
        10: [1.1, 1.3, 0.9],
        14: [1.0, 1.2, 0.8],
        15: [1.2, 1.2, 1.2],
        16: [0.9, 1.1, 1.0],
    }
    assert S.edge_verdict(*_by_session(good)).edge is True
    flat_holdout = {**good, 14: [-0.1, -0.1], 15: [-0.1, -0.1], 16: [-0.1, -0.1]}
    verdict = S.edge_verdict(*_by_session(flat_holdout))
    assert verdict.holdout_mean < 0
    assert verdict.edge is False
    noisy = {7: [3.0], 8: [-2.9], 14: [0.3], 15: [0.2]}
    assert S.edge_verdict(*_by_session(noisy)).edge is False, "t under 2 is not an edge"
    middling = S.edge_verdict(*_by_session({7: [2.0], 8: [-0.5], 14: [1.5], 15: [-0.2]}))
    assert 1.0 < middling.t < 1.2, f"t was {middling.t}; both halves and the mean are positive"
    assert middling.edge is False, "a t of 1.1 is not an edge even with both halves positive"
    late = {
        7: [-0.1, -0.2],
        8: [-0.1, -0.1],
        14: [1.0, 1.2, 0.8],
        15: [1.2, 1.4, 1.0],
        16: [0.9, 1.1, 1.0],
        17: [1.1, 1.0, 1.2],
    }
    verdict = S.edge_verdict(*_by_session(late))
    assert verdict.discovery_mean < 0 < verdict.mean
    assert verdict.edge is False, "a negative discovery half is not an edge"


def test_session_13_is_discovery_and_session_14_is_holdout():
    values, sessions = _by_session(
        {13: [1.0, 1.2, 0.8], 14: [1.2, 1.4, 1.0], 15: [0.8, 1.0, 0.6], 16: [1.1, 1.3, 0.9]}
    )
    verdict = S.edge_verdict(values, sessions)
    assert verdict.discovery_mean == pytest.approx(1.0)
    assert verdict.holdout_mean == pytest.approx(9.3 / 9)
    assert verdict.edge is True

def test_replay_boundary_moves_the_halves_and_the_default_keeps_them():
    assert S.half_of(date(2026, 10, 2), S.REPLAY_DISCOVERY_LAST) == "discovery"
    assert S.half_of(date(2026, 10, 5), S.REPLAY_DISCOVERY_LAST) == "holdout"
    assert S.half_of(date(2026, 10, 13)) == "discovery"
    assert S.half_of(date(2026, 10, 14)) == "holdout"
    values, sessions = _by_session({1: [1.0, 1.2], 2: [0.8], 5: [2.0, 2.2], 6: [1.8]})
    replay = S.edge_verdict(values, sessions, discovery_last=S.REPLAY_DISCOVERY_LAST)
    assert replay.discovery_mean == pytest.approx(1.0)
    assert replay.holdout_mean == pytest.approx(2.0)
    assert S.edge_verdict(values, sessions).holdout_mean is None, "the default boundary is 10-13"


# -- the replay file ----------------------------------------------------------


def _utc(*parts):
    return datetime(*parts, tzinfo=timezone.utc).timestamp()


def test_read_runs_parses_epochs_sorts_per_product_and_drops_runs_before_bars_from(tmp_path):
    rows = [
        {"instrument": "ES", "generated_at": "2026-10-18T22:32:00+00:00",
         "as_of": "2026-10-18T22:30:00+00:00", "status": "answered", "permission": "SHORT",
         "facts": {"ignored": True}},
        {"instrument": "ES", "generated_at": "2026-10-05T00:32:00+02:00",
         "as_of": "2026-10-05T00:30:00+02:00", "status": "answered", "permission": "LONG"},
        {"instrument": "GC", "generated_at": "2026-09-20T22:00:00+00:00",
         "as_of": "2026-09-20T21:58:00+00:00", "status": "answered", "permission": ""},
        {"instrument": "GC", "generated_at": "2026-09-20T21:59:00+00:00",
         "as_of": "2026-09-20T21:57:00+00:00", "status": "answered", "permission": "LONG"},
        {"instrument": "NQ", "generated_at": "2026-10-01T10:00:00+00:00",
         "as_of": "2026-10-01T09:58:00+00:00", "status": "answered"},
    ]
    path = tmp_path / "replay.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")

    runs, dropped = S.read_runs(str(path))

    assert dropped == 1, "only the GC run a minute before BARS_FROM is dropped"
    assert [(r.generated_at, r.as_of, r.permission) for r in runs["ES"]] == [
        (_utc(2026, 10, 4, 22, 32), _utc(2026, 10, 4, 22, 30), "LONG"),
        (_utc(2026, 10, 18, 22, 32), _utc(2026, 10, 18, 22, 30), "SHORT"),
    ]
    assert [(r.generated_at, r.permission, r.status) for r in runs["GC"]] == [
        (_utc(2026, 9, 20, 22, 0), None, "answered"),
    ], "an empty permission becomes None"
    assert runs["NQ"][0].permission is None, "a missing permission becomes None"


def test_render_names_its_input_and_accepts_the_replay_boundary():
    data = S.Data(
        runs={"ES": [run(T0 + 600)]},
        bars={"ES": with_bar(tape(), T0 + 600, 101.0, 106.0, 98.0, 101.0)},
        events=[],
    )
    text = S.render(
        S.analyse(data), n_perm=20, discovery_last=S.REPLAY_DISCOVERY_LAST, source="the file replay.jsonl"
    )
    assert "the file replay.jsonl" in text


# -- trade statistics ---------------------------------------------------------


def _trade(exit_time, net, r, reasons=("stop", "stop"), floor_bound=False):
    legs = tuple(S.Leg(100.0, reason) for reason in reasons)
    return S.Trade(
        product="ES", side="LONG", signal_end=0, fill_time=0, entry=100.0, stop_distance=1.0,
        atr=1.0, floor_bound=floor_bound, legs=legs, exit_time=exit_time, net=net, r=r,
        session=date(2026, 10, 14), data_end=False,
    )


def test_trade_stats_count_wins_losses_drawdown_and_the_breakeven_win_rate():
    trades = [
        _trade(300, -10.0, -1.0),
        _trade(100, 20.0, 2.0, ("tp1", "breakeven"), floor_bound=True),
        _trade(400, 0.0, 0.0),
        _trade(200, -10.0, -1.0),
    ]
    stats = S.trade_stats(trades)
    assert stats.n == 4
    assert stats.win_rate == pytest.approx(0.25), "a trade that nets zero is not a win"
    assert (stats.total_r, stats.total_usd) == (pytest.approx(0.0), pytest.approx(0.0))
    assert stats.profit_factor == pytest.approx(1.0)
    assert stats.max_drawdown_r == pytest.approx(2.0), "peak 2.0 at the first exit, 0.0 after the third"
    assert stats.breakeven_win_rate == pytest.approx(0.25), "mean loss 2/3 over mean win 2 plus 2/3"
    assert stats.tp1_rate == pytest.approx(0.25)
    assert stats.tp2_rate == pytest.approx(0.0)
    assert stats.floor_binds == 1
    assert stats.reasons == {"stop": 6, "tp1": 1, "breakeven": 1}
    assert S.trade_stats([]) is None


# -- the whole pipeline -------------------------------------------------------


def test_analyse_runs_both_parts_and_render_returns_text():
    data = S.Data(
        runs={"ES": [run(T0 + 600)]},
        bars={"ES": with_bar(tape(), T0 + 600, 101.0, 106.0, 98.0, 101.0)},
        events=[],
    )
    analysis = S.analyse(data)
    assert len(analysis.base["ES"].trades) == 1
    assert len(analysis.variant["ES"].trades) == 1
    assert "ES" in analysis.outcomes
    assert isinstance(S.render(analysis, n_perm=20), str)


# -- cases C1 to C5 -----------------------------------------------------------

C2 = {"adds": True, "never_loosen": True, "adds_after_tp1": True}


def test_adds_after_tp1_refuses_every_add_before_the_first_tp1():
    result = S.simulate("ES", _ADD_RUNS_A, _add_tape_a(), [], **C2)
    (trade,) = result.trades
    assert trade.adds == (), "no add may be taken while the first entry's TP1 is unfilled"
    assert result.skips["before_tp1"] == 2


def test_adds_after_tp1_takes_an_add_once_tp1_has_filled():
    (trade,) = S.simulate("ES", _ADD_RUNS_D, _add_tape_d(), [], **C2).trades
    assert trade.legs[0].reason == "tp1"
    (add,) = trade.adds
    assert add.fill_time == T0 + 2100
    assert add.legs[0].price == pytest.approx(100.125)
    assert trade.net == pytest.approx(-2.375)


def _tape_d_tp1_at(epoch):
    bars = with_bar(_add_tape_d(), T0 + 1320, 102.5, 102.5, 101.5, 102.5)
    b = next(x for x in bars if x.epoch == epoch)
    return with_bar(bars, epoch, b.open, 105.5, b.low, b.close)


def test_tp1_in_the_add_fill_bar_refuses_the_add():
    (trade,) = S.simulate("ES", _ADD_RUNS_D, _tape_d_tp1_at(T0 + 2040), [], **C2).trades
    assert [a.fill_time for a in trade.adds] == [T0 + 2100], "TP1 one bar earlier allows the add"
    result = S.simulate("ES", _ADD_RUNS_D, _tape_d_tp1_at(T0 + 2100), [], **C2)
    (trade,) = result.trades
    assert trade.adds == (), "TP1 inside the add's own fill bar refuses the add"
    assert result.skips["before_tp1"] == 1


C3 = {"structure_stop": True}
C4 = {**C2, **C3}


def _signal_tape(rng):
    bars = flat_buckets(T0 - 16 * B, 16, 100.0)
    bars += bucket(T0, 100.0, 100.5, rng=rng) + bucket(T0 + B, 100.5, 101.0, rng=rng)
    return bars + flat_buckets(T0 + 2 * B, 10, 101.0)


def _stopped():
    return with_bar(tape(), T0 + 900, 101.0, 101.0, 98.9, 100.0)


def test_structure_stop_sits_one_tick_beyond_the_signal_candles():
    (trade,) = S.simulate("ES", [run(T0 + 600)], _stopped(), [], **C3).trades
    assert trade.stop_distance == pytest.approx(2.25)
    legs = [(leg.reason, leg.price, leg.micros) for leg in trade.legs]
    assert legs == [("stop", 98.75, 5)] * 2
    assert trade.exit_time == T0 + 960
    assert trade.net == pytest.approx(-135.0)
    assert trade.r == pytest.approx(-1.2)
    (base,) = S.simulate("ES", [run(T0 + 600)], _stopped(), []).trades
    assert [leg.reason for leg in base.legs] == ["data_end", "data_end"], "the base stop is wider"


def test_structure_stop_mirrors_for_a_short():
    runs = [run(T0 + 600, perm="SHORT")]
    (trade,) = S.simulate("ES", runs, mirror(_stopped()), [], **C3).trades
    assert trade.entry == pytest.approx(98.75)
    assert [(leg.reason, leg.price) for leg in trade.legs] == [("stop", 101.25)] * 2
    assert trade.net == pytest.approx(-135.0)


def test_structure_stop_never_goes_under_eight_ticks():
    (trade,) = S.simulate("ES", [run(T0 + 600)], _signal_tape(0.5), [], **C3).trades
    assert trade.stop_distance == pytest.approx(2.0)
    assert trade.micros == 12


def test_structure_stop_never_goes_past_the_base_stop():
    (trade,) = S.simulate("ES", [run(T0 + 600)], _signal_tape(6.0), [], **C3).trades
    (base,) = S.simulate("ES", [run(T0 + 600)], _signal_tape(6.0), []).trades
    assert trade.stop_distance == pytest.approx(base.stop_distance)
    assert trade.stop_distance == pytest.approx(3.857142857)
    assert trade.micros == 6


def test_structure_stop_takes_the_two_micro_minimum_over_the_risk_target():
    (trade,) = S.simulate("ES", [run(T0 + 600)], tape(rng=30.0), [], **C3).trades
    assert trade.stop_distance == pytest.approx(16.25)
    assert trade.micros == 2
    assert trade.r == pytest.approx(-4.5 / 162.5)


def test_c4_sizes_the_add_on_the_structure_stop():
    (trade,) = S.simulate("ES", _ADD_RUNS_D, _add_tape_d(), [], **C4).trades
    first = trade.legs[0]
    assert (first.reason, first.price, first.micros) == ("tp1", 105.25, 5)
    (add,) = trade.adds
    assert add.stop_distance == pytest.approx(2.25)
    assert [(leg.reason, leg.price, leg.micros) for leg in add.legs] == [("stop", 101.25, 5)] * 2
    assert trade.micros == 20
    assert trade.exit_time == T0 + 2460
    assert trade.net == pytest.approx(-45.0)
    assert trade.r == pytest.approx(-0.4)


C5 = {"no_bias": True, "exit_on_flip": False}


@pytest.mark.parametrize(
    ("perm", "status"), [("SHORT", "answered"), ("NONE", "answered"), (None, "failed")]
)
def test_no_bias_control_trades_the_candle_colour_whatever_the_run_says(perm, status):
    runs = [run(T0 + 600, perm=perm, status=status)]
    (trade,) = S.simulate("ES", runs, tape(), [], **C5).trades
    assert trade.side == "LONG"
    assert trade.entry == pytest.approx(101.25)
    assert trade.net == pytest.approx(-4.5)
    assert S.simulate("ES", runs, tape(), []).trades == [], "the bias case takes no such trade"


def test_no_bias_control_has_no_flip_exit():
    result = S.simulate("ES", _HOLD_RUNS, _hold_tape(), [], **C5)
    (trade,) = result.trades
    assert [(leg.reason, leg.price) for leg in trade.legs] == [("data_end", 100.0)] * 2
    assert trade.exit_time == T0 + 4200
    assert trade.net == pytest.approx(-14.5)
    assert result.skips["position_open"] == 1


def test_no_bias_control_rearms_by_the_trade_side():
    opposite = doji_stop_tape([(101.0, 100.5), (100.5, 100.0)])
    trades = S.simulate("ES", [run(T0 + 600)], opposite, [], **C5).trades
    assert [t.side for t in trades] == ["LONG", "SHORT"]
    assert trades[1].fill_time == T0 + 1500
    assert trades[1].entry == pytest.approx(99.75)
    same = doji_stop_tape([(101.0, 101.5), (101.5, 102.0)])
    assert len(S.simulate("ES", [run(T0 + 600)], same, [], **C5).trades) == 1, "no counter close"
    counter = doji_stop_tape([(101.0, 100.5), (100.5, 101.0), (101.0, 101.5)])
    back = S.simulate("ES", [run(T0 + 600)], counter, [], **C5).trades
    assert [t.side for t in back] == ["LONG", "LONG"]
    assert back[1].fill_time == T0 + 1800


def test_analyse_carries_the_five_cases_on_gc_and_nq_only():
    data = S.Data(
        runs={"GC": [run(T0 + 600)], "ES": [run(T0 + 600)]},
        bars={"GC": tape(), "ES": tape()},
        events=[],
    )
    analysis = S.analyse(data)
    assert list(analysis.cases) == ["C1", "C2", "C3", "C4", "C5"]
    assert all(list(sims) == ["GC"] for sims in analysis.cases.values()), "ES is not a case product"
    assert analysis.cases["C1"]["GC"].trades == analysis.base["GC"].trades
    assert all(analysis.forward[name] == {} for name in analysis.cases)
    assert analysis.forward_sessions == []


T2 = T0 + 9 * 3600


def _forward_data(with_forward=True):
    bars = tape(tail=0) + flat_buckets(T0 + 600, 106, 101.0)
    bars += bucket(T2, 101.0, 101.5) + bucket(T2 + 300, 101.5, 102.0)
    bars += flat_buckets(T2 + 600, 6, 102.0)
    extra = {"forward_runs": {"GC": [run(T2 + 30, as_of=T2)]}} if with_forward else {}
    return S.Data(
        runs={"GC": [run(T0 + 600)], "ES": [run(T0 + 600)]},
        bars={"GC": bars, "ES": bars},
        events=[],
        **extra,
    )


def test_forward_runs_are_simulated_apart_from_the_in_sample_runs():
    analysis = S.analyse(_forward_data())
    for name in ("C1", "C5"):
        in_sample = analysis.cases[name]["GC"].trades
        assert [t.fill_time for t in in_sample] == [T0 + 600], f"{name} in-sample"
        (fwd,) = analysis.forward[name]["GC"].trades
        assert fwd.fill_time == T2 + 600, f"{name} forward fill"
        assert fwd.entry == pytest.approx(102.1)
    assert analysis.forward_sessions == [date(2026, 10, 15)]
    assert [t.fill_time for t in analysis.base["GC"].trades] == [T0 + 600]


def test_forward_runs_on_an_in_sample_session_are_refused():
    data = S.Data(
        runs={"GC": [run(T0 + 600)]},
        bars={"GC": tape()},
        events=[],
        forward_runs={"GC": [run(T0 + 900)]},
    )
    with pytest.raises(ValueError, match="2026-10-14"):
        S.analyse(data)


def test_portfolio_stats_follow_the_dashboard():
    trades = [
        _trade(300, -100.0, -1.0),
        _trade(100, 200.0, 2.0),
        _trade(200, -50.0, -0.5),
        _trade(400, 0.0, 0.0),
    ]
    stats = S.portfolio_stats(trades)
    assert stats.trades == 4
    assert stats.return_pct == pytest.approx(0.005)
    assert stats.max_dd_usd == pytest.approx(150.0), "peak 10200 after the first exit, 10050 low"
    assert stats.max_dd_pct == pytest.approx(150.0 / 10200.0)
    assert stats.total_r == pytest.approx(0.5)
    assert stats.win_rate == pytest.approx(0.25), "a trade that nets zero is not a win"
    assert stats.profit_factor == pytest.approx(200.0 / 150.0)
    assert S.portfolio_stats([]) is None


def _halves(discovery_r, holdout_r):
    early = dataclasses.replace(_trade(100, discovery_r, discovery_r), session=date(2026, 9, 22))
    return {"GC": S.Simulation([early, _trade(200, holdout_r, holdout_r)], Counter())}


def test_beats_needs_more_total_r_pooled_and_in_each_half():
    last = S.REPLAY_DISCOVERY_LAST
    assert S.beats(_halves(2.0, 1.0), _halves(1.0, 0.5), last) is True
    assert S.beats(_halves(3.0, -1.0), _halves(0.5, 0.0), last) is False, "holdout is lower"
    assert S.beats(_halves(2.0, 1.0), _halves(2.0, 1.0), last) is False, "strictly more"


def _rs(*values):
    trades = [_trade(100 + i, r, r) for i, r in enumerate(values)]
    return {"GC": S.Simulation(trades, Counter())}


def test_confirms_reads_only_from_eleven_forward_sessions():
    ten = [date(2026, 10, 20 + i) for i in range(10)]
    eleven = [date(2026, 10, 20 + i) for i in range(11)]
    assert S.confirms(_rs(0.5, 0.5), _rs(0.5), ten) is None, "10 sessions are not read"
    assert S.confirms(_rs(0.5, 0.5), _rs(0.5), eleven) is True
    assert S.confirms(_rs(0.5, 0.5), _rs(2.0), eleven) is False, "less total R than b"
    assert S.confirms(_rs(-0.5), _rs(-1.0), eleven) is False, "a's mean R is not above zero"


def test_render_appends_part_c_with_the_forward_block():
    kw = {"n_perm": 20, "discovery_last": S.REPLAY_DISCOVERY_LAST}
    text = S.render(S.analyse(_forward_data()), **kw)
    plain = S.render(S.analyse(_forward_data(with_forward=False)), **kw)
    marker = "## Part C"
    assert marker in text
    assert text.split(marker)[0] == plain.split(marker)[0], "forward runs must not move Parts A, B"
    assert "2026-10-15" in text.split(marker)[1]
