# Heatmap POC build plan, rev 2

Rev 1 was produced by the plan phase on 2026-08-12 (Opus 5 at max) against `docs/heatmap-feasibility.md`
and `docs/heatmap-architecture-decisions.md`. It went to a two-model council and came back **REJECT**
with five blockers; the review is `docs/heatmap-poc-plan-council-review.md` and it stands unedited.

Rev 2 is this document, written 2026-08-13 against the council's eight-item "What the plan should be
instead" list. It also folds in three things that happened *after* the council reviewed, recorded in
`docs/heatmap-feasibility.md` §45 and §46:

- The MBO/MBP `_levels` collision (their blocker 2) is **fixed**, red-first, in `ca993d8`.
- Their prescribed fix for blocker 4 was measured to be wrong as written (§46.3).
- Their open question 4 is answered (§46.6).

**The after-the-council delta is §45 through §50, not §45 and §46.** Four more sections landed after
this rev was written, and a reviewer told the delta stops at §46 would not read them. None of the
four moves a decision in this plan, which is the claim to attack rather than to accept:

- **§47** is this rewrite and the six facts establishing it. Reconciled by construction.
- **§48** reproduces §34 independently at 166,671 messages against §34's 18,723, from a session that
  did not know §34 existed. It **corroborates and moves nothing**; §34 still owns the result. It
  matters here because it is the strongest evidence under the wire-format decisions, and it arrived
  after the review that examined them.
- **§49** and **§50** are F16, the five-state stack/pull build. A **different surface**: backend
  label semantics in `dynamics.py`, the prompt doctrine and the bias tracker, none of which this
  plan touches. Confirmed by search, not by assumption; this document mentions `marker_state`
  nowhere.

**Status: NOT approved and NOT started.** Rev 1 was REJECTed by the council. Rev 2 answers that
rejection and **has not itself been reviewed by anyone**, so nothing here is settled or locked.

---

## 0. What rev 2 changes

Every council item, with where it landed. Nothing on this list is deferred.

| # | Council item | Disposition in rev 2 |
|---|---|---|
| 1 | Delete Step 0.1, substitute §22's BENCH 0, take Risk 1's STOP to the operator | Step 0.1 deleted. §22's numbers are quoted in D1. Risk 1 is **closed, not escalated**: the defect it named was fixed in `ca993d8`. D1's rationale is rewritten because that fix removed its strongest argument. |
| 2 | Rule F14's scope | **Ruled: branch B.** No C# rebuild. S2 and Step 0.12 now assert what the Python change can prove, and separately *measure* the bridge-side residue. Decision-log entry drafted in §5.1 with owner and removal trigger. |
| 3 | Drive `mark_unseeded()` from the condition, not process uptime | D10 and D11 rewritten. Five triggers, none of them uptime-only, plus the bounded-wait fallback §46.3 forces. |
| 4 | SUSPECT latches, all three counters, mechanism 3 at 750 ms | D12 rewritten. New D21 schedules mechanism 3 as a separate flag bit. |
| 5 | Absolute-target clock | D22, and Step 2.4 specifies it with a test. |
| 6 | Define `session_open_ms` | D4 rewritten. Source, range, rollover and negative case all pinned; the negative case is made structurally impossible. |
| 7 | Name the four broken tests, extend not shadow, drop the duplicate, `VALID_TOPICS`, own deque, fix the 2.6 mutation, add mutations | §4 Phase 0 names all four with dispositions. D13 rewritten (own deque). D23 registers the topic. Every behaviour-changing step now carries a mutation clause. |
| 8 | Per-slot generation, wrap tests, force a re-derive in BENCH 4 | D17 rewritten. Step 3.5 gets the five wrap arms; Step 3.6 gets a forced-re-derive arm. |

The Majors and Minors are folded into the decisions and steps rather than tracked separately. The two
rulings the council asked to be *recorded* rather than fixed are in §6.

---

## 1. Blocking ambiguities and operator decisions (read first)

None of these block Phases 0 through 3 as written. Each is flagged because the plan deliberately avoids
assuming an answer.

1. **F12 (which surface hosts the heatmap).** Phase 3 builds the engine behind a dev-only route that is
   *not* registered in `frontend/src/app/sections.ts` or `frontend/src/services/ws/topics.ts`, so no
   section commitment is made. Mounting it is a separate follow-up of roughly 30 lines.
2. **The single-canvas rule, as it applies to B1.**
   `frontend/src/features/chart/engine/ChartEngine.ts:15-17` forbids a second canvas synced to the
   chart's. A standalone `HeatmapEngine` on its own route is plainly not that pattern. A heatmap panel
   inside the chart section sharing the chart's price axis plainly *is* that pattern. Phase 3 only needs
   the first reading. F12 needs the second one ruled.
3. **Trade bubbles.** Out of scope for this POC. The column frame has no trade plane and adding one later
   is a version bump, not a redesign.
4. **Integrity contract item 2, mechanism 2 is delivered at half strength on purpose** (D12). The plan
   marks a suspect book; it does not force a re-seed, because the only re-seed lever available
   (unsubscribe plus subscribe) costs the whole product's trade and BBO feed for the measured 0.6 s to
   23.6 s seed latency. That price is not payable for a display surface. Operator decides whether to
   accept marking-only for the POC.
5. **D2's consequence after F14 (D5).** `AggregatedLevel.order_count` is a constant 1 for every level on
   the live path, and `src/booksmart/indicators/liquidity/heatmap.py:593-597` feeds it to iceberg
   detection and resilience scoring. This is pre-existing: MBP already writes `order_count=1` at
   `order_book.py:276` and, since `ca993d8`, is now the *only* writer of the live level view. F14
   completes it rather than causing it. Written up in Risk 2 with root cause and the exact change.
6. **The bridge keeps publishing MBO after Phase 0, and that is the ruling, not an oversight.** Branch B
   of council item 2. §5.1 holds the decision-log entry the design principles require, with an owner and
   a removal trigger. Operator decides whether to accept the orphan or fund the C# change.

---

## 2. Goal and success criteria

Build a working GPU liquidity heatmap for NQ: a live, contiguous, MBP-derived column stream sampled
server side, carried as a custom binary frame, rendered on a WebGL2 ring texture in a dedicated canvas.
Live only. No history, no LOD pyramid, no overlays.

Done and verified means all of:

- **S1.** `PYTHONPATH=src python -m pytest tests -q` green and `python -m ruff check src scripts tests`
  clean at every phase boundary, against the recorded baseline. The baseline is **5459 passed, 27
  skipped, exit 0, ruff clean at `ca993d8`**, which is the state this plan starts from. `PYTHONPATH=src`
  is mandatory: without it the editable install resolves `booksmart` to the sibling repo.

  A single unreproducible failure is a **torn read of the shared working tree** until proven otherwise,
  not a flake and not order-dependence. Two sessions write this tree with no branches, and `sys.modules`
  pins a module imported at collection position 1284 through position 4893 of 5507, so the exposure is
  3,609 collected tests wide. Record the wall-clock start of every long run, then
  `git log -S'<symbol>'` on both the source and the test file. This is `tasks/lessons.md`, 2026-08-12,
  and it is what answered the council's open question 4.

- **S2.** Phase 0's removal is proved on the side it can be proved on, and *measured* on the side it
  cannot. Two clauses, both required:
  - **Python, asserted.** The NQ process publishes `rithmic.command` with
    `data_types == ["trade","bbo","mbp"]` and holds no NATS subscription matching `rithmic.mbo.*`.
  - **Bridge, measured and expected to be unchanged.** `rithmic.status` still reports
    `mbo_active: true` with `mbo_count` climbing, because `RithmicConnection.cs:101-102` subscribes
    DepthByOrder on every connect with no reference to `data_types`. Record the rate. This is the orphan
    §5.1 owns; S2 fails if the *Python* clause fails, not if this one reports what it is expected to.

- **S3.** BENCH 3 (an output of Phase 1): a measured 10-minute NQ column-stream report giving bytes per
  column, columns per second, **achieved sampler period distribution**, dropped column indices, in-band
  occupancy distribution and the p99 level size. This replaces the study's estimated 80 KB/s with a
  measured number, and its period distribution answers the council's open question 1 (whether the
  drift rate holds at ~2 percent on Linux).

- **S4.** BENCH 4 (an output of Phase 3): a browser measurement over 10 minutes of live NQ giving
  sustained frame rate, worst-frame time, GPU memory, dropped-column count and main-thread time per
  column, **plus a scripted arm that forces a full texture re-derive**. Target from the study: 60 fps
  sustained with no frame over 33 ms. The forced arm exists because the live arm structurally cannot
  reach the design's worst frame.

- **S5.** A book with no confirmed seed renders nothing and says so, visibly, and a book that stays
  unconfirmed past the bounded wait renders in a third state that is neither blank nor clean. Contract
  item 1b, proven by tests and by watching a Rithmic reconnect.

- **S6.** A gap in the column address space renders as a visible scar, not as smooth liquidity, and it
  keeps doing so after the ring has wrapped. Proven by a test that drops columns, by the five wrap-arm
  tests, and by BENCH 4's dropped-column count agreeing with the rendered scar count.

