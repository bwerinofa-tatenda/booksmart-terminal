"""ContextEngine hands the candle reader's payload to the panel as ctx["candles"]."""

from booksmart.ai.context_engine import ContextEngine


class _Reader:
    def __init__(self, payload):
        self.payload = payload
        self.asked = []

    def get_state(self, instrument=None):
        self.asked.append(instrument)
        return self.payload


async def test_an_injected_reader_fills_the_candles_key():
    payload = {"as_of_epoch": 1, "relation": "NO_CONTROL"}
    reader = _Reader(payload)

    ctx = await ContextEngine(candle_reader=reader).build_context("GCZ6")

    assert ctx.get("candles") == payload, f"ctx['candles'] is {ctx.get('candles')!r}"
    assert reader.asked == ["GCZ6"], f"the reader was asked for {reader.asked}"


async def test_an_empty_payload_still_sets_the_key():
    ctx = await ContextEngine(candle_reader=_Reader({})).build_context("GCZ6")

    assert "candles" in ctx, "an empty payload must still set the key"
    assert ctx["candles"] == {}


async def test_no_reader_leaves_the_key_out():
    ctx = await ContextEngine().build_context("GCZ6")

    assert "candles" not in ctx, "the key appeared with no reader injected"
