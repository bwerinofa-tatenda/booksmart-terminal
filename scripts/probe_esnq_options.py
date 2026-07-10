#!/usr/bin/env python3
"""ES/NQ CME options symbology + entitlement probe.

Reuses the standalone Ticker-Plant probe machinery from
``scripts/test_rithmic_options_probe.py`` (own websocket login — does NOT touch
the bridge/NATS), pointed at CME ES/NQ options-on-futures. Discovers the option
product-code / root families and confirms market-data entitlement, so WP8 can
replace the DRAFT ES/NQ symbology grammar objects with real values.

Run AFTER stopping the Rithmic bridge container (frees the Ticker-Plant session):
    docker stop booksmart-rithmic-bridge-1
    python scripts/probe_esnq_options.py
    docker start booksmart-rithmic-bridge-1     # ALWAYS restart

Credentials from Projects/booksmart/.env.prod.
"""

import asyncio
import importlib.util
import json
import os
import ssl
import sys
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

_HERE = Path(__file__).resolve().parent
_PROBE_PATH = _HERE / "test_rithmic_options_probe.py"
_PROD_ENV = Path(r"C:/Users/Tatenda Bwerinofa/Projects/booksmart/.env.prod")
_OUT = Path(r"C:/Users/TATEND~1/AppData/Local/Temp/claude/C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal/d7dbed1f-805a-42eb-bc65-7f0cecd00051/scratchpad/esnq_probe_results.json")

# Import the probe helpers as a module (its top-level load_dotenv targets a creds-less
# .env; we override with prod creds right after so os.getenv resolves correctly).
_spec = importlib.util.spec_from_file_location("rithmic_probe", _PROBE_PATH)
probe = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(probe)
load_dotenv(_PROD_ENV, override=True)


async def run_product(ws, label: str, underlying: str, exchange: str, search_texts: list[str]) -> dict:
    print("\n" + "#" * 68, flush=True)
    print(f"# {label}  underlying={underlying}:{exchange}", flush=True)
    print("#" * 68, flush=True)
    combos = [{"text": t, "exchange": exchange, "instrument_type": probe.ITYPE_FUTURE_OPTION} for t in search_texts]
    hits = await probe.probe_search_symbols(ws, combos)
    print(f"\n=== GetInstrumentByUnderlying {underlying}:{exchange} ===", flush=True)
    n_instr = await probe.probe_get_instrument(ws, underlying, exchange, "base")
    streaming = await probe.probe_md_by_underlying(ws, underlying, exchange, listen_s=8)
    return {
        "underlying": underlying,
        "exchange": exchange,
        "search_hits": hits,
        "instruments_discovered": n_instr,
        "streaming_symbols": streaming,
        "entitled": bool(hits or n_instr or streaming),
    }


async def main() -> bool:
    delay = int(os.getenv("PROBE_LOGIN_DELAY", "0"))
    if delay:
        print(f"waiting {delay}s for Rithmic to release the prior bridge session...", flush=True)
        await asyncio.sleep(delay)
    gateway = os.getenv("RITHMIC_GATEWAY") or "rprotocol-za.rithmic.com"
    port = int(os.getenv("RITHMIC_PORT") or "443")
    system = os.getenv("RITHMIC_SYSTEM") or "Rithmic Paper Trading"
    user = os.getenv("RITHMIC_USER", "")
    password = os.getenv("RITHMIC_PASSWORD", "")
    uri = f"wss://{gateway}:{port}/"

    print("=" * 68)
    print("ES/NQ CME OPTIONS SYMBOLOGY + ENTITLEMENT PROBE")
    print("=" * 68)
    print(f"  Gateway: {gateway}:{port}   System: {system}   User: {user}")
    if not user or not password:
        print("  ERROR: RITHMIC_USER/PASSWORD not set (check .env.prod).")
        return False

    import websockets

    ssl_ctx = ssl.create_default_context()
    results: dict = {"probe_time_utc": datetime.now(timezone.utc).isoformat(), "system": system, "products": {}}

    async with websockets.connect(uri, ssl=ssl_ctx) as ws:
        login = (
            probe._encode_field_varint(probe.TEMPLATE_ID, probe.TMPL_REQUEST_LOGIN)
            + probe._encode_field_string(probe.TEMPLATE_VERSION, "3.9")
            + probe._encode_field_string(probe.USER, user)
            + probe._encode_field_string(probe.PASSWORD, password)
            + probe._encode_field_string(probe.APP_NAME, "booksmart_probe")
            + probe._encode_field_string(probe.APP_VERSION, "1.0.0")
            + probe._encode_field_string(probe.SYSTEM_NAME, system)
            + probe._encode_field_varint(probe.INFRA_TYPE, probe.TICKER_PLANT)
        )
        await ws.send(probe.frame(login))
        print("  login sent; awaiting response (20s cap)...", flush=True)
        async with asyncio.timeout(20):
            fields = probe._decode_fields(probe.unframe(await ws.recv()))
        rp = fields.get(probe.RP_CODE, [])
        if not (rp and rp[0] == "0"):
            print(f"  LOGIN FAILED: rp_code={rp}")
            results["login_failed"] = rp
            _OUT.write_text(json.dumps(results, indent=2), encoding="utf-8")
            return False
        print("  LOGIN OK")

        results["products"]["ES"] = await run_product(ws, "ES", os.getenv("ES_UNDERLYING", "ESU6"), "CME", ["ES", "EW", "E1", "E2", "E3", "E4"])
        results["products"]["NQ"] = await run_product(ws, "NQ", os.getenv("NQ_UNDERLYING", "NQU6"), "CME", ["NQ", "QN"])

    _OUT.parent.mkdir(parents=True, exist_ok=True)
    _OUT.write_text(json.dumps(results, indent=2, default=str), encoding="utf-8")
    print("\n" + "=" * 68)
    print("SUMMARY")
    print("=" * 68)
    for k, v in results["products"].items():
        roots = sorted({h.get("product") for h in v["search_hits"] if h.get("product")})
        print(f"  {k}: entitled={v['entitled']}  hits={len(v['search_hits'])}  "
              f"streaming={v['streaming_symbols']}  distinct_roots={len(roots)}")
    print(f"  -> results written to {_OUT}")
    return any(v["entitled"] for v in results["products"].values())


async def _guarded() -> bool:
    try:
        return await asyncio.wait_for(main(), timeout=180)
    except (asyncio.TimeoutError, TimeoutError):
        print("PROBE TIMEOUT (180s) — aborting", flush=True)
        return False
    except Exception as e:  # noqa: BLE001
        print(f"PROBE ERROR: {type(e).__name__}: {str(e)[:160]}", flush=True)
        return False


if __name__ == "__main__":
    sys.exit(0 if asyncio.run(_guarded()) else 1)
