#!/usr/bin/env python3
"""Rithmic WEEKLY gold options probe — pins weekly symbology before implementation.

Standalone (no bridge / NATS) — own TICKER_PLANT login, read-only market data.
Answers the five questions that gate the weekly-options sprint:

  1. weekly_product_codes  — which weekly gold option products COMEX lists
                             (template 111 + 109 evidence)
  2. weekly_root_grammar   — exact symbol/root layout per product
                             (e.g. "OG1M6 C4500": week digit / month code / year)
  3. search_terms          — which template-109 searches actually surface the
                             weeklies (bridge today: CONTAINS per OG contract code)
  4. underlying_rule       — which GC futures contract a weekly (root, expiry)
                             subscribes under in template 105 (live-flow proven)
  5. sample_expirations    — real YYYYMMDD per weekly root

Findings baked in from the first run (2026-06-04):
  - Weekly full-size gold products: OG1-OG5 (Fri), G1M-G5M (Mon), G1T-G5T (Tue),
    G1W-G5W (Wed), G1R-G5R (Thu). Micro weeklies (1FG/1MG/1WG...) and the L11+
    "COMEX Gold Short-Term Options" (dailies) are out of scope.
  - The prod bridge's CONTAINS searches on OGQ6/OGV6 surface ONLY products
    OG + 0OG ("TEST GOLD OPT") — the 294 product-rejected instruments in prod
    were test products, not weeklies. Weeklies need their own search terms.
  - A broad CONTAINS search on "OG" gets the session killed with 1011
    "permission denied" — searches must stay narrow (per product_code).

Writes the frozen contract to scripts/weekly_probe_results.json.

Usage:
    python scripts/test_rithmic_weekly_options_probe.py
"""

import asyncio
import json
import os
import ssl
import struct
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")
if not os.getenv("RITHMIC_USER"):
    # Root .env keeps creds blank; the deployed stack reads .env.prod.
    load_dotenv(Path(__file__).parent.parent / ".env.prod", override=True)

try:
    import websockets
except ImportError:
    print("ERROR: pip install websockets")
    sys.exit(1)


# ── Protobuf wire helpers (wire type 0 = varint, 1 = 64-bit, 2 = length-delim) ──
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
UNIQUE_USER_ID = 153428
USER_MSG = 132760

SYMBOL = 110100
EXCHANGE = 110101
SYMBOL_NAME = 100003
PRODUCT_CODE = 100749
INSTRUMENT_TYPE = 110116
EXPIRATION_DATE = 100067
UNDERLYING_SYMBOL = 101026
SEARCH_TEXT = 120008
SEARCH_PATTERN = 155008
REQUEST = 100000
UPDATE_BITS = 154211
TRADE_PRICE = 100006
TRADE_SIZE = 100178
BID_PRICE = 100022
ASK_PRICE = 100025
OPEN_INTEREST = 100064

TMPL_REQUEST_LOGIN = 10
TMPL_MD_BY_UNDERLYING = 105
TMPL_MD_BY_UNDERLYING_RESP = 106
TMPL_SEARCH_SYMBOLS = 109
TMPL_SEARCH_SYMBOLS_RESP = 110
TMPL_PRODUCT_CODES = 111
TMPL_PRODUCT_CODES_RESP = 112
TMPL_LAST_TRADE = 150
TMPL_BBO = 151
TMPL_OPTION_OI = 158

TICKER_PLANT = 1
PATTERN_EQUALS = 1
PATTERN_CONTAINS = 2
ITYPE_FUTURE_OPTION = 2
# LAST_TRADE | BBO | OPEN_INTEREST — same bits the bridge subscribes with.
WEEKLY_UPDATE_BITS = 1 | 2 | 2048

MONTH_CODES = {
    1: "F", 2: "G", 3: "H", 4: "J", 5: "K", 6: "M",
    7: "N", 8: "Q", 9: "U", 10: "V", 11: "X", 12: "Z",
}


def is_weekly_gold_product(name: str) -> bool:
    """Full-size GC weekly option products only (no micros, no dailies, no tests)."""
    n = name.upper()
    if "MICRO" in n:
        return False
    return n.startswith("COMEX GOLD WEEKLY") or n.startswith("GOLD WEEKLY")


