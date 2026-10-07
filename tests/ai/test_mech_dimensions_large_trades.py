"""The mechanical ``large_trades`` classifier reads the windowed study.

Every context here carries a study built by the production ``build_study`` from
real ``LargeTradeAlert`` rows, so a renamed study field breaks these tests. The
vote is the finding's ``bias``, and ``DEFER_STATE["large_trades"]`` is ``QUIET``,
which is also a measured state: a DEFER assertion carries ``degraded`` and its
``failure_class``.
"""

from __future__ import annotations

import copy
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.ai.mech_dimensions import classify_large_trades
from booksmart.ai.mech_directive import _flevel, _fstate
from booksmart.ai.specialists.contract import DEFER_STATE, STATE_ENUMS
from booksmart.ai.specialists.fusion import _bias_sign
from booksmart.core.types import Side
from booksmart.indicators.large_trades.study import build_study
from booksmart.indicators.large_trades.types import LargeTradeAlert

NOW = datetime(2026, 8, 4, 16, 0, 0, tzinfo=timezone.utc)
SESSION_START = datetime(2026, 8, 3, 22, 0, 0, tzinfo=timezone.utc)
FLOOR = 20


def _print(minutes_ago, side="BUY", volume=40, price=3400.0):
    return LargeTradeAlert(
        instrument="GCZ6",
        alert_timestamp=NOW - timedelta(minutes=minutes_ago),
        threshold_contracts=FLOOR,
        trade_volume=volume,
        side=Side(side),
        price=price,
        trade_id=f"t{minutes_ago}",
    )


def _ctx(prints=(), *, last_price=3400.0, min_prints=3, lean_share=0.33):
    return {
        "instrument": "GCZ6",
        "large_trades": {
            "threshold_contracts": FLOOR,
            "recent_alerts": [],
            "recent_followthroughs": [],
            "study": build_study(
                list(prints),
                now=NOW,
                session_start=SESSION_START,
                last_price=last_price,
                floor=FLOOR,
                min_prints=min_prints,
                lean_share=lean_share,
                burst_gap_seconds=5.0,
            ),
        },
    }


def _classify(prints=(), **kw):
    return classify_large_trades(_ctx(prints, **kw), None, NOW)


def _buys(count, *, price=3400.0):
    return [_print(5 + i, "BUY", price=price) for i in range(count)]


def _sells(count, *, price=3400.0):
    return [_print(5 + i, "SELL", price=price) for i in range(count)]


