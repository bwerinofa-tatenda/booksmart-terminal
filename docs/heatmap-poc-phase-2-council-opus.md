# Heatmap POC Phase 2 - council gate, OPUS leg

```
STATUS: complete (for this leg; the COUNCIL is not complete until the caller
        merges the Codex leg)
LAST UPDATED: full findings written and every evidence command re-run against
              fa38f5bd. Report path confirmed un-ignored (.gitignore:214) and
              visible to git as untracked.
LEGS: opus: blind review WRITTEN IN FULL below (this file), 583 lines
      codex: run by the CALLER as a separate leg, deliberately NOT read by this
             leg and NOT merged here. This file is ONE LEG, not the council.
             A reader must not take it as the consolidated verdict.
CONFIRMED: B1, B2, M1-M6, N1-N9 - 17 findings, each with its evidence command
REFUTED: R1-R10, kept in full rather than deleted
OUTSTANDING: nothing for this leg. Consolidation of the two legs, and the
             adversarial re-verification of BOTH legs' findings, is the
             caller's step.
```

Subject: commit range `d5ecba3^..fa38f5bd` on `main`, 24 files, ~2,300 insertions.
**All line citations are against `fa38f5bd`** unless stated otherwise; the working tree
has moved and is shared with a second session.

This gate runs before two irreversible actions: (1) a Python image rebuild and recreate
onto the live emission path, and (2) `scripts/deploy.ps1` onto the public TLS edge.

---

## VERDICT

**REJECT.** Two blockers, both on the live path, both of which the deploy arms rather
than reveals: at `HEATMAP_SAMPLE_INTERVAL_MS=50` the sampler stalls the shared event loop
for 150-600 ms every 10 seconds (measured, with the 1 Hz control), and it pays that cost
for a stream that has **zero possible subscribers** at this commit, so the plan's
own argument that the half-landed state is "inert" is false in the one direction that
matters.

---

## Cull

**27 raw candidates → 17 verified → 10 refuted.**

Refuted, with the reason, because a review that refutes nothing has not looked hard
enough. Each of these was a candidate finding I formed and then killed against the code:

| # | Candidate | Why it is wrong |
|---|---|---|
| R1 | A header-only frame throws in `decodeBkh2` (`row_count <= 0`) | `column.py:115` packs `ROW_COUNT` (1024) on the header-only branch too, per A-D9. `row_count` is never 0 on the wire. |
| R2 | `AttributeError` on `best_bid_ask`/`get_bbo` under `FEED_MODE=synthetic`/`replay`, since `divergence.py:75-76` calls both unguarded | `order_book = OrderBook()` is unconditional at `main.py:2333`; the monitor always watches a real `OrderBook`, whatever the feed. Only `drop_counts` varies, and that one *is* guarded (`main.py:2056`). |
| R3 | The 300 ms stall overflows the NATS inbound queue | `nats_feed.py:334` is `asyncio.Queue(maxsize=50_000)`. NQ MBP at peak does not put 50,000 messages in 300 ms. |
| R4 | `_client_heat` and `_clients` desync, so `broadcast_heat_column` KeyErrors on a torn-down client | Teardown at `server.py:648-656` is fully synchronous inside the handler, and `stop()` clears `_clients` (`:542`) before `_client_heat` (`:550`). `_enqueue_for_client:894` also guards. |
| R5 | `isColumnFrame` false-positives on a real msgpack frame beginning `0x42` | `0x42` is msgpack positive fixint 66, a *complete* one-byte document; the server only ever packs a map (`_encode_binary`, `server.py:664-671`), so byte 0 is `0x8n`/`0xde`/`0xdf`. All four magic bytes are checked (`codec.ts:22`). |
| R6 | `frameToWorkerMessage` changes behaviour on the existing event path | For a decoded object it returns `{msg:{type:'event',event:normalizeFrame(decoded)}}`, byte-for-byte the old inline branch; for a non-object it returns `null` and the worker posts nothing, as before. |
| R7 | A raised exception in `live()`/`emit()` kills the sampler *silently* | `main.py:6389` attaches `log_background_task_exception("heatmap_sampler")`, which logs at ERROR with the traceback (`main.py:6290-6303`). Downgraded to N4 (it is logged, but never restarted). |
| R8 | `permessage-deflate` at 20 Hz is an unanswered open item | Answered and recorded 2026-08-21: ratio 0.107-0.120 with context takeover, 10-57 us/frame, ~0.1% of one core. `tasks/heatmap-phase-2-2026-08-21.md` §"permessage-deflate stays on"; plan §2.8 carries the same table. Removed from open questions. |
| R9 | `server.py:897` KeyErrors when `_client_heat_evictions` lacks the key | Both dicts are written together at connect (`:613-614`) and popped together at disconnect (`:653-654`), and `:894` returns before `:897` on a missing key. |
| R10 | `order_book.best_bid_ask()` (`:397-407`) is not equivalent to `get_depth(1)` because it ignores zero-size levels | `_set_mbp_level` pops a level the moment its size reaches zero (`order_book.py:358-361`), so no zero-size key exists to skip. `max`/`min` with `default=None` over the surviving keys is exactly the touch. |

