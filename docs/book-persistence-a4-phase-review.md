# A4 steps 1-3 phase review

```
STATUS: complete
LAST UPDATED: everything below is on disk. Three mutation rounds (20 mutations, 10 survivors), the
  standalone double-shape experiment, the compose-config disclosure probe, all 14 findings, all 11
  refutations, the clean list, the request-axis scope note and the verdict.
CHECKED: tasks/book-persistence-plan.md A4 (:4343-4735) and A-D2/A-D18/A-D20/A-D26/A-D28/A-D30/
  A-D32; commits eb7c2f8, 004129b, 0b31701, c4a5bea and their messages; src/booksmart/main.py
  :1726-1920 (six helpers), :2083-2095 (unpack), :3284-3292 (monitoring), :5994-6007 (startup),
  :6408-6465 (shutdown), and every batch_writer / recorder_enabled / capture_recorder /
  coverage_tracker site in main.py; src/booksmart/heatmap/column.py and sampler.py (whole files);
  tests/heatmap/test_store_wiring.py (whole file, all 16 tests); tests/heatmap/test_column.py and
  the golden fixture; alembic/versions/0035_heatmap_columns.py; src/booksmart/core/models.py
  HeatmapColumnModel; src/booksmart/recorder/batch_writer.py (_TABLES, _TS_COLUMNS, _write_insert,
  run, stop, _notify_commit); src/booksmart/recorder/coverage.py; src/booksmart/monitoring/
  service.py :535-574, :686-745; src/booksmart/core/active_instrument.py; docker-compose.yml
  :1-140; src/booksmart/config.py :549-562; tests/websocket/test_heatmap_history_action.py (A5,
  for the instrument-value question only).
CONFIRMED: findings 1 to 14 below, each with the measurement that produced it.
OUTSTANDING: nothing for this review. Two things belong to the caller, not to me: the operator
  decision on finding 7 (whether .env.prod needs rotating), and a separate trace-to-request
  dispatch, which this review deliberately did not run.
```

Subject: Part A phase A4, steps 1 to 3, of `tasks/book-persistence-plan.md`, as landed in
`eb7c2f8` (red test alone), `004129b` (code plus twelve tests), `0b31701` (four more tests),
`c4a5bea` (compose). HEAD when the review was dispatched: `8e70776`.

**All line citations are against `8e70776`.** Verified with `git diff --stat 8e70776 HEAD`: HEAD
has since moved to `c160c0c` but no file in A4's scope changed, so these citations also resolve
against the working copy.

---

## Verdict

**FIX-FIRST. The phase does not PASS.** A pass is defined as no blocker and no major; there are
**no blockers and seven majors**.

Nothing that shipped is behaviourally wrong in the configuration that ships, and I looked hard for
a defect that would bite at runtime. The store is off on all three services, the recorder-only path
is a faithful transcription, and the A-D18 and A-D28 site enumerations are complete and correct. Six
of the seven majors are the same defect wearing different clothes: **the mutation set was drawn from
the plan's list, and the plan's list was written against a different implementation than the one
that shipped.** The helper extraction moved most of A4's wiring out of `main()`, the tests followed
it into the helpers, and the call sites the helpers were extracted FROM were left with nothing on
them. `0b31701` reports "sixteen mutations over both rounds and no survivor". A twenty-mutation set
chosen against the code as written, rather than against the plan's, returns **ten survivors**,
including one that turns the whole recorder data path on in heatmap-only mode with a green suite.

The seventh major is not a code defect: step 3's own verification command renders `.env.prod` into
whatever transcript runs it, and the commit message says it was run.

**Scope note on escalation.** This review covers steps 1 to 3 and does not clear step 4. Step 4 is
`scripts/deploy.ps1`, and step 5 is the live turn-on gated on C2; both are irreversible operations
on the live path. Recommend `opus-reviewer` at `max` before step 5 regardless of what happens to
the findings below.

## Cull

**25 raw findings, 14 verified, 11 refuted.** The refuted list is at the bottom with the reason each
one died. Two of the refutations killed findings I had already half written, and one of them killed
a prediction I made out loud before measuring it.

