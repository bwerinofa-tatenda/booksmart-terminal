"""BENCH 1: reconstruct the order book from the MBO stream and measure it.

BENCH 0 (scripts/probe_mbo_load.py) established that template 160 arrives and
how fast. It did not establish that the messages are *sufficient* to maintain a
book, which is the only thing the heatmap actually needs. This does that, by
building the book and reporting what it looks like.

Message rates are session-sensitive, so BENCH 0 must be re-run during RTH. The
questions here are structural and answerable in any open session:

1. **Depth.** How many distinct price levels rest on each side? This is the
   height of the heatmap, and MBP could only ever see 1 level.
2. **Convergence.** We join mid-session with an empty book, so early DELETEs
   and CHANGEs reference orders we never saw. If that rate decays, the book is
   converging and the warm-up is bounded. If it does not, we need a snapshot.
3. **Sequence integrity.** Are SequenceNumbers contiguous per symbol? Gaps are
   the recovery problem, and nothing in the bridge currently detects them.
4. **Field completeness.** Does every NEW carry an order id, a price and a
   size? A book cannot be maintained without all three.

Run from the HOST against the compose network::

    docker run --rm --network booksmart_default \
      -v "$PWD/scripts:/probe:ro" booksmart-booksmart \
      python /probe/probe_mbo_book.py --url nats://nats:4222 --seconds 120
"""

from __future__ import annotations

import argparse
import asyncio
import time
from collections import defaultdict

import msgpack
import nats

_K_SYMBOL = 1
_K_ORDER_ID = 13
_K_ACTION = 14
_K_SIDE = 15
_K_PRICE = 16
_K_SIZE = 17
_K_SEQ = 18

_NEW, _CHANGE, _DELETE = 1, 2, 3
_BUY, _SELL = 1, 2


def _field(tick: list, idx: int, default):
    """NormalizedTick is MessagePack'd as an ARRAY, since its [Key(N)] indices
    are contiguous from 0. Index defensively: a shorter array simply means the
    trailing fields were default-valued."""
    if idx < len(tick):
        value = tick[idx]
        return default if value is None else value
    return default


class Book:
    """One symbol's order book, keyed by exchange order id."""

    def __init__(self) -> None:
        # order_id -> (side, price, size)
        self.orders: dict[str, tuple[int, float, int]] = {}
        self.unknown_delete = 0
        self.unknown_change = 0
        self.applied = 0
        # Missing-field counts on NEW, which is the only action that must
        # carry a complete order.
        self.no_id = 0
        self.no_price = 0
        self.no_size = 0
        # Sequence continuity.
        self.last_seq: int | None = None
        self.seq_gaps = 0
        self.seq_skipped = 0
        self.seq_regressions = 0
        self.seq_zero = 0
        # Distribution of sequence deltas. This is the discriminator between
        # "we lose bursts of our own updates" (mostly 1, rare big jumps) and
        # "the counter is shared with flows we do not subscribe to" (uniformly
        # greater than 1). The two have opposite consequences for correctness.
        self.seq_deltas: dict[str, int] = defaultdict(int)
        # Per-10s convergence buckets: bucket -> unknown-reference count.
        self.unknown_by_bucket: dict[int, int] = defaultdict(int)
        self.actions_by_bucket: dict[int, int] = defaultdict(int)
        # Peak observed book shape.
        self.max_bid_levels = 0
        self.max_ask_levels = 0
        self.max_orders = 0

    def apply(self, tick: list, bucket: int) -> None:
        action = _field(tick, _K_ACTION, 0)
        oid = _field(tick, _K_ORDER_ID, "") or ""
        side = _field(tick, _K_SIDE, 0)
        price = _field(tick, _K_PRICE, 0.0)
        size = _field(tick, _K_SIZE, 0)
        seq = _field(tick, _K_SEQ, 0)

        self.applied += 1
        self.actions_by_bucket[bucket] += 1
        self._track_seq(seq)

        if action == _NEW:
            if not oid:
                self.no_id += 1
            if not price:
                self.no_price += 1
            if not size:
                self.no_size += 1
            if oid:
                self.orders[oid] = (side, price, size)
        elif action == _CHANGE:
            if oid in self.orders:
                prev_side, prev_price, _ = self.orders[oid]
                # A CHANGE may move price as well as size; fall back to the
                # stored values when the update omits them.
                self.orders[oid] = (
                    side or prev_side,
                    price or prev_price,
                    size,
                )
            else:
                self.unknown_change += 1
                self.unknown_by_bucket[bucket] += 1
                if oid:
                    self.orders[oid] = (side, price, size)
        elif action == _DELETE:
            if self.orders.pop(oid, None) is None:
                self.unknown_delete += 1
                self.unknown_by_bucket[bucket] += 1

        bids, asks = self.levels()
        self.max_bid_levels = max(self.max_bid_levels, len(bids))
        self.max_ask_levels = max(self.max_ask_levels, len(asks))
        self.max_orders = max(self.max_orders, len(self.orders))

    def _track_seq(self, seq: int) -> None:
        if not seq:
            self.seq_zero += 1
            return
        if self.last_seq is not None:
            delta = seq - self.last_seq
            if delta < 0:
                self.seq_regressions += 1
            elif delta > 1:
                self.seq_gaps += 1
                self.seq_skipped += delta - 1
            self.seq_deltas[_delta_bucket(delta)] += 1
        self.last_seq = seq

    def levels(self) -> tuple[dict[float, int], dict[float, int]]:
        """Aggregate resting orders into price levels, per side."""
        bids: dict[float, int] = defaultdict(int)
        asks: dict[float, int] = defaultdict(int)
        for side, price, size in self.orders.values():
            if not price:
                continue
            (bids if side == _BUY else asks)[price] += size
        return bids, asks


