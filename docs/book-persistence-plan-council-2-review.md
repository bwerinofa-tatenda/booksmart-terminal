# Council gate 2, `tasks/book-persistence-plan.md` rev 2, scoped re-gate

**Subject:** `tasks/book-persistence-plan.md` at `4132e2f` (the file is unmodified at review time; repo
HEAD moved to `1d05612` through unrelated docs commits by the other session).
**Scope, per the operator's 2026-08-14 ruling:** the whole of `# PART A`, `## Ordering across the two
parts`, `## Open, needs a ruling` (R1) including the narrowing paragraph, the composition axis, and the
paragraph added to point 3 of the ruling box in `docs/heatmap-poc-plan.md` at `7481b43`. Part C, the
header, the change map as prose, the scope section and the working notes are out of scope and were read
for context only.
**Council legs:** Opus 5 (blind, first) and Codex `gpt-5.6-sol` at `high`.

This file is written in three appended sections, in the order they were produced, so that no leg can be
lost to a compaction and so that the blind leg is verifiably blind:

1. Leg 1, Opus, written to disk before the Codex dispatch.
2. Leg 2, Codex, raw output appended verbatim on return.
3. Consolidation, adversarial: every finding from both legs verified or refuted, with the cull stated.

---

# LEG 1: OPUS, BLIND

Written before any Codex output was requested or read.

## Method

Every file, line, symbol and arithmetic claim in Part A was checked against the tree with a command.
Two claims were checked by execution rather than by reading: the B5 rollup enumeration, and whether
adding `HeatmapColumnModel` to `core/models.py` breaks an existing test.

## Raw findings, leg 1

### L1-B1 (blocker). A4 step 12, A-D18. The BatchWriter hoist as written starts the capture recorder, the coverage tracker and 28 write paths when `RECORDER_ENABLED=false`

`tasks/book-persistence-plan.md:800` (A-D18) and `:1038-1042` (A4 step 12).

The plan says: "Hoist the BatchWriter construction (`main.py:1850-1861`) to `(recorder_enabled or
heatmap_store_enabled)`, leaving every downstream site on `recorder_enabled`."

Measured against the code:

- `main.py:1853-1857` is one `if` whose body runs to `:1889`. It constructs three things, not one:
  `batch_writer` at `:1861`, `coverage_tracker = CoverageTracker(batch_writer)` at `:1862`, and
  `capture_recorder = CaptureRecorder(batch_writer, nats_config.url, ...)` at `:1870-1888`. Changing
  that `if`'s condition changes when all three are built. `CaptureRecorder` is the thing that
  subscribes to the tick feed and writes `public.trades` and `public.bbo_quotes`, and it is connected
  unconditionally afterwards at `:5783-5785` (`if capture_recorder is not None: await
  capture_recorder.connect()`).
- The cited range `1850-1861` stops exactly at the `batch_writer = BatchWriter(...)` line, so the plan
  is precise about which line it means and silent about the fact that the governing `if` covers 28 more.
- **"Every downstream site stays keyed to `recorder_enabled` alone" is false about the current code.**
  Measured: `grep -c "batch_writer is not None\|batch_writer is None\|if batch_writer\|batch_writer and
  \|and batch_writer" src/booksmart/main.py` returns **28**. Not one of them reads
  `settings.recorder_enabled`. Fourteen are the indicator-event paths at `:1487` through `:1586`
  (`if runtime_flags.SEEDING_ACTIVE or batch_writer is None:`), which is A-D18's own "about twenty".
  The rest are `:1469`, `:3672`, `:3996`, `:4021`, `:4239`, `:4244`, `:4679`, `:4903`, `:4922`,
  `:5775`, `:5777`, `:6217`, `:6219`. They are keyed to `batch_writer is None`, which is a *proxy* for
  `recorder_enabled` that the hoist is precisely what breaks.
- So "stays keyed" cannot be achieved by leaving them alone. It requires an edit at up to 28 sites in
  `main.py`, which the plan does not schedule, does not enumerate and does not test.
- **A4 step 11's second test asserts an outcome the prescribed hoist makes false.**
  `test_recorder_only_sites_stay_off_when_recorder_disabled` says "with the same configuration, the
  `:4239` guard still evaluates to skip". `:4239` is `if bar_repo is None or batch_writer is None:`.
  After the hoist with `recorder_enabled=False, heatmap_store_enabled=True`, `batch_writer` is not
  None, so the guard does not skip and the data coverage audit runs. The only way to make that red
  test green is the unscheduled edit above.

Why it is wrong: A-D18 identifies the hazard correctly and then answers it with a statement of intent
rather than a mechanism. A4 step 12 is the phase that deploys into the live product process. Under the
literal instruction, a heatmap-only configuration starts a second live tick subscriber and about twenty
indicator write paths with nothing in the plan saying so.

Suggested fix: split the block. Construct `BatchWriter` under `postgres_ready and feed_mode == NATS and
(recorder_enabled or heatmap_store_enabled)`; keep `CoverageTracker` and `CaptureRecorder` under
`recorder_enabled` as a nested condition. Then introduce one predicate, for example
`recorder_writes_enabled = settings.recorder_enabled and batch_writer is not None`, and convert the 28
`batch_writer is None` gates to it as scheduled, enumerated work inside A4 step 12, with a test that
counts the surviving raw `batch_writer is None` gates rather than one that checks a single guard.
A-D18's "production is unaffected today" is correct and does not reduce the severity, because the plan's
own `.env` snippet for A4 turns the store on and staging carries `RECORDER_ENABLED=false`.

### L1-B2 (blocker). A-D10 and A-D19 specify two different encodings for the same bit and the same physical situation, and two A2 tests pin both

`tasks/book-persistence-plan.md:792` (A-D10) against `:801` (A-D19), tested at `:966-972`.

- A-D10, last link of the mid fallback chain: "else emit a header-only frame with `row_count = 0` and
  the UNSEEDED bit set."
- A-D19: "`UNSEEDED`: **bit1 set, `row_count = 1024`, and the levels ARE stored.**"

Bit1 is UNSEEDED in both. `row_count` is 0 in one and 1024 in the other. The physical situation is the
same: the fallback chain reaches its last link only when the BBO is absent and there is no best bid and
no best ask, which means the level map is empty on both sides, which is the state an unseeded book is in.

A2 step 5 then writes both as red tests in one file:

- `test_mid_fallback_chain` (A-D10): "one case per link, including the carried mid expiring at 64 s
  into a header-only frame", so `row_count == 0` with bit1 set.
- `test_seed_state_flags` (A-D19): "UNSEEDED carries bit1 with `row_count = 1024` and its levels".

Whichever is written second has to be changed to match the code. That is the exact mechanism A-D17 was
written to eliminate three rows above, and the exact class of defect (B8, M8) that got rev 1 rejected.
The collision survives even with a stubbed book: a stub returning `SEEDED` with no resolvable mid gets
bit1 from A-D10 while A-D19's SEEDED case asserts "no state bit".

Suggested fix: one sentence. Either give "mid unresolvable" its own bit (bit7 is free, and the frame
carries a `reserved` u8 at offset 37), or state that a header-only frame is identified by `row_count == 0`
alone and carries only the flag bits that `seed_state()` returns.

### L1-M1 (major). A3 step 7 breaks a fourth existing test that neither rev 2 nor the first council enumerated, and its stated verification cannot detect it

`tasks/book-persistence-plan.md:989-993`.

Proven by execution, not by reading. Adding a public-schema `HeatmapColumnModel` to `core/models.py`
makes `tests/test_core_postgres_migration.py::test_0005_covers_all_core_model_tables_not_already_migrated`
(`:57-67`) fail:

```
assertion holds after adding the model? False
extra in model_tables: ['heatmap_columns']
```

The test computes `{name for name, table in Base.metadata.tables.items() if table.schema is None} -
PREEXISTING_MIGRATION_TABLES` and asserts exact equality against migration 0005's `CORE_TABLE_NAMES`
minus the Phase 11 drops. Any new public-schema model breaks it. The repair is one line: add
`"heatmap_columns"` to `PREEXISTING_MIGRATION_TABLES` at `:11-30`, following the block comment already
there at `:17` ("Phase B capture/storage tables are owned by migration 0013, not 0005").

Two things make this worse than a missed line item:

1. **A3 step 7's stated verification is vacuous.** It says
   `PYTHONPATH=src python -m pytest tests/test_migration_0013.py -q`, "which validates model metadata and
   the revision chain without a database and is the right instrument for this half only". Measured: that
   file drives a hard-coded `MODEL_SPECS` list of migration 0013's twelve models (`:33` onward) and
   three migration-0013-specific assertions (`:102`, `:108`, `:118`). It contains nothing that reacts to
   a new model or to a new `_TABLES` key. The step's `→ verify` passes whether or not the step was done.
   This is the same file A-D12 correctly rejects as the *migration* instrument, reinstated as the
   *model registration* instrument where it is equally inert.
2. **The plan's m6 section presents its enumeration as complete.** "the retention target list is pinned
   by three existing tests" is right about `_retention_policy_targets`, but the surrounding claim that
   the breakage is scheduled work rather than a surprise does not hold for Part A as a whole: this
   fourth break lands in A3 step 7, one step earlier, and sits red in the tree until A4 step 12's full
   suite. Two sessions share this tree, so the other session sees a red suite it did not cause, which
   is an AGENTS.md STOP condition firing on the wrong session.

Suggested fix: name `tests/test_core_postgres_migration.py:11-30` in A3 step 7 with the one-line repair,
and replace step 7's verification with something that can fail, for example asserting the model's
`__table__` primary key is exactly `{ts, instrument, tier}` and that `_TABLES["heatmap_columns"]` resolves.

### L1-M2 (major). The composition claim is wrong in both directions: the collision it names is already serialised by its own schedule, and the two that are reachable are unnamed

`tasks/book-persistence-plan.md:1251-1257`: "They touch disjoint files with **one** exception:
`src/booksmart/main.py`. C3 step 11 edits `connect_market_feeds` (`:5509`) and the first statement of
`process_feed` (`:5883`); A4 step 12 edits the BatchWriter construction (`:1850-1861`) and adds the
sampler task ... **those two steps must not run at the same time.**"

Checked against the plan's own schedule table at `:1233-1249`:

- **The named pair cannot be concurrent.** A4 is schedule row 9, blocked by "steps 6b, 7, and 8 where it
  exists". Step 8 is C3 step 14, blocked by step 6a, and 6a is C3 steps 10 to 13, which is where C3 step
  11 lives. So A4 is transitively after 6a whenever the C2 gate passes. When the gate fails, C3 steps 10
  to 13 never ship, so C3 step 11 does not exist. Either way the collision the plan warns about cannot
  occur.
- **A3 against C3 steps 10 to 13 is reachable and unnamed.** A3 is schedule row 7, blocked by steps 2
  and 6b only. 6a is blocked by step 5. There is no ordering relation between 6a and 7, so the plan
  explicitly permits them to run at the same time in two sessions.
- **They collide in `main.py`.** A3 step 9 edits `_retention_policy_targets` at `main.py:1086-1106`
  (verified: the function is exactly `:1086-1106`). C3 step 11 edits `:5509` and `:5883`. Same file, two
  sessions, no branches, no warning.
- **They also collide in `config.py`, which the plan says is disjoint.** A3 step 9 adds
  `retention_heatmap_days` to `Settings` (`config.py:535-550`). C3 step 11 adds three `book_reseed_*`
  fields to the same `Settings` class body (`config.py:525-551`). `Settings` is one class at
  `config.py:506-554`. That is a second code collision file and the plan states there is none.

Suggested fix: restate the collision set as `{src/booksmart/main.py, src/booksmart/config.py}`, name the
three colliding step pairs (A3 step 9 against C3 step 11 in both files, and A4 step 12 against C3 step 11
in `main.py` if the schedule is ever relaxed), and either serialise 6a and 7 in the schedule table or add
the explicit "not at the same time" rule to that pair.

### L1-M3 (major). `ts` is never defined, and it is the most load-bearing column in the table

`ts` is the primary key lead (A-D2), the Timescale partition column, the retention key, the read path's
range key, and A-D17's join key between the store and the live ring. Grepped across the whole of Part A:
it appears only as a name. Nothing says what instant it holds.

The frame table at `:825` says `epoch_ms` is "bucket close, epoch-aligned per A-D3", while A-D3's own
formula is `floor(epoch_s / period) * period`, which is the bucket **open**. Those are one period apart:
1 s at tier 0 and 256 s at tier 4. Nothing says `ts` equals `epoch_ms` either.

Why it matters concretely: A-D17 makes the partition `ts <= t_join` history and `ts > t_join` live, and
the live side is the POC's 50 ms ring. If a tier-4 column is stamped at bucket open and the ring is
stamped at sample time, the aggregate lands up to 256 s to the left of the liquidity it describes, and
nothing in A5 or A6's tests catches it because both sides assert the same inequality on whatever `ts` is.
Success criterion 3 ("exactly 60 tier-0 rows, one per epoch second") is satisfied by either choice.

Suggested fix: one row in the decision table. State that `ts = epoch_ms` and that both are the bucket
**close**, or both the open, and add it to A2 step 5's alignment test as an explicit assertion on the
value rather than only on the grid.

### L1-M4 (major). `column_idx` is carried in the BKH2 header citing POC D4, but D4 is hard-coded to 50 ms and to a day frame that A's tiers do not divide

