#!/usr/bin/env python3
"""Rithmic options-access probe — exhausts every Ticker Plant discovery avenue.

Standalone — no async_rithmic / bridge / NATS. Logs into TICKER_PLANT and runs
four probes (template IDs verified against Reference_Guide.pdf section 1.2):

  A. RequestProductCodes (111 -> 112): authoritative list of product codes on
     the exchange. Answers "what is gold options actually called here?"
  B. RequestSearchSymbols (109 -> 110): symbol search with
     instrument_type=FUTURE_OPTION. A discovery mechanism independent of
     get_instrument_by_underlying.
  C. RequestGetInstrumentByUnderlying (102 -> 103/104): the existing discovery
     path, re-run as baseline plus any extra underlyings.
  D. RequestMarketDataUpdateByUnderlying (105 -> 106 + 150/151): subscribe to
     ALL option quotes for an underlying in one shot, bypassing enumeration.

Usage:
    $env:RITHMIC_GATEWAY='rprotocol-za.rithmic.com'
    $env:RITHMIC_OPTIONS_UNDERLYING_CONTRACT='GCQ6'
    python scripts/test_rithmic_options_probe.py
"""

import asyncio
import os
import ssl
import struct
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

try:
    import websockets
except ImportError:
    print("ERROR: pip install websockets")
    sys.exit(1)


# ── Protobuf helpers (wire type 0 = varint, 1 = 64-bit, 2 = length-delimited) ──
def _encode_varint(value: int) -> bytes:
    parts = []
    while value > 0x7F:
        parts.append((value & 0x7F) | 0x80)
        value >>= 7
    parts.append(value & 0x7F)
    return bytes(parts)


def _encode_field_varint(field_number: int, value: int) -> bytes:
    return _encode_varint((field_number << 3) | 0) + _encode_varint(value)


def _encode_field_string(field_number: int, value: str) -> bytes:
    encoded = value.encode("utf-8")
    return _encode_varint((field_number << 3) | 2) + _encode_varint(len(encoded)) + encoded


def _decode_varint(data: bytes, pos: int) -> tuple[int, int]:
    result = 0
    shift = 0
    while True:
        b = data[pos]
        result |= (b & 0x7F) << shift
        pos += 1
        if not (b & 0x80):
            break
        shift += 7
    return result, pos


def _decode_fields(data: bytes) -> dict:
    fields: dict[int, list] = {}
    pos = 0
    while pos < len(data):
        tag, pos = _decode_varint(data, pos)
        field_number = tag >> 3
        wire_type = tag & 0x07

        if wire_type == 0:
            value, pos = _decode_varint(data, pos)
        elif wire_type == 1:
            value = struct.unpack_from("<d", data, pos)[0]
            pos += 8
        elif wire_type == 2:
            length, pos = _decode_varint(data, pos)
            value = data[pos : pos + length]
            pos += length
            try:
                value = value.decode("utf-8")
            except UnicodeDecodeError:
                pass
        elif wire_type == 5:
            value = struct.unpack_from("<f", data, pos)[0]
            pos += 4
        else:
            raise ValueError(f"Unknown wire type {wire_type} at pos {pos}")

        fields.setdefault(field_number, []).append(value)
    return fields


def frame(payload: bytes) -> bytes:
    return struct.pack(">I", len(payload)) + payload


def unframe(data: bytes) -> bytes:
    if len(data) < 4:
        return data
    length = struct.unpack(">I", data[:4])[0]
    return data[4 : 4 + length]


# ── Proto field numbers (from docs/RProtocolAPI.0.89.0.0/0.89.0.0/proto/) ──
TEMPLATE_ID = 154467
TEMPLATE_VERSION = 153634
RP_CODE = 132766
RQ_HANDLER_RP_CODE = 132764
SYSTEM_NAME = 153628
INFRA_TYPE = 153621
USER = 131003
PASSWORD = 130004
APP_NAME = 130002
APP_VERSION = 131803
UNIQUE_USER_ID = 153428
USER_MSG = 132760

