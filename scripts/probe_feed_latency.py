"""BENCH 2 probe for the heatmap feasibility study (docs/heatmap-feasibility.md).

Separates the two surviving hypotheses for the RTH heartbeat timeouts measured
on 2026-08-11 (three reconnects in 605s, RTTs of ~58s and ~103s against a 150s
timeout in ``HeartbeatManager.ProactiveHeartbeatLoop``):

  H1  our read loop is genuinely ~100s behind. The heartbeat response is
      sitting in a socket backlog we have not drained yet, so the whole tick
      stream is stale by the same amount.
  H2  the tick stream is current and only the heartbeat reply is late, i.e.
      Rithmic deprioritises template 19 under load, or the reply is lost.

The two demand opposite fixes, so they must be told apart before either is
applied. Resetting the liveness timer on any received frame is correct under
H2 and actively harmful under H1: it would remove the reconnect, which is
currently the only symptom exposing the staleness, and leave us rendering a
book that is two minutes old with no alarm.

The discriminator is per-tick lag::

    lag = wall_clock_at_consumer - (Ssboe + Usecs / 1e6)

measured continuously and correlated against the reconnect counter on
``rithmic.status``. Under H1 lag climbs towards ~100s in the seconds before a
timeout. Under H2 lag stays flat through it.

Two things this does NOT measure, stated so nobody reads more into the number
than it carries:

  * ``Ssboe`` is Rithmic's send timestamp, not CME's. DepthByOrder also
    carries source_ssboe/source_usecs/source_nsecs (the exchange clock) but
    NormalizedTick does not forward them, so exchange-to-Rithmic latency is
    invisible here. That is fine: the question is whether OUR side is behind.
  * absolute lag includes clock skew between the Rithmic host and this host.
    The global minimum lag over the run is reported as the skew floor. Only
    the CHANGE in lag over time is being interpreted, never the absolute.

Run from the HOST (scripts/ is not copied into the image)::

    python scripts/probe_feed_latency.py --seconds 1800 --out lat.jsonl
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
_K_SSBOE = 3
_K_USECS = 4

_TYPE_NAME = {1: "trade", 2: "bbo", 3: "mbo", 4: "mbp"}


class _Bucket:
    """One second of lag observations for one stream."""

    __slots__ = ("n", "lo", "hi", "total")

    def __init__(self) -> None:
        self.n = 0
        self.lo = float("inf")
        self.hi = float("-inf")
        self.total = 0.0

    def add(self, lag: float) -> None:
        self.n += 1
        self.total += lag
        if lag < self.lo:
            self.lo = lag
        if lag > self.hi:
            self.hi = lag


def _pct(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, int(q * len(ordered)))
    return ordered[idx]


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="nats://localhost:4222")
    ap.add_argument("--seconds", type=int, default=1800)
    ap.add_argument("--interval", type=int, default=120, help="live report cadence")
    ap.add_argument("--out", default="", help="append per-second buckets as JSONL")
    args = ap.parse_args()

    nc = await nats.connect(args.url)
    print(f"connected {args.url}; sampling {args.seconds}s", flush=True)

    # buckets[second][stream] -> _Bucket. Kept whole so the run can be
    # re-analysed against the reconnect times, which are only known at the end.
    buckets: dict[int, dict[str, _Bucket]] = defaultdict(lambda: defaultdict(_Bucket))
    skipped_no_ts = 0
    # (wall_second, reconnects, uptime_seconds) each time the counter moves.
    reconnect_events: list[tuple[int, int, float]] = []
    status_seen: dict[str, float] = {}

    # Written as the run proceeds rather than at the end. The Docker engine
    # wedged mid-capture on 2026-08-11 and killed a 30-minute window that had
    # accumulated entirely in memory; a killed container must cost minutes, not
    # the whole run. Line-buffered AND explicitly flushed, because the case
    # this exists for is the one where nothing ever gets to close the file.
    out_fh = open(args.out, "a", encoding="utf-8", buffering=1) if args.out else None
    flushed_until = 0

    def flush(upto: int) -> None:
        """Append every complete second below ``upto`` that is not yet written."""
        nonlocal flushed_until
        if out_fh is None:
            return
        for sec in sorted(s for s in buckets if flushed_until < s < upto):
            out_fh.write(json.dumps({
                "t": sec,
                "streams": {
                    n: {"n": b.n, "lo": b.lo, "hi": b.hi, "mean": b.total / b.n}
                    for n, b in buckets[sec].items() if b.n
                },
            }) + "\n")
        out_fh.flush()
        flushed_until = max(flushed_until, upto - 1)

    async def on_tick(msg) -> None:
        nonlocal skipped_no_ts
        now = time.time()
        d = msgpack.unpackb(msg.data, raw=False, strict_map_key=False)
        # MessagePack-CSharp emits contiguous [Key(N)] as an array, not a map.
        ssboe = d[_K_SSBOE] if isinstance(d, list) else d.get(_K_SSBOE, 0)
        usecs = d[_K_USECS] if isinstance(d, list) else d.get(_K_USECS, 0)
        if not ssboe:
            skipped_no_ts += 1
            return
        ttype = d[_K_TYPE] if isinstance(d, list) else d.get(_K_TYPE, 0)
        symbol = d[_K_SYMBOL] if isinstance(d, list) else d.get(_K_SYMBOL, "?")
        stream = f"{_TYPE_NAME.get(ttype, ttype)}:{symbol}"
        buckets[int(now)][stream].add(now - (ssboe + usecs / 1e6))

    async def on_status(msg) -> None:
        try:
            s = json.loads(msg.data.decode())
        except Exception:
            return
        rc = s.get("reconnects")
        if rc is None:
            return
        prev = status_seen.get("reconnects")
        if prev is not None and rc > prev:
            reconnect_events.append((int(time.time()), int(rc), s.get("uptime_seconds", 0.0)))
            print(f"  !! reconnect -> {rc} at {time.strftime('%H:%M:%S', time.gmtime())}Z", flush=True)
            if out_fh is not None:
                out_fh.write(json.dumps({
                    "t": int(time.time()), "reconnect": int(rc),
                    "uptime": s.get("uptime_seconds", 0.0),
                }) + "\n")
                out_fh.flush()
        status_seen["reconnects"] = rc

    await nc.subscribe("rithmic.trade.>", cb=on_tick)
    await nc.subscribe("rithmic.bbo.>", cb=on_tick)
    await nc.subscribe("rithmic.mbo.>", cb=on_tick)
    await nc.subscribe("rithmic.mbp.>", cb=on_tick)
    await nc.subscribe("rithmic.status", cb=on_status)

    start = time.time()
    while time.time() - start < args.seconds:
        await asyncio.sleep(args.interval)
        recent = [
            b.hi
            for sec, streams in buckets.items()
            if sec > time.time() - args.interval
            for b in streams.values()
        ]
        elapsed = int(time.time() - start)
        if recent:
            print(
                f"[{elapsed:5d}s] worst-second lag p50={_pct(recent, 0.5):.3f}s "
                f"p95={_pct(recent, 0.95):.3f}s max={max(recent):.3f}s "
                f"reconnects={len(reconnect_events)}",
                flush=True,
            )
        else:
            print(f"[{elapsed:5d}s] no timestamped ticks in window", flush=True)
        flush(int(time.time()) - 2)

    await nc.drain()
    flush(int(time.time()) + 1)

    # ---- report -------------------------------------------------------
    observed = int(time.time() - start)
    print("\n" + "=" * 72)
    print(f"BENCH 2 RESULT  ({observed}s observed)")
    print("=" * 72)

    all_lo = [b.lo for streams in buckets.values() for b in streams.values() if b.n]
    skew_floor = min(all_lo) if all_lo else 0.0
    print(f"\n-- clock-skew floor (global minimum lag) --\n  {skew_floor:+.4f}s")
    print("  Interpret only lag CHANGES against this floor, never the absolute.")

    per_stream: dict[str, list[float]] = defaultdict(list)
    for streams in buckets.values():
        for name, b in streams.items():
            if b.n:
                per_stream[name].append(b.hi)
    print("\n-- per-second WORST lag, distributed over the run (seconds) --")
    print(f"{'stream':<20}{'secs':>7}{'p50':>10}{'p95':>10}{'p99':>10}{'max':>10}")
    for name in sorted(per_stream):
        v = per_stream[name]
        print(
            f"{name:<20}{len(v):>7}{_pct(v, 0.5):>10.3f}{_pct(v, 0.95):>10.3f}"
            f"{_pct(v, 0.99):>10.3f}{max(v):>10.3f}"
        )

    agg = {sec: max(b.hi for b in s.values() if b.n) for sec, s in buckets.items() if any(b.n for b in s.values())}
    worst = sorted(agg.items(), key=lambda kv: -kv[1])[:15]
    print("\n-- 15 worst seconds (any stream) --")
    for sec, lag in worst:
        print(f"  {time.strftime('%H:%M:%S', time.gmtime(sec))}Z  {lag:8.3f}s")

    print(f"\n-- reconnects observed: {len(reconnect_events)} --")
    for sec, rc, uptime in reconnect_events:
        print(f"  #{rc} at {time.strftime('%H:%M:%S', time.gmtime(sec))}Z (uptime {uptime:.0f}s)")
        print("     lag in the 180s before it (per-second max, 10s stride):")
        row = []
        for t in range(sec - 180, sec, 10):
            vals = [agg[s] for s in range(t, t + 10) if s in agg]
            row.append(f"{max(vals):.2f}" if vals else "  .  ")
        print("       " + " ".join(row))

    print(f"\nticks skipped for missing Ssboe: {skipped_no_ts}")
    print(
        "\nREAD: lag flat through a reconnect => H2 (only the heartbeat reply is\n"
        "late; the tick socket is current). Lag climbing towards the 150s timeout\n"
        "=> H1 (we are genuinely behind and the reconnect is telling the truth)."
    )

    if out_fh is not None:
        out_fh.close()
        print(f"\nper-second buckets appended to {args.out} (written incrementally)")


if __name__ == "__main__":
    asyncio.run(main())
