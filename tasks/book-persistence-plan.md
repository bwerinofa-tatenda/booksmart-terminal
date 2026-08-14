# Book persistence plan (C = re-seed lever, A = column store)

**REVISION 3, 2026-08-14.** Rev 2 was REJECTED by council gate 2
(`docs/book-persistence-plan-council-2-review.md`: 34 findings, 7 blockers, 16 majors, 10 minors).
**Eight of those 34 are things rev 1 had and rev 2 lost.** The cause was method, not carelessness:
rev 2 was written from the *review* of rev 1 rather than from rev 1, and a review lists what was
wrong and has no reason to record what was fine. So rev 3 is written against rev 1's Part A itself,
extracted to `docs/rev1-part-a-reference.md`, and every clause in it gets a written verdict of
**Keep**, **Supersede** or **Drop** in "What rev 3 kept, superseded and dropped from rev 1" below.
Nothing leaves rev 1 without a verdict.

**Rev 3 also re-reads the measurement record.** `docs/heatmap-feasibility.md` is 6,844 lines across
67 sections and it is what this whole plan rests on. Where it and a plan or a review disagree, it
wins, and where a decision here rests on a number the section it came from is cited inline. Sections
read for this revision: 45, 46.5, 52, 53, 60, 61, 62, 63, 64, 65, 66, 67, plus the section index.

**Revision history.** Rev 1 was rejected by council gate 1
(`tasks/book-persistence-plan-council-review.md`: 36 findings, 10 blockers, 14 majors, 12 minors).
Rev 2 was written in two sittings, the first committed at `51aa017` with Part A unwritten and a
correction notice, the second writing Part A against the rev 2 rulings rather than against rev 1's
text; that is the incident this revision exists to repair, and it is recorded in
`tasks/operator-rulings.md`.

```
STATUS: complete as TEXT, REJECTED as a PLAN. DO NOT IMPLEMENT FROM THIS FILE. Every section is
        rev 3 except PART C and A. Steps A0, which rev 3 deliberately leaves standing: no gate 2
        finding names Part C, and A0's two baseline steps are unchanged.
GATE:   Council gate 1, rev 1: REJECT, 36 findings. Council gate 2, 2026-08-14, scoped re-gate on
        the rev 2 deltas, two legs, opus blind first and gpt-5.6-sol at high effort second:
        REJECT, 34 findings surviving the cull (7 blockers, 16 majors, 10 minors) in
        docs/book-persistence-plan-council-2-review.md. Eight of the 34 are rev 1 material that
        rev 2 dropped. Rev 3 answers all 34 and carries a clause-by-clause verdict table against
        rev 1's Part A. Council gate 3, 2026-08-15, the first council to run at the recorded
        routing (opus blind at max, then gpt-5.6-sol at XHIGH, the dispatch line recorded verbatim
        in the report): REJECT. Both legs reached it independently before either saw the other.
        39 raw findings, 9 merged pairs, 3 refuted and 6 demoted, leaving 5 blockers, 11 majors and
        10 minors in docs/book-persistence-plan-council-3-review.md.
        The five blockers, because they decide what rev 4 is:
          1. The clause verdict table cannot perform its own audit. Line 185 promises that the
             first column carries line references into docs/rev1-part-a-reference.md and it
             carries none, so "nothing leaves rev 1 without a verdict" is unfalsifiable from this
             document. Eleven of seventeen decision rows are keyed to rev 3's OWN A-D numbers, so
             rev 1's A-D13 (the BatchWriter hoist rev 3 REJECTS) reads Keep and rev 1's A-D14
             (seed-state persistence, replaced by base64 transport) reads Keep. The single Drop
             names POC D9, the palette, but D9 is saturation, which A1 tests and A-D25 implements;
             the palette is D18. Leg B's independent recount gives 58 units against 47 rows.
          2. The two-name binding covers the data path only. In heatmap-only mode BatchWriter.run()
             is never created, so _flush_event is None, add() returns True into a deque nothing
             drains, and past 50,000 rows every row is dropped forever; "if batch_writer:" never
             stops it; on_loss is installed only inside "if recorder_enabled:" at
             src/booksmart/recorder/coverage.py:64, so A-D2's claim that it "already carries a loss
             callback" is false for exactly that configuration; and MonitoringService gates the
             recorder gauges on the same object, so nothing reports the loss. A4's five red tests
             assert bindings, never that the loop runs. RECORDER_ENABLED is absent from .env.prod
             and defaults True, so this is latent in production and live in staging.
          3. A-D23 at :1114 says it adopts POC D22 verbatim and inverts its third branch. D22
             (docs/heatmap-poc-plan.md:915-943) RESYNCHRONISES when delay < -period; A-D23 emits
             the missed columns immediately. Rev 1 pinned this with a mutation. The test A2
             prescribes does not reach the branch.
          4. The paging cursor loses the tier. next_before shrinks the span against a fixed from_ms,
             so page 2 re-selects and can drop to a finer tier while the reply advertises one
             tier_seconds.
          5. tests/test_monitoring.py:1208 asserts len(size_keys) == 8 and breaks when A3 step 7
             adds heatmap_columns, and A3's verification command does not run that file.
        Blockers 2 and 4 were both PRODUCED BY THE FIXES for gate 2's blockers. That is the
        composition failure a per-phase review structurally cannot catch, and it is why this gate
        exists. This block is NOT deleted by any later revision; the rejection history stays.
LAST UPDATED: rev 3 finished, including the read-back consistency pass. On disk in rev 3 form: the
              header and this block; R1 (m6 folded); Scope (the 3-day drawing span separated from
              the 7-day retention default); the gate 2 finding map, all 34 findings plus the five
              open questions; the rev 1 clause verdict table, 47 clauses; the working notes' new
              ruled-out entries, the BL3 refutation and "Findings established by the rev 3 pass";
              the retained gate 1 map with its one corrected cell; all of Part A (goal and eight
              criteria, scope boundary, decisions A-D1 to A-D27, the BKH2 rev 3 frame, sizing,
              A. Steps A1 to A7 renumbered per phase, A. Risks); the Ordering section with schedule
              semantics, the file collision set and the split schedule rows.
NOT DONE:     rev 4. Gate 3's blockers 1, 3, 4 and 5 and its majors are document and design edits
              that need no operator and no code, so they can all be made before anything is built.
              Blocker 2 is a design hole in A-D2 that needs a decision about what heatmap-only mode
              owns. Gate 3 also rules that the first implementation step is NOT A3: the plan's own
              schedule row 1 is the C0 and A0 baselines at high effort, and A3 is row 7.
              Gate 3's finding 6 needs an operator ruling on the migration harness before A3
              step 5 and step 9, because schedule row 7 currently authorises step 5 ahead of it.
DECIDED (rev 1, still standing): C = a new bridge-side reseed lever behind a STOP-gate measurement.
         A = a 1 s base tier with a powers-of-four ladder to 256 s, a sparse packed bytea in
         public.heatmap_columns, sampler-side rollup, a WebSocket action for the read path, an
         absolute-tick band used as a clip, and mbp_snapshots left alone (A-D22).
DECIDED (rev 2, operator rulings): B5 = roll every tier from tier 0, drop the composition claim, and
         write no composition test (A-D4, A2). B7 = cmd.DelayMs on the C1 bridge command, defaulted
         to 0 (C-D4). Re-gate = the two-model council again, scoped to the changed sections plus the
         composition axis.
DECIDED (rev 2, Part C, and gate 2 did not disturb it): the reseed lives on SubscriptionManager,
         not CommandListener (C-D1); the seed latch becomes POC D10's three-state model with five
         of six triggers (C-D7, C-D8); the reseed cannot fire until the feed drain is live (C-D9).
DECIDED (rev 2, Part A, surviving into rev 3): base64 inside the JSON reply, bounded in bytes as
         well as in columns; the band is exactly 1024 rows; retention and compression are created
         by migration 0035 itself; the whole frame is stored, header included; 4 bytes per level,
         which docs/heatmap-feasibility.md:6639 (§65.5) independently specifies; scale_ref in
         SECONDS, stamped identically on every tier; the size alarm is a per-table CEILING because
         the code computes no per-table growth rate (gate 2 B10, upheld).
OPEN: one item, at the top of this document: R1, who owns the renderer that draws the stored
      columns. Its ownership half is settled by arithmetic; only the timing is open, and that is
      the operator's.
```

---

## Open, needs a ruling

**One item. It is the only thing rev 2 could not settle from the code and sensible defaults.**

### R1. Nobody owns the renderer that draws the stored columns (council M14)

**The gap, stated exactly.** This plan stops at a decoder and a fetch helper. It does not draw
anything. `docs/heatmap-poc-plan.md` excludes history from the other side, twice and in its own
words: "Live only. No history, no LOD pyramid, no overlays" (`:248`) and "Out of scope and named so
it is not forgotten: the LOD pyramid, tile cache, persistence, zoom, trade bubbles, and the F12
mount" (`:1690`). So the operator's requirement, "market closed, chart opens, last 3 days visible",
is owned by no document. Rev 1 asserted the requirement "is met when both are in"; against the POC
plan's own text, it is not.

**Why rev 2 cannot just fix it.** The fix belongs in `docs/heatmap-poc-plan.md` as a decision row
that accepts a history source into Phase 3, and this planning pass is scoped to one file. Writing a
renderer phase into *this* plan instead would build a second consumer of the same texture, which is
the "two samplers" mistake this plan already refuses in its scope boundary.

**Options.**

1. **Widen POC Phase 3 to accept a history source.** One decision row in
   `docs/heatmap-poc-plan.md`, plus the mount work inside that plan's existing engine.
2. **Add a renderer phase here.** This plan grows a WebGL surface it has no other reason to touch,
   and the POC's engine gets built twice.
3. **Accept the gap and ship A as a data-only capability**, with the picture explicitly deferred to
   a later sprint.

**Recommendation: option 1, and only the timing is still open.** *Gate 2 m6: rev 2 left this
recommendation standing above a later narrowing paragraph that changes what it means, so a reader
could take either as current. They are folded here, and the narrowing is the operative half.* The
engine, the texture, the ring, the palette and the F12 mount all live in the POC plan. A7 below
builds the producing half (`fetchHeatmapHistory` returning decoded, dense, upload-ready columns) so
that the POC side is a mount rather than a build. What is needed from the operator is one sentence
in the POC plan's decision table accepting it, and that sentence is an edit this planning pass is
not allowed to make.

**Narrowed by the main session, 2026-08-14. Option 3 is dead and the ownership half is settled;
what survives is timing.**
`docs/heatmap-poc-plan.md` now carries the arithmetic in point 3 of its ruling box, committed at
`7481b43`. Option 3 is dead on arrival: F12 was ruled to span the chart's entire viewable range,
initially 3 days, while the live ring holds 2,400 columns at 50 ms, which is 120 s. So the store is
the only possible source for anything older than the live tail, and "ship A as a data-only
capability" is not a shippable end state; it is a stopping point. The ownership half of the question
is settled by the same arithmetic, because the POC plan owns the engine, the texture and the mount,
so the reader is its work wherever it ends up scheduled. What is left for the operator is narrower
than R1 as written: does Phase 3 build the reader outright, or does it stay live-only and only fix
its ingestion seam so a history source is later a source rather than a rework? Nothing in that
commit accepts the handoff. That sentence is still the operator's to give.

**Until that ruling lands, A7 is still worth building**, because it is the half that has to exist
first either way, and it is small. What must not happen again is rev 1's sentence claiming the
requirement is met by a handoff that the receiving document refuses.

---

## What rev 3 changed against rev 2 (the gate 2 finding map)

The full findings list is in `docs/book-persistence-plan-council-2-review.md`. This table maps each
of the 34 surviving findings to where rev 3 answers it, so the next gate can check coverage
mechanically. "Disputed" means rev 3 believes the finding is wrong or mis-stated and gives the
evidence in the working notes.

| # | Answered in | How |
|---|---|---|
| BL1 the BatchWriter hoist starts the capture recorder | A-D18, A4 | one writer is constructed under `(recorder_enabled or heatmap_store_enabled)` and bound to a new local; `batch_writer` is then set to it only when `recorder_enabled`, so the ~25 `batch_writer is None` gates and the recorder stay off by construction with zero edits to them |
| BL2 A3 is a schema migration with no red step | A3 steps 1 to 4 | four pytest assertions that need no database (model columns and types, PK set, `_TABLES` resolution, `_retention_policy_targets` equality) plus a monitoring test, all committed red and alone before the migration is written |
| BL3 the harness repair does not repair the harness | A3 step 5, and **disputed in part** | the repair is head-relative (`Assert-HeadRevision`), keeps 0022's object assertions, and adds `Assert-0035Applied`/`Assert-0035Reverted`. BL3's second half is wrong: `Assert-0016Objects` at `scripts/test_migrations_timescale.ps1:86-94` already asserts a per-table retention policy with an exact interval, so only the generic check at `:297-305` is weak |
| BL4 the sampler has no drift-corrected clock | A-D23, A2 | POC D22's absolute-target clock (`docs/heatmap-poc-plan.md:915-937`) adopted verbatim, with POC `:1511`'s clock-jump test copied across |
| BL5 the composition claim is false and names the wrong pair | Ordering | the `Blocked by` graph is authoritative and `Order` is display order; the collision set is `{main.py, config.py}`; the real mutex is A3's `Settings` edit against C3's; Part A's `Settings` edit becomes one atomic step |
| BL6 there is no request contract | A-D24, A5, A6, A7 | the full request and reply envelope, server-side tier selection, the byte and column budgets, and one paging cursor rule |
| BL7 two settings are used by three phases and created by none | A-D20, A3 step 6 | all three settings are created in one step, before anything reads them |
| M1 A3 breaks a fourth existing test | A3 step 7 | `"heatmap_columns"` is added to `PREEXISTING_MIGRATION_TABLES` in `tests/test_core_postgres_migration.py:11-30`, in the same commit as the model |
| M2 coarse tiers have no header semantics | A-D25 | an absolute-tick accumulator, `mid_tick` from the last contributing source, `base_tick = mid_tick - 512`, `dropped` recomputed against the emitted band, and a stated rule per flag bit |
| M3 `tick_size` has nowhere to go | A-D24 | the reply envelope carries `tick_size`, `row_count`, `tier_seconds` and `instrument`, so the decoder needs no second lookup |
| M4 `symbol_id` has no producer | A-D9 | the slot stays for wire compatibility with BKH1 and is written 0 always; POC D6 owns the mapping and this plan does not invent one |
| M5 the golden fixture has two shapes | A1, A6 | one artifact: a hex literal inside A1's red test, written to `tests/fixtures/heatmap/bkh2_golden.bin` by A1's code step, read by A6's vitest |
| M6 the 8 GiB ceiling is untested | A3 step 4 | a monitoring test asserts the threshold row exists with the right key, operator and value |
| M7 the weekend acceptance was dropped | A. Goal criterion 8, A4 step 7 | rev 1's weekend criterion and its Saturday step are restored in substance; the open question it answers is named as open, with the three possible outcomes and what follows from each |
| M8 `row_count = 0` erases the band height | A-D9 | `row_count` is always 1024; `level_count == 0` is the header-only marker |
| M9 the header-only frame's fields are undefined | A-D10 | `base_tick = 0`, `mid_tick = 0`, `scale_ref = 1`, and a new bit7 `NO_MID` that says so explicitly |
| M10 compression is never enabled | A3 step 8 | the precedent is `alembic/versions/0013_data_repository.py:105-129`, which does `ALTER TABLE ... SET (timescaledb.compress, timescaledb.compress_segmentby = ...)` and then `add_compression_policy` |
| M11 the deploy order cannot be executed | A4 steps 4 and 5 | rewritten to `scripts/deploy.ps1`'s own order (build, migrate from the freshly built image, recreate), and the staged rollout becomes a per-service `environment:` flag in `docker-compose.yml` |
| M12 there is no authoritative table definition | A3 steps 7 and 8 | the exact SQLAlchemy model and the exact DDL are written out in the steps |
| M13 the m6 repair leaves the end state unpinned | A3 step 3 | the new test asserts the FULL expected target list by equality, not membership, so removing the row fails it |
| M14 `ts` and the bucket interval are undefined | A-D26 | `ts` is the epoch millisecond of the bucket CLOSE; a frame covers `(ts - period_s, ts]`; a tier-k bucket closes at every epoch second divisible by its period |
| M15 `column_idx` is undefined at coarse tiers | A-D9 | removed; the slot becomes `reserved0 u32 = 0`. 86,400 / 256 is 337.5, so a day-relative index does not exist at tier 4, and `ts` is already the complete address |
| M16 the POC Phase 3 handoff disagrees on both sides | A-D27, A2, A7 | POC Phase 1.4's `ColumnSampler` names and `get_resting_levels()` are adopted; the extra arguments arrive keyword-only so the POC mounts rather than reworks |
| m1 two stale POC line numbers | R1 | `:248` and `:1690`, both re-verified |
| m2 three stale cross-references | this section, A. Steps | the change map no longer calls the ceiling a growth alarm; `:317`'s and `:126`'s claims are restated |
| m3 "the other ten `retention_*_days` fields" | A-D13 | there are **eleven**, at `src/booksmart/config.py:535` and `:541-550` |
| m4 A2 writes through a table 0035 has not created | A2 | dissolved: A2's sampler takes an `emit` callback and never imports `BatchWriter`, so it has no table to write through |
| m5 "about 32 KB of state" is five times low | A-D25 | the byte estimate is withdrawn rather than re-guessed; the accumulator is bounded exactly instead, at four dicts of at most `row_count` integer keys |
| m6 R1 still recommends option 1 above its own narrowing | R1 | the recommendation is folded into the narrowing, so one reading survives |
| m7 the restart-loss risk was dropped | A. Risks | restored at the weakened severity gate 2 settled on: `source_count` and PARTIAL close most of it, and up to 255 s of one coarse bucket is still lost |
| m8 `retention_heatmap_days` went 7 to 3 | A-D13 | rev 1's 7 is restored, with `INTERVAL '7 days'` in the migration |
| m9 entry ordering is unspecified | A-D9 | rev 1's "sorted ascending by `addr`" is restored and becomes a codec invariant with its own test |
| m10 bit1 has two producers | A-D10 | dissolved by bit7 `NO_MID`; bit1 now means only "the book was unseeded" |
| open question 1, does Rithmic clear the book at the session close | A. Goal criterion 8, A4 step 7 | it is the weekend test's own subject; the test reports which of three outcomes occurred rather than asserting one, and `age_s` is named as the lever if the book is frozen rather than empty |
| open question 2, coarse-flag aggregation | A-D25 | ruled per bit rather than as a blanket OR |
| open question 3, schedule semantics | Ordering | stated: the `Blocked by` graph binds, `Order` is display |
| open question 4, R1's timing | R1 | still open, still the operator's |
| open question 5, is the suite green at HEAD | A0 | it is A0's job to establish, and rev 3 could not run it |

---

## What rev 3 kept, superseded and dropped from rev 1

**Why this table exists.** Eight of gate 2's 34 findings are things rev 1 had and rev 2 lost, because
rev 2 was written from the review of rev 1 rather than from rev 1. So rev 3 walks rev 1's Part A
clause by clause out of `docs/rev1-part-a-reference.md` and gives every decision, constraint, test,
phase step and stated risk one of three verdicts with a reason. **Nothing leaves rev 1 silently.** A
rev 1 clause with no counterpart in rev 3 and no row here is the exact defect this pass exists to
prevent.

Line references in the first column are into `docs/rev1-part-a-reference.md`.

### Rev 1's inherited POC notes

| Rev 1 clause | Verdict | Reason |
|---|---|---|
| POC D3, 2,400-column ring at 50 ms = 120 s | **Keep** | It is the premise of the whole store. `docs/heatmap-feasibility.md:6214` (§61.4) restates it and calls the span mismatch "the blocking half of F12", which is the strongest argument for A that exists |
| POC D4, `column_idx` day-relative at 50 ms | **Supersede** | Kept as the POC's own address, dropped from the stored frame. 86,400 / 256 = 337.5, so day-relative is undefined at tier 4 (gate 2 M15). The slot becomes `reserved0` |
| POC D6, the 32-byte BKH1 header | **Keep as a distinct format** | BKH2 is a different format for a different job, sparse where BKH1 is dense. Named so in A-D9 so the two are never confused |
| POC D7, `row_count = 1024`, `texRows = 2048` | **Keep** | And now better supported than rev 1 knew: §64 measures 1.605% (NQ) and 1.397% (GC) of levels falling outside the band, and §63.4 records that whole-book depth on MESU6 reached 1,429 simultaneous levels, which is why the band has to be a clip and not a claim about the book |
| POC D8, `scale_ref` as a rolling p99 | **Keep** | Its stability is now measured rather than assumed. §60 feared a 5.8x swing; §64 and §67 refute it, at 1.84x and 2.14x on NQ and 5.12x then 1.95x on GC, and 1.43x / 1.95x on §60's own 240 s metric |
| POC D9, the palette | **Drop** | It is a rendering decision and this plan draws nothing. R1 owns the renderer |
| POC D10, the three-state seed model | **Keep** | It is the spine of Part C's latch and of A-D19's flags |
| POC D17/D19, the ring and the dev-only mount | **Keep as context** | They are why R1 exists rather than being decisions this plan makes |
| The D14 non-conflict note | **Keep** | Still true, and it is the kind of note that gets re-litigated if deleted |

### Rev 1's Part A decisions