SYMBOL = 110100
EXCHANGE = 110101
SYMBOL_NAME = 100003
PRODUCT_CODE = 100749
INSTRUMENT_TYPE = 110116
EXPIRATION_DATE = 100067
UNDERLYING_SYMBOL = 101026
PUT_CALL_INDICATOR = 100109
STRIKE_PRICE = 100066
SEARCH_TEXT = 120008
SEARCH_PATTERN = 155008
REQUEST = 100000
UPDATE_BITS = 154211
TRADE_PRICE = 100006
TRADE_SIZE = 100178
BID_PRICE = 100022
ASK_PRICE = 100025

# Template IDs (Reference_Guide.pdf section 1.2)
TMPL_REQUEST_LOGIN = 10
TMPL_MD_UPDATE = 100
TMPL_MD_UPDATE_RESP = 101
TMPL_GET_INSTRUMENT = 102
TMPL_RESP_INSTRUMENT = 103
TMPL_RESP_INSTRUMENT_KEYS = 104
TMPL_MD_BY_UNDERLYING = 105
TMPL_MD_BY_UNDERLYING_RESP = 106
TMPL_SEARCH_SYMBOLS = 109
TMPL_SEARCH_SYMBOLS_RESP = 110
TMPL_PRODUCT_CODES = 111
TMPL_PRODUCT_CODES_RESP = 112
TMPL_LAST_TRADE = 150
TMPL_BBO = 151

TICKER_PLANT = 1

# RequestSearchSymbols enums
PATTERN_EQUALS = 1
PATTERN_CONTAINS = 2
ITYPE_FUTURE = 1
ITYPE_FUTURE_OPTION = 2


async def _collect_responses(ws, resp_template: int, corr_id: str, budget_s: float = 15.0):
    """Collect streamed responses until the final frame (rp_code set) arrives.

    Rithmic convention: intermediate frames of a multi-part answer carry
    rq_handler_rp_code, the closing frame carries rp_code. Returns
    (data_frames, rp_codes_seen, completed).
    """
    frames: list[dict] = []
    rp_codes: set[str] = set()
    try:
        async with asyncio.timeout(budget_s):
            while True:
                fields = _decode_fields(unframe(await ws.recv()))
                tmpl = fields.get(TEMPLATE_ID, [None])[0]
                if tmpl != resp_template:
                    continue  # heartbeat / unrelated stream
                if corr_id and corr_id not in fields.get(USER_MSG, []):
                    continue
                for code in fields.get(RP_CODE, []) + fields.get(RQ_HANDLER_RP_CODE, []):
                    rp_codes.add(str(code))
                frames.append(fields)
                if fields.get(RP_CODE):
                    return frames, rp_codes, True
    except asyncio.TimeoutError:
        return frames, rp_codes, False


async def probe_product_codes(ws, exchange: str) -> list[str]:
    """A. RequestProductCodes (111): list every product code on the exchange."""
    print("\n" + "=" * 64)
    print(f"PROBE A: ProductCodes (111) exchange={exchange!r}")
    print("=" * 64)
    req = (
        _encode_field_varint(TEMPLATE_ID, TMPL_PRODUCT_CODES)
        + _encode_field_string(USER_MSG, "pc-1")
        + _encode_field_string(EXCHANGE, exchange)
    )
    await ws.send(frame(req))
    frames, rp_codes, completed = await _collect_responses(ws, TMPL_PRODUCT_CODES_RESP, "pc-1")

    products = []
    for f in frames:
        code = f.get(PRODUCT_CODE, [None])[0]
        name = f.get(SYMBOL_NAME, [None])[0]
        if code:
            products.append((code, name))
    print(f"  rp_codes: {sorted(rp_codes) or ['(none)']}  completed={completed}")
    print(f"  product codes returned: {len(products)}")
    for code, name in products:
        print(f"    {code!r:12} {name!r}")
    gold = [c for c, n in products if "G" in (c or "").upper()]
    if products and not gold:
        print("  NOTE: no gold-looking product codes in the list.")
    return [c for c, _ in products]


