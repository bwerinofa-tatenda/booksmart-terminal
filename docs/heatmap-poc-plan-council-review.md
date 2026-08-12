# Council review of `docs/heatmap-poc-plan.md` (2026-08-12)

Two-model council. Opus 5 at max ran blind first, then Codex `gpt-5.6-sol` at high effort ran
independently, then the findings were consolidated and adjudicated. Both legs are read-only.

**Verdict: REJECT.** Not for a design reason. F15, the wire format, D16 and the WebGL2 direction all
survive attack. Phase 0 does not: its opening step is a measurement whose answer is already printed in
the plan's own source document and is true in production right now, and that answer fires the plan's
own Risk 1 STOP before any code is written. Both legs reached REJECT independently.

Cull: 27 opus findings plus 11 codex, deduplicated to a working set, then **23 verified, 6 refuted, 2
verified-correct**. The refutations are listed below so the cull is auditable.

---

## Blockers

### 1. The F14 premise is false, and the document that refutes it is the plan's own source

`docs/heatmap-poc-plan.md:106-110` says the account's MBO request returned `rp_code 0` and then zero
template-160 messages, so removing MBO would have no live behaviour change and the `_levels` collision
is latent.

It does not still hold, and §17 never said it did. `docs/heatmap-feasibility.md:654` labels it
`[HYPOTHESIS]` and `:656` says "It is not confirmed". §22, five sections later and one day before the
plan, measures the opposite:

```
BENCH 0, 601s across the 13:35Z open
mbo:NQU6           202075    340.8/s     30.2 KB/s
mbp:NQU6           237551    400.6/s     32.8 KB/s
```

Live confirmation on production NQ over 60.01 s: `mbo_add_count: 7101, mbo_delete_count: 7145,
mbo_modify_count: 2347`.

The plan cites §17 and never cites §22 or BENCH 0. It read a superseded, explicitly unconfirmed
hypothesis and a "why we changed this" code comment as statements of current state. **Fix:** delete
Step 0.1, substitute §22's measurement, treat Risk 1 as fired.

### 2. Risk 1 has already fired, so the plan cannot execute as written

Risk 1 (`:521-526`) says that if MBO is delivering today, it has been actively corrupting the live NQ
book, and that is a STOP-and-report finding rather than something to roll into a deploy. Steps 0.3 and
0.4 proceed unconditionally with no branch for it.

The collision reproduces in both directions against the real `OrderBook`:

```
after MBP snapshot 500  ->  500
after MBO ADD 10        ->  510   (MBP truth is 500)

MBO ADD 400, then MBP absolute 400 -> 400
then MBO DELETE 400                ->   0   (MBP truth is 400; level deleted)
```

`order_book.py:116-120` applies a delta, `:255` writes an absolute, both write `self._levels`, and
`main.py:5953-5971` drives both from one loop.

This is a live signal-path defect on all three products, not a heatmap matter. The plan's sentence
"The ruling does not depend on the answer; the risk profile does" is wrong in a specific way: by the
plan's own Risk 1, the answer decides whether Phase 0 may deploy at all. That is a gate, not a risk
profile.

### 3. S2 and Step 0.12 are unachievable, and Risk 5's mitigation is backwards

`RithmicConnection.cs:99-103` subscribes MBO for every configured instrument on every connect, with no
reference to `data_types`:

```csharp
foreach (var inst in _config.Instruments)
{
    await _subscriptions.SubscribeMarketData(inst.Symbol, inst.Exchange, ct);
    await _subscriptions.SubscribeDepthByOrder(inst.Symbol, inst.Exchange, ct);
}
```

Live bridge log after connect: `rithmic.subscribe_depth_by_order` for GCZ6 at 18:42:27.758, NQU6 at
18:42:34.092, ESU6 at 18:42:34.128. `NatsPublisher.PublishMbo:196-199` publishes unconditionally with
no subscriber gating. The Codex leg found a second path: `CommandListener.cs:118-119`, the `roll` case,
calls `UnsubscribeDepthByOrder(old)` and `SubscribeDepthByOrder(new)` with no `data_types` check, so
every front-month roll re-adds MBO.

Risk 5 says restarting the bridge prevents the misdiagnosis. It does the opposite: the restart is what
re-subscribes MBO. Two of Step 0.12's three verify clauses are guaranteed to fail while D2 forbids a
C# rebuild, and following it costs a bridge restart that takes GC and ES dark for the reconnect plus
the measured 0.6 to 23.6 s seed window. That blast radius on two products not under test is named
nowhere.