---

## BLOCKERS

### B1. At 20 Hz the sampler stalls the shared event loop for 150-600 ms every 10 seconds, and the stall is in a method the plan never costs

`src/booksmart/heatmap/sampler.py:256-282`, specifically `:277`.

**What is wrong.** `_recompute_scale_ref` appends one entry to `self._scale_samples` **per
sample**, not per second (`:267`), and prunes on a 60-second cutoff (`:268-270`). At
`interval_ms=1000` that window holds 60 entries. At `interval_ms=50` it holds **1,200**,
each carrying the full in-band size list. Every 10 seconds (`:272-276`) the whole pool is
flattened and `sorted()` on the event loop, synchronously, inside `ColumnSampler.sample()`,
which is called from `run()` (`:207`) with no thread offload and no yield.

The pool is 20x larger at 20 Hz *and* it is sorted 20x more often per column emitted. Nothing
in the class re-derives this for the new cadence: the docstring at `sampler.py:107-109` still
reasons from *"At 1 Hz a 60 s window is about 12,000 size samples"*, which is the 1 Hz number,
left unchanged by 2.4a.

**Failure scenario, concrete.** NQ, `HEATMAP_SAMPLE_INTERVAL_MS=50`, `HEATMAP_LIVE_ENABLED=true`,
a book of the shape the plan's own harvest describes (673 in-band levels, ~48.6% out of band,
~1,310 total). Every 10th second, `sample()` blocks the loop for 150-300 ms. On that loop sit
the NATS consumer for `rithmic.{trade,bbo,mbp,mbo}.NQ`, every `_drain_client_queue` task, the
scheduler, the Telegram sender and the signal path. This is a **signal-emitting product**.

**Evidence.** The decisive measurement is not `sample()` in a for-loop; it is the real
coroutine on a real asyncio loop with a co-resident 10 ms heartbeat standing in for every
other consumer, run at 1000 ms (control, what GC/ES/NQ run today) and at 50 ms (the POC):

```
$ cd <worktree at fa38f5bd> && PYTHONPATH=src python scratchpad/bench_loop_lag.py 80
{'interval_ms': 1000, 'frames': 80,   'heartbeats': 8001, 'lag_p50_ms': 7.71, 'lag_p99_ms': 17.85,  'lag_max_ms': 106.05, 'lag_over_50ms': 7,   'lag_over_100ms': 1,   'recomputes': 9, 'mean_lag_ms': 7.948}
{'interval_ms': 50,   'frames': 1541, 'heartbeats': 8000, 'lag_p50_ms': 8.25, 'lag_p99_ms': 334.72, 'lag_max_ms': 609.11, 'lag_over_50ms': 598, 'lag_over_100ms': 381, 'recomputes': 9, 'mean_lag_ms': 21.853}
```

Read the control first: the p50 of 7.7 ms is the Windows timer floor and is present in both
arms, so it is not the signal. The signal is the tail. **p99 lateness goes from 17.85 ms to
334.72 ms; the count of heartbeats more than 100 ms late goes from 1 in 8,001 to 381 in
8,000.** Every other coroutine on that loop eats the same latency.

Decomposed, same book, 90 seconds of samples at 50 ms:

```
$ PYTHONPATH="src;<scratchpad>" python scratchpad/bench_parts.py
sample() whole         n= 1800 mean=  8.680 ms p50=  7.314 max= 314.799 total=  15624.2 ms
  _resolve_mid         n= 1800 mean=  1.258 ms p50=  1.099 max=   7.697 total=   2264.5 ms
  _to_ticks            n= 1800 mean=  1.554 ms p50=  1.325 max=   9.465 total=   2797.7 ms
  _recompute_scale_ref n= 1800 mean=  1.389 ms p50=  0.399 max= 305.227 total=   2500.9 ms
  _accumulate          n= 1800 mean=  3.174 ms p50=  2.882 max=  15.685 total=   5712.6 ms
recompute worst 12 ms: [305.2, 278.0, 272.6, 239.2, 227.2, 183.4, 94.0, 39.9, 5.3, 4.2, 3.6, 3.5]
scale window entries: 1200 pool: 807600
```

