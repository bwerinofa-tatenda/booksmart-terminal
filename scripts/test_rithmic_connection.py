#!/usr/bin/env python3
"""Rithmic Paper Trading Connection Test.

Minimal standalone test — no async_rithmic dependency.
Uses raw websockets + hand-encoded protobuf to verify:
  1. WSS connection to gateway
  2. System info (list available systems)
  3. Login to "Rithmic Paper Trading"

Usage:
    python scripts/test_rithmic_connection.py
"""

import asyncio
import os
import ssl
import struct
import sys
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

# Load .env from project root
load_dotenv(Path(__file__).parent.parent / ".env")

try:
    import websockets
except ImportError:
    print("ERROR: pip install websockets")
    sys.exit(1)

# ---------------------------------------------------------------------------
# Protobuf helpers — hand-encode/decode the few messages we need.
# Wire type 0 = varint, 2 = length-delimited (string/bytes)
# ---------------------------------------------------------------------------


def _encode_varint(value: int) -> bytes:
    """Encode an unsigned varint."""
    parts = []
    while value > 0x7F:
        parts.append((value & 0x7F) | 0x80)
        value >>= 7
    parts.append(value & 0x7F)
    return bytes(parts)


def _encode_field_varint(field_number: int, value: int) -> bytes:
    """Encode a varint field (wire type 0)."""
    tag = (field_number << 3) | 0
    return _encode_varint(tag) + _encode_varint(value)


def _encode_field_string(field_number: int, value: str) -> bytes:
    """Encode a length-delimited string field (wire type 2)."""
    tag = (field_number << 3) | 2
    encoded = value.encode("utf-8")
    return _encode_varint(tag) + _encode_varint(len(encoded)) + encoded


def _decode_varint(data: bytes, pos: int) -> tuple[int, int]:
    """Decode a varint, return (value, new_pos)."""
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
    """Decode protobuf message into {field_number: [values]}."""
    fields: dict[int, list] = {}
    pos = 0
    while pos < len(data):
        tag, pos = _decode_varint(data, pos)
        field_number = tag >> 3
        wire_type = tag & 0x07

        if wire_type == 0:  # varint
            value, pos = _decode_varint(data, pos)
        elif wire_type == 1:  # 64-bit (double)
            value = struct.unpack_from("<d", data, pos)[0]
            pos += 8
        elif wire_type == 2:  # length-delimited
            length, pos = _decode_varint(data, pos)
            value = data[pos : pos + length]
            pos += length
            # Try to decode as UTF-8 string
            try:
                value = value.decode("utf-8")
            except UnicodeDecodeError:
                pass
        elif wire_type == 5:  # 32-bit
            value = struct.unpack_from("<f", data, pos)[0]
            pos += 4
        else:
            raise ValueError(f"Unknown wire type {wire_type} at pos {pos}")

        fields.setdefault(field_number, []).append(value)
    return fields


# ---------------------------------------------------------------------------
# Proto field numbers (from .proto files)
# ---------------------------------------------------------------------------
TEMPLATE_ID = 154467
TEMPLATE_VERSION = 153634
USER_MSG = 132760
RP_CODE = 132766
SYSTEM_NAME = 153628
INFRA_TYPE = 153621
USER = 131003
PASSWORD = 130004
APP_NAME = 130002
APP_VERSION = 131803
HEARTBEAT_INTERVAL = 153633
UNIQUE_USER_ID = 153428
FCM_ID = 154013
IB_ID = 154014

# Template IDs
TMPL_REQUEST_SYSTEM_INFO = 16
TMPL_RESPONSE_SYSTEM_INFO = 17
TMPL_REQUEST_LOGIN = 10
TMPL_RESPONSE_LOGIN = 11

# SysInfraType
TICKER_PLANT = 1


def frame(payload: bytes) -> bytes:
    """Wrap payload with 4-byte big-endian length prefix."""
    return struct.pack(">I", len(payload)) + payload


def unframe(data: bytes) -> bytes:
    """Strip 4-byte big-endian length prefix."""
    if len(data) < 4:
        return data
    length = struct.unpack(">I", data[:4])[0]
    return data[4 : 4 + length]


# ---------------------------------------------------------------------------
# Main test
# ---------------------------------------------------------------------------


