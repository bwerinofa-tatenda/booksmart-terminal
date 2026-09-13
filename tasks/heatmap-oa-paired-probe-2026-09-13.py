"""O-A's after figure: `dropped` at quantum 1 and at the shipped quantum, off one book.

tasks/heatmap-price-per-row-2026-09-10.md O-A holds the reasoning. Two production
ColumnSamplers share one OrderBook and are sampled back to back on every 50 ms slot
with no await between them, so both arms read the identical book. Each arm reports
its live frames and its tier-0 roll-ups, which are the stored format. Start it
before the 22:00Z reopen: the reopen's snapshot image is what seeds the book, and a
book that never sees one is a lower bound on depth. Run it inside the compose
network, because the host cannot reach NATS (D323)::

    docker run --rm --network booksmart_default -v "<repo>/tasks:/probe:ro" \
      -e NATS_URL=nats://nats:4222 booksmart-booksmart-nq \
      python /probe/heatmap-oa-paired-probe-2026-09-13.py NQU6 CME 3600 1800
"""

from __future__ import annotations

import asyncio
import os
import statistics
import sys
import time
from datetime import datetime, timezone

import msgpack
import nats

from booksmart.core.types import BBO
from booksmart.feeds.rithmic.order_book import OrderBook, SeedState
from booksmart.heatmap.column import (
    FLAG_NO_MID,
    FLAG_PARTIAL,
    FLAG_UNCONFIRMED,
    FLAG_UNSEEDED,
    decode_header,
)
from booksmart.heatmap.sampler import ColumnSampler
from booksmart.products.registry import get_product_for_symbol

INTERVAL_MS = 50
PROGRESS_EVERY_S = 300

# O-A's before figure, stored tier-0 NQ at quantum 1 and band 2048, 2026-09-07 to 09-10.
BEFORE_MEAN_DROPPED = 849.1
BEFORE_DROPPED_PCT = 56.69
BEFORE_COLUMNS = 290_420

# Frame keys as scripts/probe_column_stream.py decodes them, copied so this file
# runs from a mount that carries nothing else.
_TICK_BBO = 2
_TICK_MBP = 4
_MBP_SNAPSHOT = 3
_K_TYPE = 0
_K_BID_PRICE = 9
_K_BID_SIZE = 10
_K_ASK_PRICE = 11
_K_ASK_SIZE = 12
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


def _pct(values, q):
    if not values:
        return 0.0
    ordered = sorted(values)
    return float(ordered[min(len(ordered) - 1, int(q * len(ordered)))])


def _utc(ms=None):
    moment = datetime.now(timezone.utc) if ms is None else datetime.fromtimestamp(
        ms / 1000, tz=timezone.utc
    )
    return moment.isoformat(timespec="seconds")


class Arm:
    """One quantum's sampler, and what its live and tier-0 frames said."""

    def __init__(self, book, spec, price_per_row):
        self.price_per_row = price_per_row
        self.sampler = ColumnSampler(
            book,
            spec.tick_size,
            row_count=spec.heatmap_band_rows,
            interval_ms=INTERVAL_MS,
            price_per_row=price_per_row,
            tiers=(1,),
        )
        self.live_mids: list[int | None] = []
        self.live_dropped: list[int] = []
        self.live_levels: list[int] = []
        self.rows: list[tuple[int, int, int, int]] = []

    def take(self, slot_ms):
        header = decode_header(self.sampler.sample(slot_ms, emit=self._on_emit))
        if header.flags & FLAG_NO_MID:
            self.live_mids.append(None)
            return
        self.live_mids.append(header.mid_tick)
        self.live_dropped.append(header.dropped)
        self.live_levels.append(header.level_count)

    def _on_emit(self, frame, ts_ms, tier):
        if tier == 0:
            header = decode_header(frame)
            self.rows.append((ts_ms, header.dropped, header.level_count, header.flags))


