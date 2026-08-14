"""Measure how long a reconstructed MBP book disagrees with the BBO stream.

The MBP integrity contract's mechanism 3 compares the reconstructed book's best
bid and ask against the independent ``rithmic.bbo`` stream, because MBP carries
no sequence number and that comparison is the only available evidence of wire
loss. The contract specifies the mechanism and cannot fill in its one parameter:
the dwell threshold above which disagreement means loss rather than timing.

The threshold is not optional and it cannot be guessed. BBO and MBP are separate
messages with independent timing, so instantaneous disagreement is the NORMAL
condition. A detector without a dwell threshold re-seeds constantly, and every
re-seed costs the 0.6 s to 23.6 s un-seeded window measured in the study.

This probe measures the distribution of disagreement durations on a healthy
connection. That distribution is the null: the threshold has to sit above it, or
the detector fires on ordinary message interleaving.

Safety is the same argument as ``probe_mbp_snapshot_depth.py``: a symbol absent
from ``_activeSubscriptions`` takes the real subscribe path, ``data_types``
omits "mbo", the exact-subject bars subscription means these bars reach no
subscriber, and the ``finally`` block unsubscribes.

Usage:
    python scripts/probe_bbo_mbp_divergence.py [SYMBOL] [EXCHANGE] [SECONDS]
    NATS_URL=nats://nats:4222 to run inside the compose network.
"""

import asyncio
import json
import os
import sys
import time

import msgpack
import nats

SYMBOL = sys.argv[1] if len(sys.argv) > 1 else "NQZ6"
EXCHANGE = sys.argv[2] if len(sys.argv) > 2 else "CME"
WATCH = int(sys.argv[3]) if len(sys.argv) > 3 else 300

NATS_URL = os.environ.get("NATS_URL", "nats://localhost:4222")

_TICK_BBO = 2
_TICK_MBP = 4
_K_TYPE = 0
_K_BID_PRICE = 9
_K_ASK_PRICE = 11
_K_MBP_BID_PRICES = 19
_K_MBP_BID_SIZES = 20
_K_MBP_ASK_PRICES = 21
_K_MBP_ASK_SIZES = 22
_K_MBP_UPDATE_TYPE = 23

_CLEAR, _NO_BOOK, _SNAPSHOT, _BEGIN, _MIDDLE, _END, _SOLO = 1, 2, 3, 4, 5, 6, 7

SUB = {"action": "subscribe", "symbol": SYMBOL, "exchange": EXCHANGE,
       "data_types": ["trade", "bbo", "mbp"]}
UNSUB = {"action": "unsubscribe", "symbol": SYMBOL, "exchange": EXCHANGE}


class Book:
    """Mirrors feeds/rithmic/order_book.py's MBP handling, including the fix."""

    def __init__(self) -> None:
        self.bids: dict[float, int] = {}
        self.asks: dict[float, int] = {}
        self.seeded = False
        self._batch = False
        self._pending_b: list[tuple[float, int]] = []
        self._pending_a: list[tuple[float, int]] = []

    def _apply(self, bids, asks) -> None:
        for price, size in bids:
            if size <= 0:
                self.bids.pop(price, None)
            else:
                self.bids[price] = size
        for price, size in asks:
            if size <= 0:
                self.asks.pop(price, None)
            else:
                self.asks[price] = size

    def update(self, update_type, bids, asks) -> None:
        if update_type == _SNAPSHOT:
            self.bids.clear()
            self.asks.clear()
            self._batch = False
            self._pending_b.clear()
            self._pending_a.clear()
            self._apply(bids, asks)
            self.seeded = True
            return
        if update_type in (_CLEAR, _NO_BOOK):
            self.bids.clear()
            self.asks.clear()
            return
        if update_type == _BEGIN:
            self._batch = True
            self._pending_b = list(bids)
            self._pending_a = list(asks)
            return
        if update_type == _MIDDLE and self._batch:
            self._pending_b.extend(bids)
            self._pending_a.extend(asks)
            return
        if update_type == _END and self._batch:
            self._pending_b.extend(bids)
            self._pending_a.extend(asks)
            self._apply(self._pending_b, self._pending_a)
            self._batch = False
            self._pending_b, self._pending_a = [], []
            return
        self._apply(bids, asks)

    def top(self):
        if not self.bids or not self.asks:
            return None, None
        return max(self.bids), min(self.asks)


