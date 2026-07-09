#!/usr/bin/env python3
"""Rithmic option-chain discovery test.

Standalone — no async_rithmic / bridge / NATS. Logs into TICKER_PLANT and
replicates the bridge's option discovery: RequestGetInstrumentByUnderlying
(template 102) for one underlying futures contract, then tallies the
ResponseGetInstrumentByUnderlying (103) stream until the end marker (104).

Use it to answer "does this gateway list options for the current GC contract?"
on different gateways (e.g. Cape Town vs NYC).

Usage:
    $env:RITHMIC_GATEWAY='rprotocol-nyc.rithmic.com'
    $env:RITHMIC_OPTIONS_UNDERLYING_CONTRACT='GCQ6'
    python scripts/test_rithmic_options_discovery.py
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


# ── Proto field numbers ──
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
HEARTBEAT_INTERVAL = 153633
UNIQUE_USER_ID = 153428
USER_MSG = 132760

# RequestGetInstrumentByUnderlying / ResponseGetInstrumentByUnderlying fields
UNDERLYING_SYMBOL = 101026
EXCHANGE = 110101
EXPIRATION_DATE = 100067
SYMBOL = 110100
EXCHANGE_SYMBOL = 110114
SYMBOL_NAME = 100003
PRODUCT_CODE = 100749
INSTRUMENT_TYPE = 110116
PUT_CALL_INDICATOR = 100109
STRIKE_PRICE = 100066

# Template IDs
TMPL_REQUEST_LOGIN = 10
TMPL_GET_INSTRUMENT = 102
TMPL_RESP_INSTRUMENT = 103
TMPL_RESP_INSTRUMENT_KEYS = 104

TICKER_PLANT = 1


async def discover():
    gateway = os.getenv("RITHMIC_GATEWAY") or "rprotocol-za.rithmic.com"
    port = int(os.getenv("RITHMIC_PORT") or "443")
    system = os.getenv("RITHMIC_SYSTEM") or "Rithmic Paper Trading"
    user = os.getenv("RITHMIC_USER", "")
    password = os.getenv("RITHMIC_PASSWORD", "")
    underlying = os.getenv("RITHMIC_OPTIONS_UNDERLYING_CONTRACT") or "GCQ6"
    exchange = os.getenv("RITHMIC_OPTIONS_EXCHANGE") or "COMEX"
    uri = f"wss://{gateway}:{port}/"

    print("=" * 64)
    print("RITHMIC OPTION-CHAIN DISCOVERY TEST")
    print("=" * 64)
    print(f"  Gateway:    {gateway}:{port}")
    print(f"  System:     {system}")
    print(f"  User:       {user}")
    print(f"  Underlying: {underlying}:{exchange}")
    print("-" * 64)

    ssl_ctx = ssl.create_default_context()

    async with websockets.connect(uri, ssl=ssl_ctx) as ws:
        # ── Login to TICKER_PLANT ──
        login = (
            _encode_field_varint(TEMPLATE_ID, TMPL_REQUEST_LOGIN)
            + _encode_field_string(TEMPLATE_VERSION, "3.9")
            + _encode_field_string(USER, user)
            + _encode_field_string(PASSWORD, password)
            + _encode_field_string(APP_NAME, "booksmart_test")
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

        # ── RequestGetInstrumentByUnderlying (no expiration = all listed) ──
        req = (
            _encode_field_varint(TEMPLATE_ID, TMPL_GET_INSTRUMENT)
            + _encode_field_string(USER_MSG, "disc-1")
            + _encode_field_string(UNDERLYING_SYMBOL, underlying)
            + _encode_field_string(EXCHANGE, exchange)
        )
        await ws.send(frame(req))
        print(f"\n  Sent RequestGetInstrumentByUnderlying (102) for {underlying}:{exchange}")
        print("  Collecting instruments (20s budget)...")

        instruments: list[dict] = []
        rp_codes_seen: set[str] = set()
        done = False
        try:
            async with asyncio.timeout(20):
                while not done:
                    fields = _decode_fields(unframe(await ws.recv()))
                    tmpl = fields.get(TEMPLATE_ID, [None])[0]
                    for code in fields.get(RP_CODE, []) + fields.get(RQ_HANDLER_RP_CODE, []):
                        rp_codes_seen.add(str(code))

                    if tmpl == TMPL_RESP_INSTRUMENT:
                        instruments.append(
                            {
                                "symbol": fields.get(SYMBOL, [None])[0],
                                "name": fields.get(SYMBOL_NAME, [None])[0],
                                "product": fields.get(PRODUCT_CODE, [None])[0],
                                "type": fields.get(INSTRUMENT_TYPE, [None])[0],
                                "pc": fields.get(PUT_CALL_INDICATOR, [None])[0],
                                "strike": fields.get(STRIKE_PRICE, [None])[0],
                                "expiry": fields.get(EXPIRATION_DATE, [None])[0],
                            }
                        )
                    elif tmpl == TMPL_RESP_INSTRUMENT_KEYS:
                        done = True  # end marker
                    # else: heartbeat / other — ignore
        except asyncio.TimeoutError:
            print("  ⚠ 20s budget elapsed before end marker (104)")

        # ── Report ──
        print("\n" + "=" * 64)
        print(f"  rp_codes seen: {sorted(rp_codes_seen) or ['(none)']}")
        print(f"  instruments returned: {len(instruments)}")
        if instruments:
            by_product = Counter(i["product"] for i in instruments)
            by_pc = Counter(i["pc"] for i in instruments)
            by_expiry = Counter(i["expiry"] for i in instruments)
            print(f"  by product_code: {dict(by_product)}")
            print(f"  by put/call:     {dict(by_pc)}")
            print(f"  by expiration:   {dict(by_expiry)}")
            strikes = sorted(i["strike"] for i in instruments if i["strike"] is not None)
            if strikes:
                print(f"  strike range:    {strikes[0]} .. {strikes[-1]} ({len(strikes)} priced)")
            print("  sample (first 5):")
            for i in instruments[:5]:
                print(
                    f"    {i['symbol']!r:14} prod={i['product']!r} pc={i['pc']!r} "
                    f"strike={i['strike']} exp={i['expiry']!r}"
                )
            result = True
        else:
            print("  >>> NO listed options returned for this underlying on this gateway.")
            result = False
        print("=" * 64)
        return result


if __name__ == "__main__":
    sys.exit(0 if asyncio.run(discover()) else 1)
