"""The session monitor's candle tick: it passes the clock on and never raises."""

from datetime import datetime, timezone

from booksmart.main import _refresh_candles

_NOW = datetime(2026, 9, 21, 14, 0, tzinfo=timezone.utc)


class _Reader:
    def __init__(self, error=None):
        self.error = error
        self.ticks = []

    async def refresh(self, now):
        self.ticks.append(now)
        if self.error is not None:
            raise self.error
        return True


async def test_the_tick_passes_the_clock_to_the_reader():
    reader = _Reader()

    await _refresh_candles(reader, _NOW)

    assert reader.ticks == [_NOW], f"expected one tick at {_NOW}, got {reader.ticks}"


async def test_a_raising_reader_does_not_break_the_loop():
    reader = _Reader(error=RuntimeError("db down"))

    await _refresh_candles(reader, _NOW)

    assert reader.ticks == [_NOW], "the reader was not ticked before it raised"


async def test_no_reader_is_a_no_op():
    assert await _refresh_candles(None, _NOW) is None