- **S7.** Every behaviour change in the plan has a test that was seen to fail **on its assertion**, for
  the stated reason, and a mutation that kills it. **A test that fails on a missing module has not been
  seen to fail for its stated reason.** Where a step introduces a new module, the procedure is: write the
  test, create the module with a stub that constructs and returns a wrong value, see the assertion fail,
  implement, mutate. This applies to Steps 1.1, 2.5, 2.7 and 3.1, which rev 1 took as import-error reds.

---

## 3. Decisions

### 3.1 The two forks

**D1. F14 is ruled: remove the Python MBO subscription at source.** Ruling unchanged from rev 1; the
rationale is rewritten, because `ca993d8` discharged its strongest argument.

The dependency audit, re-run against the tree at `ca993d8`:

| Consumer of Python MBO | Where | Disposition |
|---|---|---|
| `OrderBook.process_mbo_event` | `order_book.py:51-104` | **Keep the method.** Synthetic and replay feeds emit only `OrderBookEvent`. Deleting it is a STOP condition. Since `ca993d8` it already early-returns at `:61-62` on any feed that has an MBP source, so on the live path it is a no-op today. |
| `heatmap.on_mbo_event` to the three `mbo_*_count` accumulators | `dynamics.py:79-81, 181-185, 234-240, 332-338, 354-356, 575-578` | **Retire the emitted field** `mbo_event_counts_last_interval`. The accumulators stay (synthetic still drives them); the field stops being surfaced. |
| `LiquidityMarkerEvent.sample_count` | `dynamics.py:342`, `sample_count=mbo_add + mbo_del + mbo_mod` | **Repoint, do not orphan.** After F14 this is a permanent 0 on the live path, persisted by `models.py:302` and served to the frontend, which is integrity contract item 3's complaint with a different field name. Replace with `acc.stacking_count + acc.pulling_count`, the count of level observations that actually produced the marker, which is what the other emission sites (`heatmap.py:265,299`) already mean by the name. Metadata only: nothing computes on it. |
| The prompt line | `prompt_builder.py:1612-1618` | **Delete.** The one LLM-visible cost, exactly as §31.6 predicted. |
| `level_reaction.mbo_delete_at_level` / `mbo_add_at_level` | `level_reaction.py:132-133, 858-868` | Written, **never read anywhere in the repo**. Pre-existing dead accumulators. Leave them (mention, do not delete). |
| The `liquidity.window_flush` log fields | `dynamics.py:358-360` | **Leave.** They report the accumulators, which still work under synthetic and replay. A zero in a log line is a diagnostic, not a claim on a wire. |
| DB columns, `LIQUIDITY_MARKER` wire fields, `ws_contract.json`, TS types | `alembic/versions/0013_data_repository.py:44-46`; `frontend/contract/ws_contract.json` | **Leave the columns. Update the contract and TS types** to stop requiring the three fields. No migration. |
| `MBOHandler` | already dead; `nats_feed.py` decodes MBO inline | Pre-existing dead code. Leave. |
| The recorder | trade/bbo/mbp/options only | Not a consumer. |

The removal is four literals, **verified at their current positions**: `"mbo"` out of the subject loop at
`src/booksmart/feeds/nats_feed.py:346` and `:541`, and out of the `data_types` list at `:363` (subscribe)
and `:801` (`_handle_bridge_restart`). Rev 1 cited `:324/:341/:519/:779`, which was about 22 lines stale.
The comment at `:342-345`, which explains why MBO is kept, goes with them.

**MBO is delivering today. This is measured, and rev 1 had it backwards.** Rev 1 opened Phase 0 with a
step to find out, citing §17's `rp_code 0` and zero template-160 messages. §17 labels that a `[HYPOTHESIS]`
and says it is not confirmed, and §22 measured the opposite one day before rev 1 was written:

```
BENCH 0, 601 s across the 13:35Z open
mbo:NQU6   202,075 msgs   340.8/s   30.2 KB/s
mbp:NQU6   237,551 msgs   400.6/s   32.8 KB/s
mbo:ESU6    77,117 msgs   130.3/s   11.5 KB/s
mbo:GCZ6    17,562 msgs    31.5/s    2.7 KB/s
```

Live confirmation on production NQ over 60.01 s: `mbo_add_count: 7101, mbo_delete_count: 7145,
mbo_modify_count: 2347`. Step 0.1 is deleted; there is nothing left to find out.

Rationale for F14, in order of weight, **after `ca993d8`**:

- **Queue competition with the stream the heatmap depends on.** `NatsFeed` puts every tick type on one
  bounded `asyncio.Queue(maxsize=50_000)` (`nats_feed.py:190`). MBO is about 37 percent of NQ's message
  volume. Every one of those ~340 messages per second is received, MessagePack-decoded and enqueued,
  then discarded by the early return at `order_book.py:61-62`. Under saturation it evicts MBP, which is
  the heatmap's only input. This is not hypothetical: §38.7 measured 83
  `coverage.ingest_loss_events_overflow` events on GC. This is now F14's leading argument.
- **Replace, do not accumulate.** After F3 ruled MBP-first, an unconditional MBO subscription is a
  superseded path kept alongside its replacement. The design principles bind.
- **The cost is one prompt line, one wire field, and one repointed metadata field.** Every v1 marker
  remains reachable without MBO (§32.6), because marker emission is driven by `_compare_levels` over
  book levels.

**What F14 no longer buys, stated plainly so the argument is not quoted with the wrong support.** Rev 1
led with "MBO and MBP write the same `self._levels` with incompatible semantics, and F14 removes it
structurally". That defect was real (§45), the council reproduced it, and it is **fixed** in `ca993d8` by
precedence: `OrderBook._has_mbp_source` (`order_book.py:49`) latches on the first MBP message of any kind
and is deliberately not reset by `clear()`, so MBO stops writing the level view the moment an MBP source
is proven. Four tests pin it in `tests/feeds/rithmic/test_live_book_single_writer.py`. F14 is therefore a
**bandwidth and clarity** change, not a correctness one, and Phase 0 no longer carries a corruption
argument it cannot support.

**D2. F15 is ruled: neither register option. A new clock-driven `ColumnSampler` module in Python, reading
the same `OrderBook` instance `main.py` already maintains.** Unchanged from rev 1, with one correction and
one addition.

Option A, the existing 60-minute `DepthFrame` ring at `indicators/liquidity/heatmap.py`, is rejected on
source evidence:

- `on_book_update` (`:163-217`) is **event-driven, not clocked**. A quiet book produces no columns and
  the stream is not contiguous.
- It consumes its 100 ms window at `:169` **before** two early returns (`:173-174`, `:190-191`), so a
  returned frame burns the window and the effective cadence is not 100 ms.
- Frames are timestamped `bbo.timestamp`, so a gap is **detectable by inferring the interval but not
  addressable**: the column index carries no wall-clock meaning, and a renderer needs an address to place
  a scar. Rev 1 said "invisible", which is too strong; corrected per council disagreement 4.
- `_apply_distance_clip` (`:311-330`) clips to `mid ± distance_clip_dollars`, which is $1250 for NQ. That
  is a signal band, not a display band, and not the band §36.6 wants normalisation computed over.
- It stores `dict[float, int]`, which cannot become a `Uint16Array` view without a per-column gather.

Option B, sampling at the bridge, is mis-costed by the register's own table. **The C# bridge has no book
class at all**: no `BookState` or equivalent anywhere under `services/rithmic-bridge/src/`, and
`MessageRouter.HandleMbp` at `:253-298` copies levels straight to NATS. "Sample at the bridge" therefore
means building a second book in C#, which would produce two books over one wire.

**The recorded reason the column stream is the right decomposition**, which neither rev 1 nor either
council leg stated: **a column frame is stateless.** That is precisely what makes F10's drop-and-coalesce
legal. A normalised-delta relay would be cheaper on the wire (32.8 KB/s against 82 KB/s) and is still the
wrong shape, because a delta relay is stateful, so a dropped frame is silent corruption rather than an
honest gap, and the entire integrity argument collapses with it. Bandwidth is not why.

### 3.2 Design decisions that follow

**D3. Sampler placement and cadence.** New package `src/booksmart/heatmap/` with `column.py` (pure
encoder, no I/O), `sampler.py` (`ColumnSampler`) and `divergence.py` (D21). Constructed in
`src/booksmart/main.py` next to `order_book = OrderBook()` at `:1862`, because it needs
`product_spec.tick_size` (available at `:1992`); passed to `WebSocketServer(...)` alongside the existing
`order_book`. Cadence **50 ms (20 Hz)**, which is §6's L0 and matches every downstream number in the
study.

**D4. Contiguity is by address, and the address is fully specified.** Rewritten for council item 6.

```
day_start_ms = now_ms - (now_ms % 86_400_000)      # UTC midnight of the sample's own day
column_idx   = (now_ms - day_start_ms) // 50       # range 0 .. 1_727_999
```

- **Source: derived per sample from `now_ms`.** No state, no latched anchor, no timezone database, no
  DST branch. `session_open_ms` as a name is retired; the field is `day_start_ms` and it is a function of
  the sample, not a constructor argument.
