"""Measure the depth of an MBP ``SNAPSHOT_IMAGE`` without disturbing the tape.

``docs/heatmap-poc-plan.md`` D7 reserves a 1024-row price band and assumes a
fresh-subscribe snapshot can fill it. Snapshot depth has been measured on GC
(GCG7: 17 bid / 20 ask levels) and on MES (MESU6: 1,429 / 1,454), never on ES or
NQ. Those two numbers differ by about 85x and the thin one is a BACK month while
the deep one is a FRONT month, so depth may track contract liquidity rather than
product. That makes the front month the only contract worth measuring: it is the
one whose book D7's band has to hold.

Rithmic emits ``SNAPSHOT_IMAGE`` only in reply to a fresh subscribe, so a passive
observer of an already-subscribed symbol never sees one. The sibling probe
``probe_mbp_snapshot_depth.py`` forces one by subscribing a back month, and it
aborts by design on a symbol that is already live, so it structurally cannot
measure the front month. This probe covers exactly that gap.

It is also the only safe one of the two on ES and NQ. The capture recorder
subscribes ``rithmic.{trade,bbo}.*.{exchange}`` (a symbol-token wildcard,
``recorder/capture.py:112-121``) and admits any symbol sharing the product root
(``_futures_symbol_in_scope``, ``:135-144``), so ``ESZ6`` passes
``"ESZ6".startswith("ES")`` and lands in ``public.trades`` / ``public.bbo_quotes``
as ``source='live'``. The sibling's own safety note clears the product feeds and
the bar feed but never considers the recorder, and 289,141 back-month rows sit in
those two tables from a 9.4-hour window on 2026-08-12 as a result.

So this probe is PASSIVE ONLY. It publishes nothing at all, on any subject, and
therefore cannot create a subscription, a row, or a Rithmic request. It attaches
to the front month and waits for the tape to re-seed itself, which happens on a
bridge restart (``feeds/nats_feed.py:_handle_bridge_restart`` re-publishes the
subscribe commands), on a product container restart, and on a contract roll.
Whichever comes first, the snapshot it catches is for the contract whose book
D7's band actually has to hold.

Run it inside the compose network; the host cannot reach NATS::

    docker run --rm --network booksmart_default -v "<repo>/scripts:/probe:ro" \
      -e NATS_URL=nats://nats:4222 \
      booksmart-booksmart python /probe/probe_mbp_snapshot_passive.py ESU6 CME 60
"""

import asyncio
import collections
import os
import sys
import time

import msgpack
import nats

SYMBOL = sys.argv[1] if len(sys.argv) > 1 else "ESU6"
EXCHANGE = sys.argv[2] if len(sys.argv) > 2 else "CME"
WATCH = int(sys.argv[3]) if len(sys.argv) > 3 else 60

NATS_URL = os.environ.get("NATS_URL", "nats://localhost:4222")

# tick_size is an instrument fact off the ProductSpec (products/{gc,es,nq}.py).
TICK_SIZE = {"GC": 0.10, "ES": 0.25, "NQ": 0.25}.get(SYMBOL[:2], 0.25)

_TICK_MBP = 4
_K_TYPE = 0
_K_MBP_BID_PRICES = 19
_K_MBP_BID_SIZES = 20
_K_MBP_ASK_PRICES = 21
_K_MBP_ASK_SIZES = 22
_K_MBP_UPDATE_TYPE = 23

# Quoted from the Rithmic protobuf enum, services/rithmic-bridge/src/Proto/
# order_book.proto:16-24, and echoed in Models/NormalizedTick.cs:102. Not guessed.
_UPDATE_TYPE_NAMES = {
    1: "CLEAR_ORDER_BOOK",
    2: "NO_BOOK",
    3: "SNAPSHOT_IMAGE",
    4: "BEGIN",
    5: "MIDDLE",
    6: "END",
    7: "SOLO",
}
_SNAPSHOT = 3

# D7 constants, quoted rather than parameterised so a run cannot silently measure
# a different design than the one on the wire.
ROW_COUNT = 1024
ROWS_BELOW_MID = 512


def _levels(msg, kp, ks):
    prices = msg.get(kp) or []
    sizes = msg.get(ks) or []
    # strict=True matches nats_feed.py:1173-1182: unequal parallel arrays mean a
    # malformed frame, and truncating to the shorter one would understate depth,
    # which is the single number this probe exists to report.
    return [(float(p), int(s)) for p, s in zip(prices, sizes, strict=True) if p and p > 0]


