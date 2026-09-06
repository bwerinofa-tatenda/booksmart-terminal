"""Capture the MBP snapshot image each instrument gets at the reopen.

Passive: it subscribes to ``rithmic.mbp`` for the instruments named on the
command line and waits for the ``update_type`` 3 image that seeds the book at
the CME reopen. The heatmap stores the band only and the snapshot capture is
off, so this is the one place the whole resting book can be read. Each image
is written to ``/out/snapshot_<symbol>.json`` and its distance-from-mid
histogram printed. Started before the reopen, it idles until the images
arrive, and exits once every instrument has one or the wait runs out.

    docker run -d --name booksmart-probe-snapshot --network booksmart_default \\
      -v "<repo>/scripts:/probe:ro" -v "<out dir>:/out" \\
      -e NATS_URL=nats://nats:4222 booksmart-booksmart \\
      python /probe/probe_book_snapshot.py GCZ6.COMEX ESU6.CME NQU6.CME
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
import time
from datetime import datetime, timezone

import msgpack
import nats

NATS_URL = os.environ.get("NATS_URL", "nats://localhost:4222")
OUT_DIR = os.environ.get("OUT_DIR", "/out")
WAIT_SECONDS = float(os.environ.get("WAIT_SECONDS", str(30 * 3600)))

TICK_SIZE = {"GC": 0.10, "ES": 0.25, "NQ": 0.25}
BINS = ((0, 512), (512, 1024), (1024, 2048), (2048, 4096), (4096, None))

_TICK_MBP = 4
_MBP_SNAPSHOT = 3
_K_TYPE = 0
_K_MBP_BID_PRICES = 19
_K_MBP_BID_SIZES = 20
_K_MBP_ASK_PRICES = 21
_K_MBP_ASK_SIZES = 22
_K_MBP_UPDATE_TYPE = 23


def _unpack(data):
    try:
        msg = msgpack.unpackb(data, raw=False, strict_map_key=False)
    except Exception:
        return None
    if isinstance(msg, (list, tuple)):
        msg = dict(enumerate(msg))
    return msg


def _levels(msg, kp, ks):
    prices = msg.get(kp) or []
    sizes = msg.get(ks) or []
    return [(float(p), int(s)) for p, s in zip(prices, sizes, strict=True) if p and p > 0]


def histogram(symbol: str, bids, asks) -> None:
    tick_size = TICK_SIZE.get(symbol[:2], 0.25)
    if not bids or not asks:
        print(f"   {symbol}: one side empty, no mid")
        return
    mid = (max(p for p, _ in bids) + min(p for p, _ in asks)) / 2.0
    mid_tick = round(mid / tick_size)
    count = [0] * len(BINS)
    size = [0] * len(BINS)
    for price, sz in bids + asks:
        d = abs(round(price / tick_size) - mid_tick)
        for i, (lo, hi) in enumerate(BINS):
            if d >= lo and (hi is None or d < hi):
                count[i] += 1
                size[i] += sz
                break
    total_count = sum(count) or 1
    total_size = sum(size) or 1
    print(f"   {symbol}: {len(bids)} bids, {len(asks)} asks, mid {mid:.2f}")
    for (lo, hi), c, s in zip(BINS, count, size, strict=True):
        label = f"{lo}-{hi}" if hi else f"{lo}+"
        print(f"      {label:<10} levels {c:5d} ({100 * c / total_count:5.1f}%)"
              f"   size {s:8d} ({100 * s / total_size:5.1f}%)")


async def main(targets: list[str]) -> int:
    nc = await nats.connect(NATS_URL)
    pending = set(targets)
    started = time.monotonic()

    async def on_mbp(m):
        msg = _unpack(m.data)
        if msg is None or msg.get(_K_TYPE) != _TICK_MBP:
            return
        if int(msg.get(_K_MBP_UPDATE_TYPE) or 0) != _MBP_SNAPSHOT:
            return
        _, _, symbol, exchange = m.subject.split(".", 3)
        target = f"{symbol}.{exchange}"
        bids = _levels(msg, _K_MBP_BID_PRICES, _K_MBP_BID_SIZES)
        asks = _levels(msg, _K_MBP_ASK_PRICES, _K_MBP_ASK_SIZES)
        stamp = datetime.now(timezone.utc).isoformat()
        path = os.path.join(OUT_DIR, f"snapshot_{symbol}.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump({"ts": stamp, "symbol": symbol, "exchange": exchange,
                       "bids": bids, "asks": asks}, fh)
        print(f"{stamp} snapshot for {target} -> {path}", flush=True)
        histogram(symbol, bids, asks)
        sys.stdout.flush()
        pending.discard(target)

    for target in targets:
        symbol, exchange = target.split(".", 1)
        await nc.subscribe(f"rithmic.mbp.{symbol}.{exchange}", cb=on_mbp)
    print(f"{datetime.now(timezone.utc).isoformat()} waiting for snapshots: "
          f"{sorted(pending)}", flush=True)

    while pending and time.monotonic() - started < WAIT_SECONDS:
        await asyncio.sleep(1.0)
    await nc.close()
    if pending:
        print(f"timed out with no snapshot for {sorted(pending)}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main(sys.argv[1:])))