- **The negative case is structurally impossible.** `now_ms % 86_400_000 <= now_ms` for any non-negative
  `now_ms`, so `column_idx >= 0` always and the `struct.error` on `<I` the council raised cannot occur.
  Pinned by a test at `day_start`, `day_start + 1` and `day_start + 86_399_999`.
- **Range fits u32 with three orders of magnitude to spare**: 86,400,000 / 50 = 1,728,000 per day.
- **Rollover is unambiguous and costs nothing.** At 00:00:00Z `column_idx` returns to 0. The frame already
  carries `epoch_ms` (u64, offset 12), so the day is on the wire. The client derives an **absolute**
  address `absIdx = Math.floor(epoch_ms / 50)`, about 3.57e10, exact in a JS `Number` (safe to 2^53), and
  uses it as the per-slot generation of D17. The ring slot is `column_idx % 2400`, and since
  `1,728,000 % 2400 === 0` the day boundary lands on slot 0, so the ring is continuous across midnight
  and **no history is discarded there**.
- **Cheap client-side integrity check:** `absIdx % 1_728_000 === column_idx`. A mismatch means an
  inconsistent header; drop the frame.
- **Why not the CME session open.** It would need a timezone database and a DST branch for a field whose
  only job is to be a dense monotonic address. Recorded rejection, not an oversight.

A late event loop emits one column at the current index and the skipped indices are simply never sent.
The renderer sees the hole and scars it. Duplicating the last state across a 2-second stall would invent
2 seconds of book. This also gives live and history one shared monotonic index (§6) for free.

**D5. The frame carries sizes only. No count plane.** This discharges integrity contract item 3
structurally: nothing downstream can read a fabricated `order_count`, because it is not on the wire.

**D6. Wire format: 32-byte header plus a dense interleaved `(bid_u16, ask_u16)` plane, little-endian.**
Verified correct by the council (`struct.calcsize('<IBBHIQiHHi') == 32`; magic `BKH1` decodes as
`0x31484B42`). One bit added.

```
off  size  type   field        notes
  0    4   u32    magic        wire bytes "BKH1"; as <I that is 0x31484B42
  4    1   u8     version      = 1
  5    1   u8     flags        bit0 RESYNC, bit1 UNSEEDED, bit2 SATURATED,
                               bit3 SUSPECT, bit4 DIVERGED, bit5 UNCONFIRMED
  6    2   u16    symbol_id
  8    4   u32    column_idx   day-relative, per D4
 12    8   u64    epoch_ms     sampler wall clock at column close
 20    4   i32    base_tick    absolute tick index of row 0
 24    2   u16    row_count    1024, or 0 for a header-only frame
 26    2   u16    scale_ref    p99 of non-zero in-band level size
 28    4   i32    mid_tick     mid price in ticks, for the price line
 32   ...         payload      row_count x (bid u16, ask u16)
```

Dense, not sparse, because a dense plane uploads with one `texSubImage2D` and no scatter, which is the
point of the whole GPU design. Header length 32 is a multiple of 4, so `new Uint16Array(buf, 32,
row_count * 2)` is aligned with no copy. Absolute tick index rather than a per-column offset means the
client stores in price units and the texture stays a derived cache.

**D7. Band: `row_count = 1024`, `base_tick = round(mid / tick_size) - 512`, recomputed per column, no
quantisation.** 4096 bytes per column, 82 KB/s at 20 Hz. On NQ at 0.25 that is +/-128 points, comfortably
wider than the measured peak simultaneous depth of 20 to 78 occupied prices. **Assumed until BENCH 3
reports the occupancy distribution.** A level outside the band is **dropped, never clamped to the edge
row**, because clamping piles distant liquidity onto one row and paints a wall that does not exist.

**D8. Normalisation is band-scoped by construction (§36.6).** The sampler only ever sees the band, so
`scale_ref` computed over emitted levels cannot leak the 714x cross-instrument depth span into the
palette. `scale_ref` = p99 of the last 50,000 non-zero in-band level sizes, recomputed every 200 columns
(10 s), clamped to `[1, 65535]`. Window and percentile are **assumed**; BENCH 3 reports the distribution.

**D9. Saturation is flagged, not silent.** A level above 65,535 clamps and sets bit2. A silent clamp is
the same failure mode as an edge clamp.

**D10. Seeding state lives on `OrderBook`, and it is derived from the condition.** Rewritten for council
item 4 and corrected by §46.3.

Three states, not two:

| State | Meaning | Render |
|---|---|---|
| `SEEDED` | A `SNAPSHOT_IMAGE` has been consumed and nothing has reset the book since. | Normally. |
| `UNSEEDED` | A reset happened and no image has arrived since, within the bounded wait. | Nothing, with an explicit on-canvas state. `UNSEEDED` bit1 set, `row_count = 0`. |
| `UNCONFIRMED` | Still no image after `seed_wait_ms`, but MBP deltas are arriving. | The book, with an explicit "unconfirmed" treatment. Bit5 set, `row_count` normal. |

**Five triggers move the book out of `SEEDED`, and none of them is process uptime:**

1. `_MBP_CLEAR` (update_type 1) on the MBP stream. Handled inside `OrderBook`.
2. `_MBP_NO_BOOK` (update_type 2). Handled inside `OrderBook`. §46.4 confirmed this is Rithmic's
   explicit "no book exists" control message and that it already reaches the book.
3. `OrderBook.clear()`, the reconnect path.
4. `NatsFeed.subscribe()` issuing a subscribe command (`nats_feed.py:324`). Explicit call.
5. **The bridge's Rithmic connection leaving the healthy set.** `_last_status["state"]` moving out of
   `("STREAMING", "CONNECTED")` and back in, read where `nats_feed.py:883` already sets `_last_status`
   and tested at `:427-430`. The bridge publishes `state` from `Program.cs:128-132` as `STREAMING`
   (authenticated), `CONNECTING` (socket open, pre-auth) or `DISCONNECTED`, refreshed every 1000 ms.

Trigger 5 is the one the council found missing, and it is the common case: an in-process Rithmic
reconnect leaves `uptime_seconds` climbing, so rev 1's uptime detector never fired. One bridge process
started 18:42:16 logged `rithmic.reconnecting reason=connection_lost` at 18:42:19, 18:42:20 and 18:42:23,
then `rithmic.connected` at 18:42:30. Through that whole window rev 1's book would have reported
`is_seeded() == True` and the renderer would have drawn the pre-disconnect book as live.

**Its limit, stated rather than implied:** the status refresh is 1 Hz, so a sub-second reconnect can pass
unobserved. The stale window in that case is under one column period, and triggers 1 to 3 cover what
status misses. The 1 Hz floor is a property of the bridge, not a choice made here.

**Why a bounded wait is required, and why the council's fix alone would be worse than the bug.** The
council prescribed latching unseeded until a `SNAPSHOT_IMAGE` arrives. §46.3 measured, on two controlled
pairs, that **a second subscribe to a contract already subscribed earlier returns no snapshot at all**:
21:05Z GCG7 returned 0 messages against 21:06Z GCM7 returning 1 `SNAPSHOT_IMAGE`, and 21:40Z GCG7
returned 0 against 21:41Z GCQ7 returning 1 `NO_BOOK`. Bridge logs prove the request reached Rithmic
(`rithmic.subscribe_market_data` with `update_bits=7`) and that Rithmic withheld the image. Under a
pure latch, such a book renders nothing for the rest of the session: silent, total, and
indistinguishable from a dead feed.

This reconciles with §22.2, which measured `SNAPSHOT_IMAGE` arriving on every reconnect (6 images over 2
reconnects across 3 products). A connection-level reconnect re-subscribes on a **fresh** connection, so
Rithmic's per-connection dedupe does not suppress the image. The withheld-image case is the
**command-driven** re-subscribe (roll, manual), not the reconnect. The bounded wait exists for that path.

`seed_wait_ms = 30_000`, sized from §44.1's measured 0.6 s to 23.6 s seed latency, clearing the measured
worst case by 27 percent. *Not measured and it matters:* that range is a handful of observations, so 30 s
is a defensible starting value, not a calibrated one. The sampler counts its own escalations to
`UNCONFIRMED` so the rate is observable in production rather than inferred.

Implementation on `OrderBook`: `_seeded: bool`, `_unseeded_since: float | None`, `is_seeded()`,
`seed_state(now_mono)` returning one of the three states, and `mark_unseeded()`. `_seeded` is set True
only in the `_MBP_SNAPSHOT` branch at `order_book.py:193-206`, and False in `clear()` (`:154-165`) and the
`_MBP_CLEAR` / `_MBP_NO_BOOK` branch (`:185-191`). Rev 1 cited `:172-185`, `:138` and `:164`, which
`ca993d8` shifted.

Consequence to state plainly: under `FEED_MODE=synthetic` there is no MBP and no snapshot, so the heatmap
renders nothing by design. Frontend tests use checked-in binary fixtures, not the live pipeline.

**D11. On any of the five triggers, `mark_unseeded()` only. Do not `clear()`.** Clearing the shared book
would blank it for the analytics pipeline for up to the measured 23.6 s and emit spurious level-removal
events on the live signal path. `mark_unseeded()` affects the render layer only. Clearing the shared book
on a reconnect is a separate operator decision, because it changes signal behaviour.

