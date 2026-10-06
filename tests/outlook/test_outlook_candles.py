from booksmart.indicators.candles.model import relate
from booksmart.outlook import candles as cm
from booksmart.outlook import facts as bf


def candle(o, h, low, c, vol=100, delta=0):
    return cm.Candle("10:00", "10:30", o, h, low, c, vol, delta, 30, 30)


def state(o, h, low, c):
    return cm.classify(cm.shape_of(candle(o, h, low, c)))


def test_classification_follows_the_rule_order():
    assert (
        state(10, 20, 0, 19) == "BUYERS_DEFENDED_LOW"
    )  # body 9 of 20; lower wick 10 = 0.5, close high
    assert state(2, 10, 0, 9) == "BUYERS_IN_CONTROL"  # body 0.7, close location 0.9
    assert state(2, 10, 0, 5) == "BUYERS_PUSHED_BACK"  # upper wick 0.5, close location 0.5
    assert state(8, 10, 0, 1) == "SELLERS_IN_CONTROL"
    assert state(5, 10, 0, 5.1) == "NO_CONTROL"  # tiny body
    assert state(5, 5, 5, 5) == "NO_CONTROL"  # no range


def test_flow_state_uses_the_two_percent_flat_line():
    c = candle(2, 10, 0, 9, vol=1000, delta=19)
    assert cm.flow_state(c, cm.shape_of(c)) == "FLOW_FLAT"
    c = candle(2, 10, 0, 9, vol=1000, delta=-20)
    assert cm.flow_state(c, cm.shape_of(c)) == "FLOW_AGAINST"


def test_relation_maps_4h_then_30m():
    assert cm.RELATION[("UP", "DOWN")][0] == "CORRECTION_AGAINST_BUYERS"


def test_relation_states_equal_the_repo_model():
    assert len(cm.RELATION) == 9
    for long_lean, short_lean in cm.RELATION:
        ported = cm.RELATION[(long_lean, short_lean)][0]
        expected = relate(long_lean, short_lean)
        assert ported == expected, (
            f"the pair ({long_lean}, {short_lean}) reads {ported} in the outlook's table "
            f"and {expected} in the candle model"
        )


def _bar(epoch, px, sess=0):
    return bf.Bar(epoch, "2026-09-28 10:00", 600, sess, sess + 82800, px, px + 1, px - 1, px, 10, 1)


def test_a_candle_needs_half_its_minutes_and_must_be_closed():
    bars = [_bar(60 * i, 100.0 + i) for i in range(14)]  # 14 of 30 minutes in the first 30m
    assert bf._candles(bars, "30m", cutoff=10_000) == []
    bars = [_bar(60 * i, 100.0 + i) for i in range(15)]  # 15 of 30 is enough
    ((c, start, end),) = bf._candles(bars, "30m", cutoff=10_000)
    assert (c.open, c.close, c.high, c.low, start, end) == (100.0, 114.0, 115.0, 99.0, 0, 1800)
    assert bf._candles(bars, "30m", cutoff=1799) == []  # not closed yet
