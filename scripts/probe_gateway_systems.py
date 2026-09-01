"""Ask each Rithmic gateway which SYSTEMS it serves, with no credential.

R|Protocol answers RequestRithmicSystemInfo (template 16) on a temporary
connection sent BEFORE login, so this probe presents no user, no password and
no certificate of ours. It is a diagnostic instrument, not a data path: the
step past it needs a login, and that belongs to the C# bridge. See D489, and
the sysinfo block in RithmicConnection.ConnectAndAuthenticateAsync.

scripts/probe_gateway_rtt.py cannot answer this. It sends no Rithmic protocol,
so it ranks gateways on a TLS handshake, and a gateway that does not serve our
system cannot serve us however fast it answers.

Usage:
    python scripts/probe_gateway_systems.py [host ...] [--expect NAME]
"""

from __future__ import annotations

import asyncio
import ssl
import struct
import sys

from websockets.asyncio.client import connect

# Field NUMBERS from Proto/{request,response}_rithmic_system_info.proto. Note
# template_id is field 154467 carrying the VALUE 16; the two are unrelated.
TEMPLATE_ID_FIELD = 154467
USER_MSG_FIELD = 132760
RP_CODE_FIELD = 132766
SYSTEM_NAME_FIELD = 153628

SYSTEM_INFO_TEMPLATE = 16

GATEWAYS = [
    "rprotocol-nyc.rithmic.com",
    "rprotocol-za.rithmic.com",
    "rprotocol-sg.rithmic.com",
    "rprotocol-ie.rithmic.com",
]

# RithmicConfig.cs SystemName default. Not a secret and not read from .env.
DEFAULT_EXPECT = "Rithmic Paper Trading"

PORT = 443
TIMEOUT = 15.0


def _varint(value: int) -> bytes:
    out = bytearray()
    while True:
        byte = value & 0x7F
        value >>= 7
        if value:
            out.append(byte | 0x80)
        else:
            out.append(byte)
            return bytes(out)


def _read_varint(buf: bytes, index: int) -> tuple[int, int]:
    shift = 0
    value = 0
    while True:
        byte = buf[index]
        index += 1
        value |= (byte & 0x7F) << shift
        if not byte & 0x80:
            return value, index
        shift += 7


def _tag(field: int, wire: int) -> bytes:
    return _varint((field << 3) | wire)


def build_request() -> bytes:
    """Encode RequestRithmicSystemInfo{template_id=16, user_msg="system_info"}."""
    msg = b"system_info"
    return (
        _tag(TEMPLATE_ID_FIELD, 0)
        + _varint(SYSTEM_INFO_TEMPLATE)
        + _tag(USER_MSG_FIELD, 2)
        + _varint(len(msg))
        + msg
    )


def decode_fields(payload: bytes) -> dict[int, list]:
    """Split a protobuf payload into {field_number: [raw values]}."""
    fields: dict[int, list] = {}
    index = 0
    while index < len(payload):
        key, index = _read_varint(payload, index)
        field, wire = key >> 3, key & 7
        if wire == 0:
            value, index = _read_varint(payload, index)
        elif wire == 2:
            length, index = _read_varint(payload, index)
            value = payload[index : index + length]
            index += length
        elif wire == 1:
            value, index = payload[index : index + 8], index + 8
        elif wire == 5:
            value, index = payload[index : index + 4], index + 4
        else:
            raise ValueError(f"unsupported wire type {wire} on field {field}")
        fields.setdefault(field, []).append(value)
    return fields


async def query(host: str) -> dict:
    uri = f"wss://{host}:{PORT}/"
    body = build_request()
    async with connect(uri, ssl=ssl.create_default_context(), open_timeout=TIMEOUT) as ws:
        await ws.send(struct.pack(">I", len(body)) + body)
        raw = await asyncio.wait_for(ws.recv(), TIMEOUT)

    if isinstance(raw, str):
        raise ValueError("expected a binary frame, got text")
    if len(raw) < 4:
        raise ValueError(f"frame too short: {len(raw)} bytes")

    fields = decode_fields(raw[4:])
    return {
        "systems": [v.decode("utf-8", "replace") for v in fields.get(SYSTEM_NAME_FIELD, [])],
        "rp_code": [v.decode("utf-8", "replace") for v in fields.get(RP_CODE_FIELD, [])],
    }


async def main(hosts: list[str], expect: str) -> int:
    answered = 0
    for host in hosts:
        print(f"\n=== {host} ===")
        try:
            result = await query(host)
        except ssl.SSLError as exc:
            print(f"  TLS FAILED: {exc}")
            continue
        except Exception as exc:
            print(f"  FAILED: {type(exc).__name__}: {exc}")
            continue

        answered += 1
        systems = result["systems"]
        print(f"  rp_code: {', '.join(result['rp_code']) or '(none)'}")
        print(f"  systems ({len(systems)}):")
        for name in systems:
            print(f"    {name}")
        hit = "YES" if expect in systems else "NO"
        print(f"  serves {expect!r}: {hit}")
        near = [s for s in systems if expect.lower() in s.lower() and s != expect]
        if near:
            print(f"  related names: {', '.join(near)}")

    print(f"\n{answered}/{len(hosts)} gateway(s) answered.")
    return 0 if answered else 1


if __name__ == "__main__":
    argv = sys.argv[1:]
    expect = DEFAULT_EXPECT
    if "--expect" in argv:
        pos = argv.index("--expect")
        expect = argv[pos + 1]
        argv = argv[:pos] + argv[pos + 2 :]
    sys.exit(asyncio.run(main(argv or GATEWAYS, expect)))