**D12. Item 2 mechanism 2 is delivered as marking, not re-seeding, and the marking latches.** Rewritten
for council item 4.

- **All three Python drop counters**, not two: `_queue_overflow_drops_by_type` (`nats_feed.py:192`),
  `_dropped_from_queue_by_type` (`:193`) and `_deserialize_drops_by_type` (`:194`, incremented at `:956`
  and `:974`). A MessagePack failure corrupts the book exactly as much as a queue overflow. Rev 1 read
  only the first two.
- **SUSPECT latches.** Set on any increase in any of the three; cleared **only** by a `SNAPSHOT_IMAGE`.
  The contract says a level that lost its increment stays wrong until re-seed, so marking one column and
  rendering the next 2,399 as clean would be the same dishonesty this design refuses to commit about
  gaps.
- **Attribution is by construction.** `main.py:5458` subscribes exactly one instrument per process
  (`await feed.subscribe([active_instrument])`), so a `"mbp"` drop in the NQ process is NQ's. This is
  also why integrity contract **item 4's Python half is already satisfied**: the four dicts do not need a
  symbol dimension when the process already carries one. Item 4's remaining half is the C# side
  (`IncrementNatsDroppedTicks()` and the uncounted `NatsPublisher.cs:293-300` serialize failure), which
  branch B puts out of scope and §5.1 records.
- It does **not** force a re-seed, for the reason in operator decision 4.

**D13. Transport reuses the existing queue machinery, but heat gets its own deque.** Rewritten for
council item 7; rev 1's backpressure claim was false.

`_QueuedOutboundMessage.message` (`server.py:195-201`) widens from `str` to `str | bytes`;
`_make_outbound_message` (`:806-813`) and `_broadcast` (`:993`) widen with it; and `_send_to_client`
(`:629`) gains a three-line early branch that sends bytes untouched, before `_encode_binary` (`:620`)
calls `json.loads` on them.

**What rev 1 got wrong:** `self._client_hot[websocket] = deque(maxlen=self._outbound_queue_size)`
(`:570`) is **one** deque shared by every hot type, and `_HOT_EVENT_TYPES` (`:227`) is
`{"TRADE", "PRICE_TICK", "DEPTH_SNAPSHOT"}`. Adding heat at 20 Hz to that deque does not "keep the 256
newest columns"; it keeps the 256 newest hot messages of any type, and heat dominates `DEPTH_SNAPSHOT` at
4/s in any stall. The unnamed consequence runs the other way: a slow client would lose TRADE and
PRICE_TICK frames it previously received. That is a trade-tape regression introduced by a display
feature, and it is not acceptable.

**The fix:** a third per-client deque, `self._client_heat`, created and torn down alongside
`_client_hot` (`:348`, `:510`, `:570`, `:608`), with `HEAT_QUEUE_SIZE = 40`. `_enqueue_for_client`
(`:825-851`) routes on the event type; `_drain_client_queue` (`:853`) drains `control`, then `replay`,
then `hot`, then `heat`, so heat is the lowest priority and a stall can never starve the trade tape.

40 columns is 2 seconds of catch-up. It is deliberately not 256: a client that stalled for 12.8 s should
resume at the current book, not replay 256 back-dated columns it will immediately overdraw. F10's
drop-and-coalesce says the newest is what matters. Starting value; BENCH 4 can move it.

**D14. Heat frames are never buffered or persisted, and the guard is a registry assertion.** Corrected
per council minor.

Rev 1 added the heat type to `_PERSIST_EXCLUDED_TYPES` (`:277`) and proposed
`test_heat_frames_are_never_persisted`. Both are dead: `_broadcast` never calls `_buffer_message`;
`_buffer_message` (`:640-652`) early-returns for a type in neither `_LATEST_ONLY_TYPES` nor
`_history_buffers`; so the `_PERSIST_EXCLUDED_TYPES` line could never execute and the test could never
fail. Rev 1's rationale was also wrong: `DEPTH_SNAPSHOT` is in `_PERSIST_EXCLUDED_TYPES` **because** it is
in `_LATEST_ONLY_TYPES` (`:230`), which is what makes `_buffer_message` reach the persist call at all.

**Replacement:** add nothing to `_PERSIST_EXCLUDED_TYPES`, and guard with a registry assertion that can
actually fail: `HEAT_COLUMN` is in neither `_LATEST_ONLY_TYPES` nor `_history_buffers` nor
`_HISTORY_TYPES` nor `TOPIC_FILTER_BYPASS`. It fails the moment somebody adds it.

**D15. Client discriminates on the 4-byte magic in `decodeFrame`.** Verified by the council:
`msgpack.packb` of a dict never emits `0x42` as byte 0 (it emits `0x8n`, `0xde` or `0xdf`), checked at
n = 0, 1, 15, 16, 100, 70000. `frontend/src/services/ws/codec.ts` gains a magic check before
`msgpackDecode`. **`frontend/src/services/auth/login.ts:80` is a second caller of `decodeFrame`** and must
be checked when the signature changes; `tsc --noEmit` catches it, so it costs a surprise rather than a
defect. The worker posts heat frames on a new `WorkerMessage` variant with the `ArrayBuffer` in the
transfer list, so it moves zero-copy.

**D16. Client-side texture mapping is one memcpy, not a gather.** Verified by the council against 4,225
brute-forced configurations including 2,120 disjoint and 380 exact-touch, zero mismatches.

```
srcStart = max(0, viewportBase - frameBase)
dstStart = max(0, frameBase - viewportBase)
count    = min(rowCount - srcStart, texRows - dstStart)
if (count > 0) scratch.set(payload.subarray(srcStart*2, (srcStart+count)*2), dstStart*2)
```

Zero the reusable scratch first, then one `texSubImage2D` of the scratch into the ring column.

**D17. Texture and ring sizing, with a per-slot generation.** Rewritten for council item 8.

`texRows = 2048` (double `row_count`, so price can drift without an immediate re-derive); ring = 2400
columns = 2 minutes at 20 Hz. GPU: 2048 x 2400 x 4 = 19.7 MB `RG16UI`. CPU ring: one flat
`Uint16Array(2400 * 1024 * 2)` at 9.8 MB, plus parallel `Int32Array` of base ticks, `Float64Array` of
epochs and `Uint8Array` of flags. Re-derive the whole texture from the CPU ring when the newest column's
`base_tick` leaves the middle 1024 rows.

**What rev 1 got wrong:** it used `0xFF` in the flags array as an initial fill meaning "never received",
and nothing re-armed a slot on wrap. After 2,400 columns a skipped index leaves the previous cycle's
payload in place, and the renderer draws two-minute-old liquidity where the scar belongs. A jump of
exactly 2,400 lands on the same modulo slot. Step 3.5's mutation ran on a fresh engine where the initial
fill was intact, so it passed for a reason that does not generalise.

**The fix:** a `Float64Array(2400)` of absolute indices, `slotIdx`, initialised to `-1`.

- On write: `slotIdx[column_idx % 2400] = absIdx`, where `absIdx = Math.floor(epoch_ms / 50)` per D4.
  `Float64Array` and not `Int32Array` because `absIdx` is about 3.57e10; a JS number holds it exactly.
- On read: a slot contributes only if `slotIdx[slot] === expectedAbsIdx` for the column being drawn.
  Anything else is a hole and renders as a scar.
- On a forward jump of 2,400 or more, or any backward jump, refill `slotIdx` with `-1`.
- The flags `Uint8Array` keeps only its per-column flag byte. It stops being the hole mechanism.

Tested at five arms in Step 3.5: before wrap, after wrap, exactly 2,400, more than 2,400, and an index
reset.

**D18. Palette: one intensity ramp on `bid + ask`, no side hue, for the POC.** Bid and ask never share a
price in a non-crossed book, so one plane's worth of information suffices and it matches the reference
product. Side colouring is a later choice.

**D19. Phase 3 mounts the engine on a dev-only route, not a section.** Keeps F12 genuinely open. Does not
touch `frontend/src/app/sections.ts`.

**D20. `DepthStreamer` / `DEPTH_SNAPSHOT` is not deleted.** Nothing consumes it (`topics.ts` records it as
subscribed nowhere in v2), so this plan replaces nothing in use. It is pre-existing dead code with
five-plus test files and a `ws_contract.json` entry. It does cost a 20 Hz poll and a 4 Hz JSON broadcast
on the live loop for zero subscribers; that is a one-line operator item, not this plan's work.

**D21. Mechanism 3 is scheduled, at §40.5's 750 ms, on its own flag bit.** New in rev 2, for council
item 4.

Mechanism 3 is BBO divergence detection: the reconstructed book's best bid and ask compared against the
independent `rithmic.bbo.{symbol}.{exchange}` stream. It is the **only** mechanism that would have caught
the single real loss event on record, the NATS restart producing a 51,750.8 ms divergence episode, which
increments none of D12's three counters because the messages never arrive to be dropped.

- **Threshold 750 ms**, from §40.5. Across 900 s of healthy tape carrying about 10,200 divergence
  episodes, the longest was 465.8 ms; 750 ms clears it by 61 percent where 500 ms clears it by 7. Both
  produce zero false re-seeds, so the count does not separate them and margin does. The cost is 250 ms of
  extra detection latency against a 51.75 s event, which is one percent of the thing being detected.