---

## Findings

### 1. [major] `main.py:1859`: the deviation the phase argues hardest for is not pinned by anything

This is the axis the dispatch called out, and it is worse than "unpinned": the test written to pin
it was deliberately shaped in the one way that makes it unable to.

`_stop_sampler` uses `asyncio.wait({sampler_task}, timeout=5.0)` where the plan's snippet
(`tasks/book-persistence-plan.md:4467-4476`) writes `asyncio.wait_for(sampler_task, timeout=5.0)`.
The commit message defends the change with G8-1: `wait_for` on timeout cancels the inner task and
then awaits it, so it is not a bound against a task that swallows cancellation.

**The reasoning is correct.** Measured directly, on Python 3.12.10, the same interpreter the plan
used:

| stop shape | double that swallows EVERY cancel | double that catches once and parks |
| --- | --- | --- |
| `asyncio.wait` (as shipped) | returns 5.01 s | returns 5.02 s |
| `asyncio.wait_for` (the plan's) | **wedged, no return in 20 s** | returns 5.00 s |

**But the test does not see it.** `test_shutdown_completes_promptly_when_the_sampler_ignores_cancellation`
(`tests/heatmap/test_store_wiring.py:440-479`) uses the catch-once-and-park double, and that is the
right-hand column: both shapes return at 5 s. Measured against the suite, a faithful `wait_for`
mutant that keeps the dead-sampler handling **survives all 54 heatmap tests in 6.60 s**. The
`wait_for` mutant tested in `0b31701` was a naive one that also dropped the exception handling, so
it died on the exception shape rather than on the bound; the bound itself has never been mutated.

**Why the double is the wrong shape, and this is the part worth carrying:** the plan forbids the
swallow-everything double at `:4628-4633`, on the ground that "the honest code then hangs as well,
because `wait_for` cancels the task and then waits for it to actually finish". That sentence was
true when the honest code WAS `wait_for`. The implementation changed the honest arm to
`asyncio.wait`, which never issues a second cancel, and **nobody re-derived the double.** The
top-left cell of the table above is the measurement that shows it: the honest code returns in
5.01 s against the very double the plan says would hang it.

There is a second reason the park double cannot work here, and it explains the 5 s result. The
double absorbs exactly one cancellation, and `_stop_sampler` spends it on its own explicit
`sampler_task.cancel()` at `:1858`. So by the time `wait_for`'s timeout fires its second cancel,
the double is parked on a plain `await` with no handler left and dies immediately. The double is
not wedged against this code at all.

**Fix, and it is proven rather than proposed.** Give the double a swallow-every-cancel loop with a
wall-clock self-release, so a `wait_for` regression goes red on elapsed time instead of wedging a
suite that has no `pytest-timeout`. Measured with a 12-second self-release against the test's
existing `< 10.0` assertion:

```
wait      returned after  5.02s, assertion PASSES
wait_for  returned after 12.06s, assertion FAILS
```

The plan's `:4628-4633` note should be corrected in the same change, because as written it will
send the next implementer back to the double that pins nothing.

### 2. [major] `main.py:2091-2092`: the unpack re-opens gate 2 BL1, and no test sees it

`batch_writer = _recorder_stack.batch_writer` is the single line keeping the ~25 downstream
`batch_writer is None` gates off in heatmap-only mode. **Measured: changing it to
`_recorder_stack.writer` leaves 366 of 366 tests passing.** The same mutation on `heatmap_writer`
at `:2092` also survives 366/366, and that one starts the column sampler in recorder-only mode, so
a service with `HEATMAP_STORE_ENABLED=false` would begin writing `heatmap_columns` rows. Step 3
exists to keep exactly that off until step 5.

`test_batch_writer_is_none_when_recorder_disabled` (`:120`) pins the NamedTuple field, which lives
inside the helper. It cannot see the unpack.

**This is the phase's own recorded lesson applied to the binding the whole test file exists to
protect.** `004129b` records: "a helper extracted for testability pins the helper, and the call
site it was extracted FROM stays unpinned unless something else pins it". `_build_recorder_stack`
is a good extraction and I am not arguing against it, but it converted one untested region into a
tested helper plus a five-name unpack that nothing checks, and the unpack is where BL1 lives now.

Fix: extend the `inspect.getsource` technique already used by
`test_main_hands_monitoring_the_writer_object` to the unpack block, or drop the local rebinding and
read `stack.batch_writer` at the use sites so there is no unpack to get wrong.

### 3. [major] `main.py:5998-6007`: the sampler's start site is unpinned three ways over

Three separate mutations at this site **all survive 366/366**:

- **Drop the assignment**, so `_start_column_sampler(...)` is called and its handle discarded.
  A-D32 names this shape explicitly and forbids it: "bound to `sampler_task` and not to a bare
  `asyncio.create_task(...)` whose handle is discarded". Applied, `sampler_task` stays `None`, the
  done-callback attaches to nothing, `_stop_sampler` is a no-op, and the producer runs straight
  through the final flush. That is blocker B6 restored, and B6 is the reason A-D32 exists.
- **Replace the whole call with `sampler_task = None`**, so the sampler never starts. A4's entire
  purpose silently does nothing, suite green.
- **Inside the helper, `asyncio.create_task(sampler.run(emit))` becomes
  `asyncio.create_task(asyncio.sleep(0))`**, so the task exists and produces nothing.

The source assertion at `:497`, `'log_background_task_exception("heatmap_sampler")' in src`,
survives all three, because the string stays in the file in every case.

Root cause is structural: **no test calls `_start_column_sampler` with a non-`None` `heatmap_writer`.**
`test_sampler_not_started_when_store_disabled` (`:169`) exercises only the `None` arm, so the
helper's entire body has no guard on it, and `main()`'s use of it has only a substring.

### 4. [major] `main.py:1910` and `:1917`: both of the sampler helper's live arguments are unguarded

Consequences of finding 3, but they deserve their own line because each is a silent data-corruption
mutation rather than a wiring one.

- `ColumnSampler(order_book, product_spec.tick_size)` mutated to a hardcoded `0.25` **survives
  366/366**. On GC that stores every frame with a tick geometry off by 2.5x: `_to_ticks` and
  `_resolve_mid` both divide by it, so `mid_tick`, `base_tick` and every level address in every
  stored frame is wrong, and the archive carries no record that would say so.
- `_heatmap_emit(heatmap_writer, provider.get_symbol())` mutated to `product_spec.root_symbol`
  **survives 366/366**. That writes `GC` where A5's reader asks for `GCZ6`, so the whole archive
  becomes unreadable through the phase that reads it. It is also precisely the failure the
  per-frame resolution was introduced to prevent, and the commit message defends that choice as a
  considered call; nothing tests either half of it.

### 5. [major] `main.py:1883-1889`: three of the seven row columns have vacuous assertions

`test_emit_row_carries_the_frame_and_its_header_counters` (`:501-526`) asserts all seven columns,
and three of the assertions are satisfied by the fixture no matter what the code does. Measured,
each of these survives 366/366:

- **`dropped`.** The fixture's levels are `[(0, 20_000, 7), (1, 20_001, 3)]` at `mid_tick=20_000`,
  so both are in band and `decoded.dropped` is 0. Hardcoding `"dropped": 0` passes. `dropped` is
  not decoration: A4 step 5's success criterion 6 reads it out of the database and calls "a reading
  in the hundreds" a STOP.
- **`level_count`.** `decoded.level_count` is 2; hardcoding `"level_count": 2` passes.
- **`ts`.** The frame's `epoch_ms` and the emitted `ts_ms` are the same literal,
  `1_700_000_000_000`, so computing `ts` from `header.epoch_ms` instead of the emitted `ts_ms`
  passes. In production the two differ: `sampler._pack_tier` writes `epoch_ms=0` into every tier
  above 0 (`heatmap/sampler.py:328`), so that mutant would stamp every tier-1 to tier-4 row at the
  Unix epoch. `ts` is part of the primary key and of A-D26.

This is `pin-the-defect`'s positive-control failure three times in one test: the arm that is meant
to fail cannot, so green means the test and a bug would agree. Fix: build the fixture from a real
`_pack_tier` output at tier 2, which gives `epoch_ms=0` for free, and include at least one level
outside the band so `dropped` is non-zero.

### 6. [major] plan drift: rev 10's ruling on the sampler's done-callback test was inverted

The plan specifies `test_startup_attaches_sampler_task_callback` at `:4640-4653` and rev 10 rules
on its shape: drop the structural half, because it points at the private `Task._callbacks`, and
**"the functional arm carries the whole pin on its own"**, driving the sampler to raise and
asserting the ERROR record appears, read off the callback's own message rather than hardcoded.

What shipped is `test_main_installs_both_done_callbacks_and_stops_the_sampler_first` (`:482-498`),
whose sampler half is a single source-text assertion. That is the structural half kept and the
functional half dropped, which is the exact inverse of the ruling, and it is why finding 3's first
mutant survives.

To be fair to the implementation: the plan's own named mutation for this test, "delete the
`add_done_callback` attach", **is** killed by the string assertion, because deleting the attach
deletes the string. The drift is not that the shipped test is worthless; it is that a functional
test would also have caught the discard-the-handle mutation and a string test cannot, and the plan
chose the functional one on the record.

The asymmetry that caused it is also the cheapest fix. `_start_writer_task(writer, done_callback)`
attaches its own callback, which is why `test_start_writer_task_attaches_the_callback_it_is_given`
can pin it functionally. `_start_column_sampler` returns a bare task and leaves the attach to
`main()`, so there is nothing to pin. Give `_start_column_sampler` the same `done_callback`
parameter and both this finding and most of finding 3 close together.

### 7. [major] `docker-compose.yml:4`, `:71`, `:114`: step 3's verification command renders `.env.prod`

`c4a5bea`'s message says "Verified two ways. `docker compose config` renders the variable present
and false on booksmart, booksmart-es and booksmart-nq." The plan prescribes that command at
`:4670`.

All three product services declare `env_file: .env.prod`. **Measured with a controlled probe**, a
throwaway compose file with `env_file: fake.env` in a scratch directory:

```
services:
  probe:
    environment:
      FAKE_SECRET_TOKEN: hunter2-not-a-real-secret
      HEATMAP_STORE_ENABLED: "false"
```

`docker compose config` inlines every `env_file` value into the rendered `environment:` map. Run
against this repository's compose file, it prints the whole of `.env.prod`, every token, key and
password, into whatever transcript issued it. That is the disclosure the project rule exists to
prevent, reached through a door the rule does not name; the rule is written in terms of `Read`,
`cat` and copies, and this is none of those.

I did not verify what actually landed in that session's transcript and cannot. What is established
is that the command was reported as run, that the compose file references the file, and that the
command inlines it.

Two actions, and the first is the operator's: decide whether the credentials in `.env.prod` need
rotating. The second is one line in the plan: the verification becomes
`docker compose config | Select-String HEATMAP_STORE_ENABLED` (or `| grep`), so only the three
matching lines reach the transcript. `c4a5bea`'s second verification, `Settings()` under
`HEATMAP_STORE_ENABLED=true`, is the stronger of the two anyway and needs no compose render at all.

### 8. [minor] `main.py:1873-1874` and `heatmap/column.py:50-53`: the stated rate is wrong by about 11x

Both docstrings, and `004129b`'s commit message, justify extracting `DecodedHeader` and
`decode_header` by "fifteen frames a second per product". The plan measures the real figure
repeatedly and it is **1.332 rows per second per product** (`:3513`, `:2462`, A-D2), which is what
A4 step 5's success criterion 3 cross-checks against. At 1 Hz over five tiers,
`1 + 1/4 + 1/16 + 1/64 + 1/256 = 1.332`.

Nothing breaks. But in a plan whose method is "no claim without a command", the sole recorded
justification for two new public names in the codec is an overstated number, and at the real rate
walking up to 1024 payload entries costs microseconds per second. The extraction is a readability
change and is fine as one; say that instead.

### 9. [minor] `main.py:1896`: `_start_column_sampler` takes a `settings` argument it never reads

The body reads `heatmap_writer`, `order_book` and `product_spec` and nothing else. Ruff does not
flag it (ARG is not enabled) and the test at `:173-178` carries the same dead argument. The gate
the plan states for this site is `heatmap_store_enabled and postgres_ready and feed_mode == NATS`,
and the implementation correctly gets all three transitively through `heatmap_writer is None`,
which is what left `settings` stranded. Drop the parameter.

### 10. [minor] `main.py:1917`: the emit closure is rebuilt and re-imported on every frame

`_heatmap_emit(heatmap_writer, provider.get_symbol())(frame, ts_ms, tier)` constructs a fresh
closure per frame and re-executes `from .heatmap.column import ROW_COUNT, decode_header` inside it,
then throws the closure away. At 1.332 frames a second this costs nothing measurable, so it is a
clarity finding rather than a performance one: it reads as though the closure is being reused when
it is the opposite. Hoisting `_heatmap_emit(heatmap_writer, ...)` is not the fix, because the
symbol must stay per-frame; splitting the row construction out of the closure factory is.

### 11. [minor] `docker-compose.yml:59-67`: the change made this comment stale and left it

The D204 comment justifying `stop_grace_period: 30s` says the teardown is "~30 task cancels and ~10
awaits, one of which declares `wait_for(batch_writer_task, timeout=5.0)`, so the app's own budget
for a SINGLE step is 5x the whole grace". After this phase there is no `batch_writer_task`, it is
`writer_task`, and there are **two** five-second bounded awaits in series on that path rather than
one, so the worst case inside the grace is 10 s. Step 3 edits this file eight lines below the
comment. The 30 s grace still covers it, so this is drift on a production tuning parameter's
recorded reasoning, not a behaviour risk.

### 12. [minor] `main.py:1757-1764`: the store can be ENABLED and still inert, silently

The `heatmap.store_disabled` WARNING is emitted before the `postgres_ready and feed_mode == NATS`
gate, so it always fires when the flag is false. That is faithful to A-D20/m9 and correct.

The gap is the other arm. When `heatmap_store_enabled` is true but `postgres_ready` is false or
`feed_mode` is not NATS, `_build_recorder_stack` returns all-`None`, no sampler starts, and nothing
is logged at all. m9's stated purpose is to stop an empty table having to be explained after the
fact, and this is the case that produces an empty table with the flag ON, which is exactly what
step 5's operator will be looking at. One `logger.warning` in the early-return branch when the flag
is set closes it. The gap follows the plan's text, so this is the plan's as much as the code's.

### 13. [minor] `tests/heatmap/test_store_wiring.py:496`: an assertion that breaks on reformatting

```python
assert '_start_writer_task(\n        writer, log_background_task_exception("batch_writer")' in src
```

This pins an exact line break and an exact eight-space indent. Any reformat of that call, including
one a future line-length change forces, turns the test red with no behaviour changed. The two
neighbouring source assertions (`:497`, `:498`) are written against single tokens and an ordering,
which is the right shape; this one should be too. Related and much smaller: `:282` locates
`batch_writer=` by first occurrence after `monitoring = MonitoringService(`, so a comment
containing that text inside the call would be read instead of the argument.

### 14. [minor] no `pytest-timeout`, so one guard fails only by hanging

Removing `sampler_task.cancel()` at `:1858` does fail
`test_sampler_shutdown_is_bounded_and_survives_a_dead_sampler` on `assert good.cancelled()`, but it
also hangs `test_no_row_is_enqueued_after_the_final_flush` forever on its trailing
`await release_task`, because `parked` is never set. In my run it had to be killed by PID. The plan
records that `pyproject.toml` carries no `pytest-timeout` and treats that as a constraint to design
around; it is also a one-line dependency that would convert three separate wedge modes in this file
into ordinary failures, and finding 1's recommended double would be safer with it.

---

## Mutation record

Sandbox: a copy of `src`, `tests`, `config`, `skills`, `alembic`, `scripts` and `pyproject.toml` at
HEAD under the scratchpad. **The repository working tree was never modified.** Rounds 1 and 2 ran
`tests/heatmap` plus every other test file in the tree that references `booksmart.main` at all
(21 files; no other test can observe `main()`'s wiring, since `main()` cannot be called), baseline
**366 passed**. Round 3 ran `tests/heatmap`, baseline **54 passed**.

| mutation | site | result |
| --- | --- | --- |
| unpack `batch_writer` from `.writer` | `main.py:2091` | **SURVIVED** |
| unpack `heatmap_writer` from `.writer` | `main.py:2092` | **SURVIVED** |
| discard the sampler handle | `main.py:5998` | **SURVIVED** |
| sampler never started (`sampler_task = None`) | `main.py:5998` | **SURVIVED** |
| `sampler.run(emit)` becomes `sleep(0)` | `main.py:1919` | **SURVIVED** |
| `ColumnSampler(order_book, 0.25)` | `main.py:1910` | **SURVIVED** |
| instrument from `root_symbol` not the provider | `main.py:1917` | **SURVIVED** |
| `"dropped": 0` hardcoded | `main.py:1888` | **SURVIVED** |
| `"level_count": 2` hardcoded | `main.py:1887` | **SURVIVED** |
| `ts` from `header.epoch_ms` | `main.py:1883` | **SURVIVED** |
| faithful `wait_for`, dead-sampler handling kept | `main.py:1859` | **SURVIVED** (6.60 s) |
| `_stop_sampler` moved after `ws_server.stop()` | `main.py:6441` | **SURVIVED**, harmless: still before the writer stop |
| naive `wait_for` (also drops the exception arm) | `main.py:1859` | KILLED, but on the exception shape, not the bound |
| bound widened to 60.0 s | `main.py:1859` | KILLED |
| drop the store-disabled WARNING | `main.py:1758` | KILLED |
| drop `sampler_task.cancel()` | `main.py:1858` | KILLED, but it WEDGES the suite |
| `writer.run()` never started | `main.py:1821` | KILLED (3 tests) |
| monitoring gets `batch_writer` | `main.py:3291` | KILLED |
| `_stop_writer` skips `writer.stop()` | `main.py:1831` | KILLED (2 tests) |
| `_start_column_sampler` ignores a `None` writer | `main.py:1904` | KILLED |

**Ten survivors of twenty.** Eight of the ten are on code that `004129b` and `0b31701` introduced
and that the plan's mutation list, written before the helpers existed, does not name.

---

## What came back clean

Recorded so a resume does not re-read these, and because a clean area is a result.

- **A-D18 holds at every site.** Every surviving `batch_writer` read in `main.py` is a data-path
  read: the twenty event handlers at `:1503-1622`, the backfill dependency gate at `:3892-3912`,
  `uoa_adv_state` at `:4216-4253`, bar startup at `:4459-4491`, `writer_add` at `:4899`,
  `register_indicator_output_handlers` at `:4914`, and `:5123-5143`. The plan names `:4914` as
  deliberately NOT a lifecycle site and it is still flag-bound, correctly.
- **A-D28 holds at every site.** `recorder_enabled` appears nowhere in `main()` outside
  `_build_recorder_stack`. All five lifecycle sites key on the object or on the sampler handle.
  `batch_writer_task` no longer exists anywhere in the tree; the rename was applied whole.
- **No `on_loss` in heatmap-only mode**, as A-D28 requires. `CoverageTracker.__init__`
  (`recorder/coverage.py:63-64`) is the only thing that fills the slot and is constructed only
  under `recorder_enabled` (`main.py:1781-1783`).
- **The shared writer does not corrupt the coverage ledger** in recorder-plus-heatmap mode.
  `heatmap_columns` is absent from `batch_writer._TS_COLUMNS` (`:109-115`), so `_notify_commit`
  returns before `on_commit`; and absent from `coverage._TABLE_KEY_TO_DATA_TYPE` (`:25-31`), so
  `on_loss` takes the `data_type is None` branch with no interval to force-close.
- **The row matches the schema.** The seven keys `_heatmap_emit` writes are exactly
  `HeatmapColumnModel`'s columns (`core/models.py:411-417`), `heatmap_columns` is registered in
  `batch_writer._TABLES:82`, and `_write_insert` ends at `on_conflict_do_nothing()` (`:456`), so a
  restart inside the same second drops the duplicate instead of failing the batch.
- **The `decode_header` refactor is behaviour-preserving.** `decode_column` reads every field off
  the header object and the payload loop is untouched. The golden-bytes fixture
  (`tests/heatmap/test_column.py:40`, `tests/fixtures/heatmap/bkh2_golden.bin`) and `test_roundtrip`
  still pin the wire format, and both pass. On the dispatch's question of whether the sampler should
  have returned `level_count` and `dropped` alongside the frame instead: at 1.332 frames a second
  the decode is free, and threading two more values through `emit` would widen the `ColumnSampler`
  contract that A-D27 fixes. Decoding is the right call; only its stated justification is wrong
  (finding 8).
- **The instrument value agrees with the read path.** `provider.get_symbol()` returns the bare
  contract symbol `GCZ6`, and A5's red test at `c160c0c` asks with `instrument="GCZ6"` throughout.
- **The provider is safe to call from that context.** `set_active_instrument_provider` runs at
  `main.py:2171`, about 3,800 lines before the call site, so the singleton is the profile-bound
  one; `get_symbol` is pure sync with no I/O.
- **The disabled default is a true no-op.** With the flag false, `sampler_task` is `None` and
  `_stop_sampler(None)` returns at `:1857` without awaiting, so the deployed shutdown path is
  unchanged. The recorder-only path is a line-for-line transcription of the old block.
- **Shutdown ordering is correct** and `test_no_row_is_enqueued_after_the_final_flush` covers what
  it claims: it asserts on rows in order, never on `sampler_task.cancelled()`, which is what the
  plan requires at `:4545-4547`.
- **All sixteen plan-specified step-1 tests exist** under the names the plan gives, plus
  `test_nothing_is_constructed_when_both_flags_are_off`, which the plan does not ask for and which
  is a reasonable addition.
- **Step 3 is correct as code.** Three identical `HEATMAP_STORE_ENABLED: "false"` additions at
  `:43-46`, `:90-93`, `:136`, in the per-service `environment:` blocks and not in `.env.prod`, each
  with a comment saying why. Per-service `environment:` overrides `env_file:` in Compose, so the
  `false` is authoritative without anyone needing to read `.env.prod`.

---

## Refuted

Eleven findings I formed and then killed. None is deleted, per the standing rule, and two of them
were wrong in the direction that would have made this review look better.

1. **"The `asyncio.wait` deviation is unguarded because the naive `wait_for` mutant is the only one
   tested."** Half refuted, half promoted. I predicted out loud that the naive mutant would SURVIVE,
   reasoning that the elapsed-time test returns at about 5 s either way. It was KILLED, by the
   dead-sampler arm re-raising a stored `RuntimeError` past an `except (TimeoutError,
   CancelledError)`. My prediction was wrong and the measurement corrected it. The finding survives
   only in the sharper form at finding 1, which took a faithful mutant and a standalone experiment
   to establish.
2. **"The shared writer corrupts the coverage ledger with `heatmap_columns` losses."** Refuted:
   the table is in neither registry, so neither callback path reaches it.
3. **"The write-side instrument disagrees with the read path."** Refuted: A5's reader uses `GCZ6`.
4. **"A duplicate `(ts, instrument, tier)` fails the whole batch."** Refuted:
   `on_conflict_do_nothing()`.
5. **"The suite is red."** Refuted as an A4 defect. The single collection error at HEAD is
   `tests/websocket/test_heatmap_history_action.py` importing a module A5 has not written yet; that
   file is A5 step 1's deliberately red test committed alone at `c160c0c`, which is red-before-green
   working as intended. With it ignored the suite is 5752 passed / 27 skipped, matching baseline
   exactly.
6. **"Passing `writer` to `MonitoringService` opens a data path in heatmap-only mode."** Refuted:
   `_collect_recorder_metric` only reads counters off `_batch_writer`.
7. **"The per-frame `get_symbol()` is costly or unsafe from that context."** Refuted: singleton
   bound 3,800 lines earlier, pure sync, about 1.33 calls a second.
8. **"A row can be enqueued after the final flush in the normal path."** Refuted: `_stop_sampler`
   precedes `_stop_writer`, `run()` has `finally: await self.flush_once()`, and in heatmap-only
   mode the sampler is the only producer. The residual is the 5 s timeout branch, which is A-D32's
   accepted and recorded tradeoff.
9. **"`decode_header` changed behaviour or dropped the golden pin."** Refuted by the fixture.
10. **"A lifecycle site was missed in the A-D18 or A-D28 enumeration."** Refuted: I read every
    site and every one is correct. This is the axis the dispatch ranked hardest, and the
    implementation is clean on it.
11. **"The 5-second bound value is unpinned."** Refuted: widening it to 60.0 s is KILLED by the
    elapsed-time test, which is the one thing that test does pin well.

---

## Open questions

Neither confirmed nor refuted, and both are outside A4 steps 1 to 3 rather than defects in them.

1. **Tier frames carry `epoch_ms = 0` in their header.** `heatmap/sampler.py:328` packs every tier
   above 0 with a zero epoch, while the row's `ts` column is the bucket close, which is correct per
   A-D26. So a stored tier-2 frame's own header disagrees with the row that holds it. That is A2's
   decision and A4 only stores what it is handed, so it is not a finding here. It matters to A6: if
   anything downstream renders from the decoded frame's `epoch_ms` rather than from the row's `ts`,
   every tier above 0 lands at the Unix epoch. Worth one line of confirmation before A6 draws
   anything. I noticed it while establishing finding 5 and did not chase it.
2. **Whether `.env.prod` actually reached the implementing session's transcript** at finding 7. The
   mechanism is proven and the command is claimed as run; the transcript itself I cannot read.

---

## Note on the request axis, which this review did not run

The dispatch listed "anything the phase quietly did not do, run `trace-to-request` separately" as
its seventh axis. My own definition reserves that axis for a separate dispatch, precisely so that
the defect axis and the request axis cannot mask each other, so I did not run it here and this
report should not be read as having covered it.

What is covered, and is squarely the defect axis's business, is **conformance to the plan**: every
plan-specified test exists (all sixteen, listed under "what came back clean"), all five A-D28 and
A-D32 lifecycle sites are present and correct, step 3's three additions are present, and the one
place the implementation re-decided something the plan had ruled on is finding 6. Step 2's stated
verification, the full suite plus ruff, was run by the implementer and re-run by me with matching
numbers.

What is NOT covered, and needs the separate dispatch: whether anything in A4 steps 1 to 3 was
scoped out, added unasked, or implements a different reading of the request.

---

## What I verified, and what I could not

Run and reported:

- `PYTHONPATH=src python -m pytest tests -q --ignore=tests/websocket/test_heatmap_history_action.py`
  gives **5752 passed, 27 skipped** in 421 s. Baseline exactly.
- `PYTHONPATH=src python -m pytest tests/heatmap -q` gives **54 passed**.
- `python -m ruff check src scripts tests` gives **All checks passed!**
- Twenty mutations across three rounds in a sandbox copy, table above. Ten survivors.
- A standalone two-by-two experiment on Python 3.12.10 pitting both stop shapes against both
  sampler doubles, plus a third run proving the recommended double reds without wedging.
- A controlled `docker compose config` probe on a throwaway compose file with a fake secret,
  establishing that `env_file` values are inlined into the rendered output.
- `git diff --stat 8e70776 HEAD` and `git show` on the four commits and their messages.

Not checked, and why:

- **`docker compose config` against this repository's own compose file.** That is finding 7: the
  command would print `.env.prod` into this transcript. I established the three additions by
  reading `docker-compose.yml` and the override semantics from Compose's documented behaviour
  instead. No `.env.prod` or `.env.staging` was opened by any means during this review.
- **Anything requiring the running stack**, the database, or a deploy. Steps 4 to 7 are out of
  scope and untouched.
- **What actually landed in the implementing session's transcript** at finding 7. I can establish
  the mechanism and the claim that the command was run; I cannot read that transcript.