`tasks/book-persistence-plan.md:824`: " 8    4   u32    column_idx     day-relative, per POC D4".

POC D4 (`docs/heatmap-poc-plan.md:462-485`) defines it as:

```
day_start_ms = now_ms - (now_ms % 86_400_000)
column_idx   = (now_ms - day_start_ms) // 50       # range 0 .. 1_727_999
```

The divisor is the POC's 50 ms live cadence, and D4 ships a client-side integrity check
`absIdx % 1_728_000 === column_idx` with `absIdx = Math.floor(epoch_ms / 50)` that depends on it, plus a
ring-slot rule `column_idx % 2400` that depends on `1_728_000 % 2400 === 0`.

Part A's tiers are 1, 4, 16, 64 and 256 seconds. It never says whether `column_idx` is computed in 50 ms
units (D4 literally, so tier 4 columns land at multiples of 5,120) or in tier-period units (which breaks
D4's integrity check and makes the address incomparable with the live ring). And 86,400 / 256 = **337.5**,
so the tier-4 grid does not align to UTC midnight at all: the day boundary lands 128 s into a tier-4
bucket on alternate days, so "day-relative" is not well defined for that tier under either reading.

This is not decorative. Success criterion 4 is "One frame, two decoders, identical output ... without it
a header field written in the wrong endianness passes every other test and fails only in a renderer that
this plan does not build". A field whose *semantics* are unstated fails the same way, one level up, and
A1's `test_header_field_offsets` will pin whatever the implementer chose.

Suggested fix: state the rule on the frame row. Either "`column_idx` is always in 50 ms units per D4,
so a tier-`k` column's index is a multiple of `period_ms / 50`" (which keeps D4's integrity check and the
ring slot), or drop the field from BKH2 and let `epoch_ms` carry the address, recording that BKH2
deliberately does not carry BKH1's `column_idx`.

### L1-M5 (major). A3 step 8 names migration 0016 as the compression precedent, and 0016 is the wrong precedent for a new table

`tasks/book-persistence-plan.md:996-997` and `:874-876`.

`alembic/versions/0016_retention_honesty_compression.py` only **replaces** policies on tables that are
already compressible: `_replace_compression` at `:49-51` is `remove_compression_policy` then
`add_compression_policy`, with no `ALTER TABLE`. The precedent for a *new* table is
`alembic/versions/0013_data_repository.py:116-125`, `_enable_compression`, which does:

```
ALTER TABLE {table} SET (timescaledb.compress, timescaledb.compress_segmentby = '{segmentby}');
SELECT add_compression_policy('{table}', INTERVAL '{compress_after}');
```

Following 0016 literally on `heatmap_columns` makes `add_compression_policy` fail, because compression is
not enabled on the hypertable. A second half compounds it: the plan specifies no `compress_segmentby`,
and `heatmap_columns` carries a three-column primary key `(ts, instrument, tier)`, so Timescale needs the
non-time key columns covered by segmentby or orderby. 0013's own values are the model here (`instrument`,
and `instrument, timeframe` for the two-key table at `:95`).

It fails loudly at A3 step 8's own scratch-database verify, so it is not a production hazard. It is
reported because the plan names a precedent that does the opposite of what the step needs, and because
success criterion 1 hangs on the compression job existing.

Suggested fix: cite `0013_data_repository.py:116-125` as the precedent and specify
`compress_segmentby = 'instrument, tier'`.

### L1-M6 (major). A3 step 9's two repair instructions are alternatives, not a sequence, and the half that "green" rewards leaves the new retention target unpinned

`tasks/book-persistence-plan.md:1006-1015`.

The step says: "Update `_all_policies_match_rows()` (`:171-185`) and `_full_retention_settings()`
(`:155-168`). → verify: ... green, with the three assertions **extended** to include the new table rather
than loosened to stop checking."

Those two cannot both be done:

- If `_all_policies_match_rows()` gains a matching `heatmap_columns` row, then `changed` never contains
  it, and every one of the three assertions stays exactly as written. `test_retention_reconcile_noops_when_policies_match`
  asserts `changed == []` (`:249`); "extending it to include the new table" would make it fail.
- If the assertions are extended, the fixture must *not* carry a matching row for that test, which is the
  pattern the file already uses at `:194` (`rows["delta_metrics"] = None  # new firehose target, missing
  -> add 30`).

The failure this produces is specific and is m6's original complaint restored. An implementer who does
the fixture half sees three green tests and stops. Verified: with `heatmap_columns` present in
`_all_policies_match_rows()` and *absent* from `_retention_policy_targets`, `_FakeSession` is never asked
about it (`_rows_by_table` is only read through `.get()` inside `execute`, `:78-84`), `changed` is
unchanged, and all three tests stay green. So after the prescribed repair, **deleting `heatmap_columns`
from `_retention_policy_targets` is a surviving mutation.**

A3 is also the only phase in Part A with no mutation list. A1 step 3, A2 step 5, A4 step 11 and A5 step 16
each carry one; A3 steps 7 to 10 carry none. That is the phase applying an irreversible schema migration.

Suggested fix: pick one. The pinning one is: leave `heatmap_columns` out of `_all_policies_match_rows()`
for `test_retention_reconcile_updates_changed_and_missing_policies`, extend that one assertion to
`["trades", "options_trades", "svi_alerts", "delta_metrics", "heatmap_columns"]`, and add the matching row
for the other two tests. Then add A3's mutation list, with "delete `heatmap_columns` from
`_retention_policy_targets`" as the first entry.

### L1-M7 (major). `heatmap_store_enabled` and `heatmap_store_max_read_bytes` are used by three phases and added by none

A-D20 (`:802`) declares both settings. A4 step 11 writes tests against `heatmap_store_enabled=True`
(`:1028-1029`), A4 step 12 reads it in the hoist condition (`:1039-1041`), A5's read path needs
`heatmap_store_max_read_bytes` (A-D15, `:797`), and A3 step 9 is the only step that edits `Settings`, where
it adds `retention_heatmap_days` and nothing else (`:1003-1005`).

The plan opens A. Steps with "**Each step names the test subset it runs**" and is otherwise meticulous
about which file each step touches. Two live-path feature-flag fields going unassigned is how they end up
in whichever step the implementer is in when the `AttributeError` fires, which is also what decides
whether `config.py` collides with C3 step 11 in one place or three (see L1-M2).

Suggested fix: add both fields to A3 step 9 alongside `retention_heatmap_days`, so `Settings` is edited
exactly once in Part A.

### L1-m1 (minor). R1 and A. Scope boundary cite two POC line numbers that the very commit narrowing R1 invalidated

`tasks/book-persistence-plan.md:64-66` (R1) and `:770` (A. Scope boundary) both cite
`docs/heatmap-poc-plan.md:234` for "Live only. No history, no LOD pyramid, no overlays" and `:1676` for
"Out of scope and named so it is not forgotten: the LOD pyramid, tile cache, persistence, zoom, trade
bubbles, and the F12 mount".

Measured: the actual lines are **248** and **1690**. Both are off by exactly 14, which is the number of
lines commit `7481b43` added to that file. R1's citations were correct when rev 2's first sitting wrote
them at `51aa017` and were invalidated by `7481b43`, the commit whose narrowing paragraph was then
appended to R1 at `:90-100` without the two citations two paragraphs above being re-checked. Part A's
Scope boundary was written *after* `7481b43` and copied the stale pair forward.

Part A's own POC citations are all correct post-commit and were spot-checked: `:126-132` is the handoff
paragraph, `:121-125` is the pixel budget, `:512` is the BKH1 `row_count` row that binds 1024.

### L1-m2 (minor). A3 step 10 names a PowerShell variable that does not exist, and A-D12 miscounts the harness

`tasks/book-persistence-plan.md:1019-1020`: "`'public.heatmap_columns'` into `$expectedTables`
(`scripts/test_migrations_timescale.ps1:33-43`)". The line range is exact; the variable at `:33` is
**`$expectedHypertables`**. There is a separate `$expectedBdTables` at `:46-53`, so the wrong name is
resolvable but not unique.

A-D12 (`:794`) says the harness "already does it for eight tables". `$expectedHypertables` holds
**nine** (`:34-42`). The eight is `_HYPERTABLE_SIZE_TABLES` in `monitoring/service.py:232-241`, a
different list, and A-D21 gets that one right.

### L1-m3 (minor). A-D13 says ten `retention_*_days` fields; there are eleven

`tasks/book-persistence-plan.md:795`: "beside the other ten `retention_*_days` fields (`config.py:535-550`)".
Measured at `config.py`: `:535`, `:541`, `:542`, `:543`, `:544`, `:545`, `:546`, `:547`, `:548`, `:549`,
`:550` is eleven. The line range is correct.

### L1-m4 (minor). A2 is scheduled before A3, but A2's code depends on A3's schema, and `BatchWriter` swallows the mismatch

Schedule rows 6b (A2) and 7 (A3), `:1242-1243`. A2 step 6 writes through
`BatchWriter.add("heatmap_columns", row)` (`:982`), whose `_TABLES` key and whose row column set are both
created in A3 step 7 (`:990-991`).

`BatchWriter._enqueue` (`recorder/batch_writer.py:169-184`) creates a fresh deque for **any** unknown
`table_key` and returns accepted, so `add()` on an unregistered table returns `True` and the rows queue
silently. Failure surfaces only at `flush_once` (`:257-280`), where the broad `except Exception` turns it
into one `recorder.batch_write_failed` warning and an `on_loss` call. Nothing is started until A4, so there
is no live exposure, but A2's stated verify (`pytest tests/heatmap -q`) can never exercise the write path,
and the row dict A2 builds is not checked against A3's DDL until A4 step 13 inserts against production.

Suggested fix: either move A3 step 7 (model plus `_TABLES`) ahead of A2, or state in A2 step 6 that the
write is asserted against a fake writer and that the real column match is A4's.

### L1-m5 (minor). A-D4's "about 32 KB of state" understates by roughly five times

`:786`. Four tier accumulators of `dict[(side, abs_tick)] -> int` at the measured 203 in-band levels is
about 812 entries. In CPython each entry costs a two-int tuple key (about 56 bytes plus two non-cached
ints at about 28 each) plus the value int plus the dict slot, so roughly 150 to 200 KB rather than 32 KB.
The conclusion ("real and small") is unaffected; the number is not defensible as written and the plan is
otherwise exact about its arithmetic.

Related and worth one sentence: A-D4 does not say whether the accumulators are fed the pre-clip or the
post-clip level set. On the pre-clip reading the key set is unbounded by the band and grows with price
travel over 256 s.

### L1-m6 (minor). R1's standing "Recommendation: option 1" was not reconciled with the narrowing appended below it

`:84-88` recommends option 1, "Widen POC Phase 3 to accept a history source ... plus the mount work
inside that plan's existing engine". `:90-100` then narrows the question to "does Phase 3 build the
reader outright, or does it stay live-only and only fix its ingestion seam", and
`docs/heatmap-poc-plan.md:142-146` argues for the second on AGENTS.md design grounds. A reader who stops
at the recommendation acts on "plus the mount work inside that plan's existing engine", which is the
branch the narrowing disfavours. One clause would fix it.

## What leg 1 verified as correct, so it is not re-litigated

These were checked and are right. They are listed because a review that only reports defects invites the
next pass to re-derive them.

- **The whole sizing table reconciles to the digit.** Column rate `86,400 x 1.33203125 = 115,087.5`;
  row rate 1.332/s; `136 + 4N` at N = 203, 512, 1,024 and 2,048 gives 948 / 2,184 / 4,232 / 8,328 bytes
  and 109.10 / 251.35 / 487.05 / 958.45 MB/day/product and 0.3048 / 0.7023 / 1.3608 / 2.6779 GiB/day for
  three products, and every 3-day and 7-day column follows. The 136-byte decomposition sums to 136.
- **A-D15's transport arithmetic.** 4096 x 852 = 3.33 MiB raw and 4.44 MiB base64 at N = 203; 16.16 MiB
  and 21.5 MiB at N = 1,024; the byte cap crosses the column cap at `40 + 4N = 2048`, N = 502; 3 days at
  tier 4 is 259,200 / 256 = 1,012 columns.
- **A-D21's ceiling.** 8 GiB is 8.74x the 0.915 GiB 3-day steady state and above the 4.082 GiB maximal
  3-day case. `_HYPERTABLE_SIZE_TABLES` is at `monitoring/service.py:232-241` and holds eight; the gauge
  `db.hypertable_size.{table}` is emitted at `:632-647`; `self._thresholds` is `:279-288`; the growth
  gauge is `:707-710` and is computed in GiB against `db_growth_warn_gb_per_day: float = 2.0` at
  `config.py:551`. Every citation is exact.
- **B5's enumeration, verified by running it.** `18432 of 65536`, minimal counterexample `(0, 0, 1, 15)`.
  A2 step 5's worked instance also checks: sum 24, direct `24 // 16 = 1`, cascade
  `(3//4 + 3//4 + 3//4 + 15//4) // 4 = 3 // 4 = 0`.