async def probe_search_symbols(ws, combos: list[dict]) -> list[dict]:
    """B. RequestSearchSymbols (109): search with FUTURE_OPTION filters."""
    print("\n" + "=" * 64)
    print("PROBE B: SearchSymbols (109)")
    print("=" * 64)
    all_hits: list[dict] = []
    for n, combo in enumerate(combos):
        corr = f"ss-{n}"
        req = (
            _encode_field_varint(TEMPLATE_ID, TMPL_SEARCH_SYMBOLS)
            + _encode_field_string(USER_MSG, corr)
            + _encode_field_string(SEARCH_TEXT, combo["text"])
            + _encode_field_varint(SEARCH_PATTERN, combo.get("pattern", PATTERN_CONTAINS))
        )
        if combo.get("exchange"):
            req += _encode_field_string(EXCHANGE, combo["exchange"])
        if combo.get("product_code"):
            req += _encode_field_string(PRODUCT_CODE, combo["product_code"])
        if combo.get("instrument_type"):
            req += _encode_field_varint(INSTRUMENT_TYPE, combo["instrument_type"])
        await ws.send(frame(req))
        frames, rp_codes, completed = await _collect_responses(ws, TMPL_SEARCH_SYMBOLS_RESP, corr)

        hits = []
        for f in frames:
            sym = f.get(SYMBOL, [None])[0]
            if sym:
                hits.append(
                    {
                        "symbol": sym,
                        "exchange": f.get(EXCHANGE, [None])[0],
                        "name": f.get(SYMBOL_NAME, [None])[0],
                        "product": f.get(PRODUCT_CODE, [None])[0],
                        "type": f.get(INSTRUMENT_TYPE, [None])[0],
                        "expiry": f.get(EXPIRATION_DATE, [None])[0],
                    }
                )
        all_hits.extend(hits)
        print(
            f"  [{corr}] {combo}  ->  {len(hits)} hits  "
            f"rp_codes={sorted(rp_codes) or ['(none)']} completed={completed}"
        )
        for h in hits[:8]:
            print(
                f"      {h['symbol']!r:18} exch={h['exchange']!r} prod={h['product']!r} "
                f"type={h['type']!r} exp={h['expiry']!r}"
            )
        if len(hits) > 8:
            print(f"      ... and {len(hits) - 8} more")
    return all_hits


async def probe_get_instrument(ws, underlying: str, exchange: str, tag: str) -> int:
    """C. RequestGetInstrumentByUnderlying (102): the existing discovery path."""
    corr = f"gi-{tag}"
    req = (
        _encode_field_varint(TEMPLATE_ID, TMPL_GET_INSTRUMENT)
        + _encode_field_string(USER_MSG, corr)
        + _encode_field_string(UNDERLYING_SYMBOL, underlying)
        + _encode_field_string(EXCHANGE, exchange)
    )
    await ws.send(frame(req))

    instruments = []
    rp_codes: set[str] = set()
    done = False
    try:
        async with asyncio.timeout(15):
            while not done:
                fields = _decode_fields(unframe(await ws.recv()))
                tmpl = fields.get(TEMPLATE_ID, [None])[0]
                if tmpl == TMPL_RESP_INSTRUMENT and corr in fields.get(USER_MSG, []):
                    for code in fields.get(RP_CODE, []) + fields.get(RQ_HANDLER_RP_CODE, []):
                        rp_codes.add(str(code))
                    if fields.get(SYMBOL, [None])[0]:
                        instruments.append(fields.get(SYMBOL)[0])
                elif tmpl == TMPL_RESP_INSTRUMENT_KEYS and corr in fields.get(USER_MSG, []):
                    for code in fields.get(RP_CODE, []) + fields.get(RQ_HANDLER_RP_CODE, []):
                        rp_codes.add(str(code))
                    done = True
    except asyncio.TimeoutError:
        pass
    print(
        f"  GetInstrumentByUnderlying({underlying!r}, {exchange!r}) -> "
        f"{len(instruments)} instruments  rp_codes={sorted(rp_codes) or ['(none)']} "
        f"end_marker={done}"
    )
    for s in instruments[:6]:
        print(f"      {s!r}")
    return len(instruments)