and the 1 Hz control for the same code, showing the window and the pool are the mechanism:

```
$ PYTHONPATH="src;<scratchpad>" python scratchpad/bench_sampler.py 90
{'interval_ms': 1000, 'samples':   90, 'mean_ms': 11.124, 'p99_ms': 32.581, 'max_ms':  32.581, 'recomputes': 9, 'scale_window_entries':   60, 'pool_size_at_end':  40380, 'cpu_pct_of_wall':  1.11}
{'interval_ms':   50, 'samples': 1800, 'mean_ms': 10.215, 'p99_ms': 18.612, 'max_ms': 337.564, 'recomputes': 9, 'scale_window_entries': 1200, 'pool_size_at_end': 807600, 'cpu_pct_of_wall': 20.43}
```

An earlier run on a less loaded host gave max 222 ms and 10.8% of a core; the two runs bracket
it. The host is Windows and production is Linux in a container, so treat the absolute
milliseconds as indicative and the **control-versus-test delta** as the finding. The mechanism
is CPU-bound Python, not a timer artifact, so it transfers.

Note also `'frames': 1541` against 1,600 expected in the 80-second run: at 20 Hz the sampler's
own absolute-target clock (`run()`, `:200-210`) misses **3.7%** of its grid slots under nothing
heavier than a 10 ms heartbeat. That is the metric Step 2.9 calls "missing 50 ms grid slots",
failing before the deploy.

**Why nothing caught this.** The plan costs the change at `docs/heatmap-poc-plan.md:2500-2502`:
*"at 50 ms the book is walked twenty times a second instead of once, on NQ. `sample()` calls
`get_resting_levels()` and `_to_ticks()` per call."* Those two are ~18% of the cost on this book
and **0% of the stall**. `_recompute_scale_ref` is named nowhere in the plan as a cost, and
`_accumulate` - the single largest consumer at 36.6% - is named nowhere either. See M2 for the
instrument that was supposed to catch it and is aimed at the same wrong pair.

**Suggested fix (this is a review, not an edit).** Any one of: key `_scale_samples` by
second and merge within the second, so the window stays 60 entries at any cadence; keep a
bounded reservoir instead of the full pool; or hand the percentile to
`asyncio.to_thread`. The first is the smallest and matches the docstring's own stated intent
("seconds, not columns"). Whatever is chosen, re-run `bench_loop_lag.py` and require the
50 ms arm's `lag_over_100ms` to be within an order of magnitude of the 1000 ms arm's.

---

### B2. The 20 Hz cost is paid for a stream with no possible subscriber, and the deploy-order argument that calls this state "inert" is false

`src/booksmart/main.py:2075-2085`, `src/booksmart/websocket/server.py:1083-1116`,
`docs/heatmap-poc-plan.md:2585-2587`.

**What is wrong.** The plan justifies shipping the Python image first with:

> *"A Python image carrying `HEAT_COLUMN` with no client to subscribe emits nothing, because
> D23 gates the loop on a subscriber, so that half-landed state is inert."*

D23's gate is at `broadcast_heat_column` (`server.py:1095-1116`) and skips **only the per-client
fan-out**. The sampler still runs. `main.py:2075-2077` says so in its own comment: *"D23, at the
flag rather than at the frame. One sampler serves both paths, so the book walk happens either
way and the only work left to skip is the per-client fan-out."* So 2.4a's design and 2.8's
deploy-safety argument contradict each other, and each is internally consistent, which is why
per-phase review passed both.

The half-landed state is not inert. It is B1's 20% of a core and B1's 150-600 ms stalls, with
**zero** frames delivered.

**And there is no subscriber to reach, by design.** Verified three ways:

```
$ git --no-pager grep -n "HEAT_COLUMN" fa38f5bd -- frontend
(no output, exit 0)

$ git --no-pager grep -ln "onHeatFrame\|HeatMailbox" fa38f5bd -- frontend
fa38f5bd:frontend/src/features/heatmap/heatMailbox.test.ts
fa38f5bd:frontend/src/features/heatmap/heatMailbox.ts
fa38f5bd:frontend/src/services/ws/ConnectionManager.ts

$ git --no-pager grep -n "new ConnectionManager" fa38f5bd -- frontend
fa38f5bd:frontend/src/features/heatmap/heatMailbox.test.ts:133
fa38f5bd:frontend/src/services/datasource/WebSocketDataSource.ts:26
fa38f5bd:frontend/src/services/ws/ConnectionManager.test.ts:215
```