- **Sampled at the column cadence**, not per BBO event. 750 ms is 15 column periods, so 50 ms sampling
  loses nothing, and the sampler already reads the book. No new task.
- **Its own bit4 `DIVERGED`, not folded into SUSPECT.** A counted drop and an uncounted divergence have
  different causes and different remedies, and collapsing distinguishable states is what this design is
  built to avoid.
- **Module:** `src/booksmart/heatmap/divergence.py`, `BboDivergenceMonitor(book, dwell_ms=750)` reading
  `book.get_bbo()` and `book.get_depth(1)` off the same object. It belongs to the feed in the long run;
  it is here because the heatmap is its only consumer today. If a second consumer appears it moves.
- **It counts its own firings**, per §40.5's requirement that the false-positive rate be observable in
  production rather than inferred from a table.
- *Not measured and it matters:* 750 ms is NQ on one connection. It should be re-measured on ES and GC
  before being treated as a product constant, GC especially, since a thinner book may not interleave
  like NQ's.

**D22. The sampler's clock is an absolute target, not a naive sleep.** New in rev 2, for council item 5.

`asyncio.sleep(d)` sleeps *at least* `d`, so a loop built on `await asyncio.sleep(0.05)` behind a
wall-clock index misses indices by construction:

```
naive sleep(0.05)   wall 12236.5 ms  expected idx 245  emitted 200  MISSING 45 (18.4%)
drift-corrected     wall 10009.3 ms  expected idx 201  emitted 200  MISSING  1 ( 0.5%)
```

Windows timer granularity inflates that magnitude; on Linux at a ~51 ms achieved period it is roughly 2
percent, still 0.4 self-inflicted scars per second on a healthy loop. That poisons S3, S4 and S6, and
Risk 4 in rev 1 attributed the result to event-loop health, which points a diagnostician away from the
plan's own loop.

```python
t0 = time.monotonic()
period = 0.05
k = 0
while self._running:
    k += 1
    delay = t0 + k * period - time.monotonic()
    if delay > 0:
        await asyncio.sleep(delay)
    elif delay < -period:
        # More than one period late. Resynchronise to the clock rather than
        # emitting a burst of back-dated columns.
        k = math.floor((time.monotonic() - t0) / period)
        continue
    ...sample, encode, broadcast...
```

The model rev 1 copied, `_depth_broadcast_loop` (`server.py:1484`), is fine as it stands, because
`DEPTH_SNAPSHOT` carries no wall-clock index. The defect is imported by putting a naive sleep behind an
absolute index.

Pinned by a test on a fake clock: a jump forward of 1 s produces **one** column at the new index, not 20
back-dated ones. BENCH 3 reports the achieved period distribution, which is what actually answers the
council's open question about Linux.

**D23. The heat topic is registered, and the loop is gated on somebody watching.** New in rev 2, for
council item 7 and a council minor.

`HEAT_COLUMN` is added to `VALID_TOPICS` (`server.py:154`). This is not cosmetic. `_handle_subscribe`
(`:1205-1214`) rejects the **whole** request on one unknown topic and leaves `_client_topics` untouched,
and `_topics_allow` (`:815-823`) returns `True` for every event type when no set was recorded. So a dev
route subscribing to an unregistered heat topic would be rejected, fall through to all-topics, and the
heatmap would render correctly while also receiving every other stream. It works, which is the worst
available symptom.

Separately: rev 1's loop sampled, encoded 4 KB and broadcast at 20 Hz with the topic filter downstream,
so the live trading process paid permanent 20 Hz work for a dev route nobody had open. The loop now
checks for at least one client subscribed to `HEAT_COLUMN` before sampling. One condition, pinned by a
test asserting `sample()` is not called with zero subscribers.

---

## 4. Steps

Build artifacts, stated once. **Python image** (`build: .`, serving `booksmart`, `booksmart-es`,
`booksmart-nq`, `watchdog`) is rebuilt in Phases 0, 1 and 2. **Frontend** is
`cd frontend && npm run build` into the `frontend/dist` bind mount, needed in Phases 2 and 3; it is not
an image. **The C# `rithmic-bridge` image is never rebuilt by this plan** (D2, and branch B of council
item 2). `config/` and `skills/` are bind mounts and need only a container restart.

**No bridge container restart either, and this is a change from rev 1.** Rev 1's Step 0.12 restarted the
bridge to clear `SubscriptionManager`'s `symbol:exchange` dedupe (`:72`). That was backwards: the restart
is precisely what re-runs `RithmicConnection.cs:101-102`, which subscribes DepthByOrder for every
configured instrument on every connect with no reference to `data_types`. It would not remove MBO; it
would re-add it, while taking GC and ES dark for the reconnect plus the measured 0.6 s to 23.6 s seed
window, on two products not under test. Rev 2 does not restart the bridge, and S2 does not claim MBO
stops.

### Phase 0: make the Python book MBP-only and give it an explicit seeding state

Ends with production running unchanged except that the NQ process no longer subscribes MBO, and the book
advertises whether it has been confirmed. Python image only.

**0.1 (deleted).** Rev 1 opened by measuring whether MBO delivers anything. It does; see D1. §22's
BENCH 0 and the live 60 s confirmation are the measurement, they pre-date rev 1 by a day, and nothing
about them has changed.

**0.2** Measure the BBO-versus-book dwell distribution on NQ, if it has drifted. §40 already ran this
twice (300 s and 600 s, plus a clean 600 s arm) and concluded 750 ms, so this step is now a **confirmation
run, not a discovery run**: 600 s, passive, host-run alongside `scripts/probe_mbp_depth.py`. Verify: a
printed percentile table whose healthy maximum is under 750 ms. If it is not, D21's threshold moves here,
before anything depends on it. Measurement, so red-first does not bind.

**0.3** Red first, in the **existing** `tests/test_nats_feed_bridge_restart.py` (which already carries the
fake-NATS harness this needs; rev 1 proposed creating `tests/feeds/test_nats_feed_bridge_restart.py`,
which does not exist and would have shadowed it): a new test asserting the published `rithmic.command`
payload has `data_types == ["trade","bbo","mbp"]` and that no subject matching `rithmic.mbo.*` is
subscribed. Verify: it fails with the list containing `"mbo"`, not with an error.

**0.4** Remove `"mbo"` from `src/booksmart/feeds/nats_feed.py` at **`:346`, `:363`, `:541`, `:801`**, and
update the comment at `:342-345` which currently explains why MBO is kept. **Update the two existing
assertions this breaks in the same file**, `:185` and `:222`, both
`assert cmds[0]["data_types"] == ["trade", "bbo", "mbo", "mbp"]`. Verify: 0.3 passes; mutate one literal
back and it fails again.

**0.5** Update the fourth broken test: `tests/integration/test_nats_feed.py:876`,
`assert "mbo" in payload["data_types"]`. Invert it, and add an assertion that `trade`, `bbo` and `mbp`
are all still present, so the inversion cannot pass on an empty list. Verify: it passes; mutate the
subscribe payload to an empty list and it fails.

**0.6** Red first, extending the **existing** `tests/test_prompt_builder_render_fields.py`: build a prompt
from a dynamics dict that **still carries** `mbo_event_counts_last_interval` and assert `"MBO events"` is
absent from the output. This is genuinely new. Rev 1 proposed `test_prompt_omits_mbo_event_counts`, which
is a duplicate of `test_f15_markers_omit_mbo_line_when_absent` at `:515-518`; that test covers the field
being *absent from the dict* and is already green, so rev 1's claimed red depended on a detail it omitted.
The new test covers present-in-dict-but-not-rendered, which is what F14 actually changes. Verify: fails on
the rendered line.

**0.7** Delete `src/booksmart/ai/prompt_builder.py:1612-1618`; stop emitting
`mbo_event_counts_last_interval` from `dynamics.py:575-578`; **repoint `dynamics.py:342` from
`mbo_add + mbo_del + mbo_mod` to `acc.stacking_count + acc.pulling_count`** per D1's table; delete the
now-broken assertion at `tests/test_prompt_builder_render_fields.py:510`; remove the three `mbo_*_count`
fields from `frontend/contract/ws_contract.json` (`LIQUIDITY_MARKER` and `liquidity_markers`) and the
matching TS types. Leave the `dynamics.py` accumulators, the `liquidity.window_flush` log fields and the
`alembic 0013` columns. Verify: 0.6 passes; `PYTHONPATH=src python -m pytest tests/websocket/test_frontend_contract.py -q`
passes; `cd frontend && npx tsc --noEmit` clean; mutate `sample_count` back to the MBO sum and the marker
test asserting a non-zero count on an MBP-only book fails.

**0.8** Red first: `tests/feeds/rithmic/test_order_book_seeding.py`, seven arms. A new book is not seeded;
after a type-7 delta still not seeded; after type-3 seeded; after `mark_unseeded()` not seeded; after
type-1 CLEAR not seeded; after type-2 NO_BOOK not seeded; and, on a fake clock, an unseeded book with
deltas arriving reports `UNCONFIRMED` at `seed_wait_ms + 1` and `UNSEEDED` at `seed_wait_ms - 1`.