_DELTA_BUCKETS = ("0", "1", "2", "3", "4-5", "6-10", "11-50", "51+")


def _delta_bucket(delta: int) -> str:
    if delta <= 0:
        return "0"
    if delta <= 3:
        return str(delta)
    if delta <= 5:
        return "4-5"
    if delta <= 10:
        return "6-10"
    if delta <= 50:
        return "11-50"
    return "51+"


def _inferred_tick(prices: list[float]) -> float:
    """Smallest positive gap between adjacent distinct prices."""
    if len(prices) < 2:
        return 0.0
    ordered = sorted(prices)
    gaps = [b - a for a, b in zip(ordered, ordered[1:], strict=False) if b - a > 1e-9]
    return min(gaps) if gaps else 0.0


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="nats://localhost:4222")
    ap.add_argument("--seconds", type=int, default=120)
    args = ap.parse_args()

    books: dict[str, Book] = defaultdict(Book)
    started = time.time()
    decode_errors = 0

    nc = await nats.connect(args.url, name="heatmap-bench1")
    print(f"connected {args.url}; reconstructing books for {args.seconds}s", flush=True)

    async def on_mbo(msg) -> None:
        nonlocal decode_errors
        try:
            tick = msgpack.unpackb(msg.data, raw=False, strict_map_key=False)
        except Exception:  # noqa: BLE001 - one bad tick must not stop the probe
            decode_errors += 1
            return
        symbol = _field(tick, _K_SYMBOL, "") or msg.subject.split(".")[2]
        bucket = int(time.time() - started) // 10
        books[symbol].apply(tick, bucket)

    await nc.subscribe("rithmic.mbo.>", cb=on_mbo)

    while time.time() - started < args.seconds:
        await asyncio.sleep(5)
        shape = {
            s: f"{len(b.orders)}o/{len(b.levels()[0])}b/{len(b.levels()[1])}a"
            for s, b in sorted(books.items())
        }
        print(f"[{int(time.time() - started):4d}s] {shape}", flush=True)

    await nc.drain()
    report(books, time.time() - started, decode_errors)