- **m6's dispute is correct.** `tests/test_coverage_audit.py` `_FakeSession._rows_by_table.get()` at
  `:81-84` returns `None` for an unenumerated table, and the three exact-equality assertions at `:199`,
  `:230` and `:249` do break on the addition. The plan cites the enclosing `async def` lines `:188`,
  `:222`, `:243`, which are correct pointers to the tests; that is not a defect. Both files run green
  today: `pytest tests/test_coverage_audit.py tests/test_migration_0013.py -q` gives 49 passed.
- **B10's re-statement is right and A-D21's answer is adequate.** `_HYPERTABLE_SIZE_TABLES` genuinely
  produces a size gauge and the only growth metric in the code is `db.pgdata_growth_gb_per_day`, which is
  whole-pgdata. A per-table growth alarm would be new machinery. The ceiling catches the three named
  runaway modes (retention absent, band widened, ladder changed) and the plan says twice that it does not
  catch a slow leak. That is the honest answer available from the machinery that exists, and the finding
  does not survive.
- **The migration harness is red exactly as described, and worse in the way the operator noted.**
  `:217-219` throws `Alembic head should be 0022`, `:238-240` expects `downgrade -1` to land on `0021`,
  the repository head is `0034_svi_composition_buy_pct`, and `:348-356` asserts 0015 through 0020 survive
  "a 0022-only rollback" while `downgrade -1` from 0034 unwinds 0034. A0 step 2's STOP handling is
  correct and A3's success criterion 2 genuinely cannot be met until the operator rules. See the
  judgement below.
- **The R1 narrowing arithmetic.** 2,400 x 50 ms = 120 s; 3 days at 50 ms = 5,184,000 columns;
  259,200 / 1,600 = 162 s per pixel; the coarsest tier is 256 / 162 = 1.58 px. `docs/heatmap-poc-plan.md`
  point 3 at `:134-146` says what the plan says it says, and the narrowing does not overstate it: it
  correctly reports that nothing in that commit accepts the handoff.
- **Every other Part A code citation spot-checked** and correct: `core/models.py:389-396`,
  `recorder/batch_writer.py:76`, `:192`, `:437-438`, `websocket/server.py:194-201`, `:458-470`, `:466`,
  `:619-627`, `:629-638`, `:1126`, `:1253-1277`, `:1267`, `:1279`, `websocket/depth_streamer.py:70-81`
  (the fallback chain is exactly BBO mid, bids-and-asks mid, best bid, best ask, None),
  `feeds/rithmic/order_book.py:293-305`, `products/registry.py:57` (raises `KeyError`),
  `main.py:1086-1106`, `:1109-1156`, `:4239`, `:4277`, `:4305-4311`, `config.py:506`, `:526`, `:533`,
  `:551`, `:554`, `:638-660`. The `HEATMAP_` prefix collision analysis in A-D20 is correct: `Settings`
  has no prefix and `HeatmapSettings` declares `env_prefix: "HEATMAP_"`, so the named standing guard is
  the right one.
- **BKH2's layout is internally consistent and consistent with BKH1.** The first ten fields sit at
  BKH1's offsets (magic 0, version 4, flags 5, symbol_id 6, column_idx 8, epoch_ms 12, base_tick 20,
  row_count 24, scale_ref 26, mid_tick 28), the four new fields fill 32 to 39, and 40 is 4-byte aligned.
  `"BKH2"` little-endian is `0x32484B42` and `"BKH1"` is `0x31484B42`, both as stated. Ten bits address
  1024 rows and bit 15 is free, so `addr = (side << 15) | row_offset` is sound.
- **A-D11's `scale_ref` arithmetic.** POC D8 at `docs/heatmap-poc-plan.md:544-545` says exactly what
  A-D11 quotes; 50,000 samples at 203 levels is 246 columns, 12.3 s at 20 Hz and 246 s at 1 Hz; A's own
  60 s window at 1 Hz gives about 12,180 samples and a p99 knee on about 122 observations. §67 at
  `docs/heatmap-feasibility.md:6819-6824` says the per-product ordering inverts at the open with intervals
  of about 30 s on NQ and 54 s on GC, and instructs against carrying the "GC is the fast one" framing,
  which A-D11 obeys.
- **§64's measurements are quoted correctly**: 203.0 and 192.3 non-zero levels per column, 1.605% and
  1.397% out of band, at `docs/heatmap-feasibility.md:6422` and `:6432`.
- **The 6-hour chunk arithmetic.** 3 days is 12 chunks; 21,600 s x 1.332 x 3 products = 86,313 rows and
  81.8 MB at N = 203, both as stated.
- **The change map's stale-numbering warning at `:898-904` is sufficient.** M8, m6 and m10 are the only
  three map rows that reference an A phase whose number rev 2 re-allocated, and all three are corrected.
  Every other map row points at a decision or at a phase that still means what it says.

## Judgements the operator asked for explicitly

**m6.** Rev 2's dispute is upheld. The addition does break three exact-equality assertions and the
review's "lands unpinned" was wrong about the *addition*. But the dispute stops one step short: after the
repair the plan prescribes, the target is unpinned again, and A3 carries no mutation to catch it. See
L1-M6. The `:188` / `:222` / `:243` citations are correct pointers and I do not rank the assertion-line
preference as a defect.

**B10.** Rev 2's answer is upheld and the finding does not survive. The council asked for a quantity the
code does not compute anywhere, and rev 2 says so plainly rather than inventing a per-table growth
tracker. A size ceiling at 8 GiB is the adequate answer available from existing machinery, it is
positioned correctly against both the measured and the maximal case, and the plan states its limitation
twice.

**The red harness, against A3's success criteria.** A3's criterion 2 cannot be met in the harness's
current state, and the plan says so in three places (`:731-734`, A-D12's warning, `:1150-1153`). The
handling is right: A0 step 2 runs it, records the throw, and hands the operator a two-line repair without
applying it, per the STOP condition. One gap: the plan describes the staleness as two hard-coded revisions
and it is three problems. `:348-356` asserts that 0015 through 0020 survive "a 0022-only rollback" while
`downgrade -1` from head unwinds the head migration, so once the head assertions are repaired that block
tests a scenario its comments do not describe and its six `Assert-00NNApplied` calls become assertions
about a rollback of 0034. The operator's ruling needs that third fact, and the plan gives it two.

**The stale-numbering warning.** Sufficient, and verified row by row against the map.

## Open questions from leg 1

- **`symbol_id`** is a BKH2 header field at offset 6 that Part A never specifies a derivation for. POC D6
  carries the same field. Whether the POC defines the mapping was not checked, so this is neither
  confirmed nor refuted as a gap.
- **The reply size through the binary subprotocol.** An 8 MiB raw cap becomes about 10.8 MiB of base64
  plus JSON. For a client on the `binary` subprotocol, `_encode_binary` does
  `msgpack.packb(json.loads(json_message))` on that whole string. Whether any real client uses the binary
  subprotocol for history actions was not checked, so whether this is a real cost is open.
- **Whether the full suite is green at current HEAD.** Not run: it takes 7m32s by the plan's own figure
  and HEAD has moved four docs-only commits past the recorded `458cfd1` baseline. The two files this
  review touched directly are green (49 passed).

## Verdict, leg 1

**Fix first.** Two blockers (L1-B1, L1-B2), seven majors. L1-B1 and L1-B2 both sit on steps that are
supposed to be red-test-first, and both make the specified red test unwritable or unpassable as
specified, which is the failure mode this plan's own A-D17 exists to prevent. Rev 2 is a large
improvement on rev 1 and its arithmetic is uniformly sound; what it did not get is a second pass over
Part A's internal consistency, which is exactly what the planner's brief predicted when it was cut off
mid-run.

---

## LEG 1 ADDENDUM: rev 1 against rev 2, still blind

**Written before the Codex leg returned**, so the blindness discipline holds. This is the axis the
operator named specifically: the planner that wrote rev 2's Part A never read rev 1's Part A text,
because its toolset had no shell and the instruction to run `git show 51aa017~1:` was impossible. It
wrote Part A from the rulings, from the first council's criticism document, and from its own working
notes. A criticism document records what was wrong and is silent on what was fine, so the exposure is
one-directional: **rev 1 content that no council finding touched had no route into rev 2 at all.**

Rev 1's Part A was recovered with `git show 51aa017~1:tasks/book-persistence-plan.md` (736 lines,
Part A from `:381`, decisions A-D1 to A-D15 at `:469-483`). Ten items follow. Three change the
character of a leg 1 finding from "the plan is incomplete" to "the plan lost something it had". Four
are new. One is a cull of my own blocker.

### R1 (blocker, REGRESSION). Rev 1's A-D13 carried the carve-out that rev 2's A-D18 dropped, and the loss is provable

Rev 1, `/tmp/rev1.md:481`, A-D13, verbatim:

> Hoist the `BatchWriter` construction (`main.py:1850-1861`) out from under `settings.recorder_enabled`,
> **leaving `CaptureRecorder` and `CoverageTracker` under it**.

Rev 2's A-D18 (`:800`) replaced that instruction with a claim: "Every downstream site stays keyed to
`recorder_enabled` alone." The instruction was a mechanism. The claim is a statement about the code,
and it is false.

`main.py:1853-1889` is one `if` block. The condition at `:1853-1857` gates `batch_writer` (`:1861`),
`coverage_tracker` (`:1862`) and `capture_recorder` (`:1870-1888`) together. A4 step 12 says to hoist
"`main.py:1850-1861`", a range whose first lines **are** that shared condition, so the prescribed edit
moves all three. `capture_recorder` is then connected unconditionally at `:5783-5785`.

The proof that the claim is false, which leg 1 asserted and this run establishes:

```
src/booksmart/main.py:4239   if bar_repo is None or batch_writer is None:
src/booksmart/main.py:2073   bar_repo = BarRepository(session_factory=get_pg_session) if bars_cfg.persist else None
src/booksmart/feeds/bars/config.py:17   persist: bool = True
```

`bar_repo` is keyed to `bars_cfg.persist`, default `True`, and has nothing to do with
`recorder_enabled`. So under `recorder_enabled=False, heatmap_store_enabled=True` with the prescribed
hoist, `:4239` evaluates `False or False` and the coverage audit **runs**. A4 step 11's second test,
`test_recorder_only_sites_stay_off_when_recorder_disabled`, asserts "the `:4239` guard still evaluates
to skip". That test cannot pass against step 12's own code. It is red-before-green pointed at a target
the next step moves.

Rev 1 had the right instruction and rev 2 replaced it with a wrong assertion. Fix: restore rev 1's
sentence to A-D18 and to A4 step 12, splitting the block so `batch_writer` is constructed on
`(recorder_enabled or heatmap_store_enabled)` and `coverage_tracker` and `capture_recorder` stay on
`recorder_enabled`.

### R2 (blocker, NEW). POC D22's drift-corrected clock is required at 1 Hz too, rev 1 cited it, rev 2 does not, and success criterion 3 is the thing a naive sleep breaks

Rev 1's A4 step 10 built the sampler with an "absolute-target clock per D22, so a slow tick does not
drift". Rev 2's A2 step 6 says "one 1 Hz task per product" and cites D22 nowhere. A grep for `D22` over
Part A returns nothing.

D22 is not optional and it is not a POC-only concern:

```
docs/heatmap-poc-plan.md:915   D22. The sampler's clock is an absolute target, not a naive sleep.
docs/heatmap-poc-plan.md:917   asyncio.sleep(d) sleeps *at least* d, so a loop built on
                               await asyncio.sleep(0.05) behind a wall-clock index misses indices
                               by construction
docs/heatmap-poc-plan.md:926   still 0.4 self-inflicted scars per second on a healthy loop
```

At 1 Hz the arithmetic is milder and the consequence is worse, because A-D3 aligns buckets to absolute
epoch seconds. Every iteration sleeps at least 1.0 s plus the sampling work plus scheduler latency, so
the loop slips against the epoch and drops an epoch second on a healthy process. Two of A's own gates
then read that as a defect:

- **Success criterion 3** (`:735-738`): "a 60-second window holds **exactly** 60 tier-0 rows, one per
  epoch second". A drifting loop fails this intermittently, which presents as a flake.
- **A-D5's `source_count` and bit6 PARTIAL**: a healthy loop starts stamping PARTIAL on tier-1 to
  tier-4 columns, which is precisely the "self-inflicted scars" phrase at POC `:926`, stored into the
  archive rather than shown on a screen.

Fix: adopt D22 in A-D1 or A2, and add rev 1's missing clock test. POC `:1511` already has one to copy,
`test_a_one_second_clock_jump_emits_one_column`.

### R3 (blocker, NEW). The handoff to POC Phase 3 is written down on both sides and the two sides do not agree

Rev 2's scope boundary (`:760-764`) claims the handoff is a mount: "POC Phase 3 then raises the cadence
and adds the live WebSocket consumer **on top of a band, address maths and codec that already exist**.
That handoff is real and it is written down on both sides." A-D1 cites `docs/heatmap-poc-plan.md:126-132`
as the ruling, and says this plan builds the directory "with the semantics D3/D4/D6/D7/D8/D9 specify".

The POC's own build step for that module is Phase 1.4, `docs/heatmap-poc-plan.md:1420-1425`:

```
1.4 Write src/booksmart/heatmap/sampler.py and divergence.py:
ColumnSampler(order_book, tick_size, row_count=1024, interval_ms=50, drop_counters=..., divergence=...)
with sample(now_ms) -> bytes and run(emit) carrying D22's drift-corrected clock, which is the
single home of that loop per G10; both the probe and _heat_broadcast_loop call it. Add a band-scoped
query OrderBook.iter_band(lo_price, hi_price) walking self._levels once with no sort (get_depth
sorts the whole book to take the top N, which is the wrong shape and O(n log n) at 20 Hz).
```

