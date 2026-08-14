"""Measure the depth of MBP messages, and specifically of SNAPSHOT_IMAGE.

Decides fork F3 of the heatmap study (docs/heatmap-architecture-decisions.md).
Section 22 of docs/heatmap-feasibility.md measured the ROUTINE MBP update at two
price levels. The open question is whether a SNAPSHOT_IMAGE is deeper, because a
deep snapshot lets MBP alone seed the grid on connect and after a reconnect,
while a shallow one means the heatmap is blank at depth after every break.

What the source says, before any measurement:

  * `MessageRouter.cs:295` carries the OrderBook UpdateType through
    normalization as `MbpUpdateType` (msgpack key 23). 1=CLEAR_ORDER_BOOK,
    2=NO_BOOK, 3=SNAPSHOT_IMAGE, 4=BEGIN, 5=MIDDLE, 6=END, 7=SOLO, and 0 when
    the field was absent. A grep for "snapshot" in that file finds nothing only
    because the enum is cast to a byte, never named.
  * `MessageRouter.cs:259-276` copies every level Rithmic sent. There is no cap
    and no truncation beyond `Math.Min(BidPrice.Count, BidSize.Count)`, so depth
    on the wire is depth from the exchange, not a bridge artefact.
  * That `Math.Min` is itself measurable from here: if Rithmic ever sends more
    prices than sizes, the excess is dropped silently. `mismatch_*` below counts
    the visible signature of it, a trailing level with a price and no size.

The comment at `MessageRouter.cs:258` claims zero-price and zero-size entries
are filtered out. The code below it does no such filtering. So this script
counts levels twice, as the raw array length and as the count of entries with
price != 0 and size != 0, and reports both. If the two ever differ, the comment
is describing behaviour the code does not have.

Read-only. It subscribes and never publishes, so it cannot disturb the live
subscriptions. Run from the HOST; scripts/ is not copied into the image::

    python scripts/probe_mbp_depth.py --seconds 600 --out mbp_depth.jsonl
"""

from __future__ import annotations

import argparse
import asyncio
import json
import time
from collections import Counter, defaultdict

import msgpack
import nats

# NormalizedTick integer keys (mirrors [Key(N)] in Models/NormalizedTick.cs).
_K_TYPE = 0
_K_SYMBOL = 1
_K_EXCHANGE = 2
_K_SSBOE = 3
_K_USECS = 4
_K_BID_PRICE = 9
_K_BID_SIZE = 10
_K_ASK_PRICE = 11
_K_ASK_SIZE = 12
_K_MBP_BID_PRICES = 19
_K_MBP_BID_SIZES = 20
_K_MBP_ASK_PRICES = 21
_K_MBP_ASK_SIZES = 22
_K_MBP_UPDATE_TYPE = 23

_UPDATE_TYPE_NAMES = {
    0: "ABSENT",
    1: "CLEAR_ORDER_BOOK",
    2: "NO_BOOK",
    3: "SNAPSHOT_IMAGE",
    4: "BEGIN",
    5: "MIDDLE",
    6: "END",
    7: "SOLO",
}


class Stats:
    """Per (symbol, update_type) depth distribution."""

    def __init__(self) -> None:
        self.n = 0
        self.bid_hist: Counter[int] = Counter()   # raw array length
        self.ask_hist: Counter[int] = Counter()
        self.bid_nz_hist: Counter[int] = Counter()  # price != 0 and size != 0
        self.ask_nz_hist: Counter[int] = Counter()
        self.max_bid = 0
        self.max_ask = 0
        self.mismatch_bid = 0   # a level carrying a price but no size
        self.mismatch_ask = 0
        self.first_seen = 0.0
        self.last_seen = 0.0
        self.deepest_sample: dict | None = None