def report(books: dict[str, Book], elapsed: float, decode_errors: int) -> None:
    print("\n" + "=" * 78)
    print(f"BENCH 1: MBO BOOK RECONSTRUCTION  ({elapsed:.0f}s observed)")
    print("=" * 78)

    if not books:
        print("\n  NO MBO messages observed.")
        return

    print("\n-- final book shape (the heatmap's height) --")
    print(f"{'symbol':<10}{'orders':>8}{'bid lvl':>9}{'ask lvl':>9}"
          f"{'span':>12}{'tick':>8}{'lvls@peak':>11}")
    for sym, b in sorted(books.items()):
        bids, asks = b.levels()
        prices = list(bids) + list(asks)
        span = (max(prices) - min(prices)) if prices else 0.0
        tick = _inferred_tick(prices)
        span_ticks = f"{span / tick:.0f}t" if tick else f"{span:.2f}"
        print(f"{sym:<10}{len(b.orders):>8}{len(bids):>9}{len(asks):>9}"
              f"{span_ticks:>12}{tick:>8.2f}"
              f"{b.max_bid_levels + b.max_ask_levels:>11}")

    print("\n-- near-market depth (the part that actually gets rendered) --")
    print(f"{'symbol':<10}{'best bid':>11}{'best ask':>11}"
          f"{'bid<=20t':>10}{'ask<=20t':>10}{'bid<=50t':>10}{'ask<=50t':>10}")
    for sym, b in sorted(books.items()):
        bids, asks = b.levels()
        if not bids or not asks:
            print(f"{sym:<10}  (one side empty)")
            continue
        best_bid, best_ask = max(bids), min(asks)
        tick = _inferred_tick(list(bids) + list(asks)) or 1.0
        near = []
        for window in (20, 50):
            near.append(sum(1 for p in bids if (best_bid - p) / tick <= window))
            near.append(sum(1 for p in asks if (p - best_ask) / tick <= window))
        print(f"{sym:<10}{best_bid:>11.2f}{best_ask:>11.2f}"
              f"{near[0]:>10}{near[1]:>10}{near[2]:>10}{near[3]:>10}")

    print("\n-- convergence: references to orders we never saw, per 10s bucket --")
    print("   (decaying toward 0 = book converging, no snapshot needed)")
    for sym, b in sorted(books.items()):
        buckets = sorted(set(b.unknown_by_bucket) | set(b.actions_by_bucket))
        series = []
        for k in buckets[:12]:
            unknown = b.unknown_by_bucket.get(k, 0)
            total = b.actions_by_bucket.get(k, 0)
            pct = (100.0 * unknown / total) if total else 0.0
            series.append(f"{pct:.0f}%")
        print(f"  {sym:<8} {' '.join(series)}")
        print(f"           unknown DELETE={b.unknown_delete}  "
              f"unknown CHANGE={b.unknown_change}  applied={b.applied}")

    print("\n-- sequence integrity (nothing in the bridge detects this today) --")
    for sym, b in sorted(books.items()):
        print(f"  {sym:<8} gaps={b.seq_gaps} skipped={b.seq_skipped} "
              f"regressions={b.seq_regressions} zero_or_absent={b.seq_zero} "
              f"last={b.last_seq}")

    print("\n-- sequence delta distribution (the discriminator) --")
    print("   delta==1 dominant => contiguous, so gaps are real losses of our own data")
    print("   delta>1 dominant  => counter is shared with flows we never receive")
    print(f"{'symbol':<10}" + "".join(f"{b:>8}" for b in _DELTA_BUCKETS))
    for sym, b in sorted(books.items()):
        total = sum(b.seq_deltas.values()) or 1
        row = "".join(
            f"{100.0 * b.seq_deltas.get(k, 0) / total:>7.1f}%" for k in _DELTA_BUCKETS
        )
        print(f"{sym:<10}{row}")

    print("\n-- field completeness on NEW (all three are required) --")
    for sym, b in sorted(books.items()):
        flag = "OK" if not (b.no_id or b.no_price or b.no_size) else "INCOMPLETE"
        print(f"  {sym:<8} missing id={b.no_id} price={b.no_price} "
              f"size={b.no_size}  [{flag}]")

    if decode_errors:
        print(f"\n  decode errors: {decode_errors}")


if __name__ == "__main__":
    asyncio.run(main())
