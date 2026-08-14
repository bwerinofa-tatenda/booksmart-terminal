# Council 2 on POC plan rev 2

**Provenance.** opus-reviewer, a two-model council (Opus 5 at max, then Codex), run 2026-08-13. Recovered verbatim from the session transcript on
2026-08-14 and written to disk unedited, matching how council 1's review is held in
`docs/heatmap-poc-plan-council-review.md`. It was not written out when it was produced;
that omission, and why it was not surfaced at the time, is recorded in `tasks/lessons.md`.

Nothing below is edited, summarised or reordered. Where it conflicts with a later
measurement, the later measurement wins and the conflict is noted in
`docs/heatmap-feasibility.md`, not here.

---

Verification complete. Consolidating both legs.

---

# Final council gate: `docs/heatmap-poc-plan.md` rev 2

## Verdict

**REJECT.** Both council legs ran (Opus blind first, then Codex `gpt-5.6-sol` at high effort), both returned REJECT independently, and the decisive defect is one neither leg found alone: D10's trigger 5 and D12's SUSPECT latch are each broken in *both* directions, so the plan's headline integrity mechanism marks a good book as bad, fails to mark a bad book as bad, and once marked can never be cleared.

## Cull

opus 22 raw + codex 13 raw = 35 → 5 self-refuted inside the opus leg before merge → 6 cross-leg merges → **24 distinct → 20 verified, 2 refuted at consolidation, 2 folded into other findings.** Five decisions verified genuinely sound and are named at the end.

---

## Blockers

**B1. [codex] `docs/heatmap-poc-plan.md:333-336` — D10's trigger 5 fires on the return to healthy, which normally arrives *after* the snapshot has already re-seeded the book, so the trigger destroys the valid book it exists to protect.**

