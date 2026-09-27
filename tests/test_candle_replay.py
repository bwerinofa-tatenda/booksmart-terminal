"""The candle replay's pure half: outcomes, the point-in-time payload, and the splits."""

from datetime import date, datetime, timezone

from scripts.candle_replay import cap_raised, denies, outcome_of, payload_at, vote_of

from booksmart.feeds.bars.series import SOURCE_LIVE, Bar
from booksmart.indicators.candles.reader import Day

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
    assert [cap_raised(n, "with") for n in range(5)] == [False, True, False, True, False]
    assert cap_raised(1, "against") is False