| Rev 1 clause | Verdict | Reason |
|---|---|---|
| A-D1, 1 s base tier | **Keep** | Unchanged. 1 s is the coarsest sampling that still resolves a pulled wall, and the finest that keeps three days inside the size budget |
| A-D2, powers-of-four ladder `(1, 4, 16, 64, 256)` | **Keep** | Unchanged |
| A-D3, buckets aligned to absolute epoch seconds | **Keep, and made precise** | Rev 1 was right and under-specified. A-D26 now defines `ts` as the bucket close and the coverage interval as half-open |
| A-D4, sampler-side rollup | **Keep, with rev 2's operator ruling on top** | Every tier rolls from tier 0, not from its predecessor (gate 1 B5). Rev 1's composition claim is superseded, not merely deleted |
| A-D5, fixed divisor with a missing source | **Keep** | Rev 2 added `source_count` and a PARTIAL flag, which is a strengthening rather than a replacement |
| A-D6, no continuous aggregate | **Keep, with rev 2's rationale** | Gate 1 M13 was right that rev 1's stated reason did not hold; the decision does |
| A-D7, `public.heatmap_columns` as a hypertable | **Keep** | Unchanged |
| A-D8, the band as a clip on absolute ticks | **Keep, with the off-by-one fixed** | Exactly 1024 rows, offsets 0..1023, `base_tick = mid_tick - 512`. Out-of-band levels are dropped and counted, never clamped |
| A-D9 frame layout, 32-byte header, `72 + 6N` | **Supersede** | 4 bytes per level, not 6. `docs/heatmap-feasibility.md:6639` (§65.5) independently specifies "4 bytes per level as an int16 price offset plus a uint16 size", so rev 1's 6 bytes was the departure from the measurement record and rev 2's 4 restored it. The header grows from BKH1's 32 bytes to 40 to carry `level_count`, `dropped`, `tier`, `reserved1` and `source_count`, which is exactly the eight bytes a sparse, tiered, stored format needs and a dense live one does not |
| A-D9's "sorted ascending by offset" | **Keep, restored** | Rev 2 lost it (gate 2 m9). It becomes a codec invariant with its own test, because a decoder that assumes order and a producer that does not guarantee it is a silent corruption |
| A-D10, the `mid` fallback chain | **Keep, extended** | Rev 1's chain stands. Rev 3 adds what a frame looks like when every link fails, which is the header-only frame and bit7 |
| A-D11, `scale_ref` | **Supersede in units, keep in substance** | Rev 1 specified the window in columns; it is now specified in seconds and stamped identically on every tier. §64 and §67 measure the change interval at about 30 s (NQ) and 54 s (GC) at the open, and about 120 s and 35 s overnight, so a window in seconds is the only unit that survives a tier change |
| A-D12, the band width recorded on the row | **Keep** | `band_ticks` stays a column. Gate 1 M2's complaint was that rev 1 dropped `row_count` from the frame; both are back |
| A-D13, retention and compression created by the migration | **Keep** | And rev 1's **7 day** default is restored over rev 2's 3 (gate 2 m8) |
| A-D14, base64 inside the JSON reply | **Keep** | The WebSocket reply path is string-typed end to end; the working notes carry the citation |
| A-D15, a byte budget as well as a column budget | **Keep** | Unchanged |
| A-D16, `tick_size` through `products/registry.py:57` | **Keep, and completed** | Rev 1 resolved it and never carried it. A-D24 puts it in the reply envelope (gate 2 M3) |
| The read payload and tier-selection table | **Keep, restored** | Rev 2 lost server-side tier selection entirely, which is one of the eight (gate 2 BL6). A-D24 restores it and states the selection rule as arithmetic |
| "The join gap is bounded in pixels" | **Supersede** | The gap is closed to zero by construction under one cursor rule, so a pixel bound is no longer the argument. Rev 1's reasoning is preserved here because it is what makes the zero-gap claim checkable |
| The N=953 growth-alarm arithmetic | **Supersede** | Recomputed in GiB at the measured N. §64 gives 203.0 non-zero levels per column on NQU6 and 192.3 on GCZ6, so 953 was a working figure and is now a measurement. 0.3048 GiB/day at N=203, 1.3608 at the maximal N=1024, 8 GiB ceiling above the 4.082 GiB three-day maximal case |
| The size alarm as a growth alarm | **Supersede** | It is a per-table ceiling. `monitoring/service.py:279-288` computes whole-pgdata growth and per-table size, and no per-table growth rate exists to alarm on. Gate 2 adjudicated this and upheld rev 2 |
| A. Scope boundary (no second sampler, no renderer) | **Keep** | It is what keeps R1 an ownership question rather than a duplication |
| A. Success criterion: three days readable | **Keep** | Unchanged |
| A. Success criterion: LOD tiers selectable | **Keep** | Unchanged |
| A. Success criterion: the size budget holds | **Keep** | Unchanged, with the arithmetic above |
| **A. Success criterion 4: the weekend test** | **Keep, restored** | Rev 2 dropped it (gate 2 M7). It is a hard requirement in the Scope section and dropping the criterion left the requirement unverified |
| A. Success criterion: the join is seamless | **Keep** | Restated as an assertion made identically on both sides |
| A1, the codec offline and pure | **Keep** | Including rev 1's mutations |
| A2, the sampler | **Keep, with the clock named** | Rev 1 did not name a clock and neither did rev 2; A-D23 adopts POC D22's (gate 2 BL4) |
| A3, the migration | **Keep, with a red step added** | Rev 1 had a red migration test; rev 2 lost it (gate 2 BL2). It comes back as four database-free pytest assertions plus the PowerShell asserts |
| A4, wire it in and deploy | **Keep, with the deploy order corrected** | Rev 1's order and rev 2's both contradict `scripts/deploy.ps1` (gate 2 M11) |
| A5, the read path | **Keep, with the request contract written** | Gate 2 BL6 |
| A6, the TypeScript decoder | **Keep** | Including the golden-fixture cross-check, now with one named path |
| A. Risks: the restart loses a partial bucket | **Keep, restored** | Rev 2 dropped it (gate 2 m7), at the weakened severity gate 2 settled |
| A. Risks: the band may be too narrow | **Keep, now measured** | §64's 1.605% / 1.397% out-of-band figures replace rev 1's estimate, and §64.2 warns the depth is a lower bound because the probe was unseeded |
| A. Risks: Timescale compression on a `bytea` column | **Keep** | Unchanged |
| The `.env` snippet | **Keep** | Unchanged in shape; the values move with A-D13 and A-D20 |
| "Ordering across the two parts" | **Supersede** | Rewritten for gate 2 BL5 |

**Counts: 47 clauses. 35 Keep, 4 Keep-restored, 7 Supersede, 1 Drop.** The four Keep-restored rows
are the ones where rev 1 had a distinct clause and rev 2 had none: the sorted-entry invariant, the
read payload and tier-selection table, the weekend acceptance criterion, and the restart-loss risk.

**The nine things rev 1 had and rev 2 lost, and where each is answered.** Gate 2's verdict enumerates
eight; this pass found a ninth. Five of the nine sit inside a rev 1 step or a rev 1 decision rather
than being a clause of their own, which is why the restored-row count above is 4 and not 9.

| # | Lost | Restored in |
|---|---|---|
| 1 | The `CaptureRecorder` carve-out being **sufficient**, not merely present | A-D18, A4 step 1 |
| 2 | A3's red migration test | A3 steps 1 to 4 |
| 3 | The request contract, including server-side tier selection | A-D24, A5 step 1 |
| 4 | The compression `segmentby` | A-D13, A3 step 8 |
| 5 | The coarse-tier header rule | A-D25, A2 step 1 |
| 6 | `tick_size` in the reply envelope | A-D24, A5 step 1 |
| 7 | The `ts` definition | A-D26 |
| 8 | The weekend acceptance test | Criterion 8, A4 step 7 |
| **9** | **The sorted-entry invariant, which gate 2 did not connect to rev 1** | A-D9, A1 step 1 |

Row 9 is this pass's own finding. Gate 2 recorded it as minor m9, "entry ordering in the payload is
unspecified", without noticing that rev 1 had pinned it as "sorted ascending by offset". It is the
clearest evidence available that the clause-by-clause method finds what a review-driven rewrite
cannot: nobody criticised the invariant, so nothing pointed at it, which is the exact failure mode
this whole pass exists to close.

---

## What rev 2 changed against rev 1 (gate 1 finding map, retained)

The full findings list is in `tasks/book-persistence-plan-council-review.md`. This table is the map
from each gate 1 finding to where rev 2 answered it. It is retained because rev 3 keeps most of rev
2's answers and this is the only record of why they were made. Where gate 2 later overturned one,
the row above wins.

| # | Answered in | How |
|---|---|---|
| B1 wire cannot traverse the reply path | A-D14, A-D15, A5 | base64 inside the JSON reply, plus a raw-byte budget; the reply path is untouched |
| B2 seed check runs before the feed task | C-D8, C-D9, C3 | the reseed waits on a drain-live event set inside `process_feed`; it cannot fire earlier |
| B3 seed latch goes stale | C-D7, C3 | POC D10's three-state model, five of six triggers implemented, the sixth named with its exposure |
| B4 retention is a weekly cron | A-D13, A3 | the retention policy is created by migration 0035; criterion 1 becomes a psql assertion |
| B5 tier rollup is arithmetically impossible | A-D4, A2 | operator ruling: every tier rolls from tier 0; the composition claim and its test are gone |
| B6 C1's first red test cannot be written | C-D1, C-D2, C1 | the reseed moves to `SubscriptionManager.ReseedMarketData`, which has the bridge's one test seam |
| B7 the 500 ms retry cannot be executed | C-D4, C1 | operator ruling: `cmd.DelayMs` on the command, defaulted to 0, scheduled in C1 |
| B8 contradictory join semantics | A-D17, A5, A6 | one rule, closed at the top (`ts <= t_join`), asserted identically on both sides |
| B9 band off-by-one | A-D8 | exactly 1024 rows, offsets 0..1023, `base_tick = mid_tick - 512` |
| B10 growth alarm inverted | A-D21, m10 fix, sizing section | arithmetic restated in GiB; alarm moved to the table's own **size ceiling**. ⚠️ *This cell used to read "the table's own growth", which is the residue gate 2 m2 named: the code computes no per-table growth rate, so the ceiling is what A-D21 actually delivers. Corrected in rev 3.* |
| M1 the BatchWriter hoist enables 20 write paths | A-D18 | the hoist is gated on `(recorder_enabled or heatmap_store_enabled)` |
| M2 `row_count` dropped, band width unrecorded | A-D9, A-D12 | `row_count` back in the frame; `band_ticks` a column on the row |
| M3 join-gap proof false at tier 0 | A-D17 | the gap is closed to zero by construction, so no bound is needed |
| M4 A3 names a precedent that contradicts it | A-D12, A3 | the Timescale harness is the instrument; its two stale head assertions are named |
| M5 `mid` undefined for unseeded columns | A-D10 | explicit fallback chain, copied from `websocket/depth_streamer.py:70-81` |
| M6 `scale_ref` window is specified in columns | A-D11 | re-specified in seconds, against §64.1 and §67's measured change rate |
| M7 "the read path re-encodes nothing" is false | A-D9 | the whole frame is stored, header included, so the claim becomes true |
| M8 A-D14 and A4 test 4 pin opposite behaviours | A-D19, A4 | three states, one test each; UNSEEDED stores its levels and flags them |
| M9 a missing source column still divides by four | A-D5 | fixed divisor kept, `source_count` and a PARTIAL flag carried in the frame |
| M10 the unsubscribe leg can strand the symbol | C-D2 | the reseed never touches `_desiredFutures`, by construction |
| M11 C2's probe fires `_liveBars` | C-D6, C2 | the probe uses `reseed` for both legs; teardown is a no-op on an untracked symbol |
| M12 `tick_size` resolution is ambiguous | A-D16 | resolved through `products/registry.py:57` on the requested instrument |
| M13 the CAGG rejection reason is not valid | A-D6 | rationale restated on the ground that holds |
| M14 the goal is unowned | R1 above, A7 | escalated to an operator ruling; the producing half is still built |
| m1 log string mismatch | C success criteria, C1 | both strings named: `nats.command_reseed` and `rithmic.reseed_market_data` |
| m2 duplicated decision table | A. Decisions | one table only |
| m3 test file in the wrong directory | C3 | `tests/feeds/rithmic/test_order_book_seeded.py` |
| m4 the `HEATMAP_` prefix is taken | A-D20 | `heatmap_store_*` for the two in that namespace; `retention_heatmap_days` was never at risk |
| m5 A1 commits a stub with its red test | A1 | the import moves inside the test body; no stub is committed |
| m6 the retention target list is unpinned | **disputed**, A4 | it is pinned by three existing tests, which the addition BREAKS; scheduled |
| m7 `dropped` u16 in the frame, int in the row | A-D9 | the column is written from the frame field, so they cannot disagree |
| m8 first-boot retention race | A-D13 | disappears: the policy is created by the migration, once |
| m9 the store defaults on before its migration | A-D20 | defaults off, with a startup WARN naming the flag |
| m10 not in `_HYPERTABLE_SIZE_TABLES` or the harness list | A-D21, A3, A4 | both added |
| m11 C1's verify stops at the bridge | C1 | tick flow on all three products is now part of the step |
| m12 no pre-change baseline | C0, A0 | two baseline steps; the C# half is already captured |
| open question 1, bucket identity across a stall | A-D3 | buckets are aligned to absolute epoch seconds, never to the data |
| open question 2, feed queue depth in the seeding window | C-D9, C. Risks | B2's fix removes the exposure for the reseed's own image; the counters are logged |
| open question 3, `permessage-deflate` | A-D14 | the server passes no `compression` argument, so the library default applies; confirmed at A5 |

---

## Scope

Two linked pieces of work, operator-approved, C then A:

- **C, the re-seed lever.** Python asks the bridge for a fresh subscribe so Rithmic emits a
  `SNAPSHOT_IMAGE` and the reconstructed book becomes complete instead of learning a price level
  only when something at that level changes. Goes through `rithmic.command`. No second Rithmic path
  in Python.
- **A, the column store.** Sample the reconstructed book on a clock, persist the heatmap column,
  read it back for historical and weekend viewing. 3 days to start, extends to 7 or more without a
  rewrite. Level-of-detail tiers. Weekend viewing is a hard requirement.

  **The 3 and the 7 are two different numbers and rev 3 keeps both, which rev 2 collapsed into one.**
  **3 days is the DRAWING requirement**, the span F12 was ruled to cover and the span the LOD ladder
  and the pixel budget are designed around. **7 days is the RETENTION default**, restored from rev 1
  (gate 2 m8). Storing 7 while drawing 3 costs 1.2 GiB at the measured level count and buys the
  extension the requirement already names, without a one-week wait at the moment it is exercised.
  Rev 2 set retention to 3, which makes the second half of the requirement unreachable for a week
  after anyone acts on it.

Source of the requirement: `docs/heatmap-feasibility.md` sections 63, 65, 66. Section 61.4 is why it
is now the blocking half of a different decision as well: the finest chart timeframe is 60 s and the
live ring holds 120 s, so without this store the heatmap's whole history is two candles wide.

---

## Working notes

Facts established by reading the source, with citations. Rev 2 keeps every rev 1 note that survived
the gate, marks the ones that did not, and adds what this pass measured.

### The bridge DOES de-duplicate a subscribe, so C cannot be a bare re-subscribe

`SubscriptionManager.SubscribeMarketData` (`services/rithmic-bridge/src/Rithmic/SubscriptionManager.cs:116-129`)
sets `alreadySent = !_activeSubscriptions.Add(key)` and returns before building the frame when the
key is already present. Confirmed independently by measurement: §35.1 published a byte-identical
subscribe on a live GCZ6 and got 5,075 MBP messages with **0** `SNAPSHOT_IMAGE`.

Corollaries that constrain C:

- The dedup set is per connection. `ClearAll()` (`:351-359`) wipes `_activeSubscriptions` on
  reconnect while `_desiredFutures` survives, and `ResubscribeFuturesAsync` (`:368-386`) replays it,
  so a reconnect genuinely re-asks Rithmic. That is why a BRIDGE restart re-seeds and a PYTHON
  restart does not (§65.1).
- `UnsubscribeMarketData` (`:187-212`) removes the key from `_activeSubscriptions`, so a following
  subscribe is not deduped. It also removes it from `_desiredFutures` at `:193`, and the rollback at
  `:209` restores only `_activeSubscriptions`. That asymmetry is deliberate for a real unsubscribe
  and wrong for a reseed; see M10 and C-D2.
- The NATS `unsubscribe` action (`Nats/CommandListener.cs:102-109`) also calls
  `UnsubscribeDepthByOrder` and `_liveBars?.OnUnsubscribe(...)`, and the `subscribe` action at
  `:92-100` calls `_liveBars?.OnSubscribe(...)` unconditionally at `:98`, outside the `data_types`
  check. So driving C from the existing two commands has collateral on MBO and on the
  HISTORY_PLANT live-bar client.

### C's premise is still UNMEASURED, and C2 is still the gate

§46.3 (measured 2026-08-12) found that an unsubscribe-then-resubscribe on an already-touched contract
returned **no `SNAPSHOT_IMAGE` at all**. §62.2 supplies the confound and it is decisive: every
unsubscribe in those measurements was rejected by Rithmic for a missing `update_bits`, so the
subscription never dropped and the following subscribe was a duplicate on a stream Rithmic still held
live, which is owed no image. `cef154e` (2026-08-13T22:10:04Z) added `UpdateBits =
MarketDataUpdateBits` to the unsubscribe (`SubscriptionManager.cs:204`), and §62.2 verified that both
the bridge image (2026-08-14T05:55Z) and the container (`.Created` 2026-08-14T08:26:50Z) postdate it.
The council re-checked this with `docker inspect` and confirmed the plan verbatim. **So the
measurement is available for the first time and has not been run.** If Rithmic still withholds the
image after a genuine unsubscribe, C as specified cannot work and the plan stops at C2.

### B2 CONFIRMED: the startup path subscribes, then blocks 120 s, then starts draining

- `main.py:5701-5702`, `if market_data_allowed(...): await connect_market_feeds()`.
- `connect_market_feeds` is defined at `:5509` and reaches `await feed.subscribe([active_instrument])`
  at `:5518`.
- `:5814-5818` then blocks on
  `await asyncio.wait_for(replay_seeder.seed(...), timeout=settings.seed_timeout_seconds)`.
- `config.py:533` sets `seed_timeout_seconds: int = 120`.
- `:6090` only afterwards runs `feed_task = asyncio.create_task(process_feed())`, and
  `order_book.replace_mbp_levels` is at `:6063`, inside `process_feed`.

So a 5 second wait started at `:5518` cannot observe a seeded book, and rev 1's conditional
degenerated to unconditional.

**And there is a second call site that behaves differently, which rev 1 and the council both missed.**
`connect_market_feeds` is called twice: `:5702` at startup, and `:5617` from the market-hours
supervisor on a reopen. At `:5617` the feed task is already running, so the queue IS being drained
and rev 1's design would have worked there. The correct anchor is therefore not "after `feed_task`
is created" but "while the drain is live", which is true on both paths. C-D9 implements exactly that.

### B3 CONFIRMED, both legs that are checkable by reading

- **Leg 1.** `feeds/rithmic/order_book.py:185-191`: the `_MBP_CLEAR` / `_MBP_NO_BOOK` branch empties
  `_levels`, `_level_updated_mono` and the batch state, then `return`s. It never calls `self.clear()`
  (`:154-165`), which is what resets `_bbo` and `_sequence`. A latch reset placed in `clear()` does
  not fire when a control message empties the book.
- **Leg 2.** `feeds/nats_feed.py:773-783`, `_handle_bridge_restart`, states in its own docstring that
  it "bypasses subscribe() (whose dedupe guard would skip already-subscribed instruments) and
  re-publishes the command payloads directly". A latch reset living in `subscribe()` (`:324`) cannot
  fire on a bridge restart.
- **Leg 3, the roll.** `roll_contract` is at `nats_feed.py:512` and `_on_instrument_change` at
  `main.py:2195`. Both exist; neither touches `order_book` today.

### B6 CONFIRMED BY THE COMPILER, with the barrier corrected

The barrier is **not** constructor injection. `Nats/CommandListener.cs:31-36` is public and already
accepts `LiveBarClient? liveBars = null`. The barrier is that `Rithmic/LiveBarClient.cs:27` is
`public sealed class LiveBarClient : IAsyncDisposable` with **zero** virtual members and no
interface, and there is no `InternalsVisibleTo` in the source, so no double of that type can be
constructed at all. Proved in an SDK container:

```
/src/tests/BookSmart.Tests/ZzB6Probe.cs(13,39): error CS0509:
    'ZzB6ProbeDouble': cannot derive from sealed type 'LiveBarClient'
```

The probe was deleted immediately and the tree confirmed clean. The consequence for the fix menu is
that "add a constructor parameter" is not available; the real options are to extract an interface
from `LiveBarClient`, to unseal it, or to move the reseed onto `SubscriptionManager`. C-D1 takes the
third.

### The bridge's one test seam, and why the reseed belongs behind it

`SubscriptionManager`'s constructor takes `Func<byte[], CancellationToken, Task> sendFrame`
(`SubscriptionManager.cs:69-75`) and `SubscriptionManagerTests.cs:25-33` already drives it that way,
recording every frame put on the wire. That is the only place in the bridge where a market-data
frame sequence can be asserted byte by byte. `CommandListener.DispatchCommand` is private (`:88`) and
reachable only through the NATS listen loop, and `CommandListenerTests.cs` never constructs a
`CommandListener` at all.

### `LiveBarClient.OnUnsubscribe` is a no-op on a symbol it never tracked

`LiveBarClient.cs:234-242`: `removed = _tracked.Remove(Key(symbol, exchange))` and the send happens
only `if (removed)`. So a probe that never triggers `OnSubscribe` can safely publish a plain
`unsubscribe` at teardown without touching the HISTORY_PLANT socket. This is what makes M11's fix
complete rather than half a fix.

### NEW, and it changes A's sizing: the in-band level count is MEASURED, not a working figure

`docs/heatmap-feasibility.md` §64 (measured 2026-08-14, 600 s per product, 12,000 columns each,
05:05 to 05:17 ET) reports **non-zero in-band levels per column of 203.0 on NQ (`NQU6`) and 192.3 on
GC (`GCZ6`)**, and **out-of-band levels of 1.605% on NQ and 1.397% on GC** against D7's 1024-row
band. Rev 1 called this quantity unmeasured and used "the ledger's ~200 working figure", which is the
right number reached by the wrong route, and it left the plan asserting a risk that the evidence had
already answered.

Two consequences, and one caveat that keeps C3's harvest worth doing:

- The `N = 200` row of the sizing table is the **measured** case, not a guess. The `N = 512` and
  `N = 1024` rows are stress cases, not scenarios.
- D7's 1024-row band drops about 1.5% of levels, so the band is measured adequate rather than
  assumed adequate, and `dropped` will read about 3 per column rather than anywhere near 65,535.
- **Caveat.** §64's probe was passive and unseeded, so it saw only levels that changed while it
  watched; §64.2 says so plainly. A seeded book holds more. So 203 is a **lower** bound and C3's
  harvest on a seeded book remains the number that settles it.

### NEW, and it corrects council m6: the retention target list is pinned by three existing tests

m6 says the addition to `_retention_policy_targets` "lands unpinned". The opposite is true.
`tests/test_coverage_audit.py` drives `reconcile_retention_policies` through a `_FakeSession` whose
`_rows_by_table.get(table_name)` returns `None` for any table it does not enumerate (`:81-84`), and
`None` means "no policy" and therefore "add one". So adding `heatmap_columns` to the target list
makes all three of these fail on their exact-equality assertions:

- `test_retention_reconcile_updates_changed_and_missing_policies` (`:188`), which asserts
  `changed == ["trades", "options_trades", "svi_alerts", "delta_metrics"]`.
- `test_retention_reconcile_schema_qualifies_booksmart_data_table` (`:222`), `changed ==
  ["options_strike_data"]`.
- `test_retention_reconcile_noops_when_policies_match` (`:243`), `changed == []`.

The fixture to update is `_all_policies_match_rows()` at `:171-185`, plus `_full_retention_settings()`
at `:155-168` if the new setting is read without a `getattr` default. This is scheduled work in **A3
step 7**, not a surprise at the end of it. *Rev 2 said A4 here, which is one of the three stale
cross-references gate 2 m2 named; it belongs with the `_retention_policy_targets` edit that breaks
it, and that edit is in A3.*