def _levels(msg, kp, ks):
    prices = msg.get(kp) or []
    sizes = msg.get(ks) or []
    # strict=True matches nats_feed.py:1151-1160 on purpose: unequal parallel
    # arrays mean a malformed frame, and truncating to the shorter one would
    # feed a partial book into the comparison and read as divergence.
    return [(float(p), int(s)) for p, s in zip(prices, sizes, strict=True) if p and p > 0]


async def main() -> int:
    nc = await nats.connect(NATS_URL)
    book = Book()

    episodes: list[float] = []
    diverged_since: float | None = None
    bbo_seen = 0
    bbo_mismatch = 0
    first_snapshot_at: float | None = None
    synced_at: float | None = None
    started = time.monotonic()
    preflight: list[int] = []

    async def on_mbp(m):
        try:
            msg = msgpack.unpackb(m.data, raw=False, strict_map_key=False)
        except Exception:
            return
        if isinstance(msg, (list, tuple)):
            msg = dict(enumerate(msg))
        if msg.get(_K_TYPE) != _TICK_MBP:
            return
        preflight.append(1)
        ut = int(msg.get(_K_MBP_UPDATE_TYPE) or 0)
        nonlocal first_snapshot_at
        if ut == _SNAPSHOT and first_snapshot_at is None:
            first_snapshot_at = time.monotonic()
        book.update(ut,
                    _levels(msg, _K_MBP_BID_PRICES, _K_MBP_BID_SIZES),
                    _levels(msg, _K_MBP_ASK_PRICES, _K_MBP_ASK_SIZES))

    async def on_bbo(m):
        nonlocal diverged_since, bbo_seen, bbo_mismatch, synced_at
        try:
            msg = msgpack.unpackb(m.data, raw=False, strict_map_key=False)
        except Exception:
            return
        if isinstance(msg, (list, tuple)):
            msg = dict(enumerate(msg))
        if msg.get(_K_TYPE) != _TICK_BBO:
            return
        bid = msg.get(_K_BID_PRICE)
        ask = msg.get(_K_ASK_PRICE)
        if not bid or not ask:
            return
        rb, ra = book.top()
        if rb is None:
            return
        agree = abs(rb - float(bid)) < 1e-9 and abs(ra - float(ask)) < 1e-9
        now = time.monotonic()

        # Passive mode has no snapshot, so the book is synced by AGREEMENT
        # rather than by seed. Once the reconstructed top matches BBO once, the
        # two are aligned and every later disagreement is a real episode. Depth
        # below the touch may still be incomplete, which does not affect a
        # top-of-book metric.
        if not book.seeded:
            if agree:
                book.seeded = True
                synced_at = now
            return

        bbo_seen += 1
        if agree:
            if diverged_since is not None:
                episodes.append(now - diverged_since)
                diverged_since = None
        else:
            bbo_mismatch += 1
            if diverged_since is None:
                diverged_since = now

    await nc.subscribe(f"rithmic.mbp.{SYMBOL}.{EXCHANGE}", cb=on_mbp)
    await nc.subscribe(f"rithmic.bbo.{SYMBOL}.{EXCHANGE}", cb=on_bbo)
    await asyncio.sleep(2)
    passive = bool(preflight)

    if passive:
        # The symbol is already live, so a subscribe would be deduped and no
        # snapshot would arrive. That does not block this measurement: the
        # metric is top-of-book agreement over time, and sync-on-first-agreement
        # replaces sync-on-seed. Running passive is also BETTER, because it
        # measures the instrument production actually carries instead of a
        # proxy, and it adds no subscription and no load.
        print(f"PASSIVE mode: {SYMBOL}.{EXCHANGE} is already live. No subscribe issued.")
        print(f"watching {WATCH}s, syncing on first BBO agreement ...", flush=True)
        await asyncio.sleep(WATCH)
    else:
        try:
            await nc.publish("rithmic.command", json.dumps(SUB).encode())
            await nc.flush()
            print(f"fresh subscribe {SYMBOL}:{EXCHANGE}, watching {WATCH}s ...", flush=True)
            await asyncio.sleep(WATCH)
        finally:
            await nc.publish("rithmic.command", json.dumps(UNSUB).encode())
            await nc.flush()
            await asyncio.sleep(1)

    if diverged_since is not None:
        episodes.append(time.monotonic() - diverged_since)

    mode = "PASSIVE, synced on first agreement" if passive else "FRESH SUBSCRIBE, seeded by snapshot"
    print(f"\n===== BBO vs reconstructed MBP, {SYMBOL}.{EXCHANGE} =====")
    print(f"   mode                  : {mode}")
    if not book.seeded:
        print("   NEVER SYNCED. Nothing measured.")
        if not passive:
            print("   No SNAPSHOT_IMAGE arrived on the fresh subscribe.")
        else:
            print("   The reconstructed top never once matched BBO, which is itself")
            print("   a finding: re-run longer before concluding, then investigate.")
        await nc.close()
        return 1
    if first_snapshot_at is not None:
        print(f"   seed latency          : {first_snapshot_at - started:.3f}s")
    if synced_at is not None:
        print(f"   time to first sync    : {synced_at - started:.3f}s")
    print(f"   BBO messages compared : {bbo_seen}")
    print(f"   of those, disagreeing : {bbo_mismatch}"
          f"  ({(100.0 * bbo_mismatch / bbo_seen if bbo_seen else 0):.1f} %)")
    print(f"   divergence episodes   : {len(episodes)}")
    if episodes:
        ordered = sorted(episodes)

        def pct(p):
            return ordered[min(len(ordered) - 1, int(p * len(ordered)))]

        print(f"   episode duration p50  : {pct(0.50) * 1000:.1f} ms")
        print(f"   episode duration p90  : {pct(0.90) * 1000:.1f} ms")
        print(f"   episode duration p99  : {pct(0.99) * 1000:.1f} ms")
        print(f"   episode duration max  : {ordered[-1] * 1000:.1f} ms")
        print(f"   total time diverged   : {sum(ordered):.2f}s of {WATCH}s")
        print()
        print("   The dwell threshold must sit ABOVE p99 on a healthy connection,")
        print("   or the detector fires on ordinary BBO/MBP interleaving.")
        print()
        print("   Candidate thresholds. An episode longer than the threshold is a")
        print("   FALSE re-seed on this healthy connection, and every re-seed costs")
        print("   the 0.6s to 23.6s un-seeded window measured in the study.")
        print()
        print("     threshold   false re-seeds   per hour   blind time per hour")
        for t_ms in (25, 50, 100, 200, 300, 500, 750, 1000):
            n = sum(1 for e in ordered if e * 1000.0 > t_ms)
            per_hour = n * 3600.0 / WATCH
            # 0.6s is the FASTEST re-seed measured, so this column is the
            # optimistic bound on lost coverage, not the expected one.
            blind = per_hour * 0.6
            print(f"     {t_ms:6d} ms   {n:14d}   {per_hour:8.1f}   {blind:15.1f}s")
        print()
        print("   Read the last column against 3600s. A threshold whose blind time")
        print("   is a material fraction of the hour is not usable, however good")
        print("   its detection latency looks.")
    else:
        print("   no divergence observed at all; re-run longer before trusting that")
    await nc.close()
    return 0


sys.exit(asyncio.run(main()))
