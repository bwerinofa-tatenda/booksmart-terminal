#!/usr/bin/env python3
"""Phase 0 spike: probe Rithmic HISTORY_PLANT data availability + depth (read-only).

Answers, for the configured futures symbol:
  1. Which data types HISTORY_PLANT serves (time bars / tick bars / volume profile).
  2. How far back each goes (oldest available bar via direction=FIRST).
  3. 16h minute-bar coverage (the OHLCV bars sprint Phase-0 gate).
  4. Whether single trades (1-tick bars) carry aggressor info (bid/ask volume).
  5. Whether expired/older contracts are still queryable.
  6. (optional) Whether live minute-bar updates stream via template 200.

No subscriptions are left open and nothing is written anywhere — read-only probes,
one fresh WSS connection per probe (mirrors HistoryPlantClient.cs one-shot pattern).

Usage:
    python scripts/probe_history_depth.py [--symbol GCQ6] [--exchange COMEX]
        [--extra-symbols GCM6,GCZ5] [--lookback-hours 16] [--skip-live]
"""

import argparse
import asyncio
import os
import ssl
import struct
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).parent.parent
load_dotenv(ROOT / ".env")
if not os.getenv("RITHMIC_USER"):
    # Root .env keeps Rithmic creds empty; fall back to .env.prod values.
    load_dotenv(ROOT / ".env.prod", override=True)

try:
    import websockets
except ImportError:
    print("ERROR: pip install websockets")
    sys.exit(1)

# ---------------------------------------------------------------------------
# Protobuf helpers (hand-encoded, same approach as test_rithmic_connection.py)
# ---------------------------------------------------------------------------


def _encode_varint(value: int) -> bytes:
    parts = []
    while value > 0x7F:
        parts.append((value & 0x7F) | 0x80)
        value >>= 7
    parts.append(value & 0x7F)
    return bytes(parts)


def _field_varint(field_number: int, value: int) -> bytes:
    return _encode_varint((field_number << 3) | 0) + _encode_varint(value)


def _field_string(field_number: int, value: str) -> bytes:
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
    """Decode protobuf message into {field_number: [values]}."""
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


def _unpack_varint_list(values: list) -> list[int]:
    """Repeated int32 may arrive packed (bytes) or as individual varints."""
    out: list[int] = []
    for v in values:
        if isinstance(v, int):
            out.append(v)
        elif isinstance(v, (bytes, bytearray)):
            pos = 0
            while pos < len(v):
                item, pos = _decode_varint(v, pos)
                out.append(item)
        elif isinstance(v, str):
            raw = v.encode("utf-8", errors="surrogateescape")
            pos = 0
            while pos < len(raw):
                item, pos = _decode_varint(raw, pos)
                out.append(item)
    return out


def frame(payload: bytes) -> bytes:
    return struct.pack(">I", len(payload)) + payload


def unframe_all(raw: bytes) -> list[bytes]:
    """A WS message holds one length-prefixed proto today; parse defensively for N."""
    payloads = []
    pos = 0
    while pos + 4 <= len(raw):
        (length,) = struct.unpack_from(">I", raw, pos)
        payloads.append(raw[pos + 4 : pos + 4 + length])
        pos += 4 + length
    return payloads


