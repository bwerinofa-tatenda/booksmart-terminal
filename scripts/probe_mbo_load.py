"""BENCH 0 probe for the heatmap feasibility study (docs/heatmap-feasibility.md).

Measures the real MBO/MBP load the rithmic-bridge produces, from the consumer
side of NATS, and samples the bridge's own counters off ``rithmic.status``.

It answers three open questions at once:

1. What is the per-symbol MBO event rate, mean and 1-second peak?
2. Is the bridge's bounded tick funnel already dropping (``nats_dropped_ticks``)?
3. How many depth levels does Rithmic actually deliver? Read from the MBP
   (template 156) array lengths, which settles full-book vs truncated top-N.

Run from the HOST (scripts/ is not copied into the image)::

    python scripts/probe_mbo_load.py --seconds 300
    python scripts/probe_mbo_load.py --seconds 23400 --out rth.jsonl   # full RTH

Per-second buckets are appended to the ``--out`` JSONL so a long capture can be
re-analysed without re-running it.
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
_K_TYPE = 0
_K_SYMBOL = 1
_K_MBO_ACTION = 14
_K_MBP_BID_PRICES = 19
_K_MBP_ASK_PRICES = 21
_K_MBP_UPDATE_TYPE = 23

# Counters read off rithmic.status. Deltas over the run are what matter.
_STATUS_FIELDS = (
    "mbo_count",
    "mbo_batched_elements",
    "mbp_count",
    "trade_count",
    "bbo_count",
    "nats_dropped_ticks",
    "nats_publish_errors",
    "reconnects",
)


class Probe:
    """Accumulates per-second counts per subject and samples bridge status."""

    def __init__(self) -> None:
        # (stream, symbol) -> {second: count}
        self.buckets: dict[tuple[str, str], dict[int, int]] = defaultdict(
            lambda: defaultdict(int)
        )
        self.bytes: dict[tuple[str, str], int] = defaultdict(int)
        # MBO action code -> count, and MBP update type -> count.
        self.mbo_actions: dict[int, int] = defaultdict(int)
        self.mbp_update_types: dict[int, int] = defaultdict(int)
        # Deepest bid/ask array seen per symbol: the top-N vs full-book answer.
        self.mbp_max_levels: dict[str, int] = defaultdict(int)
        self.status_first: dict | None = None
        self.status_last: dict | None = None
        self.status_samples = 0
        self.queue_depth_max = 0
        self.decode_errors = 0

    def record(self, stream: str, subject: str, data: bytes) -> None:
        symbol = subject.split(".")[2] if len(subject.split(".")) > 2 else "?"
        key = (stream, symbol)
        self.buckets[key][int(time.time())] += 1
        self.bytes[key] += len(data)

        if stream not in ("mbo", "mbp"):
            return
        try:
            tick = msgpack.unpackb(data, raw=False, strict_map_key=False)
        except Exception:  # noqa: BLE001 - a malformed tick must not stop the probe
            self.decode_errors += 1
            return

        if stream == "mbo":
            self.mbo_actions[tick[_K_MBO_ACTION]] += 1
        else:
            self.mbp_update_types[tick[_K_MBP_UPDATE_TYPE]] += 1
            levels = max(
                len(tick[_K_MBP_BID_PRICES] or ()), len(tick[_K_MBP_ASK_PRICES] or ())
            )
            if levels > self.mbp_max_levels[symbol]:
                self.mbp_max_levels[symbol] = levels

    def record_status(self, payload: dict) -> None:
        if self.status_first is None:
            self.status_first = payload
        self.status_last = payload
        self.status_samples += 1
        self.queue_depth_max = max(self.queue_depth_max, payload.get("nats_queue_depth", 0))

    def rates(self, key: tuple[str, str]) -> tuple[float, int, int]:
        """Return (mean/s over observed seconds, p95 of 1s rates, max 1s rate)."""
        counts = sorted(self.buckets[key].values())
        if not counts:
            return 0.0, 0, 0
        mean = sum(counts) / len(counts)
        p95 = counts[min(len(counts) - 1, int(len(counts) * 0.95))]
        return mean, p95, counts[-1]


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="nats://localhost:4222")
    ap.add_argument("--seconds", type=int, default=120)
    ap.add_argument("--interval", type=int, default=30, help="live report cadence")
    ap.add_argument("--out", default="", help="append per-second buckets as JSONL")
    args = ap.parse_args()

    probe = Probe()
    nc = await nats.connect(args.url, name="heatmap-bench0")
    print(f"connected {args.url}; sampling {args.seconds}s", flush=True)

    async def on_status(msg) -> None:
        try:
            probe.record_status(json.loads(msg.data))
        except Exception:  # noqa: BLE001
            probe.decode_errors += 1

    def handler(stream: str):
        async def _cb(msg) -> None:
            probe.record(stream, msg.subject, msg.data)

        return _cb

    await nc.subscribe("rithmic.status", cb=on_status)
    for stream in ("mbo", "mbp", "trade", "bbo"):
        await nc.subscribe(f"rithmic.{stream}.>", cb=handler(stream))

    started = time.time()
    next_report = started + args.interval
    while time.time() - started < args.seconds:
        await asyncio.sleep(1)
        if time.time() >= next_report:
            next_report += args.interval
            elapsed = int(time.time() - started)
            live = {
                f"{s}:{sym}": sum(b.values())
                for (s, sym), b in sorted(probe.buckets.items())
            }
            dropped = (probe.status_last or {}).get("nats_dropped_ticks", "?")
            print(
                f"[{elapsed:5d}s] totals={live} dropped={dropped} "
                f"qdepth_max={probe.queue_depth_max}",
                flush=True,
            )

    await nc.drain()
    report(probe, time.time() - started, args.out)


def report(probe: Probe, elapsed: float, out_path: str) -> None:
    print("\n" + "=" * 72)
    print(f"BENCH 0 RESULT  ({elapsed:.0f}s observed)")
    print("=" * 72)

    print("\n-- consumer-side message rates (per subject) --")
    print(f"{'stream:symbol':<24}{'total':>10}{'mean/s':>10}{'p95/s':>9}{'max/s':>9}{'KB/s':>9}")
    for key in sorted(probe.buckets):
        mean, p95, mx = probe.rates(key)
        total = sum(probe.buckets[key].values())
        kbs = probe.bytes[key] / elapsed / 1024
        print(f"{key[0] + ':' + key[1]:<24}{total:>10}{mean:>10.1f}{p95:>9}{mx:>9}{kbs:>9.1f}")

    print("\n-- MBP depth (open question: full book or truncated top-N?) --")
    if probe.mbp_max_levels:
        for sym, levels in sorted(probe.mbp_max_levels.items()):
            print(f"  {sym}: deepest array seen = {levels} levels per side")
        print(f"  update_type histogram: {dict(sorted(probe.mbp_update_types.items()))}")
        print("  (1=CLEAR 2=NO_BOOK 3=SNAPSHOT_IMAGE 4=BEGIN 5=MIDDLE 6=END 7=SOLO)")
    else:
        print("  no MBP messages observed")

    if probe.mbo_actions:
        print(f"\n-- MBO action histogram (1=NEW 2=CHANGE 3=DELETE) --\n  "
              f"{dict(sorted(probe.mbo_actions.items()))}")

    print("\n-- bridge counters (delta over the run) --")
    first, last = probe.status_first, probe.status_last
    if first and last:
        print(f"  state={last.get('state')} symbol={last.get('symbol')} "
              f"mbo_active={last.get('mbo_active')} uptime={last.get('uptime_seconds')}s")
        for field in _STATUS_FIELDS:
            delta = last.get(field, 0) - first.get(field, 0)
            print(f"  {field:<24}{delta:>12}   (absolute {last.get(field)})")
        # batches = elements - (elements - batches); see NatsPublisher.RecordMboBatchedElements
        d_elems = last.get("mbo_count", 0) - first.get("mbo_count", 0)
        d_batched = last.get("mbo_batched_elements", 0) - first.get("mbo_batched_elements", 0)
        batches = d_elems - d_batched
        if batches > 0:
            print(f"  derived: {batches} DepthByOrder frames -> {d_elems} NATS publishes "
                  f"(mean batch {d_elems / batches:.1f})")
        print(f"  nats_queue_depth max observed: {probe.queue_depth_max} / 10000 capacity")
    else:
        print("  NO rithmic.status samples: bridge not publishing, or wrong NATS url")

    if probe.decode_errors:
        print(f"\n  decode errors: {probe.decode_errors}")

    if out_path:
        with open(out_path, "a", encoding="utf-8") as fh:
            for (stream, sym), buckets in sorted(probe.buckets.items()):
                fh.write(json.dumps({
                    "stream": stream, "symbol": sym,
                    "seconds": {str(k): v for k, v in sorted(buckets.items())},
                }) + "\n")
        print(f"\n  per-second buckets appended to {out_path}")


if __name__ == "__main__":
    asyncio.run(main())
