"""Measure MBP SNAPSHOT_IMAGE depth on a FRESH subscribe. F3's deciding measurement.

Why a fresh symbol: SubscriptionManager.cs:72 absorbs a duplicate subscribe for an
already-live symbol and returns before it asks Rithmic, so resubscribing GCZ6 is a
guaranteed false negative (study section 35). A symbol absent from _activeSubscriptions
takes the real path.

Why it does not disturb production:
  * data_types omits "mbo", and CommandListener.cs:96 gates MBO on that field.
  * feeds/bars/feed.py:126 subscribes the EXACT subject rithmic.bars.live.{sym}.{exch},
    not a wildcard, so this symbol's live bars reach no subscriber and core NATS drops
    them. minute_bars cannot be contaminated.
  * the three product feeds are untouched.
  * unsubscribe in the finally block removes the key from _activeSubscriptions AND
    _desiredFutures (SubscriptionManager.cs:144-145), so it does not survive a reconnect.

The experimental design, which is the point: a snapshot showing N levels is ambiguous on
its own, because a thin book and a truncated snapshot look identical. So this also
reconstructs the book from the delta stream and compares.

CHOOSE THE DENOMINATOR CAREFULLY. An earlier revision of this script compared the
snapshot against distinct prices EVER TOUCHED and reported GCG7's full 17-level snapshot
as truncated (study section 38.2). Ever-touched is cumulative churn: it counts every
price that existed at any instant, including ones created and deleted many times over,
so on a thin fast-moving book it exceeds true depth several times over. The only valid
comparison is against PEAK SIMULTANEOUS depth, which is what the verdict now uses.

  peak simultaneous depth >> snapshot depth  ->  the snapshot is TRUNCATED
  peak simultaneous depth ~= snapshot depth  ->  the snapshot is the FULL book

Usage:  python scripts/probe_mbp_snapshot_depth.py [SYMBOL] [EXCHANGE] [WATCH_SECONDS]
Default GCG7 COMEX 180. Takes about WATCH_SECONDS + 15s in total. Run from the host.
"""
import asyncio
import collections
import json
import os
import sys
import time

import msgpack
import nats

SYMBOL = sys.argv[1] if len(sys.argv) > 1 else "GCG7"
EXCHANGE = sys.argv[2] if len(sys.argv) > 2 else "COMEX"
WATCH = int(sys.argv[3]) if len(sys.argv) > 3 else 180

# nats://localhost:4222 from the host. Set NATS_URL=nats://nats:4222 to run
# inside the compose network, which is the only route when the Docker Desktop
# port proxy has gone stale (study 38.7) and does not need the host at all:
#   docker run --rm --network booksmart_default -e NATS_URL=nats://nats:4222 \
#     -v "$PWD/scripts:/probe:ro" booksmart-booksmart python /probe/<this>.py ESZ6 CME 120
NATS_URL = os.environ.get("NATS_URL", "nats://localhost:4222")

UT = {0: "ABSENT", 1: "CLEAR_ORDER_BOOK", 2: "NO_BOOK", 3: "SNAPSHOT_IMAGE",
      4: "BEGIN", 5: "MIDDLE", 6: "END", 7: "SOLO"}

SUB = {"action": "subscribe", "symbol": SYMBOL, "exchange": EXCHANGE,
       "data_types": ["trade", "bbo", "mbp"]}
UNSUB = {"action": "unsubscribe", "symbol": SYMBOL, "exchange": EXCHANGE}


def at(d, i):
    """MessagePack-CSharp serialises a [Key(n)] type as an ARRAY: index == key."""
    return d[i] if isinstance(d, list) and 0 <= i < len(d) else None


def pairs(d, pk, sk):
    """(price, size) pairs from a price/size array pair, plus the raw array length."""
    p = at(d, pk) or []
    s = at(d, sk) or []
    n = min(len(p), len(s))
    return [(p[i], s[i]) for i in range(n)], len(p)