# ---------------------------------------------------------------------------
# Shared Rithmic field registry + templates
# ---------------------------------------------------------------------------
TEMPLATE_ID = 154467
TEMPLATE_VERSION = 153634
USER_MSG = 132760
RQ_HANDLER_RP_CODE = 132764
RP_CODE = 132766
SYSTEM_NAME = 153628
INFRA_TYPE = 153621
USER = 131003
PASSWORD = 130004
APP_NAME = 130002
APP_VERSION = 131803
HEARTBEAT_INTERVAL = 153633
SYMBOL = 110100
EXCHANGE = 110101
REQUEST = 100000  # 1=SUBSCRIBE, 2=UNSUBSCRIBE (update templates)
BAR_TYPE = 119200
BAR_TYPE_PERIOD = 119112
BAR_SUB_TYPE = 119208
BAR_TYPE_SPECIFIER = 148162
START_INDEX = 153002
FINISH_INDEX = 153003
USER_MAX_COUNT = 154020
DIRECTION = 149253  # FIRST=1, LAST=2
TIME_ORDER = 149307  # FORWARDS=1, BACKWARDS=2
MARKER = 119100
TB_NUM_TRADES = 119109
TB_VOLUME = 119110
TB_BID_VOL = 119117
TB_ASK_VOL = 119118
OPEN_PRICE = 100019
CLOSE_PRICE = 100021
HIGH_PRICE = 100012
LOW_PRICE = 100013
TK_NUM_TRADES = 119204
TK_VOLUME = 119205
TK_BID_VOL = 119213
TK_ASK_VOL = 119214
DATA_BAR_SSBOE = 119202
DATA_BAR_USECS = 119203
HB_SSBOE = 150100
HB_USECS = 150101

TMPL_LOGIN_REQ = 10
TMPL_LOGIN_RESP = 11
TMPL_HB_REQ = 18
TMPL_HB_RESP = 19
TMPL_REJECT = 75
TMPL_FORCED_LOGOUT = 77
TMPL_TIME_BAR_UPDATE = 200  # live subscribe (speculative — proto not vendored)
TMPL_TIME_BAR_UPDATE_RESP = 201
TMPL_TIME_BAR_REPLAY = 202
TMPL_TIME_BAR_REPLAY_RESP = 203
TMPL_TICK_BAR_REPLAY = 206
TMPL_TICK_BAR_REPLAY_RESP = 207
TMPL_VP_MINUTE_BARS = 208  # speculative — proto not vendored
TMPL_VP_MINUTE_BARS_RESP = 209
TMPL_TIME_BAR_LIVE = 250

EPOCH_2015 = 1420070400  # 2015-01-01 UTC: "as old as it gets" probe start

FIELD_NAMES = {
    TEMPLATE_ID: "template_id", USER_MSG: "user_msg", RP_CODE: "rp_code",
    RQ_HANDLER_RP_CODE: "rq_handler_rp_code", 132758: "request_key",
    SYMBOL: "symbol", EXCHANGE: "exchange", BAR_TYPE: "bar_type",
    BAR_TYPE_PERIOD: "period", MARKER: "marker",
    TB_NUM_TRADES: "num_trades", TB_VOLUME: "volume",
    TB_BID_VOL: "bid_volume", TB_ASK_VOL: "ask_volume",
    OPEN_PRICE: "open", CLOSE_PRICE: "close", HIGH_PRICE: "high", LOW_PRICE: "low",
    100070: "settlement", TK_NUM_TRADES: "tk_num_trades", TK_VOLUME: "tk_volume",
    TK_BID_VOL: "tk_bid_volume", TK_ASK_VOL: "tk_ask_volume",
    DATA_BAR_SSBOE: "data_bar_ssboe", DATA_BAR_USECS: "data_bar_usecs",
    BAR_TYPE_SPECIFIER: "type_specifier", BAR_SUB_TYPE: "sub_type",
    HB_SSBOE: "ssboe", HB_USECS: "usecs",
}


def named(fields: dict) -> dict:
    return {FIELD_NAMES.get(k, k): v for k, v in fields.items()}


