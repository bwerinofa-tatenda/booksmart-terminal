"""Answer ONE question for the heatmap study: how deep is an MBP SNAPSHOT_IMAGE?

Replaces `probe_mbp_depth.py`, which crashed on every message with
``TypeError: '<' not supported between instances of 'str' and 'int'`` because it
assumed the MessagePack map used integer keys throughout. It does not.

Read-only. Subscribes to `rithmic.mbp.>` and `rithmic.status` and publishes
nothing, so it cannot disturb live subscriptions.

Run from inside a container that can reach NATS (the host binding for 4222 is
absent on the current `nats` container, which was restarted rather than
recreated)::

    docker cp scripts/probe_mbp_shape.py booksmart-booksmart-1:/tmp/p.py
    docker compose -f docker-compose.yml --env-file .env.prod -p booksmart \
        exec -T booksmart python /tmp/p.py --url nats://nats:4222 --seconds 600
"""

from __future__ import annotations

import argparse
import asyncio
import collections
import json

import msgpack
import nats


def array_lengths(payload) -> dict:
    """Every list-valued field, by key or index, with its length.

    The bridge serializes the tick POSITIONALLY, so a payload decodes to a
    MessagePack array, not a map. Handle both rather than assume either.
    """
    if isinstance(payload, dict):
        items = payload.items()
    elif isinstance(payload, (list, tuple)):
        items = enumerate(payload)
    else:
        return {}
    return {
        str(k): len(v)
        for k, v in items
        if isinstance(v, (list, tuple))
    }


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="nats://nats:4222")
    ap.add_argument("--seconds", type=int, default=300)
    ap.add_argument("--interval", type=int, default=60)
    ap.add_argument("--dump", type=int, default=2, help="raw payloads to print")
    args = ap.parse_args()

    subjects: collections.Counter = collections.Counter()
    update_types: collections.Counter = collections.Counter()
    max_len: collections.Counter = collections.Counter()
    len_hist: collections.Counter = collections.Counter()
    max_bytes = 0
    deepest: dict | None = None
    dumped = 0
    decode_errors = 0
    key_types: collections.Counter = collections.Counter()
    status_seen: list[str] = []

    async def on_mbp(msg) -> None:
        nonlocal dumped, decode_errors, max_bytes, deepest
        subjects[msg.subject] += 1
        max_bytes = max(max_bytes, len(msg.data))
        try:
            d = msgpack.unpackb(msg.data, raw=False, strict_map_key=False)
        except Exception:
            decode_errors += 1
            return
        key_types[type(d).__name__] += 1
        if isinstance(d, dict):
            for k in d:
                key_types[f"key:{type(k).__name__}"] += 1
        if dumped < args.dump:
            dumped += 1
            print(f"\n--- RAW PAYLOAD {dumped} on {msg.subject} "
                  f"({len(msg.data)} bytes, decoded {type(d).__name__}) ---")
            print(json.dumps(d, default=str)[:1600])

        lens = array_lengths(d)
        # widest array in this message is the level count for this update
        widest = max(lens.values()) if lens else 0
        len_hist[widest] += 1
        for k, n in lens.items():
            if n > max_len[k]:
                max_len[k] = n
        if widest > (max(array_lengths(deepest).values()) if deepest else -1):
            deepest = d

        # update_type may be an int key, a named string key, or a position
        found = False
        if isinstance(d, dict):
            for cand in (23, "23", "update_type", "MbpUpdateType"):
                if cand in d:
                    update_types[f"{cand}={d[cand]}"] += 1
                    found = True
                    break
        elif isinstance(d, (list, tuple)) and len(d) > 23:
            update_types[f"pos23={d[23]}"] += 1
            found = True
        if not found:
            update_types["ABSENT"] += 1

    async def on_status(msg) -> None:
        if len(status_seen) < 2:
            status_seen.append(msg.data.decode()[:300])

    nc = await nats.connect(args.url)
    print(f"connected {args.url}; sampling {args.seconds}s", flush=True)
    await nc.subscribe("rithmic.mbp.>", cb=on_mbp)
    await nc.subscribe("rithmic.status", cb=on_status)

    elapsed = 0
    while elapsed < args.seconds:
        await asyncio.sleep(min(args.interval, args.seconds - elapsed))
        elapsed += args.interval
        print(f"[t={elapsed}s] msgs={sum(subjects.values())} "
              f"max_bytes={max_bytes} widest_array={dict(max_len)}", flush=True)

    print("\n===== RESULT =====")
    print(f"total MBP messages : {sum(subjects.values())}")
    print(f"decode errors      : {decode_errors}")
    print(f"map key types      : {dict(key_types)}")
    print(f"largest payload    : {max_bytes} bytes")
    print(f"per-key max array  : {dict(max_len)}")
    print("subjects:")
    for s, c in subjects.most_common(10):
        print(f"   {s:38s} {c}")
    print("update_type histogram:")
    for k, c in update_types.most_common(12):
        print(f"   {k:24s} {c}")
    print("widest-array-per-message histogram (level count -> messages):")
    for n, c in sorted(len_hist.items()):
        print(f"   {n:4d} levels -> {c}")
    if deepest is not None:
        print("\ndeepest message seen:")
        print(json.dumps(deepest, default=str)[:2000])
    if status_seen:
        print(f"\nrithmic.status sample: {status_seen[-1]}")
    await nc.close()


if __name__ == "__main__":
    asyncio.run(main())