async def _collect_responses(ws, resp_template: int, corr_id: str, budget_s: float = 25.0):
    """Collect streamed responses until the final frame (rp_code set) arrives."""
    frames: list[dict] = []
    rp_codes: set[str] = set()
    try:
        async with asyncio.timeout(budget_s):
            while True:
                fields = _decode_fields(unframe(await ws.recv()))
                tmpl = fields.get(TEMPLATE_ID, [None])[0]
                if tmpl != resp_template:
                    continue
                if corr_id and corr_id not in fields.get(USER_MSG, []):
                    continue
                for code in fields.get(RP_CODE, []) + fields.get(RQ_HANDLER_RP_CODE, []):
                    rp_codes.add(str(code))
                frames.append(fields)
                if fields.get(RP_CODE):
                    return frames, rp_codes, True
    except asyncio.TimeoutError:
        return frames, rp_codes, False


async def probe_product_codes(ws, exchange: str) -> dict[str, str]:
    """Q1 source: ProductCodes(111) — every product on the exchange, names included."""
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

    products: dict[str, str] = {}
    for f in frames:
        code = f.get(PRODUCT_CODE, [None])[0]
        name = f.get(SYMBOL_NAME, [None])[0]
        if code:
            products.setdefault(str(code), str(name or ""))
    weekly = {c: n for c, n in products.items() if is_weekly_gold_product(n)}
    print(f"  rp_codes={sorted(rp_codes) or ['(none)']} completed={completed}")
    print(f"  distinct products on {exchange}: {len(products)}; weekly gold: {len(weekly)}")
    for code in sorted(weekly):
        print(f"    {code!r:8} {weekly[code]!r}")
    return products


async def search(ws, corr: str, combo: dict) -> list[dict]:
    """One template-109 search; returns hit dicts."""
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
    frames, rp_codes, completed = await _collect_responses(
        ws, TMPL_SEARCH_SYMBOLS_RESP, corr, budget_s=30.0
    )
    hits = []
    for f in frames:
        sym = f.get(SYMBOL, [None])[0]
        if sym:
            hits.append(
                {
                    "symbol": str(sym),
                    "exchange": f.get(EXCHANGE, [None])[0],
                    "name": f.get(SYMBOL_NAME, [None])[0],
                    "product": f.get(PRODUCT_CODE, [None])[0],
                    "expiry": f.get(EXPIRATION_DATE, [None])[0],
                }
            )
    by_product = Counter(h["product"] for h in hits)
    print(
        f"  [{corr}] text={combo['text']!r} product_code={combo.get('product_code')!r}"
        f" -> {len(hits)} hits, products={dict(by_product)},"
        f" rp={sorted(rp_codes) or ['(none)']} completed={completed}"
    )
    return hits