def _levels(prices, sizes) -> tuple[int, int, int]:
    """Raw length, non-zero length, and count of price-without-size levels."""
    raw = len(prices)
    nz = 0
    mismatch = 0
    for i in range(raw):
        p = prices[i]
        s = sizes[i] if i < len(sizes) else 0
        if p and s:
            nz += 1
        elif p and not s:
            mismatch += 1
    return raw, nz, mismatch


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="nats://localhost:4222")
    ap.add_argument("--seconds", type=int, default=600)
    ap.add_argument("--interval", type=int, default=60)
    ap.add_argument("--out", default="")
    ap.add_argument("--dump-first", type=int, default=3,
                    help="print this many raw payloads verbatim")
    args = ap.parse_args()

    # nats-py drops messages silently when a subscription's pending queue fills
    # and no error_cb is set. A silent drop here would read as a quiet feed.
    nats_errors: list[str] = []

    async def on_nats_error(e: Exception) -> None:
        nats_errors.append(repr(e))
        print(f"NATS ERROR (probe-side, not feed loss): {e!r}", flush=True)

    nc = await nats.connect(args.url, error_cb=on_nats_error)
    print(f"connected {args.url}; sampling {args.seconds}s", flush=True)

    stats: dict[tuple[str, int], Stats] = defaultdict(Stats)
    subjects: Counter[str] = Counter()
    status_seen: list[dict] = []
    dumped = 0
    key_shapes: Counter[str] = Counter()
    total = 0

    out_fh = open(args.out, "a", encoding="utf-8", buffering=1) if args.out else None
    if out_fh is not None:
        out_fh.write(json.dumps({
            "run_start": int(time.time()), "seconds": args.seconds,
            "probe": "probe_mbp_depth",
        }) + "\n")

    async def on_mbp(msg) -> None:
        nonlocal dumped, total
        d = msgpack.unpackb(msg.data, raw=False, strict_map_key=False)
        total += 1
        subjects[msg.subject] += 1

        if dumped < args.dump_first:
            dumped += 1
            print(f"\n--- RAW MBP PAYLOAD #{dumped} on {msg.subject} "
                  f"({len(msg.data)} bytes) ---", flush=True)
            for k in sorted(d):
                v = d[k]
                print(f"  key {k:<3} {type(v).__name__:<6} = {v!r}", flush=True)
            if out_fh is not None:
                out_fh.write(json.dumps({
                    "raw_sample": {str(k): v for k, v in d.items()},
                    "subject": msg.subject, "bytes": len(msg.data),
                }) + "\n")

        key_shapes[",".join(str(k) for k in sorted(d))] += 1

        sym = d.get(_K_SYMBOL, "?")
        ut = d.get(_K_MBP_UPDATE_TYPE, -1)
        bp = d.get(_K_MBP_BID_PRICES) or []
        bs = d.get(_K_MBP_BID_SIZES) or []
        ap_ = d.get(_K_MBP_ASK_PRICES) or []
        asz = d.get(_K_MBP_ASK_SIZES) or []

        b_raw, b_nz, b_mm = _levels(bp, bs)
        a_raw, a_nz, a_mm = _levels(ap_, asz)

        st = stats[(sym, ut)]
        now = time.time()
        if not st.first_seen:
            st.first_seen = now
        st.last_seen = now
        st.n += 1
        st.bid_hist[b_raw] += 1
        st.ask_hist[a_raw] += 1
        st.bid_nz_hist[b_nz] += 1
        st.ask_nz_hist[a_nz] += 1
        st.mismatch_bid += b_mm
        st.mismatch_ask += a_mm
        if max(b_raw, a_raw) > max(st.max_bid, st.max_ask):
            st.deepest_sample = {str(k): v for k, v in d.items()}
        st.max_bid = max(st.max_bid, b_raw)
        st.max_ask = max(st.max_ask, a_raw)

        # Anything materially deeper than the routine 2-level update is the
        # event this whole probe exists to catch, so record it individually
        # rather than only in a histogram.
        if max(b_raw, a_raw) >= 5 and out_fh is not None:
            out_fh.write(json.dumps({
                "deep": True, "t": int(now), "symbol": sym,
                "update_type": ut, "bid_levels": b_raw, "ask_levels": a_raw,
                "payload": {str(k): v for k, v in d.items()},
            }) + "\n")

    async def on_status(msg) -> None:
        try:
            s = json.loads(msg.data.decode())
        except Exception as e:  # noqa: BLE001
            print(f"status decode failed: {e!r}", flush=True)
            return
        status_seen.append(s)

    await nc.subscribe("rithmic.mbp.>", cb=on_mbp)
    await nc.subscribe("rithmic.status", cb=on_status)

    start = time.time()
    while time.time() - start < args.seconds:
        await asyncio.sleep(min(args.interval, max(1, args.seconds - (time.time() - start))))
        el = int(time.time() - start)
        cur_max_b = max((s.max_bid for s in stats.values()), default=0)
        cur_max_a = max((s.max_ask for s in stats.values()), default=0)
        print(f"[{el:5d}s] mbp msgs={total} subjects={len(subjects)} "
              f"status_msgs={len(status_seen)} max_levels bid/ask={cur_max_b}/{cur_max_a}",
              flush=True)
        # A partial capture with an honest running max is still a usable answer;
        # a dead process with nothing on disk is not. So this lands every
        # interval rather than only at the end.
        if out_fh is not None:
            out_fh.write(json.dumps({
                "progress": True, "t": int(time.time()), "elapsed": el,
                "total_mbp": total, "max_bid_levels": cur_max_b,
                "max_ask_levels": cur_max_a,
                "subjects": dict(subjects),
                "update_types_seen": sorted({ut for _, ut in stats}),
                "nats_errors": len(nats_errors),
                "last_status_state": (status_seen[-1].get("state")
                                      if status_seen else None),
                "last_status_symbol": (status_seen[-1].get("symbol")
                                       if status_seen else None),
                "last_status_mbp_count": (status_seen[-1].get("mbp_count")
                                          if status_seen else None),
            }) + "\n")

    await nc.drain()
    el = int(time.time() - start)

    print("\n" + "=" * 78)
    print(f"MBP DEPTH RESULT  ({el}s observed, {total} MBP messages)")
    print("=" * 78)

    print("\n-- bridge status (last message) --")
    if status_seen:
        last = status_seen[-1]
        for k in sorted(last):
            print(f"  {k} = {last[k]!r}")
    else:
        print("  NO rithmic.status MESSAGE RECEIVED in the window")

    print("\n-- subjects seen --")
    for s, c in subjects.most_common():
        print(f"  {s:<40} {c}")
    if not subjects:
        print("  NONE. No MBP message arrived at all.")

    print("\n-- payload key sets seen (msgpack integer keys) --")
    for shape, c in key_shapes.most_common(5):
        print(f"  [{shape}]  x{c}")

    print("\n-- depth by (symbol, update_type) --")
    hdr = (f"  {'symbol':<8} {'update_type':<18} {'msgs':>8} "
           f"{'maxB':>5} {'maxA':>5}  bid-level histogram (raw)")
    print(hdr)
    for (sym, ut), st in sorted(stats.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        name = _UPDATE_TYPE_NAMES.get(ut, f"UNKNOWN({ut})")
        bh = " ".join(f"{k}:{v}" for k, v in sorted(st.bid_hist.items()))
        print(f"  {sym:<8} {name:<18} {st.n:>8} {st.max_bid:>5} {st.max_ask:>5}  {bh}")

    print("\n-- full distributions --")
    for (sym, ut), st in sorted(stats.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        name = _UPDATE_TYPE_NAMES.get(ut, f"UNKNOWN({ut})")
        print(f"\n  {sym} / {name}   n={st.n}")
        print(f"    bid levels raw  : {dict(sorted(st.bid_hist.items()))}")
        print(f"    ask levels raw  : {dict(sorted(st.ask_hist.items()))}")
        print(f"    bid levels nonzero: {dict(sorted(st.bid_nz_hist.items()))}")
        print(f"    ask levels nonzero: {dict(sorted(st.ask_nz_hist.items()))}")
        print(f"    price-without-size levels: bid={st.mismatch_bid} ask={st.mismatch_ask}")

    print(f"\n-- probe-side NATS errors: {len(nats_errors)} --")
    for e in nats_errors[:5]:
        print(f"  {e}")

    if out_fh is not None:
        for (sym, ut), st in sorted(stats.items(), key=lambda kv: (kv[0][0], kv[0][1])):
            out_fh.write(json.dumps({
                "summary": True, "symbol": sym, "update_type": ut,
                "update_type_name": _UPDATE_TYPE_NAMES.get(ut, f"UNKNOWN({ut})"),
                "n": st.n, "max_bid": st.max_bid, "max_ask": st.max_ask,
                "bid_hist": {str(k): v for k, v in sorted(st.bid_hist.items())},
                "ask_hist": {str(k): v for k, v in sorted(st.ask_hist.items())},
                "bid_nz_hist": {str(k): v for k, v in sorted(st.bid_nz_hist.items())},
                "ask_nz_hist": {str(k): v for k, v in sorted(st.ask_nz_hist.items())},
                "mismatch_bid": st.mismatch_bid, "mismatch_ask": st.mismatch_ask,
                "deepest_sample": st.deepest_sample,
            }) + "\n")
        out_fh.write(json.dumps({
            "run_end": int(time.time()), "elapsed": el, "total_mbp": total,
            "nats_errors": len(nats_errors),
            "last_status": status_seen[-1] if status_seen else None,
        }) + "\n")
        out_fh.close()
        print(f"\nwritten to {args.out}")


if __name__ == "__main__":
    asyncio.run(main())