`WebSocketDataSource.ts:26-38` is the only app-code construction and passes `onSnapshot`,
`onUnauthorized`, `workerFactory` and `onRestored` - **no `onHeatFrame`**. So even a frame that
arrived would hit `ConnectionManager.ts:142`, `this.onHeatFrame?.(msg.frame)`, and be dropped.
And since nothing sends a `subscribe` naming `HEAT_COLUMN`, `has_heat_subscribers()`
(`server.py:1083-1093`) is **permanently False** and `broadcast_heat_column` early-returns on
every one of the 20 frames per second.

This is not an implementation gap. The plan puts the subscription in Phase 3:
`docs/heatmap-poc-plan.md:2769-2771` - *"**3.5** Add a dev-only route... The route subscribes to
`HEAT_COLUMN`... written `'HEAT_COLUMN' as ContractEventType`"*.

**Consequences that follow, and they are what make this a blocker rather than a curiosity:**

1. The **frontend** half of the 2.8 deploy ships to the public TLS edge with **no reachable
   behaviour change at all** - `codec.ts`'s magic check, `protocol.ts`'s heat variant,
   `ConnectionManager`'s `case 'heat'` and `HeatMailbox` are all unreachable without a
   subscriber - while carrying real live-path risk in the two files it *did* change on the
   hot path: `worker.ts`'s rewritten `sock.onmessage` and `login.ts:80-85`'s new narrowing in
   the **authentication** handler. Risk with no upside is not a deploy, it is an exposure.
2. 2.8's acceptance check (`:2607-2610`) - *"in the browser console, frames arriving at ~20 Hz,
   decoding through `decodeBkh2` without throwing, with `header.tier == 0` and `epoch_ms`
   advancing 50 ms per frame"* - cannot be satisfied by the application. It is satisfiable only
   by hand-driving a raw socket from the console, and doing that has its own consequence: see M1.
3. Step 2.9 / BENCH 3 is Phase 2's success criterion S3 (`:2244-2248`), and it is not run.

**Suggested fix.** Either (a) do not deploy the Python image with `HEATMAP_LIVE_ENABLED=true`
until Phase 3.5 exists, and land the frontend with 3.5 rather than now, or (b) move the cost
gate to where the plan's argument assumes it already is: have `run()` skip `sample()` entirely
when `emit is None and not ws_server.has_heat_subscribers()`. (b) makes the "inert" sentence
true and is a few lines; it also subsumes M6.

---

## MAJOR

### M1. A client that has never sent `subscribe` receives HEAT_COLUMN frames as soon as any other client subscribes - and the docstring names this hazard while closing only half of it

`src/booksmart/websocket/server.py:869-877` and `:891-898`, against `:1083-1093`.

`has_heat_subscribers()` deliberately does **not** count a client with no recorded topic set,
and says why:

> *"A client with no recorded topic set does NOT count. Every client starts that way and
> `_topics_allow` admits all types for it, so counting it here would make the gate below true
> for the whole connect window of any client on any page."*

The delivery side was not given the same treatment. `_enqueue_for_client:891` calls
`_topics_allow`, which returns `True` when `topics is None` (`:872-874`, the documented
back-compat rule). So the moment **one** client subscribes to `HEAT_COLUMN`, every client that
has not yet sent a subscribe starts receiving 20 binary frames a second.

**How long is that window?** `ConnectionManager.ts:126` is
`if (this.desiredTopics.length > 0) this.sendSubscribe(this.desiredTopics);` and `desiredTopics`
starts empty, populated only by `replaceTopics()`. So the window is "until the app calls
`replaceTopics` with a non-empty set" - and on any page or client that never does, it is
**forever**.

`_send_to_client:679-691` then relays the raw bytes on **both** subprotocols by design
(*"relayed untouched on both subprotocols"*), so a JSON-subprotocol client receives a binary
WebSocket frame it never asked for and cannot parse.

**Verified, not reasoned**, using the repo's own attach helper so the shape is the shipped one:

```
$ PYTHONPATH=src python - <<'PY'   # loads tests/websocket/test_heat_stream.py helpers
has_heat_subscribers: True
devroute got a column:             True
NO-SUBSCRIBE client got a column:  True | evictions: 2
settled TRADE-only got a column:   False
CONTROL no subscriber, gate: False
CONTROL fresh client got a column: False
```

The control matters: with nobody subscribed, the no-subscribe client gets nothing. It is the
*other* client's subscription that opens the door for it. A `topics=["TRADE","PRICE_TICK"]`
client is correctly filtered, so the bug is exactly the `None` case.

