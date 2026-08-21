# Final gate: Phase 0 close of the heatmap POC plan

```
STATUS: complete
LAST UPDATED: both legs in, raw leg B appended, consolidation and adjudication
              written. VERDICT: FIX-FIRST, Phase 0 does NOT close.
LEGS: <opus: leg A, blind review written in full below>
      <codex: leg B, ran once, session 01a01ffe-63af-7f42-9e4e-dfec6d45721e,
              gpt-5.6-sol at xhigh, 276,719 tokens, exit 0. Raw output captured
              to docs/heatmap-poc-phase-0-gate-codex-leg.md at commit ac15ff0
              BEFORE any finding was verified, and inlined below>
CONFIRMED: 12 findings, 1 blocker + 5 majors + 6 minors. Blocker: Phase 0 cannot
           close after 0.13 (0.11a unbuilt AND the COPY scripts step unbuilt).
           Majors: sample_count is now an exact duplicate of order_count, proved
           by construction at dynamics.py:328 and by 61,956/61,956 rows; MBO was
           a CLOCK as well as data and F14 audited only the data half; the
           sample_count meaning change ships with no explicit discriminator, and
           nothing is deployed yet so the fix is still free; Dockerfile is
           missing the COPY scripts/ step Phase 0 promises; three live
           bind-mounted prompts are stale and must ship WITH the deploy.
OUTSTANDING: nothing for the gate. Five disagreements between the legs were
             adjudicated, three for leg A and two for Codex. Four open questions
             remain, all of them measurements no in-repo instrument can take.
             NOT checked by anyone: the MBP arrival rate, the C# xUnit suite,
             and any consumer outside this repository.
```

## Subject

Phase 0 of `docs/heatmap-poc-plan.md` (rev 4). The half under review is **F14: make the Python
book MBP-only**. Four commits:

| sha | step | claim |
|---|---|---|
| `7b05242` | 0.3 | the red test alone, no production change |
| `ed68d9e` | 0.4, 0.5 | remove four `"mbo"` sites from `src/booksmart/feeds/nats_feed.py` |
| `ecbc90d` | 0.6, 0.6a | two more red tests: the prompt line, and `sample_count` on an MBP-only book |
| `b9cba68` | 0.7 | green: repoint `sample_count`, drop the prompt line and the `get_summary` emitter, remove three keys from the frontend contract, the TS type and both mock producers |

Baseline for diffs: `cf56fc2`. A second session shares the working tree, so ownership is confirmed
from the diff, not the date.

## Leg A: Opus 5 (max), blind

### Verdict

**fix-first.** Two majors that the per-phase reviews structurally could not see, both found by
composition rather than by reading a diff. This is one leg of a two-model council; the second leg
was dispatched in parallel by the caller and is not visible to this leg by construction.

### Cull

**18 raw findings from this leg, 10 verified, 8 refuted.** The refutations are listed in full below
with the evidence that killed them, because three of them were the leg's own first-pass theories
about how F14 breaks Part A and all three were wrong.

Severity: 0 blockers, 4 majors, 6 minors.

### Findings

---

#### A1 [major] `src/booksmart/indicators/liquidity/dynamics.py:477`: the repoint makes `sample_count` an exact duplicate of `order_count`

**Problem.** `b9cba68` changed `sample_count=self._window_mbo_counts` sum to
`sample_count=acc.stacking_count + acc.pulling_count`. `_compare_levels` at `:318-342` is the only
writer of all three counters, and it increments `order_count` on exactly the same branch that
increments one of `stacking_count`/`pulling_count`:

```python
acc.net_impact += delta
acc.order_count += 1
acc.volume_at_window_end = vol_now
if delta > 0:
    acc.stacking_count += 1
else:
    acc.pulling_count += 1
```

So `order_count == stacking_count + pulling_count` identically, and the new `sample_count` is the
same integer as the `order_count` already on the same event, in the same DB row, and in the same
wire payload.

**Measured, not reasoned.** Against `public.liquidity_dynamics`, 61,956 rows spanning
2026-06-15 to 2026-08-20 across GCQ6, GCZ6, NQU6 and ESU6:

| check | rows |
|---|---|
| total | 61,956 |
| `order_count = stacking_count + pulling_count` | **61,956** |
| identity breaks | **0** |

`min(order_count) = 1`, `max = 12`, `avg = 2.23`. The ceiling is not an accident: it is
`comparison_window_seconds / sub_comparison_seconds = 60/10 = 6` sub-comparisons per window,
doubled because `self._accumulators` is keyed on price alone rather than on `(price, side)`, so a
price present on both maps accumulates twice.

**Why it's wrong.** `frontend/contract/ws_contract.json:13` declares the `LIQUIDITY_MARKER` payload
carrying `order_count`, `stacking_count`, `pulling_count` **and** `sample_count`. After `b9cba68`
the wire carries the same number twice under two names and the client can derive it a third way.
The field it replaced ranged to 73,407 (`max(sample_count)` on the old rows, mean 1,380); the field
it became is capped at 12. A zero is legible as "no data"; a duplicate will be read as an
independent measurement, so the repoint traded a legible absence for an illegible redundancy. The
column is persisted (`core/models.py:628`), served live (`websocket/serializers.py:259-270`) and
served historically (`websocket/history_api.py:376-381`), so the duplicate lands on three surfaces.

