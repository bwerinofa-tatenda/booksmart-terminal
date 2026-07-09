#!/usr/bin/env python3
"""Rithmic options probe — round 2: expiration-date variants.

Round 1 (test_rithmic_options_probe.py) proved the account CAN see OG options
(38k+ via SearchSymbols 109) and that template 105 rejects requests with
rp_code 1006 "expiration date field is missing". This round:

  1. SearchSymbols (109) for the front-month OG chain -> real expiration dates.
  2. GetInstrumentByUnderlying (102) retried WITH expiration_date in several
     formats and underlyings (GCQ6 / GC).
  3. MarketDataUpdateByUnderlying (105) retried WITH expiration_date; on a
     clean ack, listen for streaming option quotes.

Usage: same env vars as round 1.
"""

import asyncio
import os
import ssl
import sys
from collections import Counter
from datetime import datetime, timezone

from test_rithmic_options_probe import (
    APP_NAME,
    APP_VERSION,
    ASK_PRICE,
    BID_PRICE,
    EXCHANGE,
    EXPIRATION_DATE,
    INFRA_TYPE,
    INSTRUMENT_TYPE,
    ITYPE_FUTURE_OPTION,
    PASSWORD,
    PATTERN_CONTAINS,
    REQUEST,
    RP_CODE,
    RQ_HANDLER_RP_CODE,
    SEARCH_PATTERN,
    SEARCH_TEXT,
    SYMBOL,
    SYSTEM_NAME,
    TEMPLATE_ID,
    TEMPLATE_VERSION,
    TICKER_PLANT,
    TMPL_BBO,
    TMPL_GET_INSTRUMENT,
    TMPL_LAST_TRADE,
    TMPL_MD_BY_UNDERLYING,
    TMPL_MD_BY_UNDERLYING_RESP,
    TMPL_REQUEST_LOGIN,
    TMPL_RESP_INSTRUMENT,
    TMPL_RESP_INSTRUMENT_KEYS,
    TMPL_SEARCH_SYMBOLS,
    TMPL_SEARCH_SYMBOLS_RESP,
    TRADE_PRICE,
    TRADE_SIZE,
    UNDERLYING_SYMBOL,
    UNIQUE_USER_ID,
    UPDATE_BITS,
    USER,
    USER_MSG,
    _collect_responses,
    _decode_fields,
    _encode_field_string,
    _encode_field_varint,
    frame,
    unframe,
)

try:
    import websockets
except ImportError:
    print("ERROR: pip install websockets")
    sys.exit(1)


async def search_chain(ws, text: str, corr: str) -> list[dict]:
    req = (
        _encode_field_varint(TEMPLATE_ID, TMPL_SEARCH_SYMBOLS)
        + _encode_field_string(USER_MSG, corr)
        + _encode_field_string(SEARCH_TEXT, text)
        + _encode_field_varint(SEARCH_PATTERN, PATTERN_CONTAINS)
        + _encode_field_string(EXCHANGE, "COMEX")
        + _encode_field_varint(INSTRUMENT_TYPE, ITYPE_FUTURE_OPTION)
    )
    await ws.send(frame(req))
    frames, rp_codes, completed = await _collect_responses(ws, TMPL_SEARCH_SYMBOLS_RESP, corr, 25)
    hits = [
        {
            "symbol": f.get(SYMBOL, [None])[0],
            "expiry": f.get(EXPIRATION_DATE, [None])[0],
        }
        for f in frames
        if f.get(SYMBOL, [None])[0]
    ]
    print(f"  search {text!r}: {len(hits)} hits  rp={sorted(rp_codes)} completed={completed}")
    return hits


async def get_instrument(ws, underlying: str, exchange: str, expiration: str, tag: str) -> int:
    corr = f"gi2-{tag}"
    req = (
        _encode_field_varint(TEMPLATE_ID, TMPL_GET_INSTRUMENT)
        + _encode_field_string(USER_MSG, corr)
        + _encode_field_string(UNDERLYING_SYMBOL, underlying)
        + _encode_field_string(EXCHANGE, exchange)
    )
    if expiration:
        req += _encode_field_string(EXPIRATION_DATE, expiration)
    await ws.send(frame(req))

    instruments: list[str] = []
    rp_codes: set[str] = set()
    done = False
    try:
        async with asyncio.timeout(15):
            while not done:
                fields = _decode_fields(unframe(await ws.recv()))
                tmpl = fields.get(TEMPLATE_ID, [None])[0]
                if corr not in fields.get(USER_MSG, []):
                    continue
                for code in fields.get(RP_CODE, []) + fields.get(RQ_HANDLER_RP_CODE, []):
                    rp_codes.add(str(code))
                if tmpl == TMPL_RESP_INSTRUMENT:
                    sym = fields.get(SYMBOL, [None])[0]
                    if sym:
                        instruments.append(sym)
                elif tmpl == TMPL_RESP_INSTRUMENT_KEYS:
                    done = True
    except asyncio.TimeoutError:
        pass
    print(
        f"  102 underlying={underlying!r} exp={expiration!r} -> {len(instruments)} instruments"
        f"  rp={sorted(rp_codes) or ['(none)']} end={done}"
    )
    for s in instruments[:4]:
        print(f"      {s!r}")
    return len(instruments)


