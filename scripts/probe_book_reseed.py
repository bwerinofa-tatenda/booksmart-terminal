"""C2, the deciding measurement: does a genuine unsubscribe/resubscribe re-image?

Part C assumes that dropping a subscription and asking again returns a fresh
SNAPSHOT_IMAGE. The 2026-08-12 attempt got no image, but every unsubscribe in it
was rejected for a missing update_bits, so nothing dropped; cef154e fixed that.

Two legs, not the same measurement. Leg 1 reseeds a symbol the bridge does not
hold, so image #1 is the POSITIVE CONTROL without which an absent image #2 is
uninterpretable; leg 2 reseeds one it holds, and image #2 IS the datum. The
probe aborts on an already-publishing symbol, which would destroy the control.
RUN C2 STEP 5's PRE-FLIGHT FIRST: every product must report a non-blank
instrument_root, because _futures_symbol_in_scope (recorder/capture.py) disables
the scope filter when it is empty. Cost, C-D6/M11's reseed-for-both-legs
rationale, C-D4's retry and the stop at C3: tasks/book-persistence-plan.md.
"""
import argparse
import asyncio
import json
import os
import sys
import time

import msgpack
import nats

# nats://localhost:4222 from the host. Set NATS_URL=nats://nats:4222 to run
# inside the compose network, the same route probe_mbp_snapshot_depth.py
# documents for a stale Docker Desktop port proxy.
NATS_URL = os.environ.get("NATS_URL", "nats://localhost:4222")

_SNAPSHOT_IMAGE = 3


def probe_symbol_is_safe(symbol: str) -> bool:
    """Whether this symbol is one C2 may reseed.

    C-D6 rests on the M prefix and nothing else: the ES and NQ recorders admit
    a symbol only when it starts with their root (capture.py:208), and neither
    "MESU6" nor "MNQU6" starts with "ES", "NQ" or "GC". That is also what keeps
    the reseed off a product, since the bridge keys on the symbol string.

    Deliberately not case-folded. Rithmic symbols are upper case, so a lower
    case argument is a mistake somewhere upstream, and refusing is the safe
    direction for a guard whose false negative costs a product's feed.
    """
    return symbol.startswith("M")


def at(d, i):
    """MessagePack-CSharp serialises a [Key(n)] type as an ARRAY: index == key."""
    return d[i] if isinstance(d, list) and 0 <= i < len(d) else None


def pairs(d, pk, sk):
    """(price, size) pairs from a price/size array pair."""
    p = at(d, pk) or []
    s = at(d, sk) or []
    return [(p[i], s[i]) for i in range(min(len(p), len(s)))]


def book_geometry(bid_pairs, ask_pairs) -> dict:
    """Level counts and price ranges for one image.

    A size of 0 is a delete rather than a level (study section 35.5), so it is
    not counted and does not widen the range. A side with nothing on it reports
    a count of 0 and a range of None; the absent-image case reaches here too,
    and a crash there would read as the probe failing rather than as the book
    being empty.
    """
    out = {}
    for side, levels in (("bid", bid_pairs), ("ask", ask_pairs)):
        prices = [p for p, s in levels if p and s]
        out[f"{side}_levels"] = len(prices)
        out[f"{side}_range"] = (min(prices), max(prices)) if prices else None
    return out


def _parse_args(argv):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--symbol", default="MESU6")
    ap.add_argument("--exchange", default="CME")
    ap.add_argument("--delay-ms", type=int, default=0,
                    help="gap between the two frames, C-D4's escape hatch is 500")
    ap.add_argument("--wait", type=int, default=30,
                    help="seconds to wait for each image; 30 covers the 23.6 s worst case")
    return ap.parse_args(argv)


def _report(label, events, t_publish):
    """Print one leg's result and return whether an image arrived."""
    snaps = [e for e in events if e[1] == _SNAPSHOT_IMAGE]
    print(f"\n===== {label} =====")
    if not snaps:
        print("   NO SNAPSHOT_IMAGE")
        print(f"   {len(events)} other MBP messages arrived")
        return False
    geo = book_geometry(
        [p for e in snaps for p in e[2]],
        [p for e in snaps for p in e[3]],
    )
    print(f"   messages in the burst : {len(snaps)}")
    print(f"   first image at        : +{snaps[0][0] - t_publish:.3f}s after the publish")
    print(f"   bid levels            : {geo['bid_levels']}   range {geo['bid_range']}")
    print(f"   ask levels            : {geo['ask_levels']}   range {geo['ask_range']}")
    return True