Three disagreements with rev 2, none of them noted anywhere in either document:

1. **Producer hook.** POC 1.4 builds a new `OrderBook.iter_band(lo_price, hi_price)`, band-scoped and
   unsorted. Rev 2's A-D7 rules the hook is `OrderBook.get_resting_levels()` (`order_book.py:293-305`,
   verified: it returns `(price, side, size, age_s)` for the whole book). A's choice is adequate at
   1 Hz. It is the wrong shape at the POC's 20 Hz for the reason POC 1.4 gives, so Phase 3 has to swap
   it.
2. **Interface.** POC 1.4 names a constructor and a `sample(now_ms) -> bytes` plus `run(emit)` seam.
   Rev 2's A2 step 6 names neither, so an implementer writes a sampler that does not match and Phase 3
   refactors it.
3. **The clock**, which is R2 above. POC G10 (`:98`) says D22's clock is "the single home of that loop"
   and "both callers use it". Rev 2's sampler has no such home.

A-D1's citation of the handoff lists D3/D4/D6/D7/D8/D9 and omits D22 and Phase 1.4 entirely, which is
how the disagreement stayed invisible. The consequence is the one the plan's own design principles
name: Phase 3 gets a rework, not a mount. Fix: state the `ColumnSampler` signature in A-D1, adopt
`sample(now_ms)`/`run(emit)` and D22's clock, and record that `iter_band` is Phase 3's replacement for
`get_resting_levels()` so the swap is planned rather than discovered.

### R4 (major, NEW). Rev 2 has no request shape at all, and rev 1's server-side tier selection went with it

Rev 1's A-D10 (`/tmp/rev1.md:478`) specified the request as `{instrument, from_ms, to_ms, max_columns?}`,
put tier selection on the server with the rule "the smallest tier index `i` with
`span_s / TIER_SECONDS[i] <= max_columns`; if none qualifies, the largest tier", clamped `max_columns`
server-side to `[200, 4000]`, and gave the reason: "one implementation and a payload bounded by
construction. **A client cannot ask for 3 days at 1 s.**" Its A5 test 12 pinned the rule on four spans
and mutated it.

Rev 2 specifies only the reply (A-D14). A grep of Part A for `from_ms`, `to_ms` or any request shape
returns nothing. A-D15 says the cap "forces paging only when a client asks for **a finer tier**", so the
tier is in the request. A5's seven tests contain no tier-selection test. A7's `fetchHeatmapHistory`
"pages on `next_before` until the range is covered" and does not choose a tier.

So the span-to-tier function exists nowhere in rev 2: not on the server, not in the fetch helper, not in
A. Its owner would be the renderer, which A does not build and which R1 does not cover either, so this is
a second unowned decision hiding behind the first. And the bound is weaker: a client asking 3 days at
tier 0 gets 259,200 columns in 64 pages of about 4.4 MiB base64 each, which rev 1 made impossible by
construction.

Fix: specify the request shape, and restore server-side tier selection with rev 1's rule. It is four
lines of code and it removes an unowned decision rather than adding one.

### R5 (major, NEW). Rev 1 named a weekend acceptance test, rev 2 dropped it, and the design question it would have answered is open

Rev 1's success criterion 4, `/tmp/rev1.md:461-463`:

> **The weekend check, run on a Saturday:** the same request with all three product containers running
> and no tape arriving returns the same data it returned on Friday evening. This is the requirement, so
> it is a named acceptance test and not an inference.

Rev 2's Goal restates the requirement at `:719-720` ("so that a chart opened at the weekend can draw the
last 3 days of liquidity") and none of its seven criteria tests it under the condition the requirement
names. Criterion 6 tests the reply path with no market condition attached.

This is not bookkeeping, because the plan leaves the weekend behaviour genuinely undetermined and three
different pictures are reachable:

- `OrderBook` has **no time-based expiry**. `get_resting_levels()` (`order_book.py:293-305`) returns
  every entry in `self._levels` and computes an `age_s` per level, and **A discards `age_s`**. Nothing
  in A-D7, A-D8 or the codec reads it.
- `OrderBook.clear()` (`:154-165`) empties the levels but is only "called on reconnection".
- `replace_mbp_levels` clears `self._levels` on `_MBP_CLEAR` / `_MBP_NO_BOOK` (`:185-191`) and on
  `_MBP_SNAPSHOT` (`:193-206`).

So whether a Saturday column holds Friday's frozen book, an empty band, or A-D10's header-only frame
depends entirely on whether Rithmic sends a clear at the session close, which cannot be settled by
reading code. If it does not, the store writes 115,088 columns per product per day of a frozen Friday
book, and the weekend chart the plan exists to serve draws 43 hours of liquidity that is not there.
Every one of rev 2's seven criteria passes in that world.

Fix: restore rev 1's criterion 4 verbatim. It costs one query on one Saturday and it is the only gate
that reads the answer off the running system.

### R6 (major, NEW). `row_count = 0` erases the only per-frame record of the band height, on exactly the frames A6 must still expand to 2048

The frame layout at `:827` defines `row_count` as "1024, or 0 for a header-only frame". A-D10's last
link emits `row_count = 0`. A6's decoder returns `dense` as a `Uint16Array(2048)`, and its two tests are
`test_offset_1023_writes_the_last_row` asserting `dense.length === 2048` and
`test_header_only_frame_yields_all_zero_dense`.

A single-frame decoder has only the frame. If it sizes `dense` from `row_count`, the header-only frame
yields a zero-length array and the second test's "all zero dense" is a different shape from every other
column. If it hard-codes 2048, `row_count` is decorative, which undercuts A-D12's argument that the band
width must be recorded so the archive survives a widening. `band_ticks` does not rescue it: A-D14 puts
`band_ticks` once in the reply envelope, not per frame, and `bkh2.ts` decodes one frame.

Fix: keep `row_count = 1024` on every frame and let `level_count = 0` mean header-only, which it already
does. Nothing else changes.

### R7 (major, REGRESSION). Rev 1 specified the compression `segmentby` and `orderby`; rev 2 specifies neither

Rev 1's A-D12 (`/tmp/rev1.md:480`) and A3 step 7: compression "after 1 day, **`segmentby (instrument,
tier)`, `orderby ts DESC`**". Rev 2's A-D13 and A3 step 8 say only "`add_compression_policy` after 12
hours, following `alembic/versions/0016_retention_honesty_compression.py`". This compounds leg 1's
L1-M5, which established that 0016's `_replace_compression` (`:49-51`) only removes and re-adds a policy
and never issues the `ALTER TABLE ... SET (timescaledb.compress, timescaledb.compress_segmentby = ...)`
that a **new** table needs. The correct in-repo precedent is `0013_data_repository.py:116-125`, and rev 1
supplied the segmentby that 0016 cannot.

Fix: restore `segmentby (instrument, tier)`, `orderby ts DESC`, and cite 0013.

### R8 (major, narrows L1-M3). `epoch_ms` is defined; the row's `ts` and the bucket interval are not

Leg 1 recorded that `ts` is never defined. That is half right and the correction matters. Rev 2 **does**
define the frame field: `:825`, "`epoch_ms`  bucket close, epoch-aligned per A-D3". What rev 2 dropped is
rev 1's A-D11 sentence, "**`ts` is the bucket CLOSE and a column covers `(ts - d, ts]`**", which tied the
table column to the frame field and gave the interval a half-open form.

Both halves are load-bearing and neither is recoverable from the frame layout alone. A-D17's partition
claim ("every timestamp belongs to exactly one side") is a claim about the **row's** `ts`, and the rollup's
bucket membership needs the half-open interval to avoid double-counting the boundary column. One
sentence restores both.

### R9 (minor, REGRESSION). Retention went from 7 days to 3, and rev 1's "nothing hard-codes 3 days" went with it

Rev 1's A-D12: "One retention setting, `retention_heatmap_days`, default **7** ... **the 3-day figure
lives only in the frontend's default visible span**, which is what 'do not hard-code 3 anywhere'
requires." Rev 2's A-D13 sets the default to 3 and A3 step 8 writes `INTERVAL '3 days'` into migration
0035.

The ruling that produced the number is about the **chart**, not the store:
`docs/heatmap-poc-plan.md:116-119` rules the heatmap "spans the chart's entire viewable range, initially
3 days, with an explicit intention to raise that to **7 days or more** in a later sprint". Nothing there
rules retention.

Retention equal to the visible span is arithmetically sufficient today: with 6-hour chunks, every row
newer than `now - 3d` sits in a chunk whose end is newer than the threshold, so the chart's left edge is
always covered. I checked this expecting a hole and there is not one. What it costs is the stated
intention: when the span is raised to 7 days, the store holds 3 and the chart is empty on its left half
for a week. Rev 1's default made the data already be there. The sizing table at `:869` prices that at
2.134 GiB against an A-D21 ceiling of 8 GiB, so the headroom is a factor of nearly four.

Fix: default `retention_heatmap_days` to 7 and write `INTERVAL '7 days'` in the migration, or record
explicitly that the 3 is a deliberate departure from rev 1 with the one-week cost named.

### R10 (minor, REGRESSION). Rev 1 pinned entry ordering in the payload; rev 2 does not, and the red-first rule needs it

Rev 1's A1 test 2 asserted "entries come out sorted ascending by offset". Rev 2's A1 test list
(`:927-943`) has `test_roundtrip`, which compares a `(side, abs_tick) -> size` map and is
order-independent, and `test_encode_golden_bytes`, "a hand-built level set encodes to an exact byte
string written as a hex literal in the test".

The golden test is order-dependent, and rev 2 never says what the order is. Under red-before-green the
hex literal has to be written **before** the encoder exists, so the author cannot produce it without
inventing an ordering the plan does not state. That is the precise mechanism by which a golden fixture
stops being a specification and becomes a transcript of whatever the implementation happened to emit.

Fix: restore "sorted ascending by `addr`" to A-D9 or to A1's test list. One clause.

### CULL: leg 1's L1-B2 does not survive its own re-examination

L1-B2 claimed A-D10 and A-D19 specify "two different encodings for the same bit and the same physical
situation". The second half is wrong. They are two **different** situations: A-D10's is "no mid is
available at all" and A-D19's is "`seed_state()` reports UNSEEDED", and an implementation distinguishes
them without difficulty. They are also distinguishable by a reader, through `row_count`, so success
criterion 7 is not violated as literally worded.

What survives is narrower and splits in two:

- **Major, and it is R6 above**: the `row_count = 0` encoding erases the band height.
- **Major, and it is new**: `base_tick` (offset 20) and `mid_tick` (offset 28) are **still undefined**
  in the header-only frame. A-D10 exists because, in its own words, "`base_tick` is derived from `mid`,
  and A-D19 mandates persisting exactly the states in which there may be no BBO, so rev 1 left
  `base_tick` undefined in the one case it had legislated for". Rev 2's fix reproduces that defect one
  level down: it legislates the header-only frame and does not say what `base_tick`, `mid_tick` or
  `scale_ref` hold in it. A1's `test_header_only_frame` asserts only "a 40-byte frame with an empty
  payload", so nothing pins them.
- **Minor**: bit1 now has two producers, the unseeded book and the no-mid column, and the plan never
  says so, so any count of unseeded columns taken from the archive conflates them.

So the leg 1 blocker count moves from two to one on this item, and the leg 1 total moves to three
blockers, because R2 and R3 are new and both are blockers.

### Rev 1 content confirmed as correctly carried forward, so it is not re-litigated

Absolute band keying and the "price leaves the band mid-session is a non-event" property (rev 1 A-D6 into
A-D8); no continuous aggregate (A-D4 into A-D6, with the impossibility claim correctly withdrawn); the
`heatmap_columns` table name and its place in `_retention_policy_targets` (A-D7 into A-D2 and A-D13);
different magics for BKH1 and BKH2 (A-D8 into A-D9); persisting unseeded columns rather than skipping
them (A-D14 into A-D19); `mbp_snapshots` left alone (A-D15 into A-D22); the five-tier ladder and the
115,088 columns per product per day; and rev 1's `_send_reply` citation at `:1155`, which rev 2 corrected
to `:1253-1277` and which I verified as `:1253`.

Rev 1's success criterion 2, the `3600 : 900 : 225 : 56 : 14` tier ratio after one hour, is replaced
rather than dropped: rev 2's criterion 3 pins the same property per minute and is the better instrument.

### Leg 1 addendum, running totals

Ten addendum items: three blockers (R1 regression, R2 new, R3 new), five majors (R4, R5, R6, R7, and R8
which narrows an existing major), two minors (R9, R10). One leg 1 blocker culled to a major plus a minor.
Leg 1 now stands at **three blockers, twelve majors, eight minors**.

---

# LEG 2: CODEX, RAW

**Appended verbatim on return, before any consolidation**, per the operator's checkpoint instruction.

Provenance:

```
node "C:/Users/Tatenda Bwerinofa/.claude/plugins/cache/openai-codex/codex/1.0.4/scripts/codex-companion.mjs" \
  task --model gpt-5.6-sol --effort high "<prompt at %TEMP%/codex-gate2-prompt.txt, 7069 chars>"