def _describe(bids, asks) -> None:
    """Print the depth measurement for one SNAPSHOT_IMAGE frame."""
    print(f"   bid levels              : {len(bids)}")
    print(f"   ask levels              : {len(asks)}")
    if not bids or not asks:
        print("   one side is empty, so no band fraction is computable.")
        return

    best_bid, best_ask = max(p for p, _ in bids), min(p for p, _ in asks)
    lowest, highest = min(p for p, _ in bids + asks), max(p for p, _ in bids + asks)
    span_ticks = round((highest - lowest) / TICK_SIZE) + 1

    base_tick = round(((best_bid + best_ask) / 2.0) / TICK_SIZE) - ROWS_BELOW_MID
    in_band = sum(
        1
        for price, _ in bids + asks
        if 0 <= round(price / TICK_SIZE) - base_tick < ROW_COUNT
    )
    total = len(bids) + len(asks)

    print(f"   best bid / best ask     : {best_bid} / {best_ask}")
    print(f"   price range spanned     : {lowest} to {highest}")
    print(f"   span in ticks           : {span_ticks} (tick_size {TICK_SIZE})")
    print(f"   levels inside D7 band   : {in_band} of {total}")
    print(f"   band rows occupied      : {in_band} of {ROW_COUNT} "
          f"({100.0 * in_band / ROW_COUNT:.1f} %)")
    print(f"   span vs band            : {span_ticks} ticks against {ROW_COUNT} rows "
          f"({100.0 * min(span_ticks, ROW_COUNT) / ROW_COUNT:.1f} % covered)")


async def main() -> int:
    nc = await nats.connect(NATS_URL)

    counts: collections.Counter[int] = collections.Counter()
    snapshots: list[tuple[float, list, list]] = []
    started = time.monotonic()

    async def on_mbp(m):
        try:
            msg = msgpack.unpackb(m.data, raw=False, strict_map_key=False)
        except Exception:
            return
        if isinstance(msg, (list, tuple)):
            msg = dict(enumerate(msg))
        if msg.get(_K_TYPE) != _TICK_MBP:
            return

        update_type = int(msg.get(_K_MBP_UPDATE_TYPE) or 0)
        counts[update_type] += 1
        if update_type != _SNAPSHOT:
            return

        bids = _levels(msg, _K_MBP_BID_PRICES, _K_MBP_BID_SIZES)
        asks = _levels(msg, _K_MBP_ASK_PRICES, _K_MBP_ASK_SIZES)
        snapshots.append((time.monotonic() - started, bids, asks))
        print(f"\n   SNAPSHOT_IMAGE at t={time.monotonic() - started:.1f}s "
              f"({len(bids)} bid / {len(asks)} ask levels)", flush=True)

    await nc.subscribe(f"rithmic.mbp.{SYMBOL}.{EXCHANGE}", cb=on_mbp)

    print(f"PASSIVE mode: watching rithmic.mbp.{SYMBOL}.{EXCHANGE} for {WATCH}s.")
    print("Nothing is published on any subject, so no subscription can be created.")
    print("A SNAPSHOT_IMAGE arrives only when the bridge re-subscribes this symbol")
    print("(bridge restart, container restart, or contract roll).", flush=True)

    while time.monotonic() - started < WATCH:
        await asyncio.sleep(0.5)

    await nc.close()

    total = sum(counts.values())
    print(f"\n===== MBP snapshot depth, {SYMBOL}.{EXCHANGE} =====")
    print("   mode                    : PASSIVE, nothing published")
    print(f"   watched                 : {WATCH}s")
    print(f"   MBP messages            : {total}")
    if total:
        print("\n   by update_type:")
        for update_type, count in sorted(counts.items()):
            name = _UPDATE_TYPE_NAMES.get(update_type, "UNKNOWN")
            print(f"      {update_type} {name:<18} {count:>8}  "
                  f"({100.0 * count / total:5.2f} %)")

    if not snapshots:
        print(f"\n   SNAPSHOT_IMAGE ({_SNAPSHOT}) frames: NONE in {WATCH}s.")
        print("   The symbol was already subscribed for the whole window, so this")
        print("   refutes nothing about snapshot depth. Re-run across a bridge restart.")
        return 1

    print(f"\n   SNAPSHOT_IMAGE frames   : {len(snapshots)}")
    for elapsed, bids, asks in snapshots:
        print(f"\n   --- snapshot at t={elapsed:.1f}s ---")
        _describe(bids, asks)
    return 0


sys.exit(asyncio.run(main()))
