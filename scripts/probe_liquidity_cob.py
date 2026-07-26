"""Probe: reconstruct the MBP book from NATS and diagnose COB divergence/inflation.

Replicates the exact semantics of src/booksmart/feeds/rithmic/order_book.py
(replace_mbp_levels) + nats_feed.py MBP parsing, while recording diagnostics:

- update_type / levels-per-frame / size histograms
- delete (size=0) coverage by distance from mid
- insert vs overwrite counts, distinct touched prices
- per-level last-update ages at end (stale-retention signal)
- tick-alignment violations and near-duplicate float price keys
- watchlist event log for specific Bookmap shelf prices
- final ladders: $2.50 bins (Bookmap row granularity) and $2.00 bins (our
  funnel granularity), per side, with sums/level counts/ages
- the top-5-per-side $2.00 bin sums (= what the Telegram snapshot would show
  as Contracts if those bins won selection)

Run inside the app container (needs msgpack + nats-py + NATS_URL):
    docker cp scripts/probe_liquidity_cob.py booksmart-booksmart-1:/tmp/probe_cob.py
    docker exec booksmart-booksmart-1 python /tmp/probe_cob.py 560
Writes a JSON summary to stdout and the full book to /tmp/probe_book.json.
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
import time
from collections import Counter

import msgpack
import nats

DURATION = float(sys.argv[1]) if len(sys.argv) > 1 else 560.0
TICK = 0.10
WATCH = (4450.0, 4440.0, 4515.0, 4535.0, 4550.0, 4555.0)
WATCH_EPS = 0.001

# NormalizedTick MessagePack keys (NormalizedTick.cs / nats_feed.py)
K_BID_PRICE, K_ASK_PRICE = 9, 11
K_MBP_BP, K_MBP_BS, K_MBP_AP, K_MBP_AS, K_MBP_UT = 19, 20, 21, 22, 23


def parse_side(prices, sizes):
    """Mirror nats_feed.py's row filter (keeps size==0 rows for deletes).

    NOT strict, unlike the production decoder it mirrors: this is the diagnostic
    that exists to FIND malformed bridge frames, and it has to survive one to
    report it.
    """
    rows = []
    for p, s in zip(prices or [], sizes or [], strict=False):
        if p and p > 0 and s is not None and s >= 0:
            rows.append((float(p), int(s)))
    return rows


def field_getter(d):
    """Mirror nats_feed.py:783-789 — C# int-keyed MessagePackObject arrives as an
    ARRAY indexed by key number; accept dict too for forward-compatibility."""
    if isinstance(d, (list, tuple)):
        return lambda k, default=None: d[k] if k < len(d) else default
    return lambda k, default=None: d.get(k, default)


class ProbeBook:
    """Mirror of OrderBook.replace_mbp_levels / _set_mbp_level semantics."""

    def __init__(self) -> None:
        self.levels: dict[tuple[float, str], int] = {}
        self.meta: dict[tuple[float, str], dict] = {}  # first_seen, last_update, updates
        self.batch_active = False
        self.batch_bids: dict[float, int] = {}
        self.batch_asks: dict[float, int] = {}
        # diagnostics
        self.clears = 0
        self.deletes = 0
        self.deletes_unknown_level = 0  # size=0 for a price we never held
        self.delete_dist = Counter()
        self.inserts = 0
        self.overwrites = 0
        self.touched: set[tuple[float, str]] = set()
        self.watch_log: list[dict] = []
        self.start_wall: float | None = None

    @staticmethod
    def _dist_bucket(price: float, mid: float | None) -> str:
        if mid is None:
            return "unknown"
        d = abs(price - mid)
        for lim, name in ((1, "<$1"), (5, "$1-5"), (20, "$5-20"), (50, "$20-50")):
            if d < lim:
                return name
        return ">$50"

    def _watch(self, price: float, side: str, size: int, ut: int, t: float) -> None:
        t_s = round(t - self.start_wall, 1) if self.start_wall is not None else round(t, 1)
        for w in WATCH:
            if abs(price - w) < WATCH_EPS and len(self.watch_log) < 400:
                self.watch_log.append(
                    {"t_s": t_s, "price": price, "side": side, "size": size, "ut": ut}
                )

    def _merge(self, target: dict[float, int], rows) -> None:
        for price, size in rows:
            if price <= 0:
                continue
            target[price] = size

    def _apply(self, bids, asks, now: float, mid: float | None, ut: int) -> None:
        for price, size in bids:
            self._set(price, "BUY", size, now, mid, ut)
        for price, size in asks:
            self._set(price, "SELL", size, now, mid, ut)

    def _set(self, price: float, side: str, size: int, now: float, mid: float | None, ut: int) -> None:
        if price <= 0:
            return
        key = (price, side)
        self.touched.add(key)
        self._watch(price, side, size, ut, now)
        if size <= 0:
            if key in self.levels:
                self.levels.pop(key)
                self.meta.pop(key, None)
                self.deletes += 1
                self.delete_dist[self._dist_bucket(price, mid)] += 1
            else:
                self.deletes_unknown_level += 1
            return
        if key in self.levels:
            self.overwrites += 1
            m = self.meta[key]
            m["last_update"] = now
            m["updates"] += 1
        else:
            self.inserts += 1
            self.meta[key] = {"first_seen": now, "last_update": now, "updates": 1}
        self.levels[key] = size

    def apply_frame(self, bids, asks, ut: int, now: float, mid: float | None) -> None:
        """Mirror order_book.py:127-183 exactly."""
        if ut in (1, 2):
            self.levels.clear()
            self.meta.clear()
            self.batch_active = False
            self.batch_bids.clear()
            self.batch_asks.clear()
            self.clears += 1
            return
        if self.batch_active and ut not in (4, 5, 6):
            self._apply(self.batch_bids.items(), self.batch_asks.items(), now, mid, ut)
            self.batch_active = False
            self.batch_bids.clear()
            self.batch_asks.clear()
        if ut == 4:
            self.batch_active = True
            self.batch_bids.clear()
            self.batch_asks.clear()
            self._merge(self.batch_bids, bids)
            self._merge(self.batch_asks, asks)
            return
        if ut == 5:
            if not self.batch_active:
                self.batch_active = True
            self._merge(self.batch_bids, bids)
            self._merge(self.batch_asks, asks)
            return
        if ut == 6 and self.batch_active:
            self._merge(self.batch_bids, bids)
            self._merge(self.batch_asks, asks)
            self._apply(self.batch_bids.items(), self.batch_asks.items(), now, mid, ut)
            self.batch_active = False
            self.batch_bids.clear()
            self.batch_asks.clear()
            return
        if self.batch_active:
            self._merge(self.batch_bids, bids)
            self._merge(self.batch_asks, asks)
            return
        self._apply(bids, asks, now, mid, ut)


def bin_ladder(levels: dict, meta: dict, mid: float, bin_dollars: float, now: float,
               window: float = 80.0) -> list[dict]:
    """Aggregate per-side bin sums around mid, floor-aligned bins."""
    bins: dict[float, dict] = {}
    for (price, side), size in levels.items():
        if abs(price - mid) > window:
            continue
        b = (price // bin_dollars) * bin_dollars
        entry = bins.setdefault(
            round(b, 2),
            {"bid": 0, "ask": 0, "bid_levels": 0, "ask_levels": 0, "oldest_age": 0.0, "newest_age": 1e12},
        )
        age = now - meta[(price, side)]["last_update"]
        entry["oldest_age"] = max(entry["oldest_age"], age)
        entry["newest_age"] = min(entry["newest_age"], age)
        if side == "BUY":
            entry["bid"] += size
            entry["bid_levels"] += 1
        else:
            entry["ask"] += size
            entry["ask_levels"] += 1
    out = []
    for b in sorted(bins, reverse=True):
        e = bins[b]
        out.append(
            {
                "bin": b,
                "bid": e["bid"],
                "ask": e["ask"],
                "bid_lv": e["bid_levels"],
                "ask_lv": e["ask_levels"],
                "oldest_s": round(e["oldest_age"]),
                "newest_s": round(e["newest_age"]),
            }
        )
    return out


async def main() -> None:
    url = os.environ.get("NATS_URL", "nats://nats:4222")
    nc = await nats.connect(url)
    start = time.time()

    book = ProbeBook()
    book.start_wall = start
    state = {
        "mid": None,
        "frames": 0,
        "bbo_frames": 0,
        "empty_skipped": 0,
        "symbols": Counter(),
        "ut_hist": Counter(),
        "rows_per_frame": Counter(),
        "size_hist": Counter(),
        "max_sizes": [],  # (size, price, side, t)
        "timeline": [],
        "decode_errors": 0,
    }

    async def on_mbp(msg):
        now = time.time()
        try:
            d = msgpack.unpackb(msg.data, raw=False, strict_map_key=False)
        except Exception:
            state["decode_errors"] += 1
            return
        g = field_getter(d)
        sym = msg.subject.split(".")[2] if len(msg.subject.split(".")) > 2 else "?"
        state["symbols"][sym] += 1
        bids = parse_side(g(K_MBP_BP) or [], g(K_MBP_BS) or [])
        asks = parse_side(g(K_MBP_AP) or [], g(K_MBP_AS) or [])
        ut = int(g(K_MBP_UT, 0) or 0)
        state["ut_hist"][ut] += 1
        state["rows_per_frame"][len(bids) + len(asks)] += 1
        for _, s in bids + asks:
            state["size_hist"][min(s, 300)] += 1
            if s > 0:
                state["max_sizes"].append((s, _, "?", round(now - start, 1)))
                state["max_sizes"].sort(key=lambda x: -x[0])
                del state["max_sizes"][20:]
        if not bids and not asks and ut not in (1, 2):
            state["empty_skipped"] += 1  # nats_feed.py:879 drops these pre-book
            return
        state["frames"] += 1
        book.apply_frame(bids, asks, ut, now, state["mid"])

    async def on_bbo(msg):
        try:
            d = msgpack.unpackb(msg.data, raw=False, strict_map_key=False)
        except Exception:
            return
        g = field_getter(d)
        bid, ask = g(K_BID_PRICE, 0.0) or 0, g(K_ASK_PRICE, 0.0) or 0
        if bid > 0 and ask > 0:
            state["mid"] = (bid + ask) / 2.0
        state["bbo_frames"] += 1

    await nc.subscribe("rithmic.mbp.>", cb=on_mbp)
    await nc.subscribe("rithmic.bbo.>", cb=on_bbo)

    next_mark = 60.0
    while time.time() - start < DURATION:
        await asyncio.sleep(5)
        elapsed = time.time() - start
        if elapsed > 30 and state["frames"] == 0:
            print(
                json.dumps({"fatal": "no MBP frames applied after 30s", "state": {
                    "bbo_frames": state["bbo_frames"], "decode_errors": state["decode_errors"],
                    "empty_skipped": state["empty_skipped"]}}),
                flush=True,
            )
            await nc.drain()
            sys.exit(2)
        if elapsed >= next_mark:
            next_mark += 60.0
            bid_total = sum(s for (p, sd), s in book.levels.items() if sd == "BUY")
            ask_total = sum(s for (p, sd), s in book.levels.items() if sd == "SELL")
            state["timeline"].append(
                {
                    "min": round(elapsed / 60),
                    "mid": state["mid"],
                    "levels": len(book.levels),
                    "bid_total": bid_total,
                    "ask_total": ask_total,
                    "deletes": book.deletes,
                    "inserts": book.inserts,
                }
            )
            print(json.dumps({"progress": state["timeline"][-1]}), flush=True)

    await nc.drain()
    now = time.time()
    mid = state["mid"] or 0.0

    # Tick alignment + near-duplicate float keys
    misaligned = []
    for (p, sd) in book.levels:
        r = round(p / TICK)
        if abs(p - r * TICK) > 1e-6 and len(misaligned) < 20:
            misaligned.append({"price": p, "side": sd})
    dupes = []
    for side in ("BUY", "SELL"):
        ps = sorted(p for (p, sd) in book.levels if sd == side)
        for a, b in zip(ps, ps[1:], strict=False):
            if 0 < b - a < TICK - 1e-6 and len(dupes) < 20:
                dupes.append({"side": side, "a": a, "b": b, "gap": round(b - a, 6)})

    # Stale candidates: in book, last updated > 300s ago
    stale = [
        {"price": p, "side": sd, "size": book.levels[(p, sd)],
         "age_s": round(now - m["last_update"]), "updates": m["updates"]}
        for (p, sd), m in book.meta.items()
        if now - m["last_update"] > 300
    ]
    stale.sort(key=lambda x: -x["size"])

    ages = sorted(round(now - m["last_update"]) for m in book.meta.values())
    top_levels = sorted(
        (
            {"price": p, "side": sd, "size": s,
             "age_s": round(now - book.meta[(p, sd)]["last_update"]),
             "updates": book.meta[(p, sd)]["updates"]}
            for (p, sd), s in book.levels.items()
        ),
        key=lambda x: -x["size"],
    )[:30]

    ladder_250 = bin_ladder(book.levels, book.meta, mid, 2.5, now)
    ladder_200 = bin_ladder(book.levels, book.meta, mid, 2.0, now)
    top5_ask = sorted((e for e in ladder_200 if e["bin"] > mid), key=lambda e: -e["ask"])[:5]
    top5_bid = sorted((e for e in ladder_200 if e["bin"] < mid), key=lambda e: -e["bid"])[:5]

    summary = {
        "duration_s": round(now - start),
        "mid": mid,
        "symbols": dict(state["symbols"]),
        "mbp_frames_applied": state["frames"],
        "empty_skipped": state["empty_skipped"],
        "bbo_frames": state["bbo_frames"],
        "decode_errors": state["decode_errors"],
        "update_type_hist": dict(state["ut_hist"]),
        "rows_per_frame": dict(state["rows_per_frame"]),
        "size_hist_top": dict(sorted(state["size_hist"].items())[:40]),
        "largest_single_updates": [
            {"size": s, "price": p, "t_s": t} for s, p, _, t in state["max_sizes"]
        ],
        "book": {
            "levels_now": len(book.levels),
            "touched_keys_total": len(book.touched),
            "inserts": book.inserts,
            "overwrites": book.overwrites,
            "deletes": book.deletes,
            "deletes_unknown_level": book.deletes_unknown_level,
            "delete_distance_hist": dict(book.delete_dist),
            "clears": book.clears,
        },
        "ages_percentiles_s": {
            "p50": ages[len(ages) // 2] if ages else None,
            "p90": ages[int(len(ages) * 0.9)] if ages else None,
            "max": ages[-1] if ages else None,
        },
        "stale_gt_300s": {"count": len(stale), "top": stale[:25]},
        "tick_misaligned": misaligned,
        "near_duplicate_keys": dupes,
        "top_levels_by_size": top_levels,
        "watch_log": book.watch_log[:120],
        "ladder_2_50": ladder_250,
        "funnel_top5_per_side_2_00": {"ask": top5_ask, "bid": top5_bid},
        "timeline": state["timeline"],
    }
    with open("/tmp/probe_book.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "levels": [
                    {"price": p, "side": sd, "size": s,
                     "last_update_age_s": round(now - book.meta[(p, sd)]["last_update"], 1),
                     "updates": book.meta[(p, sd)]["updates"]}
                    for (p, sd), s in sorted(book.levels.items())
                ],
                "summary": summary,
            },
            f,
            indent=1,
        )
    print("PROBE_SUMMARY_BEGIN", flush=True)
    print(json.dumps(summary, indent=1), flush=True)
    print("PROBE_SUMMARY_END", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