**Concretely:** the operator performs 2.8's browser-console check (see B2, consequence 2) by
subscribing a console socket to `HEAT_COLUMN`. At that instant every dashboard connected to
NQ that has not yet sent its subscribe begins receiving ~2.7 KB frames at 20 Hz on the public
TLS edge.

**Not covered by any test.** `tests/websocket/test_heat_stream.py:85-96`
(`test_heat_frames_are_topic_filtered`) uses `topics=["TRADE"]` for its bystander, which is the
case that works. No arm attaches `topics=None` and asserts no delivery.

**Fix.** In `_enqueue_for_client`, require explicit membership for `HEAT_EVENT_TYPE` rather than
going through `_topics_allow` - i.e. `HEAT_EVENT_TYPE in (self._client_topics.get(websocket) or
frozenset())`. Add the missing arm.

---

### M2. BENCH 3 - the instrument Step 2.9 adds specifically to see 2.4a's cost - measures the two methods that are not the cost

`docs/heatmap-poc-plan.md:2653-2655`.

> *"One row is added, because 2.4a introduced the cost and nothing else would see it: **book
> walks per second**, and the wall time `sample()` spends in `get_resting_levels()` and
> `_to_ticks()` at 20 Hz."*

Measured (B1's decomposition): `_to_ticks` is 2,797.7 ms of 15,624.2 ms and `get_resting_levels`
is not even timed separately because on the harness book it is a bare return; together they are
under 20%. `_recompute_scale_ref` (the stall) and `_accumulate` (36.6%) are **not in the
instrument**. So the plan's own success criterion, run as written, would report a healthy number
and pass while the loop was stalling for 300 ms every 10 seconds.

This is the composition failure a per-phase review structurally cannot catch: 2.4a introduces
a cost, 2.9 adds an instrument for it, and the two were specified against different mental
models of where the cost is.

**Fix.** The row should be whole-`sample()` wall time with a per-method breakdown, plus the
event-loop lateness of a co-resident ticker. `scratchpad/bench_parts.py` and
`scratchpad/bench_loop_lag.py` are two working shapes for it.

---

### M3. `has_heat_subscribers` is unpinned: rewriting it as the natural, wrong implementation passes all 400 relevant tests

`src/booksmart/websocket/server.py:1083-1093`.

Mutation applied in a detached worktree, baseline first:

```
BASELINE: (0, '... 400 passed, 9 skipped, 820 warnings in 67.90s')
M1_has_heat_subscribers_via_topics_allow: exit=0 SURVIVED
```

The mutant is:

```python
return any(self._topics_allow(client, HEAT_EVENT_TYPE) for client in self._clients)
```

which is the implementation an engineer reaches for first, and is **exactly the hazard the
method's own docstring warns about**. Under it the gate is true for the whole connect window of
any client on any page, so B1's fan-out runs against clients that never asked - the same defect
as M1, one layer up. Nothing in the suite notices.

**Killing arm to add:** attach a client with `topics=None`, call `broadcast_heat_column`, assert
`server._client_heat[ws] is None` and that `has_heat_subscribers()` is False. That single arm
kills this mutant and M1's defect together.

---

### M4. Drain order is unpinned: draining heat FIRST passes the whole suite

`src/booksmart/websocket/server.py:913-946`.

```
M2_drain_heat_first: exit=0 SURVIVED
```

`_drain_client_queue`'s docstring makes the ordering load-bearing (*"Heat drains last because it
is the only stream that discards under pressure"*), and it is: with a per-send latency above
50 ms, the one-slot mailbox is refilled between every two sends, so a heat-first loop starves
the trade tape indefinitely - the exact failure `test_heat_does_not_evict_the_trade_tape`
(`tests/websocket/test_heat_stream.py:137-158`) is written to prevent, and that test does not
see it because it inspects the *queue*, never the drain.

The one heat test with a real drain task, `tests/websocket/test_binary_frame_relay.py`, queues
nothing else, so order is unobservable there too.

**Killing arm:** with a real drain task and an artificially slow `send`, queue one `TRADE` and
refill the heat slot on every send; assert the `TRADE` is sent.

---

### M5. `_accumulate` does no observable work when there is no store consumer - which is the POC's exact NQ configuration - and nothing pins it

`src/booksmart/heatmap/sampler.py:167` and `:293-332`.

```
M3_skip_accumulate_when_emit_is_none: exit=0 SURVIVED
```

The mutant guards the call with `if emit is not None:`. It survives because with `emit=None`
every path in `_accumulate` that has an effect outside `self._states` is behind
`if emit is not None` already (`:307`, `:330`). Measured, this is **5,712.6 ms of 15,624.2 ms,
36.6% of the sampler's CPU**, spent maintaining five tier accumulators whose output is discarded.

Production is measured at `HEATMAP_STORE_ENABLED=false` on all three product containers, so
`heatmap_writer is None`, so `emit is None`. **This is not a hypothetical configuration; it is
the one the POC will deploy.**

Two readings and both are findings. As a test-quality finding: the survivor shows the tier
ladder is unpinned in the configuration that will actually run. As a simplification finding
(global §2): a third of the live-path CPU is dead work under the shipped settings.

Note this is not a licence to apply the mutant as a fix - a future `HEATMAP_STORE_ENABLED=true`
with a 50 ms interval needs the accumulator warm across the flag. But the *cost* should be
skipped when both consumers are absent, which is B2's suggested fix (b).

---

### M6. `HEATMAP_LIVE_ENABLED` gates the sampler's start but not its cost, so the D23 cost gate does not do what D345 says it does

`src/booksmart/main.py:2037-2085`.

`_start_column_sampler` starts the sampler when `heatmap_writer is not None` **or**
`live_enabled`. The comment at `:2075-2077` and `tests/websocket/test_heat_stream.py:11-15`
both state that *"the cost D23 exists to avoid is carried by `HEATMAP_LIVE_ENABLED` at the
sampler's start rather than per frame."* That is true only for the `heatmap_writer is None and
not live_enabled` case, which is today's production. It is **false for the POC's NQ**, where
`live_enabled` is true and there is no subscriber: the flag is on, the sampler runs at 20 Hz,
D23 skips the fan-out, and the cost is paid in full. The cost gate has no state in which it
is on and the cost is avoided.

This is B2 restated at the wiring layer, and it is listed separately because the fix lands here
rather than in the plan.

---

## MINOR

### N1. `HEATMAP_SAMPLE_INTERVAL_MS=0` crash-loops the product at boot, and nothing validates it

`src/booksmart/config.py:577-578` (no `gt=0`), `src/booksmart/heatmap/sampler.py:105`.

```
$ PYTHONPATH=src HEATMAP_SAMPLE_INTERVAL_MS=0 python -c "..."
interval parsed: 0
RAISED at construct: ZeroDivisionError integer division or modulo by zero
```

`_start_column_sampler` constructs `ColumnSampler` synchronously at `main.py:6382`, inside
`main()` and not wrapped, so the exception takes down the whole product. This matters more than
a typo normally would because the setting arrives through `.env.prod`, which is the
**delayed-action** live path (D305): the edit sits inert until the next recreate and then fires,
in a different session from the one that wrote it, with a watchdog container running.
`gt=0` on the field costs one line.

### N2. An interval that does not divide 1000 silently corrupts the stored roll-up

`src/booksmart/heatmap/sampler.py:105` and `:342`.

`self._samples_per_second = max(1, 1000 // interval_ms)` is integer division, and
`expected = period * self._samples_per_second` is A-D5's divisor. At `interval_ms=300` the real
rate is 3.33/s and `expected` is 3, so every level size is **overstated by up to 33%** and
`FLAG_PARTIAL` never sets. At `interval_ms=1500`, `expected` is 1 while the real rate is 0.67,
so tier 1 understates by a third and PARTIAL sets on every bucket. Nothing rejects the value.
The POC's 50 and the default 1000 both divide cleanly, so this is latent - but it is a data
corruption, not a crash, and it would be found in the store months later.

### N3. The sampler docstring still reasons from the 1 Hz window it no longer has

`src/booksmart/heatmap/sampler.py:107-109`: *"At 1 Hz a 60 s window is about 12,000 size
samples, so the p99 knee rests on about 120 observations."* Measured at 50 ms the pool is
**807,600**, so the p99 knee rests on about 8,076 observations. This is the comment that would
have prevented B1 had it been re-derived when 2.4a made the cadence a setting.

### N4. One exception from `live` or `emit` kills the column stream for the life of the process

`src/booksmart/heatmap/sampler.py:207-209`. Neither `self.sample(...)` nor `live(frame)` is
guarded, and `run()`'s `while True` has no `try`. It **is** logged (`main.py:6389`, refuting R7),
but nothing restarts it, nothing surfaces it to the dashboard, and `broadcast_heat_column` runs
arbitrary per-client code. Compare `_drain_client_queue:952-957`, which catches `Exception`
around each send precisely so one bad client cannot take the loop down.

### N5. The sampler misses 3.7% of its own grid slots at 20 Hz under a 10 ms co-resident ticker

Same command as B1: `'frames': 1541` against 1,600 in 80 seconds. `run()`'s `delay < -period`
branch (`:204-206`) re-anchors and emits nothing for the skipped slots, which is the correct
behaviour, but the rate is the metric Step 2.9 calls "missing 50 ms grid slots" and it is
already failing on a host doing nothing else. Worth measuring in the container before the
deploy rather than after.

### N6. `frameToWorkerMessage` and `HeatMailbox.accept` discard `byteOffset`/`byteLength`, where `decodeBkh2` is careful about them

`frontend/src/services/ws/protocol.ts:229-238`, `frontend/src/features/heatmap/heatMailbox.ts`.

`const frame = decoded.buffer as ArrayBuffer` takes the whole underlying buffer, and
`accept` does `decodeBkh2(new Uint8Array(frame))`. In the shipped path this is safe:
`worker.ts:144` sets `binaryType = 'arraybuffer'` and `codec.ts:31` wraps it whole, so
`byteOffset` is always 0. But `decodeFrame`'s own signature admits `Uint8Array`
(`codec.ts:25-27`), so a caller passing a sub-view would transfer the wrong bytes and decode
from the wrong offset, silently. `bkh2.ts` handles offsets correctly, which makes the asymmetry
a trap rather than a consistent simplification. Latent; costs two lines to close.

### N7. The disconnect guard in the heat branch is unreachable, and its mutation survives

`src/booksmart/websocket/server.py:894-895`.

```
M4_drop_disconnect_guard: exit=0 SURVIVED
```

`if websocket not in self._client_heat: return` cannot fire from `broadcast_heat_column`,
because teardown is synchronous (R4) and `_enqueue_for_client` never awaits. Either it is dead
defence that should go, or there is a path the author had in mind that no test records. Either
way, an unpinned guard reads as protection and is not.

### N8. The deploy builds from the shared working tree, not from `fa38f5bd`

`docker compose ... build booksmart-nq` and `scripts/deploy.ps1` both read the working tree. Two
sessions share this tree with no branches, and `git status` at review time showed modifications
in `frontend/src/features/options/optionsHistory.test.tsx`,
`frontend/src/features/orderflow/lastSession.test.ts` and an untracked
`frontend/src/test/must.ts` from the other session. Those are test-only today, so the image and
the `dist` would still be `fa38f5bd`'s product code - but that is luck, not a property. Confirm
`git status --porcelain -- src frontend/src` is clean of non-test paths immediately before the
build, and record the sha the image was built from.

### N9. `heatMailbox.test.ts`'s manager arm uses a single product, so a wrong-key mutation only dies on a constant

`frontend/src/features/heatmap/heatMailbox.test.ts:125-146` subscribes only `'gc'` and asserts
`seen` equals `[['gc', 9_999]]`. A mutation hardcoding `'es'` dies; a mutation that closes over
the wrong connection's `id` in a two-product setup would not. `ConnectionManager.ts:294` is
correct as written; the arm just does not pin it. Add a second product.

The rest of that file is good adversarial work and should be said so: the `joinColumns` seam arm
(`:89-108`) annotates from `HeatmapHistoryColumn` rather than `ReturnType<HeatMailbox['drain']>`,
which is what makes it a compile-time check rather than a tautology, and the comment explains
why. The `does not reach the event listeners` arm (`:148-163`) pins the negative half of the
switch. Both are the standard this review is asking for elsewhere.

---

## What is right, and worth not breaking in the fix

Stated because a reject that lists only defects invites a rewrite of things that are correct.

- `_live_stamp_ms` (`sampler.py:284-291`) and the tier-0-as-accumulator change are the actual
  substance of 2.4a and they are right. The four sampler arms around them (stamp grid, one
  tier-0 frame per second, average-not-sum, PARTIAL dip) plus the explicit 1 Hz positive control
  are well built, and the 1 Hz control is what stops the fix from being derived from the 50 ms
  case.
- `order_book.best_bid_ask()` (`:397-407`) is a genuine improvement, correct (R10), and correctly
  motivated: `get_depth(1)` sorted both whole sides for a touch read, at 20 Hz.
- `M5_no_eviction_count` and `M6_counters_read_late` were both **killed**, so the eviction counter
  and M8's unconditional counter read are load-bearing and pinned. The `_counters_rising` design
  (read first, unconditionally, so a rise landing during agreement is not re-read as fresh) is
  subtle and correct.
- The `case 'heat'` placement in `onWorkerMessage` rather than in `dispatch`, with the G4 comment
  explaining that a branch in `dispatch` would be unreachable, is exactly the kind of decision
  that should be recorded next to the code.
- `login.ts:80-85` narrows rather than assumes, and says why.

---

## Open questions (neither confirmed nor refuted)

1. **Whether B1's stall can manufacture a false `DIVERGED`.** I formed this and could not settle
   it. `check()` reads `get_bbo()` and `best_bid_ask()` with no await between them, so the two
   are mutually consistent at that instant, and a post-stall burst drains in arrival order, so
   book and quote should converge together within one message. The dwell is wall-clock, so a
   stall spanning it does extend an episode past 100 ms. Whether a 300 ms freeze followed by a
   burst drain produces a >100 ms disagreement in practice needs live tape, not reasoning.
   Recording it because it is the shape of a false data-quality alarm on a real product.
2. **The absolute millisecond figures on Linux.** Every measurement here is on the Windows host.
   The mechanism is CPU-bound Python and the control-versus-test delta is the finding, but the
   container's numbers will differ and BENCH 3 should produce them.
3. **`permessage-deflate`'s browser-side inflate cost at 20 Hz**, explicitly labelled *not
   measured and it matters* in `tasks/heatmap-phase-2-2026-08-21.md`. It lands on the same main
   thread as the render. Not this phase's blocker because no browser will receive a frame
   (B2), but it becomes one at Phase 3.

---

## What I verified

| Check | Command | Result |
|---|---|---|
| Baseline suite, clean worktree at `fa38f5bd` | `PYTHONPATH=src python -m pytest tests -q` | **6215 passed, 27 skipped** in 700.48s, exit 0 |
| Lint | `PYTHONPATH=src python -m ruff check src scripts tests` | `All checks passed!` |
| Frontend types | `cd frontend && npm run typecheck` (`tsc -b --noEmit`, **not** `npx tsc --noEmit`, per D349) | clean, exit 0 |
| Frontend tests | `cd frontend && npx vitest run` | **140 files, 1573 tests passed**, 141.62s |
| Mutation harness, baseline first, verdict on exit code | `python scratchpad/mutate.py` | baseline `(0, '400 passed, 9 skipped')`; **M1, M2, M3, M4 SURVIVED; M5, M6 killed** |
| Event-loop lag, 1 Hz control vs 50 ms | `python scratchpad/bench_loop_lag.py 80` | p99 17.85 ms → **334.72 ms**; >100 ms late 1/8001 → **381/8000** |
| Per-method cost at 50 ms | `python scratchpad/bench_parts.py` | recompute max **305.2 ms**; `_accumulate` **36.6%** of total |
| Window/pool growth, 1 Hz vs 20 Hz | `python scratchpad/bench_sampler.py 90` | 60 entries / 40,380 pool → **1,200 / 807,600**; CPU 1.11% → **20.43%** |
| `topics=None` heat delivery | inline probe loading `tests/websocket/test_heat_stream.py` helpers | **leaks**, with a clean control |
| `interval_ms=0` | inline `Settings()` + `ColumnSampler()` | parses to 0, **`ZeroDivisionError`** at construct |
| No frontend subscriber | `git grep -n "HEAT_COLUMN" fa38f5bd -- frontend` | **no output** |

**Could not check:** anything requiring the running containers under load (I did not exec into
production for this); the container's own timing; live NQ book shape at the open, so the harness
book is the plan's harvested shape rather than a capture; and the two frontend test files the
other session has modified in the working tree, which differ from `fa38f5bd` (test-only, and
they do not reach `dist`).

**Not run, deliberately:** `npm run build` (writes the live caddy mount), `npm run test` (watch
mode), `docker compose config` (inlines `.env.prod`), and any read of `.env.prod`/`.env.staging`.
The production settings cited here (`HEATMAP_STORE_ENABLED=false` on all three product
containers) came from a redacted `docker inspect` of the container environment, names and that
one boolean only.

---

## Counts, stated so a later summary cannot shrink them

**27 raw candidates → 17 verified findings → 10 refuted.**

**Verified: 2 blockers, 6 major, 9 minor.**

- Blockers: **B1**, **B2**
- Major: **M1**, **M2**, **M3**, **M4**, **M5**, **M6**
- Minor: **N1**, **N2**, **N3**, **N4**, **N5**, **N6**, **N7**, **N8**, **N9**
- Refuted: **R1**-**R10**
- Open questions: **3**

Mutation survivors that should each gain a killing arm: **4** (M3, M4, M5, N7).

This is the OPUS leg only. The Codex leg was run by the caller and is deliberately not read
or merged here; consolidation is the caller's step.
