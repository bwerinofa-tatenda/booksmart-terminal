"""Census of option BBO symbols on the wire, split by the GC process's band.

A stopped product leaves its option subscriptions on the bridge (D592), so after
a band change the wire can still carry the old band. This counts, per root, the
symbols inside and outside ``spot +/- band`` and, with --send, publishes one
unsubscribe_options_symbols for the out-of-band GC symbols only.

Usage: python option_orphan_census.py <last_sub_spot> <band> <window_s> [--send]
<last_sub_spot> is the spot the GC feed last subscribed around. Dry run prints
per-root counts and writes /tmp/orphans.json. Runs inside the compose network:
    docker compose -p booksmart cp scripts/option_orphan_census.py booksmart:/tmp/
    docker compose -p booksmart exec -T booksmart python /tmp/option_orphan_census.py 4397.25 120 20
Runbook: tasks/feed-latency-runbook.md section 4a.
"""
import asyncio
import collections
import json
import os
import re
import sys

import nats

SPOT = float(sys.argv[1])
BAND = float(sys.argv[2])
WINDOW = int(sys.argv[3])
SEND = "--send" in sys.argv
MARGIN = 1.0
STRIKE_RE = re.compile(r"^([A-Z0-9]+) ([CP])(\d+(?:\.\d+)?)$")


def is_gc_root(root: str) -> bool:
    return root.startswith(("OG", "G"))


async def main() -> None:
    nc = await nats.connect(os.environ.get("NATS_URL", "nats://nats:4222"))
    seen: dict[str, str] = {}
    msgs: collections.Counter = collections.Counter()

    async def cb(msg):
        parts = msg.subject.split(".")
        if len(parts) < 5:
            return
        token = parts[3]
        seen[token] = parts[4]
        msgs[token] += 1

    await nc.subscribe("rithmic.options.bbo.>", cb=cb)
    await asyncio.sleep(WINDOW)

    per_root = collections.defaultdict(lambda: {"in": 0, "out": 0, "lo": 1e9, "hi": 0.0,
                                                 "msg_in": 0, "msg_out": 0})
    orphans: dict[str, list[str]] = collections.defaultdict(list)
    unparsed = []
    for token, exchange in seen.items():
        symbol = token.replace("_", " ", 1)
        m = STRIKE_RE.match(symbol)
        if not m:
            unparsed.append(token)
            continue
        root, _side, strike_s = m.groups()
        strike = float(strike_s)
        r = per_root[root]
        r["lo"] = min(r["lo"], strike)
        r["hi"] = max(r["hi"], strike)
        out = abs(strike - SPOT) > BAND + MARGIN
        if out:
            r["out"] += 1
            r["msg_out"] += msgs[token]
            if is_gc_root(root):
                orphans[exchange].append(symbol)
        else:
            r["in"] += 1
            r["msg_in"] += msgs[token]

    total = sum(msgs.values())
    print("window=%ds spot=%.2f band=%.0f symbols=%d msgs=%d (%.0f/s)"
          % (WINDOW, SPOT, BAND, len(seen), total, total / WINDOW))
    print("%-8s %5s %5s %8s %8s %9s %9s" % ("ROOT", "IN", "OUT", "LO", "HI", "MSG/S_IN", "MSG/S_OUT"))
    for root in sorted(per_root):
        r = per_root[root]
        print("%-8s %5d %5d %8.0f %8.0f %9.1f %9.1f   %s"
              % (root, r["in"], r["out"], r["lo"], r["hi"], r["msg_in"] / WINDOW,
                 r["msg_out"] / WINDOW, "GC" if is_gc_root(root) else "--"))
    if unparsed:
        print("unparsed tokens:", len(unparsed), unparsed[:10])
    n_orphans = sum(len(v) for v in orphans.values())
    print("GC out-of-band symbols:", n_orphans, {k: len(v) for k, v in orphans.items()})
    with open("/tmp/orphans.json", "w") as fh:
        json.dump(orphans, fh)

    if SEND and n_orphans:
        for exchange, symbols in orphans.items():
            cmd = {
                "action": "unsubscribe_options_symbols",
                "symbols": sorted(symbols),
                "exchange": exchange,
                "update_bits": 2,
            }
            await nc.publish("rithmic.command", json.dumps(cmd).encode())
            print("SENT unsubscribe_options_symbols exchange=%s count=%d" % (exchange, len(symbols)))
        await nc.flush()
    await nc.drain()


asyncio.run(main())