Neither the commit message, nor the plan's OPEN item at `docs/heatmap-poc-plan.md:169-172`, nor the
memory node records the identity. Nor can the new test see it: the red arm at
`tests/test_liquidity_indicator.py:346-388` asserts
`event.sample_count == event.stacking_count + event.pulling_count`, which is satisfied by the
identity and therefore cannot distinguish the shipped fix from writing `acc.order_count` directly.
The test is still load-bearing against the *old* behaviour (the commit's mutation "back to the MBO
sum fails 0.6a on `0 == 1 + 0`" is real), but it is blind to this.

**Suggested fix.** Pick one, but pick deliberately rather than leaving the duplicate:
(a) delete `sample_count` from the marker event, the serializer, the history normalizer and the
contract, and let `order_count` be the one name for the quantity, keeping the DB column for the old
rows; or (b) keep `sample_count` and give it a quantity that is not already present, the obvious
candidate being the number of sub-comparisons the window actually ran, which is the denominator
`order_count` is a numerator of and is the thing a reader would assume "sample count" means.
Option (a) is smaller and is what "replace, do not accumulate" points at.

---

#### A2 [major] `src/booksmart/main.py:6643-6646`: MBO arrival was a CLOCK, and the dependency audit only enumerated MBO as DATA

**Problem.** The plan's D1 dependency audit (`docs/heatmap-poc-plan.md:679-745`) enumerates every
consumer of MBO *payload* fields and dispositions each one. It never enumerates the MBO event's
*arrival* as a scheduling input. But the live feed loop is:

```python
elif isinstance(event, OrderBookEvent):
    order_book.process_mbo_event(event)
    heatmap.on_mbo_event(event.action)
    heatmap.on_book_update(order_book)          # <- clock
    level_reaction_monitor.on_book(order_book)  # <- clock
```

`heatmap.on_book_update` has exactly two callers, `main.py:6644` (this branch) and `:6655` (the MBP
branch). It throttles at `frame_interval_ms = 100` and then appends a `DepthFrame` and calls
`self._marker.on_frame(...)`, which appends to `dynamics._regime_frames` at `dynamics.py:146`. So
the frame rate is `min(10 Hz, book event arrival rate after burst collapsing)`, and F14 deletes one
of the two arrival streams from the live path.

**Measured, live, on production, pre-deploy.** `liquidity_regimes.sample_count` is
`len(_regime_frames)`, so the growth of that buffer between two regime rows is a direct
measurement of the frame rate. Over the last ten hours, restricted to intervals longer than 60 s
where the buffer had not yet saturated at its 12,000 cap:

| instrument | measured frames/s | nominal | MBO msg/s (plan bench `:711-717`) | MBP msg/s |
|---|---|---|---|---|
| NQU6 | 9.22 | 10 | 340.8 | 400.6 |
| ESU6 | 7.15 | 10 | 130.3 | **not measured** |
| GCZ6 | **5.14** | 10 | 31.5 | **not measured** |

The rank ordering of the measured frame rate matches the rank ordering of the MBO rate exactly. The
frame clock is arrival-limited rather than throttle-limited on GC and ES, so removing an arrival
stream reduces the frame rate on both, and by an amount nobody measured. GC is the flagship product
and it is already at half its nominal rate with MBO still flowing.

**Why it's wrong, concretely.** `dynamics.py:635-658` computes the regime event's window metadata
from the *configured* frame interval rather than from elapsed time:

```python
window_seconds = (self.config.trend_shift_lookback_frames
                  * self.config.frame_interval_ms / 1000.0)   # 12000 * 100 / 1000 = 1200.0
sample_count = len(self._regime_frames)
fill_pct = min(1.0, sample_count / float(self.config.trend_shift_lookback_frames))
```

`window_seconds`, the `signal_horizon` derived from it via `classify_horizon`, and
`window_fill_pct` are all persisted to `public.liquidity_regimes` and served to the frontend. At
GC's measured 5.14 fps, 12,000 frames span about 2,335 s, so the row claiming
`window_seconds = 1200.00` and `window_fill_pct = 1.0000` is already understating its own lookback
by roughly a factor of two. The same nominal-rate assumption is written into
`config.py:21` (`max_frames: int = 36000  # 60min * 60s * 10fps at 100ms interval`) and
`heatmap.py:402`.

The pre-existing half of this is not F14's to fix. What **is** F14's is that it removes 31.5
events/s from GC's frame clock and 130.3/s from ES's, with no measurement of what remains, and
then Phase 1 proposes to build a persisted heatmap on top of that clock. A silent halving of
temporal resolution on the flagship product is invisible in every test, because every test drives
`on_frame` directly.

**The number that settles it does not exist.** `public.system_metrics` carries
`bridge | mbo_count` and **no** `mbp_count`, which is why the plan's own bench table has an
`mbo:GCZ6` line and no `mbp:GCZ6` line. There is no in-repo instrument that can answer this.

**Suggested fix.** Before the Step 0.13 deploy, measure the MBP arrival rate for GCZ6 and ESU6 the
same way the bench measured MBO, and record it in the D1 table beside the MBO figures. If GC's MBP
rate does not hold 5 fps on its own, the frame clock needs its own source rather than riding on
book arrivals, which is the same conclusion D2 reached for a different reason at
`docs/heatmap-poc-plan.md:751-764` and rejected because `on_book_update` is "event-driven, not
clocked". That sentence is the audit gap, stated in the plan's own words. Independently and
regardless of the measurement, `dynamics.py:635` should compute `window_seconds` from the elapsed
wall clock of the buffer rather than from `frame_interval_ms`, because the current form is
measurably wrong today.

---

#### A3 [major] `docs/heatmap-poc-plan.md:170`: the OPEN item that records the semantic break names a table that was dropped

**Problem.** The plan demotes the `sample_count` meaning change from a blocker to "a record gap
rather than a blocker" and discharges it with this item:

> `sample_count` on `liquidity_markers` changes meaning at `b9cba68`: rows written before it count
> MBO events and rows after it count level changes, and no column distinguishes them.

`public.liquidity_markers` does not exist. It was dropped by the data sprint as AG-3, migration
0017, and three other documents in this repo already say so
(`docs/calibration-guide.md:118`, `docs/es-calibration-plan.md:184`,
`docs/nq-calibration-plan.md:185`). Verified against `information_schema.tables`: the only matching
tables are `public.liquidity_dynamics` and `public.heatmap_columns`.

The memory node `sample-count-changed-meaning-mid-column` carries the same wrong table name in its
title, its description and its first line.

**Why it's wrong.** The item's entire purpose is to warn a future analyst off a query that pools
across the boundary. An analyst who follows it queries `liquidity_markers`, gets a
`relation does not exist` error or an empty result, and concludes there is nothing to discriminate
against; meanwhile `public.liquidity_dynamics.sample_count`, which really does hold both meanings
in one column across 61,956 rows, carries no warning at all. A record that points at the wrong
object does not close the gap it was written to close, and it is worse than no record because it
reads as due diligence.

The unrelated use at `:1778` is correct and should not be changed: there `liquidity_markers` is the
history-row key in `ws_contract.json:47`, which does exist under that name.

**Also imprecise in the same item.** The memory node says the magnitudes "differ by roughly two
orders". Measured: mean 1,380.38 against 2.23 is 2.8 orders, and max 73,407 against 12 is 3.8
orders. And the break is not two regimes but three: all 37,776 GCQ6 rows already carry
`sample_count = 0`, and 48,719 of 61,956 rows overall are zero, so the column was already dark for
most of its history before either meaning applied.

**Suggested fix.** Change the table name to `public.liquidity_dynamics` in
`docs/heatmap-poc-plan.md:170` and in the memory node (title, description and body), state the
measured magnitudes, and note the pre-existing all-zero era so the discriminator is
`created_at` against two boundaries rather than one.

---

#### A4 [major] `skills/{gc,es,nq}/trader_expert.md:766` (gc) and `:770` (es, nq): three live bind-mounted prompts still teach a field the renderer no longer emits

**Problem.** All three product prompts carry:

```
- MBO action counts on stack/pull events describe raw order-book activity in the comparison window
  (zero / unreliable on the MBP fallback).
```

`b9cba68` removed the rendered MBO line from `prompt_builder.py` and deleted
`test_f15_markers_render_mbo_counts_line`. The instruction that tells the model how to read that
line stayed. So after the deploy, the trader-expert prompt for every product instructs the model to
interpret a field that will never appear in its input.

**Why it's wrong, and why the timing makes it worse.** `./skills:/app/skills` is a bind mount on all
three product services, so these files are inside the running containers now and are read once and
cached per process. The renderer change is not deployed (the running image was built
2026-08-20T12:25:12Z; all four F14 commits are later), so prompt and render still agree **today**.
They stop agreeing at the moment of the Step 0.13 deploy, and nothing in the plan's deploy step
mentions the skill files. This is precisely the failure the plan's own Step 0.7 was scoped to
prevent: it enumerated the renderer line and not the prose describing it. A per-phase review that
checks the removal happened cannot catch a stale description in a file the diff never touched.

**Explicitly not F14's to fix, mentioned per rule 3.** `skills/*/trader_expert.md:292` says
`defender_type` is "live only while the MBO event stream feeds the book, unreliable on the
MBP-snapshot fallback". That has been false since `ca993d8`, which is what D1 itself relies on, and
`heatmap.py:567-570` already documents the truth. It is pre-existing staleness, not this change's,
and I am naming it rather than folding it into the fix.

**Suggested fix.** Delete the `:766`/`:770` bullet from all three files in the same commit as the
renderer change, or at the latest before the deploy. Note that editing them is itself a deploy for
every process that starts afterwards, so the ordering check on the live mounts applies.

---

#### A5 [minor] `docs/heatmap-poc-plan.md:66-127`: the STATUS block overclaims what F14 achieved

**Problem.** The block states "The Python book is MBP-only end to end and nothing downstream of it
still counts MBO." The first clause is true. The second is false in three retained places, all of
them deliberate and all of them recorded elsewhere in the same plan:

- `level_reaction.py:852-868` still reads `mbo_delete_count`/`mbo_add_count` off the marker event.
- `dynamics.py:297-306` still increments `_mbo_add_count`/`_mbo_delete_count`/`_mbo_modify_count`,
  and `:464-477` still sets `mbo_add_count`/`mbo_delete_count`/`mbo_modify_count` on the event.
- `dynamics.py:486-502` still logs all three in `liquidity.window_flush`.

**Why it's wrong.** The STATUS block is the resume surface for a cold reader, and it is the one
part of the plan a reader trusts without checking. `b9cba68`'s own commit message states the
retention correctly ("The accumulators, the window_flush log fields, the event fields and the
alembic 0013 columns all stay"), so the plan is less accurate than the commit it summarises.

**Suggested fix.** Change the second clause to what is actually true: nothing downstream of the
book still *receives* MBO on the live path, and the counters that survive are fed only by the
synthetic and replay feeds.

---

#### A6 [minor] `src/booksmart/indicators/liquidity/dynamics.py:106, 358, 687`: `_window_mbo_counts` is orphaned by its own change

**Problem.** `b9cba68` removed `mbo_event_counts_last_interval` from `get_summary()` and repointed
`sample_count` off the tuple. `_window_mbo_counts` now has exactly three occurrences in the whole
tree: initialised at `:106`, written at `:358`, reset at `:687`. Nothing reads it.

**Why it's wrong.** "Replace, do not accumulate" says the superseded path is deleted in the same
change, and this one is unambiguously the change's own orphan rather than pre-existing dead code.
The write at `:358` also sits directly above the counter reset, so a reader will reasonably assume
the snapshot is load-bearing for the flush and preserve it.

**Suggested fix.** Delete the field and the three lines. The three `self._mbo_*_count` counters
themselves stay, because `:464-477` still puts them on the event and `level_reaction` still reads
two of them.

---

#### A7 [minor] `docs/heatmap-poc-plan.md:1656`: the Step 0.0 citation correction points at the wrong function

**Problem.** The corrections table produced by Step 0.0, whose stated job was citation
re-verification, reads: `sample_count` "persisted by `models.py:302`" corrected to
`core/models.py:323`, `sample_count=event.sample_count`.

`core/models.py:323` is inside `absorption_event_to_row`. The marker's `sample_count` is persisted
at `core/models.py:628`, inside `liquidity_marker_event_to_row_dict`. The original `:302` was a
section header comment, so both the citation and its correction are wrong.

**Why it's wrong.** The string `sample_count=event.sample_count` genuinely appears at `:323`, so
the correction verified that the line *exists* rather than that it is the *right* line. That is the
exact trap this project has produced before, and it happened inside the step designed to catch it.
Every downstream sentence that leans on the citation ("it is persisted by `models.py`" in
`b9cba68`'s message) inherits it.

**Suggested fix.** Correct to `core/models.py:628` and note that `:323` is the absorption mapper's
own unrelated `sample_count`, so the next reader does not re-derive the same wrong answer.

---

#### A8 [minor] `tests/test_prompt_builder_render_fields.py:575-601`: `test_f15_markers_omit_mbo_line_when_absent` is now vacuous

**Problem.** `b9cba68` deleted `test_f15_markers_render_mbo_counts_line` whole, correctly, because
all three of its assertions were the rendered line. Its negative sibling survived. The renderer no
longer emits the line under any input, so a test asserting the line is absent when the field is
absent now passes for a reason unrelated to what it was written to check, and it is strictly
dominated by the new `test_f14_prompt_omits_mbo_line_when_the_field_is_still_present`, which
asserts the same absence under the harder condition that the field is present.

**Why it's wrong.** A test that cannot fail is a maintenance cost that reads as coverage. Mutating
the renderer to restore the line kills the F14 test, so the F15 one adds nothing.

**Suggested fix.** Delete it, and say in the message that F14's test subsumes it.

---

#### A9 [minor] `frontend/contract/ws_contract.json:13,47`: the contract now describes the mocks rather than the wire

**Problem.** `b9cba68` removed the three `mbo_*_count` keys from the contract, from
`frontend/src/types/events.ts`, and from both mock producers. The live server still emits all three
(`websocket/serializers.py:259-270`) and so does the history normalizer
(`websocket/history_api.py:376-381`). `ws_contract` version stays at 2, deliberately.

**Adversarial check, which partly refutes the finding.** I first graded this major on the grounds
that `tests/websocket/test_frontend_contract.py`'s docstring calls the contract "the single source
of truth that kills mock/live and history/live drift" and the change put drift into it. That is too
strong. The invariants the tests actually encode are `contract subset of serializer` (Python,
`:195-197`, `missing = required - actual`) and `mock == contract` (vitest,
`contract.test.ts:44,65`, exact). Both still hold. What is now false is `mock == live`, which was
never asserted and never guaranteed. Removal is wire-backward-compatible, TypeScript is structural,
and nothing reads the keys, so the un-bumped version is defensible and I am not contesting it.

**What survives.** The contract is no longer a description of the wire, and the Python check's
one-directional form means no test can ever notice a server key that the contract denies. That is a
real weakening of an artifact whose purpose is to be trusted without checking.

**Suggested fix.** Drop the three keys from `serializers.py` and `history_api.py` too, in the same
change, so the contract and the wire agree again. The in-process consumer that justified keeping the
event fields (`level_reaction._on_marker`) reads them off the event object, not off the wire, so
removing them from the two serializers costs nothing.

---

#### A10 [minor] `public.system_metrics`: `bridge | mbo_count` becomes a health metric about a stream nothing consumes

**Problem.** `nats_feed.py:646` lifts `mbo_count` out of the bridge status and
`monitoring/service.py:791-792` records it as `bridge.mbo_count`. There is no `mbp_count`. After
F14 the Python side no longer subscribes `rithmic.mbo.*`, but the bridge still subscribes MBO at
the two ungated call sites `863139e` records (`CommandListener.cs:148`, `RithmicConnection.cs:124`),
so the counter keeps climbing.

**Why it's wrong.** The only tick-volume counter the system publishes will keep rising on a stream
the product does not read, so it stops covarying with the data the product actually consumes. If
MBP dies while MBO keeps flowing, this metric says the tape is healthy. `feed.last_tick_age_seconds`
still covers liveness in aggregate, so this is a degradation of a signal rather than a blind spot.

**Pre-existing, mentioned not fixed.** The counter is bridge-global but stamped per instrument. The
most recent rows show NQ and GC at an identical 5,664,823 at the same second, which is not three
per-instrument counters. That mislabel is older than this change.

**Suggested fix.** Either add an `mbp_count` beside it on the bridge status, or rename the recorded
metric so it is not read as the product's input volume. This is the same measurement A2 needs, so
one change closes both.

---

### Refuted (8)

Listed with what killed each, because half of them were this leg's first theory of how F14 breaks
composition and all of those were wrong.

| # | claim | refuted by |
|---|---|---|
| R1 | Part A breaks because `ColumnSampler` reads the MBO order view | `order_book.py:380-392`: `get_resting_levels()` iterates `self._levels`, the MBP-driven aggregated view, never `self._orders` |
| R2 | Part A's sampler is book-event driven, so the MBO removal changes its cadence | `sampler.py:164-191`: `run()` is POC D22's absolute-target clock at `interval_ms`, anchored to epoch boundaries and re-anchored when late. It never observes a book event |
| R3 | Seed state depends on MBO, so Part A's `FLAG_UNSEEDED`/`FLAG_UNCONFIRMED` pin after F14 | `order_book.py:273-293`: `self._seeded = True` is set only inside the `_MBP_SNAPSHOT` branch, with a comment saying the image is the only thing that seeds the book |
| R4 | The marker window cadence rides on the frame rate, so `sample_count` itself shifts with A2 | `dynamics.py:143-170`: `on_frame` gates the sub-comparison and the window flush on `time.monotonic()`, so cadence is wall-clock as long as one frame arrives per `sub_comparison_seconds` (10 s). A2's exposure is the regime buffer and frame density, not the marker window |
| R5 | Some other consumer of `mbo_event_counts_last_interval` exists | zero occurrences in `src/` outside the removed emitter. `docs/specialists/liquidity.md:296` still documents it, but `ai/specialists/registry.py:6` states prompts load from `skills/specialists/<key>.md` and never from the gitignored `docs/`, so it is not on the prompt path |
| R6 | A golden prompt fixture pins the removed MBO line | no fixture in `tests/ai/` or `tests/fixtures/` contains it; the byte-identity suite's hashes cover prompts that never carried it |
| R7 | The bridge scope boundary is dishonestly recorded | `863139e` states that `data_types` gates one of three `SubscribeDepthByOrder` call sites, names the two ungated ones, and explicitly forbids reading a bandwidth saving off the deploy. Confirmed against `CommandListener.cs:96-97,148` and `RithmicConnection.cs:124`. The Python-side saving that D1 actually ruled on (no subscription, no decode, no enqueue on the shared bounded queue) is real |
| R8 | The contract's tested invariant is now violated | see A9. Python asserts `contract subset of serializer`, vitest asserts `mock == contract`; both hold. Only the untested `mock == live` fails |

One thing that turned out to be a small argument **for** F14 rather than against it, found while
chasing R3: before F14, a live feed whose first MBO events preceded its first MBP message built a
level view from MBO, and `_has_mbp_source` then latched without clearing it, so MBO-derived levels
could persist into an MBP book until the first true snapshot arrived. After F14 that window
contains nothing instead of contaminated depth, and `seed_state()` already labels it. D1's ruling is
stronger than the plan argues for it.

### Open questions

1. **What is the MBP arrival rate on GCZ6 and ESU6?** A2 turns on it entirely and no in-repo
   instrument can answer it: there is no `mbp_count` on the bridge status, `public.mbp_snapshots`
   holds one dormant 46-minute GCQ6 sample from 2026-07-08 at 0.75 rows/s that is plainly a
   throttled recorder rather than the raw stream, and NATS is not reachable from the host
   (D279). Neither confirmed nor refuted: GC's post-F14 frame rate could be anywhere from
   essentially unchanged to a small fraction of 5.14 fps.
2. **Why does GCQ6 carry `sample_count = 0` on all 37,776 of its rows** while GCZ6 carries nonzero
   values on 70 percent of its own? Both eras had `heatmap.on_mbo_event` wired at `main.py:6644`,
   and the squashed history (everything traces to `a8bfc43 Initial commit`) gives no way to date the
   change from git. It suggests a third meaning regime, which matters for A3's discriminator, but I
   could not establish it.
3. **Does anything alert on `bridge.mbo_count`?** It is recorded to `system_metrics`; I found no
   consumer in `src/`, but the alerting surface may be outside the tree.

### What I verified

Commands run and their results.

| check | result |
|---|---|
| `PYTHONPATH=src python -m pytest tests/test_liquidity_indicator.py tests/test_prompt_builder_render_fields.py tests/test_nats_feed_bridge_restart.py tests/integration/test_nats_feed.py tests/websocket/test_frontend_contract.py tests/test_indicator_persistence.py tests/test_level_reaction.py -q` | **371 passed** in 9.42 s |
| `git show ed68d9e -- src/booksmart/feeds/nats_feed.py` | four `"mbo"` sites removed, exactly as claimed: two subject tuples (`:481`, `:700`) and two command payloads (`:503`, `:960`) |
| `information_schema.tables` for `liquidity_markers`/`liquidity_dynamics`/`heatmap_columns` | only `public.liquidity_dynamics` and `public.heatmap_columns` exist; `liquidity_markers` does not |
| `order_count = stacking_count + pulling_count` over `public.liquidity_dynamics` | 61,956 of 61,956, zero breaks |
| `sample_count` distribution, same table | 48,719 zero rows; mean 1,380.38; max 73,407; GCQ6 100 percent zero |
| frame rate from `liquidity_regimes.sample_count` growth, last 10 h, unsaturated intervals over 60 s | NQU6 9.22 fps, ESU6 7.15, GCZ6 5.14 against a nominal 10 |
| `DISTINCT component, metric_name` where `component='bridge'` | eight metrics, `mbo_count` present, no `mbp_count` |
| `public.mbp_snapshots` | 2,045 rows, GCQ6 only, 2026-07-08 12:21 to 13:07; dormant |
| `Grep` for `_window_mbo_counts`, `on_book_update`, `mbo_count`, `defender_type` in `src/` | counts as cited in A2, A6, A10 |
| `Grep` for MBO in `skills/` | two sites per product file, `:292` and `:766`/`:770` |
| running image build time vs the four commits | image `2026-08-20T12:25:12Z`, all four commits later, so nothing here is deployed and every fix is still pre-deploy |

**Not re-run, because the caller had already proven them:** the full suite at `0182971`
(6101 passed, 27 skipped, 518.26 s), the baseline at `cf56fc2` (6099 passed, 27 skipped),
`ruff check src scripts tests`, the nine mutations, `npx tsc --noEmit` and `npx vitest run`.

**Could not check:** the MBP arrival rate on GC and ES (open question 1); anything requiring NATS
from the host; the C# bridge's own xUnit suite, which needs a .NET SDK this host does not have and
would cost a deploy-sized build; and whether Phase 0's Step 0.11a is closeable, though I confirmed
it is not built (`ConnectionGeneration` appears nowhere under `services/rithmic-bridge/src/`).

**On Phase 0 closeability**, which was attack item 9: the plan's own summary at `:1568-1613` is
honest. Steps 0.3 to 0.7 are built, 0.8/0.9 cover 8 of 9 arms, 0.10/0.11 cover 3 of 4 triggers,
0.11a is not built and blocks the two missing arms, 0.2 and 0.2a are operator calls, and 0.13 is
gated on host memory and GC RTH. "Phase 0 has no unblocked build work left" is true as written and
is not a claim that Phase 0 is closed.

---

## Leg B: Codex `gpt-5.6-sol` at `xhigh`, raw, and unedited

Provenance, the full raw output, and the reason this leg was first written elsewhere are in
**`docs/heatmap-poc-phase-0-gate-codex-leg.md`**, committed at `ac15ff0` **before** the first finding
from either leg was verified. That file is the primary record; this section is the same text inlined
so the report is self-contained.

Dispatch: `codex exec --model gpt-5.6-sol -c model_reasoning_effort=xhigh --sandbox read-only -`,
session `01a01ffe-63af-7f42-9e4e-dfec6d45721e`, 276,719 tokens, exit 0. The run's own header echoed
`model: gpt-5.6-sol` and `reasoning effort: xhigh`, so the silent-flag trap does not apply. **This leg
ran once**; there is no second run to disclose.

~~~~
Verdict: fix-first.

## Cull

12 raw candidates -> 5 verified -> 7 refuted.

Refuted:

1. Python still consumes live MBO: false; `NatsFeed` opens only trade/BBO/MBP subjects.
2. Contract version must change for the three removed fields: false; the server wire shape did not remove them, and nothing branches on version.
3. Prompt/template residue: no removed MBO-count token or golden fixture remains.
4. Live-bind deployment mismatch: none of the four commits touches `.env`, `config/`, `skills/`, `scripts/docker_autoheal.ps1`, or `frontend/dist`.
5. Part A loses seeding state: false; `ColumnSampler` persists `UNSEEDED` and `UNCONFIRMED` flags.
6. New tests pass for unrelated reasons: refuted by source inspection and 61 targeted passing cases.
7. Steps 0.2/0.2a gate Phase 0: false; their outcomes govern Phases 2 and 3. Step 0.11a is the omitted Phase 0 gate.

## Findings

- `[blocker] docs/heatmap-poc-plan.md:113: Phase 0 is declared closeable after 0.13 while its own mandatory Step 0.11a remains unbuilt -> Step 0.11a at :1832 requires ConnectionGeneration and bridge-side MBO gating; S2 at :563 requires MBO to stop on both sides; 0.12 at :1850 requires dotnet tests; and 0.13 at :1856 is explicitly a two-image deploy. The current bridge still subscribes depth-by-order during every connect and roll and publishes it to NATS, while ConnectionGeneration is absent -> implement 0.11a and its tests before closing, or obtain an operator re-scope that consistently rewrites S2, 0.11a, 0.12, 0.13, and the phase exit. A Python-only deploy cannot satisfy the current plan.`

- `[major] src/booksmart/indicators/liquidity/dynamics.py:477: sample_count changes from an MBO-event count to stacking_count + pulling_count in the existing column -> core/models.py:198 persists both meanings under one column and history_api.py:381 serves them under one API field without a row-level semantic discriminator; created_at is not exposed by that history response, and a contract-version bump alone would not distinguish rows -> before deployment, preserve one meaning by adding a level_change_count field, or persist and expose an explicit sample_count_kind/schema generation and backfill existing rows.`

- `[major] docs/heatmap-poc-plan.md:1509: Phase 0 promises to copy scripts into the Python image, but Dockerfile:14-19 has no COPY scripts/ scripts/ and compose mounts no scripts directory -> the container-only probes that Step 0.2 and Phase 2 assume will still be absent after 0.13, recreating G1 immediately after Phase 0 is closed -> add the COPY step before 0.13 and verify the required probe exists in the built image.`

- `[minor] src/booksmart/feeds/nats_feed.py:308: the class contract still says NatsFeed subscribes to rithmic.mbo.* and converts those messages -> F14 makes that false for the live path, leaving the primary feed documentation contradicting the implementation -> list trade/BBO/MBP as subscribed subjects and describe MBO decoding as retained compatibility code.`

- `[minor] frontend/src/services/mock/fixtures/events.ts:274: mock sample_count remains an independent random value, as does frontend/src/services/mock/history.ts:387 -> live F14 defines it as stacking_count + pulling_count, so both mock producers violate the new invariant and cannot protect a future consumer of that relationship -> derive the mock field from the generated stacking and pulling counts.`

## Open questions

- Whether bridge-side MBO should remain available for the later §46/§53 work is still an operator decision. That choice does not resolve the missing ConnectionGeneration half of Step 0.11a.
- Repository search found no current consumer comparing `liquidity_dynamics.sample_count`, but external database or WebSocket consumers cannot be confirmed from this repository.

## What I verified

- Inspected all four commits with `git show`; their touched files match the claimed ownership. No reviewed behavior path changed between `b9cba68` and current HEAD `003138b`.
- Traced all `sample_count`, `mbo_*_count`, prompt, serializer, history, migration, frontend, and C# bridge references with `git grep`.
- Confirmed the bridge's three direct `SubscribeDepthByOrder` sites and unconditional MBO publication through `NatsPublisher.PublishMbo`.
- Queried the existing graph: 39,333 nodes and 90,357 edges; it identified the contract conformance path, which was then checked against source.
- Targeted test command passed: `61 passed, 2 warnings in 1.52s`. Normal pytest capture could not start because the read-only environment has no usable temporary directory; `-s`, disabled cache, and explicit asyncio plugin loading avoided writes.
- At 16:34:47Z, available host memory was 1,678 MB and GC was still inside the documented RTH window. The Step 0.13 hold therefore remained valid.
- I did not rerun the supplied full-suite, ruff, TypeScript, or Vitest gates. I did not run .NET tests because the required 0.11a code and tests do not exist.
- I did not read environment files, run compose configuration, build, deploy, restart, migrate, or read the other council leg's untracked report.
~~~~

---

## Council consolidation

### Verdict

**FIX-FIRST. Phase 0 does not close.** Both legs ran and both returned fix-first independently, so
this is a real two-model council and not a degraded single leg. Under D252's definition, "passes"
means no blocker and no major; this gate has **one blocker and five majors**, three of which are
defects in the change under review rather than in the plan.

**The blocker is not that F14 is wrong.** F14 does what it was scoped to do. The blocker is that
**Phase 0's exit criterion is not met by Step 0.13**, and my own STATUS block claimed it was.

### Cull

| leg | raw | verified | refuted |
|---|---|---|---|
| A, Opus 5 at `max` | 18 | 10 | 8 |
| B, Codex `gpt-5.6-sol` at `xhigh` | 12 | 5 | 7 |
| merged, after dedup, and my own adversarial pass | 15 | **12** | 3 dropped or downgraded |

Overlap was smaller than expected: only the `sample_count` semantic break and the plan's closeability
were found by both, and even there the two legs found **different halves** of each. Eight of the
twelve survivors came from one leg alone, which is the case for running a council rather than
reasoning harder on one model.

### Findings, merged, severity-ordered

**`[both]` `[blocker]` Phase 0 cannot close after Step 0.13.** Two independent reasons, one from each
leg, and they were argued to opposite conclusions before I adjudicated them:

- Codex: Step 0.11a is mandatory Phase 0 work and is unbuilt. **Confirmed against the plan's own
  text.** `:1581` records `ConnectionGeneration` as absent from the bridge tree; `:1560` says Phase 0
  removes MBO by *"gating that loop in C#, then rebuilding"*; `:2531` says *"What Phase 0 therefore
  does, at Step 0.11a"*. So the bridge-side closure is Phase 0's job, not a deferral.
- Leg A: the plan's claim *"Phase 0 has no unblocked build work left"* at `:1611` is **true as
  written**, since 0.11a is blocked on a C# rebuild rather than skipped.

  **Adjudicated for Codex, and leg A's sentence is refuted by Codex's third finding**: the missing
  `COPY scripts/ scripts/` is Phase 0 work that is unblocked, so `:1611` is false. Leg A checked
  0.11a's blocked-ness and did not enumerate the rest of the phase.

**What is actually mine here**: the STATUS sentence *"After 0.13, Phase 0 closes and Phase 2 is the
next phase with build work."* The plan body was honest; my summary of it was not. A third
inconsistency neither leg raised: `:1566` heads Phase 0 with **"Python image only"**, which cannot be
true of a phase containing 0.11a. Rev 3 added 0.11a and left that sentence alone.

**`[opus]` `[major]` `dynamics.py:477`: my repoint made `sample_count` an exact duplicate of
`order_count`.** The strongest finding in the gate, and it is against the change under review.
**Confirmed by construction, not only by sampling.** `:328` is `if delta == 0: continue`, so every
path that reaches `:337` increments `order_count` by one and exactly one of `stacking_count` or
`pulling_count` by one. Therefore `order_count == stacking_count + pulling_count` holds
unconditionally for every accumulator, and `sample_count` is now a second name for a field already on
the wire. Leg A measured **61,956 of 61,956 production rows with zero breaks**, which agrees with the
proof rather than substituting for it.

🔑 **Why no test caught it, and this is the lesson rather than the bug.** My red arm asserts
`event.sample_count == event.stacking_count + event.pulling_count`. The identity satisfies that
assertion **for free**, so the test cannot distinguish the fix from the defect. It is the
`positive-control-can-be-the-defect` shape one level up: the assertion was derived from the
implementation I was about to write, which is exactly what red-before-green exists to prevent and
what a green mutation score cannot detect. The nine killed mutations are all still valid; none of
them could have found this.

**`[opus]` `[major]` MBO was a CLOCK, and F14's dependency audit only enumerated it as DATA.**
`main.py:6638-6645`: the `OrderBookEvent` branch calls `heatmap.on_book_update(order_book)` and
`level_reaction_monitor.on_book(order_book)`. Post-F14 that branch never fires on the live path.
**Confirmed, and refined in the change's favour**: the `OrderBookSnapshot` branch at `:6647-6656`
calls the same two consumers, so this is a **frame-rate loss, not a blackout** as the finding's
wording could be read to imply. What survives is real and unmeasured: leg A measured the current
combined clock at GCZ6 **5.14 fps against a nominal 10**, ES 7.15, NQ 9.22, rank-ordered with the MBO
message rate, so the clock is arrival-limited and MBO is carrying part of it. Removing MBO lowers it
by an amount **nobody has measured**, because there is no `mbp_count` metric. `dynamics.py:635`
computes `window_seconds` from the *configured* interval rather than elapsed time, so that persisted
and served value gets further from the truth, and `signal_horizon` and `window_fill_pct` ride on it.

**`[both]` `[major]` `sample_count` changes meaning with no explicit discriminator.** Codex owns the
consumer analysis, leg A owns the table-name error. Both confirmed.
`websocket/history_api.py:353-382` serves `sample_count` at `:381` and does **not** serve
`created_at`; the only time field it exposes is `row.timestamp`.

- **My refinement against Codex**: a discriminator does exist implicitly and is already on the wire.
  The three `mbo_*_count` columns are retained and served at `:376-378`, so an old-scheme row
  satisfies `sample_count == mbo_add + mbo_delete + mbo_modify` by construction while a new-scheme row
  has all three at zero. That is weaker than Codex allowed for, but it is an invariant a client must
  reverse-engineer and it dies if those columns are ever dropped.
- 🔑 **The repo has already solved this exact problem three lines above, and that is the fix to
  copy.** `history_api.py:371-374` serves `marker_state` rather than defaulting it, commented
  *"NULL marker_state marks a row written by the four-way sign flip, which labelled the same event
  differently. Served rather than defaulted, so a client can split on the scheme instead of pooling
  opposite labels."* Same table, same failure, same normalizer.
- ⏰ **The timing is the actionable part and both legs independently confirmed it: nothing is
  deployed.** Leg A read the running image's build stamp as `2026-08-20T12:25:12Z`, earlier than all
  four commits. So **no stored row carries the new meaning yet**, and the discriminator is free to add
  until Step 0.13 runs. After the deploy it needs a backfill. My own earlier note that the boundary was
  commit `b9cba68` was wrong; the boundary is the deploy.

**`[codex]` `[major]` `Dockerfile`: `COPY scripts/ scripts/` is promised by Phase 0 and absent.**
**Confirmed.** The COPY block ends at `:19` with `COPY config/ config/`, exactly as `:1539` predicts,
and `:1553` says adding it *"is the cheaper of the two fixes and the one this plan takes"*. Its
absence blocks the container-only probes that Step 0.2 and all of Phase 2 assume, so closing Phase 0
without it re-creates G1 immediately.

**`[opus]` `[major]` `skills/{gc,es,nq}/trader_expert.md:766` and `:770` are stale on a LIVE BIND
MOUNT.** All three still carry *"MBO action counts on stack/pull events describe raw order-book
activity in the comparison window"*, describing a line `b9cba68` stopped rendering. **Confirmed, and
this is the one direct contradiction between the legs.** Codex refuted "prompt/template residue".

- **Adjudicated for leg A, and Codex is not wrong on its own terms.** Codex checked for an unresolved
  `{{token}}` and for golden fixtures, and there are none; it did not check prose. Two different
  questions, and the narrower answer does not contradict the wider one.
- ⚠️ **The fix must ship WITH the deploy, not before it**, and that is the opposite of the usual
  instinct here. `skills/` is live in the running containers the instant an `Edit` returns, while the
  running image still emits the MBO line, so editing now makes prompt and render disagree in the other
  direction. It cannot crash, because this is prose and not a token, but the ordering rule still binds.
  Leg A's point stands that **Step 0.13 does not mention `skills/` at all**.

**`[opus]` `[minor]` `dynamics.py:106`, `:358`, `:687`: `_window_mbo_counts` is orphaned by my own
change.** **Confirmed**: initialised, written and reset, read nowhere since `b9cba68` deleted its only
reader in `get_summary`. An orphan my change created, so it is mine to remove.

**`[codex]` `[minor]` `nats_feed.py:308-314`: the class docstring still says the feed subscribes
`rithmic.mbo.{sym}.{exchange}`.** **Confirmed and false since `ed68d9e`.** This is the **second**
docstring of this session to make a claim about the feed that the code contradicts; the first was
corrected at `863139e` and recorded as a D298 recurrence.

**`[opus]` `[minor]` plan `:1656`: Step 0.0's citation correction points at `models.py:323`**, which
is `absorption_event_to_row`; the marker mapper is `:628`. The searched string does exist at `:323`,
so the step verified that a line **exists** rather than that it is the **right** line. That is the
named trap in the reviewer's own brief, committed inside the step whose entire purpose was to
re-verify citations.

**`[opus]` `[minor]` `tests/test_prompt_builder_render_fields.py`: `test_f15_markers_omit_mbo_line_when_absent`
is now vacuous** and strictly dominated by the F14 test that replaced its sibling.

**`[both]` `[minor]` the frontend contract now describes the mocks rather than the wire.** Leg A
partly self-refuted this and I agree with the self-refutation: both *tested* invariants still hold, so
the un-bumped `version` is defensible. What survives from leg A is that the Python-side conformance
check is one-directional and structurally cannot notice a key the server emits and the contract omits.
What survives from Codex is narrower and separate: both mock producers still generate `sample_count`
as an independent random integer, so they violate the new invariant and cannot protect a future
consumer of it.

**`[opus]` `[minor]` `public.system_metrics`: `bridge.mbo_count`** becomes a health metric about a
stream Python no longer consumes, with no `mbp_count` beside it.

### Disagreements, and how each was adjudicated

| # | leg A | leg B (Codex) | adjudication |
|---|---|---|---|
| 1 | Phase 0's "no unblocked build work left" is true as written | blocker: Phase 0 cannot close, 0.11a unbuilt | **Codex**, and leg A's sentence is refuted by Codex's own `COPY scripts/` finding. Leg A verified 0.11a's blocked-ness and did not enumerate the rest of the phase |
| 2 | A7: three live-mounted prompts are stale | refuted: no prompt/template residue | **Leg A.** Codex answered the narrower token-and-fixture question correctly; the prose was never in scope of its check |
| 3 | A1: `sample_count` duplicates `order_count` | not found | **Leg A**, and I confirmed it by construction rather than by sampling. Codex traced every `sample_count` reference and still missed the identity, because the identity lives in the writer, not the references |
| 4 | A2: MBO was a clock | not found; explicitly refuted "Python still consumes live MBO" as *data* | **Leg A.** Codex's refutation is correct and answers a different question. This is the composition failure the gate exists for |
| 5 | not found | `sample_count` has no row-level discriminator | **Codex**, with my refinement that an implicit one exists via the retained MBO columns |

### Open questions

1. **The GC and ES MBP arrival rate**, which is what sizes the frame-rate loss. No in-repo instrument
   can answer it: there is no `mbp_count` metric, `mbp_snapshots` holds one dormant throttled sample
   dated 2026-07-08, and NATS is unreachable from the host per D279.
2. **Why all 37,776 GCQ6 rows carry `sample_count = 0`** while GCZ6 is about 70 percent nonzero. Leg A
   could not date it because that history is squashed to `a8bfc43`. A third meaning regime is possible.
3. **Whether anything outside this tree alerts on `bridge.mbo_count`** or consumes
   `liquidity_dynamics.sample_count`. Both legs reached the edge of the repository here.
4. **Whether bridge-side MBO should close at all.** Unchanged by this gate and still the operator's:
   it decides whether MBO data exists for §46 and §53 of the feasibility study.

### Out of scope, recorded rather than acted on

`skills/{gc,es,nq}/trader_expert.md:292` tells the model that `defender_type` is live *"only while the
MBO event stream feeds the book"*. `indicators/liquidity/heatmap.py:567-570` says that on the current
MBP-only feed `defender_type` is already a concentration proxy and not a per-order measurement, so
that prompt line was **already false before F14** and is not this change's defect. Flagged, not fixed.

✅ **APPLIED 2026-08-21 at `df9d8a7`, D337, on the operator's "apply the findings".** Leaving it was
the right call for F14 and the wrong call for the repo, and the gap between those two is the reason
this section exists at all. Both legs reached it independently, both were correct that it sat outside
the change, and the effect of both being correct was that nobody owned it. The bullet now states the
permanent fact instead of a condition, and the tape-proxy fallback is preserved word for word.

⚠️ **The half worth carrying is WHY the false form was worse than a plain stale sentence.** It was
conditional on a state the model has no field for. Nothing in the prompt tells it whether MBO feeds
the book, so *"live only while the MBO event stream feeds the book"* reads to the model as an
invitation to assume the live branch and weight `defender_type` fully. A stale sentence misinforms
once; a sentence conditioned on an unobservable makes the reader guess, and the guess defaults to the
generous branch. **This one needed no deploy window either**, which is what separates it from the
`:766` bullet above: `ca993d8` predates the running image by eight days, so the line is false on both
sides of 0.13 and true on both sides after. Measured from inside the container rather than reasoned.

### What I verified, and what I did not

- Both legs' blockers and majors were re-derived from source rather than accepted: `dynamics.py:328`
  for the identity, `main.py:6638-6656` for the clock, `Dockerfile` for the missing COPY,
  `history_api.py:353-382` for the discriminator, `heatmap.py:567-570` for the `defender_type`
  adjudication, `skills/` for the prompt disagreement, and the plan at `:1560`, `:1581`, `:1611`,
  `:2531` for closeability.
- The mechanical gates were run by me before the council and are not re-litigated here: `6101 passed,
  27 skipped` in 518.26s exit 0, ruff `All checks passed!`, `npx tsc --noEmit` silent, `npx vitest run`
  `138 passed (138)` files and `1549 passed (1549)` tests exit 0.
- **Not checked by anyone**: the MBP arrival rate, the C# xUnit suite (no .NET SDK on this host, and
  0.11a's code does not exist to test), and any consumer outside this repository.
- **No deploy, restart, recreate or migration was run**, and no environment file was read or rendered.

---

**A note on the prose gate, so a reader does not take the remaining Vale alerts as an oversight.**
A whole-file `vale` run returns eight alerts here that are deliberately left. Name the instrument
carefully: the forward-only gate `python scripts/vale_changed.py` returns **none** of them once this
file is committed, because it only reads changed lines, so the eight below are quoted from the
whole-file run and are not reproducible through the gate.
**Seven sit inside leg A's own report**, at lines 38, 43, 116, 125, 216, 290, and 430. A leg's report
is a record of what a reviewer produced, and editing it to satisfy a style rule would compromise the
thing this file exists to preserve. **The eighth, at line 477, is my own heading**, and it is a
false positive: `Google.Headings` masks code spans to asterisks and then reads the proper noun
"Codex" as a capitalization error. Every alert in the consolidation that was real has been fixed,
which was three of them. Leg B's raw output produced no alerts.

---

## Remediation, applied 2026-08-20

Written after the fixes, and it closes the gate rather than annotating it. Every item the council
raised that was a coding decision is here with the commit that carries it. The two that are not
coding decisions are at the bottom, unapplied, and finished.

| Finding | Severity | Applied at | What changed |
|---|---|---|---|
| `sample_count` is an exact duplicate of `order_count` | major | `540be22` red, `1d25e7f` green | Removed from `LiquidityMarkerEvent`, the row mapper, the serializer, `ws_contract.json` `LIQUIDITY_MARKER`, the TS type, and the live mock. **D311.** |
| The persisted column changes meaning with no discriminator | major | same commit | The writer stops supplying the key, so `liquidity_dynamics.sample_count` is NULL on every new row. No migration. History keeps serving the column. |
| The red arm asserts an identity that holds by construction | major | `540be22` | Replaced by an arm that asks for absence from the event, the row and the wire, keeping the same positive control. |
| `_window_mbo_counts` orphaned by `b9cba68` | minor | `1d25e7f` | Written in two places, read in none. Removed with the change that orphaned it. |
| `Dockerfile` never gained `COPY scripts/ scripts/` | blocker | `2a051f1` | Added after the editable install so a script edit does not invalidate that layer. `.dockerignore` gains `scripts/_*`. |
| `NatsFeed` docstring still names `rithmic.mbo` | minor | `1f43cae` | Corrected to the three subjects actually subscribed, and to `OrderBookSnapshot`. |
| `test_f15_markers_omit_mbo_line_when_absent` cannot fail | minor | `b66d131` | Deleted. F14 removed the emitter, so both branches render nothing and the arm had no positive control. |
| Four false claims in the plan | major | `1d1b99f` | Phase 0 closeability, "Python image only", "no unblocked build work left", and OPEN 2's table name, boundary, and discriminator. Steps 0.6a, 0.7 and 0.12's mutation clause rewritten to the removal. |

### Mutation testing: six applied, six killed

Run in a **detached worktree** at `1d1b99f`, not in the shared working tree, because two sessions
write here and the other one was mid-edit. Each mutation was reverted before the next.

| # | Mutation | Killed by |
|---|---|---|
| 1 | re-add `sample_count: int = 0` to `LiquidityMarkerEvent` | `assert not hasattr(event, "sample_count")` |
| 2 | `liquidity_marker_event_to_row_dict` emits `"sample_count": 0` | the row-dict assertion |
| 3 | `serialize_liquidity_marker` emits `"sample_count": 0` | the wire assertion |
| 4 | `acc.order_count += 1` becomes `+= 2` | the identity assertion, `assert 2 == (1 + 0)` |
| 5 | `ws_contract.json` re-lists the field the serializer dropped | `test_every_event_serializer_emits_contract_fields[LIQUIDITY_MARKER]` |
| 6 | the TS live mock re-adds it and the contract does not | `contract.test.ts` exact-key equality on `LIQUIDITY_MARKER` |

Mutations 2 and 3 write a **literal** rather than reading the field, deliberately: with the dataclass
field re-added, the `hasattr` assertion fires first and masks both. A literal isolates each mapper.
Mutations 5 and 6 are the same pairing seen from opposite sides, and they are what stops the contract
and its two producers drifting apart in either direction.

### Gates after the fixes

`6102 passed, 27 skipped in 526.26s`, exit 0. The delta against Step 0.12's `6101` is fully
accounted: minus the deleted F15 arm, plus two the **other session** added to
`tests/test_replay_seeder.py`, whose collection went 18 to 20. That session also had uncommitted
work in `src/booksmart/backfill/seeder.py` and `src/booksmart/config.py` during the run, so the
total is not a clean measurement of this change alone; the affected suites were run separately and
returned `397 passed`. `python -m ruff check src scripts tests` returns `All checks passed!`.
`npx tsc --noEmit` silent. `npx vitest run` returns `138 passed (138)` files and
`1549 passed (1549)` tests. `python scripts/vale_changed.py` returns nothing on any file this
remediation touched.

### Finished but unapplied, and why

- **Step 0.11a and the bridge-side MBO closure** remain the operator's call, unchanged by this gate.
  ✅ **CALLED AND SHIPPED 2026-08-21.** The operator took it, `b4e7e2e` carries the C# half, and the
  bridge was built and recreated **alone** at 05:28:57Z rather than inside the 0.13 deploy, so the
  ordering this step exists to protect was satisfied instead of contested. Verified after the
  recreate: 0 restarts, healthy, 0 `error` and 0 `Exception` in 600 lines, `rithmic.connected` 1, and
  `rithmic.subscribe_market_data` 3, one per instrument. `tasks/heatmap-0-11a-2026-08-20.md` holds
  the full table.

**So this list is now empty, and the sentence that used to close it is retired.** Both items above
are applied and so is the out-of-scope finding at `:292`. Nothing from this gate is outstanding.

**One item left this list after it was written, and the reason is worth keeping rather than
editing away.** The three `trader_expert.md` prompt lines (`skills/gc/…:766`, `skills/es/…:770`,
`skills/nq/…:770`) sat here as *written but deliberately unapplied*, because `skills/` is a live
bind mount and the deployed image still renders the section the lines explain, so editing ahead of
0.13 would make the prompt wrong in the other direction. **That reasoning was sound and its premise
expired within the hour.** The other session recorded a cron one-shot, job `b6625c32`, that runs
`scripts/deploy.ps1` at 07:11Z on 2026-08-21 unattended and carries every F14 commit. There is no
deploy window with a person in it, so holding the edit meant shipping an instruction for a section
that no longer exists, for as long as it took someone to notice. Applied at `84ff070`; **D312**.

⚠️ **The first attempt, `2c5339e`, deleted the bullet, and it was wrong.** I looked for a remaining
referent in the tree, where F14 has already removed the render, when what decides a live bind mount
is the **deployed** image: it renders `- MBO events (last interval)` at
`prompt_builder.py:1671-1675` under `if mbo_counts:`, and `dynamics.py:725-729` always supplies a
three-key dict, so the guard is truthy at zero and the line renders every time. The deletion
stripped the caveat off a line the model still sees, live, because `_load_skill` runs per prompt
build. The golden SIGNAL_SYS hash caught it inside one test run. **The replacement is conditional**,
*"If any MBO action or event count appears"*, with the caveat preserved word for word, so it is true
under both images.

Two general forms, and the second is the one worth carrying. **A hold is a bet on who is standing in
the window**, and on a shared tree that is a fact about another session rather than about this one,
so re-read it when their state changes. And better than winning that bet: **when a change is only
hard to sequence because it asserts something that is true on one side of a deploy, the way out is
usually to stop asserting it.** A conditional needs no window. I reached for the ordering argument
twice before reaching for that.