async def main(argv=None):
    args = _parse_args(sys.argv[1:] if argv is None else argv)
    symbol, exchange = args.symbol, args.exchange

    if not probe_symbol_is_safe(symbol):
        print(f"REFUSED: {symbol} is not a micro proxy.")
        print("C-D6 runs this on MESU6:CME or MNQU6:CME. The bridge reseed keys on")
        print("symbol:exchange and unsubscribes exactly that key, so a product front")
        print("month here costs that product its trade and BBO feed for the seed latency.")
        return 2

    nc = await nats.connect(NATS_URL)
    events = []  # (t, update_type, bid_pairs, ask_pairs)

    async def on_mbp(msg):
        try:
            d = msgpack.unpackb(msg.data, raw=False, strict_map_key=False)
            events.append((time.monotonic(), at(d, 23), pairs(d, 19, 20), pairs(d, 21, 22)))
        except Exception:
            pass

    await nc.subscribe(f"rithmic.mbp.{symbol}.{exchange}", cb=on_mbp)
    await asyncio.sleep(2)
    if events:
        print(f"ABORT: {symbol}.{exchange} is ALREADY publishing ({len(events)} msgs in 2s).")
        print("       Leg 1 has to be a fresh subscribe to serve as the positive control,")
        print("       and on a held symbol it is a reseed instead. Pick a symbol that is")
        print("       not live, or wait for this one's teardown to settle.")
        await nc.close()
        return 2

    command = {"action": "reseed", "symbol": symbol, "exchange": exchange,
               "delay_ms": args.delay_ms}
    unsub = {"action": "unsubscribe", "symbol": symbol, "exchange": exchange}
    got_1 = got_2 = False

    try:
        print(f"leg 1: reseed {symbol}:{exchange} on a symbol the bridge does not hold")
        print(f"       (degenerates to a plain subscribe), waiting {args.wait}s ...", flush=True)
        t1 = time.monotonic()
        await nc.publish("rithmic.command", json.dumps(command).encode())
        await nc.flush()
        await asyncio.sleep(args.wait)
        leg1 = list(events)
        got_1 = _report("LEG 1, THE POSITIVE CONTROL", leg1, t1)

        print(f"\nleg 2: reseed {symbol}:{exchange} again, delay_ms={args.delay_ms}")
        print(f"       (a real unsubscribe then subscribe), waiting {args.wait}s ...", flush=True)
        t2 = time.monotonic()
        await nc.publish("rithmic.command", json.dumps(command).encode())
        await nc.flush()
        await asyncio.sleep(args.wait)
        got_2 = _report("LEG 2, THE DECIDING DATUM", events[len(leg1):], t2)
    finally:
        await nc.publish("rithmic.command", json.dumps(unsub).encode())
        await nc.flush()
        print(f"\npublished unsubscribe {symbol}:{exchange}", flush=True)
        await asyncio.sleep(1)
        await nc.close()

    print("\n===== VERDICT =====")
    if not got_1:
        print("   INCONCLUSIVE. The positive control did not fire, so an absent image #2")
        print("   says nothing about Rithmic. Check the bridge log for")
        print("   rithmic.connection_error and nats.command_reseed around this run before")
        print("   concluding anything, and check the contract code is current.")
        return 1
    if got_2:
        print("   PASS. A genuine unsubscribe/resubscribe DOES return a fresh image.")
        print("   The re-seed lever works. C3 steps 10 to 14 and A4 step 5 are unblocked,")
        print("   subject to A-D30.")
        return 0
    print(f"   NO IMAGE #2 at delay_ms={args.delay_ms}.")
    if args.delay_ms == 0:
        print("   Re-run ONCE with --delay-ms 500 before concluding (C-D4). If it is still")
        print("   absent, that is the STOP: Rithmic withholds the image per session.")
    else:
        print("   This was the retry. STOP: Rithmic withholds the image per session, Part C")
        print("   cannot work as specified, and the choice between abandoning C and asking")
        print("   Rithmic is the operator's. Do not proceed to C3 steps 10 to 14.")
    return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