async def probe_md_by_underlying(
    ws, corr: str, underlying: str, exchange: str, expiration: str, listen_s: float
) -> dict:
    """Q4 source: 105 trial — does (underlying, expiration) stream this chain?"""
    req = (
        _encode_field_varint(TEMPLATE_ID, TMPL_MD_BY_UNDERLYING)
        + _encode_field_string(USER_MSG, corr)
        + _encode_field_string(UNDERLYING_SYMBOL, underlying)
        + _encode_field_string(EXCHANGE, exchange)
        + _encode_field_string(EXPIRATION_DATE, expiration)
        + _encode_field_varint(REQUEST, 1)  # SUBSCRIBE
        + _encode_field_varint(UPDATE_BITS, WEEKLY_UPDATE_BITS)
    )
    await ws.send(frame(req))

    ack_codes: set[str] = set()
    symbols_seen: Counter = Counter()
    tmpl_seen: Counter = Counter()
    samples: dict[str, str] = {}
    try:
        async with asyncio.timeout(listen_s):
            while True:
                fields = _decode_fields(unframe(await ws.recv()))
                tmpl = fields.get(TEMPLATE_ID, [None])[0]
                if tmpl == TMPL_MD_BY_UNDERLYING_RESP:
                    for code in fields.get(RP_CODE, []) + fields.get(RQ_HANDLER_RP_CODE, []):
                        ack_codes.add(str(code))
                elif tmpl in (TMPL_LAST_TRADE, TMPL_BBO, TMPL_OPTION_OI):
                    sym = fields.get(SYMBOL, [None])[0]
                    if sym:
                        tmpl_seen[tmpl] += 1
                        symbols_seen[sym] += 1
                        if sym not in samples and tmpl == TMPL_BBO:
                            bid = fields.get(BID_PRICE, [None])[0]
                            ask = fields.get(ASK_PRICE, [None])[0]
                            samples[sym] = f"BBO bid={bid} ask={ask}"
                        elif tmpl == TMPL_OPTION_OI:
                            oi = fields.get(OPEN_INTEREST, [None])[0]
                            samples.setdefault(sym, f"OI={oi}")
    except asyncio.TimeoutError:
        pass

    # Unsubscribe — leave the session clean before the next trial.
    req = (
        _encode_field_varint(TEMPLATE_ID, TMPL_MD_BY_UNDERLYING)
        + _encode_field_string(UNDERLYING_SYMBOL, underlying)
        + _encode_field_string(EXCHANGE, exchange)
        + _encode_field_string(EXPIRATION_DATE, expiration)
        + _encode_field_varint(REQUEST, 2)  # UNSUBSCRIBE
        + _encode_field_varint(UPDATE_BITS, WEEKLY_UPDATE_BITS)
    )
    await ws.send(frame(req))
    await asyncio.sleep(0.5)

    roots = Counter(s.split(" ")[0] for s in symbols_seen)
    result = {
        "underlying": underlying,
        "expiration": expiration,
        "ack_rp_codes": sorted(ack_codes),
        "distinct_symbols": len(symbols_seen),
        "msgs_by_template": {str(k): v for k, v in tmpl_seen.items()},
        "roots_streaming": dict(roots),
        "samples": dict(list(samples.items())[:5]),
    }
    print(
        f"  105 {underlying}/{expiration}: ack={result['ack_rp_codes'] or ['(none)']} "
        f"symbols={len(symbols_seen)} roots={dict(roots)} tmpl={result['msgs_by_template']}"
    )
    for sym, desc in list(samples.items())[:3]:
        print(f"      {sym!r:16} {desc}")
    return result


def derive_grammar(root: str, product: str, expirations: list[str]) -> dict:
    """Q2: check root == product + month_code + year_digit against real expiries."""
    info: dict = {"root": root, "product": product, "expirations": sorted(set(expirations))}
    if root.startswith(product) and len(root) == len(product) + 2:
        info["month_code"] = root[-2]
        info["year_digit"] = root[-1]
        checks = []
        for exp in info["expirations"]:
            try:
                d = datetime.strptime(exp[:8], "%Y%m%d")
                checks.append(MONTH_CODES[d.month] == root[-2] and str(d.year % 10) == root[-1])
            except (ValueError, KeyError):
                checks.append(False)
        info["grammar_ok"] = bool(checks) and all(checks)
    else:
        info["grammar_ok"] = False
        info["note"] = "root is not product+month+year — inspect samples"
    return info


