"""BENCH 3 for the heatmap feasibility study (docs/heatmap-feasibility.md).

Re-measures book convergence after §22.3 established that BENCH 1's numbers are
unusable: `probe_mbo_book.py` never resets, so three reconnects inside its
window stranded orders whose DELETEs arrived on a connection it was no longer
reading, and every book it reported was crossed.

It also answers the question §24 opened. `DepthByOrder.Types.UpdateType` has
exactly three values (NEW=1, CHANGE=2, DELETE=3): there is **no snapshot
message on the MBO stream**. The SNAPSHOT_IMAGE counted in §22.2 belongs to
MBP (template 156), a different stream with a different enum. So a per-order
book has nothing to resync from, and the only way it can recover after a
reconnect is if Rithmic re-sends the resting book as a burst of NEW messages on
resubscribe. Whether it does is measured here rather than assumed.

The convergence metric is the **orphan rate**: the share of DELETE and CHANGE
messages naming an order id we never saw a NEW for. It is the honest measure
because it asks the book the question the renderer will ask it. A book that has
converged knows about the orders the exchange is removing; one that has not
cannot, and no amount of elapsed time fixes it if the resting book is never
sent. BENCH 1's percentage was a book-size delta, which drifts towards zero
whenever arrivals and departures balance, converged or not.

Two independent discontinuity detectors, because they disagree on purpose:

  * ``reconnects`` on ``rithmic.status`` is generated live by the bridge.
  * a forward jump in ``Ssboe`` is carried by the tick stream itself.

§23 measured the tick stream running ~3 minutes behind wall clock, so the
status counter increments well BEFORE the corresponding discontinuity reaches
us in the data. Resetting the book on the status signal would therefore reset
it at the wrong moment. The data-side detector is the one the book follows; the
status one is recorded alongside so the offset between them is measurable.

Run from the HOST (scripts/ is not copied into the image)::

    python scripts/probe_mbo_resync.py --seconds 1800 --out resync.jsonl
"""

from __future__ import annotations

import argparse
import asyncio
import json
import time
from collections import defaultdict

import msgpack
import nats

# NormalizedTick integer keys (mirrors [Key(N)] in C#; see feeds/nats_feed.py).
_K_SYMBOL = 1
_K_SSBOE = 3
_K_USECS = 4
_K_ORDER_ID = 13
_K_ACTION = 14
_K_SIDE = 15
_K_PRICE = 16
_K_SIZE = 17
_K_SEQ = 18

_NEW, _CHANGE, _DELETE = 1, 2, 3
# A forward jump in exchange time larger than this is treated as a break in the
# stream. Normal inter-message spacing at RTH is milliseconds; §23 measured the
# feed advancing 3s of market time per 11.8s of wall clock, so a legitimate
# quiet patch is still far below this.
_GAP_SECONDS = 5.0


