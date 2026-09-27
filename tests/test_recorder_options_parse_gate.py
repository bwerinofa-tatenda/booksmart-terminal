"""WP7b — recorder options-tap parse-gate (§5.7 / plan A.5 wildcard-capture rule).

On the shared spine the recorder subscribes ``rithmic.options.trade.>`` and sees
every product's option prints. A print that does not parse under THIS product's
symbology must be DROPPED (not written with ``underlying=""``); a parsing print
stamps ``underlying = spec root``. The default GC symbology keeps GC byte-identical
apart from the intentional delta: GC no longer persists unparseable rows.
"""

from __future__ import annotations

import logging

import msgpack

from booksmart.feeds.nats_feed import (
    _K_EXCHANGE,
    _K_IS_SNAPSHOT,
    _K_SYMBOL,
    _K_TRADE_PRICE,
    _K_TRADE_SIZE,
    _K_TYPE,
    _TICK_TRADE,
)
from booksmart.recorder import CaptureRecorder


class _FakeWriter:
    def __init__(self):
        self.rows: list[tuple[str, dict]] = []

    def add(self, table_key: str, row: dict) -> bool:
        self.rows.append((table_key, row))
        return True


class _Msg:
    def __init__(self, subject: str, data: bytes):
        self.subject = subject
        self.data = data


def _recorder(**kw) -> CaptureRecorder:
    return CaptureRecorder(
        _FakeWriter(),
        "nats://test:4222",
        options_underlying=kw.pop("options_underlying", "GC"),
        **kw,
    )


def _option_trade_tick(symbol: str, exchange: str = "COMEX") -> bytes:
    tick = [0] * 25
    tick[_K_TYPE] = _TICK_TRADE
    tick[_K_SYMBOL] = symbol
    tick[_K_EXCHANGE] = exchange
    tick[_K_TRADE_PRICE] = 5.0
    tick[_K_TRADE_SIZE] = 10
    return msgpack.packb(tick, use_bin_type=True)


def _option_snapshot_tick(symbol: str, exchange: str = "COMEX") -> bytes:
    """The same frame with the vendor's snapshot flag set (key 26)."""
    tick = [0] * 27
    tick[_K_TYPE] = _TICK_TRADE
    tick[_K_SYMBOL] = symbol
    tick[_K_EXCHANGE] = exchange
    tick[_K_TRADE_PRICE] = 5.0
    tick[_K_TRADE_SIZE] = 10
    tick[_K_IS_SNAPSHOT] = True
    return msgpack.packb(tick, use_bin_type=True)


async def test_parsing_print_is_written_with_underlying_stamp():
    rec = _recorder(options_underlying="GC")
    await rec._on_option_trade_message(
        _Msg("rithmic.options.trade.OGQ6_C2650.COMEX", _option_trade_tick("OGQ6 C2650"))
    )
    rows = [r for r in rec._batch_writer.rows if r[0] == "options_trades"]
    assert len(rows) == 1
    assert rows[0][1]["underlying"] == "GC"
    assert rows[0][1]["symbol"] == "OGQ6 C2650"


async def test_non_parsing_print_is_dropped_not_written():
    rec = _recorder(options_underlying="GC")
    # A foreign / event contract that GC symbology cannot parse.
    await rec._on_option_trade_message(
        _Msg("rithmic.options.trade.ZZZZZ.CME", _option_trade_tick("ZZZZZ", exchange="CME"))
    )
    rows = [r for r in rec._batch_writer.rows if r[0] == "options_trades"]
    assert rows == []  # dropped — no underlying="" row


async def test_injected_symbology_gates_the_row():
    class _ESSymbology:
        def parse(self, symbol):
            return {"strike": 5000.0} if symbol.startswith("ES") else None

    rec = _recorder(options_underlying="ES", symbology=_ESSymbology())
    # ES print parses under the injected grammar → written with ES underlying.
    await rec._on_option_trade_message(
        _Msg("rithmic.options.trade.ESH6_C5000.CME", _option_trade_tick("ESH6 C5000", "CME"))
    )
    # A GC print does NOT parse under the ES grammar on the ES process → dropped.
    await rec._on_option_trade_message(
        _Msg("rithmic.options.trade.OGQ6_C2650.COMEX", _option_trade_tick("OGQ6 C2650"))
    )
    rows = [r for r in rec._batch_writer.rows if r[0] == "options_trades"]
    assert len(rows) == 1
    assert rows[0][1]["underlying"] == "ES"
    assert rows[0][1]["symbol"] == "ESH6 C5000"


async def test_a_snapshot_frame_is_not_stored_as_a_print(caplog):
    """B7: the burst of 2026-09-18 19:04Z was these frames reaching this writer."""
    caplog.set_level(logging.INFO, logger="booksmart.recorder.capture")
    writer = _FakeWriter()
    rec = CaptureRecorder(writer, "nats://test:4222", options_underlying="GC")
    await rec._on_option_trade_message(
        _Msg("rithmic.options.trade.OGQ6_C2650.COMEX", _option_snapshot_tick("OGQ6 C2650"))
    )
    assert [r for r in writer.rows if r[0] == "options_trades"] == []
    assert rec.snapshot_rows_skipped == 1
    assert _skip_logs(caplog) == [("OGQ6 C2650", 1)]


async def test_a_second_snapshot_row_is_counted_but_not_logged(caplog):
    caplog.set_level(logging.INFO, logger="booksmart.recorder.capture")
    rec = _recorder(options_underlying="GC")
    for _ in range(2):
        await rec._on_option_trade_message(
            _Msg("rithmic.options.trade.OGQ6_C2650.COMEX", _option_snapshot_tick("OGQ6 C2650"))
        )
    assert rec.snapshot_rows_skipped == 2
    assert _skip_logs(caplog) == [("OGQ6 C2650", 1)]


def _skip_logs(caplog) -> list[tuple]:
    return [
        r.args for r in caplog.records if r.msg.startswith("recorder.snapshot_row_skipped")
    ]
