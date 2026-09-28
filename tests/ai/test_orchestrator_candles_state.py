"""The emission gate's read of the closed 15m candle state."""

from datetime import datetime, timezone

from booksmart.ai.mech_dimensions import _CANDLES_STALE_SECONDS
from booksmart.ai.orchestrator import _candles_15m_state

_AS_OF = int(datetime(2026, 9, 15, 14, 0, tzinfo=timezone.utc).timestamp())


def _ctx(timeframes) -> dict:
    return {"candles": {"as_of_epoch": _AS_OF, "timeframes": timeframes}}


def _at(seconds_after: int) -> datetime:
    return datetime.fromtimestamp(_AS_OF + seconds_after, timezone.utc)


def test_the_gate_still_reads_a_state_exactly_as_old_as_the_vote_threshold():
    ctx = _ctx({"15m": {"state": "SELLERS_IN_CONTROL"}})
    assert _candles_15m_state(ctx, _at(_CANDLES_STALE_SECONDS)) == "SELLERS_IN_CONTROL"


def test_the_gate_drops_a_state_one_second_past_the_vote_threshold():
    ctx = _ctx({"15m": {"state": "SELLERS_IN_CONTROL"}})
    assert _candles_15m_state(ctx, _at(_CANDLES_STALE_SECONDS + 1)) is None


def test_a_timeframes_value_that_is_not_a_mapping_reads_as_no_state():
    assert _candles_15m_state(_ctx(["15m"]), _at(0)) is None
