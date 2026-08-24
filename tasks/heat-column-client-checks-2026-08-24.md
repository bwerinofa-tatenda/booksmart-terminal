# The two client-end `HEAT_COLUMN` checks, run 2026-08-24 16:27Z to 16:31Z

STATUS: **both checks answered. One is a clean pass, one is a pass with a named
residual. One prediction of mine was refuted and the correction is below.**
LAST UPDATED: 2026-08-24, after the third control run.

These are the last two unrun lines of `tasks/deploy-handoff-2026-08-22.md`
section 5, carried into `tasks/heatmap-phase-2-2026-08-21.md:21-37` as the two
things BENCH 3 structurally could not reach: `websocket.heat_evictions` and the
browser end of `HEAT_COLUMN`. Both needed an authenticated client, and the
credential was out of reach in both directions until the operator supplied a
temporary `WS_AUTH_PASSPHRASE` on 2026-08-24.

The passphrase is not in this file, in any commit, or in the probe. The probe
reads it from `WS_PASS` in the environment of the shell that ran it.

## What ran, and the one thing it is not

A Python client speaking the same wire protocol the browser speaks, over the
same caddy edge at `wss://localhost/ws/nq`, with the same `Origin`. It logs in
on a socket offering the two wire subprotocols and no auth entry, then opens a
**separate** authenticated socket carrying `booksmart-auth.<token>`, exactly as
`frontend/src/services/auth/login.ts` describes. Login returned a 91-character
token with `ttl=43200`.

⚠️ **It is not a browser, and the Claude browser extension was not connected, so
the one thing not covered is the app's own wiring from `ConnectionManager` to
`heatMailboxes`.** That path is pinned by `frontend/src/features/heatmap/liveHeatWiring.test.tsx`,
and the live bundle carries it: `frontend/dist/assets/index-CpGMd-lB.js` was
written 2026-08-24 11:16:59Z by that morning's deploy, and the wiring commits
`1ed55c8c` and `2c0466e3` predate it by two days. What this run adds is
everything from the server to the socket, which is the half nothing had tested.

🔑 **The route needs `?heat=1`.** `liveHeatWiring.test.tsx:108` and `:121` are a
matched pair: `/nq/chart` does NOT subscribe and `/nq/chart?heat=1` does, because
asking is what makes the server walk the book twenty times a second. A check run
against the bare route would have measured nothing and read as a failure of the
feature rather than of the URL.

## The three runs

| run | offered subprotocol | subscribed | BKH2 columns | other frames | eviction lines |
|---|---|---|---|---|---|
| 1 | binary + json | yes | 450 in 30 s, 15.00/s | 4 | `state=started`, `total=99` |
| 2 | binary + json | yes | **571 in 29.95 s, 19.06/s** | 4 | `state=started`, `total=24` |
| 3 | json only | yes | 362 in 19.92 s, 18.17/s | 4 | `state=started`, `total=27` |
| 4 | binary + json | **no** | **0** | **4852** | **`total=0`, no `state=started`** |

Runs 1 and 2 are the same client with one difference: run 1 classified each frame
under its own `asyncio.wait_for`, run 2 took one timer for the whole window and
did nothing inside the loop but append. Columns are 3148 to 3188 bytes, magic
`BKH2`.

## Check A: do the columns arrive on the binary subprotocol

**Passed.** 571 columns, correct magic, correct size band, on a socket that negotiated
`booksmart-binary-v1`. There is nothing conditional left in this one.

📐 **And the arithmetic closes, which is the part worth keeping.** 571 delivered
plus 24 evicted is 595 over 29.95 s, or **19.87 columns a second** against the
20.0 that `heatmap_sample_interval_ms=50` implies. The sampler hit essentially
every slot. That is an independent corroboration of BENCH 3's "missing slots
0.000%" from the opposite end of the wire, and it is what says the 19.06/s
delivered rate is a consumer property rather than a producer one.

## Check B: the eviction reporting

**Passed, with a residual.** Everything the mechanism is specified to do, it
does, on the stable key
`websocket.heat_evictions`:

- The `total=N` line is emitted on departure **unconditionally, zero included**
  (`server.py:889-890`), so an empty grep is distinguishable from a removed line.
  Run 4 produced `total=0`.
- `state=started` fires on the 0 to 1 edge only (`server.py:944-955`) and did
  **not** fire for the client that evicted nothing. Both halves are confirmed.

⚠️ **The residual, and it is honest rather than cosmetic: the handoff predicts
that a healthy dashboard which connects and leaves emits exactly one line reading
`total=0`, and no client that actually CONSUMED columns achieved that.** The
fastest loop I could write still shed 24. The `total=0` in run 4 came from a
client receiving no columns at all, which proves the line exists and is emitted
but does not prove the prediction. Whether a browser's socket drains a 20 Hz
stream of 3.1 KB columns without shedding is untested, and it is a Phase 3 input
rather than a Phase 2 defect, because Phase 3 adds the renderer that drains the
mailbox on its own frame clock. Nothing here is evidence that it will not.

## The prediction I got wrong, and the correction

**Before run 3 I predicted a JSON client would receive no columns.** It received
362. I read that as a defect for as long as it took to open the file, and it is
not one.

`server.py:928-936` gates the heat branch on **explicit membership**, not on the
negotiated subprotocol, and its own comment says why: the case being defended
against is "every client still inside its connect window", which has no recorded
topic set and which `_topics_allow` would otherwise admit. A JSON client that
explicitly asks for `HEAT_COLUMN` is not that case, and the server serving it is
the code doing what it says.

So the handoff's sentence *"A JSON client must receive none"* is shorthand for
the no-subscription case, and run 4 is the control that actually tests it. **Run
4 is also the strongest single result here**, because it shows the M1 guard is
load-bearing in production rather than only in its unit test: that client
provably had `_topics_allow` returning True, since it received 4,852 msgpack
event frames covering every other stream, and the heat branch still handed it
zero columns.

⚖️ **No fix, and the reason is reachability rather than taste.**
`buildConnectionSubprotocols` (`protocol.ts:21-25`) always offers both wire
subprotocols, so no production client can negotiate JSON-only and subscribe to
`HEAT_COLUMN`. Recorded as **D384** so the next person to run this probe does not
file it as a bug.

🔑 **Same error as the two earlier in this session, which is now three: a number
or a behaviour reasoned about instead of read.** The bucket count, the GC session
window, and now this. In all three the file that settles it was one `Read` away
and the prediction cost more than the read would have.

## A note on the probe's own output

`subscribe reply null` in runs 1, 2 and 4 is the probe, not the server. On
`booksmart-binary-v1` the REPLY is msgpack, not text, and the probe only parses
text frames as JSON. Run 3 negotiated JSON and shows the reply in full:
`{"eventType":"REPLY","reqId":"sub-1","ok":true,"data":{"topics":["HEAT_COLUMN"]}}`.
The msgpack frames are visible in the other runs as magic bytes `\x82\xa9ev`
onward, which is a fixmap followed by the 9-character key `eventType`.