**Fix:** either bring the two C# sites in with the image rebuild that implies, or rewrite S2 to what
the Python change can actually prove.

### 4. `mark_unseeded()` fires on the wrong event, so contract item 1b is not delivered

This is the strongest finding the Codex leg brought and the Opus leg missed. The Python restart
detector keys on the bridge's **process uptime**, `nats_feed.py:907-916`: `now - uptime >
self._last_subscribe_at`. A Rithmic disconnect and reconnect *inside* a long-lived bridge process
leaves `uptime_seconds` climbing, so `_handle_bridge_restart` never fires and D11's `mark_unseeded()`
never runs.

In-process Rithmic reconnects are the common case. One bridge process started 18:42:16 logged
`rithmic.reconnecting reason=connection_lost` attempts 1, 2 and 3 at 18:42:19, 18:42:20 and 18:42:23,
then `rithmic.connected` at 18:42:30, then further `live_bar_connection_lost` at 18:42:41 and 18:42:47.

Through the entire 0.6 to 23.6 s re-seed window the book still reports `is_seeded() == True` and the
renderer draws the pre-disconnect book as live. That is exactly what item 1b exists to prevent, and S5
would pass its test while failing in production. **Fix:** derive unseeded from the condition itself (no
`SNAPSHOT_IMAGE` since the last CLEAR, NO_BOOK or subscribe), not from a process-uptime proxy.

### 5. The specified sampler guarantees a permanent scar rate unrelated to load

D4 (`:150-154`) derives `column_idx` from the wall clock. Step 2.4 (`:424-426`) specifies the producer
as modelled on `_depth_broadcast_loop` with `await asyncio.sleep(0.05)`. `asyncio.sleep(d)` sleeps *at
least* `d`, so the period always exceeds 50 ms and indices are missed by construction:

```
naive sleep(0.05)   wall 12236.5 ms  expected idx 245  emitted 200  MISSING 45 (18.4%)
drift-corrected     wall 10009.3 ms  expected idx 201  emitted 200  MISSING  1 ( 0.5%)
```

Windows timer granularity inflates the magnitude; on Linux at a ~51 ms achieved period it is roughly 2
percent, still 0.4 self-inflicted scars per second on a healthy loop. Risk 4 attributes a high
missing-index rate to event-loop health, which points a diagnostician away from the plan's own loop,
and it poisons S3, S4 and S6. The model being copied is fine because `DEPTH_SNAPSHOT` carries no
wall-clock index; the defect is imported by putting a naive sleep behind an absolute index. **Fix:**
one line, sleep to `t0 + k * 0.05`.

---

## Majors

**Phase 0 breaks four existing green tests, none of them named.**
`test_prompt_builder_render_fields.py:507-512` asserts `"MBO events (last interval): add 12" in out`
and Step 0.6 deletes that line. `test_nats_feed_bridge_restart.py:185` and `:222` assert `data_types ==
["trade", "bbo", "mbo", "mbp"]` and Step 0.4 breaks both. `tests/integration/test_nats_feed.py:876`
asserts `"mbo" in payload["data_types"]`. Compounding: Step 0.5 proposes writing
`test_prompt_omits_mbo_event_counts`, but `:516-518` `test_f15_markers_omit_mbo_line_when_absent` is
already that test and already green, so Step 0.5's claimed red depends on a detail the plan omits.
Step 0.9 proposes creating `tests/feeds/test_nats_feed_bridge_restart.py` when
`tests/test_nats_feed_bridge_restart.py` already exists with the exact fake-NATS harness it wants.

**`dynamics.py:342` `sample_count` is a live F14 consumer missing from the dependency table.**
`sample_count = mbo_add + mbo_del + mbo_mod` on every `LiquidityMarkerEvent`. It is persisted, served
by `history_api.py:375` and `serializers.py`, and typed in `frontend/src/types/events.ts:121,190`.
Step 0.6 removes the three `mbo_*_count` fields and leaves `sample_count`, which becomes a permanent 0
on the wire and in the database with no schema change and no note. The plan's cost claim survives:
marker emission is driven by `_compare_levels` over book levels, not by MBO, so "every v1 marker
remains reachable without MBO" is true. It is the metadata that silently dies.

**D17's ring closes gaps silently after it wraps, and test 3.5 cannot see it.** The flags array uses
`0xFF` for "never received" as an *initial fill* only. Nothing re-arms a slot on wrap and no per-slot
`column_idx` or generation is stored, so after 2,400 columns a skipped index leaves the previous
cycle's payload in place and the renderer draws two-minute-old liquidity where the scar belongs. A jump
of exactly 2,400 lands on the same modulo slot. Step 3.5's mutation runs on a fresh engine where the
initial fill is intact, so it passes for a reason that does not generalise. **Fix:** store an absolute
index or generation per slot, clear skipped slots, clear the ring on a jump of 2,400 or more, and test
before wrap, after wrap, exactly 2,400, more than 2,400, and index reset.

**D13's backpressure claim is false and adds a trade-tape regression.** `server.py:570`
`self._client_hot[websocket] = deque(maxlen=self._outbound_queue_size)` is **one** deque shared by
every hot type. `_HOT_EVENT_TYPES` is `{"TRADE", "PRICE_TICK", "DEPTH_SNAPSHOT"}` and Step 2.4 adds a
fourth at 20 Hz. So "it keeps the 256 newest columns" is wrong: it keeps the 256 newest hot messages of
any type, and heat at 20/s dominates `DEPTH_SNAPSHOT` at 4/s in any stall. The unnamed consequence runs
the other way: a slow client now loses TRADE and PRICE_TICK frames it previously received.

**`VALID_TOPICS` is omitted from Step 2.4's registration list, and the failure mode is silent success.**
`_handle_subscribe` (`server.py:1206-1214`) rejects the whole request on one unknown topic and leaves
the client's set untouched, and `_topics_allow` (`:1140-1147`) returns `True` for every event type when
no set was recorded. A dev route subscribing to an unregistered heat topic gets rejected, falls through
to all-topics, and the heatmap renders correctly while also receiving every other stream. It works,
which is the worst available symptom.

**D12's SUSPECT covers two of three loss counters, does not latch, and is blind to the only real loss
event on record.** It reads `_queue_overflow_drops_by_type` and `_dropped_from_queue_by_type` but not
`_deserialize_drops_by_type` (`nats_feed.py:194`, incremented at `:956` and `:974`), and a MessagePack
failure corrupts the book as much as a queue overflow. It marks only the column during which the
counter moved, while the contract says a level that lost its increment stays wrong until re-seed, so
marking one column and rendering the next 2,399 as clean is the same dishonesty the plan refuses to
commit about gaps. And the one real loss event on record, the NATS restart producing a 51,750.8 ms
divergence episode, increments **none** of these counters because the messages never arrive to be
dropped. The mechanism that catches it is BBO divergence, for which the plan schedules no step.

**`session_open_ms` is the most load-bearing input in D4 and is entirely unspecified.** Two mentions,
no source, no value, no rollover behaviour, and no handling for `now_ms < session_open_ms`, which
yields a negative index and raises `struct.error` on `<I` twenty times a second inside a loop whose
`except Exception: logger.exception(...)` would log a traceback each time.

**The contract's own closing sentence is "Nothing here is implemented", and the plan schedules almost
none of it.** `docs/heatmap-architecture-decisions.md:1379-1380`. The plan schedules D10 and D12 and
nothing else. Item 4 is absent, mechanism 3 is absent, and item 1's empty-snapshot half depends on D1,
untouched at `nats_feed.py:1186`.

---

## Minors

- **Step 2.6's mutation does not fail for the stated reason** (`:451`). Offset 30 is 2-byte aligned and
  constructs fine; only offset 31 throws. Offset 30 silently yields a shifted view. Use 31, or assert
  on values.
- **`test_heat_frames_are_never_persisted` cannot fail** (`:436-439`). `_broadcast` never calls
  `_buffer_message`; `_buffer_message` early-returns for an unregistered type; and
  `_PERSIST_EXCLUDED_TYPES` would exclude it anyway. So Step 2.4's addition to that set is a line that
  can never execute, and D14's rationale is wrong: `DEPTH_SNAPSHOT` is in `_LATEST_ONLY_TYPES:236`,
  which is why its exclusion matters.
- **Step 2.1's JSON arm is a positive control presented as a red arm.** `_send_to_client:629-638` takes
  the `else` branch for a JSON-subprotocol client and `await websocket.send(bytes)` already emits a
  byte-identical binary frame under websockets 14.2. Only the binary arm is genuinely red, and it fails
  on `UnicodeDecodeError`, not the type error the wording implies.
- **Steps 1.1, 2.5, 2.7 and 3.1 take their red from a missing module.** That is a collection failure,
  not evidence the asserted behaviour is wrong, while S7 claims every behaviour change was seen to fail
  for the stated reason.
- **The sampler runs whether or not anyone is watching.** Step 2.4 samples and encodes 4 KB at 20 Hz
  then broadcasts; the topic filter is downstream. The live trading process pays permanent 20 Hz work
  for a dev route nobody has open. One condition fixes it.
- **S1's recorded baseline does not exist** (`:518`), so Step 0.11's "a red test that pre-dates this
  work is a STOP condition" fires on a known order-dependent failure at the first gate.
- **BENCH 4 structurally cannot see the design's worst frame** (`:361-368`). D17 re-derives when the
  newest `base_tick` leaves the middle 1024 rows, which on NQ at 0.25 is 128 points. A ten-minute
  window will essentially never trigger it, so S4's "no frame over 33 ms" would be certified without
  ever running the 19.7 MB re-upload most likely to break it.
- **Line citations into `nats_feed.py` are about 22 lines stale throughout both documents.** Plan
  `:324/:341/:519/:779` are `:346/:363/:541/:801`; D12's are `:192-193, 987, 1011, 1021`; `:1164` is
  `:1186`. The `main.py` citations are all correct, so this is one file's drift, not general rot.
- **`frontend/src/services/auth/login.ts:80` is a second caller of `decodeFrame`** that Step 2.6 does
  not name. `tsc --noEmit` in Step 2.8 catches it, so it costs a surprise rather than a defect.
- **Steps 2.6 and 2.7 are internally inconsistent.** 2.6 routes heat onto its own `WorkerMessage`
  variant; 2.7 adds the mailbox to `ConnectionManager.dispatch:144-162`, which discards anything
  without a string `eventType` at `:150-151`. Pick one.
- **F14 completes only the Python half of replace-do-not-accumulate.** The bridge still receives and
  publishes about 340 MBO msg/s per instrument to a subject with no subscriber, permanently, with the
  C# out of scope by ruling. Under this repo's design principles that is a stopgap needing a
  decision-log entry with an owner and a removal trigger.

---

## Refuted findings, listed so the cull is auditable

- WebGL2 `MAX_TEXTURE_SIZE` guaranteed minimum is 2048, so a 2400-column texture is unsafe. **Refuted
  by command:** headless Chromium reports `maxTex: 8192` and `texStorage2D(RG16UI, 2400, 2048)` returns
  `getError() == 0`.
- Playwright needs GL flags for Step 3.5. **Refuted:** default `chromium.launch()` yields a WebGL2
  context.
- `login.ts:80` would receive the 82 KB/s heat firehose. **Refuted:** `server.py:541-553` returns for
  unauthenticated clients *before* `self._clients.add(websocket)`.
- F14 orphans the MBO reconstruction code. **Refuted:** `synthetic_feed.py` and `replay_feed.py` still
  emit `OrderBookEvent`.
- Copying `_buffer_message` would put heat frames in the replay ring. **Refuted:** `server.py:640-646`
  early-returns for a type in neither registry.
- Codex finding 4, "the 500 ms dwell recommendation is weak, prefer 750 ms". **Refuted:**
  `heatmap-feasibility.md:4492` is already titled "Threshold recommendation, revised to 750 ms" and
  already made that argument. Codex attributed to the plan a number the plan does not contain.

**Verified correct, no change needed:** D6 header arithmetic (`struct.calcsize('<IBBHIQiHHi') == 32`,
magic `BKH1` to `0x31484B42`); D15's msgpack collision argument (dict first byte is `0x80`-`0x8f`,
`0xde` or `0xdf` for n = 0, 1, 15, 16, 100, 70000, never `0x42`); D16 (brute-forced 4,225
configurations including 2,120 disjoint and 380 exact-touch, zero mismatches).

---

## Disagreements between the legs, and how they were adjudicated

1. **Contract item 3, `order_count` provenance.** Codex called it a contract failure. **Ruled for the
   plan.** Risk 2 states the defect, root cause, exact fix, pinning test and why it is not applied
   here, which is what the no-autonomous-fix rule requires. Codex marked correct behaviour as a gap.
2. **Contract item 1 and D1.** Codex called it a defect that Phase 0 proceeds before D1 lands. **Ruled
   for the plan**, which says exactly that at `:355-358`. Only the citation correction survives.
3. **The dwell threshold.** Covered in the refutations. What survives is smaller and true: the plan has
   not incorporated a completed, concluded measurement and schedules no detector step.
4. **F15's third ground.** Codex says "frames are timestamped `bbo.timestamp`, so a gap is invisible"
   is wrong because uneven timestamps do reveal a gap. **Agreed, with a correction to both:** the gap
   is detectable by interval inference but not addressable, and addressability is what a renderer needs
   to place a scar. "Invisible" is too strong. Not load-bearing.
5. **Materially different architecture.** Codex says none was omitted. **Conclusion agreed, reasoning
   rejected.** Codex's grounds are bandwidth-adjacent and one is wrong: relaying normalised MBP deltas
   is *cheaper* on the wire, 32.8 KB/s against the column stream's 82 KB/s. The real reason the column
   stream is the right decomposition is stated by neither: **a column frame is stateless, which is
   precisely what makes F10's drop-and-coalesce legal.** A delta relay is stateful, so a dropped frame
   is silent corruption rather than an honest gap, and the whole honesty argument collapses. That
   belongs in the plan as the recorded reason.

**One shape neither source considered:** a separate heatmap process subscribing to
`rithmic.mbp.NQU6.CME`, running the sampler and serving its own socket. It is materially different: it
moves the 20 Hz task and the new byte path off the process that emits trading signals, and makes the
feature turn-off-able without redeploying the signal path, while reusing the same `OrderBook` class so
it is not a second reconstructor in the sense F15 rejected. Not recommended for a POC (it costs a
service, a Caddy route and an auth path), but it deserves a recorded rejection rather than silence.

**An expired argument worth naming:** F8's best structural ground was that the frontend could be built
before F3 was ruled. F3 has since been ruled MBP-first, and F8 was not re-examined against that.

---

## Ruling on Step 0.7's `AttributeError`

**Acceptable, but not for the reason the plan gives.** "A legitimate red for a new API" would license
every import-error red in the plan, and Steps 1.1, 2.5, 2.7 and 3.1 are exactly that and are not
acceptable. Step 0.7 differs for two specific reasons: the module imports and constructs successfully,
so the failure is localised to the new call rather than to collection; and the test has five arms that
no constant implementation can satisfy, with Step 0.8 specifying a mutation that kills it. Rewrite the
justification to those two facts so it does not generalise into a licence.

---

## What the plan should be instead

Keep F15, D6, D15, D16, the WebGL2 direction and the phase structure. Replace Phase 0 with:

1. Delete Step 0.1; substitute §22's BENCH 0 measurement. Take Risk 1's STOP to the operator now,
   finished but unapplied, as a live three-product signal-path defect.
2. Rule F14's scope explicitly. Either the two C# sites come in with the image rebuild that implies, or
   S2 and Step 0.12 are rewritten to what the Python change can prove, and the orphaned bridge-side MBO
   stream gets a decision-log entry with an owner and a removal trigger.
3. Drive `mark_unseeded()` from the un-seeded condition, not from bridge process uptime.
4. Make SUSPECT latch until re-seed, cover all three Python drop counters, and schedule mechanism 3 at
   §40.5's 750 ms; it is the only mechanism that would have caught the only real loss event on record.
5. Specify the sampler's clock as an absolute target, not `sleep(0.05)`, before BENCH 3 measures
   anything.
6. Define `session_open_ms`, its source, its rollover, and the negative case.
7. Name the four existing tests Phase 0 breaks, extend the existing test files rather than shadowing
   their names, drop the duplicate, register the heat topic in `VALID_TOPICS`, give heat its own deque,
   fix the 2.6 mutation, and add the missing mutations S7 requires.
8. Add a per-slot generation to the CPU ring and test the wrap boundaries; force a re-derive inside
   BENCH 4.

---

## Open questions the council could not close

- Whether the naive-sleep drift rate holds at the projected ~2 percent on Linux, or is larger under
  load. Measurable in Step 1.6; the 18.4 percent figure is Windows and inflated by timer granularity.
- Whether `RITHMIC_INSTRUMENTS` could be emptied to disarm the connect-loop MBO subscribe without a C#
  change. The value was not read, since the redaction rule binds.
- Whether the 2,400-column texture is safe on the operator's actual GPU. Headless reports 8,192 and
  accepted the allocation; real hardware is untested.
- Whether the full-suite failure is pollution or ordering. It passes alone; not bisected.