```

Model `gpt-5.6-sol`, effort `high`, read-only, flags passed as separate ARGV tokens before the
positional prompt. Exit code 0. Wall time about 26 minutes, run detached after a first attempt hit the
Bash tool's 10-minute ceiling.

Two mechanical notes that belong in the record. First, the leading 189 lines of the capture are the
companion's own progress log and are not reproduced here; they contain **six failed PowerShell
invocations**, all quoting failures on `git status --short`, `rg`, and `$env:PYTHONPATH=`, so Codex
worked around its own shell rather than being blocked. Second, Codex opened by invoking the `graphify`
skill and then recorded that the graph was not the right instrument, which matches this repo's own
standing warning; it moved to grep and to running tests, which is where its evidence comes from.

Everything from here to `EXIT=0` is Codex's output unedited.

# Council gate verdict

**REJECT. Rev 2 is not ready to implement from.**

I found 6 blockers, 10 majors, and 3 minors. The most consequential failures are the unusable migration gate, missing history request contract, absent settings, and false concurrency guarantee.

No files were edited.

## Blockers

### B1. A3 cannot pass its migration gate after the proposed repair

`tasks/book-persistence-plan.md:917-923, 1019-1023`

The plan says the existing harness needs only two revision values changed. That is insufficient:

- `Assert-0022Reverted` at `scripts/test_migrations_timescale.ps1:238-249` also requires 0022 tables and columns to disappear.
- Downgrading future migration 0035 lands on 0034, where those 0022 objects must remain.
- A3 names `$expectedTables`, but the harness defines `$expectedHypertables` at lines 33-43.
- The policy check at lines 297-305 only proves that some compression and retention jobs exist, not that `heatmap_columns` has either one.

Why wrong: success criteria 1 and 2 can neither be reached nor specifically asserted.

Fix: after the operator ruling, add dedicated `Assert-0035Applied` and `Assert-0035Reverted` checks covering table presence, six-hour chunks, compression configuration and 12-hour job, exact three-day retention, downgrade to 0034, and preservation of older objects.

Evidence:

```powershell
alembic heads
Select-String -Path scripts/test_migrations_timescale.ps1 -Pattern 'expectedHypertables','expectedTables','Assert-0022Applied','Assert-0022Reverted','policy_compression','policy_retention'
```

`alembic heads` returned `0034 (head)`; `$expectedTables` exists only in the plan.

### B2. Compression is not enabled, and the cited precedent does not enable it

`tasks/book-persistence-plan.md:795, 994-998`

The step says to call `add_compression_policy` following migration 0016. Migration 0016 lines 49-51 only replaces policies on tables whose compression was already configured. The enabling precedent is migration 0013 lines 116-125, which first runs `ALTER TABLE ... SET (timescaledb.compress, timescaledb.compress_segmentby=...)`.

Rev 1 correctly specified `segmentby (instrument, tier), orderby ts DESC`; rev 2 silently dropped both.

Fix: restore an explicit compression layout, enable compression before adding the policy, and assert the exact table configuration in the Timescale harness.

Evidence:

```powershell
Select-String -Path alembic/versions/*.py -Pattern 'add_compression_policy','timescaledb.compress','compress_segmentby'
git -c safe.directory='C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal' grep -n -E 'segmentby|orderby' 51aa017~1 -- tasks/book-persistence-plan.md
```

### B3. A3 violates the binding red-before-green contract

`tasks/book-persistence-plan.md:985-1023`

A3 writes the model and migration in steps 7 and 8, then changes the harness in step 10. Therefore the new assertions first run after the implementation exists. There is no committed red state for the schema, policies, chunk interval, or alarm.

Fix: once the baseline harness repair is ruled, commit the 0035-specific failing harness assertions first. Then commit the model and migration. Give the monitoring alarm its own red test.

Evidence: compare rev 1 lines 604-618, which at least placed the migration test first, with rev 2 lines 985-1023.

### B4. The history request, tier selection, and paging contract disappeared

`tasks/book-persistence-plan.md:796-799, 1074-1136`

The response is specified, but the request is not. The plan never defines:

- `from_ms` and `to_ms`
- whether the client or server selects `tier`
- how visible span maps to a tier
- query ordering
- whether `next_before` is exclusive
- how A7 decides that the requested range is covered

Rev 1 lines 478 and 538 defined these. Rev 2 has no occurrences of `from_ms` or `to_ms`.

Fix: add one authoritative request and pagination decision, with repository, action, and multipage client tests.

Evidence:

```powershell
git -c safe.directory='C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal' grep -n -E 'from_ms|to_ms|max_columns\?|smallest tier index|server picks the tier' 51aa017~1 -- tasks/book-persistence-plan.md
git -c safe.directory='C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal' grep -n -E 'from_ms|to_ms|max_columns\?|smallest tier index|server picks the tier' 4132e2f -- tasks/book-persistence-plan.md
```

The second command returns no request contract.

### B5. Two required settings have no creation step

`tasks/book-persistence-plan.md:797, 802, 1003-1042`

A-D20 defines `heatmap_store_enabled` and `heatmap_store_max_read_bytes`. A4 and A5 use them. A3 step 9 creates only `retention_heatmap_days`.

Fix: explicitly add both store settings in A3, name their config tests, and include the resulting `config.py` edit in the concurrency rules.

Evidence:

```powershell
Select-String -Path tasks/book-persistence-plan.md -Pattern 'heatmap_store_enabled','heatmap_store_max_read_bytes','retention_heatmap_days'
```

### B6. The two-session concurrency guarantee is false

`tasks/book-persistence-plan.md:1213, 1233-1257`

Under the plan’s statement that everything without a named dependency may run concurrently, A3 can overlap C3 steps 10-13. Both edit:

- `src/booksmart/config.py`, in the same `Settings` block
- `src/booksmart/main.py`

The final mutex only names C3 step 11 versus A4 step 12. It misses C3 step 11 versus A3 step 9.

Fix: make schedule semantics explicit and serialize the complete A3 edit against C3 step 11.

Evidence:

```powershell
Select-String -Path tasks/book-persistence-plan.md -Pattern 'Everything else can run','Three fields on Settings','Settings and the weekly reconciler','those two steps must'
```

## Majors

### M1. The BatchWriter hoist does not keep recorder-only paths off

`tasks/book-persistence-plan.md:800, 1027-1045`

The plan claims every downstream site remains keyed to `recorder_enabled`. In current `main.py`, `recorder_enabled` appears only at line 1856. Roughly 25 later paths are gated only by `batch_writer is not None`.

Hoisting the writer under `recorder_enabled or heatmap_store_enabled` makes those paths live when the recorder is disabled. The proposed test covers only the coverage-audit guard at line 4239.

Fix: create an explicit recorder-only writer view, or add recorder gating to every existing consumer. Pin more than one representative site, including event handlers and scheduled tasks.

Evidence:

```powershell
Select-String -Path src/booksmart/main.py -Pattern 'recorder_enabled','batch_writer'
```

### M2. The deployment order contradicts the repository’s migration gate

`tasks/book-persistence-plan.md:1046-1049`

The plan orders migration first and image rebuild second. The production deploy procedure does the reverse safely:

1. Build the fresh image containing the migration.
2. Run `alembic upgrade head` using that fresh image.
3. Recreate services.

This is explicit at `scripts/deploy.ps1:482, 498-550, 556`.

Fix: say “build without recreating, migrate using the new image, then recreate one product with the flag still off, then enable it.”

Evidence:

```powershell
Select-String -Path scripts/deploy.ps1 -Pattern 'compose.*build','FRESHLY-BUILT','alembic upgrade head','up -d'
```

### M3. Rev 2 has no authoritative SQL schema

`tasks/book-persistence-plan.md:784, 791, 794, 989-1002`

The schema is scattered across decisions, and SQL types are omitted for `ts`, `instrument`, `tier`, `band_ticks`, `level_count`, and `dropped`. Step 8 merely says “create the table.”

Fix: restore one table definition listing every column, type, nullability, key, index, compression layout, and derivation rule.

Evidence:

```powershell
git -c safe.directory='C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal' grep -n -E 'Columns:|timestamptz|smallint|frame bytea' 51aa017~1 -- tasks/book-persistence-plan.md
git -c safe.directory='C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal' grep -n -E 'Columns:|timestamptz|smallint|frame bytea' 4132e2f -- tasks/book-persistence-plan.md
```

### M4. Coarse-tier header and state semantics are undefined

`tasks/book-persistence-plan.md:786-801, 820-835, 952-979`

The direct tier-zero rollup is defined, but tier 1-4 frames still need:

- a `base_tick`
- a `mid_tick`
- rules for RESYNC, UNSEEDED, SATURATED, SUSPECT, DIVERGED, and UNCONFIRMED
- a rule for re-referencing absolute levels into the final band

Rev 1 lines 597-599 used the last source’s base and mid and ORed flags. Restoring that blindly may overstate UNSEEDED status, so a fresh decision is required.

Fix: define each coarse header field and each flag’s aggregation semantics, then add mutation tests.

### M5. `tick_size` is resolved but has nowhere to go

`tasks/book-persistence-plan.md:796, 798, 1084-1092`

A-D14 gives an exact response envelope without `tick_size`. A-D16 and the A5 test require resolving GC’s 0.10 rather than NQ’s 0.25. The test has no specified output field to inspect.

Fix: add `tick_size` to the response and assert it in both Python and TypeScript.

Evidence:

```powershell
git -c safe.directory='C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal' grep -n -E 'tick_size|action returns|test_tick_size' 4132e2f -- tasks/book-persistence-plan.md
```

### M6. `symbol_id` has no producer or mapping

`tasks/book-persistence-plan.md:823`

The frame reserves a u16 `symbol_id`, but no decision, mapping, registry, setting, or step supplies it. Repository search finds it only in the BKH1 and BKH2 format tables.

Fix: define a stable instrument-to-u16 mapping and pin it, or remove the field.

Evidence:

```powershell
git -c safe.directory='C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal' grep -n -E 'symbol_id|symbolId|SYMBOL_ID' 4132e2f -- ':!graphify-out/**'
```

### M7. The shared golden fixture has no path or owner

`tasks/book-persistence-plan.md:929-930, 1107-1111`

A1 puts golden bytes inline in a Python test. A6 requires one committed fixture read by both suites. No step creates a fixture file or changes the Python test to consume it.

Fix: name a single fixture path in A1 and require both decoders to consume that exact file.

Evidence:

```powershell
Select-String -Path tasks/book-persistence-plan.md -Pattern 'golden frame','golden bytes','shared fixture'
Get-ChildItem -Path tests,frontend/src -Recurse -File | Where-Object { $_.Name -match 'bkh2|heatmap.*golden|golden.*heatmap' }
```

The second command returned no existing fixture.

### M8. Part A does not pin the address and stall semantics it claims to own

`tasks/book-persistence-plan.md:756-764, 824, 952-979`

POC D4 defines the UTC-day `column_idx` formula and boundary tests. Part A builds the codec first but schedules no `column_idx`, UTC rollover, `absIdx`, delayed-loop, or no-backfill test.

Fix: add the D4 boundary cases and a mutation using session-open time or the wrong divisor. Add a delayed-loop test proving skipped buckets remain holes.

Evidence:

```powershell
git -c safe.directory='C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal' grep -n -E 'day_start|column_idx.*test|test_.*column_idx|absIdx|backfill skipped' 4132e2f -- tasks/book-persistence-plan.md
```

No matching Part A guard exists.

### M9. The 8 GiB alarm is a new guard with no test

`tasks/book-persistence-plan.md:803, 1016-1023`

A-D21 adds a threshold rule but no red test or mutation. The migration harness cannot exercise `MonitoringService._evaluate_thresholds`.

Fix: add a monitoring test proving values below 8 GiB do not fire, values above it do fire after the sustain period, and changing the operator or threshold kills the test.

Evidence:

```powershell
Get-ChildItem -Path tests -Recurse -Filter '*.py' | Select-String -Pattern 'db\.hypertable_size\.heatmap_columns'
```

No test exists or is scheduled.

### M10. The weekend backend acceptance was dropped

`tasks/book-persistence-plan.md:719-722, 1137-1140`

The goal still says a chart opened at the weekend can use three days of data. R1 explains the missing renderer, but it does not test that the store and read action behave correctly when the tape is shut.

Rev 1 lines 669-672 had a Saturday check using identical requests and stable newest timestamps.

Fix: restore a closed-market backend acceptance test, while leaving visual ownership under R1.

## Minors

### m1. The m6 repair is asymmetric

The dispute is right that adding a new target breaks three existing tests. I verified that by monkeypatching an extra target; all three failed.

However, after the fixtures are extended, deleting `heatmap_columns` from `_retention_policy_targets` leaves those fixtures unused and the tests green. The end state is not pinned against removal.

Fix: add a direct assertion that the target tuple exists and uses `retention_heatmap_days`.

Evidence:

```powershell
$env:PYTHONPATH='src'
python -m pytest -s -p pytest_asyncio.plugin -p no:cacheprovider tests/test_coverage_audit.py -q
```

Baseline result: `8 passed in 2.09s`. The in-memory deletion simulation returned `changed=[]` and no SQL mentioning `heatmap_columns`.

### m2. Rev 2 dropped the restart-loss risk

Rev 1 line 705 records that an in-memory partial tier-4 bucket can lose up to 255 seconds on restart. Rev 2 still uses in-memory accumulators but omits the risk.

Fix: restore it and decide whether restart drops or emits a PARTIAL bucket.

### m3. Two stale references survive the warning

- `tasks/book-persistence-plan.md:317-318` says m6 is scheduled in A4; it is A3 step 9.
- Line 126 says A-D21 moves the alarm to table growth; A-D21 and lines 1181-1184 explicitly say size ceiling.

Fix both references.

## Composition axis

### Planned file map

| Work | Files edited |
|---|---|
| A0 | `tasks/book-persistence-plan.md` |
| A1 | `tests/heatmap/test_codec.py`, `src/booksmart/heatmap/codec.py`, missing shared fixture |
| A2 | `tests/heatmap/test_sampler.py`, `src/booksmart/heatmap/sampler.py` |
| A3 | `core/models.py`, `recorder/batch_writer.py`, migration 0035, `config.py`, `main.py`, `test_coverage_audit.py`, `monitoring/service.py`, migration harness |
| A4 | `test_store_wiring.py`, `main.py`, feasibility doc, market ledger |
| A5 | history-action test, `heatmap/repository.py`, `websocket/server.py`, feasibility doc |
| A6 | `bkh2.test.ts`, `bkh2.ts`, missing shared fixture |
| A7 | `fetchHeatmapHistory.test.ts`, `fetchHeatmapHistory.ts` |
| C0 | `tasks/book-persistence-plan.md` |
| C1 | bridge test, `SubscriptionManager.cs`, `CommandListener.cs` |
| C2 | unnamed new probe under `scripts/`, feasibility doc |
| C3 steps 8-9 | seed-state test, `order_book.py`, `nats_feed.py`, `main.py` |
| C3 steps 10-13 | reseed test, `book_reseed.py`, `config.py`, `main.py` |
| C3 step 14 | feasibility doc, market ledger |

Actual cross-track intersections are five files, not one:

- `tasks/book-persistence-plan.md`
- `src/booksmart/config.py`
- `src/booksmart/main.py`
- `docs/heatmap-feasibility.md`
- `docs/market-dynamics-ledger.md`

### Concurrent pairs permitted by the schedule

If `Order` rows are barriers, only these implementation pairs overlap:

- C1 with A1
- C3 steps 10-13 with A2

Those pairs are file-disjoint.

If the `Blocked by` column and “everything else can run at the same time” are authoritative, the plan permits:

- C1 with A1, A2, or A3
- C3 steps 8-9 with A1
- C2 with A1, A2, or A3
- C3 steps 10-13 with A1, A2, or A3
- C3 step 14 with A1, A2, or A3

That interpretation permits the verified A3 versus C3 step 11 collision. The plan must state which interpretation is authoritative.

## Disputes adjudicated

### m6

**Original finding refuted; prescribed end state still incomplete.**

Adding the target does break all three exact-equality tests, exactly as rev 2 says. But merely extending the fixtures does not pin the target against later deletion. Add a direct target-list assertion.

### B10

**The original arithmetic finding is resolved. A size ceiling is an adequate substitute, provided it is honestly named and tested.**

Verified facts:

- `db.pgdata_growth_gb_per_day` is a whole-database GiB/day gauge.
- `db.hypertable_size.{table}` is bytes, not growth.
- The material sizing arithmetic reconciles: 0.3048 GiB/day at measured N=203, 1.3608 GiB/day at N=1024, across three products.
- An 8 GiB ceiling is above the 4.082 GiB maximum one-sided three-day case.

B4 now creates retention in the migration, removing the earlier combination of no retention plus no reachable alarm. B10 therefore does not survive as a blocker. What survives is M9: the replacement ceiling is untested, and the change map still misnames it as growth.

## Open, needs a ruling

1. **R1 timing:** Phase 3 builds the history reader, or Phase 3 only establishes a history-capable ingestion seam.
2. **Coarse state aggregation:** whether one bad tier-zero source marks an entire coarse bucket, or whether seed and integrity flags need different aggregation rules.
3. **Schedule semantics:** whether numbered rows are barriers or only the `Blocked by` graph controls concurrency.

The paragraph added in `docs/heatmap-poc-plan.md` is correct. The arithmetic forces a persisted history source: three days is 5,184,000 columns at 50 ms, while the ring holds 2,400 columns or 120 seconds. It also correctly narrows ownership to the POC renderer. It does not settle the remaining scheduling choice.

## What I verified as correct

- Direct tier-zero rollup: exhaustive enumeration reproduces 18,432 cascade failures out of 65,536 and minimal counterexample `(0, 0, 1, 15)`.
- BKH2 header: the documented format is 40 bytes and `"BKH2"` decodes little-endian as `0x32484B42`.
- The 1024-row band and offsets 0 through 1023 are internally consistent.
- Column-rate and material storage arithmetic reconcile.
- The base64 transport diagnosis is correct: the existing reply path serializes through JSON and the queue carries strings.
- The requested-instrument registry lookup and 0.10 versus 0.25 tick sizes are correct.
- Migration-created retention removes the original weekly first-boot gap in principle.
- The two explicitly parallel schedule rows are file-disjoint.
- Required `.gitignore` exceptions for the feasibility doc and ledger already exist.
- R1’s 3-day, 120-second ring, and 162-seconds-per-pixel arithmetic is correct.

## Cull

After deduplication:

- Raw candidates: **31**
- Verified findings: **19**
- Refuted and culled: **9**
- Open design questions: **3**

Culled candidates included accidental loss of the seven-day extension path, a requirement for caller-controlled `max_columns`, the old HEAT_COLUMN replay assertion, the unrelated `capture.py` scope defect, `.gitignore` as a write collision, cross-track migration/frontend collisions, the direct-rollup arithmetic, and objections to R1’s arithmetic or ownership narrowing.
EXIT=0

---

# CONSOLIDATION

Written after both legs were on disk. Every finding from **both** legs, including my own, was put
through a refutation attempt against the code and the runtime before it was allowed into the list
below. Attribution is `opus` / `codex` / `both`.

## Cull

| Leg | Raw | Verified | Refuted or materially weakened |
|---|---:|---:|---:|
| opus (leg 1 + addendum) | 28 | 25 | 3 |
| codex | 31 (its own count) | 19 | 12 (9 by codex, 3 more here) |
| **after dedup** | **44** | **34** | 10 overlaps merged |

**Refuted by opus, on opus's own findings:**

1. **L1-B2 as stated.** It claimed A-D10 and A-D19 encode "the same physical situation" two ways. They
   encode two *different* situations (no mid available; `seed_state()` reports UNSEEDED) and an
   implementation separates them without difficulty. The blocker does not survive. Two narrower
   findings do, and they are M8 and m10 below.
2. **The retention-boundary hole.** I expected 3-day retention against a 3-day chart to eat the left
   edge. It does not: with 6-hour chunks a chunk is dropped only when its end is older than
   `now - 3d`, so every row newer than `now - 3d` is in a surviving chunk. The finding survives only in
   the much weaker form at m8.
3. **A structural 1024-row ceiling on the band.** I argued the 10-bit `row_offset` makes the band width
   structural, contradicting rev 1's "the band is a policy". Refuted: `addr = (side << 15) | row_offset`
   leaves bits 10 to 14 free, so a decoder masking `0x7FFF` handles any band to 32,768 rows with no
   format change. The residue is one clause of specification, folded into m9.

**Refuted or weakened here, on codex's findings:**

1. **codex B2 severity.** Codex ranked "compression is never enabled" a blocker. Downgraded to major:
   `add_compression_policy` on a hypertable with no compression configured raises, so A3 step 8's own
   `→ verify` (`alembic upgrade head`) catches it on the first run. The half that is *not* self-catching
   is the dropped `segmentby`, which is why it stays a major rather than a minor.
2. **codex m2 (restart loses a partial bucket).** Real in rev 1's design, mostly closed in rev 2's.
   Rev 1 called it "a blank stripe"; under rev 2's A-D5 the restarted accumulator emits at the next
   boundary with `source_count` short and bit6 PARTIAL set, so it is a *dim* stripe that says so. What
   survives is only the missing line in A. Risks.
3. **codex's cull of "accidental loss of the seven-day extension path".** Codex culled it; I keep it, as
   m8. See the disagreements section.

**Findings both legs produced independently** (the strongest signal in the set): the BatchWriter hoist,
the false concurrency guarantee, the missing request contract, the two uncreated settings, the wrong
compression precedent, the dropped weekend acceptance, and the m6 repair being asymmetric. Seven
convergences out of thirty-four.

## Blockers

**BL1 [both] `tasks/book-persistence-plan.md:800, 1027-1045` (A-D18, A4 steps 11-12). The BatchWriter hoist starts the capture recorder, and the plan's own red test asserts an outcome its own code makes false.**

A-D18 claims "Every downstream site stays keyed to `recorder_enabled` alone." The claim is false in the
strongest available sense:

```
$ grep -n "recorder_enabled" src/booksmart/main.py
1856:        and settings.recorder_enabled
```

One occurrence, and it is the gate being changed. **No downstream site is keyed to `recorder_enabled`
at all**; 65 references to `batch_writer` are keyed to the object's existence. `main.py:1853-1889` is
one `if` whose body constructs `batch_writer` (`:1861`), `coverage_tracker` (`:1862`) and
`capture_recorder` (`:1870-1888`), and `capture_recorder.connect()` runs at `:5785` on nothing but a
`None` check. Hoisting the condition starts a live NATS recorder under a flag that says it is off.

The test cannot pass either. A4 step 11's `test_recorder_only_sites_stay_off_when_recorder_disabled`
asserts "the `:4239` guard still evaluates to skip", and `:4239` is
`if bar_repo is None or batch_writer is None`, with `bar_repo` keyed to `bars_cfg.persist`
(`main.py:2073`, `feeds/bars/config.py:17`, default `True`). Both operands are false after the hoist,
so the audit runs. An implementer resolves that by weakening the test.

Rev 1's A-D13 had the mechanism and rev 2 replaced it with the wrong assertion:
"Hoist the `BatchWriter` construction out from under `settings.recorder_enabled`, **leaving
`CaptureRecorder` and `CoverageTracker` under it**."

Fix: restore rev 1's sentence. Split the block; `batch_writer` on `(recorder_enabled or
heatmap_store_enabled)`, the other two on `recorder_enabled`. Then pin more than one downstream site.

**BL2 [codex] `:985-1023` (A3). The one phase that is an irreversible schema migration is the one phase with no red step, against the plan's own contract two pages earlier.**

`:894`: "Every phase: the red test is committed alone first, then the code." A1 opens with step 3 red,
A2 with step 5 red, A4 with step 11 red, A5 with 16, A6 with 19, A7 with 21. **A3's steps 7, 8, 9 and
10 are all code.** Nothing is committed red for the schema, the chunk interval, the compression layout,
the retention interval or the 8 GiB threshold.

This is a regression: rev 1's A3 step 6 was `tests/test_migration_0035.py`, red, asserting "the table
exists, is a hypertable, has the unique index, has a compression policy and a 6-hour chunk interval".
Rev 2 deleted it on M4's correct ground (the pytest cannot reach a live database) and replaced it with
the PowerShell harness without re-establishing any red state.

Fix: once BL3 is ruled, commit the 0035-specific harness assertions red and alone, then the model and
migration. Give the monitoring threshold its own red test in pytest, where it is reachable.

**BL3 [codex] `scripts/test_migrations_timescale.ps1:238-249, 297-305`. The "exact repair" the plan hands the operator does not repair the harness, and the harness cannot assert a per-table policy even after it is fixed.**

The plan (A-D12 at `:794`, A0 step 2 at `:917-923`) surfaces the red harness correctly and STOPs on it
correctly, which is right. The repair it hands over is "two hard-coded revisions, `'0022'` at `:217-219`
and `0021` as the `downgrade -1` target at `:238-240`". That is not sufficient:

```
:240   if ($revision[0] -ne '0021') { throw "downgrade -1 should land on Alembic revision 0021" }
:241-244  foreach ($table in @('staging_mech_directives', 'regime_transitions')) { ... should drop $table (0022) }
:245-248  foreach ($table in @('signal_attempts', 'staging_signal_attempts')) { ... should drop $table.decision_json (0022) }
:249   Assert-0021Applied
```

`Assert-0022Reverted` does not merely name a revision. It asserts that 0022's **tables and columns are
gone**. A `downgrade -1` from a head of 0035 lands on 0034, where every one of those objects must still
be there. Change the two literals and the function still throws, on a different line, for a reason the
plan never mentions. An operator applying the handed-over repair gets a still-red harness.

Second half, and it is a verify that cannot fail: the policy check at `:297-305` asserts only that
*some* job named `policy_compression` and *some* job named `policy_retention` exist anywhere in the
database. Adding `'public.heatmap_columns'` to the expected list gets its hypertable presence checked at
(a) and **nothing at all checks that it has either policy**. A3 step 10's `→ verify` is that harness.

Fix: the operator's ruling needs to cover a rewrite of `Assert-*Reverted` to be head-relative, plus new
`Assert-0035Applied` / `Assert-0035Reverted` functions asserting the table, the 6-hour chunk interval,
the compression configuration and its 12-hour job, the exact 3-day retention, and that 0034's objects
survive the downgrade.

**BL4 [opus] `:947-983` (A2) against `docs/heatmap-poc-plan.md:915-926`. The sampler has no drift-corrected clock, and success criterion 3 is exactly what a naive sleep breaks.**

Rev 1 built it with an "absolute-target clock per D22". Rev 2 says "one 1 Hz task per product" and cites
D22 nowhere in Part A. `asyncio.sleep(1.0)` sleeps *at least* 1.0 s, so with A-D3's absolute epoch
buckets the loop slips and drops an epoch second on a healthy process. Two of A's own gates then read
that as a defect: criterion 3 ("a 60-second window holds **exactly** 60 tier-0 rows") fails
intermittently and presents as a flake, and A-D5 starts stamping bit6 PARTIAL on coarse columns from a
healthy loop, which is POC `:926`'s "self-inflicted scars" written into the archive rather than shown on
a screen.

Fix: adopt D22 in A-D1, and copy POC `:1511`'s `test_a_one_second_clock_jump_emits_one_column`.

**BL5 [both] `:1213, 1233-1257` (Ordering). The composition claim is false, it names a pair that cannot collide, and it misses the pair that can.**

The plan says the two tracks "touch disjoint files with **one** exception: `src/booksmart/main.py`",
naming C3 step 11 against A4 step 12, and rules that "those two steps must not run at the same time."

The named pair is already serialised by the plan's own schedule. A4 is row 9, blocked by rows 6b, 7 and
8; row 8 is blocked by row 6a, which is where C3 step 11 lives. If the C2 gate fails, rows 6a and 8 do
not exist and C3 step 11 never runs. The collision is unreachable in both branches.

The reachable one is unnamed. **A3 is row 7 (blocked by 2 and 6b); C3 steps 10-13 are row 6a (blocked by
5).** Neither blocks the other and `:1213` says "everything else can run in either order or at the same
time". They collide on two files, not one:

- `src/booksmart/config.py`: A3 step 9 adds `retention_heatmap_days` at "`config.py:535-550`"; C3 step 11
  adds "Three fields on `Settings` (`config.py:525-551`)". The two cited ranges **overlap**, in the same
  class body, on a tree where nothing warns.
- `src/booksmart/main.py`: A3 step 9 edits `_retention_policy_targets` (`:1086-1106`); C3 step 11 edits
  `:5509` and `:5883`.

Codex adds the ambiguity that makes it live: if the `Order` column is read as a barrier, only C1/A1 and
C3 10-13/A2 overlap and those are file-disjoint; if `Blocked by` is authoritative, the collision above is
permitted. `:1213` settles it in favour of `Blocked by`. The plan must say which reading binds.

Fix: name the real pair, add `config.py` to the exception list, and state the schedule's semantics.

**BL6 [both] `:796-799, 1074-1136` (A-D14, A5, A7). There is no request contract, so A5 and A7 cannot be implemented from this plan.**

A-D14 specifies the reply. Nothing specifies the request. Part A contains no `from_ms`, no `to_ms`, no
statement of who chooses `tier`, no rule mapping a visible span to a tier, no query ordering, no
statement of whether `next_before` is exclusive, and no rule by which A7 decides the range is covered.
A5's seven tests reference `t_join`, `truncated` and `next_before` without any of them being defined.

Rev 1 had all of it in A-D10: the request `{instrument, from_ms, to_ms, max_columns?}`, server-side tier
selection by "the smallest tier index `i` with `span_s / TIER_SECONDS[i] <= max_columns`", a server-side
clamp to `[200, 4000]`, and a test pinning the rule on four spans. Rev 2's A-D15 says the cap "forces
paging only when a client asks for **a finer tier**", so rev 2 has moved the choice to the client without
saying so and without giving any component the span-to-tier function. Its owner would be the renderer,
which A does not build and R1 does not cover, so this is a second unowned decision hiding behind the
first. Rev 1's bound also dies with it: "a client cannot ask for 3 days at 1 s" becomes 259,200 columns
in 64 pages.

Fix: one authoritative request-and-pagination decision. Restoring rev 1's server-side rule removes an
unowned decision rather than adding one.

**BL7 [both] `:797, 802, 1003-1042` (A-D20, A3 step 9, A4). Two settings are used by three phases and created by none, and the omission makes A4's red test red for the wrong reason.**

A-D20 declares `heatmap_store_enabled` and `heatmap_store_max_read_bytes`. A4 steps 11 and 12 read the
first; A5 and A-D15's byte cap need the second. A3 step 9 creates only `retention_heatmap_days`. No step
creates either store setting.

The consequence is concrete, because `Settings.model_config` is `{"extra": "ignore"}`
(`config.py:554`): `Settings(recorder_enabled=False, heatmap_store_enabled=True)` silently drops the
unknown key, and the test then dies on `AttributeError` rather than on the writer being absent. The plan's
own evidence rule is that the red commit shows the test "failing for the stated reason". It would not.

Fix: create both in A3 step 9 with the other settings edit, and add that edit to BL5's concurrency rule.

## Majors

**M1 [opus] `tests/test_core_postgres_migration.py:57-67`. A3 step 7 breaks a fourth existing test that neither rev 2 nor the first council enumerated, and step 7's stated verification cannot detect it.**

Proven by execution, not by reading:

```
assertion holds after adding the model? False
extra in model_tables: ['heatmap_columns']
```

The test computes `{name for name, table in Base.metadata.tables.items() if table.schema is None} -
PREEXISTING_MIGRATION_TABLES` and asserts equality with
`set(migration.CORE_TABLE_NAMES) - PHASE11_DROPPED_TABLES`. Adding `HeatmapColumnModel` to
`core/models.py` puts `heatmap_columns` on the left side only. A3 step 9 enumerates three breakages in
`test_coverage_audit.py`; this is a fourth, in a different file, from step 7 rather than step 9.

Step 7's `→ verify` is `pytest tests/test_migration_0013.py`, whose `MODEL_SPECS` is a hard-coded list
of migration 0013's twelve models and whose three tests assert the revision string, that table set, and
the reconciliation targets. Nothing in it reacts to a new model, so the verify cannot fail.

Repair is one line in `PREEXISTING_MIGRATION_TABLES` (`:11-30`). The point is that it belongs in the
plan as scheduled work, with a verification that would notice.

**M2 [codex] `:786-801, 820-835, 952-979`. The coarse tiers have no header semantics at all.**

A-D4 keys the accumulator on `(side, abs_tick)`, so emitting a tier-1 to tier-4 frame requires choosing
a `base_tick` to re-reference every absolute tick against. Nothing in rev 2 says which. Nor does anything
say what `mid_tick` holds on a coarse frame, nor how RESYNC, UNSEEDED, SATURATED, SUSPECT, DIVERGED and
UNCONFIRMED aggregate across 4 to 256 source columns.

Rev 1 specified it: "`base_tick` for a coarse column is the base of its LAST source column, and offsets
are re-referenced to it; `mid_tick` likewise. Flags OR together across the bucket." Codex's caution is
right and worth keeping: restoring the OR blindly is wrong under rev 2's A-D19, because an UNSEEDED
column now carries its levels, so one bad second would mark a 256-second column unseeded. This needs a
fresh decision, not a restore.

**M3 [codex] `:796, 798, 1084-1092`. `tick_size` is resolved and has nowhere to go.**

A-D16 rules that `tick_size` resolves from the requested instrument, with a real hazard behind it (GC
0.10 against ES/NQ 0.25 is a 2.5x price axis error). A5's `test_tick_size_from_requested_instrument`
asserts "a GC request served by an NQ-bound server resolves 0.10 and not 0.25". A-D14's reply envelope is
`{"instrument", "tier", "band_ticks", "truncated", "next_before", "columns"}` and contains no
`tick_size`, so the test has no output field to read. Rev 1's envelope had it:
`{tier, tier_seconds, tick_size, instrument, count, frames}`. Another silent drop.

**M4 [both] `:823`. `symbol_id` is a u16 in every stored frame with no producer anywhere.**

```
$ grep -rn "symbol_id" src/ frontend/src/ tests/
(no output)
$ grep -n "symbol_id" docs/heatmap-poc-plan.md
511:  6    2   u16    symbol_id
```

It exists in the BKH1 header table and the BKH2 header table and nowhere else in the repository. No
decision, mapping, registry or setting supplies it, in either plan. A1's `test_header_field_offsets`
asserts that each offset "returns the documented value", and for this field there is no documented value,
so the red test cannot be written. This was leg 1's open question; codex's grep closes it.

**M5 [codex] `:929-930` against `:1107-1111`. The shared golden fixture has no path and no owner, and the two phases describe different artifacts.**

A1: "a hand-built level set encodes to an exact byte string written as **a hex literal in the test**".
A6: "the fixture is **a golden frame generated by the Python encoder and committed once**, read by both
test suites", and success criterion 4 rests on it being one file. A hex literal in a Python test is not
a file a vitest suite can read. No step creates the fixture, and no existing file matches.

**M6 [codex] `:803, 1016-1023`. The 8 GiB ceiling is a new guard with no test and no reachable instrument.**

A3 step 10 appends a threshold to `self._thresholds` and verifies with the PowerShell migration harness,
which cannot exercise `MonitoringService._evaluate_thresholds`. No test in the tree mentions
`db.hypertable_size.heatmap_columns`. Under `pin-the-defect` a new guard gets a mutation that kills it;
this one has neither a test nor a mutation.

**M7 [both] `:717-752`. The weekend acceptance test was dropped, and the design question it would have answered is open.**

The Goal at `:719-720` says the store exists "so that a chart opened at the weekend can draw the last 3
days of liquidity". None of the seven criteria tests anything with the tape shut. Rev 1 had it twice: as
criterion 4 ("This is the requirement, so it is a named acceptance test and not an inference") and as an
executable step 15 ("On a Saturday, with the tape shut, issue the same request twice a few hours apart
... verify: identical frame counts and identical newest `epoch_ms`").

It is not bookkeeping, because the weekend behaviour is undetermined by the design:

- `OrderBook` has **no time-based expiry**. `get_resting_levels()` (`order_book.py:293-305`) returns every
  entry in `self._levels` and computes an `age_s` per level. **A discards `age_s`**; no decision reads it.
- `clear()` (`:154-165`) is documented "called on reconnection".
- `replace_mbp_levels` clears the levels on `_MBP_CLEAR` / `_MBP_NO_BOOK` (`:185-191`) and on
  `_MBP_SNAPSHOT` (`:193-206`).

So whether a Saturday column holds Friday's frozen book, an empty band, or A-D10's header-only frame turns
on whether Rithmic sends a clear at the session close, which cannot be settled by reading code. If it does
not, the store writes 115,088 columns per product per day of a frozen Friday book and the weekend chart
draws 43 hours of liquidity that is not there, with all seven criteria green.

**M8 [opus] `:827` against `:1112-1116`. `row_count = 0` erases the only per-frame record of the band height, on exactly the frames A6 must still expand to 2048.**

The frame defines `row_count` as "1024, or 0 for a header-only frame", and A-D10's last link emits 0.
A6's `bkh2.ts` decodes one frame and returns `dense`; `test_offset_1023_writes_the_last_row` asserts
`dense.length === 2048` and `test_header_only_frame_yields_all_zero_dense` asserts an all-zero dense.
Sizing `dense` from `row_count` gives the header-only frame a zero-length array, a different shape from
every other column; hard-coding 2048 makes `row_count` decorative and undercuts A-D12's argument that
the width must be recorded so the archive survives a widening. `band_ticks` does not rescue it: A-D14
carries it once per reply, not per frame.

Fix: keep `row_count = 1024` always and let `level_count = 0` mean header-only, which it already does.

**M9 [opus] `:792, 937`. `base_tick`, `mid_tick` and `scale_ref` are undefined in the header-only frame, which is the defect A-D10 exists to fix, one level down.**

A-D10's own rationale: "`base_tick` is derived from `mid`, and A-D19 mandates persisting exactly the
states in which there may be no BBO, so rev 1 left `base_tick` undefined in the one case it had
legislated for." Rev 2 legislates the header-only frame and then does not say what its `base_tick`
(offset 20), `mid_tick` (offset 28) or `scale_ref` (offset 26) hold. A1's `test_header_only_frame`
asserts only "a 40-byte frame with an empty payload", so nothing pins them.

**M10 [both] `:994-998` (A3 step 8) against `alembic/versions/0016_retention_honesty_compression.py:49-51`. Compression is never enabled, and the cited precedent cannot enable it.**

0016's `_replace_compression` removes and re-adds a policy on tables whose compression is already
configured. The enabling precedent is `0013_data_repository.py:116-125`, which runs
`ALTER TABLE ... SET (timescaledb.compress, timescaledb.compress_segmentby = '...')` first. As written,
`add_compression_policy` on the new table raises. That half is self-catching at step 8's own
`alembic upgrade head`, which is why this is a major and not a blocker. The half that is **not**
self-catching is rev 1's dropped layout, `segmentby (instrument, tier)`, `orderby ts DESC`: a policy
added with the default segmentby compresses badly and nothing in the plan would notice.

**M11 [codex] `:1046-1049` (A4 step 13) against `scripts/deploy.ps1:482, 501-503, 543-547, 556`. The prescribed deploy order cannot be executed with the repository's own deploy tool.**

The plan: "Apply migration 0035 to the production database **first**; then rebuild the product image;
then `docker compose up -d`." `deploy.ps1` does the opposite of the first two and for a recorded reason:

```
:482   docker compose ... build
:501   # by migrating the DB to head with the FRESHLY-BUILT image BEFORE the live app
:543   Write-Host "Migration gate: applying 'alembic upgrade head' ..."
:544   docker compose ... run --rm --no-deps booksmart alembic upgrade head
:546   ERROR: 'alembic upgrade head' FAILED. The live app is UNTOUCHED (still on the previous image).
:547          ... This gate is what stops the 2026-06-15 crash-loop.
:556   docker compose ... up -d
```

Build, then migrate from the fresh image in a throwaway container with `--no-deps`, then recreate. The
plan's order asks for the migration to be applied before the image that contains `0035_heatmap_columns.py`
exists, so it is not executable as written; the operator would deviate by hand on a production migration.
The plan's stated hazard is also mis-attributed: "a rebuild that lands before the migration means every
insert fails" is wrong, because a build starts nothing. It is the **recreate** that must not precede the
migration, which is what `deploy.ps1` already enforces.

**M12 [codex] `:784, 791, 794, 989-1002`. There is no authoritative table definition.**

The schema is scattered across A-D2, A-D9 and A-D12 and inferred from the 136-byte size derivation, and
SQL types appear nowhere: no `timestamptz`, no `smallint`, no nullability, no index statement. A3 step 8
says "create the table". Rev 1 listed every column with its type. For a migration phase this is the
single most consequential omission after BL2.

**M13 [both] `:1006-1015` (A3 step 9). The m6 repair leaves the end state unpinned, which is the same defect the council named, arriving by a different route.**

Rev 2's dispute is correct and is adjudicated below. What survives is that extending
`_full_retention_settings()` and `_all_policies_match_rows()` makes the three tests green while pinning
nothing about the target list: delete `heatmap_columns` from `_retention_policy_targets` afterwards and
the extended fixtures go unused and the suite stays green. Codex ran it: baseline `8 passed in 2.09s`;
with an extra target monkeypatched in, all three fail; with the target removed after the fixtures are
extended, `changed=[]`, no SQL naming the table, green. The plan needs a direct assertion that the tuple
exists and reads `retention_heatmap_days`, which is rev 1's `test_retention_targets.py` with its stated
mutation. A3 also carries no mutation list at all, alone among the phases.

**M14 [opus] `:1193-1198` and A-D11's lost half. The row's `ts` and the bucket interval are undefined.**

Rev 2 defines the frame field (`:825`, "`epoch_ms`  bucket close, epoch-aligned per A-D3") and never ties
the table's `ts` column to it, and never states the interval. Rev 1 did both in one sentence: "`ts` is the
bucket CLOSE and a column covers `(ts - d, ts]`". A-D17's partition claim is a claim about the row's `ts`,
and the rollup's bucket membership needs the half-open form to avoid double-counting the boundary column.

**M15 [both] `:824` (`column_idx`) against `docs/heatmap-poc-plan.md:462-485`.**

The BKH2 header carries `column_idx` "day-relative, per POC D4", and D4 is hard-coded to a 50 ms cadence
(`// 50`) with an integrity check `absIdx % 1_728_000 === column_idx`. 1,728,000 is a UTC day at 50 ms.
At A's tier periods the day divides into 86,400 / 21,600 / 5,400 / 1,350 / 337.5 columns, and **the tier-4
figure is not an integer**, so a day-relative index at tier 4 is either not day-aligned or not
256-second-aligned. Part A neither redefines `column_idx` for its tiers nor schedules a test for it, the
UTC rollover, or `absIdx`. Codex reached the same field from the missing-test side.

**M16 [opus] `:756-764, 783` against `docs/heatmap-poc-plan.md:98, 915, 1420-1425`. The handoff to POC Phase 3 is written down on both sides and the two sides do not agree.**

The scope boundary claims Phase 3 mounts on "a band, address maths and codec that already exist". POC
Phase 1.4 specifies the same module as
`ColumnSampler(order_book, tick_size, row_count=1024, interval_ms=50, drop_counters=..., divergence=...)`
with `sample(now_ms) -> bytes` and `run(emit)` carrying D22's clock, plus a new band-scoped
`OrderBook.iter_band(lo_price, hi_price)` walking the levels once with no sort. Rev 2 names none of those,
rules a different producer hook (A-D7's `get_resting_levels()`), and omits D22. A-D1's citation of the
handoff lists D3/D4/D6/D7/D8/D9 and omits D22 and Phase 1.4 entirely, which is how the disagreement stayed
invisible. Phase 3 gets a rework rather than a mount, which is the outcome the plan's own design
principles are quoted against.

## Minors

**m1 [opus]** `:770` cites `docs/heatmap-poc-plan.md:234` and `:1676`. Both moved to `:248` and `:1690`,
by exactly the 14 lines commit `7481b43` added, which is the commit that narrowed R1 and that this gate
was asked to review. The citations were stale on arrival.

**m2 [both]** Three stale cross-references the A. Steps warning does not cover. `:317` says the m6 repair
"is scheduled work in A4"; it is A3 step 9, which the warning at `:901-903` says. `:126` says A-D21 moves
the alarm "to the table's own growth", using the exact phrase A-D21 says names a quantity the code does
not compute. A3 step 10 calls the harness variable `$expectedTables`; it is `$expectedHypertables`
(`:33-43`), and it holds nine entries where A-D12 says eight.

**m3 [opus]** A-D13 and A3 step 9 say "the other ten `retention_*_days` fields". There are eleven, at
`config.py:535` and `:541-550`.

**m4 [opus]** A2 is row 6b and A3 is row 7, so the sampler writes through
`BatchWriter.add("heatmap_columns", ...)` before the table or the `_TABLES` entry exists.
`batch_writer._enqueue` (`:169-184`) creates a deque for any unknown key and reports the row accepted, so
the mismatch surfaces at flush and not at the call. Either order A3 before A2 or say that A2's sampler is
unit-tested against a fake writer only.

**m5 [opus]** A-D4's "about 32 KB of state" is roughly five times low: four accumulators of about 203
entries with a `(side, abs_tick)` tuple key and an int value is nearer 150 to 200 KB in CPython. The
conclusion (the state is small) is unaffected.

**m6 [opus]** R1 still carries "Recommendation: option 1" above the 2026-08-14 narrowing paragraph, and
the narrowing argues option 2 is what the design principles point at. A reader who stops at the
recommendation gets the opposite answer from a reader who finishes the section.

**m7 [codex, weakened here]** Rev 1 recorded that a restart loses an in-memory partial bucket, up to 255 s
at tier 4. Rev 2 still uses in-memory accumulators and A. Risks does not mention it. Rev 2's A-D5 already
covers most of the harm: the restarted accumulator emits at the next boundary with a short `source_count`
and bit6 PARTIAL, so it is a dim stripe that says so rather than rev 1's blank one. What is missing is
one line in A. Risks and a decision on whether to emit or drop.

**m8 [opus, disputed by codex]** `retention_heatmap_days` went from rev 1's 7 to rev 2's 3, and
`INTERVAL '3 days'` is written into migration 0035. The ruling that produced the number is about the
chart: `docs/heatmap-poc-plan.md:116-119` rules the span "initially 3 days, with an explicit intention to
raise that to 7 days or more". Nothing rules retention. Retention equal to the span is arithmetically
sufficient today; what it costs is that exercising the stated intention leaves the chart's left half empty
for a week. The sizing table prices 7 days at 2.134 GiB against A-D21's 8 GiB ceiling.

**m9 [opus]** Entry ordering in the payload is unspecified. Rev 1 pinned "sorted ascending by offset".
A1's `test_encode_golden_bytes` is order-dependent and must be written **before** the encoder exists, so
the author cannot produce the hex literal without inventing an order the plan does not state. That is how
a golden fixture stops being a specification and becomes a transcript. One clause fixes it, and the same
clause should say the decoder masks `addr & 0x7FFF` so the band stays a policy.

**m10 [opus]** Bit1 has two producers, the unseeded book (A-D19) and the no-mid column (A-D10), and the
plan never says so, so any count of unseeded columns taken from the archive conflates them.

## The four questions the operator asked explicitly

**m6, adjudicated: rev 2's dispute is UPHELD, and the council's finding survives in a different form.**
Both legs agree the three exact-equality assertions break; codex proved it by running the suite. The
council's phrase "lands unpinned" was wrong about the mechanism and right about the outcome, because the
prescribed repair pins the new target only until someone removes it. See M13. This is the good kind of
dispute: rev 2 was right to push back and stopped one step short of the finding underneath.

**B10, adjudicated: the finding does NOT survive; two residues do.** Both legs confirm
`db.hypertable_size.{table}` is a size gauge in bytes and `db.pgdata_growth_gb_per_day` is whole-pgdata,
so "alarm on that table's own growth" named a quantity the code does not compute. A-D21's ceiling is the
right answer with the machinery that exists, it is honestly labelled inside the decision, and the sizing
that justifies it reconciles (0.3048 GiB/day at the measured N = 203, 1.3608 at N = 1024, 8 GiB above the
4.082 GiB three-day maximal case). The residues are M6 (the ceiling is untested) and m2 (the change map
still calls it growth).

**The red migration harness, judged: surfaced correctly, handled inadequately.** STOPping rather than
repairing is right and is what AGENTS.md requires. But the repair handed over is wrong (BL3), the harness
cannot assert a per-table policy even once repaired (BL3), and A3 has no red step of its own to fall back
on (BL2). A3's success criteria cannot be met by the route the plan names.

**The stale-numbering warning, judged: insufficient in scope.** Its own text limits it to "two rows of the
change map". At least three other cross-references are stale and it covers none of them: `:317`, `:126`
and the two POC line numbers at `:770` (m1, m2).

## Disagreements between the legs, and how they were settled

1. **Severity of the BatchWriter hoist.** codex major, opus blocker. **Settled as blocker**: the phase is
   unimplementable as written, because step 11's test contradicts step 12's code, and the failure mode is
   a live NATS recorder running under a flag that says it is off.
2. **Severity of "compression is never enabled".** codex blocker, opus major. **Settled as major**: the
   failure is loud at step 8's own `alembic upgrade head`. Kept as a major rather than a minor for the
   dropped `segmentby`, which is silent.
3. **The seven-day extension path.** codex culled it as a non-finding; opus keeps it as m8. **Settled by
   keeping it, at minor**: codex is right that nothing breaks and the arithmetic is sound today, and the
   cost is real and specific, a one-week wait at the moment the operator exercises a ruling that is
   already written down.
4. **The restart-loss risk.** codex reported it at rev 1's severity. **Settled as weakened**: rev 2's
   `source_count` and PARTIAL close most of it.
5. **Two findings only one leg reached, both verified here.** Only opus found the D22 clock (BL4), the POC
   Phase 1.4 handoff mismatch (M16), `row_count = 0` erasing the band height (M8), and the fourth broken
   test proven by execution (M1). Only codex found A3's missing red step (BL2), the harness repair being
   wrong (BL3), the coarse-tier header semantics (M2), `tick_size` having nowhere to go (M3), the golden
   fixture's two shapes (M5), the untested ceiling (M6), the deploy order (M11) and the absent SQL schema
   (M12). Eight from codex and four from opus that the other leg did not reach, which is the argument for
   the second leg stated as a measurement.

## Open questions

1. **Whether Rithmic clears the book at the session close.** This decides M7. Not answerable by reading
   code and not answerable without the live feed on a Saturday.
2. **Coarse-flag aggregation.** M2 establishes that nothing defines it. Whether an OR is right under
   A-D19's "UNSEEDED still carries its levels" is a design ruling, not a defect.
3. **Schedule semantics.** Whether the `Order` column is a barrier or the `Blocked by` graph is
   authoritative. `:1213` reads as the latter, which is what makes BL5 live, but the plan should say so.
4. **R1's timing**, which the plan already carries as open and which the POC ruling narrows but does not
   close.
5. **Whether the full Python suite is green at current HEAD.** Not run: 7m32s by the plan's own figure, and
   HEAD has moved past the recorded `458cfd1` baseline on docs-only commits. The three test files this
   gate touched directly are green.

## Verdict

**REJECT. Rev 2 is not ready to implement from.** Seven blockers, sixteen majors, ten minors, from a
council in which **both legs ran** (opus blind first, then `gpt-5.6-sol` at `high` effort, read-only,
exit 0).

The shape of the failure is worth stating, because it is not carelessness. Rev 2 is a large improvement
on rev 1 and every piece of arithmetic in it reconciles, to the digit, on every check either leg ran. What
it did not get is a pass over Part A as a whole, and the specific reason is the one the operator named: the
planner wrote Part A from a document that recorded what rev 1 got wrong and was silent on what rev 1 got
right. Eight of the thirty-four findings are things rev 1 had and rev 2 lost, and they cluster exactly
where no council finding was pointing: the `CaptureRecorder` carve-out, A3's red migration test, the
request contract and server-side tier selection, the compression `segmentby`, the coarse-tier header rule,
`tick_size` in the reply envelope, the `ts` definition, and the weekend acceptance test. None of those was
a criticism, so none of them had a route into rev 2.

The remedy is proportionate. Six of the seven blockers are a paragraph each; BL3 needs an operator ruling
that is larger than the one A0 currently asks for. A third revision restricted to Part A, checked against
rev 1 clause by clause rather than against the review documents, should close it.
