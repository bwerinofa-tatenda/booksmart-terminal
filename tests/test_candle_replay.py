"""The candle replay's pure half: outcomes, the point-in-time payload, and the splits."""

from datetime import date, datetime, timezone

from booksmart.feeds.bars.series import SOURCE_LIVE, Bar
from booksmart.indicators.candles.reader import Day
from scripts.candle_replay import cap_move, denies, outcome_of, payload_at, score, vote_of

_BASE = int(datetime(2026, 9, 15, 22, 0, tzinfo=timezone.utc).timestamp())
_TURN = _BASE + 600 * 60


def _bar(minute: int, open_: float, close: float) -> Bar:
    return Bar(
        epoch=_BASE + 60 * minute,
        open=open_,
        high=max(open_, close),
        low=min(open_, close),
        close=close,
        volume=10,
        bid_volume=5,
        ask_volume=5,
        num_trades=1,
        source=SOURCE_LIVE,
    )


def _days(minutes: int = 660) -> list[Day]:
    """Ten hours of straight buying, then straight selling from _TURN."""
    bars = [
        _bar(i, 3000 + i, 3001 + i) if i < 600 else _bar(i, 3600 - (i - 600), 3599 - (i - 600))
        for i in range(minutes)
    ]
    return [Day(date(2026, 9, 16), bars, _BASE, _BASE + 23 * 3600)]


def test_a_target_hit_at_index_one_is_right():
    assert outcome_of([("TARGET_HIT", 0), ("TARGET_HIT", 1)]) == "right"


def test_a_lone_first_target_is_unresolved():
    assert outcome_of([("TARGET_HIT", 0)]) is None


def test_a_stop_hit_is_wrong():
    assert outcome_of([("TARGET_HIT", 0), ("STOP_HIT", None)]) == "wrong"


def test_a_second_target_then_a_stop_is_right():
    assert outcome_of([("TARGET_HIT", 1), ("STOP_HIT", None)]) == "right"


def test_a_signal_with_no_events_is_unresolved():
    assert outcome_of([]) is None


def test_the_replay_reads_only_candles_closed_before_the_signal():
    at = _TURN + 200
    payload = payload_at(_days(), at)
    assert denies("SHORT", payload, at) is True
    assert denies("LONG", payload, at) is False


def test_a_candle_is_read_only_once_it_has_settled():
    closed = _TURN + 900
    before = closed + 149
    after = closed + 150
    assert denies("SHORT", payload_at(_days(), before), before) is True
    assert denies("LONG", payload_at(_days(), after), after) is True


def test_the_vote_split_is_three_ways():
    at = _TURN + 200
    payload = payload_at(_days(), at)
    assert vote_of("LONG", payload, at) == "with"
    assert vote_of("SHORT", payload, at) == "against"
    assert vote_of("LONG", {}, at) == "none"


def test_a_with_vote_lifts_the_cap_only_across_a_clamp():
    moves = [cap_move("LONG", float(n), 0.0, "with") for n in range(5)]
    assert moves == ["same", "raised", "same", "raised", "same"]
    assert cap_move("LONG", 1.0, 0.0, "none") == "same"


def test_a_with_vote_that_breaks_a_tie_raises_the_cap():
    assert cap_move("LONG", 2.0, 2.0, "with") == "raised"


def test_an_against_vote_that_makes_a_tie_lowers_the_cap():
    assert cap_move("LONG", 2.0, 1.0, "against") == "lowered"


def _signal_row(**changes) -> dict:
    row = {
        "signal_code": "S1",
        "instrument": "GCZ6:COMEX",
        "signal_type": "LONG",
        "generated_at": datetime.fromtimestamp(_TURN + 2000, timezone.utc),
        "panel_aligned": 1,
        "panel_at": datetime.fromtimestamp(_TURN + 200, timezone.utc),
        "long_score": 1.0,
        "short_score": 0.0,
    }
    return {**row, **changes}


def test_the_vote_is_read_at_the_panel_the_signal_used():
    scored, _ = score([_signal_row()], [], {"GC": _days()})
    assert scored[0].vote == "with"


def test_the_control_compares_the_stored_count_with_the_panel():
    rows = [_signal_row(panel_aligned=n) for n in (1, 3, None)]
    scored, _ = score(rows, [], {"GC": _days()})
    assert [s.control for s in scored] == [True, False, None]


def test_a_signal_with_no_panel_before_it_has_no_vote_and_no_cap():
    row = _signal_row(panel_at=None, long_score=None, short_score=None)
    scored, _ = score([row], [], {"GC": _days()})
    assert (scored[0].vote, scored[0].cap, scored[0].control) == ("no panel", None, None)