def _two_sided(buy_volume, sell_volume):
    return [
        _print(5, "BUY", volume=buy_volume // 2),
        _print(6, "BUY", volume=buy_volume - buy_volume // 2),
        _print(7, "SELL", volume=sell_volume),
    ]


# ── the contract ─────────────────────────────────────────────────────────────


def test_the_state_enum_is_the_four_study_states():
    assert STATE_ENUMS["large_trades"] == {"QUIET", "ONE_SIDED", "LEANING", "BALANCED"}
    assert DEFER_STATE["large_trades"] == "QUIET"


# ── QUIET ────────────────────────────────────────────────────────────────────


def test_no_print_in_any_window_is_a_measured_quiet():
    f = _classify()

    assert f.specialist_key == "large_trades"
    assert f.state == "QUIET"
    assert f.degraded is False, "an empty tape is a measurement, not a DEFER"
    assert f.failure_class is None
    assert f.bias == "NEUTRAL"
    assert str(FLOOR) in f.one_line


def test_a_print_older_than_every_window_is_still_quiet():
    """19 hours ago is before the session opened and outside the 4-hour window."""
    f = _classify([_print(19 * 60)])

    assert f.state == "QUIET"
    assert f.bias == "NEUTRAL"


@pytest.mark.parametrize("large", [{}, {"study": None}, {"study": "junk"}, {"study": {}}])
def test_a_missing_study_defers_with_its_own_failure_class(large):
    f = classify_large_trades({"large_trades": {"threshold_contracts": FLOOR, **large}})

    assert f.degraded is True
    assert f.failure_class == "study_missing"
    assert f.state == DEFER_STATE["large_trades"]
    assert f.bias == "NEUTRAL"
    assert f.one_line


def test_a_deferred_quiet_and_a_measured_quiet_differ_only_by_degraded():
    measured = _classify()
    deferred = classify_large_trades({"large_trades": {"threshold_contracts": FLOOR}})

    assert measured.state == deferred.state == "QUIET"
    assert measured.degraded is False and deferred.degraded is True
    assert _fstate(measured) == "QUIET"
    assert _fstate(deferred) is None


# ── ONE_SIDED and its vote ───────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("side", "expected_bias", "sign"), [("BUY", "LONG", 1), ("SELL", "SHORT", -1)]
)
def test_prints_all_on_one_side_are_one_sided_and_vote_that_side(side, expected_bias, sign):
    f = _classify([_print(5 + i, side) for i in range(3)])

    assert f.state == "ONE_SIDED"
    assert f.degraded is False
    assert f.bias == expected_bias
    assert _bias_sign(f) == sign


@pytest.mark.parametrize(("count", "expected_bias"), [(2, "NEUTRAL"), (3, "LONG"), (4, "LONG")])
def test_a_side_votes_only_from_the_print_floor_up(count, expected_bias):
    f = _classify(_buys(count), min_prints=3)

    assert f.state == "ONE_SIDED", "the state names the side below the floor too"
    assert f.bias == expected_bias


@pytest.mark.parametrize(
    ("last_price", "expected_bias"),
    [(3400.5, "LONG"), (3400.0, "LONG"), (3399.9, "NEUTRAL"), (None, "NEUTRAL")],
)
def test_buyers_vote_only_while_they_are_in_profit(last_price, expected_bias):
    f = _classify(_buys(3, price=3400.0), last_price=last_price)

    assert f.state == "ONE_SIDED"
    assert f.bias == expected_bias


@pytest.mark.parametrize(
    ("last_price", "expected_bias"),
    [(3399.5, "SHORT"), (3400.0, "SHORT"), (3400.1, "NEUTRAL"), (None, "NEUTRAL")],
)
def test_sellers_vote_only_while_they_are_in_profit(last_price, expected_bias):
    f = _classify(_sells(3, price=3400.0), last_price=last_price)

    assert f.state == "ONE_SIDED"
    assert f.bias == expected_bias


def test_the_profit_gate_reads_the_volume_weighted_price_of_the_side():
    """The plain mean of the prices is 3401; weighted by size it is about 3400.44."""
    prints = [
        _print(5, "BUY", volume=90, price=3400.0),
        _print(6, "BUY", volume=25, price=3400.0),
        _print(7, "BUY", volume=20, price=3403.0),
    ]

    assert _classify(prints, last_price=3400.5).bias == "LONG"


# ── LEANING and BALANCED ─────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("lean_share", "expected_state", "expected_bias"),
    [(0.5, "LEANING", "LONG"), (0.51, "BALANCED", "NEUTRAL")],
)
def test_a_net_share_exactly_at_the_lean_floor_is_a_lean(
    lean_share, expected_state, expected_bias
):
    """60 bought and 20 sold is a net share of exactly 0.5."""
    f = _classify(_two_sided(60, 20), lean_share=lean_share)

    assert f.state == expected_state
    assert f.bias == expected_bias


def test_a_lean_to_sellers_votes_short():
    prints = [_print(5, "SELL", volume=60), _print(6, "SELL", volume=60), _print(7, "BUY")]

    f = _classify(prints, last_price=3399.0)

    assert f.state == "LEANING"
    assert f.bias == "SHORT"


def test_a_lean_out_of_profit_names_the_side_and_casts_no_vote():
    f = _classify(_two_sided(120, 20), last_price=3390.0)

    assert f.state == "LEANING"
    assert f.bias == "NEUTRAL", "never the opposite side"
    assert "buy" in f.one_line.lower()


@pytest.mark.parametrize(("lean", "other"), [("BUY", "SELL"), ("SELL", "BUY")])
def test_a_lean_is_judged_at_its_own_average_price_and_not_the_other_sides(lean, other):
    """Price sits between the two averages, so each side is out of profit."""
    paid = {"BUY": 3405.0, "SELL": 3395.0}
    prints = [
        _print(5, lean, volume=60, price=paid[lean]),
        _print(6, lean, volume=60, price=paid[lean]),
        _print(7, other, price=paid[other]),
    ]

    f = _classify(prints, last_price=3400.0)

    assert f.state == "LEANING"
    assert f.bias == "NEUTRAL"


def test_both_sides_inside_the_lean_floor_are_balanced():
    f = _classify(_two_sided(44, 40))

    assert f.state == "BALANCED"
    assert f.degraded is False
    assert f.bias == "NEUTRAL"


# ── the deciding window ──────────────────────────────────────────────────────