async def main() -> bool:
    gateway = os.getenv("RITHMIC_GATEWAY") or "rprotocol-za.rithmic.com"
    port = int(os.getenv("RITHMIC_PORT") or "443")
    system = os.getenv("RITHMIC_SYSTEM") or "Rithmic Paper Trading"
    user = os.getenv("RITHMIC_USER", "")
    password = os.getenv("RITHMIC_PASSWORD", "")
    exchange = os.getenv("RITHMIC_OPTIONS_EXCHANGE") or "COMEX"
    uri = f"wss://{gateway}:{port}/"

    today = datetime.now(timezone.utc).strftime("%Y%m%d")
    results: dict = {"probe_time_utc": datetime.now(timezone.utc).isoformat()}

    print("=" * 64)
    print("RITHMIC WEEKLY GOLD OPTIONS PROBE (111 / 109 / 105)")
    print("=" * 64)
    print(f"  Gateway: {gateway}:{port}  System: {system}  User: {user}")

    ssl_ctx = ssl.create_default_context()
    login_payload = (
        _encode_field_varint(TEMPLATE_ID, TMPL_REQUEST_LOGIN)
        + _encode_field_string(TEMPLATE_VERSION, "3.9")
        + _encode_field_string(USER, user)
        + _encode_field_string(PASSWORD, password)
        + _encode_field_string(APP_NAME, "booksmart_weekly_probe")
        + _encode_field_string(APP_VERSION, "1.0.0")
        + _encode_field_string(SYSTEM_NAME, system)
        + _encode_field_varint(INFRA_TYPE, TICKER_PLANT)
    )

    async def connect_and_login():
        w = await websockets.connect(uri, ssl=ssl_ctx, max_size=2**24)
        await w.send(frame(login_payload))
        fields = _decode_fields(unframe(await w.recv()))
        rp = fields.get(RP_CODE, [])
        if not (rp and rp[0] == "0"):
            raise RuntimeError(f"login failed: rp_code={rp}")
        print(f"  LOGIN OK unique_user_id={fields.get(UNIQUE_USER_ID, [None])[0]!r}")
        return w

    ws = await connect_and_login()

    async def run_op(op):
        """Run one wire operation; reconnect (with backoff) if the session is killed.

        The gateway kills the session every ~3-4 heavy operations (and instantly
        on a by-underlying subscription the prod bridge already holds).
        """
        nonlocal ws
        last_exc: Exception | None = None
        for attempt in (1, 2, 3):
            try:
                return await op(ws)
            except websockets.exceptions.ConnectionClosed as e:
                last_exc = e
                print(f"  ! connection lost ({e}) — reconnecting in 8s")
                await asyncio.sleep(8)
                ws = await connect_and_login()
        raise RuntimeError(f"operation failed despite reconnects: {last_exc}")

    # ── A. Product codes: find every weekly gold option product ──
    products = await run_op(lambda w: probe_product_codes(w, exchange))
    weekly_products = {c: n for c, n in products.items() if is_weekly_gold_product(n)}
    results["weekly_products"] = weekly_products
    results["short_term_products_noted"] = sorted(
        c for c, n in products.items() if n.upper().startswith("COMEX GOLD SHORT-TERM")
    )
    results["test_products_excluded"] = sorted(
        c for c, n in products.items() if n.upper().startswith("TEST GOLD")
    )

    # ── B. Searches: replicate the bridge, then one narrow search per product ──
    print("\n" + "=" * 64)
    print("PROBE B: SearchSymbols (109) — search-term strategies")
    print("=" * 64)
    all_hits: list[dict] = []
    search_terms: dict[str, dict] = {}

    combos: list[tuple[str, dict]] = [
        # What the prod bridge runs today (CONTAINS per OG contract code).
        ("bridge:OGQ6", {"text": "OGQ6", "exchange": exchange,
                         "instrument_type": ITYPE_FUTURE_OPTION}),
        ("bridge:OGV6", {"text": "OGV6", "exchange": exchange,
                         "instrument_type": ITYPE_FUTURE_OPTION}),
    ]
    # NOTE: a broad CONTAINS "OG" search kills the session (1011 permission
    # denied) — keep every weekly search narrowed by product_code.
    for code in sorted(weekly_products):
        combos.append(
            (
                f"product:{code}",
                {
                    "text": code,
                    "exchange": exchange,
                    "product_code": code,
                    "instrument_type": ITYPE_FUTURE_OPTION,
                },
            )
        )

    for n, (label, combo) in enumerate(combos):
        hits = await run_op(lambda w, c=combo, i=n: search(w, f"ss-{i}", c))
        all_hits.extend(hits)
        search_terms[label] = dict(Counter(h["product"] for h in hits))

    results["search_terms"] = search_terms

    # ── Group: weekly product -> root -> expirations/samples ──
    by_root: dict[str, dict] = {}
    for h in all_hits:
        if str(h["product"]) not in weekly_products:
            continue  # OG monthly + 0OG test products are not weekly evidence
        root = h["symbol"].split(" ")[0]
        entry = by_root.setdefault(
            root, {"product": str(h["product"]), "expirations": [], "samples": []}
        )
        if h["expiry"]:
            entry["expirations"].append(str(h["expiry"]))
        if len(entry["samples"]) < 3 and h["symbol"] not in entry["samples"]:
            entry["samples"].append(h["symbol"])

    results["weekly_product_codes"] = sorted({e["product"] for e in by_root.values()})

    print("\n  Weekly roots discovered (product, expirations, samples):")
    grammar: dict[str, dict] = {}
    for root, entry in sorted(by_root.items()):
        grammar[root] = derive_grammar(root, entry["product"], entry["expirations"])
        grammar[root]["samples"] = entry["samples"]
        print(
            f"    {root!r:8} prod={entry['product']!r:6} "
            f"exp={sorted(set(entry['expirations']))} "
            f"grammar_ok={grammar[root]['grammar_ok']} samples={entry['samples'][:2]}"
        )
    results["weekly_root_grammar"] = grammar
    results["sample_expirations"] = {r: g["expirations"] for r, g in grammar.items()}

    # Freeze A+B results now so a probe-C failure cannot lose them.
    out_path = Path(__file__).parent / "weekly_probe_results.json"
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")

    # ── C. Underlying rule: 105 trials ──
    print("\n" + "=" * 64)
    print("PROBE C: MarketDataUpdateByUnderlying (105) — underlying rule")
    print("=" * 64)

    # Monthly control first — proves the harness + market hour are live.
    # NON-FATAL: the prod bridge already holds this exact by-underlying
    # subscription; a duplicate from a second session may be killed with 1011.
    print("  control (monthly OG under GCQ6, exp 20260728):")
    try:
        control = await run_op(
            lambda w: probe_md_by_underlying(w, "ctl-1", "GCQ6", exchange, "20260728", 6.0)
        )
    except RuntimeError as e:
        control = {"error": str(e)}
        print(f"  control FAILED (non-fatal — likely duplicate of prod's sub): {e}")
    results["monthly_control"] = control

    # Nearest-expiry root per weekly product family; trial the 3 nearest families.
    family_nearest: dict[str, tuple[str, str]] = {}
    for root, g in grammar.items():
        future_exps = [e for e in g["expirations"] if e >= today]
        if not future_exps:
            continue
        nearest = min(future_exps)
        prod = g["product"]
        if prod not in family_nearest or nearest < family_nearest[prod][0]:
            family_nearest[prod] = (nearest, root)
    trials_order = sorted(family_nearest.values())[:3]
    print(f"  nearest weekly (expiry, root) per family, trialing: {trials_order}")

    underlying_rule: dict[str, dict] = {}
    winning: str | None = None
    for i, (expiry, root) in enumerate(trials_order):
        candidates = [winning] if winning else []
        for c in ("GCM6", "GCN6", "GCQ6"):
            if c not in candidates:
                candidates.append(c)
        trials = []
        print(f"  weekly root {root!r} expiry {expiry}:")
        for j, cand in enumerate(candidates):
            try:
                trial = await run_op(
                    lambda w, cd=cand, ex=expiry, ii=i, jj=j: probe_md_by_underlying(
                        w, f"wk-{ii}-{jj}", cd, exchange, ex, 8.0
                    )
                )
            except RuntimeError as e:
                trial = {
                    "underlying": cand,
                    "expiration": expiry,
                    "distinct_symbols": 0,
                    "error": str(e),
                }
                print(f"  trial {cand}/{expiry} FAILED: {e}")
            trials.append(trial)
            if trial["distinct_symbols"] > 0 and winning:
                break  # later roots: confirming the winning candidate is enough
        streamers = [t["underlying"] for t in trials if t["distinct_symbols"] > 0]
        if streamers and not winning:
            winning = streamers[0]
        underlying_rule[root] = {
            "expiration": expiry,
            "streaming_underlyings": streamers,
            "trials": trials,
        }
    results["underlying_rule"] = underlying_rule

    # ── Freeze + summary ──
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")

    print("\n" + "=" * 64)
    print("SUMMARY (frozen to scripts/weekly_probe_results.json)")
    print("=" * 64)
    print(f"  weekly_product_codes: {results['weekly_product_codes']}")
    print(f"  weekly roots:         {sorted(grammar)}")
    ok_terms = sorted(
        k for k, v in search_terms.items() if any(p in weekly_products for p in v)
    )
    print(f"  search terms hitting weeklies: {ok_terms}")
    for root, rule in underlying_rule.items():
        print(
            f"  underlying_rule[{root}]: streams under {rule['streaming_underlyings']} "
            f"(expiry {rule['expiration']})"
        )
    ok = bool(results["weekly_product_codes"]) and any(
        r["streaming_underlyings"] for r in underlying_rule.values()
    )
    print(f"  VERDICT: {'weekly symbology PINNED' if ok else 'INCOMPLETE — inspect output'}")
    await ws.close()
    return ok


if __name__ == "__main__":
    sys.exit(0 if asyncio.run(main()) else 1)