async def probe_md_by_underlying(ws, underlying: str, exchange: str, listen_s: float = 12.0):
    """D. RequestMarketDataUpdateByUnderlying (105): blanket option subscribe."""
    print("\n" + "=" * 64)
    print(f"PROBE D: MarketDataUpdateByUnderlying (105) {underlying}:{exchange}")
    print("=" * 64)
    corr = "mdu-1"
    req = (
        _encode_field_varint(TEMPLATE_ID, TMPL_MD_BY_UNDERLYING)
        + _encode_field_string(USER_MSG, corr)
        + _encode_field_string(UNDERLYING_SYMBOL, underlying)
        + _encode_field_string(EXCHANGE, exchange)
        + _encode_field_varint(REQUEST, 1)  # SUBSCRIBE
        + _encode_field_varint(UPDATE_BITS, 3)  # LAST_TRADE | BBO
    )
    await ws.send(frame(req))

    ack_codes: set[str] = set()
    symbols_seen: Counter = Counter()
    samples: dict[str, str] = {}
    try:
        async with asyncio.timeout(listen_s):
            while True:
                fields = _decode_fields(unframe(await ws.recv()))
                tmpl = fields.get(TEMPLATE_ID, [None])[0]
                if tmpl == TMPL_MD_BY_UNDERLYING_RESP:
                    for code in fields.get(RP_CODE, []) + fields.get(RQ_HANDLER_RP_CODE, []):
                        ack_codes.add(str(code))
                elif tmpl in (TMPL_LAST_TRADE, TMPL_BBO):
                    sym = fields.get(SYMBOL, [None])[0]
                    if sym:
                        symbols_seen[sym] += 1
                        if sym not in samples:
                            if tmpl == TMPL_BBO:
                                bid = fields.get(BID_PRICE, [None])[0]
                                ask = fields.get(ASK_PRICE, [None])[0]
                                samples[sym] = f"BBO bid={bid} ask={ask}"
                            else:
                                px = fields.get(TRADE_PRICE, [None])[0]
                                sz = fields.get(TRADE_SIZE, [None])[0]
                                samples[sym] = f"TRADE px={px} sz={sz}"
    except asyncio.TimeoutError:
        pass

    print(f"  subscribe ack rp_codes: {sorted(ack_codes) or ['(none — no 106 seen)']}")
    print(f"  distinct symbols streaming: {len(symbols_seen)}")
    for sym, count in symbols_seen.most_common(10):
        print(f"      {sym!r:18} {count:4d} msgs   {samples.get(sym, '')}")
    if not symbols_seen:
        print("  >>> No market data frames received for this underlying.")

    # Unsubscribe so we leave the session clean.
    req = (
        _encode_field_varint(TEMPLATE_ID, TMPL_MD_BY_UNDERLYING)
        + _encode_field_string(UNDERLYING_SYMBOL, underlying)
        + _encode_field_string(EXCHANGE, exchange)
        + _encode_field_varint(REQUEST, 2)  # UNSUBSCRIBE
        + _encode_field_varint(UPDATE_BITS, 3)
    )
    await ws.send(frame(req))
    return len(symbols_seen)