def fmt_ts(ssboe: int) -> str:
    return datetime.fromtimestamp(ssboe, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


# ---------------------------------------------------------------------------
# Connection / replay plumbing
# ---------------------------------------------------------------------------


class _Done(Exception):
    pass


async def hp_login(cfg: dict, infra_type: int = 3):
    """Fresh WSS connection logged into HISTORY_PLANT (infra 3)."""
    ws = await websockets.connect(cfg["uri"], ssl=cfg["ssl_ctx"], max_size=None)
    msg = (
        _field_varint(TEMPLATE_ID, TMPL_LOGIN_REQ)
        + _field_string(TEMPLATE_VERSION, "3.9")
        + _field_string(USER, cfg["user"])
        + _field_string(PASSWORD, cfg["password"])
        + _field_string(APP_NAME, "booksmart_probe")
        + _field_string(APP_VERSION, "1.0.0")
        + _field_string(SYSTEM_NAME, cfg["system"])
        + _field_varint(INFRA_TYPE, infra_type)
    )
    await ws.send(frame(msg))
    async with asyncio.timeout(15):
        while True:
            for payload in unframe_all(await ws.recv()):
                f = _decode_fields(payload)
                if f.get(TEMPLATE_ID, [None])[0] != TMPL_LOGIN_RESP:
                    continue
                rp = [str(c) for c in f.get(RP_CODE, [])]
                if not rp or rp[0] != "0":
                    await ws.close()
                    raise RuntimeError(f"login failed: rp={rp} msg={f.get(USER_MSG)}")
                return ws, f.get(HEARTBEAT_INTERVAL, [None])[0]


def _bar_from_time(f: dict) -> dict | None:
    if CLOSE_PRICE not in f or MARKER not in f:
        return None
    return {
        "ssboe": f[MARKER][0],
        "open": f.get(OPEN_PRICE, [None])[0],
        "high": f.get(HIGH_PRICE, [None])[0],
        "low": f.get(LOW_PRICE, [None])[0],
        "close": f[CLOSE_PRICE][0],
        "volume": f.get(TB_VOLUME, [0])[0],
        "bid_volume": f.get(TB_BID_VOL, [0])[0],
        "ask_volume": f.get(TB_ASK_VOL, [0])[0],
        "num_trades": f.get(TB_NUM_TRADES, [0])[0],
    }


def _bar_from_tick(f: dict) -> dict | None:
    if CLOSE_PRICE not in f:
        return None
    ssboes = _unpack_varint_list(f.get(DATA_BAR_SSBOE, []))
    if not ssboes:
        return None
    return {
        "ssboe": ssboes[0],
        "open": f.get(OPEN_PRICE, [None])[0],
        "high": f.get(HIGH_PRICE, [None])[0],
        "low": f.get(LOW_PRICE, [None])[0],
        "close": f[CLOSE_PRICE][0],
        "volume": f.get(TK_VOLUME, [0])[0],
        "bid_volume": f.get(TK_BID_VOL, [0])[0],
        "ask_volume": f.get(TK_ASK_VOL, [0])[0],
        "num_trades": f.get(TK_NUM_TRADES, [0])[0],
    }


async def run_replay(cfg, request: bytes, expected_tmpl: int, kind: str,
                     cap: int = 5000, timeout_s: float = 60.0):
    """One-shot: login, send request, drain bars until terminator/cap/timeout.

    Returns (bars, error, raw_first_responses). Terminator semantics mirror
    HistoryPlantClient.cs: a response with NO rq_handler_rp_code but WITH rp_code
    ends the stream; non-"0" codes anywhere are errors.
    """
    bars: list[dict] = []
    raws: list[dict] = []
    error: str | None = None
    ws = None
    try:
        ws, _ = await hp_login(cfg)
        await ws.send(frame(request))
        async with asyncio.timeout(timeout_s):
            while True:
                for payload in unframe_all(await ws.recv()):
                    f = _decode_fields(payload)
                    tmpl = f.get(TEMPLATE_ID, [None])[0]
                    if tmpl == TMPL_HB_REQ:
                        hb = _field_varint(TEMPLATE_ID, TMPL_HB_RESP)
                        for fld in (HB_SSBOE, HB_USECS):
                            if fld in f:
                                hb += _field_varint(fld, f[fld][0])
                        await ws.send(frame(hb))
                        continue
                    if tmpl == TMPL_HB_RESP:
                        continue
                    if tmpl == TMPL_REJECT:
                        error = f"REJECT: user_msg={f.get(USER_MSG)} rp={f.get(RP_CODE)}"
                        raise _Done
                    if tmpl == TMPL_FORCED_LOGOUT:
                        error = "forced_logout"
                        raise _Done
                    if tmpl != expected_tmpl:
                        continue
                    if len(raws) < 3:
                        raws.append(named(f))
                    rqh = [str(c) for c in f.get(RQ_HANDLER_RP_CODE, [])]
                    if rqh and any(c not in ("", "0") for c in rqh):
                        error = f"rq_handler_rp_code={rqh} user_msg={f.get(USER_MSG)}"
                        raise _Done
                    bar = _bar_from_time(f) if kind == "time" else (
                        _bar_from_tick(f) if kind == "tick" else None)
                    if bar:
                        bars.append(bar)
                    if not rqh and f.get(RP_CODE):
                        rp = [str(c) for c in f[RP_CODE]]
                        if any(c not in ("", "0") for c in rp):
                            error = f"rp_code={rp} user_msg={f.get(USER_MSG)}"
                        raise _Done
                    if len(bars) >= cap:
                        error = f"cap {cap} reached (aborted drain)"
                        raise _Done
    except _Done:
        pass
    except TimeoutError:
        error = error or f"timeout after {timeout_s:.0f}s"
    except Exception as e:  # connection/login errors
        error = error or f"{type(e).__name__}: {e}"
    finally:
        if ws is not None:
            try:
                await ws.close()
            except Exception:
                pass
    return bars, error, raws


# ---------------------------------------------------------------------------
# Request builders
# ---------------------------------------------------------------------------


def time_bar_req(sym, exch, bar_type, period, start, finish, max_count=None, oldest=False):
    msg = (
        _field_varint(TEMPLATE_ID, TMPL_TIME_BAR_REPLAY)
        + _field_string(SYMBOL, sym)
        + _field_string(EXCHANGE, exch)
        + _field_varint(BAR_TYPE, bar_type)
        + _field_varint(BAR_TYPE_PERIOD, period)
        + _field_varint(START_INDEX, start)
        + _field_varint(FINISH_INDEX, finish)
    )
    if max_count:
        msg += _field_varint(USER_MAX_COUNT, max_count)
    if oldest:
        msg += _field_varint(DIRECTION, 1) + _field_varint(TIME_ORDER, 1)  # FIRST, FORWARDS
    return msg


def tick_bar_req(sym, exch, specifier, start, finish, max_count=None, oldest=False):
    msg = (
        _field_varint(TEMPLATE_ID, TMPL_TICK_BAR_REPLAY)
        + _field_string(SYMBOL, sym)
        + _field_string(EXCHANGE, exch)
        + _field_varint(BAR_TYPE, 1)  # TICK_BAR
        + _field_varint(BAR_SUB_TYPE, 1)  # REGULAR
        + _field_string(BAR_TYPE_SPECIFIER, specifier)
        + _field_varint(START_INDEX, start)
        + _field_varint(FINISH_INDEX, finish)
    )
    if max_count:
        msg += _field_varint(USER_MAX_COUNT, max_count)
    if oldest:
        msg += _field_varint(DIRECTION, 1) + _field_varint(TIME_ORDER, 1)
    return msg


def vp_minute_req(sym, exch, period, start, finish, max_count):
    return (
        _field_varint(TEMPLATE_ID, TMPL_VP_MINUTE_BARS)
        + _field_string(SYMBOL, sym)
        + _field_string(EXCHANGE, exch)
        + _field_varint(BAR_TYPE_PERIOD, period)
        + _field_varint(START_INDEX, start)
        + _field_varint(FINISH_INDEX, finish)
        + _field_varint(USER_MAX_COUNT, max_count)
    )


# ---------------------------------------------------------------------------
# Probes
# ---------------------------------------------------------------------------

BAR_TYPE_NAMES = {1: "SECOND", 2: "MINUTE", 3: "DAILY", 4: "WEEKLY"}


def show_oldest(label: str, bars: list[dict], error: str | None, now: int, daily=False):
    print(f"\n--- Oldest available: {label} ---")
    if error and not bars:
        print(f"  ERROR: {error}")
        return None
    if not bars:
        print("  (no bars returned)")
        return None
    oldest = bars[0]["ssboe"]
    days = (now - oldest) / 86400.0
    print(f"  oldest bar: {fmt_ts(oldest)} UTC  ({days:,.1f} days back)")
    for b in bars[:3]:
        print(f"    {fmt_ts(b['ssboe'])}  O={b['open']} H={b['high']} L={b['low']} "
              f"C={b['close']} vol={b['volume']} trades={b['num_trades']}")
    if error:
        print(f"  note: {error}")
    return oldest


async def probe_oldest_time_bars(cfg, sym, exch, now, results):
    for bar_type in (2, 1, 3, 4):  # MINUTE first (the one that gates the sprint)
        name = BAR_TYPE_NAMES[bar_type]
        bars, error, _ = await run_replay(
            cfg, time_bar_req(sym, exch, bar_type, 1, EPOCH_2015, now, max_count=5,
                              oldest=True),
            TMPL_TIME_BAR_REPLAY_RESP, "time", cap=50, timeout_s=30)
        oldest = show_oldest(f"{sym} {name} bars", bars, error, now)
        results[f"{name.lower()}_oldest"] = oldest


async def probe_minute_coverage(cfg, sym, exch, now, lookback_hours, results):
    start = now - lookback_hours * 3600
    print(f"\n--- {lookback_hours}h MINUTE coverage: {sym} "
          f"[{fmt_ts(start)} .. {fmt_ts(now)} UTC] ---")
    t0 = time.monotonic()
    bars, error, _ = await run_replay(
        cfg, time_bar_req(sym, exch, 2, 1, start, now),
        TMPL_TIME_BAR_REPLAY_RESP, "time", cap=lookback_hours * 60 + 120, timeout_s=120)
    elapsed = time.monotonic() - t0
    if error and not bars:
        print(f"  ERROR: {error}")
        return
    markers = sorted({b["ssboe"] for b in bars})
    expected = lookback_hours * 60
    print(f"  bars: {len(bars)} (distinct minutes: {len(markers)}) "
          f"in {elapsed:.1f}s  -> {len(markers) / expected * 100:.1f}% of {expected} "
          f"wall-clock minutes")
    if markers:
        print(f"  first: {fmt_ts(markers[0])}  last: {fmt_ts(markers[-1])} "
              f"(last-bar age: {(now - markers[-1]) / 60:.1f} min)")
        gaps = [(a, b) for a, b in zip(markers, markers[1:], strict=False) if b - a > 120]
        if gaps:
            print(f"  gaps >2min: {len(gaps)} (largest first)")
            for a, b in sorted(gaps, key=lambda g: g[1] - g[0], reverse=True)[:6]:
                print(f"    {fmt_ts(a)} -> {fmt_ts(b)}  ({(b - a) / 60:.0f} min)")
        else:
            print("  gaps >2min: none")
        vol = sum(b["volume"] for b in bars)
        bid = sum(b["bid_volume"] for b in bars)
        ask = sum(b["ask_volume"] for b in bars)
        print(f"  volume: total={vol:,} bid_volume={bid:,} ask_volume={ask:,} "
              f"(bid+ask covers {((bid + ask) / vol * 100) if vol else 0:.1f}% of volume)")
        b = bars[-1]
        print(f"  sample last bar: {fmt_ts(b['ssboe'])} O={b['open']} H={b['high']} "
              f"L={b['low']} C={b['close']} vol={b['volume']} trades={b['num_trades']}")
    if error:
        print(f"  note: {error}")
    results["coverage_pct"] = round(len(markers) / expected * 100, 1)
    results["coverage_bars"] = len(markers)


async def probe_recent_seconds(cfg, sym, exch, now):
    print(f"\n--- Recent SECOND bars: {sym} last 10 min ---")
    bars, error, _ = await run_replay(
        cfg, time_bar_req(sym, exch, 1, 1, now - 600, now),
        TMPL_TIME_BAR_REPLAY_RESP, "time", cap=1200, timeout_s=30)
    if error and not bars:
        print(f"  ERROR: {error}")
        return
    print(f"  bars: {len(bars)} / 600 possible seconds (zero-trade seconds emit no bar)")
    if error:
        print(f"  note: {error}")


async def probe_trades(cfg, sym, exch, now):
    print(f"\n--- Single trades (TICK bars, 1 trade/bar): {sym} last 5 min ---")
    bars, error, _ = await run_replay(
        cfg, tick_bar_req(sym, exch, "1", now - 300, now),
        TMPL_TICK_BAR_REPLAY_RESP, "tick", cap=8000, timeout_s=60)
    if error and not bars:
        print(f"  ERROR: {error}")
        return
    print(f"  trades: {len(bars)}")
    for b in bars[:5]:
        side = "BUY " if b["ask_volume"] else ("SELL" if b["bid_volume"] else "?   ")
        print(f"    {fmt_ts(b['ssboe'])}  price={b['close']} size={b['volume']} "
              f"aggressor={side} (bid_vol={b['bid_volume']} ask_vol={b['ask_volume']})")
    if bars:
        tagged = sum(1 for b in bars if b["bid_volume"] or b["ask_volume"])
        print(f"  aggressor-tagged: {tagged}/{len(bars)} "
              f"({tagged / len(bars) * 100:.1f}%)")
    if error:
        print(f"  note: {error}")


async def probe_oldest_trades(cfg, sym, exch, now):
    print(f"\n--- Oldest available: {sym} TICK bars (1 trade/bar) ---")
    bars, error, _ = await run_replay(
        cfg, tick_bar_req(sym, exch, "1", EPOCH_2015, now, max_count=5, oldest=True),
        TMPL_TICK_BAR_REPLAY_RESP, "tick", cap=50, timeout_s=30)
    if error and not bars:
        print(f"  ERROR: {error}")
        return
    if bars:
        oldest = bars[0]["ssboe"]
        print(f"  oldest trade: {fmt_ts(oldest)} UTC  ({(now - oldest) / 86400.0:,.1f} days back)")
    else:
        print("  (no bars returned)")
    if error:
        print(f"  note: {error}")


async def probe_volume_profile(cfg, sym, exch, now):
    print(f"\n--- Volume-profile minute bars (template {TMPL_VP_MINUTE_BARS}, speculative) ---")
    bars, error, raws = await run_replay(
        cfg, vp_minute_req(sym, exch, 1, now - 7200, now, 200),
        TMPL_VP_MINUTE_BARS_RESP, "raw", cap=300, timeout_s=15)
    if raws:
        print(f"  responses received; first (decoded): {raws[0]}")
    if error:
        print(f"  result: {error}")
    elif not raws:
        print("  result: no response before terminator/timeout")


async def probe_live_bars(cfg, sym, exch, wait_s=80):
    """Subscribe to live minute-bar updates (template 200) and wait for one close."""
    print(f"\n--- LIVE minute-bar updates (template {TMPL_TIME_BAR_UPDATE}, speculative): "
          f"waiting up to {wait_s}s for a bar close ---")
    ws = None
    got_ack = False
    got_bars = []
    try:
        ws, _ = await hp_login(cfg)
        sub = (
            _field_varint(TEMPLATE_ID, TMPL_TIME_BAR_UPDATE)
            + _field_string(SYMBOL, sym)
            + _field_string(EXCHANGE, exch)
            + _field_varint(REQUEST, 1)  # SUBSCRIBE
            + _field_varint(BAR_TYPE, 2)  # MINUTE
            + _field_varint(BAR_TYPE_PERIOD, 1)
        )
        await ws.send(frame(sub))
        deadline = time.monotonic() + wait_s
        last_hb = time.monotonic()
        while time.monotonic() < deadline:
            if time.monotonic() - last_hb > 30:
                await ws.send(frame(_field_varint(TEMPLATE_ID, TMPL_HB_REQ)))
                last_hb = time.monotonic()
            try:
                raw = await asyncio.wait_for(ws.recv(), timeout=5)
            except asyncio.TimeoutError:
                continue
            for payload in unframe_all(raw):
                f = _decode_fields(payload)
                tmpl = f.get(TEMPLATE_ID, [None])[0]
                if tmpl == TMPL_HB_REQ:
                    hb = _field_varint(TEMPLATE_ID, TMPL_HB_RESP)
                    await ws.send(frame(hb))
                elif tmpl == TMPL_TIME_BAR_UPDATE_RESP:
                    got_ack = True
                    rp = f.get(RP_CODE, [])
                    print(f"  subscribe ack: rp_code={rp} user_msg={f.get(USER_MSG)}")
                    if rp and str(rp[0]) not in ("", "0"):
                        return
                elif tmpl == TMPL_REJECT:
                    print(f"  REJECT: {f.get(USER_MSG)}")
                    return
                elif tmpl == TMPL_TIME_BAR_LIVE:
                    arrival = time.time()
                    marker = f.get(MARKER, [None])[0]
                    got_bars.append((marker, arrival))
                    into = (arrival - marker) if marker else -1.0
                    print(f"  [{fmt_ts(int(arrival))}] frame marker={fmt_ts(marker) if marker else '?'}"
                          f" (+{into:.1f}s into bar) close={f.get(CLOSE_PRICE, [None])[0]}"
                          f" vol={f.get(TB_VOLUME, [0])[0]} trades={f.get(TB_NUM_TRADES, [0])[0]}")
        if not got_ack and not got_bars:
            print("  no ack and no bars — template 200 likely not supported as guessed")
        elif not got_bars:
            print("  ack OK but no bar closed within the wait window")
        else:
            by_marker: dict[int, int] = {}
            for marker, _ in got_bars:
                by_marker[marker] = by_marker.get(marker, 0) + 1
            print(f"  frames: {len(got_bars)} across {len(by_marker)} distinct bar epoch(s);"
                  f" frames-per-bar: {sorted(by_marker.values(), reverse=True)}")
            if any(c > 1 for c in by_marker.values()):
                print("  CADENCE: IN-PROGRESS STREAMING (multiple frames per bar epoch)")
            else:
                offs = [a - (m + 60) for m, a in got_bars if m]
                avg = sum(offs) / len(offs) if offs else 0.0
                print(f"  CADENCE: CLOSE-ONLY (one frame per bar epoch;"
                      f" arrival avg {avg:+.1f}s after bar close)")
        # best-effort unsubscribe
        unsub = (
            _field_varint(TEMPLATE_ID, TMPL_TIME_BAR_UPDATE)
            + _field_string(SYMBOL, sym)
            + _field_string(EXCHANGE, exch)
            + _field_varint(REQUEST, 2)
            + _field_varint(BAR_TYPE, 2)
            + _field_varint(BAR_TYPE_PERIOD, 1)
        )
        await ws.send(frame(unsub))
    except Exception as e:
        print(f"  ERROR: {type(e).__name__}: {e}")
    finally:
        if ws is not None:
            try:
                await ws.close()
            except Exception:
                pass


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


async def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--symbol", default="GCQ6")
    ap.add_argument("--exchange", default="COMEX")
    ap.add_argument("--extra-symbols", default="GCM6,GCZ5",
                    help="comma-separated extra symbols for minute-depth probes")
    ap.add_argument("--lookback-hours", type=int, default=16)
    ap.add_argument("--skip-live", action="store_true",
                    help="skip the ~80s live time-bar-update probe")
    ap.add_argument("--live-only", action="store_true",
                    help="run only the live time-bar-update probe (cadence check)")
    ap.add_argument("--live-wait", type=int, default=80,
                    help="seconds to observe live bar frames")
    args = ap.parse_args()

    gateway = os.getenv("RITHMIC_GATEWAY", "rprotocol-za.rithmic.com")
    if gateway.startswith("wss://"):
        gateway = gateway.removeprefix("wss://").split(":")[0]
    cfg = {
        "uri": f"wss://{gateway}:{os.getenv('RITHMIC_PORT', '443')}/",
        "user": os.getenv("RITHMIC_USER", ""),
        "password": os.getenv("RITHMIC_PASSWORD", ""),
        "system": os.getenv("RITHMIC_SYSTEM", "Rithmic Paper Trading"),
        "ssl_ctx": ssl.create_default_context(),
    }
    now = int(time.time())
    sym, exch = args.symbol, args.exchange

    print("=" * 72)
    print("RITHMIC HISTORY_PLANT DEPTH / AVAILABILITY PROBE (read-only)")
    print("=" * 72)
    print(f"  gateway: {cfg['uri']}   system: {cfg['system']}   user: {cfg['user']}")
    print(f"  symbol:  {sym}:{exch}   now: {fmt_ts(now)} UTC")

    results: dict = {}

    if args.live_only:
        await probe_live_bars(cfg, sym, exch, wait_s=args.live_wait)
        return

    # 1. Oldest available bar per time-bar type (direction=FIRST, max 5)
    await probe_oldest_time_bars(cfg, sym, exch, now, results)

    # 2. Oldest single trade (tick bar, 1 trade/bar)
    await probe_oldest_trades(cfg, sym, exch, now)

    # 3. The sprint Phase-0 gate: 16h minute coverage
    await probe_minute_coverage(cfg, sym, exch, now, args.lookback_hours, results)

    # 4. Recent second bars + recent trades (aggressor check)
    await probe_recent_seconds(cfg, sym, exch, now)
    await probe_trades(cfg, sym, exch, now)

    # 5. Other contracts' minute depth (longer-listed / expired)
    for extra in [s.strip() for s in args.extra_symbols.split(",") if s.strip()]:
        bars, error, _ = await run_replay(
            cfg, time_bar_req(extra, exch, 2, 1, EPOCH_2015, now, max_count=5,
                              oldest=True),
            TMPL_TIME_BAR_REPLAY_RESP, "time", cap=50, timeout_s=30)
        show_oldest(f"{extra} MINUTE bars", bars, error, now)

    # 6. Speculative: volume-profile minute bars + live bar updates
    await probe_volume_profile(cfg, sym, exch, now)
    if not args.skip_live:
        await probe_live_bars(cfg, sym, exch, wait_s=args.live_wait)

    print("\n" + "=" * 72)
    print("SUMMARY")
    print("=" * 72)
    for key in ("minute_oldest", "second_oldest", "daily_oldest", "weekly_oldest"):
        v = results.get(key)
        label = key.replace("_oldest", "").upper()
        if v:
            print(f"  {label:7s} bars back to {fmt_ts(v)} UTC ({(now - v) / 86400.0:,.0f} days)")
        else:
            print(f"  {label:7s} bars: unavailable / no data")
    cov = results.get("coverage_pct")
    if cov is not None:
        print(f"  {args.lookback_hours}h minute coverage: {results['coverage_bars']} bars "
              f"= {cov}% of wall-clock minutes (CME daily break accounts for ~60)")
    print("  NOT served by HISTORY_PLANT (no request templates exist): "
          "MBP depth, MBO order-by-order, BBO/quote history.")
    print("  Trades ARE reconstructable as 1-tick bars with bid/ask aggressor volume.")


if __name__ == "__main__":
    asyncio.run(main())