⚠️ **Gate 2 upheld this correction and then found what it stopped short of (M13).** The council's
phrase "lands unpinned" was wrong about the mechanism and right about the outcome: the repair rev 2
prescribed extends three exact-equality assertions to admit the new row, which pins the row only for
as long as nobody removes it. **A3 step 3 therefore adds a fourth test that asserts the whole target
list by equality**, so removing the row fails. Both halves stand: the three existing tests do break
and must be extended rather than loosened, and the end state needs its own guard.

### NEW in rev 3, and it refutes half of gate 2 BL3: the harness CAN assert a per-table policy

BL3 says the harness "cannot assert a per-table policy even after it is fixed", citing the generic
block at `scripts/test_migrations_timescale.ps1:297-305`, which only proves *some* `policy_compression`
or `policy_retention` job exists. That block is weak and BL3 is right about it. But
`Assert-0016Objects` at `:86-94` already does the strong version, on `mbp_snapshots`, with an
exact-interval query:

```
SELECT count(*) FROM timescaledb_information.jobs
 WHERE proc_name='policy_retention'
   AND hypertable_name='mbp_snapshots'
   AND (config->>'drop_after')::interval = INTERVAL '90 days';
```

So the instrument for success criterion 1 exists in the file, with a working pattern to copy, and A3
step 5 copies it. The finding's first half, that rev 2's two-literal repair is not a repair, stands
and is answered by making the check head-relative.

### NEW: the migration rehearsal harness is red today, twelve revisions behind

M4 is right that `scripts/test_migrations_timescale.ps1` is the correct instrument and that rev 1
named a pytest precedent that cannot do the job. It understates the staleness. The harness hard-codes
its expected head:

- `Assert-0022Applied` (`:217-219`): `if ($revision[0] -ne '0022') { throw "Alembic head should be 0022" }`.
- `Assert-0022Reverted` (`:238-240`): expects `downgrade -1` to land on `0021`.

The repository head is `0034_svi_composition_buy_pct`. So the harness throws before it can assert
anything about a new table, and it does so for a reason that predates this work. **That trips the
AGENTS.md STOP condition "a test was already failing before your changes started."** A0 captures it
as a baseline observation and hands the operator the root cause and the exact two-line repair rather
than applying it silently.

### The read path is string-typed end to end, which is the whole of B1

- `_send_reply` (`websocket/server.py:1253-1277`) does `message = json.dumps(reply)` at `:1267`.
- The queued message dataclass is `_QueuedOutboundMessage` with `message: str` (`:194-201`).
- `_send_to_client` (`:629-638`) chooses per client: raw string for JSON clients, or
  `_encode_binary` (`:619-627`), which is `msgpack.packb(json.loads(json_message), ...)`, so the
  msgpack path re-parses the JSON string and bytes can never reach it.
- The drain task owns every send (`:853-884`, comment at `:1268-1271`), so a "separate binary push"
  would still have to travel through that same string-typed queue.

`json.dumps({'frames': [b'BKH2']})` raises `TypeError: Object of type bytes is not JSON
serializable`. No existing action in `_dispatch_history_action` (`:1279`) returns bytes or base64.

The server passes **no** `compression` argument to `websockets.serve` (`:458-470`), so the library
default applies, which enables permessage-deflate. If that holds, deflate recovers most of base64's
33% expansion on the wire and the real cost of base64 is CPU and memory rather than bytes. Confirmed
by one observation at A5 rather than assumed. `max_size=2 * 1024 * 1024` at `:466` bounds **incoming**
messages only, so it does not cap the reply; a Python client using `websockets.connect` does default
to a 1 MiB incoming cap, which the A5 test must raise.

### Other established facts (citations)

- `SNAPSHOT_IMAGE` is ONE message carrying the whole book: MESU6 measured at 1,429 bid / 619 ask
  prices, 20,562 bytes, 0.625 s after subscribe (§36.1-36.4). Routine updates carry at most one level
  per side (§34, §63.3), so a reconstructor handles two shapes on one subject.
- Size 0 is the DELETE encoding on a price level, not an absence (§35.5), implemented at
  `order_book.py:271-274`. Prices arrive as IEEE doubles, so key on integer ticks.
- `OrderBook.replace_mbp_levels` already handles `update_type == 3` correctly: it clears the level
  map and the open batch, then applies the image (`order_book.py:193-206`). C needs no reconstructor
  change for the image itself, only a way to ask for it and a state model around it.
- Back month against front month, not product, explains the two depth data points: GCG7 (back) 17/20
  levels, MESU6 (front) 1,429/1,454 (§66.3). §46.2's cross-product back-month control measured
  `ESZ6` 76/41, `NQZ6` 35/26, `GCG7` 22/16, `GCJ7` 15/11, which refutes a shared upstream cap.
- MESU6's 1,429 levels span prices 1.0 to 14,824.0, about 59,000 ticks at 0.25, on an instrument
  trading near 7,780 (§36.3). A level COUNT over the whole book is not comparable with a 1024-tick
  window around the mid; do not read "1,429 > 1024" as refuting D7.
- §36.6: the far tail is junk (bids resting at 1.0), and the project already carries
  `verified_band_dollars: 50.0` / `distance_clip_dollars: 200.0` in `liquidity/config.py` for exactly
  this. Normalisation is computed inside the visible band, not over the book.
- `OrderBook.get_resting_levels()` (`order_book.py:293-305`) returns `(price, side, size, age_s)` for
  EVERY resting level with no `n_levels` cap. That is A's producer hook;
  `DepthStreamer._build_snapshot` (`websocket/depth_streamer.py:64-103`) goes through
  `get_depth(n_levels)` and is capped.
- `websocket/depth_streamer.py:70-81` is the in-repo precedent for deriving a mid when the BBO is
  missing: BBO mid, else best bid and ask mid, else best bid, else best ask, else `None`.
- `_retention_policy_targets` (`main.py:1086-1106`) is a plain list of `(schema, table, days)` read by
  `reconcile_retention_policies` (`main.py:1109-1156`), which creates a policy when one is absent
  (`:1134-1146`). It is called from exactly one place, `retention_reconcile_scheduled` (`:4277`),
  registered as a **weekly** cron at `:4305-4311`, `day_of_week="sun", hour=2, minute=15`. There is
  no startup call.
- `Settings` (`config.py:506-554`) has no env prefix, so a field `book_reseed_enabled` reads
  `BOOK_RESEED_ENABLED`. `HeatmapSettings` (`config.py:638-660`) does declare
  `env_prefix: "HEATMAP_"` for the liquidity-heatmap indicator, and its field list is entirely
  indicator tunables, so nothing collides today.
- `db_growth_warn_gb_per_day: float = 2.0` (`config.py:551`) is compared against a gauge computed in
  **GiB**: `growth_gb_per_day = (bytes_delta / float(1024**3)) * (86400.0 / elapsed_seconds)`
  (`monitoring/service.py:707-710`), with the threshold registered at `:281-288`.
  `_HYPERTABLE_SIZE_TABLES` (`:232-241`) currently holds 8 tables and does not include this one.
- `BatchWriter` (`recorder/batch_writer.py`) is generic and table-keyed: `_TABLES` at `:76`, a
  non-blocking `add(table_key, row)` at `:192` with a loss callback, and the #156 retry in
  `flush_once` at `:257`. It already ends in `else: stmt = stmt.on_conflict_do_nothing()`
  (`:437-438`), so a new table needs no branch. It is constructed only under
  `postgres_ready and feed_mode == NATS and recorder_enabled` (`main.py:1850-1861`).
- The WebSocket server has request and response already: `_handle_client_message` (`server.py:1126`)
  reads `action` and `reqId`, rejects unauthenticated at `:1146`, and routes keyed actions through
  `_dispatch_history_action` (`:1279`) with `BadRequestError` and `_UnknownAction` handled.
- Latest alembic revision is `0034_svi_composition_buy_pct.py`, so the new one is `0035`.
  `alembic upgrade head` is not run by the application; it lives in `scripts/setup_db.py` and
  `scripts/deploy.ps1`, and `deploy.ps1` is a blocked probe.
- `core/models.py:389-396` (`MbpSnapshotModel`) is the style to match: composite primary key on `ts`
  plus identifiers, no surrogate id. `alembic/versions/0016_retention_honesty_compression.py` is the
  precedent for a compression policy.
- `products/registry.py:57-71` exposes `get_product_for_symbol(symbol)`, longest-root-prefix match,
  raising a loud `KeyError` when nothing matches. GC's `tick_size` is 0.10 (`products/gc.py:36`); ES
  and NQ are both 0.25 (`es.py:62`, `nq.py:60`).
- `_futures_symbol_in_scope` (`recorder/capture.py:135-144`) is `symbol.startswith(self._instrument_root)`
  and excludes MES/MNQ by the `M` prefix, **but `:142-143` is `if not self._instrument_root: return
  True`**, so a blank root disables the filter entirely. Pre-flight must confirm a non-blank root
  before any probe subscribe.
- The C# baseline is captured and clean, which closes m12's bridge half: `dotnet build` gives 0
  warnings and 0 errors, `dotnet test` gives **211 passed, 0 failed, 0 skipped**, run in
  `mcr.microsoft.com/dotnet/sdk:8.0` because this host has the runtime but no SDK
  (`dotnet --list-sdks` returns nothing).

### Ruled out, with reasons

- **Flipping `recorder_mbp_enabled`.** §65.3: rows are single-level deltas (2,045 stored rows, every
  one exactly one level on one side), and `capture.py:236-240` buckets by
  `int(ts) // mbp_sample_seconds` keeping the LAST row per bucket, which at 55 msg/s on NQ discards
  54 of 55. The stored tape holds 1,054 END and 991 SOLO and zero BEGIN/MIDDLE, which is the discard
  visible in the archive. Last-write-wins is right for snapshots and catastrophic for deltas.
- **A Rithmic "request snapshot" template.** Does not exist.
  `Proto/request_market_data_update.proto:32-35` and `Proto/request_depth_by_order_updates.proto:10-13`
  each define `enum Request { SUBSCRIBE = 1; UNSUBSCRIBE = 2; }` and nothing else. The subscription
  lifecycle is the only lever.
- **Re-sending a subscribe while the subscription is live.** Refuted by measurement: §46.3's
  21:05:40Z log line shows the bridge DID send a genuine subscribe frame for GCG7 while Rithmic still
  held the stream, and Rithmic answered with no image.
- **Driving C from the existing `unsubscribe` plus `subscribe` commands.** Rejected because
  `CommandListener.cs:98` and `:107` cycle `_liveBars`, the HISTORY_PLANT live-bar client. The memory
  note `HISTORY_PLANT allows ONE session, not two` records 15 of 18 live-bar forced logouts within
  10 ms of a competing login, costing 2 to 6 RTH minutes each. The `unsubscribe` branch also drops
  MBO, which the `subscribe` branch only restores when `data_types` carries `"mbo"`.
- **Putting the reseed on `CommandListener` with an injected `LiveBarClient` double** (rev 1's C1).
  Refuted by the compiler: the type is sealed with no virtual members and no interface.
- **Extracting an `ILiveBarClient` interface, or unsealing `LiveBarClient`, to make that double
  possible.** Both are live-path changes to the HISTORY_PLANT client for a test-only benefit, and
  C-D1's route removes the need for either.
- **Carrying sum plus count in the tier frames** (B5 option 1). Exact, and it would let the
  composition test stand, but it doubles the row width, and B1 has already found that the payload
  cannot traverse the reply path at its current width. Operator ruling, recorded in
  `tasks/operator-rulings.md`.
- **Rounding half-up in the tier rollup** (B5 option 2). Reduces the failure rate without
  eliminating it, which leaves a test asserting something false, just less often. Operator ruling.
- **Deleting C-D4 and making the C2 gate unconditional** (B7 option 2). The council called it the
  honest choice; the operator ruled for the command field instead, because a STOP gate whose escape
  hatch cannot be executed is a gate that gets argued past under pressure.
- **Timescale continuous aggregates for the tier rollup.** See A-D6 for the rationale that actually
  holds. Rev 1's stated reason ("a continuous aggregate cannot aggregate a packed bytea") was wrong
  as an impossibility claim and is withdrawn.
- **Removing `mbp_snapshots` and `recorder_mbp_enabled` as part of this work.** "Replace, do not
  accumulate" binds on a path THIS change supersedes. A's column store is a different table with a
  different producer, and the MBP recorder is pre-existing code this work does not touch, which is
  squarely the AGENTS.md carve-out. It is also not dead: it is a working recorder behind a false flag
  with 2,045 archived rows, and dropping a hypertable is an irreversible data operation. Left alone
  and surfaced as a separate operator decision. See A-D22.
- **Repairing the migration harness's stale head as part of A3** (gate 2 BL3's implicit assumption).
  It is a pre-existing red test, which is an AGENTS.md STOP condition by name. A3 step 5 states the
  repair completely, so the operator's decision is one word, and the repair is not written until it
  arrives. Rev 3 also does not adopt rev 2's two-literal version of that repair, because it goes
  stale again at 0036.
- **Inventing a `symbol_id` mapping** (gate 2 M4). The field has no producer anywhere in `src/`. A
  mapping invented here would be a second registry competing with whatever POC D6 eventually
  defines, and the only thing this plan needs from the field is that its bytes are deterministic.
  Written 0, always.
- **A checkpoint for the tier accumulators** (gate 2 m7's tempting fix). It is a second persistence
  path for at most 256 seconds of one column, on a store that §65.5 already calls gap-tolerant and
  idempotent (`docs/heatmap-feasibility.md:6500`). The loss is now visible through `source_count`
  and PARTIAL, which is the property that mattered.
- **Gating the sampler on market hours to satisfy the weekend criterion.** It would guarantee a
  clean-looking archive by refusing to record what actually happens at a session close, which is the
  one thing success criterion 8 exists to find out. Measure first; `age_s` is already available on
  every level (`feeds/rithmic/order_book.py:293-305`) if a filter turns out to be needed.
- **A blanket OR for the coarse-tier seed bits** (gate 2 open question 2). It is the obvious rule and
  it is wrong for bit1: under A-D19 an UNSEEDED frame means the levels came from a book that was
  never seeded, and one seeded source in a 256-second window makes that false. A-D25 rules per bit
  instead.

### Findings established by the rev 3 pass, with citations

- **`Assert-0016Objects` already asserts a per-table retention policy with an exact interval**, at
  `scripts/test_migrations_timescale.ps1:86-94`. This refutes half of gate 2 BL3. `$expectedHypertables`
  at `:33-43` holds nine tables, not eight.
- **`_retention_policy_targets` has eleven rows today** and uses
  `int(getattr(settings, "retention_X_days", DEFAULT))` throughout (`main.py:1086-1106`), so the
  `getattr` default means a target row works even before its `Settings` field lands. That is a
  convenience, not a licence: A-D20 still creates all three fields in one step, because `extra:
  "ignore"` at `config.py:554` would otherwise hide a typo in the env var name.
- **`0013_data_repository.py:105-129` is the correct compression precedent for a NEW table**, not
  `0016`. `_enable_compression(table, segmentby, compress_after)` does the `ALTER TABLE ... SET
  (timescaledb.compress, timescaledb.compress_segmentby = ...)` and then `add_compression_policy`.
  `_make_hypertable` there takes no `create_default_indexes` argument, so A3 step 8 passes it
  directly rather than through that helper.
- **`scripts/deploy.ps1:477-559` migrates from the freshly built image, before any recreate.** Build
  at `:482`, tag at `:491-496`, the migration gate with its own comment at `:498-509`,
  `run --rm --no-deps booksmart alembic upgrade head` at `:544`, then `up -d` on all services at
  `:556`. Any deploy order a plan writes has to be this one.
- **`get_bars` in `_dispatch_history_action` (`websocket/server.py:1279-1338`) is the in-repo
  precedent for a paged history action**, clamping with `max(1, min(int(msg.get("limit", 1500)), 5000))`
  and letting a `before` cursor win over `end`. A-D24 follows its shape on purpose.
- **`tests/monitoring/` does not exist**, so A3 step 4 creates it. `src/booksmart/heatmap/` does not
  exist either, and `rg 'symbol_id'` and `rg 'HEAT_COLUMN'` over `src/` both return nothing.
- **§65.5 specifies 4 bytes per level** (`docs/heatmap-feasibility.md:6639`), "an int16 price offset
  plus a uint16 size". So rev 2's 4-byte entry restored the measurement record and rev 1's 6-byte
  entry was the departure from it. BKH2 packs the side into bit 15 of the offset rather than using a
  signed offset, which is the same width with a wider addressable band.
- **§45's MBO/MBP dict collision is FIXED, not open** (`docs/heatmap-feasibility.md:4927` and its
  resolution at `:5218-5267`, shipped in `ca993d8`). The rule is "MBO never writes a book that has
  an MBP source", via `_has_mbp_source`, sticky across `clear()` (`feeds/rithmic/order_book.py:61-62`).
  This matters to Part A twice: what the sampler reads out of `OrderBook` on a live MBP feed is not
  corrupted, and `FEED_MODE=synthetic` still builds a book because the synthetic and replay feeds
  emit only `OrderBookEvent`. The AGENTS.md STOP condition that section triggered is discharged.
- **§60's feared 5.8x `scale_ref` swing does not reproduce**, at the open or overnight
  (`docs/heatmap-feasibility.md:6415` and `:6777`). Whole-run maxima are 1.84x and 2.14x on NQ and
  5.12x then 1.95x on GC, and on §60's own rolling-240 s metric the worst is 1.43x on NQ and 1.95x
  on GC. **Do not carry the "GC is the fast one" framing**: §67 measured the per-product ordering
  inverting at the open.
- **§63.4's MESU6 snapshot reached 1,429 simultaneous live levels** (`docs/heatmap-feasibility.md:6388-6403`),
  which is above `row_count = 1024` and below the POC's `texRows = 2048`. That is not a refutation of
  the band, because the band is a price-scoped clip around mid rather than the whole book, and it is
  the reason A-D8 has to be stated as a clip with a counted drop rather than as a claim about depth.
- **§61.4 is the strongest argument for Part A that exists and neither council leg cited it**
  (`docs/heatmap-feasibility.md:6208-6231`). The finest chart timeframe is 60 s
  (`frontend/src/features/chart/aggregate.ts:19`) and the live ring is 120 s, so the heatmap's entire
  history is two candles wide, and §61.4 calls the span mismatch "the blocking half of F12". A
  persisted column store is one of the three answers it lists, and the only one that does not require
  changing the chart.
- **§62.2 confirms the re-seed lever's precondition is satisfied in the RUNNING bridge**
  (`docs/heatmap-feasibility.md:6263-6288`): `cef154e` and `c935b0b` both predate the image build of
  2026-08-14T05:55:00Z, and the container was created from that image at 08:26:50Z. So this is not
  the config-ships-on-restart case; the code is genuinely in the process. What C2 costs is unchanged
  and is an operator decision: a working unsubscribe drops the product's trade and BBO feed for the
  0.6 s to 23.6 s seed latency the study measured, on a live product.

---

# PART C: the re-seed lever

## C. Goal and success criteria

**Goal.** After a Python-only restart, and after a market reopen, the reconstructed `OrderBook` holds
the whole resting book within seconds instead of starting empty and learning a price level only when
something at that level changes.

**Done and verified means all five:**

1. A `reseed` action exists on `rithmic.command` and is implemented as
   `SubscriptionManager.ReseedMarketData`, which cycles ONLY the market-data subscription, never
   mentions `_liveBars` or MBO, and never mutates `_desiredFutures`. Covered by xUnit tests that fail
   if the frame sequence changes or if `_desiredFutures` moves.
2. The deciding measurement has been run and recorded in `docs/heatmap-feasibility.md`: after a
   genuine unsubscribe carrying `update_bits`, does a following subscribe produce a second
   `SNAPSHOT_IMAGE` on the same Rithmic session? Recorded either way.
3. On a live product restart, the bridge log shows `rithmic.reseed_market_data` and the product log
   shows `book.reseed_seeded` with the snapshot geometry, and `OrderBook.level_count()` goes from
   near 0 to its steady-state count within the timeout. (The listener also logs
   `nats.command_reseed`; both strings are named so a criterion cannot be written against a string
   the code does not emit, which is m1.)
4. **The control passes:** the same restart on a second product with `BOOK_RESEED_ENABLED=false`
   leaves the book near-empty for the same window. Without this the fix and a coincidental busy tape
   are indistinguishable.
5. The seed state is a three-state function of the current condition, not a latch: a routine reopen
   reaches `SEEDED`, and each of the five implemented triggers moves it out of `SEEDED` under its own
   test.

## C. Decisions