def _describe(label, dropped, levels):
    if not dropped:
        print(f"   {label:<26}: no columns")
        return
    print(
        f"   {label:<26}: {len(dropped)} columns, dropped mean {statistics.fmean(dropped):.1f}"
        f" p50 {_pct(dropped, 0.5):.0f} p90 {_pct(dropped, 0.9):.0f} max {max(dropped)},"
        f" level_count mean {statistics.fmean(levels):.1f}"
    )


async def main() -> int:
    symbol = sys.argv[1] if len(sys.argv) > 1 else "NQU6"
    exchange = sys.argv[2] if len(sys.argv) > 2 else "CME"
    watch = int(sys.argv[3]) if len(sys.argv) > 3 else 3600
    wait = int(sys.argv[4]) if len(sys.argv) > 4 else 1800

    spec = get_product_for_symbol(symbol)
    quanta = (1, spec.heatmap_price_per_row)
    if quanta[0] == quanta[1]:
        print(f"{symbol} ships quantum 1, so there is nothing to pair. Nothing measured.")
        return 1

    nc = await nats.connect(os.environ.get("NATS_URL", "nats://localhost:4222"))
    book = OrderBook()
    seen = {"mbp": 0, "snapshots": 0}
    synced = False

    async def on_mbp(m):
        msg = _unpack(m.data)
        if msg is None or msg.get(_K_TYPE) != _TICK_MBP:
            return
        seen["mbp"] += 1
        update_type = int(msg.get(_K_MBP_UPDATE_TYPE) or 0)
        if update_type == _MBP_SNAPSHOT:
            seen["snapshots"] += 1
            print(f"{_utc()} snapshot image received", flush=True)
        book.replace_mbp_levels(
            _levels(msg, _K_MBP_BID_PRICES, _K_MBP_BID_SIZES),
            _levels(msg, _K_MBP_ASK_PRICES, _K_MBP_ASK_SIZES),
            update_type,
        )

    async def on_bbo(m):
        nonlocal synced
        msg = _unpack(m.data)
        if msg is None or msg.get(_K_TYPE) != _TICK_BBO:
            return
        bid, ask = msg.get(_K_BID_PRICE), msg.get(_K_ASK_PRICE)
        if not bid or not ask:
            return
        book.update_bbo(
            BBO(
                bid=float(bid),
                bid_size=int(msg.get(_K_BID_SIZE) or 0),
                ask=float(ask),
                ask_size=int(msg.get(_K_ASK_SIZE) or 0),
                timestamp=datetime.now(timezone.utc),
            )
        )
        rb, ra = book.best_bid_ask()
        if not synced and rb is not None and ra is not None:
            synced = abs(rb - float(bid)) < 1e-9 and abs(ra - float(ask)) < 1e-9

    await nc.subscribe(f"rithmic.mbp.{symbol}.{exchange}", cb=on_mbp)
    await nc.subscribe(f"rithmic.bbo.{symbol}.{exchange}", cb=on_bbo)
    print(
        f"{_utc()} PASSIVE on {symbol}.{exchange}, tick {spec.tick_size}, band"
        f" {spec.heatmap_band_rows} rows, quanta {quanta[0]} and {quanta[1]}; waiting up to"
        f" {wait}s for a seeded book that agrees with the BBO",
        flush=True,
    )
    waited_from = time.monotonic()
    while time.monotonic() - waited_from < wait:
        if synced and book.seed_state() is SeedState.SEEDED:
            break
        await asyncio.sleep(0.5)
    if not synced:
        print(f"{_utc()} no BBO-synced book in {wait}s ({seen['mbp']} MBP). Nothing measured.")
        await nc.close()
        return 1
    if book.seed_state() is not SeedState.SEEDED:
        print(f"{_utc()} WARNING: no snapshot image seeded the book, so depth is a LOWER BOUND.")

    arms = [Arm(book, spec, q) for q in quanta]
    print(f"{_utc()} measuring for {watch}s", flush=True)
    started = time.monotonic()
    reported = 0.0
    while (elapsed := time.monotonic() - started) < watch:
        now_ms = int(time.time() * 1000)
        slot_ms = (now_ms // INTERVAL_MS + 1) * INTERVAL_MS
        await asyncio.sleep((slot_ms - now_ms) / 1000)
        # No await between the two calls, so no NATS callback can move the book.
        for arm in arms:
            arm.take(slot_ms)
        if elapsed - reported >= PROGRESS_EVERY_S:
            reported = elapsed
            print(f"{_utc()} t={elapsed:.0f}s, {len(arms[0].rows)} tier-0 rows", flush=True)
    await nc.close()

    base, coarse = arms
    mid_mismatches = sum(
        1 for a, b in zip(base.live_mids, coarse.live_mids, strict=True) if a != b
    )
    stamps_agree = [r[0] for r in base.rows] == [r[0] for r in coarse.rows]
    pairs = [
        (b, c) for b, c in zip(base.rows, coarse.rows, strict=True) if not b[3] & FLAG_NO_MID
    ]

    print(f"\n===== O-A paired, {symbol}.{exchange} =====")
    print(f"   MBP messages / snapshots  : {seen['mbp']} / {seen['snapshots']}")
    print(f"   live slots sampled        : {len(base.live_mids)}")
    print(f"   PAIRING mid mismatches    : {mid_mismatches} (must be 0)")
    print(f"   PAIRING tier-0 stamps     : {'agree' if stamps_agree else 'DISAGREE'}")
    if mid_mismatches or not stamps_agree or len(pairs) < 2:
        print("   The arms did not read one book, or too few columns. Nothing measured.")
        return 1

    first_ms, last_ms = pairs[0][0][0], pairs[-1][0][0]
    seeded = sum(1 for b, _ in pairs if not b[3] & (FLAG_UNSEEDED | FLAG_UNCONFIRMED))
    partial = sum(1 for b, _ in pairs if b[3] & FLAG_PARTIAL)
    print(f"   tier-0 window (row ts)    : {_utc(first_ms)} to {_utc(last_ms)}")
    print(f"   tier-0 columns with a mid : {len(pairs)}, seeded {seeded}, partial {partial}")

    print("\n   -- live frames, one per 50 ms slot --")
    for arm in arms:
        _describe(f"quantum {arm.price_per_row}", arm.live_dropped, arm.live_levels)

    print("\n   -- tier-0 roll-ups, the stored format --")
    q1_dropped = [b[1] for b, _ in pairs]
    qn_dropped = [c[1] for _, c in pairs]
    _describe("quantum 1", q1_dropped, [b[2] for b, _ in pairs])
    _describe(f"quantum {quanta[1]}", qn_dropped, [c[2] for _, c in pairs])
    diffs = [b - c for b, c in zip(q1_dropped, qn_dropped, strict=True)]
    print(f"   paired difference q1 - q{quanta[1]}  : mean {statistics.fmean(diffs):.1f} per column")
    if sum(q1_dropped):
        kept = 100.0 * (1 - sum(qn_dropped) / sum(q1_dropped))
        print(f"   q1 dropped levels q{quanta[1]} keeps : {kept:.2f} %")
    q1_offered = sum(q1_dropped) + sum(b[2] for b, _ in pairs)
    print(
        f"   q1 dropped share          : {100.0 * sum(q1_dropped) / max(1, q1_offered):.2f} %"
        " (quantum 1 ONLY; level_count changes meaning at a coarser quantum)"
    )
    print(
        f"   before figure (stored q1) : mean {BEFORE_MEAN_DROPPED} per column,"
        f" {BEFORE_DROPPED_PCT} %, over {BEFORE_COLUMNS} columns"
    )

    print(f"\n   -- production twin of the quantum {quanta[1]} arm, run this next --")
    print(
        "   select count(*), round(avg(dropped), 1) from public.heatmap_columns"
        f" where instrument = '{symbol}' and tier = 0 and get_byte(frame, 5) & 128 = 0"
        f" and ts between '{_utc(first_ms)}' and '{_utc(last_ms)}';"
    )
    print(
        f"   the probe read {len(pairs)} columns at mean {statistics.fmean(qn_dropped):.1f};"
        " the gap is how far this book is from production's"
    )
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