class Book:
    """One symbol's per-order book, rebuilt from scratch after every break."""

    def __init__(self) -> None:
        self.orders: dict[int, tuple[int, float, int]] = {}
        self.reset_at = 0.0          # exchange clock of the last rebuild
        self.resets = 0
        self.last_ssboe = 0.0
        # counters since the last reset
        self.n_new = 0
        self.n_change = 0
        self.n_delete = 0
        self.orphan_delete = 0
        self.orphan_change = 0
        # convergence curve: seconds-since-reset bucket -> [orphans, resolvable]
        self.curve: dict[int, list[int]] = defaultdict(lambda: [0, 0])
        # §27.10: the cumulative counters above measure orphan EVENTS, which one
        # long-resting unknown order inflates every time it is modified. These
        # measure the BOOK instead: how many distinct orders we cannot see, and
        # how much resting size sits on them. CHANGE and DELETE both carry size,
        # so an unseen order's size is knowable even though its NEW never came.
        self.orphan_size: dict[int, int] = {}   # unseen oid -> last size reported
        self.orphan_ever: set[int] = set()      # distinct oids ever orphaned
        # Council 1 finding 3: orphan_change counts EVENTS and orphan_delete
        # counts distinct orders, because an unknown CHANGE never enters
        # self.orders and so is re-counted on every later modification. This
        # counts the first sighting only, so orphan_change / this ratio is the
        # inflation factor and this is the like-for-like partner to
        # orphan_delete. Both are kept: the old column stays comparable with
        # the 2026-08-11 run.
        self.orphan_change_distinct = 0
        # NEW messages in each of the first 30s after a reset, to expose a
        # re-sent resting book if Rithmic sends one.
        self.burst: dict[int, int] = defaultdict(int)

    def reset(self) -> None:
        self.orders.clear()
        # The book is rebuilt from nothing, so nothing is resting-but-unseen any
        # more either. Leaving this populated made coverage() accumulate every
        # unseen order from every previous window (Council 1 finding 4).
        # orphan_ever is deliberately NOT cleared: it is a run-cumulative count.
        self.orphan_size.clear()
        self.resets += 1

    def apply(self, action: int, oid: int, side: int, price: float, size: int, ts: float) -> None:
        age = int(ts - self.reset_at) if self.reset_at else 0
        if action == _NEW:
            self.orders[oid] = (side, price, size)
            self.n_new += 1
            if age < 30:
                self.burst[age] += 1
        elif action == _CHANGE:
            self.n_change += 1
            known = oid in self.orders
            self.curve[age][1] += 1
            if known:
                self.orders[oid] = (side, price, size)
            else:
                self.orphan_change += 1
                self.curve[age][0] += 1
                if oid not in self.orphan_size:
                    self.orphan_change_distinct += 1
                self.orphan_ever.add(oid)
                self.orphan_size[oid] = size
        elif action == _DELETE:
            self.n_delete += 1
            known = oid in self.orders
            self.curve[age][1] += 1
            if known:
                del self.orders[oid]
            else:
                self.orphan_delete += 1
                self.curve[age][0] += 1
                self.orphan_ever.add(oid)
                # It is gone from the exchange book, so it no longer counts as
                # invisible RESTING size, only as an invisible order we saw once.
                self.orphan_size.pop(oid, None)

    def coverage(self) -> tuple[int, int, int, int, float]:
        """Visible vs invisible resting book, by order count and by size.

        Returns ``(known_orders, unseen_orders, known_size, unseen_size,
        invisible_size_share)``. The last value is the one that decides whether
        a heatmap can be drawn: it is the fraction of currently-resting size
        that we know exists but cannot place, because its NEW never arrived.
        A renderer cannot shade what it cannot place, so this is the share of
        the picture that would simply be missing.
        """
        known_size = sum(sz for _, _, sz in self.orders.values())
        unseen_size = sum(self.orphan_size.values())
        total = known_size + unseen_size
        return (
            len(self.orders),
            len(self.orphan_size),
            known_size,
            unseen_size,
            (unseen_size / total) if total else 0.0,
        )

    def shape(self) -> tuple[int, int, float, float, bool]:
        bids = [p for s, p, _ in self.orders.values() if s == 1]
        asks = [p for s, p, _ in self.orders.values() if s == 2]
        if not bids or not asks:
            return len(bids), len(asks), 0.0, 0.0, False
        bb, ba = max(bids), min(asks)
        return len(bids), len(asks), bb, ba, bb >= ba


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="nats://localhost:4222")
    ap.add_argument("--seconds", type=int, default=1800)
    ap.add_argument("--interval", type=int, default=120)
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    # nats-py drops messages silently when a subscription's pending queue fills
    # and no error_cb is set. At the 6,393 msg/s bursts measured in §29.2 that is
    # not negligible, and a silent drop here reads as feed loss in the output.
    nats_errors: list[str] = []

    async def on_nats_error(e: Exception) -> None:
        nats_errors.append(repr(e))
        print(f"NATS ERROR (probe-side, not feed loss): {e!r}", flush=True)

    nc = await nats.connect(args.url, error_cb=on_nats_error)
    print(f"connected {args.url}; sampling {args.seconds}s", flush=True)

    books: dict[str, Book] = defaultdict(Book)
    status_reconnects: list[tuple[float, int]] = []
    data_breaks: list[tuple[str, float, float]] = []   # symbol, wall, gap
    seen_reconnects: dict[str, int] = {}

    # Written as the run proceeds rather than at the end. The Docker engine
    # wedged mid-capture on 2026-08-11 and killed a window that existed only in
    # memory. Counters here are cumulative, so each snapshot supersedes the
    # last and a truncated file is still a complete answer up to its final row.
    out_fh = open(args.out, "a", encoding="utf-8", buffering=1) if args.out else None
    # Append mode with no marker let the 2026-08-11 file carry three data_break
    # rows from a previous invocation, which moved a re-derived delivered
    # fraction by 10 points (Council 1 finding 11). Every row after this line
    # belongs to this run.
    if out_fh is not None:
        out_fh.write(json.dumps({
            "run_start": int(time.time()), "seconds": args.seconds,
            "interval": args.interval, "gap_seconds": _GAP_SECONDS,
        }) + "\n")
        out_fh.flush()

    def snapshot(elapsed: int) -> None:
        if out_fh is None:
            return
        for sym, bk in sorted(books.items()):
            nb, na, bb, ba, crossed = bk.shape()
            known_n, unseen_n, known_sz, unseen_sz, invisible = bk.coverage()
            out_fh.write(json.dumps({
                "t": int(time.time()), "elapsed": elapsed, "symbol": sym,
                "new": bk.n_new, "change": bk.n_change, "delete": bk.n_delete,
                "orphan_delete": bk.orphan_delete, "orphan_change": bk.orphan_change,
                # Council 1 finding 4: these were recorded but never written out,
                # so a re-run produced exactly the same file as the last one.
                "orphan_change_distinct": bk.orphan_change_distinct,
                "orphan_ever": len(bk.orphan_ever),
                "unseen_resting_orders": unseen_n,
                "known_resting_size": known_sz,
                "unseen_resting_size": unseen_sz,
                "invisible_size_share": round(invisible, 6),
                "resets": bk.resets, "orders": len(bk.orders),
                "bid_levels": nb, "ask_levels": na,
                "best_bid": bb, "best_ask": ba, "crossed": crossed,
                "curve": {str(k): v for k, v in sorted(bk.curve.items())},
                "burst": {str(k): v for k, v in sorted(bk.burst.items())},
            }) + "\n")
        out_fh.flush()

    async def on_mbo(msg) -> None:
        d = msgpack.unpackb(msg.data, raw=False, strict_map_key=False)
        sym = d[_K_SYMBOL]
        ts = d[_K_SSBOE] + d[_K_USECS] / 1e6
        bk = books[sym]
        if bk.last_ssboe and ts - bk.last_ssboe > _GAP_SECONDS:
            data_breaks.append((sym, time.time(), ts - bk.last_ssboe))
            if out_fh is not None:
                out_fh.write(json.dumps({
                    "t": int(time.time()), "data_break": sym,
                    "gap": ts - bk.last_ssboe, "orders_discarded": len(bk.orders),
                }) + "\n")
                out_fh.flush()
            bk.reset()
            bk.reset_at = ts
        elif not bk.reset_at:
            bk.reset_at = ts
        bk.last_ssboe = ts
        bk.apply(d[_K_ACTION], d[_K_ORDER_ID], d[_K_SIDE], d[_K_PRICE], d[_K_SIZE], ts)

    async def on_status(msg) -> None:
        try:
            s = json.loads(msg.data.decode())
        except Exception:
            return
        rc = s.get("reconnects")
        if rc is None:
            return
        prev = seen_reconnects.get("r")
        if prev is not None and rc > prev:
            status_reconnects.append((time.time(), int(rc)))
            print(f"  !! status reconnects -> {rc}", flush=True)
        seen_reconnects["r"] = rc

    await nc.subscribe("rithmic.mbo.>", cb=on_mbo)
    await nc.subscribe("rithmic.status", cb=on_status)

    start = time.time()
    while time.time() - start < args.seconds:
        await asyncio.sleep(args.interval)
        el = int(time.time() - start)
        for sym in sorted(books):
            bk = books[sym]
            nb, na, bb, ba, crossed = bk.shape()
            tot = bk.orphan_delete + bk.orphan_change
            den = bk.n_delete + bk.n_change
            print(
                f"[{el:5d}s] {sym:<6} orders={len(bk.orders):<6} bid/ask lvls={nb}/{na} "
                f"bb={bb:.2f} ba={ba:.2f} crossed={crossed} resets={bk.resets} "
                f"orphan={tot}/{den} ({100.0 * tot / den if den else 0:.2f}%)",
                flush=True,
            )
        snapshot(el)

    await nc.drain()
    snapshot(int(time.time() - start))

    print("\n" + "=" * 72)
    print(f"BENCH 3 RESULT  ({int(time.time() - start)}s observed)")
    print("=" * 72)

    for sym in sorted(books):
        bk = books[sym]
        nb, na, bb, ba, crossed = bk.shape()
        den = bk.n_delete + bk.n_change
        orph = bk.orphan_delete + bk.orphan_change
        print(f"\n-- {sym} --")
        print(f"  messages      NEW={bk.n_new} CHANGE={bk.n_change} DELETE={bk.n_delete}")
        print(f"  resets        {bk.resets} (data-side breaks)")
        print(f"  final book    {len(bk.orders)} orders, {nb} bid / {na} ask levels")
        print(f"  final touch   bid={bb:.2f} ask={ba:.2f} crossed={crossed}")
        print(f"  orphan total  {orph}/{den} ({100.0 * orph / den if den else 0:.2f}%)"
              f"  [delete={bk.orphan_delete} change={bk.orphan_change}]")
        print("  convergence, orphan share by age since reset (seconds):")
        row = []
        for age in sorted(bk.curve)[:24]:
            o, t = bk.curve[age]
            row.append(f"{age}s:{100.0 * o / t if t else 0:.0f}%")
        print("    " + "  ".join(row) if row else "    (no data)")
        if bk.burst:
            first = [bk.burst.get(a, 0) for a in range(10)]
            print(f"  NEW in first 10s after a reset: {first}")

    print(f"\n-- discontinuities --\n  data-side breaks: {len(data_breaks)}")
    for sym, wall, gap in data_breaks[:12]:
        print(f"    {sym} at {time.strftime('%H:%M:%S', time.gmtime(wall))}Z gap={gap:.1f}s")
    print(f"  status-side reconnects: {len(status_reconnects)}")
    for wall, rc in status_reconnects[:12]:
        print(f"    #{rc} at {time.strftime('%H:%M:%S', time.gmtime(wall))}Z")

    print(
        "\nREAD: orphan share falling towards 0 with age => the book converges and a\n"
        "renderer can trust it after a bounded warm-up. Orphan share flat and non-zero\n"
        "=> the resting book is never sent, the reconstruction is permanently partial,\n"
        "and an MBO heatmap cannot be made correct without a snapshot the feed lacks.\n"
        "A large NEW burst in the first seconds after a reset is Rithmic re-sending the\n"
        "resting book, which would be the missing snapshot in all but name."
    )

    if out_fh is not None:
        out_fh.write(json.dumps({"data_breaks": len(data_breaks),
                                 "status_reconnects": len(status_reconnects)}) + "\n")
        out_fh.close()
        print(f"\nwritten to {args.out} (snapshots appended throughout the run)")


if __name__ == "__main__":
    asyncio.run(main())