async def main():
    nc = await nats.connect(NATS_URL)
    ev = []          # (t, update_type, bid_pairs, ask_pairs, bid_raw, ask_raw, nbytes)

    async def on_mbp(msg):
        try:
            d = msgpack.unpackb(msg.data, raw=False, strict_map_key=False)
            bp, braw = pairs(d, 19, 20)
            ap, araw = pairs(d, 21, 22)
            ev.append((time.monotonic(), at(d, 23), bp, ap, braw, araw, len(msg.data)))
        except Exception:
            pass

    await nc.subscribe(f"rithmic.mbp.{SYMBOL}.{EXCHANGE}", cb=on_mbp)
    await asyncio.sleep(2)
    if ev:
        print(f"ABORT: {SYMBOL}.{EXCHANGE} is ALREADY publishing ({len(ev)} msgs in 2s).")
        print("       It is already subscribed, so a subscribe would be deduped and prove")
        print("       nothing. Pick a symbol that is not live.")
        await nc.close()
        return 2

    try:
        t0 = time.monotonic()
        await nc.publish("rithmic.command", json.dumps(SUB).encode())
        await nc.flush()
        print(f"published FRESH subscribe {SYMBOL}:{EXCHANGE} (market data only, no mbo)", flush=True)
        print(f"watching {WATCH}s ...", flush=True)
        await asyncio.sleep(WATCH)
    finally:
        await nc.publish("rithmic.command", json.dumps(UNSUB).encode())
        await nc.flush()
        print(f"\npublished unsubscribe {SYMBOL}:{EXCHANGE}", flush=True)
        await asyncio.sleep(1)

    print(f"\n===== {SYMBOL}.{EXCHANGE}, {len(ev)} MBP messages in {WATCH}s =====")
    if not ev:
        print("NO MESSAGES AT ALL. Before concluding anything about this contract, check")
        print("the bridge log for rithmic.connection_error around the run: a failing")
        print("Rithmic connection produces exactly this output on a valid symbol")
        print("(study section 38.3). Then consider permissioning or a wrong contract code.")
        await nc.close()
        return 1

    tally = collections.Counter(UT.get(e[1], f"UNKNOWN({e[1]})") for e in ev)
    print("\nupdate_type totals:")
    for k, v in tally.most_common():
        mx = max((max(e[4], e[5]) for e in ev if UT.get(e[1], f"UNKNOWN({e[1]})") == k), default=0)
        print(f"   {k:18s} {v:6d}   max raw levels a side = {mx}")

    snap = [e for e in ev if e[1] == 3]

    # --- book reconstruction from the whole stream, size 0 == delete (section 35.5) ---
    bid, ask = {}, {}
    seen_b, seen_a = set(), set()
    peak_b = peak_a = 0
    for _, _, bp, ap, _, _, _ in ev:
        for p, s in bp:
            if not p:
                continue
            seen_b.add(p)
            if s:
                bid[p] = s
            else:
                bid.pop(p, None)
        for p, s in ap:
            if not p:
                continue
            seen_a.add(p)
            if s:
                ask[p] = s
            else:
                ask.pop(p, None)
        peak_b = max(peak_b, len(bid))
        peak_a = max(peak_a, len(ask))

    print("\n===== BOOK RECONSTRUCTED FROM THE DELTA STREAM =====")
    print(f"   live BID prices at end : {len(bid)}")
    print(f"   live ASK prices at end : {len(ask)}")
    print(f"   PEAK SIMULTANEOUS      : bid {peak_b}  ask {peak_a}   <- the real depth")
    print(f"   prices ever touched    : bid {len(seen_b)}  ask {len(seen_a)}"
          "   <- churn, NOT depth")
    if bid:
        print(f"   bid range at end       : {min(bid)} .. {max(bid)}")
    if ask:
        print(f"   ask range at end       : {min(ask)} .. {max(ask)}")

    if not snap:
        print("\nNO SNAPSHOT_IMAGE SEEN ON A FRESH SUBSCRIBE.")
        print("That would be a real negative, unlike the section 35 one. Check whether the")
        print("bridge logged rithmic.subscribe for this symbol before trusting it.")
        await nc.close()
        return 1

    sb, sa = set(), set()
    sb_raw = sa_raw = 0
    for _, _, bp, ap, braw, araw, _ in snap:
        sb_raw = max(sb_raw, braw)
        sa_raw = max(sa_raw, araw)
        for p, s in bp:
            if p and s:
                sb.add(p)
        for p, s in ap:
            if p and s:
                sa.add(p)

    span = snap[-1][0] - snap[0][0]
    print("\n===== SNAPSHOT_IMAGE BURST =====")
    print(f"   messages in the burst    : {len(snap)}")
    print(f"   max raw levels in ONE msg: bid {sb_raw}  ask {sa_raw}")
    print(f"   distinct BID prices      : {len(sb)}")
    print(f"   distinct ASK prices      : {len(sa)}")
    print(f"   burst wall time          : {span:.3f}s")
    print(f"   first msg at             : +{snap[0][0] - t0:.3f}s after the publish")
    print(f"   total burst bytes        : {sum(e[6] for e in snap)}")
    if sb:
        print(f"   bid range                : {min(sb)} .. {max(sb)}")
    if sa:
        print(f"   ask range                : {min(sa)} .. {max(sa)}")

    print("\n===== VERDICT =====")
    d_snap = max(len(sb), len(sa))
    d_peak = max(peak_b, peak_a)
    pct = (100.0 * d_snap / d_peak) if d_peak else 0.0
    print(f"   snapshot depth {d_snap} vs PEAK SIMULTANEOUS depth {d_peak}  ({pct:.0f}%)")
    print(f"   (churn was {max(len(seen_b), len(seen_a))} distinct prices; not the denominator)")
    if d_snap and d_peak > d_snap * 1.5:
        print("   -> SNAPSHOT IS TRUNCATED. The deep book is NOT seeded on resync.")
    elif d_snap:
        print("   -> snapshot is consistent with the FULL book for this instrument.")
        print("      Shortfall below 100% is expected: price drifts during the watch, so")
        print("      the peak includes levels that did not coexist with the snapshot.")
    if d_snap in (5, 10, 20, 50, 100):
        print(f"   -> NOTE: {d_snap} is a round number, the signature of a fixed top-N cap.")
        print("      Compare against a second instrument of very different depth before")
        print("      concluding a cap: a cap must bind on BOTH (study section 38.1).")

    await nc.close()
    return 0


sys.exit(asyncio.run(main()))