async def main() -> bool:
    gateway = os.getenv("RITHMIC_GATEWAY") or "rprotocol-za.rithmic.com"
    port = int(os.getenv("RITHMIC_PORT") or "443")
    system = os.getenv("RITHMIC_SYSTEM") or "Rithmic Paper Trading"
    user = os.getenv("RITHMIC_USER", "")
    password = os.getenv("RITHMIC_PASSWORD", "")
    underlying = os.getenv("RITHMIC_OPTIONS_UNDERLYING_CONTRACT") or "GCQ6"
    exchange = os.getenv("RITHMIC_OPTIONS_EXCHANGE") or "COMEX"
    uri = f"wss://{gateway}:{port}/"

    print("=" * 64)
    print("RITHMIC OPTIONS-ACCESS PROBE (templates 111 / 109 / 102 / 105)")
    print("=" * 64)
    print(f"  Gateway:    {gateway}:{port}")
    print(f"  System:     {system}")
    print(f"  User:       {user}")
    print(f"  Underlying: {underlying}:{exchange}")

    ssl_ctx = ssl.create_default_context()

    async with websockets.connect(uri, ssl=ssl_ctx) as ws:
        login = (
            _encode_field_varint(TEMPLATE_ID, TMPL_REQUEST_LOGIN)
            + _encode_field_string(TEMPLATE_VERSION, "3.9")
            + _encode_field_string(USER, user)
            + _encode_field_string(PASSWORD, password)
            + _encode_field_string(APP_NAME, "booksmart_probe")
            + _encode_field_string(APP_VERSION, "1.0.0")
            + _encode_field_string(SYSTEM_NAME, system)
            + _encode_field_varint(INFRA_TYPE, TICKER_PLANT)
        )
        await ws.send(frame(login))
        fields = _decode_fields(unframe(await ws.recv()))
        rp = fields.get(RP_CODE, [])
        now_utc = datetime.now(timezone.utc)
        now_local = now_utc.astimezone()
        if not (rp and rp[0] == "0"):
            print(f"  LOGIN FAILED: rp_code={rp}")
            return False
        print(f"  LOGIN OK   unique_user_id={fields.get(UNIQUE_USER_ID, [None])[0]!r}")
        print(
            f"  login_time={now_local.isoformat()} ({now_local.tzname()}) "
            f"| {now_utc.isoformat()} UTC"
        )

        # A. Product codes — what does this exchange actually list for us?
        product_codes = await probe_product_codes(ws, exchange)

        # B. Symbol search — option instruments by text/type, with and without filters.
        combos = [
            {"text": "OG", "exchange": exchange, "instrument_type": ITYPE_FUTURE_OPTION},
            {"text": "GC", "exchange": exchange, "instrument_type": ITYPE_FUTURE_OPTION},
            {"text": "OG", "exchange": exchange},  # no type filter
            {"text": "OG", "instrument_type": ITYPE_FUTURE_OPTION},  # no exchange filter
        ]
        # Any gold-looking product code from probe A becomes an extra search.
        for code in product_codes:
            if "OG" in code.upper() or code.upper().startswith("G"):
                combos.append(
                    {
                        "text": code,
                        "exchange": exchange,
                        "product_code": code,
                        "pattern": PATTERN_EQUALS,
                    }
                )
        hits = await probe_search_symbols(ws, combos)

        # C. GetInstrumentByUnderlying — baseline + any new underlyings surfaced.
        print("\n" + "=" * 64)
        print("PROBE C: GetInstrumentByUnderlying (102)")
        print("=" * 64)
        total_instruments = await probe_get_instrument(ws, underlying, exchange, "base")
        extra = {
            h["symbol"]
            for h in hits
            if h.get("type") and "1" in str(h["type"]) and h["symbol"] != underlying
        }
        for sym in sorted(extra)[:5]:
            total_instruments += await probe_get_instrument(ws, sym, exchange, sym)

        # D. Blanket market-data-by-underlying subscribe.
        streaming = await probe_md_by_underlying(ws, underlying, exchange)

        print("\n" + "=" * 64)
        print("SUMMARY")
        print("=" * 64)
        print(f"  product codes (111):           {len(product_codes)}")
        print(f"  symbol-search hits (109):      {len(hits)}")
        print(f"  discovered instruments (102):  {total_instruments}")
        print(f"  streaming symbols (105):       {streaming}")
        ok = bool(hits or total_instruments or streaming)
        print(f"  VERDICT: {'options ARE reachable' if ok else 'no options visible on this account'}")
        return ok


if __name__ == "__main__":
    sys.exit(0 if asyncio.run(main()) else 1)