| # | Decision | Rationale |
|---|---|---|
| C-D1 | **The reseed is `SubscriptionManager.ReseedMarketData(symbol, exchange, delayMs, ct)`.** `CommandListener` gains a `case "reseed":` whose body is one call to it and nothing else. | B6: `LiveBarClient` is sealed with no virtual members and no interface, so the double rev 1's test needed cannot be constructed, and `DispatchCommand` is private. `SubscriptionManager` is the bridge's one test seam (`SubscriptionManagerTests.cs:25-33` drives it through a capturing `sendFrame`). Putting the sequence there makes C-D3 structural instead of asserted, and it needs no change to `LiveBarClient`. |
| C-D2 | **`ReseedMarketData` never touches `_desiredFutures` or `_desiredMbo`.** It removes the key from `_activeSubscriptions` only if present, sends UNSUBSCRIBE, waits `delayMs`, sends SUBSCRIBE, and re-adds the key. On a symbol the bridge does not hold it sends SUBSCRIBE only. | M10: `UnsubscribeMarketData` removes the key from `_desiredFutures` at `:193` and `SendOrRollbackAsync` restores only `_activeSubscriptions` at `:209`, so a send that throws mid-reseed would strand a live production symbol out of the reconnect replay and take that product dark. The class's own docstring at `:92-96` explains why that asymmetry is right for a real unsubscribe: it records the *intent* to unsubscribe. A reseed has no such intent; the desired state is unchanged throughout, so the correct code says so. |
| C-D3 | **The reseed does not touch MBO and does not call `_liveBars`.** | MBO is a separate Rithmic subscription (template 117) and does not carry the book image; `_has_mbp_source` (`order_book.py:49`) already stops MBO writing the level view on a live feed. Under C-D1 this is guaranteed by construction, because `SubscriptionManager` holds no reference to `LiveBarClient` at all. |
| C-D4 | **The delay between the two frames is a command field, `cmd.DelayMs`, defaulted to 0.** JSON name `delay_ms`, on `BridgeCommand` (`CommandListener.cs:548-574`). | Operator ruling, B7. The gap sits between two sends inside one bridge-side action, so nothing on the probe side can insert it; without the field, C2's own escape hatch needs a second C# change, an image rebuild and a redeploy that the plan never scheduled. About four lines, in a file C1 is already opening. The rejected option was deleting C-D4 and making the gate unconditional. |
| C-D5 | The bridge action is deployed **before** the deciding measurement, and is inert until something publishes `reseed`. | It lets the measurement run through the exact mechanism that will ship, with none of the `_liveBars` collateral a raw unsubscribe carries. |
| C-D6 | **C2 runs on a proxy front month** (`MESU6:CME` or `MNQU6:CME`) and uses `reseed` for BOTH legs, never a plain `subscribe`. | `capture.py:135-144` excludes MES and MNQ from the ES and NQ recorders by the `M` prefix, and §35.6(a) established that nothing in the product pipeline consumes a foreign symbol's subjects. Using `reseed` for the first leg answers M11: `CommandListener.cs:98` would otherwise call `_liveBars?.OnSubscribe` on the shared HISTORY_PLANT socket during a measurement whose whole purpose is to be non-invasive. The teardown `unsubscribe` is then safe too, because `LiveBarClient.OnUnsubscribe` only sends when `_tracked.Remove` returns true (`LiveBarClient.cs:234-242`) and the symbol was never tracked. |
| C-D7 | **`OrderBook` carries POC D10's three-state seed model, not a float.** Fields `_seeded: bool`, `_unseeded_since: float \| None`, `_seed_generation: int`; methods `is_seeded()`, `seed_state(now_mono)` returning `SEEDED` / `UNSEEDED` / `UNCONFIRMED`, and `mark_unseeded()`. `_seeded` is set True only in the `_MBP_SNAPSHOT` branch (`order_book.py:193-206`). | B3 and M8. `docs/heatmap-poc-plan.md:558-584` is binding on this plan and defines three states with distinct flag bits and distinct render rules; a single `seconds_since_snapshot()` float cannot express three states, and rev 1's single reset site left five triggers unpinned. Both C (should I reseed?) and A (what flag does this column carry?) read this, so it has to be right once rather than approximately right twice. |
| C-D8 | **Five of POC D10's six triggers are implemented here**, each with its own test: (1) `_MBP_CLEAR` and (2) `_MBP_NO_BOOK` inside the branch at `order_book.py:185-191`; (3) `OrderBook.clear()` at `:154-165`; (4) `NatsFeed.subscribe()` at `nats_feed.py:324` **and** `_handle_bridge_restart` at `:773`, which bypasses it; (6) the roll, from `_on_instrument_change` (`main.py:2195`). **Trigger 5, the connection generation, is NOT implemented here.** | Triggers 1 to 4 and 6 are pure Python. Trigger 5 requires a new `[Key(25)] ConnectionGeneration` on the bridge's `NormalizedTick` DTO, which POC D10 already books as its own operator decision 7 and which is a live wire-format change between the bridge and every Python consumer. Taking it silently here would be scope this plan was not given. **The exposure is stated rather than hidden:** without trigger 5, a bridge-internal Rithmic reconnect leaves the book stamped `SEEDED` on stale contents until the fresh subscribe's image arrives, which §22.2 measures at about 0.79 s and §44.1 bounds at 23.6 s. That is seconds of a wrongly-flagged column, not the unbounded case, and only while `ResubscribeFuturesAsync` does produce an image; whether it does is exactly what C2 tests. |
| C-D9 | **The reseed cannot fire until the feed drain is live.** `process_feed` sets an `asyncio.Event` as its first statement; `ensure_book_seeded` awaits that event, THEN waits `book_reseed_wait_seconds`, then checks `seed_state`. One attempt, never retried. | B2. The 5 s wait started at `main.py:5518` cannot observe a seeded book because nothing drains the queue until `:6090`, up to 120 s later (`seed_timeout_seconds` is 120 at `config.py:533`), so rev 1's conditional degenerated to "always reseed" while its text said the opposite. Anchoring on the drain rather than on `create_task` is what makes it correct on **both** call sites of `connect_market_feeds`, `:5702` at startup and `:5617` on a market reopen, where the drain is already live. It also removes the council's open question 2: with the drain running, the reseed's own image is consumed as it arrives rather than sitting in a 50,000-slot queue that could evict it. |
| C-D10 | The reseed lives in its own module, `src/booksmart/feeds/book_reseed.py`, exposing one coroutine. | New concern, own module, per the AGENTS.md design principles. It is not a `NatsFeed` responsibility and it is not a `main.py` responsibility. |
| C-D11 | Three settings only: `book_reseed_enabled` (default `True`), `book_reseed_wait_seconds` (default `5.0`), `book_reseed_timeout_seconds` (default `30.0`). | The flag is the operator's off switch for a live-path behaviour without a code change. The two timings are different quantities: 5 s comfortably exceeds the 0.625 s natural seed latency (§36.4), 30 s covers the measured 23.6 s worst case (§62.2) and matches POC D10's `seed_wait_ms = 30_000`. |
| C-D12 | On success the handler logs the full snapshot geometry: bid and ask level counts, min and max price, and the count of levels within +/-512 ticks of the mid. It also logs `_dropped_from_queue_by_type["mbp"]` and `_deserialize_drops_by_type["mbp"]` at the moment it fires. | The geometry is what makes C measure D7 for free on the real products, on every restart. The two counters are the council's open question 2 answered by observation rather than by a probe: if startup pressure ever did evict MBP events, the first live run says so. |
| C-D13 | No reseed on roll and none on bridge restart. | A roll subscribes a symbol the connection has never held, and a bridge restart clears `_activeSubscriptions` wholesale; both already produce a genuine fresh subscribe. Adding a reseed there would be a second, redundant interruption. Note this is about the *reseed*; both events DO move the seed state, per C-D8. |

### Does building C measure D7 for free? Partly, and the distinction matters

**Refuted for the C2 probe.** C2 runs on `MESU6`/`MNQU6`. Its snapshot geometry describes a micro
contract, not `GCZ6`/`ESU6`/`NQU6`, and §66.3 established that snapshot depth tracks the contract
rather than the product. So C2 yields no D7 evidence for the products.

**Confirmed for C3, the production rollout.** Once the reseed is live, every Python restart on a
product produces exactly the message D7 needs: a full-book image on the actual front month. C-D12
makes the handler log its geometry, so D7 is answered by the first successful restart of each product
and re-answered on every restart afterwards, at no extra cost and with no probe.

**What that harvest now settles, given §64.** It is no longer "is the in-band count knowable at all",
because §64 measured 203.0 on NQ and 192.3 on GC. It is "how much higher is the count on a **seeded**
book", because §64's probe was unseeded and therefore a lower bound. A4's sizing is safe at the
measured value and the harvest is what converts that from a lower bound into a number.

## C. Steps

Every phase: red test committed alone first, then the code. **All C phases touch the live
market-data path: implement at `xhigh` and review with `opus-reviewer`, not `opus-phase-reviewer`.**

### C0. Baseline, before anything is edited (m12)

1. **Record the pre-change baselines and the SHA.** `git rev-parse HEAD`; `PYTHONPATH=src python -m
   pytest tests -q` (record passed/failed/skipped counts); `python -m ruff check src scripts tests`.
   The C# half is already captured and clean: `dotnet build` 0 warnings 0 errors, `dotnet test`
   **211 passed, 0 failed, 0 skipped**, run in `mcr.microsoft.com/dotnet/sdk:8.0` because this host
   has no SDK.
   → verify: the three numbers and the SHA are written into this file's working notes before C1
   starts. **If anything is already red, STOP and hand it to the operator**; that is the AGENTS.md
   STOP condition, and it cannot be evaluated without this step.

### C1. Bridge `reseed` (inert on arrival)

2. **Red test, committed alone.** `services/rithmic-bridge/tests/BookSmart.Tests/SubscriptionManagerTests.cs`,
   using the existing capturing `sendFrame` seam:
   - `Reseed_OnActiveSymbol_SendsUnsubscribeThenSubscribe_WithUpdateBits`: pre-seed with
     `SubscribeMarketData`, clear the recorded frames, call `ReseedMarketData`. Assert exactly two
     frames, both template 100, first `Request.Unsubscribe`, second `Request.Subscribe`, both with
     `UpdateBits == 7`, and no template 117 frame.
   - `Reseed_LeavesDesiredFuturesIntact`: after a reseed, a `ClearAll()` followed by
     `ResubscribeFuturesAsync` still re-sends the symbol. This is M10's guard and it is the one that
     protects a live product from going dark.
   - `Reseed_OnUnknownSymbol_SendsOnlySubscribe`: one SUBSCRIBE frame and nothing else.
   - `Reseed_WithDelayMs_StillSendsBothFramesInOrder`: `delayMs = 50`, both frames, correct order.
   → verify: `dotnet test services/rithmic-bridge` fails to compile on the missing method, then fails
   on the assertions once the signature exists.
   **Mutations that kill them:** call `UnsubscribeMarketData` instead of the private sequence, and
   `Reseed_LeavesDesiredFuturesIntact` fails; drop the `wasActive` guard, and the unknown-symbol test
   fails; swap the frame order, and the first test fails.
3. **Code, bridge.** `ReseedMarketData(string symbol, string exchange, int delayMs, CancellationToken
   ct)` on `SubscriptionManager`, next to `UnsubscribeMarketData` (`:187`), logging
   `rithmic.reseed_market_data` with symbol, exchange and `UpdateBits`. Add
   `[JsonPropertyName("delay_ms")] public int DelayMs { get; set; }` to `BridgeCommand` (`:548-574`).
   Add `case "reseed":` to `DispatchCommand` (`:88-176`), guarded on non-empty `cmd.Symbol` and
   `cmd.Exchange`, logging `nats.command_reseed`, whose body is one call and no `_liveBars` token.
   → verify: `dotnet build services/rithmic-bridge && dotnet test services/rithmic-bridge` green, and
   the count is 211 plus the four new tests.
4. **Deploy.** Bridge image rebuild plus `docker compose up -d rithmic-bridge` (recreate, not
   restart: this is code, not the `./config` bind mount).
   → verify: `docker inspect booksmart-rithmic-bridge-1 --format '{{.Created}}'` postdates the
   commit; `docker compose logs --tail 200 rithmic-bridge` shows a clean start and
   `rithmic.status connected=true`; **and tick flow resumed on all three products** (m11), confirmed
   from each product container's log rather than from the bridge's, because "the bridge is up" and
   "the desk is not dark" are different observations and this repo has already lost 5h11m to the
   difference (`nats_feed.py:763`). Recovery itself is automatic (`nats_feed.py:773-812`).

### C2. The deciding measurement (STOP GATE)

5. **Pre-flight, and it is not optional.** Confirm each running product container has a non-blank
   `instrument_root`, because `capture.py:142-143` disables the scope filter when it is empty. Read
   it from the running config, not from source.
   → verify: the ES and NQ containers report roots `ES` and `NQ`; `"MESU6".startswith("ES")` is
   `False`, so the probe symbol cannot reach `public.trades` or `public.bbo_quotes`. If the root is
   blank, STOP and hand it to the operator rather than picking another symbol.
6. **Probe** (host-side script under `scripts/`, so no image rebuild; `scripts/` is not copied into
   the image). Model it on `scripts/probe_mbp_snapshot_depth.py`, which already aborts if the symbol
   is live and unsubscribes in a `finally`. Sequence: listen on `rithmic.mbp.MESU6.CME` → publish
   **`reseed`** (not `subscribe`, per C-D6 and M11) → record image #1 and its geometry → publish
   `reseed` again → record whether image #2 arrives inside 30 s → publish `unsubscribe` in a
   `finally`.
   → verify: image #1 arrives, which is the positive control that the mechanism and the connection
   are healthy. The deciding datum is image #2, present or absent.
7. **Record the result in `docs/heatmap-feasibility.md` as a new section, either way.** Confirm the
   `!docs/heatmap-feasibility.md` line is in `.gitignore` first, because `docs/` is ignored.
   → verify: `git status` shows the file tracked and modified.

   **GATE.** If image #2 is absent with `delay_ms = 0`, re-run once with `delay_ms = 500` (C-D4;
   this is now executable without a rebuild, which is the whole point of B7's ruling). If it is still
   absent, **STOP**: Rithmic withholds the image per session, C cannot work as specified, and the
   operator decides between abandoning C and asking Rithmic. Do not proceed to C3.

   **What Part A does if the gate fails.** A still proceeds. Its honest caveat is that a column
   persisted in the first minutes after a Python restart is an under-filled book, and C-D7's
   three-state model is exactly what expresses that: those columns carry `UNSEEDED` or `UNCONFIRMED`
   and the renderer can refuse to draw them. A does not become wrong without C; it becomes less
   complete, and it says so per column.

### C3. Python side, live rollout

8. **Red test, committed alone.** `tests/feeds/rithmic/test_order_book_seeded.py`, beside its
   siblings `test_order_book_mbp.py` and `test_order_book_mbo.py` (m3). One test per trigger plus one
   per state:
   - `test_snapshot_marks_seeded` (update_type 3 → `SEEDED`).
   - `test_delta_does_not_mark_seeded` (update_type 7 on a fresh book stays out of `SEEDED`).
   - `test_mbp_clear_unseeds`, `test_mbp_no_book_unseeds` (update_type 1 and 2), which is the leg
     rev 1 missed entirely because the branch at `:185-191` returns without calling `clear()`.
   - `test_clear_unseeds`.
   - `test_mark_unseeded_is_explicit` (the hook triggers 4 and 6 call).
   - `test_state_escalates_to_unconfirmed_after_wait` and
     `test_state_returns_to_seeded_on_next_snapshot`, which pins that `UNCONFIRMED` is not an
     absorbing state.
   → verify: red, no such attribute.
   **Mutations:** move the assignment out of the `_MBP_SNAPSHOT` branch and
   `test_delta_does_not_mark_seeded` fails; implement the reset only in `clear()` and both
   `_MBP_CLEAR` tests fail; make `UNCONFIRMED` a latch and the return-to-`SEEDED` test fails.
9. **Code.** The C-D7 fields and methods on `OrderBook` (`order_book.py:36-49`, `:154-165`,
   `:185-191`, `:193-206`), and `mark_unseeded()` calls at the two Python trigger sites:
   `NatsFeed.subscribe` (`nats_feed.py:324`) and `_handle_bridge_restart` (`:773`), and
   `_on_instrument_change` (`main.py:2195`) for the roll.
   → verify: `PYTHONPATH=src python -m pytest tests/feeds -q` green.
10. **Red test, committed alone.** `tests/feeds/test_book_reseed.py`, against a fake feed that records
    published commands and a fake drain-live event:
    - `test_wait_does_not_start_until_drain_is_live` (the event is never set → no command is ever
      published, even after several times the wait). **This is B2's guard and it is the one that
      matters**; no unit test of `ensure_book_seeded` written without it can catch the ordering bug.
    - `test_no_reseed_when_book_seeded_within_wait` (zero commands).
    - `test_reseed_published_when_book_unseeded` (exactly one command, `action == "reseed"`, right
      symbol and exchange, `delay_ms == 0`, on `rithmic.command`).
    - `test_reseed_attempted_once` (the snapshot never arrives → still exactly one command).
    - `test_disabled_publishes_nothing`.
    → verify: red, no such module.
    **Mutations:** await the event after the sleep instead of before, and test 1 fails; drop the
    seeded check, and test 2 fails; change the action string, and test 3 fails; wrap the publish in
    a retry, and test 4 fails; ignore the flag, and test 5 fails.
