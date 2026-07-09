#!/usr/bin/env python3
"""Rithmic options probe — round 3: do OG option LAST-TRADE prints flow?

Round 2 proved MarketDataUpdateByUnderlying (105) + expiration_date streams the
full OGQ6 BBO chain. This round subscribes the same way and listens longer,
tallying template 150 (LastTrade) separately from 151 (BBO) to answer the
options-suite Phase 2 gating question: is the account entitled to OG option
trade prints?

Usage: same env vars as round 1/2. LISTEN_SECONDS overrides the 90s default.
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
    EXCHANGE,
    EXPIRATION_DATE,
    INFRA_TYPE,
    PASSWORD,
    REQUEST,
    RP_CODE,
    RQ_HANDLER_RP_CODE,
    SYMBOL,
    SYSTEM_NAME,
    TEMPLATE_ID,
    TEMPLATE_VERSION,
    TICKER_PLANT,
    TMPL_BBO,
    TMPL_LAST_TRADE,
    TMPL_MD_BY_UNDERLYING,
    TMPL_MD_BY_UNDERLYING_RESP,
    TMPL_REQUEST_LOGIN,
    TRADE_PRICE,
    TRADE_SIZE,
    UNDERLYING_SYMBOL,
    UNIQUE_USER_ID,
    UPDATE_BITS,
    USER,
    USER_MSG,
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

AGGRESSOR = 112003  # last_trade.proto aggressor TransactionType (1=buy, 2=sell)
OPEN_INTEREST = 100064  # open_interest.proto open_interest (dedicated OI template)
UPDATE_BITS_VALUE = 3 | 2048  # LAST_TRADE | BBO | OPEN_INTEREST
_HANDLED_TEMPLATES = {TMPL_MD_BY_UNDERLYING_RESP, TMPL_BBO, TMPL_LAST_TRADE}


async def main() -> bool:
    gateway = os.getenv("RITHMIC_GATEWAY") or "rprotocol-za.rithmic.com"
    port = int(os.getenv("RITHMIC_PORT") or "443")
    system = os.getenv("RITHMIC_SYSTEM") or "Rithmic Paper Trading"
    user = os.getenv("RITHMIC_USER", "")
    password = os.getenv("RITHMIC_PASSWORD", "")
    underlying = os.getenv("RITHMIC_OPTIONS_UNDERLYING_CONTRACT") or "GCQ6"
    exchange = os.getenv("RITHMIC_OPTIONS_EXCHANGE") or "COMEX"
    expiration = os.getenv("RITHMIC_OPTIONS_EXPIRATION") or "20260728"
    listen_s = float(os.getenv("LISTEN_SECONDS") or "90")
    uri = f"wss://{gateway}:{port}/"

    print("=" * 64)
    print("RITHMIC OG OPTION TRADE-PRINT PROBE (105 subscribe, tally 150 vs 151)")
    print("=" * 64)
    print(f"  Gateway: {gateway}  Underlying: {underlying}:{exchange} exp={expiration}")
    print(f"  Listening {listen_s:.0f}s for trade prints...")

    ssl_ctx = ssl.create_default_context()
    async with websockets.connect(uri, ssl=ssl_ctx) as ws:
        login = (
            _encode_field_varint(TEMPLATE_ID, TMPL_REQUEST_LOGIN)
            + _encode_field_string(TEMPLATE_VERSION, "3.9")
            + _encode_field_string(USER, user)
            + _encode_field_string(PASSWORD, password)
            + _encode_field_string(APP_NAME, "booksmart_probe3")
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
        print(f"  LOGIN OK   unique_user_id={fields.get(UNIQUE_USER_ID, [None])[0]!r}")
        print(f"  login_time={datetime.now(timezone.utc).isoformat()} UTC")

        req = (
            _encode_field_varint(TEMPLATE_ID, TMPL_MD_BY_UNDERLYING)
            + _encode_field_string(USER_MSG, "trades-1")
            + _encode_field_string(UNDERLYING_SYMBOL, underlying)
            + _encode_field_string(EXCHANGE, exchange)
            + _encode_field_string(EXPIRATION_DATE, expiration)
            + _encode_field_varint(REQUEST, 1)  # SUBSCRIBE
            + _encode_field_varint(UPDATE_BITS, UPDATE_BITS_VALUE)  # LAST_TRADE | BBO | OPEN_INTEREST
        )
        await ws.send(frame(req))

        ack_codes: set[str] = set()
        bbo_count = 0
        bbo_symbols: set[str] = set()
        trades: list[tuple[str, object, object, object]] = []
        oi_values: list[tuple[object, str, object]] = []  # (template_id, symbol, open_interest)
        other_templates: Counter = Counter()
        other_samples: dict[object, dict] = {}
        try:
            async with asyncio.timeout(listen_s):
                while True:
                    fields = _decode_fields(unframe(await ws.recv()))
                    tmpl = fields.get(TEMPLATE_ID, [None])[0]
                    oi = fields.get(OPEN_INTEREST, [None])[0]
                    if oi is not None:
                        sym = fields.get(SYMBOL, [None])[0]
                        oi_values.append((tmpl, str(sym), oi))
                        if len(oi_values) <= 20:
                            print(f"  OPEN_INTEREST  tmpl={tmpl} {sym!r}  oi={oi}")
                    if tmpl == TMPL_MD_BY_UNDERLYING_RESP:
                        for c in fields.get(RP_CODE, []) + fields.get(RQ_HANDLER_RP_CODE, []):
                            ack_codes.add(str(c))
                    elif tmpl == TMPL_BBO:
                        sym = fields.get(SYMBOL, [None])[0]
                        if sym and sym != underlying:
                            bbo_count += 1
                            bbo_symbols.add(sym)
                    elif tmpl == TMPL_LAST_TRADE:
                        sym = fields.get(SYMBOL, [None])[0]
                        if sym and sym != underlying:
                            trades.append(
                                (
                                    sym,
                                    fields.get(TRADE_PRICE, [None])[0],
                                    fields.get(TRADE_SIZE, [None])[0],
                                    fields.get(AGGRESSOR, [None])[0],
                                )
                            )
                            print(
                                f"  TRADE  {sym!r}  px={trades[-1][1]} sz={trades[-1][2]} "
                                f"aggressor={trades[-1][3]}"
                            )
                    elif tmpl not in _HANDLED_TEMPLATES:
                        other_templates[tmpl] += 1
                        if tmpl not in other_samples:
                            # First few decoded fields so we can identify the OI carrier.
                            other_samples[tmpl] = dict(list(fields.items())[:8])
                            print(
                                f"  OTHER TEMPLATE {tmpl}  first_fields="
                                f"{other_samples[tmpl]}"
                            )
        except asyncio.TimeoutError:
            pass

        # Unsubscribe.
        req = (
            _encode_field_varint(TEMPLATE_ID, TMPL_MD_BY_UNDERLYING)
            + _encode_field_string(UNDERLYING_SYMBOL, underlying)
            + _encode_field_string(EXCHANGE, exchange)
            + _encode_field_string(EXPIRATION_DATE, expiration)
            + _encode_field_varint(REQUEST, 2)
            + _encode_field_varint(UPDATE_BITS, UPDATE_BITS_VALUE)
        )
        await ws.send(frame(req))

        print("\n" + "=" * 64)
        print("SUMMARY")
        print("=" * 64)
        print(f"  subscribe ack rp_codes: {sorted(ack_codes) or ['(none)']}")
        print(f"  BBO frames: {bbo_count} across {len(bbo_symbols)} symbols")
        print(f"  TRADE frames (150): {len(trades)}")
        if trades:
            by_sym = Counter(t[0] for t in trades)
            print(f"  trades by symbol: {dict(by_sym.most_common(10))}")
            print("  >>> OG option last-trade prints ARE flowing — Phase 2 unblocked.")
        else:
            print(
                "  >>> No option trade prints in the window. Either none traded "
                "(plausible for OG in a short window) or trades are not entitled — "
                "re-run with LISTEN_SECONDS=600 during the US session to be sure."
            )

        print(f"  OPEN_INTEREST frames: {len(oi_values)}")
        if oi_values:
            by_tmpl = Counter(o[0] for o in oi_values)
            print(f"  OI by carrier template_id: {dict(by_tmpl)}")
            print(f"  OI samples: {oi_values[:10]}")
            print("  >>> OPEN INTEREST IS FLOWING - wire OI through (update_bits=2051).")
        else:
            print(
                "  >>> No open_interest values arrived (field 100064 never present). "
                "Skip OI wiring; GEX volume fallback covers it."
            )
        if other_templates:
            print(f"  unhandled template ids seen: {dict(other_templates)}")
        return True


if __name__ == "__main__":
    sys.exit(0 if asyncio.run(main()) else 1)