**Why this red is acceptable and Steps 1.1, 2.5, 2.7 and 3.1 are not.** It fails with
`AttributeError: 'OrderBook' object has no attribute 'seed_state'`, and the council ruled on exactly this
wording. Two specific facts make it legitimate: the module **imports and constructs successfully**, so the
failure is localised to the new call rather than to collection; and the test has seven arms that no
constant implementation can satisfy, with Step 0.9 specifying a mutation that kills it. It is not a
general licence for import-error reds, which S7 now forbids.

**0.9** Add `_seeded`, `_unseeded_since`, `is_seeded()`, `seed_state(now_mono)` and `mark_unseeded()` to
`src/booksmart/feeds/rithmic/order_book.py`: True only in the `_MBP_SNAPSHOT` branch at **`:193-206`**,
False in `clear()` (**`:154-165`**) and the `_MBP_CLEAR` / `_MBP_NO_BOOK` branch (**`:185-191`**). Verify:
0.8 passes; mutate the snapshot branch to leave `_seeded` alone and it fails; mutate `seed_wait_ms` to 0
and the `UNSEEDED at seed_wait_ms - 1` arm fails.

**0.10** Red first, extending `tests/test_nats_feed_bridge_restart.py`: four arms, one per non-book
trigger. `_handle_bridge_restart` marks unseeded; a `subscribe()` marks unseeded; a status transition
`STREAMING -> DISCONNECTED` marks unseeded; a status transition `DISCONNECTED -> STREAMING` marks
unseeded. Each also asserts `level_count()` is **unchanged**, proving it marked rather than cleared (D11).
Verify: all four fail on the seeded assertion.

**0.11** Wire the four triggers: the existing `_handle_bridge_restart` (`nats_feed.py:773`), the subscribe
path (`:324`), and a status-transition check where `_last_status` is set (`:883`), using the healthy set
the file already defines at `:427-430`. Verify: 0.10 passes; delete the status-transition trigger and two
arms fail; delete the subscribe trigger and one fails.

**0.12** Full gate: `PYTHONPATH=src python -m pytest tests -q` and
`python -m ruff check src scripts tests`. Verify: green against S1's recorded baseline of 5459 passed, 27
skipped, adjusted for the tests added and removed above. A red test that pre-dates this work is a STOP
condition **unless** it is a torn read under S1's rule, which is checked before it is escalated.

**0.13** Deploy: rebuild the Python image, recreate `booksmart-nq`. **Do not restart the bridge.**
Verify, and this is S2 in full:
- Read `rithmic.command` from a host NATS subscriber: the NQ subscribe payload carries
  `data_types == ["trade","bbo","mbp"]`. **This is the clause S2 fails on.**
- Read `rithmic.status`: `mbo_active` is still `true` and `mbo_count` is still climbing. Record the rate.
  **This is expected**, it is the bridge-side orphan, and §5.1 owns it. It is measured here so the orphan
  is a number rather than an assumption.
- The NQ process's tick counters show mbo at zero and mbp still climbing.

**Dependency:** D1 in the defect register (the empty-frame discard at `nats_feed.py:1186`) is **resolved
and no longer blocks S5.** §46.4 measured that Rithmic signals an empty book with `NO_BOOK`
(`update_type == 2`), which the condition `if not bids and not asks and update_type not in (1, 2):`
already exempts and propagates. A GCQ7 subscribe in the maintenance break returned exactly one `NO_BOOK`
and it reached the book; three production containers count zero `mbp.empty_frame_discarded` over full
logs. Stated honestly: that is a strong negative, not a proof, because the exchange-halt case is
untested. The discard stays as instrumentation.

### Phase 1: the column frame and the sampler, server side, no browser

Ends with measured column frames off a live NQ tape. Python image, or host-run script.

**1.1** Red first: `tests/heatmap/test_column_codec.py`, pinning every header field by literal offset with
`struct.unpack_from("<...", buf, N)`; magic bytes exactly `b"BKH1"`, header length 32,
`len(payload) == row_count * 4`, `len(header) % 4 == 0`, and the six flag bits at their assigned
positions. **Per S7, create `src/booksmart/heatmap/column.py` with a stub `encode_column()` returning a
constructible but wrong buffer, and see the assertions fail.** Do not accept a collection error as the
red.

**1.2** Write `column.py` properly: `ColumnFrame` dataclass, `encode_column()`, `decode_column()` (decode
is for tests and the probe only). Pure, no I/O, no `OrderBook` import. Verify: 1.1 passes; mutate one
offset by 1 and it fails; mutate the magic by one byte and it fails.

**1.3** Red first: `tests/heatmap/test_column_sampler.py`, one test each, against a stub sampler per S7:
a level at exactly `base_tick` lands at row 0; a level at `base_tick + 1023` lands at row 1023; **a level
one tick outside the band is absent, not on the edge row**; a 70,000-lot level clamps to 65,535 and sets
`SATURATED`; an unseeded book yields `row_count == 0` with `UNSEEDED` set; an unconfirmed book yields a
normal `row_count` with `UNCONFIRMED` set; a fake clock advanced 150 ms yields `column_idx + 3`, not `+1`;
`column_idx` at `day_start`, `day_start + 1` and `day_start + 86_399_999` is 0, 0 and 1,727,999 and never
negative; an increase in **each of the three** drop counters sets `SUSPECT`; `SUSPECT` **stays set** on
the following column and clears only on a `SNAPSHOT_IMAGE`; a BBO disagreement held for 800 ms sets
`DIVERGED` and one held for 700 ms does not. Verify: each fails for its own stated reason.

**1.4** Write `src/booksmart/heatmap/sampler.py` and `divergence.py`:
`ColumnSampler(order_book, tick_size, row_count=1024, interval_ms=50, drop_counters=..., divergence=...)`
with `sample(now_ms) -> bytes`. Add a band-scoped query `OrderBook.iter_band(lo_price, hi_price)` walking
`self._levels` once with no sort (`get_depth` sorts the whole book to take the top N, which is the wrong
shape and O(n log n) at 20 Hz). Keep the 50,000-sample ring for `scale_ref`, requantiled every 200
columns. Verify: 1.3 all pass. Mutations: drop-outside-band to a clamp kills arm 3; wall-clock index to
`self._idx += 1` kills arm 7; latching SUSPECT to per-column kills arm 10; `dwell_ms` to 0 kills arm 12;
dropping any one of the three counters kills its arm.

**1.5** Wire the sampler in `src/booksmart/main.py` beside `order_book = OrderBook()` at `:1862`, taking
`product_spec.tick_size` from `:1992`, and pass it into `WebSocketServer(...)`. No loop yet; construction
only. Verify: `PYTHONPATH=src python -m pytest tests -q` green; `FEED_MODE=synthetic python -m booksmart`
starts and logs the sampler's construction.

**1.6** Add `scripts/probe_column_stream.py`: attach a `ColumnSampler` to a live NQ book over NATS, run 10
minutes, print bytes per column, columns per second, **the achieved period distribution (p50/p90/p99/max
of the interval between emissions)**, missing `column_idx` count, in-band occupancy percentiles, and the
level-size distribution behind `scale_ref`. Run from the host (`scripts/` is not in the image). **Verify:
BENCH 3.** Paste the report. Success criterion S3.

This converts D7's assumed 1024 rows and D8's assumed p99 window into measured choices; if occupancy says
1024 is wrong, change it here, before any GPU work depends on it. The period distribution is the arm that
answers whether D22's absolute-target clock actually holds on Linux under load, which is the council's
open question 1.

**1.7** Gate: `PYTHONPATH=src python -m pytest tests -q`, `python -m ruff check src scripts tests`.

### Phase 2: transport, binary relay to a decoded `Uint16Array` in the browser

Ends with verified column frames arriving in the browser and decoding zero-copy. Python image plus a
frontend build.

**2.1** Red first: `tests/websocket/test_binary_frame_relay.py::test_bytes_message_is_sent_unwrapped`, a
`_QueuedOutboundMessage` carrying `bytes` reaches `websocket.send` byte-identical. Verify: fails, because
`_encode_binary` (`server.py:620-627`) calls `json.loads` on bytes, raising `UnicodeDecodeError`.

**The JSON-subprotocol arm is a positive control and is labelled as one.** `_send_to_client:629-638` takes
the `else` branch for a JSON client and `await websocket.send(bytes)` already emits a byte-identical
binary frame under websockets 14.2. Rev 1 presented it as a second red arm; it is green today and its job
is to prove the test can pass at all. Per the "positive control can be the defect" rule, it is built from
the real producer's output, not by loosening the binary arm until it admits something.

**2.2** Widen `_QueuedOutboundMessage.message` to `str | bytes` (`server.py:195-201`),
`_make_outbound_message` (`:806-813`) and `_broadcast` (`:993`) to match, and add the early bytes branch
to `_send_to_client` (`:629`). Verify: 2.1 passes; re-add the transcode and it dies.