def test_a_thin_short_window_hands_the_read_to_the_first_window_with_enough():
    """One sell in the last half hour, three buys two to three hours back."""
    prints = [_print(10, "SELL"), _print(130), _print(150), _print(170)]

    f = _classify(prints, min_prints=3)

    assert f.state == "LEANING", "the 4-hour window decides, not the 30-minute one"
    assert f.bias == "LONG"
    assert "4 hours" in f.one_line


def test_with_no_window_at_the_floor_the_first_window_holding_a_print_decides():
    prints = [_print(10, "SELL"), _print(170, "BUY")]

    f = _classify(prints, min_prints=3)

    assert f.state == "ONE_SIDED", "the 30-minute window holds only the sell"
    assert f.bias == "NEUTRAL"
    assert "30 minutes" in f.one_line
    assert "sell" in f.one_line.lower()


def test_the_shortest_window_at_the_floor_decides_over_a_longer_one():
    """Three buys in the last half hour decide the read, not nine older sells."""
    prints = _buys(3) + [_print(100 + i, "SELL") for i in range(9)]

    f = _classify(prints)

    assert f.state == "ONE_SIDED"
    assert f.bias == "LONG"


# ── the sentence ─────────────────────────────────────────────────────────────


def test_the_sentence_carries_the_window_the_counts_and_the_side():
    line = _classify(_two_sided(120, 20)).one_line

    assert "30 minutes" in line
    assert "2 large buys" in line
    assert "1 large sell" in line
    assert "120" in line and "20" in line


def test_a_single_print_is_described_as_the_only_one():
    line = _classify([_print(6, "SELL", volume=42)]).one_line

    assert "only" in line.lower()
    assert "42" in line
    assert "sell" in line.lower()


@pytest.mark.parametrize(
    "prints",
    [(), _buys(1), _buys(3), _two_sided(120, 20), _two_sided(44, 40)],
    ids=["quiet", "single", "one_sided", "leaning", "balanced"],
)
def test_every_sentence_is_plain_ascii_and_ends_with_a_full_stop(prints):
    line = _classify(prints).one_line

    assert line.isascii(), line
    assert line.endswith("."), line


# ── what no longer decides ───────────────────────────────────────────────────


def test_follow_through_and_absorption_rows_do_not_change_the_read():
    plain = _ctx(_buys(3))
    loaded = _ctx(_buys(3))
    loaded["large_trades"]["recent_followthroughs"] = [{"originating_trade_id": "t5"}]
    loaded["absorption_at_levels"] = [
        {"level_price_zone": 3400.0, "level_role": "resistance", "level_outcome": "HELD"}
    ]

    held = classify_large_trades(loaded)

    assert held == classify_large_trades(plain)
    assert held.bias == "LONG", "a held level above the buyers no longer inverts the read"


# ── invariants ───────────────────────────────────────────────────────────────

_STATE_CASES = {
    "QUIET": (),
    "ONE_SIDED": _buys(3),
    "LEANING": _two_sided(120, 20),
    "BALANCED": _two_sided(44, 40),
}


def test_every_state_of_the_enum_is_reachable():
    reached = {_classify(prints).state for prints in _STATE_CASES.values()}

    assert reached == STATE_ENUMS["large_trades"]


@pytest.mark.parametrize("state", sorted(_STATE_CASES))
def test_every_state_carries_a_bias_and_publishes_no_level(state):
    f = _classify(_STATE_CASES[state])

    assert f.state == state
    assert f.degraded is False
    assert f.bias in {"LONG", "SHORT", "NEUTRAL"}
    assert _flevel(f) is None
    assert f.primary_level_role is None


def test_absent_large_trades_key_returns_none_not_a_finding():
    assert classify_large_trades({"instrument": "GCZ6"}, None, NOW) is None
    assert classify_large_trades({"large_trades": None}, None, NOW) is None
    assert classify_large_trades({"large_trades": []}, None, NOW) is None
    assert classify_large_trades(None, None, NOW) is None


def test_classifier_does_not_mutate_the_context():
    ctx = _ctx(_two_sided(120, 20))
    before = copy.deepcopy(ctx)

    classify_large_trades(ctx, None, NOW)

    assert ctx == before


def test_ladder_and_now_are_not_read():
    ctx = _ctx(_buys(3))

    assert classify_large_trades(ctx, None, NOW) == classify_large_trades(
        ctx, {"15m": {"range_points": 999.0}}, None
    )