11. **Code.** `src/booksmart/feeds/book_reseed.py` with one coroutine
    `ensure_book_seeded(nats_client, order_book, symbol, exchange, *, drain_live, wait_s, timeout_s)`.
    Three fields on `Settings` (`config.py:525-551`, beside the recorder block). Set the drain-live
    `asyncio.Event` as the first statement of `process_feed` (`main.py:5883`). Call
    `ensure_book_seeded` from `connect_market_feeds` (`:5509`) as a held fire-and-forget task so
    startup is not blocked, which makes both call sites (`:5702` and `:5617`) correct with one call.
    Log `book.reseed_skipped_seeded`, `book.reseed_requested` (with C-D12's queue counters),
    `book.reseed_seeded` (with C-D12's geometry) or `book.reseed_timeout`.
    → verify: full suite `PYTHONPATH=src python -m pytest tests -q` and
    `python -m ruff check src scripts tests` green, against C0's baseline numbers.
12. **Deploy one product first.** Product image rebuild plus `docker compose up -d <one product>`.
    → verify (success criterion 3): `book.reseed_requested` then `book.reseed_seeded` in the product
    log, and the level count rising from near 0 to steady state inside the timeout.
13. **Run the control** (success criterion 4). Restart a second product with
    `BOOK_RESEED_ENABLED=false` and confirm its book stays near-empty over the same window, then
    restart it again with the flag on and confirm it seeds.
    → verify: the two runs differ in the expected direction. If both seed, the reseed is not what
    seeded them and the finding is not established.
14. **Harvest D7.** Copy the logged geometry for all three products into
    `docs/heatmap-feasibility.md` and into `docs/market-dynamics-ledger.md`, stated against §64's
    unseeded measurement so the comparison is explicit.
    → verify: both files updated and tracked before A4 ships.

### `.env` snippet for the operator (never written from code)

```
# Book re-seed lever (C). Default is on; set false to disable without a rebuild.
# Requires `docker compose up -d <service>` to recreate the container, since .env
# is read at compose time and is not a bind mount.
BOOK_RESEED_ENABLED=true
BOOK_RESEED_WAIT_SECONDS=5.0
BOOK_RESEED_TIMEOUT_SECONDS=30.0
```

## C. Risks and escalation

- **`xhigh` required for every C phase**, with `opus-reviewer`. C1 and C3 both change the live
  market-data subscription path; a defect there takes a product dark, which is the 5h11m failure
  mode already in this repo's history.
- **C may simply not work.** C2 is a hard STOP gate, not a checkpoint. B7's ruling makes its escape
  hatch executable, so the gate can now actually be evaluated rather than argued past.
- **The reseed interrupts a live feed for 0.6 to 23.6 s** on the product being restarted. It fires
  only when the drain is live and the book is not seeded, so on a normal restart that is a window
  the product is already inside; but it makes the system more active on the live path, which the
  standing "no shadow launch" ruling says must be flagged before it ships. Flagged.
- **Trigger 5 is deliberately absent** (C-D8), so a bridge-internal Rithmic reconnect leaves the book
  flagged `SEEDED` on stale contents for the seed latency. Quantified above. Closing it needs POC
  operator decision 7 and a bridge DTO change, and it is not in this plan's scope.
- **The window between the two frames.** Between the UNSUBSCRIBE and the SUBSCRIBE the symbol is
  absent from `_activeSubscriptions`. Under C-D2 it is NOT absent from `_desiredFutures`, so a
  reconnect landing exactly there is replayed correctly, which is strictly better than rev 1's design
  and is what M10 asked for. Accepted, recorded.
- **Bridge image rebuild required (C1) and product image rebuild required (C3).** No migration.
- **The `capture.py` scoping defect (§66.1) is NOT fixed by this plan and must not be made worse.**
  C2's probe is safe only because of the `M`-prefix accident and the blank-root pre-flight.
- **Residual gap in C2's method, stated honestly.** The proxy symbol is subscribed for seconds; the
  products are subscribed for hours. If Rithmic's willingness to re-image depends on subscription age
  rather than on session history, C2 would pass and C3 would fail. C3's own verification catches
  that, and step 13's control is what distinguishes it from a coincidence.

---

# PART A: the persisted column store

**Rev 3 edits rev 2's Part A rather than rewriting it again.** Gate 2's own verdict says every piece
of arithmetic in rev 2 reconciles to the digit on every check either leg ran, and what it lacked was
a pass against rev 1 as a whole. So rev 3 keeps rev 2's text wherever gate 2 verified it, restores
the nine things rev 1 had and rev 2 lost, and answers each of the 34 findings at the decision or
step it belongs to. The verdict table near the top of this document is the index into rev 1; the
gate 2 finding map is the index into the review. Where a rev 2 decision changed, the row says so.

**Numbers in this part are cited to `docs/heatmap-feasibility.md` wherever one exists**, because that
document is the measurement record and a number quoted secondhand through a plan or a review is not
evidence. Section references are given as `§n` with the line, for example §64 at `:6415`.

## A. Goal and success criteria

**Goal.** The reconstructed order book is sampled on a clock, packed into a column, and written to
Postgres, so that a chart opened at the weekend can draw the last 3 days of liquidity. The store
extends to 7 days or more by changing one retention number, not by a rewrite. Level-of-detail tiers
exist because 3 days at the live cadence is undrawable at any real pixel budget.

**Done and verified means all eight:**

1. **Retention and compression exist on the table and are asserted, not inspected.** After migration
   0035, `timescaledb_information.jobs` shows a retention job at **7 days** and a compression job on
   `heatmap_columns`. The check is a psql assertion run at deploy. This is B4's fix: rev 1 made this
   criterion checkable only against a weekly Sunday cron, so it would have been marked green by
   reading the code rather than by measuring the database. Seven days, not rev 2's three, restores
   rev 1's default (gate 2 m8): the operator's stated intent is "3 days to start, extends to 7 or
   more", and shipping at 3 means the extension costs a one-week wait at the moment it is exercised.
2. **`scripts/test_migrations_timescale.ps1` passes with `public.heatmap_columns` in its expected
   table list**, including the `downgrade -1` and re-upgrade idempotence legs (M4, m10). This
   criterion cannot be met until the operator rules on the harness's pre-existing red state, which
   A0 surfaces and does not fix.
3. **The sampler emits at the specified rate with no gaps and no duplicates.** With the store on for
   one product, a 60-second window holds exactly 60 tier-0 rows, one per epoch second, and no
   duplicate `(ts, instrument, tier)`. Averaged over a minute the total row rate is 1.332 per second
   per product across all five tiers.
4. **One frame, two decoders, identical output.** A stored frame decodes in Python and in TypeScript
   to the same dense 2048-entry array, pinned by a golden fixture committed once and read by both
   test suites. This is M7's gate: without it a header field written in the wrong endianness passes
   every other test and fails only in a renderer that this plan does not build.
5. **`dropped` reads in the low single digits per column at tier 0 on a live product**, consistent
   with §64's measured out-of-band rate of 1.605% on NQ and 1.397% on GC against this exact band. A
   reading in the hundreds means the band or the mid is wrong; that is a **STOP**, not a tuning
   exercise, because it means the picture is missing liquidity that exists.
6. **The reply traverses the reply path.** `get_heatmap_columns` returns a reply for which
   `json.dumps` does not raise, whose base64 frames decode byte-identically to the stored bytea, and
   which honours both the column cap and the byte cap. This is B1's fix stated as a criterion,
   because B1 is the finding that rev 1's transport could not have satisfied at all.
7. **All three seed states are represented and distinguishable.** A `SEEDED`, an `UNCONFIRMED` and an
   `UNSEEDED` column each carry their own flag bit, and one test per state pins what is stored (M8).
8. **The weekend requirement is verified on a weekend, on the backend.** *Restored from rev 1; rev 2
   dropped it, and it is one of the nine (gate 2 M7).* On the Saturday after A4 ships, with the
   market closed since Friday 21:00Z, a `get_heatmap_columns` request for the trailing 72 hours
   returns columns spanning the whole of Friday's session, and a `dropped` and `level_count` profile
   across the closed period that is **reported rather than asserted**, because nobody knows yet what
   the book does at a session close. Weekend viewing is a hard requirement in the Scope section
   above, so leaving it unverified leaves the requirement unverified.

   **This is the criterion that answers gate 2's open question 1**, whether Rithmic clears the book
   at the session close. It cannot be answered by reading code and it cannot be answered on a
   weekday. There are three possible outcomes and each has a different consequence, so the step
   below records which one occurred rather than asserting one:
   - **The book empties.** Columns across the closed period are header-only or near-empty. Nothing
     to do; the picture is honest.
   - **The book freezes.** Columns repeat Friday's last state for 63 hours, which paints a wall
     that has not existed since Friday. `OrderBook.get_resting_levels()` already returns `age_s`
     per level (`feeds/rithmic/order_book.py:293-305`), so the lever exists: the sampler can drop
     or flag levels above an age threshold. **Do not implement it speculatively.** Measure first.
   - **The sampler stops.** No columns at all across the close. That is the least harmful and it is
     what §52's fact 1 predicts for the daily break: `disconnect_market_feeds` calls
     `reset_market_runtime_state`, which calls `order_book.clear()` (`docs/heatmap-feasibility.md:5622-5631`,
     `main.py:5456`), so twice a day the book is emptied and rebuilt from deltas with no image.

## A. Scope boundary

**A builds:** the sampler, the band and address maths, the BKH2 codec, the table and its migration,
the retention and size gauges, the read action, and a TypeScript decoder plus a fetch helper that
returns dense upload-ready columns.

**A does not build a renderer.** Nothing in this plan draws a pixel. `docs/heatmap-poc-plan.md:126-132`
already rules that this plan builds `src/booksmart/heatmap/` at the paths and with the semantics
D3/D4/D6/D7/D8/D9 specify, and that POC Phase 3 then raises the cadence and adds the live WebSocket
consumer on top of a band, address maths and codec that already exist. That handoff is real and it
is written down on both sides.

**What is not written down on either side is the HISTORY consumer**, which is R1 at the top of this
document and is the one open item. A7 below builds the producing half so that the receiving side is
a mount rather than a build, but until R1 is ruled, A ships as a data capability with no picture.
Rev 1's sentence claiming the weekend requirement "is met when both are in" is **withdrawn**;
against the POC plan's own exclusion text at `:248` ("Live only. No history, no LOD pyramid, no
overlays") and `:1690`, it was not true. Those two line numbers are gate 2's m1: rev 2 cited `:234`
and `:1676`, which are where the same sentences used to be.

**One sampler, one band, one codec.** The reason the boundary is drawn here rather than anywhere else
is that a second sampler is the mistake this plan exists to avoid: two producers of the same texture
drift, and the drift shows up as a picture that is wrong in a way neither side's tests can see.

## A. Decisions

**One table, and this is it** (m2). Rev 1 carried the A decisions twice with divergent content, which
is how a correction lands in one copy only on a tree two sessions share. There is no second table.

| # | Decision | Rationale |
|---|---|---|
| A-D1 | **The sampler is a new module tree, `src/booksmart/heatmap/`**, holding `codec.py`, `sampler.py` and `repository.py`. It runs as one asyncio task per product process at 1 Hz, reads that process's own `OrderBook`, and never runs on the tick path. | `docs/heatmap-poc-plan.md:126-132` rules that this plan builds that directory with D3/D4/D6/D7/D8/D9's semantics at a 1 s base tier, and that POC Phase 3 raises the cadence on top of it. A new concern gets its own module, per the AGENTS.md design principles. Sampling on a clock rather than on the tick path is what makes the column rate a property of the design instead of a property of the tape. |
| A-D2 | **One table, `public.heatmap_columns`**, a Timescale hypertable, primary key `(ts, instrument, tier)`, no surrogate id, one row per emitted column at every tier. Writes go through the existing `BatchWriter.add("heatmap_columns", row)` (`recorder/batch_writer.py:192`), which is non-blocking and already carries a loss callback. | `MbpSnapshotModel` (`core/models.py:389-396`) is the style to match: composite key on `ts` plus identifiers. Putting `tier` in the key is what lets one query serve any zoom without a second table or a second writer. `BatchWriter` is generic and table-keyed (`_TABLES` at `:76`) and already ends in `else: stmt = stmt.on_conflict_do_nothing()` (`:437-438`), so the new table needs no branch in it. Row rate is **1.332 rows per second per product**, not an insert rate; the insert count is a property of the batch flush cadence. Rev 1 stated 1/s in one copy and 4/s in the other, which is m2. |
| A-D3 | **Tier ladder 1 / 4 / 16 / 64 / 256 seconds (tiers 0 to 4), and every bucket boundary is aligned to absolute epoch seconds**, `floor(epoch_s / period) * period`. Never to the data, never to the sampler's start. | Council open question 1. Two clients asking for the same window at different times must get the same buckets, and a sampler stall must leave a hole at a fixed address rather than shifting every later bucket by the length of the stall. Powers of four because the ruled pixel budget is about 162 seconds per pixel at the 3-day zoom (`docs/heatmap-poc-plan.md:121-125`, and the same figure is measured independently at `docs/heatmap-feasibility.md:6500`, §65: 1,600 px over 3 days), so the coarsest tier is about 1.6 px wide and each 4x zoom step moves exactly one tier. |
| A-D4 | **Every tier rolls from tier 0, not from the tier below.** The composition claim is dropped and the test that asserted it is not written. | **Operator ruling on B5**, recorded in `tasks/operator-rulings.md`. Exhaustive enumeration over `range(16)**4` shows 18,432 of 65,536 cases fail, minimal counterexample `S = (0, 0, 1, 15)`, and integer truncation biases systematically **downward** against exactly the thin quiet levels a liquidity heatmap exists to show. Implementation: the sampler holds one accumulator per tier above 0, `dict[(side, abs_tick)] -> int`, and every tier-0 column adds its sizes into all four; at a tier boundary that accumulator is divided, emitted and zeroed. That is about 812 integer adds per second per instrument at the measured 203 levels per column (`docs/heatmap-feasibility.md:6415`, §64: 203.0 on NQU6 and 192.3 on GCZ6). ⚠️ **Rev 2's "about 32 KB of state" is withdrawn, not replaced** (gate 2 m5, which computes it about five times low). Rev 3 states the bound instead of guessing the bytes, because nothing is sized off the figure. A key is `(side, abs_tick)`, and absolute ticks do not move with the band, so within one tier-4 window the accumulator holds at most `2 * (row_count + D)` keys, where `D` is the tick displacement of mid across the window. **`D` is not measured and it does not need to be**, because A-D25 prunes the accumulator to the emitted band at every emit, so it is reset to at most `2 * row_count` = 2048 keys every 256 s at the coarsest tier and cannot grow across windows. |
| A-D5 | **The divisor is the tier period, always. `source_count` (u16) records how many tier-0 columns actually fed the bucket, and bit6 PARTIAL is set when it is short.** | M9. Dividing by `source_count` instead would rescale a one-second outage into invisibility. Keeping the fixed divisor with no flag renders that outage as a 25% darker wall at tier 1, which is a picture of a book that was never there. Carrying both is what makes the scar visible rather than smoothed away. Note the fixed divisor is also *correct* for a level that genuinely rested for only part of the window: a wall present for 3 of 256 seconds should be dim. Truncation is single-step now, so B5's compounding is gone; **half-up rounding is not adopted**, per the same ruling, and the residue is named in A. Risks. |
| A-D6 | **No Timescale continuous aggregate for the rollup.** Rev 1's stated reason, that a CAGG "cannot aggregate a packed bytea", is **withdrawn as an impossibility claim** (M13); the decision stands on different ground. | The aggregation is not a SQL aggregate over a numeric column. Each source column carries its own `base_tick`, so two columns' payloads are not comparable until they are decoded and re-keyed to absolute ticks. Doing that in the database means a third copy of the codec, in SQL, kept byte-identical to the Python and TypeScript ones; A's own success criterion 4 exists because keeping **two** in step already needs a golden fixture. The sampler holds the levels in memory at the moment it needs them, so the rollup there costs nothing extra, and a CAGG refresh policy would re-read chunks that the compression policy has just compressed. |
| A-D7 | **The producer hook is `OrderBook.get_resting_levels()`** (`feeds/rithmic/order_book.py:293-305`), which returns `(price, side, size, age_s)` for every resting level with no `n_levels` cap. **Not** `DepthStreamer._build_snapshot` (`websocket/depth_streamer.py:64-103`). | The band must be filled from the whole book and then clipped to the band, not from a pre-capped top-N. `_build_snapshot` goes through `get_depth(n_levels)` and is capped, so a level sitting 300 ticks out would never reach the sampler at all and the band would be measuring the cap rather than the book. |
| A-D8 | **The band is exactly 1024 rows, offsets 0 to 1023, `base_tick = round(mid / tick_size) - 512`**, covering absolute ticks `[base_tick, base_tick + 1023]`, recomputed per column. A level outside is **dropped and counted, never clamped to the edge row**. | B9. `docs/heatmap-poc-plan.md:526` binds 1024 and rev 1's 1,025-row band disagreed with it, put every sizing number 0.1% off, and would have written index 1024 of a 1024-length `Uint16Array` in the decoder, which JavaScript drops silently rather than throwing. The mid sits at offset 512. **Measured adequate rather than assumed adequate:** §64 reports 1.605% of levels out of band on NQ and 1.397% on GC against this exact band, so `dropped` should read about 3 per column, not anywhere near its u16 ceiling. Clamping is refused because it piles distant liquidity onto one row and paints a wall that does not exist. |
| A-D9 | **The whole BKH2 frame is stored, header included, in one `frame bytea` column, and the read path returns it byte for byte.** `row_count` is in the frame and is **always 1024**, never 0. `level_count == 0` is the header-only marker. Entries are **sorted ascending by `addr`**, which is a codec invariant with its own test. `symbol_id` is written **0 always**. The `column_idx` slot becomes `reserved0 u32 = 0`. The `dropped` and `level_count` row columns are written **from** the corresponding frame fields at insert time. | M7: rev 1 stored the payload only and then claimed the read path "re-encodes nothing", which was false, because the header had to be packed on every read of every frame with nothing pinning its bytes. Storing the whole frame makes the claim true and makes a golden-bytes test possible on both ends. **Gate 2 M8:** rev 2 used `row_count = 0` as the header-only marker, which erases the only per-frame record of the band height on exactly the frames A6 must still expand to 2048 rows. `level_count` is already zero on those frames and carries the same information without destroying anything. **Gate 2 M4:** `symbol_id` has no producer anywhere in this repository; `rg 'symbol_id'` over `src/` returns nothing. The slot stays for wire compatibility with POC D6's BKH1 header and is written 0, and POC D6 owns the mapping if one is ever needed. Inventing one here would be a second registry. **Gate 2 M15:** `column_idx` is day-relative at 50 ms per POC D4, and 86,400 / 256 = 337.5, so a day-relative index does not exist at tier 4. `epoch_ms` is already the complete address (A-D26), so the field is dropped rather than redefined. **Gate 2 m9, restored from rev 1:** rev 1 pinned "sorted ascending by offset" and rev 2 lost it. A decoder that assumes order against a producer that does not guarantee it is a silent corruption, and the sort also makes the golden fixture deterministic. m7: writing the row columns from the frame fields means the two cannot disagree, including when `dropped` saturates at 65,535, and success criterion 5 then reads the same number wherever it looks. |
| A-D10 | **`mid` fallback chain, in order:** BBO mid, else best bid and ask mid, else best bid, else best ask, else the previous column's `mid_tick` for this instrument **if under 64 seconds old**, else emit a header-only frame. **A header-only frame is defined exactly**: `level_count = 0`, `row_count = 1024`, `base_tick = 0`, `mid_tick = 0`, `scale_ref = 1`, `dropped = 0`, `source_count` as computed, and **bit7 `NO_MID` set**. | M5. `base_tick` is derived from `mid`, and A-D19 mandates persisting exactly the states in which there may be no BBO, so rev 1 left `base_tick` undefined in the one case it had legislated for. The first four links are copied from the in-repo precedent at `websocket/depth_streamer.py:70-81`. The last two are the extension that precedent does not need, because a streamer may return `None` and a persisted column may not. **64 seconds** because it covers a full reseed cycle (C-D11's 30 s timeout against §62.2's 23.6 s worst case, `docs/heatmap-feasibility.md:6286`) without emitting header-only frames during one. **Gate 2 M9:** rev 2 fixed `mid` being undefined and then left `base_tick`, `mid_tick` and `scale_ref` undefined one level down, in the very frame the decision produces, which is the same defect arriving one step later. The values above are chosen so a decoder that ignores the flag still cannot produce a plausible-looking picture: `scale_ref = 1` rather than 0 because a decoder divides by it, and `base_tick = 0` puts the band at absolute tick 0, which no real instrument occupies. **Gate 2 m10, dissolved:** rev 2 had bit1 set both by an unseeded book (A-D19) and by a no-mid column, so a reader could not tell them apart. Bit7 gives the second case its own bit and bit1 now means only "the book was unseeded". |
| A-D11 | **`scale_ref` is specified in seconds, not in columns, and is tier-independent: p99 of the non-zero in-band level sizes over the last 60 seconds of tier-0 columns, recomputed every 10 seconds, clamped to `[1, 65535]`. It is computed once at tier 0 and stamped on every tier's frame.** | M6. POC D8's "p99 of the last 50,000 samples, recomputed every 200 columns" is a **column-rate** specification: at the POC's 20 Hz it means a 12.3 s window recomputed every 10 s, and at A's 1 Hz base tier the identical words mean a **246 s window recomputed every 200 s**. Against §67's measured change interval at the RTH open, about 30 s on NQ and 54 s on GC, a 200 s recompute would track almost none of the movement. Seconds are therefore the unit, and the tier rate cannot move them. **Matching the time span rather than the sample count is deliberate:** at 1 Hz, 60 s gives about 12,000 size samples at the measured 203 levels per column, so the p99 knee rests on about 120 observations, and those 60 columns are far less autocorrelated than the POC's 246 columns spanning 12.3 s. **One `scale_ref` for all tiers** because the rollup is a mean of tier-0 sizes in the same units; giving each tier its own p99 would change the brightness of the same liquidity as the user zooms, which reads as a rendering fault. Do **not** carry §64.1's "GC is the fast one" framing: §67 measured the per-product ordering inverting at the open. |
| A-D12 | **`band_ticks` is a column on the row, not a frame field**, integer, 1024 today. `row_count` remains the frame field. **And the migration instrument is `scripts/test_migrations_timescale.ps1`**, not a pytest. | M2: nothing rev 1 wrote to disk recorded how wide the band was, so its claim that widening later "needs no migration" was unsupported and `dropped` was uninterpretable across a widening. The two numbers are equal today and diverge only if a future band quantises more than one tick per row, which is exactly the change that would otherwise make the archive unreadable. The column is cheaper than a frame field and survives a codec change. M4: rev 1 named `tests/test_migration_0013.py` as precedent, whose own docstring at `:1-7` says it validates model metadata "WITHOUT connecting to a live database", so it cannot assert a hypertable, a chunk interval or a policy. The harness can, and it already does it for nine tables (`$expectedHypertables` at `:33-43`). ⚠️ **The harness is red today**, hard-coding `'0022'` as head at `:217-219` and `0021` as the downgrade target at `:238-240` against a repository head of `0034`. That is a pre-existing failure, it trips the AGENTS.md STOP condition, and A0 hands it to the operator rather than repairing it silently. **Gate 2 BL3 is half right and half wrong, and rev 3 disputes the second half.** Right: rev 2's "exact repair" swapped two literals, which puts the harness one revision behind again at 0036 and does not restore the downgrade leg's meaning. A3 step 5 therefore makes the check head-relative. **Wrong: "the harness cannot assert a per-table policy even after it is fixed."** `Assert-0016Objects` at `:86-94` already does exactly that, with an exact-interval query: `SELECT count(*) FROM timescaledb_information.jobs WHERE proc_name='policy_retention' AND hypertable_name='mbp_snapshots' AND (config->>'drop_after')::interval = INTERVAL '90 days'`. Only the generic block at `:297-305` is weak, and it is not the block A3 needs. The instrument for success criterion 1 exists and has a working in-file pattern to copy. |
| A-D13 | **Retention and compression are created by migration 0035 itself**, not left to the weekly reconciler. The migration enables compression with an explicit `segmentby` and then calls `add_compression_policy`, and calls `add_retention_policy('heatmap_columns', INTERVAL '7 days')`, in the same revision that creates the hypertable. `retention_heatmap_days: int = 7` is added to `Settings` beside the other **eleven** `retention_*_days` fields (`config.py:535` and `:541-550`), and `heatmap_columns` is added to `_retention_policy_targets` (`main.py:1086-1106`) so the weekly reconciler keeps the policy in step with the setting afterwards. Gate 2 m3: rev 2 said ten, and there are eleven. Gate 2 m8: rev 1's 7 days is restored over rev 2's 3, for the reason in success criterion 1. | B4. `retention_reconcile_scheduled` is registered as a **weekly** cron, `day_of_week="sun", hour=2, minute=15` (`main.py:4305-4311`), with no startup call, so a Monday deploy would leave the new hypertable with no retention for up to six days on the production volume, and success criterion 1 could only ever be marked green by reading code. Creating the policy in the migration makes the criterion a psql assertion, which is what the A3 harness can check. m8 disappears as a side effect: the first-boot race between three containers cannot happen, because the policy already exists before any of them starts and the reconciler finds it present and matching. |
| A-D14 | **Transport is base64 inside the existing JSON reply.** The action returns `{"instrument", "tier", "band_ticks", "truncated", "next_before", "columns": [{"ts", "b64"}, ...]}`. | B1, and rev 1 had no viable transport at all: `_send_reply` does `message = json.dumps(reply)` unconditionally (`websocket/server.py:1267`), the queued message dataclass is `message: str` (`:194-201`), and the msgpack path re-parses that string (`_encode_binary` at `:619-627`), so bytes cannot reach it by any route. `json.dumps({'frames': [b'BKH2']})` raises `TypeError`. The two alternatives were tested against the code and both are worse: a "separate binary push" keyed to `reqId` still has to travel through the same string-typed queue that the drain task owns (`:853-884`), so it is not a bypass; and teaching `_send_reply` a bytes path changes the shared message loop that every action rides, which is a much larger blast radius than this feature and needs its own review. Base64 costs 1.334x in the string plus CPU on both ends. The server passes **no** `compression` argument to `websockets.serve` (`:458-470`), so the library default applies and permessage-deflate should recover most of that on the wire; **that is confirmed by one observation at A5, not assumed** (council open question 3). |
| A-D15 | **The reply is bounded in bytes as well as in columns.** `max_columns = 4096` (a module constant) and `heatmap_store_max_read_bytes = 8 MiB` of raw frame payload, whichever binds first; the reply carries `truncated: true` and `next_before` so the client pages. | B1's second half. A column cap alone does not bound a payload whose per-column size is `40 + 4N` with N unbounded by the request. At the measured N = 203 a full 4096-column reply is 3.33 MiB raw and 4.44 MiB base64; at a physically maximal one-sided N = 1024 the same request is 16.16 MiB raw and 21.5 MiB base64, which is the case the byte bound exists to stop. The byte cap starts binding before the column cap at about N = 502. 4096 columns is chosen because it serves the whole ruled 3-day span at tier 4 (1,012 columns) in one round trip and forces paging only when a client asks for a finer tier across a span the pixel budget could not draw anyway. Note `max_size = 2 * 1024 * 1024` at `:466` bounds **incoming** messages only and does not cap the reply, but a Python client using `websockets.connect` defaults to a 1 MiB incoming cap, so the A5 test must raise it or it will fail for the wrong reason. |
| A-D16 | **`tick_size` resolves through `products/registry.py:57` (`get_product_for_symbol`) on the instrument named in the REQUEST**, and a request whose root does not resolve is rejected with `BadRequestError`. | M12. Each container runs one `WebSocketServer` bound to one instrument (`server.py:395`, `:405-411`), but all three products write into the same `heatmap_columns` table, so a cross-product request is expressible today. GC's tick size is 0.10 (`products/gc.py:36`) and ES and NQ are 0.25 (`es.py:62`, `nq.py:60`), so resolving from the serving side rather than the requested side puts the price axis out by a factor of 2.5 with no error raised. `server.py` carries no product spec today, so this is a new import; `get_product_for_symbol` already raises a loud `KeyError` on no match, which is the behaviour the rejection wants. |
| A-D17 | **One join rule, stated once: the history query returns `ts <= t_join`, and the live ring supplies `ts > t_join`.** The pair is a partition: every timestamp belongs to exactly one side, and a column whose `ts` equals `t_join` exactly appears in the history side and never in the live side. Both A5 and A6 assert the same inequality. | B8: rev 1 specified `[from, t_join)` in its decision, `ts <= t_join` in A5's test and an inclusive-range mutation in A6's, so two of its own tests required opposite behaviour and whichever was written second would have been quietly changed to match the code. That is the exact mechanism the red-before-green rule exists to prevent, and the exact mechanism by which two green reviewed tests in this repo came to encode the bug they guarded. M3 dissolves rather than being answered: rev 1 derived a gap bound and asserted it at every tier, and it was false at tier 0 where a 60 s span renders to 26.7 px. There is no gap to bound, because the two ranges are complementary and exhaustive by construction. |
| A-D18 | **One writer, bound to two names.** The construction is hoisted and gated on `(recorder_enabled or heatmap_store_enabled)`, but it is assigned to a **new local**, `writer`. Then, and this is the whole of the fix: `batch_writer = writer if settings.recorder_enabled else None` and `heatmap_writer = writer if settings.heatmap_store_enabled else None`. `coverage_tracker` and `capture_recorder` stay constructed inside a nested `if settings.recorder_enabled:`. One `writer.stop()` at shutdown replaces the existing `batch_writer.stop()` at `main.py:6218`. | **Gate 2 BL1, and rev 2's version of this decision was not sufficient.** Rev 2 said "every downstream site stays keyed to `recorder_enabled` alone", which is a claim about roughly 25 call sites that rev 2 did not edit and could not enforce; the sites are keyed to **`batch_writer is None`**, not to the flag. So hoisting the construction under the wider condition makes `batch_writer` non-None with `RECORDER_ENABLED=false`, and about twenty indicator write paths plus the coverage audit at `:4239` (`if bar_repo is None or batch_writer is None`) silently start writing. Rev 1's `CaptureRecorder` carve-out was necessary and rev 2 kept it, but it is **not sufficient**, because it only covers the two objects it names. Binding the None-ness to the flag makes rev 2's claim true **by construction**, with zero edits to the 25 gates, one shared flush loop and one queue. It is also what makes A4's red test both writable and passable: assert that with `heatmap_store_enabled=True, recorder_enabled=False` the returned `capture_recorder` is `None`, `coverage_tracker` is `None`, `batch_writer` is `None`, and `heatmap_writer` is not. Production is unaffected either way today, because `RECORDER_ENABLED` is absent from `.env.prod` and `config.py:526` defaults it `True`; staging and any local run with the recorder off are where this bites. |
| A-D19 | **Three seed states, one persistence rule each, read from C-D7's `seed_state()`.** `SEEDED`: normal column, no state bit. `UNCONFIRMED`: bit5 set, `row_count = 1024`, levels stored. `UNSEEDED`: **bit1 set, `row_count = 1024`, and the levels ARE stored.** | M8, and the third rule is a **deliberate, named divergence from POC D10**, which is a *render* rule and not a *storage* rule. D10 says an UNSEEDED frame goes on the live wire with `row_count = 0`; the archive is a different question, and discarding the levels the book did hold is destructive and irreversible for no gain. The bit travels with the frame, so a renderer can apply D10 at draw time by ignoring the payload when bit1 is set. This is also what makes M8's specific complaint go away: rev 1's A4 test 4 required `level_count == 0` for an unseeded book, and an unseeded book accumulates deltas as they arrive, so its level count is generally not zero and the test pinned a behaviour the code would never have. **BKH1 and BKH2 are different magics precisely so that a divergence like this is visible rather than latent.** |
| A-D20 | **Three settings, created in one step before anything reads them** (gate 2 BL7). `heatmap_store_enabled: bool = False` and `heatmap_store_max_read_bytes: int = 8388608` in the `heatmap_store_` namespace, and `retention_heatmap_days: int = 7` in the `retention_*` family. All three land in **A3 step 6**, which is before A4 reads the first two and before A5 reads the second. The store logs `heatmap.store_disabled` at WARNING once at startup when the flag is off, naming the flag. | m4 and m9. `Settings` has no env prefix (`config.py:506`, `:554`), so these read `HEATMAP_STORE_ENABLED` and `HEATMAP_STORE_MAX_READ_BYTES`. `HeatmapSettings` (`config.py:638-660`) does declare `env_prefix: "HEATMAP_"` for the liquidity-heatmap **indicator**, so a field named `store_enabled` added to *that* class later would bind the same variable; the standing guard is therefore **never add a `store_*` field to `HeatmapSettings`**. Defaulting off is m9's fix: the precondition is a hand-applied migration, and a `True` default is what turns a missed deploy step into a flood of failing inserts. The WARN is what stops "default off" from silently becoming "off forever", which is the failure mode a default-off flag actually has. |
| A-D21 | **The growth claim is restated in GiB and the alarm moves to the table's own size gauge.** `heatmap_columns` is added to `_HYPERTABLE_SIZE_TABLES` (`monitoring/service.py:232-241`), which emits `db.hypertable_size.heatmap_columns` (`:632-647`), and one entry is appended to `self._thresholds` (`:279-288`) with `op: "gt"` at **8 GiB**. | B10 and m10, and rev 1's claim inverts rather than shifting. The existing gauge is computed in GiB, `(bytes_delta / 1024**3) * (86400 / elapsed)` (`:707-710`), against `db_growth_warn_gb_per_day: float = 2.0` (`config.py:551`). Under the binding 1024-row band this store's **maximum physically realisable** contribution is 1.361 GiB/day across three products, so it can never trip a 2.0 GiB/day whole-database alarm that also has to cover every other writer. Rev 1's "reachable rather than theoretical" backstop is withdrawn. ⚠️ **State the mechanism honestly:** `_HYPERTABLE_SIZE_TABLES` produces a **size** gauge, not a growth rate, so the council's phrase "alarm on that table's own growth" names a quantity the code does not compute. Rev 2 delivers a size **ceiling** instead, because it uses machinery that exists. **The ceiling stays at 8 GiB with retention restored to 7 days, and the arithmetic is restated rather than left at rev 2's.** At the measured N = 203 the 7-day steady state is 2.134 GiB, so 8 GiB is 3.7x it; the 7-day maximal-occupancy case is 9.525 GiB and would trip it, which is intended, because a book saturating 1,024 rows on one side continuously for a week is a runaway and not a design case. It fires on retention missing, the band widened or the ladder changed, and not on the design case. **Gate 2 upheld this decision against gate 1's B10 and left two residues, both closed here.** M6: the ceiling was a new guard with no test, so A3 step 4 adds one, and `tests/monitoring/` does not exist today, so the step creates the directory. m2: rev 2's own change map still called it a growth alarm in one row, and the rev 3 map above does not. |
| A-D22 | **`mbp_snapshots` and `recorder_mbp_enabled` are left exactly as they are.** Their removal is a separate operator decision and is not part of this work. | "Replace, do not accumulate" binds on a path *this* change supersedes. A's store is a different table with a different producer, and the MBP recorder is pre-existing code this work does not touch, which is squarely the AGENTS.md carve-out. It is also not dead code: it is a working recorder behind a flag, holding 2,045 archived rows, and dropping a hypertable is an irreversible data operation. §65.3 explains why flipping it on would not have solved this problem anyway: the rows are single-level deltas and `capture.py:236-240` keeps only the last row per sample bucket, discarding 54 of every 55 messages on NQ at the measured 55.1 msg/s for NQU6 (`docs/heatmap-feasibility.md:6500`, §65). Surfaced, not actioned. |
| A-D23 | **The sampler clock is POC D22's, adopted verbatim: an absolute-target loop, `sleep(t0 + k * period - time.monotonic())`, never `sleep(period)`.** A negative interval means the loop is behind, and it emits the missed column(s) immediately rather than sleeping. | **Gate 2 BL4.** Neither rev 1 nor rev 2 named a clock, and success criterion 3 ("exactly 60 tier-0 rows in a 60-second window, one per epoch second") is exactly what a naive `await asyncio.sleep(1.0)` breaks: every iteration's own runtime is added to the period, so the sampler drifts monotonically and the epoch-second alignment A-D3 depends on is lost within minutes. The POC already solved this at `docs/heatmap-poc-plan.md:915-937` (D22) and already has the test at `:1511`, `test_a_one_second_clock_jump_emits_one_column`, which A2 copies. Adopting the POC's clock rather than inventing one is also half of A-D27's handoff: two samplers on two clocks is the divergence this plan's scope boundary exists to prevent. |
| A-D24 | **The read contract, stated in full.** Request: `{"action": "get_heatmap_columns", "instrument": str, "from_ms": int, "to_ms": int, "max_columns": int?}`. The server selects the tier; the client never names one. Reply: `{"instrument", "tier", "tier_seconds", "tick_size", "row_count", "band_ticks", "truncated", "next_before", "columns": [{"ts", "b64"}, ...]}`. **Tier selection:** the smallest `i` for which `(to_ms - from_ms) / 1000 / TIER_SECONDS[i] <= max_columns`, else the largest tier. **`max_columns`** defaults to 2600 and is clamped to `[200, 4096]`. **Query:** `ts > from_ms AND ts <= to_ms ORDER BY ts DESC LIMIT n`, reversed to ascending before the reply is built. **Paging:** `next_before = oldest_returned_ts - 1`, and the client passes it back as the next `to_ms`. | **Gate 2 BL6, and server-side tier selection is restored from rev 1**, which had it and rev 2 dropped; without it A5 and A7 cannot be implemented from the plan at all. The client cannot choose the tier because the tier is a function of the pixel budget and the span, and the server is the only side that knows `TIER_SECONDS`. **2600** is chosen against a 2560-pixel-wide plot with a little slack, and the clamp keeps a malicious or buggy client inside A-D15's budgets. **Descending with a limit, then reversing**, because a truncated reply must keep the NEWEST columns: a client that asks for three days and gets the oldest 4096 columns sees nothing near the live edge, which is the one part of the window it certainly wants. **`next_before = oldest - 1` keeps A-D17's single rule intact**: every window is `(from, to]`, closed at the top, so a column exactly on a boundary belongs to exactly one page and to exactly one side of the live join. It cannot skip a column, because every `ts` is a whole number of milliseconds on a 1000 ms grid and the decrement is 1 ms. **`tick_size` in the envelope closes gate 2 M3**: A-D16 resolved it and rev 2 gave it nowhere to go, so the decoder would have had to resolve the product a second time on the client. |
| A-D25 | **Coarse-tier header rule, stated per field.** The accumulator is keyed by absolute tick. At emit: `mid_tick` is the **last contributing tier-0 column's** `mid_tick`; `base_tick = mid_tick - 512`; entries outside `[base_tick, base_tick + 1023]` are dropped and **counted into the coarse frame's own `dropped`**, and the accumulator is then pruned to the emitted band. Flags: **SATURATED (bit2), SUSPECT (bit3), DIVERGED (bit4) and RESYNC (bit0) are ORed** across sources; **PARTIAL (bit6)** is computed from `source_count < period`, never inherited; **UNSEEDED (bit1)** is set only when **every** source was unseeded; **UNCONFIRMED (bit5)** is set when at least one source was unseeded or unconfirmed and not all were unseeded; **NO_MID (bit7)** is set only when no source had a mid, in which case the coarse frame is header-only per A-D10. | **Gate 2 M2**: rev 2 defined the tier-0 header and left the coarse tiers with no header semantics at all, which is the field the renderer reads on four of the five tiers. **Last-source `mid_tick` rather than a mean** because a mean of mids is a price that never traded, and because the band has to be an integer tick offset from a real mid for the payload to be re-keyable. **`dropped` recomputed rather than summed** because a level can be in band for one source and out for another; summing the sources' `dropped` would count the same level many times and is not a property of the emitted frame. **The seed bits are not a blanket OR** because bit1 under A-D19 means "the levels in this frame came from a book that was never seeded", and one seeded source in a 256-second window makes that false; bit5 is the honest middle state and it already exists. Bits 0/3/4 are ORed because they are "something went wrong in this window", which is monotone. **Gate 2's open question 2 is ruled here**, not left to the implementer. |
| A-D26 | **`ts` is the epoch millisecond of the bucket CLOSE. A frame covers the half-open interval `(ts - period_s * 1000, ts]`. A tier-k bucket closes at every epoch second divisible by `TIER_SECONDS[k]`.** `ts` is `TIMESTAMPTZ` in the table and an integer millisecond on the wire. | **Gate 2 M14**, and `ts` is the most load-bearing column in the table: it is the primary key's leading component, the hypertable's time column, what retention drops on, what the tier query orders by, what paging decrements, and what A-D17's join partitions on. Rev 1 and rev 2 both used it without defining it. **Close rather than open** because it makes the row's timestamp the moment the data was complete, so a row is never written with a timestamp in the future, and because retention and compression then drop a bucket once the whole bucket is older than the window. **Half-open at the bottom and closed at the top** because that is A-D17's join rule and A-D24's paging rule, and using one convention everywhere is what stops the B8-class defect where two of a plan's own tests require opposite behaviour. Consequence worth stating: a tier-4 column at `ts = T` was emitted 256 seconds after the tier-0 column at `ts = T - 255000`, so the coarse tiers lag the live edge by up to their own period. That is inherent to any rollup and it is why A-D17 joins against the live ring rather than against the coarsest available tier. |
| A-D27 | **The handoff to POC Phase 3 is written to POC Phase 1.4's signature, not to a new one.** The class is `ColumnSampler`, constructed as `ColumnSampler(order_book, tick_size, row_count=1024, interval_ms=1000, ...)`, with `sample(now_ms) -> bytes` and `run(emit)`. The producer hook is `OrderBook.get_resting_levels()`. Anything Part A needs that Phase 1.4 does not name (`drop_counters`, `divergence`, the tier accumulators) is added **keyword-only with defaults**, so the POC's own construction call keeps working unchanged. | **Gate 2 M16.** The handoff is written down on both sides and the two sides disagreed on three things at once: the sampler signature, the producer hook and the clock. A handoff that both documents describe differently is worse than one neither describes, because each side's implementer believes the other's half exists. `docs/heatmap-poc-plan.md:1420-1432` is the older and more specific of the two, it is the one the POC's own phases are written against, and it is therefore the one that binds. **Noted, not resolved here:** POC Phase 1.4 is internally in tension, because it specifies `OrderBook.iter_band(lo_price, hi_price)` as the producer while `:1431` requires per-column out-of-band drop counters, and a band iterator cannot count what it never yields. `get_resting_levels()` can, which is A-D7's reason and is why it is the hook named here. That tension is the POC plan's to fix and this plan does not edit it. |

### The BKH2 rev 3 frame

**BKH2 is not BKH1.** POC D6 (`docs/heatmap-poc-plan.md:501-519`) defines BKH1 as a 32-byte header
plus a **dense** interleaved `(bid_u16, ask_u16)` plane, because a dense plane uploads with one
`texSubImage2D` and no scatter, which is the point of the live GPU path. BKH2 is the **stored**
format: same header fields plus four the store needs, and a **sparse** payload. They carry different
magics so that a divergence between them is visible in the first four bytes rather than latent. A6's
decoder expands BKH2 into exactly the dense array BKH1 would have carried, so the POC's upload path
takes A's output unchanged.

```
off  size  type   field          notes
  0    4   u32    magic          wire bytes "BKH2"; as <I that is 0x32484B42
  4    1   u8     version        = 2
  5    1   u8     flags          bit0 RESYNC, bit1 UNSEEDED, bit2 SATURATED,
                                 bit3 SUSPECT, bit4 DIVERGED, bit5 UNCONFIRMED,
                                 bit6 PARTIAL, bit7 NO_MID
  6    2   u16    symbol_id      ALWAYS 0; no producer exists, A-D9
  8    4   u32    reserved0      ALWAYS 0; was column_idx in rev 2, A-D9
 12    8   u64    epoch_ms       bucket CLOSE, epoch-aligned; A-D3, A-D26
 20    4   i32    base_tick      absolute tick index of row 0; 0 if NO_MID
 24    2   u16    row_count      ALWAYS 1024, on every frame including
                                 header-only ones
 26    2   u16    scale_ref      p99 of non-zero in-band level size, A-D11;
                                 1 if NO_MID, never 0
 28    4   i32    mid_tick       mid price in ticks; 0 if NO_MID
 32    2   u16    level_count    sparse entries that follow; 0 means
                                 header-only
 34    2   u16    dropped        out-of-band levels this column, saturating
 36    1   u8     tier           0 to 4
 37    1   u8     reserved1      zero
 38    2   u16    source_count   tier-0 columns that fed this bucket, A-D5
 40   ...         payload        level_count x (u16 addr, u16 size),
                                 SORTED ASCENDING BY addr
```

`addr = (side << 15) | row_offset`, with side 0 for bid and 1 for ask, and `row_offset` in 0 to 1023.

**Three fields carry a fixed value and each is fixed for its own reason, so do not tidy them into
one.** `symbol_id` is a slot BKH1 owns and BKH2 keeps for header compatibility, with no producer
anywhere in `src/` (gate 2 M4). `reserved0` replaces rev 2's `column_idx`, which POC D4 defines as
day-relative at 50 ms and which does not exist at tier 4, since 86,400 / 256 = 337.5 (gate 2 M15).
`reserved1` was already reserved. Keeping the offsets of every later field unchanged is what lets a
BKH1 reader and a BKH2 reader share header-parsing code.

**Entries are sorted ascending by `addr`, and that is a codec invariant with a test**, restored from
rev 1 (gate 2 m9). It makes the golden fixture deterministic, it lets a decoder that fills a dense
array skip a bounds re-check, and it means a producer bug that emits duplicate addresses shows up as
a sort violation rather than as a last-write-wins overwrite nobody sees.

**Why 4 bytes per entry and not 6.** A price is a bid or an ask, not both, except transiently in a
locked or crossed book, so an `(offset, bid, ask)` triple wastes two bytes on very nearly every entry.
Ten bits address the band and bit 15 is free, so the side rides in the address for nothing. A locked
book is handled naturally as two entries at the same offset with different side bits. **This
supersedes rev 1's `72 + 6N` sizing formula**, which the council verified as arithmetically
self-consistent; it was consistent and it is now superseded on two grounds at once, the narrower
entry and A-D9's decision to store the header.

**And the width is not this plan's invention.** `docs/heatmap-feasibility.md:6639` (§65.5) already
specifies "4 bytes per level as an int16 price offset plus a uint16 size", so rev 1's 6 bytes was
the departure from the measurement record and rev 2's 4 restored it. BKH2 packs the side into bit 15
of an unsigned offset rather than using a signed one, which is the same width with the whole 1024-row
band addressable on both sides. This is the kind of check the operator's ruling on method exists to
force: the number was in the feasibility document, and both a plan and a review had discussed it
without either citing the source.

Header length 40 is a multiple of 4, so `new Uint16Array(buf, 40, level_count * 2)` is aligned with no
copy, and a `Uint32Array` view would be too.

### Sizing, in GiB, and what the size alarm actually covers

**Column rate.** `86,400 x (1 + 1/4 + 1/16 + 1/64 + 1/256) = 115,087.5` columns per product per day
across the five tiers. That is the same figure the council recomputed independently, so the ladder is
confirmed unchanged from rev 1.

**Stored bytes per column** `= 136 + 4N`, where N is the in-band non-zero level count. The 136 is
derived rather than assumed: heap tuple header and null bitmap 24, line pointer 4, `ts` 8, `tier` 4
after alignment, `band_ticks` 4, `level_count` 4, `dropped` 4, `instrument` 8, the bytea varlena
header 4, the 40-byte frame header, and about 32 for the primary-key btree entry with fill-factor
slack. The migration passes `create_default_indexes => FALSE` because the primary key already leads
with `ts`, which removes Timescale's redundant second time index and one index write per insert.

**Uncompressed, three products, against the measured level count and three stress cases.** N = 203 is
**measured** (§64, 12,000 columns per product); the other three are stress cases, not scenarios.

| N | bytes/column | MB/day/product | GiB/day, 3 products | GiB at 3 days | GiB at 7 days |
|---:|---:|---:|---:|---:|---:|
| **203 (measured)** | 948 | 109.10 | **0.3048** | **0.915** | 2.134 |
| 512 | 2,184 | 251.35 | 0.7023 | 2.107 | 4.916 |
| 1,024 (one-sided saturation) | 4,232 | 487.05 | 1.3608 | 4.082 | 9.525 |
| 2,048 (fully crossed, unreachable) | 8,328 | 958.45 | 2.6779 | 8.034 | 18.74 |

**Compression follows `alembic/versions/0013_data_repository.py:105-129`, NOT 0016, and the table
above is uncompressed on purpose.** Gate 2 M10: rev 2 cited `0016_retention_honesty_compression.py:49-51`
as the precedent, and 0016 adds a compression *policy* to tables that already have compression
enabled. A brand-new table has nothing enabled, so `add_compression_policy` on it fails at the
step's own `alembic upgrade head`, and the `compress_segmentby` that 0016 never sets would be silently
absent even if it did not. 0013's `_enable_compression(table, segmentby, compress_after)` does the
two halves in the right order: `ALTER TABLE {table} SET (timescaledb.compress,
timescaledb.compress_segmentby = '{segmentby}')` and then `SELECT add_compression_policy(...)`. The
`segmentby` is **`instrument, tier`**, because every read filters on both and segmenting on them
keeps a tier's columns for one instrument in the same compressed batch. Timescale's columnar
compression on an opaque bytea has no ratio this plan can predict, so any gain is headroom rather
than a number the sizing depends on.

**B10, restated correctly.** The whole-database gauge is `db.pgdata_growth_gb_per_day`
(`monitoring/service.py:707-710`), computed in **GiB** despite its name, against
`db_growth_warn_gb_per_day: float = 2.0` (`config.py:551`). Under A-D8's binding 1024-row band the
store's maximum physically realisable contribution is the N = 1,024 row above, **1.361 GiB/day**, and
that threshold also has to cover every other writer in the database. So the store **cannot** trip that
alarm, and rev 1's presentation of it as a reachable safety net is withdrawn. The N = 2,048 row would
trip it and is unreachable: it needs every one of 1,024 rows to hold a bid and an ask simultaneously,
which is a fully crossed book across the entire band. A-D21's per-table ceiling is what replaces it.

**One operational note on TOAST.** At the measured N the row is 948 bytes and the frame stays inline.
Past about N = 480 the row crosses the roughly 2 KB `toast_tuple_target` and the bytea is compressed
or moved out of line, which changes read cost. That is a property to know about, not a design
dependency, and it is one more reason the byte cap in A-D15 is expressed in raw frame bytes.

## A. Steps

Every phase: the red test is committed alone first, then the code. **Each step names the test subset
it runs.** The full Python suite takes 7m32s, so a red-before-green cycle against it costs about
fifteen minutes per iteration; it is run at exactly two points below and nowhere else.

⚠️ **Phase and step numbering has moved twice, so read the cross-references against this note rather
than against a remembered number.** *Gate 2 m2 judged rev 2's version of this warning "insufficient
in scope", because its own text limited it to two cells of one table and at least three other stale
references existed. Rev 3 states the whole mapping instead.*

- **Rev 1's phases and rev 2's are not the same phases.** Rev 1's A4 was the sampler; rev 2's A4 is
  the deploy. So gate 1's M8, which names A4, is answered in **A2**.
- **Rev 2 numbered steps continuously across A0 to A7; rev 3 numbers them per phase.** Rev 2's "A3
  step 9" and "A3 step 10" are rev 3's **A3 steps 6, 7 and 9**, which is a split rather than a
  rename: the `Settings` edit, the registry edits and the harness run are now three steps because
  BL7 requires the settings to land before anything reads them and BL2 requires red steps first.
  Rev 2's "A4 step 12" is rev 3's **A4 step 2**, and rev 2's "A4 step 13" is rev 3's **A4 steps 4
  and 5**, split for the same reason M11 required.
- **The gate 1 map further up this document still uses rev 2's numbering, deliberately**, because it
  is a historical record of what rev 2 did. The **gate 2 map uses rev 3's**, and it is the one a
  coverage check should follow.
- **Part C is renumbered nowhere.** Its steps mean today what they meant in rev 2.

### A0. Baseline, before anything is edited (m12)

1. **Confirm the recorded baselines still apply.** `git rev-parse HEAD`. If it is not `458cfd1`,
   re-run `PYTHONPATH=src python -m pytest tests -q` and record the new numbers. Recorded and clean:
   Python **5621 passed, 27 skipped, 0 failed** at `458cfd1` in 451.89s; C# **211 passed, 0 failed,
   0 skipped**, built in `mcr.microsoft.com/dotnet/sdk:8.0` because this host has the runtime and no
   SDK. `PYTHONPATH=src` is not decoration: the editable install on this machine points at the
   sibling repo `Projects/booksmart`, so a bare `python -m pytest` collects the wrong tree and the
   comparison is meaningless.
   → verify: the SHA and the counts are written into this file's working notes before A1 starts. **If
   anything is red, STOP and hand it to the operator.**
2. **Run `scripts/test_migrations_timescale.ps1` once, unmodified, and record what it does.**
   → verify: it throws `Alembic head should be 0022` at `Assert-0022Applied` (`:217-219`), because
   the repository head is `0034_svi_composition_buy_pct`. **STOP.** This is a test that was already
   failing before this work started, which is an AGENTS.md STOP condition. Hand the operator the root
   cause and the exact repair, which is two hard-coded revisions, `'0022'` at `:217-219` and `0021`
   as the `downgrade -1` target at `:238-240`, both needing to track the current head. **Do not apply
   it.** A3's verification cannot run until this is ruled, and A3 is the only phase it blocks.

**Step numbers in PART A are LOCAL to each phase from rev 3 onward.** Rev 2 numbered them
continuously across A0 to A7, which made every cross-reference break whenever a step was inserted,
and gate 2 had to cite three of them by line number instead. "A3 step 5" now means the fifth step of
A3 and nothing else. **Part C is unchanged and keeps its own continuous numbering**, so "C3 step 9"
still means what it meant in rev 2; the two conventions differ on purpose, because renumbering Part
C would break references in a part no gate 2 finding touches.

### A1. The codec, offline and pure

1. **Red test, committed alone.** `tests/heatmap/test_codec.py`. The import of
   `booksmart.heatmap.codec` goes **inside each test body**, so the red commit contains no stub (m5).
   - `test_encode_golden_bytes`: a hand-built level set encodes to an exact byte string written as a
     **hex literal in the test file**. This is M7's gate and the Python half of success criterion 4.
   - `test_header_field_offsets`: `struct.unpack_from` at every documented offset returns the
     documented value, so a field reordering fails here rather than in a renderer nobody has built.
     Includes `reserved0 == 0` and `symbol_id == 0` (A-D9).
   - `test_out_of_band_levels_are_dropped_not_clamped`: levels at `base_tick - 1` and
     `base_tick + 1024` are absent from the payload, counted in `dropped`, and land on no edge row.
   - `test_saturation_sets_bit2`: a size above 65,535 clamps and sets SATURATED.
   - `test_roundtrip`: encode then decode returns the same `(side, abs_tick) -> size` map.
   - `test_entries_are_sorted_ascending_by_addr` (A-D9, gate 2 m9, restored from rev 1): feed the
     encoder levels in reverse address order and assert the payload's `addr` sequence is strictly
     increasing.
   - `test_header_only_frame` (A-D10, gate 2 M8 and M9): `level_count == 0` gives a 40-byte frame
     whose `row_count` is **1024**, whose `base_tick` and `mid_tick` are 0, whose `scale_ref` is 1,
     and whose bit7 NO_MID is set.
   - `test_addr_packs_side_in_bit15`: a bid and an ask at the same row offset are two distinct
     entries and both survive the round trip.
   → verify: red, each test raising `ModuleNotFoundError` from inside its own body.
   **Mutations that kill them:** write one header field big-endian, the golden test fails; clamp
   instead of drop, the drop test fails; omit the SATURATED bit, that test fails; widen the entry back
   to 6 bytes, the golden test fails on length; emit entries in insertion order, the sort test fails;
   set `row_count = 0` on a header-only frame, that test fails.
2. **Code, plus the one golden artifact.** `src/booksmart/heatmap/codec.py`, `encode_column` and
   `decode_column`. **In the same commit**, write the byte string from `test_encode_golden_bytes` out
   to `tests/fixtures/heatmap/bkh2_golden.bin` and make the Python test read the file rather than the
   literal, so there is exactly one artifact and it is version-controlled.
   → verify: `PYTHONPATH=src python -m pytest tests/heatmap -q`. Seconds, not the full suite.

   **Gate 2 M5, closed here.** Rev 2 described the fixture twice and differently, as a hex literal in
   A1 and as a shared file in A6, with no path and no owner, so the two suites could have pinned
   different bytes and both stayed green. The rule is: **A1 owns the fixture, the path is
   `tests/fixtures/heatmap/bkh2_golden.bin`, and A6 reads that exact file.** A6's vitest reaches it
   with a relative path four levels up from `frontend/src/features/heatmap/`; if that path is
   awkward under the frontend's test runner, the fixture is **copied by a check step, never
   duplicated by hand**, because two hand-maintained copies is the failure this decision exists to
   prevent.

### A2. The sampler and the rollup

**Depends on C3 step 9**, which puts `seed_state()` on `OrderBook`. A2 cannot be written before that
lands; see the ordering section.

1. **Red test, committed alone.** `tests/heatmap/test_sampler.py`, driving the sampler with a fake
   clock and a stub book.
   - `test_bucket_boundaries_are_epoch_aligned` (A-D3, A-D26, council open question 1): the tier
     bucket for a given epoch second is the same whether or not the preceding columns arrived, and
     the emitted `ts` is the bucket **close**, so a tier-1 frame emitted after the columns at
     `t = 0, 1, 2, 3` carries `ts = 4000` and covers `(0, 4000]`.
   - `test_a_one_second_clock_jump_emits_one_column` (A-D23, gate 2 BL4), copied from
     `docs/heatmap-poc-plan.md:1511`: advance the fake monotonic clock by one whole period inside a
     single iteration and assert exactly one column is emitted, at the correct absolute target,
     with no drift accumulated into the next.
   - `test_tier_rolls_from_tier_zero` (A-D4, B5): sixteen tier-0 columns carrying one level, sizes
     `[0,0,0,3]`, `[0,0,0,3]`, `[0,0,0,3]`, `[0,0,0,15]` by group of four. The direct rollup is
     `24 // 16 = 1`; the cascade is `mean(3//4, 3//4, 3//4, 15//4) = (0+0+0+3)//4 = 0`. Assert the
     emitted tier-2 value is **1**. That worked instance is verified by hand here; the council's own
     exhaustive enumeration gives 18,432 failures in 65,536 with minimal counterexample
     `S = (0, 0, 1, 15)`, and this test only needs one input on which the two differ.
   - `test_missing_source_sets_partial_and_source_count` (A-D5, M9): withhold 2 of 16 tier-0 columns;
     `source_count == 14`, bit6 PARTIAL set.
   - `test_divisor_is_the_period_not_the_source_count` (A-D5): the same input divided by 14 gives a
     different number; assert the emitted value is the one divided by 16.
   - `test_coarse_base_tick_follows_the_last_source` (A-D25, gate 2 M2): feed four tier-0 columns
     whose mid moves by 300 ticks; assert the tier-1 frame's `mid_tick` equals the fourth column's,
     `base_tick == mid_tick - 512`, and a level that was in band for the first column and is out of
     band for the emitted frame appears in the coarse `dropped` and **not** in the payload.
   - `test_coarse_flag_aggregation` (A-D25, gate 2 M2 and open question 2), one assertion per bit:
     SATURATED, SUSPECT, DIVERGED and RESYNC OR across sources; PARTIAL is recomputed and never
     inherited; UNSEEDED is set only when every source was unseeded; a mixed window sets UNCONFIRMED
     and not UNSEEDED.
   - `test_accumulator_is_pruned_to_the_emitted_band` (A-D4, A-D25, gate 2 m5): after a tier-1 emit,
     the accumulator holds no key outside `[base_tick, base_tick + 1023]`.
   - `test_mid_fallback_chain` (A-D10, M5): one case per link, including the carried mid expiring at
     64 s into a header-only frame carrying bit7.
   - `test_scale_ref_follows_seconds_not_columns` (A-D11, M6): advance the fake clock 60 s at 1 Hz
     and assert exactly six recomputes and a 60-column window.
   - `test_seed_state_flags` (A-D19, M8), **one test per state**: SEEDED carries no state bit;
     UNCONFIRMED carries bit5 with `row_count = 1024` and its levels; UNSEEDED carries bit1 with
     `row_count = 1024` and its levels.
   - **No composition test exists, deliberately.** B5's ruling deleted it. It is named here as
     absent so that a later reader does not add it back believing it was forgotten.
   → verify: red, no such module.
   **Mutations:** roll tier 2 from tier 1, the counterexample test fails; divide by `source_count`,
   the divisor test fails; align buckets to the first sample rather than to the epoch, the alignment
   test fails; replace the absolute-target clock with `sleep(period)`, the clock-jump test fails;
   use the first source's `mid_tick` for a coarse frame, the coarse base-tick test fails; OR the
   UNSEEDED bit across sources, the flag-aggregation test fails; set `row_count = 0` on UNSEEDED per
   POC D10's render rule, the UNSEEDED state test fails, which is the guard on A-D19's deliberate
   divergence.
2. **Code.** `src/booksmart/heatmap/sampler.py`, holding `ColumnSampler` with POC Phase 1.4's
   signature (A-D27): one 1 Hz task per product, POC D22's absolute-target clock, the four tier
   accumulators keyed on `(side, abs_tick)`, the `scale_ref` window, and `run(emit)` calling the
   caller's `emit` with the packed frame and its row fields.
   → verify: `PYTHONPATH=src python -m pytest tests/heatmap -q`.

   **The sampler does not import `BatchWriter` and does not know the table exists.** That is A-D27's
   shape and it also dissolves gate 2 m4: rev 2 had A2 writing through
   `BatchWriter.add("heatmap_columns", row)` while A3, which creates the table and registers it in
   `_TABLES`, came after, so the ordering was writing through a table that did not yet exist. With
   an `emit` callback there is nothing to order: A2 is pure and testable with no database, and A4 is
   the only place that binds `emit` to the writer.

### A3. Migration 0035 and the table

**Gated on A0 step 2 being ruled by the operator**, because the harness is part of the verification.

**Gate 2 BL2 in one line: rev 2 made the one irreversible phase the one phase with no red step.**
The reason it gave was that the instrument is a PowerShell harness needing Docker, which cannot be a
pytest. That is true of the *policy* assertions and false of everything else, and the everything else
is most of the phase. Steps 1 to 4 below are ordinary pytest, need no database, run in seconds, and
are committed red and alone. Step 5 is the harness half, also committed red and alone, and it is the
only part gated on A0.

1. **Red: the model's shape.** `tests/heatmap/test_heatmap_columns_model.py`, importing
   `HeatmapColumnModel` inside the test body. Assert `__tablename__ == "heatmap_columns"`; the column
   set and each column's type; and that the primary key is **exactly** `{ts, instrument, tier}`.
   → verify: red on `ImportError`.
   **Mutation:** add a surrogate `id` primary key, the PK assertion fails; make `ts` a `BigInteger`,
   the type assertion fails.
2. **Red: the writer knows the table.** In the same file, assert
   `booksmart.recorder.batch_writer._TABLES["heatmap_columns"] is HeatmapColumnModel`.
   → verify: red on `KeyError`.
   **Mutation:** register it under any other key, the test fails.
3. **Red: the retention target list, by equality.** `tests/test_coverage_audit.py`, a new test
   asserting `_retention_policy_targets(settings)` equals the **full expected list of twelve rows**,
   in order, with `("public", "heatmap_columns", 7)` among them.
   → verify: red, because the function returns eleven.
   **Mutation:** remove the new row, the test fails; change 7 to 3, the test fails; append it in the
   wrong position, the test fails.
   **This is gate 2 M13, and it is the second half of rev 2's own m6 dispute.** Rev 2 was right that
   the target list is over-pinned rather than unpinned, and stopped one step short: its prescribed
   repair extends three existing exact-equality assertions to admit the new row, which pins the row
   only for as long as nobody removes it. An equality assertion on the whole list, owned by this
   phase, is what makes the removal fail.
4. **Red: the size ceiling.** `tests/monitoring/test_thresholds.py` (**the directory does not exist
   and this step creates it**), asserting that a `MonitoringService` built with default settings
   carries a threshold with key `db.hypertable_size.heatmap_columns`, `op == "gt"` and
   `value == 8 * 1024**3`.
   → verify: red.
   **Mutation:** drop the threshold, the test fails; set it to 8 GB decimal rather than 8 GiB, the
   value assertion fails.
   **Gate 2 M6:** the ceiling was a new guard with no test and no reachable instrument, which is
   exactly the shape `pin-the-defect` exists to refuse.
5. **Red: the harness.** `scripts/test_migrations_timescale.ps1`, committed alone.
   - Extract the revision check into `Assert-HeadRevision([string]$expected)` and call it with the
     current head rather than a literal, so the harness stops going stale one revision at a time.
   - Add `Assert-0035Applied`: `'public.heatmap_columns'` in `$expectedHypertables` (`:33-43`, which
     holds nine today), plus a per-table retention assertion **copying the exact-interval pattern
     already in `Assert-0016Objects` at `:86-94`**, with `hypertable_name='heatmap_columns'` and
     `(config->>'drop_after')::interval = INTERVAL '7 days'`, and the matching
     `proc_name='policy_compression'` row.
   - Add `Assert-0035Reverted`: after `downgrade -1`, the table is gone, both jobs are gone, and
     0022's objects are **still present**. Replace the `Assert-0022Reverted` call in the idempotence
     block (`:348-372`) with this, keeping 0022's object assertions where they still hold.
   → verify: red for the right reason, which is that 0035 does not exist yet. Anything else red here
   is A0's pre-existing STOP and is the operator's.
   **Gate 2 BL3, half disputed.** Its first half is right: rev 2 handed over a two-literal swap
   (`'0022'` to `'0034'`, `'0021'` to `'0033'`), which is stale again at 0036. Its second half,
   "the harness cannot assert a per-table policy even after it is fixed", is **wrong**, and
   `Assert-0016Objects:86-94` is the counter-evidence; only the generic block at `:297-305` is weak,
   and A3 does not use it.
6. **Code: the three settings, in one commit.** `heatmap_store_enabled: bool = False`,
   `heatmap_store_max_read_bytes: int = 8388608` and `retention_heatmap_days: int = 7`, all three
   into `Settings` (`config.py:506-554`), the last beside the other eleven `retention_*_days` fields
   at `:535` and `:541-550`.
   → verify: `PYTHONPATH=src python -m pytest tests/test_config.py -q`.
   **Gate 2 BL7:** rev 2 created two of these in A3 and left the third to be discovered, and A4's own
   red test then went red for the wrong reason. `Settings` carries `extra: "ignore"` (`:554`), so a
   missing field does not raise on load; it reads as a silently absent flag, which is the hardest
   version of this bug to see. One step, all three, before anything reads any of them.
7. **Code: the model and every registry that has to know about it.** `HeatmapColumnModel` in
   `core/models.py` beside `MbpSnapshotModel` (`:389-396`), same shape: composite primary key, no
   surrogate id. Columns: `ts TIMESTAMPTZ` (A-D26), `instrument TEXT`, `tier SMALLINT`,
   `band_ticks INTEGER`, `level_count INTEGER`, `dropped INTEGER`, `frame BYTEA`. Then
   `"heatmap_columns": HeatmapColumnModel` into `_TABLES` (`recorder/batch_writer.py:76`);
   `("public", "heatmap_columns", int(getattr(settings, "retention_heatmap_days", 7)))` into
   `_retention_policy_targets` (`main.py:1086-1106`); `"heatmap_columns"` into
   `_HYPERTABLE_SIZE_TABLES` (`monitoring/service.py:232-241`) and the 8 GiB threshold into
   `self._thresholds` (`:279-288`); and **`"heatmap_columns"` into `PREEXISTING_MIGRATION_TABLES`
   in `tests/test_core_postgres_migration.py:11-30`**.
   → verify: steps 1 to 4 go green;
   `PYTHONPATH=src python -m pytest tests/heatmap tests/monitoring tests/test_coverage_audit.py tests/test_core_postgres_migration.py -q`.
   **Gate 2 M1**, which neither rev 2 nor gate 1 enumerated and which codex proved by running the
   suite: `test_0005_covers_all_core_model_tables_not_already_migrated` (`:57-67`) walks every model
   in `Base.metadata` and fails on any table not either covered by migration 0005 or listed in
   `PREEXISTING_MIGRATION_TABLES`. Adding the model breaks it. The repair is one line and it belongs
   in the same commit as the model, because a commit that leaves it red is a red baseline for
   everything after it.
   **Also repaired in this commit, and this is the m6 work rev 2 scheduled:** `tests/test_coverage_audit.py`
   drives `reconcile_retention_policies` through a `_FakeSession` whose `_rows_by_table.get(...)`
   returns `None` for any table it does not enumerate (`:81-84`), and `None` means "no policy" and
   therefore "add one". So `test_retention_reconcile_updates_changed_and_missing_policies` (`:188`),
   `test_retention_reconcile_schema_qualifies_booksmart_data_table` (`:222`) and
   `test_retention_reconcile_noops_when_policies_match` (`:243`) fail on exact equality. Extend
   `_all_policies_match_rows()` (`:171-185`) and `_full_retention_settings()` (`:155-168`) to include
   the new table. **Extended, never loosened**: the three assertions must still be exact.
8. **Code: migration 0035.** `alembic/versions/0035_heatmap_columns.py`, `revision = "0035"`,
   `down_revision = "0034"` (`alembic/versions/0034_svi_composition_buy_pct.py` is the current head).
   ```sql
   CREATE TABLE public.heatmap_columns (
       ts            TIMESTAMPTZ  NOT NULL,
       instrument    TEXT         NOT NULL,
       tier          SMALLINT     NOT NULL,
       band_ticks    INTEGER      NOT NULL,
       level_count   INTEGER      NOT NULL,
       dropped       INTEGER      NOT NULL,
       frame         BYTEA        NOT NULL,
       PRIMARY KEY (ts, instrument, tier)
   );
   SELECT create_hypertable('public.heatmap_columns', 'ts',
                            chunk_time_interval => INTERVAL '6 hours',
                            create_default_indexes => FALSE);
   ALTER TABLE public.heatmap_columns SET (
       timescaledb.compress,
       timescaledb.compress_segmentby = 'instrument, tier'
   );
   SELECT add_compression_policy('public.heatmap_columns', INTERVAL '12 hours');
   SELECT add_retention_policy('public.heatmap_columns', INTERVAL '7 days');
   ```
   Downgrade drops the table, which removes both jobs with it.
   → verify: `alembic upgrade head` against a scratch database completes, then `downgrade -1` and
   `upgrade head` again.
   **Gate 2 M12:** rev 2 described this table in prose in three places and defined it nowhere, so the
   column types, the nullability and the PK order were all inferred. The block above is the
   definition and the model in step 7 must match it exactly.
   **Gate 2 M10:** the compression pattern is `alembic/versions/0013_data_repository.py:105-129`, not
   0016. `add_compression_policy` on a table that has never had `timescaledb.compress` set fails, and
   0016 is a policy-only migration for tables that already had it. `segmentby` is `instrument, tier`
   per A-D13.
   **Six-hour chunks** give 28 live chunks at a 7-day retention, about 86,000 rows and 82 MB each at
   the measured N, so retention expires in 6-hour steps instead of dropping nothing until a default
   7-day chunk ages out.
9. **Green the harness.** Run `scripts/test_migrations_timescale.ps1` end to end, including the
   `downgrade -1` and re-upgrade idempotence legs.
   → verify: green, which is success criterion 2. **This is the run that needs A0's STOP resolved
   first**, and it is the only step in A3 that does.

### A4. Wire it in, deploy, turn it on

1. **Red test, committed alone.** `tests/heatmap/test_store_wiring.py`, exercising the construction
   block as a unit.
   - `test_writer_constructed_when_only_heatmap_store_enabled`: with
     `recorder_enabled=False, heatmap_store_enabled=True`, `heatmap_writer` is not `None`.
   - `test_batch_writer_is_none_when_recorder_disabled`: with the same configuration,
     **`batch_writer is None`**. This is gate 2 BL1 pinned at the only place it can be pinned, on
     the name the ~25 downstream gates actually read, rather than on a flag they do not read.
   - `test_capture_recorder_and_coverage_tracker_are_none_when_recorder_disabled`: same
     configuration, both `None`, which is rev 1's carve-out kept.
   - `test_both_writers_are_the_same_object_when_both_enabled`: with both flags on, `batch_writer is
     heatmap_writer`, so there is one queue and one flush loop.
   - `test_sampler_not_started_when_store_disabled` and `test_warn_logged_when_store_disabled`
     (A-D20, m9).
   → verify: red.
   **Mutations:** drop `or heatmap_store_enabled`, test 1 fails; assign the hoisted writer straight
   to `batch_writer`, test 2 fails, which is exactly the rev 2 defect; construct a second
   `BatchWriter` for the store, test 4 fails; construct `CaptureRecorder` outside the nested
   `recorder_enabled` block, test 3 fails; start the sampler unconditionally, test 5 fails.
2. **Code.** In `main.py:1850-1889`: widen the outer condition to
   `postgres_ready and feed_mode == NATS and (recorder_enabled or heatmap_store_enabled)`, assign the
   construction to a new local `writer`, then bind `batch_writer = writer if recorder_enabled else
   None` and `heatmap_writer = writer if heatmap_store_enabled else None`, and keep
   `coverage_tracker` and `capture_recorder` inside a nested `if recorder_enabled:`. Replace
   `batch_writer.stop()` at `:6218` with `writer.stop()`. Construct and start the `ColumnSampler`
   task when `heatmap_store_enabled and postgres_ready and feed_mode == NATS`, binding its `emit` to
   `heatmap_writer.add("heatmap_columns", row)`; otherwise log `heatmap.store_disabled` once at
   WARNING, naming the flag.
   → verify: **full suite**, `PYTHONPATH=src python -m pytest tests -q` plus
   `python -m ruff check src scripts tests`, against A0's numbers. This is one of only two
   full-suite runs in the plan.
3. **Compose plumbing, default off, all three services.** Add `HEATMAP_STORE_ENABLED: "false"` to the
   per-service `environment:` block of `booksmart` (`docker-compose.yml:2`), `booksmart-es` (`:65`)
   and `booksmart-nq` (`:104`). **Not to `.env.prod`**, which all three share and which cannot
   express a per-product rollout.
   → verify: `docker compose config` renders the three services with the variable present and false.
4. **Deploy, in `scripts/deploy.ps1`'s own order, because that is the tool that will run it.**
   `deploy.ps1:477-559` does: build the image (`:482`), tag it (`:491-496`), run
   `run --rm --no-deps booksmart alembic upgrade head` **from the freshly built image** (`:544`),
   then `up -d` on all services (`:556`). So the sequence is **build, then migrate, then recreate**,
   and 0035 is applied by the deploy itself rather than by hand beforehand.
   → verify: the deploy's own migration gate reports head `0035`.
   **Gate 2 M11, and it also corrects the hazard rev 2 named.** Rev 2 prescribed migrate-then-build,
   which `deploy.ps1` cannot do, because its migration step runs *from the image it just built*.
   Rev 2 also cited the migration-0028 hazard as "a rebuild that lands before the migration means
   every insert fails", and that is the wrong half: a **build** starts nothing and is harmless before
   a migration. What must not precede the migration is the **recreate**. `deploy.ps1` already orders
   it correctly and says so in its own comment at `:498-509`. The all-services recreate at `:556` is
   inert here because step 3 ships the flag false everywhere.
5. **Turn it on for one product.** Set `HEATMAP_STORE_ENABLED: "true"` on one service in
   `docker-compose.yml` and `docker compose up -d <that service>`.
   → verify, and these are four of the eight success criteria at once: a 60-second window holds
   exactly 60 tier-0 rows with no gap and no duplicate `(ts, instrument, tier)` (criterion 3);
   `dropped` reads in the low single digits per column, consistent with §64's measured 1.605% on NQ
   and 1.397% on GC (`docs/heatmap-feasibility.md:6415`) against 203 and 192 levels per column
   (criterion 5, and **a reading in the hundreds is a STOP**, because it means the band or the mid
   is wrong and the picture is missing liquidity that exists); `timescaledb_information.jobs` shows
   the retention and compression jobs (criterion 1); `db.hypertable_size.heatmap_columns` is
   non-zero.
6. **Then the other two products, one at a time**, with the same verification on each. Then harvest
   after 24 hours: compare the measured table size against the A. Sizing table's prediction at the
   harvested N, and record the delta in `docs/heatmap-feasibility.md` and
   `docs/market-dynamics-ledger.md`. Confirm the matching `!docs/<file>.md` lines are in
   `.gitignore` first, because `docs/` is ignored; both files already have theirs, at `:113` and
   `:94`.
   → verify: both files modified and tracked; the delta stated as a number, not as "about right".
7. **The weekend test (success criterion 8, restored from rev 1; gate 2 M7).** On the first Saturday
   after step 6, with the market closed since Friday 21:00Z, issue a `get_heatmap_columns` request
   for the trailing 72 hours on each product.
   → verify: columns spanning the whole of Friday's session are returned and decode; and **record
   which of A. Goal criterion 8's three outcomes occurred** across the closed period, with the
   `level_count` and `dropped` profile as the evidence. Write the result to
   `docs/heatmap-feasibility.md` and `docs/market-dynamics-ledger.md`; it is a fact about how the
   tape behaves at a session close and it is not recorded anywhere today. **If the book froze,
   STOP and hand the `age_s` decision to the operator** rather than implementing an age filter,
   because a wall that is 63 hours stale being drawn at full intensity is a correctness question
   about the picture, not a tuning parameter.

**`.env` snippet for the operator (never written from code).** Note the two `HEATMAP_STORE_*`
variables belong in `docker-compose.yml`'s per-service `environment:` blocks, per A4 step 3, because
`.env.prod` is shared by all three products and cannot express a staged rollout. This snippet is for
a single-product or local run.

```
# Persisted heatmap column store (A). Default is OFF, because the precondition
# is migration 0035. Turn it on only after the migration has been applied.
HEATMAP_STORE_ENABLED=true
HEATMAP_STORE_MAX_READ_BYTES=8388608
RETENTION_HEATMAP_DAYS=7
```

### A5. The read path

**The contract this phase implements is A-D24 and it is written out there in full.** Rev 2 had no
request contract at all, which is gate 2 BL6 and is one of the nine things rev 1 had and rev 2 lost:
rev 1 carried both the read payload shape and the server-side tier-selection table, and neither
survived. A5 and A7 are not implementable without them.

1. **Red test, committed alone.** `tests/websocket/test_heatmap_history_action.py`.
   - `test_reply_is_json_serialisable`: `json.dumps(reply)` does not raise. This is the direct pin
     on B1, and the mutation that kills it is returning raw bytes, which fails with exactly the
     `TypeError: Object of type bytes is not JSON serializable` the council demonstrated.
   - `test_base64_frames_are_byte_identical_to_stored`: M7's read half, against the same golden
     bytes A1 pinned in `tests/fixtures/heatmap/bkh2_golden.bin`.
   - `test_server_selects_the_tier` (A-D24): a 3-day span with `max_columns = 2600` selects tier 4
     (259,200 / 256 = 1,012 <= 2,600, and tier 3 gives 4,050 > 2,600); a 10-minute span selects
     tier 0 (600 <= 2,600). A request naming a tier is rejected, because the client does not choose.
   - `test_max_columns_is_clamped`: 0 clamps to 200, 999,999 clamps to 4,096.
   - `test_range_is_closed_at_the_top`: a column whose `ts` equals `to_ms` **is** returned; a column
     whose `ts` equals `from_ms` is **not** (A-D17, A-D26, B8). The identical inequality is asserted
     from the other side in A6.
   - `test_truncation_keeps_the_newest_columns` (A-D24): with more columns than the cap, the
     returned set ends at `to_ms` and not at `from_ms`.
   - `test_next_before_is_oldest_minus_one_and_pages_without_gap` (A-D24): page 1 then page 2 with
     `to_ms = next_before` returns a contiguous set with no column repeated and none skipped.
   - `test_rejects_unresolvable_instrument_root`: `BadRequestError` (A-D16, M12).
   - `test_tick_size_and_row_count_are_in_the_reply` (A-D24, gate 2 M3): a GC request served by an
     NQ-bound server returns `tick_size == 0.10`, not 0.25, and `row_count == 1024`.
   - `test_byte_cap_binds_before_column_cap_at_large_n` (A-D15).
   → verify: red, unknown action.
   **Mutations:** return bytes, test 1 fails; re-encode the frame instead of returning the stored
   bytes, test 2 fails; pick the largest tier always, the selection test fails; make the range
   exclusive at the top, the closed-range test fails; order ascending with the limit instead of
   descending-then-reversing, the truncation test fails; use `oldest` rather than `oldest - 1` as
   the cursor, the paging test fails on a repeated column; resolve `tick_size` from the serving
   instrument, that test fails; apply only the column cap, the byte-cap test fails.
2. **Code.** `src/booksmart/heatmap/repository.py` plus a `get_heatmap_columns` branch in
   `_dispatch_history_action` (`websocket/server.py:1279-1338`), which already handles
   `BadRequestError` and `_UnknownAction` and already authenticates at `:1146`. The in-repo precedent
   for a paged history action is `get_bars` in the same function, which clamps with
   `max(1, min(int(msg.get("limit", 1500)), 5000))` and lets a `before` cursor win over `end`;
   A-D24's clamp and cursor follow the same shape deliberately, so the two actions do not need two
   mental models.
   → verify: `PYTHONPATH=src python -m pytest tests/websocket -q`.
3. **One live observation, not an assumption** (council open question 3). Connect a client, read the
   negotiated WebSocket extensions, and confirm whether permessage-deflate is active; record the
   on-wire size against the raw size for one real reply. Raise the client's incoming cap above its
   1 MiB default first, or the observation fails for the wrong reason.
   → verify: recorded in `docs/heatmap-feasibility.md`. **If deflate is not active, A-D14 does not
   change**, because the alternatives were rejected on blast radius rather than on bytes; what
   changes is that the 1.334x is paid in full on the wire, and that belongs in the record.

### A6. The TypeScript decoder and the join

1. **Red vitest, committed alone.** `frontend/src/features/heatmap/bkh2.test.ts`.
   - The fixture is **`tests/fixtures/heatmap/bkh2_golden.bin`, the exact file A1 wrote**, reached by
     a relative path four levels up from `frontend/src/features/heatmap/`. That one shared file is
     success criterion 4 and it is the only mechanism that keeps two codecs in step; two
     independently written decoders with two independent fixtures prove nothing about each other
     (gate 2 M5).
   - `test_offset_1023_writes_the_last_row`: assert `dense[1023 * 2]` is the expected value and
     `dense.length === 2048`. This is B9's exact hazard: a typed-array out-of-range write is
     silently dropped in JavaScript, so rev 1's 1,025-row band would have lost the top row of every
     column with no error raised anywhere.
   - `test_header_only_frame_yields_all_zero_dense` (A-D10): a frame with `level_count === 0` gives
     a 2048-entry zero array, `row_count === 1024`, and `NO_MID` surfaced in the flags.
   - `test_unseeded_bit_is_surfaced_not_applied`: the decoder returns the flags and does **not**
     zero the payload, because applying POC D10's render rule is the renderer's job (A-D19).
   - `test_join_dedupes_at_the_boundary`: history `ts <= t_join`, live `ts > t_join`, a column
     exactly at `t_join` appears once. Same inequality as A5's test, stated once in A-D17.
   **Mutation:** treat `row_count === 0` as the header-only marker, the header-only test fails,
   which is the guard on gate 2 M8's repair.
2. **Code.** `frontend/src/features/heatmap/bkh2.ts`, returning `{header, dense}` where `dense` is a
   `Uint16Array(2048)` in BKH1's interleaved order, so the POC's `texSubImage2D` path takes it
   unchanged.
   → verify: `cd frontend && npx vitest run src/features/heatmap`, plus
   `npm run check:no-legacy-client`, because new frontend files are exactly where a `client/`
   reference creeps back in. **eslint carries 16 pre-existing errors in this tree**, so a clean lint
   is not available as a gate here; vitest is.

### A7. `fetchHeatmapHistory`, the producing half of the handoff

1. **Red vitest, committed alone.** `frontend/src/features/heatmap/fetchHeatmapHistory.test.ts`,
   against a mocked client. The helper's own signature is `fetchHeatmapHistory(client, {instrument,
   fromMs, toMs, maxColumns?})`, mirroring A-D24 exactly so the two halves cannot drift.
   - pages on `next_before`, passing it back as the next `to_ms`, until `truncated` is false;
   - stops at a page cap and reports the shortfall rather than looping;
   - returns decoded dense columns in ascending `ts` order across page boundaries, with no repeat
     at a boundary, which is A-D24's cursor rule seen from the client;
   - carries `tick_size`, `row_count` and `tier_seconds` out of the reply envelope to the caller, so
     the POC's mount needs no second product lookup (gate 2 M3);
   - surfaces a `BadRequestError` reply as an error rather than as an empty array.
2. **Code.** `frontend/src/features/heatmap/fetchHeatmapHistory.ts`.
   → verify: `cd frontend && npx vitest run src/features/heatmap`.
3. **STOP. A ends here and draws nothing.** R1 at the top of this document is the ruling that gives
   these columns a consumer. Until it lands, A7's output has no caller and A ships as a data
   capability with no picture. **Do not add a renderer here to close the loop**; that is option 2 of
   R1 and it was rejected, because it builds the POC plan's engine a second time.

## A. Risks and escalation

- **`xhigh` is required for A3 and A4, with `opus-reviewer`, and this plan calls for it explicitly.**
  A3 is a schema migration against the production Timescale volume at `D:/booksmart-data/pgdata`,
  which is both a schema migration and an irreversible data operation on its downgrade path; A4
  changes the live product process, starts a new writer inside it and touches the concurrency of the
  startup block that owns `BatchWriter`. Those are three of the four escalation surfaces at once.
  A1, A2, A5, A6 and A7 are `high`. Separately, the **plan-level re-gate is the two-model council**,
  per the operator's ruling, scoped to the changed sections plus the composition axis; rev 3
  rewrote most of Part A, so all of Part A is in that scope.
- **A test was already failing before this work started.** A0 step 2's STOP: the migration harness
  hard-codes `0022` as head against a repository head of `0034`. **This is a defect surfaced, not a
  defect patched**, per the no-autonomous-fixes rule; A3 step 5 states the repair in full so the
  operator's decision is one word, and the repair does not get written until that word arrives. It
  blocks A3 step 9 only, which is narrower than rev 2 believed, but step 9 *is* success criterion 2,
  so the criterion stays unmet until it is ruled.
- **The downgrade is destructive and the data is not re-derivable.** `downgrade` drops
  `heatmap_columns` and every column collected since the upgrade. The book is persisted nowhere else:
  `mbp_snapshots` cannot reconstruct it (§65.3, single-level deltas with 54 of 55 discarded), and the
  history plant deletes expired contracts. The harness exercises `downgrade -1` on a throwaway
  container on port 5439 with a scratch volume. **Never run `alembic downgrade` against production to
  undo this.** If the table must go, that is an operator decision with an export first.
- **The sizing rests on a lower bound.** §64's probe was passive and unseeded, so both 203 levels per
  column and the 1.5% out-of-band rate are **lower** bounds; a seeded book holds more levels and more
  of them may fall outside the band. C3 step 14's harvest converts the bound into a number, and it is
  ordered **before** A4 for exactly that reason. If the seeded count is much higher, the sizing table
  moves, A-D15's byte cap binds sooner, and the TOAST crossover near N = 480 may be crossed. None of
  that breaks the design; all of it has to be re-run rather than assumed.
- **Truncation still rounds down, once.** B5's compounding is gone, but one integer division still
  loses a level whose time-weighted mean is below 1: at tier 4 a size-1 level resting for 3 of 256
  seconds renders as absent. That is a property of an integer palette, it is single-step and bounded,
  and half-up rounding is **not** adopted per the operator's ruling. Named here so it is not
  rediscovered later as a defect.
- **A restart loses the in-flight partial bucket, up to 255 seconds of one tier-4 column.**
  *Restored from rev 1; rev 2 dropped it (gate 2 m7), and gate 2 settled it at a weakened severity
  rather than at rev 1's.* The tier accumulators are in memory and are not checkpointed, so a
  process restart discards whatever has accumulated since the last emit at each tier: up to 3 s at
  tier 1 and up to 255 s at tier 4. **What weakens it** is that the loss is now visible rather than
  silent: the bucket that follows the restart carries a short `source_count` and bit6 PARTIAL
  (A-D5), so a reader can tell a thin bucket from a quiet market. **What it still costs** is that
  the bucket spanning the restart is simply absent, because nothing emits it, and a gap at a fixed
  epoch-aligned address is what A-D3 chose over a shifted series. No checkpointing is proposed: the
  state is at most 256 seconds old, the store is gap-tolerant by design
  (`docs/heatmap-feasibility.md:6500`, §65.5), and a durable accumulator would be a second
  persistence path for a value that is cheap to lose.
- **A-D19 diverges from POC D10 on purpose**, and a renderer written against D10 that is fed BKH2
  without checking bit1 will draw a book that was never confirmed to exist. The mitigation is that
  the bit travels in the frame and A6's fourth test pins that the decoder surfaces it rather than
  applying it. The residual exposure belongs to R1's renderer, which is not this plan's to write.
- **The store adds a writer to a live product process.** It is off by default (A-D20) and it never
  runs on the tick path (A-D1), but it does make the system more active on a live path, which the
  standing "no shadow launch" ruling says must be flagged before it ships. Flagged.
- **Migration required (A3) and a product image rebuild required (A4).** No bridge change, no Rithmic
  path change, no `BaseFeed` or `BaseOptionsFeed` change, no protobuf shape change. No STOP condition
  other than the harness one above is engaged by Part A.
- **The alarm A-D21 delivers is a size ceiling, not a growth alarm.** Stated twice on purpose,
  because it is the kind of distinction a summary rounds off. A slow leak that stays under 8 GiB will
  not fire it. The **7-day** retention is the actual size control; the ceiling catches the retention
  policy being absent or the band being widened without re-planning. **Moving retention from 3 days
  to 7 changes the headroom and the number is stated rather than left implied:** at the measured
  N = 203 the 7-day steady state is 2.134 GiB, so 8 GiB is 3.7x it rather than 8.7x, and the 7-day
  maximal-occupancy case of 9.525 GiB would trip it. That is the intended behaviour, not an
  oversight. A book saturating all 1,024 rows on one side continuously for a week is not a design
  case, it is a runaway, and a WARNING is the correct response to it.
- **Two sessions share this working tree with no branches.** Commits are path-scoped;
  `docs/work-inventory.md` and `.gitignore` are never staged wholesale; a `Dnnn`, if one is needed,
  is allocated from `docs/work-inventory.md` immediately before the edit that uses it.
- **R1 is unresolved and A ships with no consumer for its output.** That is a known, named and
  accepted state. It is the one thing in this plan a reviewer should not read as an oversight.

---

## Ordering across the two parts

**Nothing below starts until two things happen:** the operator lifts the standing implementation hold
(`tasks/operator-rulings.md`, "Hold off on implementation for now"), and rev 3 passes the re-gate,
which the operator ruled is the **two-model council again**, scoped to the changed sections plus the
composition axis. Rev 3 rewrote most of Part A, so all of Part A is in that scope.

### Schedule semantics, stated because gate 2 asked (open question 3)

**The `Blocked by` column is authoritative. The `Order` column is display order and nothing else.**
Two rows with the same blockers may run in either sequence or at the same time, and a lower `Order`
number confers no permission to start. Rev 2 left this implicit, which is what let its composition
claim be read as a guarantee.

### The dependencies that actually bind

Most of the two parts are independent. Four links are real:

1. **A2 depends on C3 steps 8 and 9.** The sampler reads `OrderBook.seed_state()`, which is C-D7's
   three-state model, and A-D19 writes one flag bit per state. This is the only hard code dependency
   between the parts, and it runs C to A, not A to C.
2. **A4 wants C3 step 14's harvest.** The sizing rests on §64's passive, unseeded lower bound of 203
   levels per column (`docs/heatmap-feasibility.md:6415`, and §64.2 says so in its own words); the
   harvest on a seeded book is what turns that into a number.
3. **A3 depends on A0 step 2 being ruled**, because the migration harness is part of its
   verification and the harness is red today for a pre-existing reason. **Only A3's step 9 is
   blocked by it**; steps 1 to 8 are pytest and a scratch database and run regardless. That
   narrowing is new in rev 3 and it comes from BL2's repair.
4. **A7 wants R1 ruled**, not to be built, but for its output to have a caller.

Everything else can run in either order or at the same time.

### The file collision set, which is the part rev 2 got wrong

**Gate 2 BL5.** Rev 2 claimed the schedule permits no two concurrent rows to touch the same file,
named a pair that cannot collide, and missed the pair that can. Rev 3 states the set instead of the
claim.

**Two files are touched by both parts: `src/booksmart/main.py` and `src/booksmart/config.py`.**
Nothing else is shared. Part C otherwise lives in `services/rithmic-bridge/`,
`src/booksmart/feeds/rithmic/` and `src/booksmart/feeds/nats_feed.py`; Part A otherwise lives in
`src/booksmart/heatmap/`, `src/booksmart/core/models.py`, `src/booksmart/recorder/batch_writer.py`,
`src/booksmart/monitoring/service.py`, `alembic/versions/` and `frontend/`.

**The real mutex is A3's `Settings` and `main.py` edits against C3's.** Both add fields to the same
`Settings` class and both edit the same startup region of `main.py`. Two sessions editing that pair
concurrently on one working tree with no branches get no warning at all, which is the standing
hazard this repository already carries.

**So the rule is one sentence: A3 steps 6 and 7 and C3's Python steps do not run concurrently.**
Everything else in the two parts may. A3's `Settings` edit is deliberately a single atomic step
adding all three fields at once (A-D20, gate 2 BL7), which shrinks the window to one commit.

### The one scheduling decision worth stating

**Pull C3 steps 8 and 9 ahead of C2.** Part C numbers its steps in its own dependency order, which
puts the `OrderBook` seed-state work after the C2 gate. The cross-part schedule moves it before,
because A2 blocks on it and it is gate-independent: steps 8 and 9 add state and `mark_unseeded()`
calls at existing trigger sites, they touch neither the bridge nor the subscription behaviour, and
they carry their own red tests. Nothing in Part C forbids the move.

**The consequence is the important part: a failed C2 gate does not stop A.** C2 gates the *reseed*,
not the *state model*. If Rithmic withholds the second image, C3 steps 10 to 13 do not ship and C
stops there, while C3 steps 8 and 9 stay, because they are correct regardless and A needs them. A
then proceeds with two honest caveats rather than one: columns persisted in the first minutes after a
Python restart are an under-filled book and say so per column through their flag bits, and the sizing
stands on §64's lower bound with no seeded harvest to confirm it. A does not become wrong without C.
It becomes less complete, and every column records which.

### The schedule

| Order | Work | Runs at | Blocked by |
|---|---|---|---|
| 1 | **C0 and A0 baselines**, one run serving both, plus A0 step 2's harness observation | `high` | the implementation hold, the re-gate |
| 2 | **A0 step 2 STOP handed to the operator** (harness stale head) | operator | step 1 |
| 3 | **C1**, bridge `reseed` plus `cmd.DelayMs`, deployed inert | `xhigh` | step 1 |
| 3p | **A1**, the codec, in parallel with C1; no dependency on C at all | `high` | step 1 |
| 4 | **C3 steps 8 and 9**, the three-state seed model, pulled ahead of the gate | `xhigh` | step 1 |
| 5 | **C2**, the deciding measurement. **STOP GATE** | `xhigh` | step 3 |
| 6a | **C3 steps 10 to 13**, the reseed module and the live rollout, only if the gate passed | `xhigh` | step 5 |
| 6b | **A2**, the sampler and the rollup | `high` | steps 3p, 4 |
| 7 | **A3 steps 1 to 8**, the red tests, the settings, the model and migration 0035 | `xhigh` | step 6b. **Not** step 2 |
| 7g | **A3 step 9**, the harness run that closes success criterion 2 | `xhigh` | steps 2, 7 |
| 8 | **C3 step 14**, harvest D7's seeded geometry into the feasibility doc and the ledger | `high` | step 6a |
| 9 | **A4 steps 1 to 6**, wire in, deploy, turn on, harvest the 24-hour size | `xhigh` | steps 6b, 7, and 8 where it exists |
| 9w | **A4 step 7**, the weekend test (success criterion 8) | `high` | step 9, and a Saturday |
| 10 | **A5**, the read path plus the deflate observation | `high` | steps 7, 9 |
| 11 | **A6**, the TypeScript decoder and the join | `high` | steps 3p, 10 |
| 12 | **A7**, `fetchHeatmapHistory`; then STOP | `high` | step 11 |
| any | **R1 ruled**, so A7's output has a consumer | operator | wanted by 12, blocks nothing before it |

Read this table with the semantics stated above: `Blocked by` binds, `Order` does not.

### If the two tracks are worked by two sessions

**The collision set is `{src/booksmart/main.py, src/booksmart/config.py}` and the mutually exclusive
pair is A3 steps 6 and 7 against C3's Python steps.** That is stated in full in "The file collision
set" above and is not repeated here. What rev 2 wrote in this position, that the only exception is
`main.py` and the pair is C3 step 11 against A4's wiring, was wrong twice over: it missed
`config.py`, where both parts add `Settings` fields, and it named a pair the schedule already
serialises, since A4 is blocked by A3 which is blocked by A2 which is blocked by C3's step 9.

The second collision is documentary rather than code: `docs/heatmap-feasibility.md` receives C2's
result, C3's harvest, A4's size delta, A4's weekend result and A5's deflate observation, and it is
the file a council agent was reading when an earlier ruling had to be routed elsewhere to avoid
editing underneath a reader. Append to it; never rewrite a section of it while another agent holds
it.