Trigger 5 is `_last_status["state"]` moving out of the healthy set "**and back in**". Status is sampled at 1 Hz (`services/rithmic-bridge/src/Program.cs:143`) but *published* only every 5 s (`services/rithmic-bridge/src/Nats/NatsPublisher.cs:373`), and it travels on `rithmic.status` while book data travels on `rithmic.mbp.*`, so NATS gives no cross-subject ordering. Sequence: bridge reconnects at T; the fresh-connection `SNAPSHOT_IMAGE` arrives at T+0.79 s (§22.2/§44.1's measured NQ latency) and correctly sets `_seeded = True`; the healthy-return status edge is not observed until as late as T+5 s and then calls `mark_unseeded()` on a book that is correct. Because no second snapshot follows, the book decays to `UNCONFIRMED` at `seed_wait_ms` and stays there (see B2). Whenever seed latency is under the 5 s status cadence, and 0.79 s was the measured NQ value, this is the *common* ordering, not a rare race. **Fix:** drive the trigger off a monotonic connection generation carried on the data path, or off `reconnect_count`, and require the re-seed decision to compare generations rather than status edges. Add a test with the snapshot arriving between the unhealthy and healthy status messages.

**B2. [both] `plan:322-324, 326-336, 376-379` with `src/booksmart/main.py:5453, 5568-5599` — after the routine daily market break the book can never return to `SEEDED`; `UNCONFIRMED` is an absorbing state, and S5 certifies that outcome as success.**

Measured on the live stack: the market-hours supervisor logged "Market feeds disconnected: market_closed" at 20:15:09Z and again at 21:00:12Z, with bridge `reconnects: 0` across both. `disconnect_market_feeds` reaches `reset_market_runtime_state`, which calls `order_book.clear()` (`main.py:5453`), firing D10 trigger 3; the reopen calls `feed.subscribe(...)`, firing trigger 4. `_seeded` is set True *only* in the `_MBP_SNAPSHOT` branch (`src/booksmart/feeds/rithmic/order_book.py:193-206`), and §46.3 measured on two controlled pairs that an unsubscribe-then-subscribe on the *same* connection returns no image at all. I measured zero type-3 messages in steady state on all three products, consistent with §48's zero across 166,671 messages. So every trading day the book goes `SEEDED` → `UNSEEDED` → `UNCONFIRMED` and stays there for the session. S5 (`plan:126-128`) requires only that an unconfirmed book "renders in a third state that is neither blank nor clean" and never requires eventual `SEEDED`, so the permanent-degraded outcome passes the success criterion. That is a success criterion satisfiable by a system that does not work. **Fix:** either preserve the book and subscription across the routine break, or obtain a guaranteed re-seed on reopen, and add to S5 a bound requiring a routine reopen to reach `SEEDED`.

**B3. [opus] `plan:388` — D12's `SUSPECT` bit is "cleared **only** by a `SNAPSHOT_IMAGE`", an event that does not occur in steady state, so the first firing is permanent.**

Same measurement as B2: no type-3 arrives without a genuine connection-level reconnect. The flag therefore degenerates from a per-incident integrity marker into a one-way session-lifetime latch. The plan's argument for latching (a level that lost its increment stays wrong until re-seed) is sound in isolation, but it is combined with a design that has no re-seed lever, and the plan never reconciles the two. **Fix:** rule explicitly what clears `SUSPECT` in the absence of a snapshot (a bounded decay with the reason recorded, or a forced re-seed accepted with its cost), and pin it with a test that latches then clears.

**B4. [codex] `plan:384-390` with `src/booksmart/feeds/nats_feed.py:984-1022` — D12 keys `SUSPECT` on `_queue_overflow_drops_by_type`, which increments for an MBP message that was then *successfully enqueued*, so the flag fires precisely when the book is intact.**

`_enqueue_event` increments `_queue_overflow_drops_by_type[type(incoming)]` at `:985-988` on the `QueueFull` path, **before** deciding what to shed. A non-BBO event then evicts the oldest queued event at `:1008-1012` (counted separately, by the *evicted* event's type, into `_dropped_from_queue_by_type`) and re-enqueues successfully at `:1016-1017`. With `maxsize &gt; 0` that second `put_nowait` cannot fail. So an MBP arriving at a full queue *always* survives, while stamping `_queue_overflow_drops_by_type["mbp"] += 1`. D12 sets `SUSPECT` "on any increase in any of the three", so this is a guaranteed false positive, and by B3 it is permanent. The mirror error also holds: the event actually evicted is usually a trade, so `_dropped_from_queue_by_type["trade"]` rises under MBP pressure with the book fine. The only counters that genuinely evidence book corruption are `_dropped_from_queue_by_type["mbp"]` and `_deserialize_drops_by_type["mbp"]`. **Fix:** watch those two only, and drop `_queue_overflow_drops_by_type` from D12 entirely.

*Adjudication note:* my leg had this as a cross-type contamination risk in `_dropped_from_queue_by_type`; Codex located the stronger and cleaner mechanism one counter earlier. Both directions are real, Codex's is the guaranteed one.

**B5. [codex, sharpened by opus] `plan:344-346` — D10's stated limit on trigger 5 is wrong in both its cadence and its bound.**

The plan says "the status refresh is 1 Hz, so a sub-second reconnect can pass unobserved. The stale window in that case is under one column period." Two errors. First, 1 Hz is the bridge's *internal* metrics sampling (`Program.cs:143`); the cadence Python can observe is the 5 s publish (`NatsPublisher.cs:373`), so any reconnect completing inside ~5 s passes unobserved, not merely a sub-second one. Second, and worse, if the reconnect passes unobserved the stale window is not one column period, it is **unbounded**: a bridge-internal Rithmic reconnect does not disconnect Python's NATS feed, so triggers 3 and 4 do not fire, and triggers 1 and 2 depend on CLEAR/NO_BOOK messages measured at zero occurrences in 166,671. Nothing else marks the book, so it renders `SEEDED` on stale contents indefinitely. The plan's own claim that "triggers 1 to 3 cover what status misses" is false for this path. **Fix:** as B1, use a connection generation carried on the data path; and restate the limit against the 5 s publish cadence.

---

## Majors

**M1. [both] `plan:326-336` with `src/booksmart/feeds/nats_feed.py:512-561` and `src/booksmart/main.py:2195-2262` — a contract roll is not one of D10's five triggers, and during the roll the old and new contracts mutate one instrument-unkeyed book that reads `SEEDED` throughout.**

`roll_contract` subscribes the new instrument's four subjects first and, by its own docstring at `:520-521`, leaves the old NATS subscriptions live ("Old NATS-level subscriptions are left dormant, they drain on the next `disconnect()`"); `:560` only discards the old key from a tracking set. `_on_instrument_change` (`main.py:2195-2262`) resets heatmap, level-reaction, delta, bar feed, SVI, volume profile, absorption, flow absorption and large trades, and never touches `order_book`. `_levels` is keyed `(price, side)` with no instrument dimension (`order_book.py:38`). So old-contract MBP deltas at old prices apply to the same book as new-contract deltas, no trigger fires, and the heatmap paints the mixture as confirmed-good until the new contract's snapshot clears `_levels` (`order_book.py:200-205`) between 0.6 s and 23.6 s later. On NQ the two contracts sit within D7's ±128 point band often enough for the stale levels to render as real liquidity. This directly contradicts `plan:360`, which names roll as the case "the bounded wait exists for". **Fix:** make the roll an explicit `mark_unseeded()` trigger, and reject queued events for the retired symbol.

**M2. [both] `plan:417-423` with `src/booksmart/websocket/server.py:869-873` — D13's `HEAT_QUEUE_SIZE = 40` deque is drained oldest-first, which does the opposite of the F10 rationale the plan cites to justify it.**

`_drain_client_queue` uses `popleft()` at `:869/:871/:873`, and D13's heat deque joins that loop as a fourth priority tier. The plan's justification reads "a client that stalled for 12.8 s should resume at the current book, not replay 256 back-dated columns" and then "F10's drop-and-coalesce says the newest is what matters" (`plan:421-423`). A `deque(maxlen=40)` drained FIFO replays the oldest 40 first; going from 256 to 40 shortens the replay without changing its direction. The sustained case is worse than the stall case: a client draining 15 frames/s while 20 arrive holds the deque permanently full and renders a book permanently 2 s stale, never catching up. **Fix:** a one-slot overwrite mailbox for heat, or discard all but the newest pending heat frame at drain time, which is what F10 actually rules.

**M3. [opus] `plan:130-132` with `src/booksmart/websocket/server.py:825-851` — S6 compares two client-side numbers and structurally cannot detect the server-side column loss that M2 introduces.**

S6's proof includes "BENCH 4's dropped-column count agreeing with the rendered scar count". Both operands are BENCH 4 browser metrics (S4 lists dropped-column count among them at `plan:122`). A column evicted by `deque(maxlen=40)` inside `_enqueue_for_client` never reaches the client, is not counted anywhere (there is no eviction counter in `:825-851`), and so appears in neither operand. The two numbers agree while columns vanish. **Fix:** add a server-side heat-eviction counter, surface it in BENCH 3, and make S6 compare server-emitted column indices against client-rendered scars.

**M4. [both] `plan:301-305` and `plan:114-118` — D7 justifies a price *span* with a level *count*, and BENCH 3, the instrument tasked to check the assumption, measures only in-band occupancy and so can never falsify it.**

"On NQ at 0.25 that is +/-128 points, comfortably wider than the measured peak simultaneous depth of 20 to 78 occupied prices." Those are different units. Seventy-eight occupied prices constrains nothing about the distance of the outermost one from mid. The plan hedges with "Assumed until BENCH 3 reports the occupancy distribution", but BENCH 3's specified output is the "**in-band** occupancy distribution", which by construction excludes every level the band dropped. Since D7 drops out-of-band levels rather than clamping (`plan:304-305`), and nothing counts the drops, a band that is too narrow produces a heatmap missing exactly the distant resting size a liquidity heatmap exists to display, and no measurement in the plan can reveal it. **Fix:** have the sampler count and report out-of-band level count, total size and max distance from mid, and size the band from a measured distance-from-mid distribution.

*I could not take this measurement myself: reconstructing the live NQ book to read `level_count()` and price span was blocked because the market closed at 21:00:12Z.*

**M5. [opus] `plan:462-464` against `plan:291` — D17's ring stores no per-slot `scale_ref` although D6 puts one on the wire, so the whole two-minute visible history re-normalises every 200 columns.**

D6 carries `scale_ref` per column at header offset 26. D17's CPU ring enumerates a `Uint16Array` payload, an `Int32Array` of base ticks, a `Float64Array` of epochs, a `Uint8Array` of flags and (in the fix) a `Float64Array` of absolute indices. There is no `scale_ref` array. With raw sizes in an `RG16UI` texture, normalisation must then be a single current uniform, so when `scale_ref` is recomputed every 200 columns (`plan:309`, 10 s) every already-drawn column changes colour retroactively; a wall of liquidity 90 s old brightens or dims because the p99 moved now. The re-derive path (`plan:464-465`) rebuilds the texture from the CPU ring, so the value cannot be recovered later either. **Fix:** add a `Uint16Array(2400)` of per-slot `scale_ref` and normalise per column at sample time or in the shader per texel.

**M6. [opus] `plan:69-73` against feasibility §46.3 — operator decision 4 asks the operator to weigh a real cost against a benefit that was measured to be zero.**

The decision is framed as: "the only re-seed lever available (unsubscribe plus subscribe) costs the whole product's trade and BBO feed for the measured 0.6 s to 23.6 s seed latency. That price is not payable for a display surface." But §46.3 measured, on two controlled pairs, that unsubscribe-plus-subscribe on the same connection returns **no snapshot at all**. The lever costs the dark window and delivers nothing. The operator is being asked to decline a trade that does not exist, which means the real question, whether any re-seed lever exists at all, is never put. **Fix:** restate the decision as "no working re-seed lever is known; the options are accept marking-only, or find and measure a lever (forced bridge reconnect, roll-style resubscribe on a fresh connection)".

**M7. [both] `plan:105-112` with `services/rithmic-bridge/src/Nats/CommandListener.cs:92-121` and `Program.cs:136` — S2's bridge clause rests on a false mechanism and asserts against a metric that cannot express it.**

S2 expects `rithmic.status` to "still report `mbo_active: true` with `mbo_count` climbing, because `RithmicConnection.cs:101-102` subscribes DepthByOrder on every connect with no reference to `data_types`". That connect loop runs only after a login. In between, `CommandListener`'s **unsubscribe** case calls `UnsubscribeDepthByOrder` unconditionally (`:102-110`) while its **subscribe** case is gated on `cmd.DataTypes?.Contains("mbo")` (`:92-99`). After F14 removes `"mbo"` from the Python subscribe, the first market-hours break therefore tears the bridge-side MBO subscription down and the reopen does not restore it. The orphan §5.1 describes as permanent, needing "a C# change and a rithmic-bridge image rebuild" to close, actually self-closes daily, and is silently restored by the unconditional roll case (`:112-125`). Separately, `metrics.MboActive` is one global boolean over all instruments (`Program.cs:136`), so it cannot report NQ's state at all: ES or GC keep it true. I measured it reading `false` on the live stack with markets shut. **Fix:** rewrite S2's bridge clause and the §5.1 decision-log draft against the measured lifecycle, and make the assertion per-instrument or drop it.

**M8. [opus] `plan:500-503` and `plan:972-976` with `src/booksmart/feeds/nats_feed.py:1004-1006` — D21 degrades in exactly the condition it is deployed for, and Risk 6 states the asymmetry backwards.**

Under queue overflow, an incoming `BBOEvent` is shed and the queue is left alone (`:1004-1006`), while an MBP evicts the oldest event and is enqueued (`:1008-1017`). So under saturation the reconstructed book stays current while `get_bbo()` goes stale, which produces a spurious `DIVERGED` at the moment of maximum load. Risk 6 records the opposite shape, "a saturated queue can drop both and leave the divergence check agreeing while both are stale". The real behaviour is a one-sided false positive, and it co-fires with B4's false `SUSPECT` from the same overflow. **Fix:** correct Risk 6, and suppress or annotate `DIVERGED` while `_queue_overflow_drops` is rising.

---

## Minors

- **[codex] `plan:114-118`** — S3 is a list of statistics to report with no pass/fail bound on any of them, so it is satisfied by producing the report whatever the values. A sampler achieving 2 Hz with 90 percent index loss still yields every listed metric. *Narrowed from Codex's version: S4 does carry a real bound (60 fps sustained, no frame over 33 ms), so only S3 is unbounded.* Add bounds on achieved column rate, period deviation and missing-index count.
- **[opus] `plan:514-515` against `plan` Step 1.4** — D21 reads `book.get_depth(1)` at the 20 Hz column cadence. `get_depth` sorts both whole sides to take the top one (`order_book.py:283-290`), which is the exact O(n log n)-at-20-Hz shape Step 1.4 gives as the reason for adding `iter_band`. One-line fix with `min()`/`max()`.
- **[opus] `plan:334`** — D10's healthy set is `("STREAMING", "CONNECTED")`. The bridge never emits `"CONNECTED"`: the only values are `"CONNECTING"` (`BridgeMetrics.cs:91`) and the three at `Program.cs:130-132`. Harmless in effect, but it is evidence trigger 5's producer was never traced, which is the same omission behind B1 and B5.
- **[codex] `plan:307-310`** — D8's argument that band scoping stops "the 714x cross-instrument depth span" leaking into the palette defends against a hazard that cannot occur: each Python process serves exactly one instrument, as D12 itself asserts at `plan:392-393`. The 714x figure is also a ratio of level *counts*, not level *sizes*, so it does not bear on size normalisation either way. The conclusion may still be right; the justification is a non-sequitur.
- **[opus] `plan:273-274`** — D5's claim that omitting the count plane "discharges integrity contract item 3 structurally" overstates it. Item 3 requires `order_count` be reported unavailable on the MBP arm and carry provenance; D5 only removes it from the heat wire, and `order_book.py:276` still writes a fabricated `order_count=1` for every MBP level, which every other consumer still reads. Risk 2 leaves that unapplied.
- **[codex] `plan:186`** — "MBO is about 37 percent of NQ's message volume" uses a denominator of MBO plus MBP plus BBO only, excluding trades, so it is an upper bound on the queue share rather than the measured one. I did not independently verify the denominator. The F14 decision does not turn on it: the load-bearing facts, that MBO is decoded and enqueued and then discarded at `order_book.py:61-62`, and the replace-do-not-accumulate argument at `plan:191-192`, are both correct.
- **[opus] `plan:479`** — "On a forward jump of 2,400 or more, or any backward jump, refill `slotIdx` with `-1`" does not name which index the jump is measured on. `absIdx` never jumps backward; `column_idx` does, nightly at 00:00:00Z. An implementer wiring this to `column_idx` clears the ring every midnight, which is the outcome D4 explicitly rules out. One word fixes it.

---

## Disagreements between the legs, and how I adjudicated

1. **D12's false-positive mechanism.** I had it as cross-type contamination in `_dropped_from_queue_by_type`; Codex had it as the attempted-overflow counter one step earlier. **Codex is right and its version is stronger**: `_queue_overflow_drops_by_type["mbp"]` is incremented for an MBP that is then successfully enqueued, so it is a *guaranteed* false positive, where mine is merely a likely one. Both are real; B4 reports Codex's as primary.

2. **D4 versus D17 at midnight (Codex 9). REFUTED.** Codex claimed D17 and Step 3.2 treat the day-relative reset as a backward jump that clears the ring, contradicting D4's continuity claim. D17's mechanism is written entirely on `absIdx = Math.floor(epoch_ms / 50)` (`plan:475-477`), which increments by exactly 1 across midnight, so no backward jump occurs and D4's `1,728,000 % 2400 === 0` continuity argument holds. The plan also lists "an index reset" as one of the five Step 3.5 test arms (`plan:482-483`), which is the opposite of an unnoticed contradiction. Survives only as the one-word ambiguity in the last minor above.

3. **D21 detection without recovery (Codex 5). REFUTED as stated, reshaped as M6.** Codex read it as an undisclosed gap in integrity contract mechanism 3. The plan discloses it: `plan:511-513` deliberately keeps `DIVERGED` separate, and `plan:398` defers re-seed to operator decision 4. So it is a recorded open decision, not a hidden defect. What *is* defective is the framing of that decision, which M6 reports.

4. **S3 and S4 (Codex 10). Half refuted.** Codex asserted both can pass with a broken column stream. S4 carries an explicit numeric target at `plan:122-123`. Only S3 is unbounded; narrowed accordingly.

---

## The four handed-over leads

1. **D12's SUSPECT latch unclearable in principle. CONFIRMED, blocker.** Reported as B3, and compounded by B4: the latch fires spuriously and then cannot be cleared.
2. **`HEAT_QUEUE_SIZE = 40` against D22's resync branch. The suspected interaction is REFUTED; a different real defect is in the same place.** The two do not compound, they act on different axes (one bounds catch-up depth per client, the other bounds sampler drift). The real defects are M2 (the deque drains oldest-first, contradicting the F10 rule cited to justify it) and M3 (the eviction is uncounted, and S6 structurally cannot see it). So the answer to "any interaction producing silent column loss S6 would not reveal" is yes, but it comes from FIFO ordering and a missing counter, not from double suppression.
3. **`scale_ref` over 50,000 samples recomputed every 200 columns. Arithmetic commensurate; the defect is elsewhere.** At roughly 150 in-band levels sampled at 20 Hz the ring holds about 17 s, so the window is materially shorter than a reader would assume from "50,000" but not incoherent with a 10 s recompute. The real defect is M5, the absence of per-slot retention, which turns every recompute into a retroactive re-colouring of the visible history. Stability across the session open is unresolved and is in open questions.
4. **`iter_band(lo_price, hi_price)` taking prices while D7's band is in ticks. REFUTED for the POC.** NQ's tick is 0.25 = 2^-2, exactly representable in binary64, and `base_tick * 0.25` is exact for any integer index in range, so band-edge prices reconstruct bit-identically against the `(price, side)` float keys in `_levels` and there is no off-by-one or accumulation hazard. Note for later, not now: GC's 0.1 tick is *not* exactly representable, so reusing this band code for GC introduces exactly the defect NQ escapes. Also note `iter_band` does not exist yet; the plan adds it.

---

## Open questions

- Whether `scale_ref`'s p99 window is stable across the session open, when in-band level sizes change regime within seconds. BENCH 3 as specified reports a distribution over the whole 10 minutes, not its stationarity, so the plan's own instrument will not answer this.
- The live NQ book's actual price span versus D7's ±128 points (M4). Blocked: the market closed at 21:00:12Z, so the book could not be reconstructed to read `level_count()` and the outermost level distance.
- Whether a *fresh-contract* subscribe on an already-open connection reliably returns a `SNAPSHOT_IMAGE`. §46.3's controls suggest yes (that is how GCM7 and GCQ7 differed from the repeated GCG7), and M1's self-healing depends on it, but it has not been measured on a roll.
- Codex's denominator claim for D1's 37 percent. I did not open `scripts/probe_mbo_load.py` to verify it.

## Verified sound

Stated positively, because these were examined hard and are correct: **D14** in full (rev 1's persistence guard really was dead code; `_broadcast` never calls `_buffer_message`, `server.py:993-1007`); **D6's wire arithmetic** (`struct.calcsize('&lt;IBBHIQiHHi') == 32`, magic decodes as claimed, offset 32 is 4-aligned for the `Uint16Array` view); **D17's absolute per-slot generation concept**, which is the correct fix for the wrap defect rev 1 had; **D22's absolute-target sampler clock**, which does not busy-loop as I first suspected; **D4's UTC arithmetic**, including the non-negativity argument; and **D23's topic-and-subscriber gate**. I also confirmed the plan's four-broken-test accounting is exactly right (`tests/integration/test_nats_feed.py:876`, `tests/test_nats_feed_bridge_restart.py:185` and `:222`, `tests/test_prompt_builder_render_fields.py:510`, with no fifth), and that every `nats_feed.py` and `order_book.py` citation in the plan resolves correctly at HEAD, so the citation drift is confined to the `dynamics.py` case already known.

## What I verified

- **Live production stack**, via `docker compose --env-file .env.prod -p booksmart exec -T &lt;svc&gt; python -c "..."` on the compose network: zero `SNAPSHOT_IMAGE` (type 3) messages across all three products in steady state; the market-hours unsubscribe/re-subscribe at 20:15:09Z and 21:00:12Z with bridge `reconnects: 0`; `mbo_active` reading `false`; all three `NatsFeed` drop dictionaries empty with `deserialize_errors: 0`.
- **Source, traced line by line:** `order_book.py` in full; `nats_feed.py:505-561` and `:965-1024`; `main.py:2195-2262`, `:5440-5525`, `:5560-5610`; `websocket/server.py:853-889` and the enqueue path; `Program.cs:115-148`; `NatsPublisher.cs:358-389`; `BridgeMetrics.cs:90-91`; `CommandListener.cs:92-125`.
- **Refuted by measurement or trace, and culled from my own leg:** routine growth in `_deserialize_drops_by_type`; torn BEGIN..END batch reads by a concurrent sampler (`order_book.py:214-236` applies atomically at END); busy-loop starvation in D22's clock; an `iter_band` float off-by-one on NQ; and my initial claim that `scale_ref` has no per-column wire slot, which D6 offset 26 disproves and which reshaped into M5.
- **Not run:** the pytest suite and ruff. This is a planning document with no code changes to gate, and the baseline was independently confirmed today (5593 passed, 27 skipped) by the coordinator.
- **Could not check:** the live NQ book span (market closed), and roll-time snapshot behaviour (no roll available to observe).

---

*Run cost, from the transcript: 98,744 subagent tokens, 78 tool uses, 44 minutes wall clock.*