**2.3** Red first: `tests/websocket/test_heat_stream.py`, four arms.
`test_heat_frames_are_topic_filtered`: a client without `HEAT_COLUMN` receives none.
`test_heat_topic_is_registered`: `"HEAT_COLUMN" in VALID_TOPICS`, and `_handle_subscribe` with
`["HEAT_COLUMN"]` returns `ok=True` rather than `unknown_topic`.
`test_heat_never_enters_a_replay_registry`: `HEAT_COLUMN` is in none of `_LATEST_ONLY_TYPES`,
`_history_buffers`, `_HISTORY_TYPES`, `TOPIC_FILTER_BYPASS` (D14).
`test_heat_does_not_evict_the_trade_tape`: 300 heat frames and 1 TRADE enqueued to a client that is not
draining leaves the TRADE deliverable (D13). Verify: all four fail.

**2.4** Add `_heat_broadcast_loop` to `src/booksmart/websocket/server.py`, with **D22's absolute-target
clock, not `await asyncio.sleep(0.05)`**. Gate it on at least one client subscribed to `HEAT_COLUMN`
(D23). Add `HEAT_COLUMN` to `VALID_TOPICS` (`:154`); add `self._client_heat` alongside `_client_hot` at
`:348`, `:510`, `:570` and `:608` with `HEAT_QUEUE_SIZE = 40`; route it in `_enqueue_for_client`
(`:825-851`) and drain it last in `_drain_client_queue` (`:853`). Do **not** add it to `_HOT_EVENT_TYPES`,
`_LATEST_ONLY_TYPES`, `_PERSIST_EXCLUDED_TYPES`, `_HISTORY_TYPES` or `TOPIC_FILTER_BYPASS`. Start the task
next to `self._depth_task` at `:480` and cancel it beside `:517-523`.

Verify: 2.3 passes. Mutations: route heat onto `_client_hot` and the trade-tape arm dies; remove
`HEAT_COLUMN` from `VALID_TOPICS` and the registration arm dies; remove the subscriber gate and a test
asserting `sample()` is not called with zero subscribers dies; replace the absolute target with
`sleep(0.05)` and a fake-clock test asserting one column after a 1 s jump dies.

**2.5** Red first: `frontend/src/services/ws/codec.test.ts::"a BKH1 frame is returned raw, not
msgpack-decoded"`, and `frontend/src/features/heatmap/columnFrame.test.ts` decoding a checked-in fixture
`frontend/src/features/heatmap/__fixtures__/column.bin`. The fixture is generated by a Python script and
pinned by a Python byte-identity test in the style of `tests/ai/test_wp4_prompt_byte_identity.py`, so the
two languages cannot drift. **Per S7, stub `columnFrame.ts` so the failure is on the assertion, not on
module resolution.**

**2.6** Add the magic check to `frontend/src/services/ws/codec.ts`; add a heat variant to `WorkerMessage`
in `frontend/src/services/ws/protocol.ts:197-199`; give `post()` in `frontend/src/services/ws/worker.ts:50-52`
an optional transfer list and post the `ArrayBuffer` transferably from `sock.onmessage` (`:160-175`); write
`frontend/src/features/heatmap/columnFrame.ts` with a `DataView` header read, a
`new Uint16Array(buf, 32, rowCount * 2)` payload view, and the `absIdx % 1_728_000 === column_idx` check
from D4. **Check `frontend/src/services/auth/login.ts:80`, the second caller of `decodeFrame`** (D15).

Verify: 2.5 passes. Mutations, both required: shift the payload view offset from 32 to **31** and it dies
on misalignment; shift it to **30** and the *value* assertions die. Rev 1 specified 30 for the alignment
mutation, which is wrong: 30 is 2-byte aligned, so `new Uint16Array(buf, 30, n)` constructs fine and
silently yields a shifted view. Only an odd offset throws.

**2.7** Red first: `frontend/src/features/heatmap/heatMailbox.test.ts`, driving 10 frames into a mailbox
bounded at 4 leaves the 4 newest, in order. Then add the mailbox to
`frontend/src/services/ws/ConnectionManager.ts` dispatch (`:144-163`) **as an explicit branch on the heat
`WorkerMessage` variant, placed before the `eventType` string check at `:150-151`**, which currently
discards anything without a string `eventType`. Rev 1's 2.6 and 2.7 were internally inconsistent on this
point; the variant wins, and the string check is not reached. This is F10 on the client side. Per S7,
stub the mailbox first so the red is on the assertion.

**2.8** Gate and deploy: `PYTHONPATH=src python -m pytest tests -q`;
`python -m ruff check src scripts tests`;
`cd frontend && npm run test && npx tsc --noEmit && npm run check:no-legacy-client && npm run build`.
Rebuild the Python image, recreate `booksmart-nq`. Verify: in the browser console, frames arriving at
~20 Hz with the right byte length. Also record whether `permessage-deflate` is active: `websockets.serve`
at `server.py:458-470` sets no `compression`, so the library default applies, and a 4 KB mostly-zero
payload compresses hard. Note the CPU cost for BENCH 4; `compression=None` is the knob if it hurts.

### Phase 3: `HeatmapEngine`, WebGL2, live ring

Ends with a rendered live heatmap and BENCH 4. Frontend only, no image rebuild.

**3.1** Red first: `frontend/src/features/heatmap/engine/mapColumn.test.ts` for the pure function
`mapColumnIntoScratch(frame, viewportBaseTick, texRows, scratch)`: full overlap, partial at the low end,
partial at the high end, no overlap at all, and the scratch zeroed outside the run. No GL. Per S7, stub
the module so the red is on the assertion. Implement per D16, then mutate `dstStart` by one to kill it.

**3.2** Red first: `frontend/src/features/heatmap/engine/ring.test.ts`, the five wrap arms of D17, on the
pure ring logic with no GL: a slot written before wrap reads back; a slot written after wrap reads back;
a jump of **exactly 2,400** clears rather than aliasing onto the same modulo slot; a jump of **more than
2,400** clears; an index reset (backwards jump, which is also the midnight case) clears. Each asserts that
a stale slot reads as a **hole**, not as data. Implement `slotIdx: Float64Array(2400)` per D17. Mutate:
drop the `slotIdx` equality check on read and the exactly-2,400 arm dies; use `Int32Array` and the
absolute-index arms die on overflow.

**3.3** Write `frontend/src/features/heatmap/engine/HeatmapEngine.ts`: its own `<canvas>`, WebGL2 context,
`RG16UI` ring texture 2048 x 2400, `texelFetch` in the fragment shader, one `texSubImage2D` per column,
the CPU ring of 3.2, re-derive on base-tick departure per D17, palette per D18, `UNSEEDED` rendering
nothing with an explicit on-canvas state, `UNCONFIRMED` rendering the book with a distinct treatment, and
missing `column_idx`, `SUSPECT` and `DIVERGED` rendering as scars. Verify: `npx tsc --noEmit` clean; 3.1
and 3.2 pass; unit tests for the re-derive trigger pass.

**3.4** Red first: `frontend/src/features/heatmap/heatmapLayout.contract.test.ts`, modelled on the existing
`frontend/src/features/chart/chartLayout.contract.test.ts`: `HeatmapEngine` creates exactly one canvas, it
does not query or attach to the `ChartEngine` canvas element, and mounting both leaves two independent
contexts. Verify: fails first. This is the mechanical half of the single-canvas rule; operator decision 2
is the judgement half.

**3.5** Add a dev-only route rendering the engine, reachable by URL and **not** registered in
`frontend/src/app/sections.ts` or `frontend/src/services/ws/topics.ts`. Verify: `npm run build` succeeds
and `npm run check:no-legacy-client` passes.

**3.6** Extend the Playwright gate in the style of `frontend/scripts/headless-check.mjs`: load the dev
route, feed a recorded fixture stream, assert a non-blank canvas, zero `getError()` results, and that an
injected 5-column gap produces the expected scar. **Feed at least 2,401 columns**, so the scar assertion
runs after the ring has wrapped rather than on a fresh engine where D17's initial fill is intact. Verify:
the headless check passes; delete the gap injection and the scar assertion fails.

Note on the council's open question 3: headless Chromium reports `maxTex: 8192` and
`texStorage2D(RG16UI, 2400, 2048)` returns `getError() == 0`, so the guaranteed WebGL2 minimum of 2048 is
not the binding constraint here. The operator's actual GPU is still untested; BENCH 4 is where that lands.

**3.7 BENCH 4.** Two arms, and the second is why rev 2 exists.
- **Live arm.** Ten minutes of live NQ on the dev route: sustained fps, worst frame time, GPU memory,
  dropped-column count, main-thread ms per column, and whether `permessage-deflate` costs measurable
  server CPU.
- **Forced-re-derive arm.** Scripted: inject a `base_tick` jump of 600 rows to force the full 19.7 MB
  texture re-derive, measure that frame, and report it separately. D17 re-derives when the newest
  `base_tick` leaves the middle 1024 rows, which on NQ at 0.25 is 128 points, so a ten-minute live window
  will essentially never trigger it. Without this arm, S4's "no frame over 33 ms" would be certified
  without ever running the frame most likely to break it.

Verify: paste both reports. Success criteria S4 and S6. This is the POC's verdict.