async def scan_gateway(gw_host: str, port: int, ssl_ctx) -> list[str]:
    """Query a gateway for available systems. Returns list of system names.

    Takes no target system: it reports everything the gateway advertises, and the
    caller decides whether the one it wants is in the list.
    """
    uri = f"wss://{gw_host}:{port}/"
    # Try strict SSL first, then relaxed (for hostname mismatch)
    for ctx in [ssl_ctx, None]:
        try:
            if ctx is None:
                ctx = ssl.create_default_context()
                ctx.check_hostname = False
                ctx.verify_mode = ssl.CERT_NONE
            async with asyncio.timeout(8):
                async with websockets.connect(uri, ssl=ctx) as ws:
                    msg = _encode_field_varint(TEMPLATE_ID, TMPL_REQUEST_SYSTEM_INFO)
                    await ws.send(frame(msg))
                    raw = await ws.recv()
                    payload = unframe(raw)
                    fields = _decode_fields(payload)
                    return fields.get(SYSTEM_NAME, [])
        except ssl.SSLError:
            continue  # Try relaxed SSL
        except Exception as e:
            return [f"ERROR: {e}"]
    return ["ERROR: SSL failed"]


async def test_connection():
    gateway = os.getenv("RITHMIC_GATEWAY", "rprotocol-za.rithmic.com")
    port = int(os.getenv("RITHMIC_PORT", "443"))
    system = os.getenv("RITHMIC_SYSTEM", "Rithmic Paper Trading")
    user = os.getenv("RITHMIC_USER", "")
    password = os.getenv("RITHMIC_PASSWORD", "")
    uri = f"wss://{gateway}:{port}/"

    # Known Rithmic gateways to scan (production + test patterns)
    GATEWAYS = [
        ("rituz00100.rithmic.com", "Test/UAT"),
        ("rituz00100.00.rithmic.com", "Test .00"),
        ("rituz00100.01.rithmic.com", "Test .01"),
        ("rprotocol.rithmic.com", "Protocol"),
        ("rprotocol-beta.rithmic.com", "Proto Beta"),
        ("ritpz00100.rithmic.com", "Paper A"),
        ("ritpz00100.00.rithmic.com", "Paper .00"),
        ("ritpz00100.01.rithmic.com", "Paper .01"),
        ("server-rep.rithmic.com", "Repository"),
        ("server.rithmic.com", "Server"),
    ]

    print("=" * 60)
    print("RITHMIC PAPER TRADING CONNECTION TEST")
    print("=" * 60)
    print(f"  Gateway:  {gateway}:{port}")
    print(f"  System:   {system}")
    print(f"  User:     {user}")
    print("-" * 60)

    ssl_ctx = ssl.create_default_context()

    # ── Step 1: System Info on configured gateway ──
    print("\n[1/3] Requesting system info from configured gateway...")
    async with websockets.connect(uri, ssl=ssl_ctx) as ws:
        msg = _encode_field_varint(TEMPLATE_ID, TMPL_REQUEST_SYSTEM_INFO)
        await ws.send(frame(msg))

        raw = await ws.recv()
        payload = unframe(raw)
        fields = _decode_fields(payload)

        tmpl = fields.get(TEMPLATE_ID, [None])[0]
        rp_codes = fields.get(RP_CODE, [])
        systems = fields.get(SYSTEM_NAME, [])

        print(f"  Response template_id: {tmpl}")
        print(f"  rp_code: {rp_codes}")
        print(f"  Available systems ({len(systems)}):")
        for s in systems:
            marker = " <-- TARGET" if s == system else ""
            print(f"    - {repr(s)}{marker}")

        if system not in systems:
            print(f"\n  ⚠ '{system}' not found on {gateway}")
            print("  Scanning other known gateways...")

            # Scan all known gateways in parallel
            print()
            tasks = []
            for gw_host, label in GATEWAYS:
                tasks.append((gw_host, label, scan_gateway(gw_host, port, ssl_ctx)))

            for gw_host, label, coro in tasks:
                gw_systems = await coro
                found = system in gw_systems
                status = "✓ FOUND" if found else "✗"
                sys_list = ", ".join(s for s in gw_systems if not s.startswith("ERROR"))
                err = next((s for s in gw_systems if s.startswith("ERROR")), None)
                if err:
                    print(f"  {status} {gw_host:40s} ({label:12s}) — {err}")
                else:
                    print(f"  {status} {gw_host:40s} ({label:12s}) — [{sys_list}]")

                if found:
                    print(f"\n  >>> Use RITHMIC_GATEWAY={gw_host}")
        else:
            print(f"\n  ✓ '{system}' is available")

    # ── Step 2: Try login on each infra type ──
    INFRA_TYPES = {
        1: "TICKER_PLANT",
        2: "ORDER_PLANT",
        3: "HISTORY_PLANT",
        4: "PNL_PLANT",
        5: "REPOSITORY_PLANT",
    }

    success_infra = None
    ticker_ws = None

    for infra_id, infra_name in INFRA_TYPES.items():
        print(f"\n[2/3] Login attempt: {infra_name} (infra_type={infra_id})...")
        try:
            ws = await websockets.connect(uri, ssl=ssl_ctx)
            msg = (
                _encode_field_varint(TEMPLATE_ID, TMPL_REQUEST_LOGIN)
                + _encode_field_string(TEMPLATE_VERSION, "3.9")
                + _encode_field_string(USER, user)
                + _encode_field_string(PASSWORD, password)
                + _encode_field_string(APP_NAME, "booksmart_test")
                + _encode_field_string(APP_VERSION, "1.0.0")
                + _encode_field_string(SYSTEM_NAME, system)
                + _encode_field_varint(INFRA_TYPE, infra_id)
            )
            await ws.send(frame(msg))

            raw = await ws.recv()
            payload = unframe(raw)
            fields = _decode_fields(payload)

            rp_codes = fields.get(RP_CODE, [])
            hb_interval = fields.get(HEARTBEAT_INTERVAL, [None])[0]
            uuid_val = fields.get(UNIQUE_USER_ID, [None])[0]
            now_utc = datetime.now(timezone.utc)
            now_local = now_utc.astimezone()

            ok = rp_codes and rp_codes[0] == "0"
            if ok:
                print(f"  ✓ {infra_name}: LOGIN OK (heartbeat={hb_interval}s)")
                if infra_id == 1:
                    success_infra = infra_name
                    ticker_ws = ws  # Keep open for market data test
                else:
                    await ws.close()
                if success_infra is None:
                    success_infra = infra_name
            else:
                code_str = ", ".join(str(c) for c in rp_codes)
                print(f"  ✗ {infra_name}: {code_str}")
                await ws.close()
            print(f"    unique_user_id={uuid_val!r}")
            print(
                f"    login_response_time={now_local.isoformat()} "
                f"({now_local.tzname()}) | {now_utc.isoformat()} UTC"
            )
        except Exception as e:
            print(f"  ✗ {infra_name}: ERROR — {e}")

    # ── Step 3: Fetch market data if TICKER_PLANT succeeded ──
    if ticker_ws:
        print("\n[3/3] Subscribing to market data (GCQ6:COMEX)...")
        # RequestMarketDataUpdate (request_market_data_update.proto): template_id=100,
        # symbol=110100, exchange=110101, request=100000 (1=SUBSCRIBE),
        # update_bits=154211 (3 = LAST_TRADE|BBO)
        REQUEST_MD_TMPL = 100
        SYMBOL = 110100
        EXCHANGE = 110101
        REQUEST = 100000
        UPDATE_BITS = 154211

        md_msg = (
            _encode_field_varint(TEMPLATE_ID, REQUEST_MD_TMPL)
            + _encode_field_string(SYMBOL, "GCQ6")
            + _encode_field_string(EXCHANGE, "COMEX")
            + _encode_field_varint(REQUEST, 1)  # SUBSCRIBE
            + _encode_field_varint(UPDATE_BITS, 3)  # LAST_TRADE | BBO
        )
        await ticker_ws.send(frame(md_msg))

        print("  Waiting for market data (10s timeout)...")
        tick_count = 0
        try:
            async with asyncio.timeout(10):
                while tick_count < 10:
                    raw = await ticker_ws.recv()
                    payload = unframe(raw)
                    fields = _decode_fields(payload)
                    tmpl = fields.get(TEMPLATE_ID, [None])[0]

                    # 150 = LastTrade, 151 = BestBidOffer, 101 = ResponseMarketDataUpdate
                    if tmpl == 150:
                        price = fields.get(100006, [None])[0]  # trade_price
                        size = fields.get(100178, [None])[0]  # trade_size
                        print(f"  TRADE: price={price}, size={size}")
                        tick_count += 1
                    elif tmpl == 151:
                        bid = fields.get(100022, [None])[0]  # bid_price
                        ask = fields.get(100025, [None])[0]  # ask_price
                        print(f"  BBO:   bid={bid}, ask={ask}")
                        tick_count += 1
                    elif tmpl == 101:
                        rp = fields.get(RP_CODE, [])
                        print(f"  Subscription response: rp_code={rp}")
                    else:
                        print(f"  (template_id={tmpl})")
        except asyncio.TimeoutError:
            if tick_count == 0:
                print("  ⚠ No market data received in 10s (market may be closed)")
            else:
                print(f"  Received {tick_count} ticks in 10s")
        finally:
            await ticker_ws.close()
    else:
        print("\n[3/3] Skipped — TICKER_PLANT login failed")

    # ── Summary ──
    print("\n" + "=" * 60)
    if success_infra:
        print(f"RESULT: ✓ Logged in successfully on: {success_infra}")
        if ticker_ws is None and success_infra != "TICKER_PLANT":
            print("  Note: TICKER_PLANT denied — API access may need to be enabled by Rithmic")
    else:
        print("RESULT: ✗ All infra types denied — contact rapi@rithmic.com to enable API access")
    print("=" * 60)

    return success_infra is not None


if __name__ == "__main__":
    result = asyncio.run(test_connection())
    sys.exit(0 if result else 1)