async def md_by_underlying(ws, underlying: str, exchange: str, expiration: str, listen_s: float):
    corr = f"mdu2-{expiration or 'none'}"
    req = (
        _encode_field_varint(TEMPLATE_ID, TMPL_MD_BY_UNDERLYING)
        + _encode_field_string(USER_MSG, corr)
        + _encode_field_string(UNDERLYING_SYMBOL, underlying)
        + _encode_field_string(EXCHANGE, exchange)
        + _encode_field_varint(REQUEST, 1)  # SUBSCRIBE
        + _encode_field_varint(UPDATE_BITS, 3)  # LAST_TRADE | BBO
    )
    if expiration:
        req += _encode_field_string(EXPIRATION_DATE, expiration)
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
                    if sym and sym != underlying:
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

    print(
        f"  105 underlying={underlying!r} exp={expiration!r} -> ack={sorted(ack_codes) or ['(none)']}"
        f"  streaming_symbols={len(symbols_seen)}"
    )
    for sym, count in symbols_seen.most_common(8):
        print(f"      {sym!r:18} {count:4d} msgs   {samples.get(sym, '')}")

    # Unsubscribe to leave the session clean.
    req = (
        _encode_field_varint(TEMPLATE_ID, TMPL_MD_BY_UNDERLYING)
        + _encode_field_string(UNDERLYING_SYMBOL, underlying)
        + _encode_field_string(EXCHANGE, exchange)
        + _encode_field_varint(REQUEST, 2)
        + _encode_field_varint(UPDATE_BITS, 3)
    )
    if expiration:
        req += _encode_field_string(EXPIRATION_DATE, expiration)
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
    print("RITHMIC OPTIONS PROBE ROUND 2 — expiration-date variants")
    print("=" * 64)
    print(f"  Gateway: {gateway}  Underlying: {underlying}:{exchange}")

    ssl_ctx = ssl.create_default_context()
    async with websockets.connect(uri, ssl=ssl_ctx) as ws:
        login = (
            _encode_field_varint(TEMPLATE_ID, TMPL_REQUEST_LOGIN)
            + _encode_field_string(TEMPLATE_VERSION, "3.9")
            + _encode_field_string(USER, user)
            + _encode_field_string(PASSWORD, password)
            + _encode_field_string(APP_NAME, "booksmart_probe2")
            + _encode_field_string(APP_VERSION, "1.0.0")
            + _encode_field_string(SYSTEM_NAME, system)
            + _encode_field_varint(INFRA_TYPE, TICKER_PLANT)
        )
        await ws.send(frame(login))
        fields = _decode_fields(unframe(await ws.recv()))
        rp = fields.get(RP_CODE, [])
        if not (rp and rp[0] == "0"):
            print(f"  LOGIN FAILED: rp_code={rp}")
            return False
        now_utc = datetime.now(timezone.utc)
        print(f"  LOGIN OK   unique_user_id={fields.get(UNIQUE_USER_ID, [None])[0]!r}")
        print(f"  login_time={now_utc.isoformat()} UTC")

        # 1. Real expirations for the front-month OG chain (e.g. OGQ6 ...).
        og_chain = "OG" + underlying[-2:]  # GCQ6 -> OGQ6
        print(f"\n[1] SearchSymbols for {og_chain!r} chain")
        hits = await search_chain(ws, og_chain, "chain")
        expiries = Counter(h["expiry"] for h in hits if h["expiry"])
        print(f"  expirations: {dict(expiries)}")
        for h in hits[:5]:
            print(f"      {h['symbol']!r}  exp={h['expiry']!r}")

        exp_dates = sorted(expiries)
        primary_exp = exp_dates[0] if exp_dates else ""

        # 2. GetInstrumentByUnderlying with expiration variants.
        print("\n[2] GetInstrumentByUnderlying (102) with expiration_date")
        total_102 = 0
        variants: list[tuple[str, str]] = []
        if primary_exp:
            variants += [
                (underlying, primary_exp),          # GCQ6 + YYYYMMDD
                (underlying, primary_exp[:6]),      # GCQ6 + YYYYMM
                ("GC", primary_exp),                # product root + YYYYMMDD
                ("GC", primary_exp[:6]),            # product root + YYYYMM
            ]
        for n, (und, exp) in enumerate(variants):
            total_102 += await get_instrument(ws, und, exchange, exp, str(n))

        # 3. MarketDataUpdateByUnderlying with expiration variants.
        print("\n[3] MarketDataUpdateByUnderlying (105) with expiration_date")
        streaming = 0
        md_variants: list[tuple[str, str]] = []
        if primary_exp:
            md_variants += [
                (underlying, primary_exp),
                (underlying, primary_exp[:6]),
                ("GC", primary_exp),
            ]
        for und, exp in md_variants:
            streaming = await md_by_underlying(ws, und, exchange, exp, 12.0)
            if streaming:
                break

        print("\n" + "=" * 64)
        print("SUMMARY")
        print("=" * 64)
        print(f"  {og_chain} chain instruments (109): {len(hits)}")
        print(f"  102-with-expiration instruments:  {total_102}")
        print(f"  105-with-expiration streaming:    {streaming}")
        return bool(hits)


if __name__ == "__main__":
    sys.exit(0 if asyncio.run(main()) else 1)