**3.8** Final gate: full Python suite, ruff, `npm run test`, `npx tsc --noEmit`,
`npm run check:no-legacy-client`, `npm run build`. Verify: all green, output pasted.

Out of scope and named so it is not forgotten: the LOD pyramid, tile cache, persistence, zoom, trade
bubbles, and the F12 mount.

---

## 5. Risks and escalation

**Implementation must run at `xhigh`.** The plan touches the live emission path in three separate places:
it removes a live subscription the ingest loop depends on (Phase 0), it deletes a field from the
specialist prompt that feeds the live signal path (Phase 0), and it adds a 20 Hz task and a new byte path
to the running WebSocket server (Phase 2). It also touches concurrency (a new asyncio loop sharing the
book with the analytics pipeline, and a widened per-client queue type). It does **not** touch schema
migrations and performs no irreversible data operation: the `alembic 0013` MBO columns are deliberately
left in place and no migration is written.

### 5.1 The bridge-side MBO orphan, and the decision-log entry it needs

This is council item 2, branch B, and the design principles require it be recorded rather than left
implicit. **The entry below is drafted, not filed.** It is filed into `docs/work-inventory.md`'s DECISION
LOG when Phase 0 actually ships, because a decision inside an unapproved plan has not been taken yet, and
because a second session is actively editing that file (two of the last three commits touch it).

> **Dxx. The bridge keeps publishing MBO after F14, and this is accepted for the heatmap POC.**
>
> **What.** F14 removes MBO from the Python side only. `RithmicConnection.cs:101-102` subscribes
> DepthByOrder for every configured instrument on every connect with no reference to `data_types`, and
> `CommandListener.cs:119-121`'s `roll` case calls `UnsubscribeDepthByOrder(old)` and
> `SubscribeDepthByOrder(new)` with no check either, so every front-month roll re-adds it.
> `NatsPublisher.PublishMbo:195-199` publishes unconditionally, with no subscriber gating. The bridge will
> therefore publish roughly 340 msg/s per instrument on NQ (130 on ES, 31 on GC) to a subject with no
> subscriber, permanently.
>
> Note the refinement: `CommandListener.cs:96-97`'s `subscribe` case **is** gated
> (`if (cmd.DataTypes?.Contains("mbo") == true)`). The two ungated paths are the connect loop and the
> roll, not all three.
>
> **Why accepted.** Closing it needs a C# change and a `rithmic-bridge` image rebuild, whose blast radius
> is all three products, for a display-surface POC. The corruption that would have made it urgent is
> already fixed in `ca993d8` by the `_has_mbp_source` precedence rule, so what remains is wasted bridge
> CPU and NATS bandwidth on a link measured at roughly an order of magnitude below its bounded channel's
> capacity (§22 BENCH 0: aggregate ~1,410 msg/s, queue peak 487 of 10,000, zero drops).
>
> **What was rejected.** Emptying `RITHMIC_INSTRUMENTS` to disarm the connect loop, which the council
> raised as an open question. It is non-viable: the same loop calls `SubscribeMarketData` on the same
> iteration, so emptying the list kills trade and BBO for every product. This closes that open question.
>
> **Owner.** The next work item that rebuilds the `rithmic-bridge` image for any reason.
>
> **Removal trigger.** `mbo_active == false` on `rithmic.status` for all three products, with `mbo_count`
> flat. `BridgeMetrics.cs:109` already publishes both, so the trigger is observable today and needs no new
> instrumentation. Step 0.13 records the pre-change value so the delta is measurable.

### 5.2 Specific risks

1. **Risk 1 of rev 1 is closed, not carried.** It read: if MBO is delivering today, the `_levels`
   collision has been actively corrupting the live NQ book, and that is a STOP-and-report finding. MBO
   *is* delivering (D1), so it fired. It was reported (§45), fixed red-first (`ca993d8`), and pinned by
   four tests. Nothing here is waiting on the operator. What survives is a rewritten D1 rationale, since
   the fix removed F14's strongest argument.

2. **After F14, `AggregatedLevel.order_count` is a constant 1 on the live path.**
   `indicators/liquidity/heatmap.py:593-597` feeds it to `defender_order_counts` for iceberg detection
   and resilience scoring, and the developer manual
   (`docs/documentation/developer-manual/dm-10-liquidity-analytics.md:135, 172, 376`) describes both as
   depending on it. This is pre-existing: MBP already writes 1 at `order_book.py:276`, and since
   `ca993d8` it is the only writer of the live level view, so F14 completes the condition rather than
   causing it. **Finished but unapplied, for the operator:** the correct change is for `_set_mbp_level`
   to write `order_count=0` as an explicit "unknown", and for the clusterer to skip resilience and
   iceberg scoring when the count is 0 rather than compute a number from a fabricated 1; the pinning test
   is a clusterer case asserting `iceberg_flag is None` (not `False`) when counts are unknown. Not
   applied here: it is a signal-path behaviour change, unrelated to the request, and the
   no-autonomous-bug-fix rule binds.

3. **Contiguity depends on the event loop, and rev 2 has removed the self-inflicted half.** D22's
   absolute-target clock means a missing-index rate above a couple of percent is genuinely about
   event-loop health rather than about the sampler's own sleep. Rev 1's naive sleep would have produced
   roughly 0.4 self-inflicted scars per second on a perfectly healthy loop and pointed the diagnosis in
   the wrong direction. BENCH 3's period distribution is the arm that distinguishes them; read it before
   adjusting the cadence.

4. **BENCH 3 can invalidate D7 and D8.** That is what it is for. If occupancy says 1024 rows is wrong,
   change it at Step 1.6 before Phase 2 hardens the wire format. Changing `row_count` after Phase 3 means
   re-cutting the fixtures and the texture sizing.

5. **The 750 ms dwell is NQ-only.** D21 ships it as a starting value with a firing counter. If ES or GC
   ever consume mechanism 3, it is re-measured first, GC especially: it is the thinner book and its
   interleaving may not resemble NQ's.

6. **Correlated loss can defeat both mechanism 2 and mechanism 3 at once.** BBO and MBP share the Python
   queue and the bridge channel, so a saturated queue can drop both and leave the divergence check
   agreeing while both are stale. §38.7 measured exactly that saturation, with 83
   `coverage.ingest_loss_events_overflow` events on GC, so this is live and not hypothetical. Nothing in
   this plan detects it. Stated, not solved.

7. **Deep-book staleness still has no detector, and this plan does not add one.** None of the three
   mechanisms bounds staleness away from the touch. A level twenty ticks out that lost its increment stays
   wrong until the next re-seed, with no signal at all. The renderer must not imply per-level freshness.

8. **Blocked probes.** Production DB reads via `docker compose exec psql`, `scripts/deploy.ps1` and
   `schtasks /Create` are refused by the permission layer. Nothing in this plan needs them, but if Step
   0.2 or 1.6 gets routed through one, name the blocked command and hand it to the operator rather than
   substituting inference.

---

## 6. Recorded rejections and expired arguments

**A separate heatmap process** subscribing to `rithmic.mbp.NQU6.CME`, running the sampler and serving its
own socket. Neither the feasibility study nor rev 1 considered it, and the council raised it. It is
genuinely materially different: it moves the 20 Hz task and the new byte path off the process that emits
trading signals, and makes the feature turn-off-able without redeploying the signal path, while reusing
the same `OrderBook` class, so it is not a second reconstructor in the sense F15 rejected. **Rejected for
the POC** because it costs a service, a Caddy route and an auth path, for a feature whose verdict is not
yet in. It is the natural shape if the POC succeeds and the 20 Hz cost measured in BENCH 4 turns out to
matter. Recorded rather than left silent.

**Anchoring `column_idx` to the CME session open** rather than UTC midnight. Rejected in D4: a timezone
database and a DST branch for a field whose only job is to be a dense monotonic address, when `epoch_ms`
is already on the wire and makes the rollover unambiguous.

**Restarting the bridge as part of Phase 0.** Rejected above the Phase 0 steps. Rev 1's Risk 5 had it
backwards; the restart re-adds MBO rather than removing it, and costs GC and ES a dark window.

**An expired argument worth naming.** F8's best structural ground was that the frontend could be built
before F3 was ruled. F3 has since been ruled MBP-first, and F8 was never re-examined against that. Not
load-bearing for this plan, but it should not be quoted as if it still stood unexamined.

**Council open questions, current status.**

| Question | Status |
|---|---|
| Does the naive-sleep drift hold at ~2 percent on Linux? | Moot for the design (D22 removes the naive sleep) but still measured, by BENCH 3's period distribution. |
| Could `RITHMIC_INSTRUMENTS` be emptied to disarm the connect-loop MBO subscribe? | **Closed: no.** The same loop calls `SubscribeMarketData`, so emptying it kills all market data. Recorded in §5.1. The value was never read; the redaction rule binds and reading it was never necessary. |
| Is the 2,400-column texture safe on the operator's real GPU? | Open. Headless reports 8,192 and accepts the allocation. BENCH 4 is where real hardware lands. |
| Is the full-suite failure pollution or ordering? | **Closed: neither.** A torn read of the shared working tree; `sys.modules` held a module stale across 3,609 collected tests while the other session committed source and test together. `tasks/lessons.md`, 2026-08-12, and §46.6. |
