import pytest
from fakes import outlook_inputs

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


@pytest.mark.parametrize(
    ("flip", "hour", "pair", "words"),
    (
        (1, 2, "Day and 4h", "CORRECTION_AGAINST_SELLERS, an up 4h candle inside a down day candle."),
        (-1, 2, "Day and 4h", "CORRECTION_AGAINST_BUYERS, a down 4h candle inside an up day candle."),
        (1, 10, "Day and 4h", "PAUSE_UNDER_SELLERS, the 4h candle paused inside a down day candle."),
        (-1, 10, "Day and 4h", "PAUSE_UNDER_BUYERS, the 4h candle paused inside an up day candle."),
        (1, 1, "4h and 1h", "CORRECTION_AGAINST_SELLERS, an up 1h candle inside a down 4h candle."),
        (-1, 1, "4h and 1h", "CORRECTION_AGAINST_BUYERS, a down 1h candle inside an up 4h candle."),
    ),
)
def test_a_4h_relation_names_the_two_candles_it_compares(monkeypatch, flip, hour, pair, words):
    slopes = {name: slope * flip for name, slope in outlook_inputs.SLOPES.items()}
    monkeypatch.setattr(outlook_inputs, "SLOPES", slopes)
    ref = outlook_inputs.epoch(2026, 10, 1, hour, 2, 30)
    sheet = bf.build("GC", outlook_inputs.horizon_inputs(ref), "4h")
    start = f"{pair} relation: "
    found = [f.text[len(start):] for f in sheet.facts if f.text.startswith(start)]
    assert found == [words], f"the 4h sheet's {pair} relation at {hour:02d}:02 UTC reads {found}"


def _bar(epoch, px, sess=0):
    return bf.Bar(epoch, "2026-09-28 10:00", 600, sess, sess + 82800, px, px + 1, px - 1, px, 10, 1)


def test_a_candle_needs_half_its_minutes_and_must_be_closed():
    bars = [_bar(60 * i, 100.0 + i) for i in range(14)]  # 14 of 30 minutes in the first 30m
    assert bf._candles(bars, "30m", cutoff=10_000) == []
    bars = [_bar(60 * i, 100.0 + i) for i in range(15)]  # 15 of 30 is enough
    ((c, start, end),) = bf._candles(bars, "30m", cutoff=10_000)
    assert (c.open, c.close, c.high, c.low, start, end) == (100.0, 114.0, 115.0, 99.0, 0, 1800)
    assert bf._candles(bars, "30m", cutoff=1799) == []  # not closed yet
