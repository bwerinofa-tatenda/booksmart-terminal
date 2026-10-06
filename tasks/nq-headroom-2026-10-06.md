# NQ's loop thread needs less of a core

## STATUS

- **STATUS:** merged into `main` as `7f096cf8`, reviewed, in no image. Checks 1 to 5 are done;
  check 6 waits for a deploy, which isn't this session's.
- **LAST UPDATED:** 2026-10-06T11:35:00Z
- **DONE:**
  - The merge `7f096cf8` of branch `nq-sampler-fold` at `3452577e`.
  - Check 4, on `3452577e`: 9,316 passed, 1 skipped, 26 deselected; ruff clean.
  - The code review, filed as `docs/nq-sampler-fold-code-review-2026-10-06.md` (`d2a76267`):
    no blocker, no major, four minors, all four acted on (`10234081`, `7a215da0`, `3452577e`,
    and the Design section here). See "After the review".
  - Branch `nq-sampler-fold` in `D:\bs-worktrees\bs-nq-sampler`: tests that pass on the old
    sampler `309a5145` and `30b58efb`, the change `66ff59d6`, one more test `ad37de55`.
  - D638 in `docs/work-inventory.md`.
  - Checks 1, 2, 3, and 5 (see Results).
  - The operator's go is recorded in `tasks/operator-rulings.md` (2026-10-06, the NQ headroom
    fix).
  - The spec, its route, and the quiet-hour thread loads: `bd12d415`, `1a5e7f5b`, `d3d2814c`.
  - The live profile (P9 to P12), recorded by the operator and read at about 10:17Z.
- **NEXT:** nothing runs outside the tree. After the first deploy of an image that holds
  `7f096cf8`, in a quiet hour, read NQ's main thread with the 20 s read of
  `/proc/1/task/*/stat` (check 6) and set it against 71.1%. The worktree
  `D:\bs-worktrees\bs-nq-sampler` and branch `nq-sampler-fold` were removed on 2026-10-06 on
  the operator's word ("cleanup the worktree"), with this session's other three merged
  worktrees.
- **DECIDED:**
  - The route is the live profile. The operator went with a decision I recommended (2026-10-06).
  - The change is the tier fold plus the lazy mid (see Design). Both leave every stored column
    and every live frame as they are, so neither needs a ruling.
  - Tier 0's accumulator is shared as the one-second total, with a direct path for a sample that
    tier 0 dropped. The alternative was a second accumulator beside tier 0, which is simpler and
    costs one more pass over the book on every sample, about 5 points of the thread.
  - Three levers stay out of this change, each with its reason in "Levers left out".
  - Review need check: needed. The change reaches the running system, the stored columns are a
    data-integrity path, and its correctness is subtle. Scope: `heatmap/sampler.py` and its
    tests. One `opus-code-reviewer` run before the merge.
  - No deploy from this session. The intel session owns tonight's deploy.
- **OPEN:**
  1. Whether NQ's 50 ms heatmap sampler may slow down. It changes what the trader sees, so it is
     the operator's call. This change doesn't need the answer.
  2. The gain on the live process. It can only be read after a deploy (check 6).
  3. A full suite on the commit that gets deployed. The last full pass is on `3452577e`, before
     the merge. A run on `main` at `bbda1b97` at 20:07Z on 2026-10-06 was stopped by the host
     for low memory (374 MB available) before pytest printed a summary; ruff was clean. Whoever
     deploys runs `PYTHONPATH=src python -m pytest tests -q` on the deploy commit first.

## CONTRACT

**FROZEN:** 2026-10-06

Deliverables:

1. `ColumnSampler._accumulate` feeds tier 0 on every sample and feeds tiers 1 to 4 once for each
   completed second, from tier 0's totals.
2. `ColumnSampler._resolve_mid` builds its bid and ask lists only when the book's best bid and
   ask can't give a mid.
3. A new test file, `tests/heatmap/test_sampler_tier_fold.py`, that pins the upper tiers at
   50 ms.
4. A before and after measurement of `sample()` with the store arm bound, at 50 ms.

Checks that decide done:

1. The new tests pass on the unchanged sampler, in a commit of their own, before the change.
2. The change edits no existing test. `PYTHONPATH=src python -m pytest tests/heatmap -q` passes
   before and after.
3. Each mutant in "Mutants" is killed by a test in `tests/heatmap`.
4. `PYTHONPATH=src python -m pytest tests -q` and
   `python -m ruff check --no-cache src scripts tests` pass on the branch.
5. The benchmark shows `sample()` costs less after the change, with the numbers in this file.
6. After a deploy that carries the change, NQ's main thread reads below the 71.1% of P6 in a
   quiet hour, by the same 20 s read. This check is outside this session's merge.

Anti-goals:

- No change to the sampler's cadence, to a stored column's bytes, or to the live frame.
- No change to `OrderBook`, to the delta tracker, or to `main.py`.
- No new setting.
- No deploy.

## Premises

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| P1 | With the host calm, NQ's loop thread is on-CPU 62.0% of the time, against 27.1% for ES and 33.4% for GC. | measured | `docs/queue-bursts-diagnosis-2026-10-06.md`, the means table, 59 rounds from 13:30Z to 14:25Z on 2026-10-05 | 2026-10-06 |
| P2 | A slowdown of 1.35 to 1.6 times in single-thread speed took NQ's thread to 97 to 99.6% and filled its queue on ordinary input. | measured | the same report, the H2 table | 2026-10-06 |
| P3 | In the offline harness at 1,500 events a second, the sampler takes 6.8% of wall time, the heatmap indicator 2.3%, and the depth streamer 0.2%. The per-event work adds a few points more. | measured | `tasks/queue-overflow-diagnosis-2026-10-04/out-full.txt`, scenario S2 | 2026-10-04 |
| P4 | NQ's column sampler runs every 50 ms and costs 6.8 to 12.8% of wall time in the harness; at 1,000 ms it costs 0.4 to 0.6%. | measured | the same file, scenarios S2, S5, D2, and S6 | 2026-10-04 |
| P5 | The harness ran before the batched consumer (D622) shipped and has no recorder, no WebSocket client, and no options feed. | mechanism | `tasks/queue-overflow-diagnosis-2026-10-04/harness2.py`, the `build` and `consumer` functions | 2026-10-06 |
| P6 | In a quiet hour (10:08Z to 10:10Z, before the cash session) NQ's main thread used 71.1% of a core, ES's 12.5%, and GC's 19.3%. All of each process's CPU was on that one thread of 17. | measured | scratchpad `threads_2a305b44.py`, a 20 s read of `/proc/1/task/*/stat` in each product container | 2026-10-06 |
| P7 | NQ's load doesn't follow its input: it is as high in a quiet hour (P6) as in cash hours (P1). | mechanism | P1 against P6; the input rate at 10:08Z was not read | 2026-10-06 |
| P8 | The NQ image holds no `py-spy`, `ptrace_scope` is 1, and pid 1 lacks `CAP_SYS_PTRACE` (`CapEff 00000000a80425fb`). The process runs as uid 0. | measured | `docker compose exec -T booksmart-nq sh -c "which py-spy; cat /proc/sys/kernel/yama/ptrace_scope; grep CapEff /proc/1/status"` | 2026-10-06 |
| P9 | In a 60 s profile at 50 Hz of the live NQ process, 1,526 of 1,585 samples were on the loop thread, and 71.1% of those were inside `ColumnSampler.run`. | measured | `py-spy record --nonblocking -p 1 -d 60 -r 50 -f raw` in the NQ container (operator), summarised by scratchpad `profread_2a305b44.py` | 2026-10-06 |
| P10 | Inside the sampler, by share of loop-thread samples: the `_accumulate` call 25.9% (its inner loop 24.5%), `encode_column` 12.5%, `get_resting_levels` 10.0%, `_to_ticks` 8.0%, `_resolve_mid` 6.7% (its two list builds 3.3% and 3.4%), the level list for the encoder 3.1%, and the divergence check 2.3%. | measured | the same summary, the inclusive table | 2026-10-06 |
| P11 | Outside the sampler: the delta tracker's `_compute_state` 11.9%, `process_feed` 10.0%, the heatmap indicator's `on_book_update` about 5%, and `regime_ws_loop` 3.1%. | measured | the same summary | 2026-10-06 |
| P12 | The store arm is bound on NQ, so `sample()` and `_accumulate` run 20 times a second with or without a dashboard client. | mechanism | `main.py`, `_start_heatmap_sampler`: `emit` is bound when `heatmap_writer` is not None, and `run()` skips a slot only when `emit is None` | 2026-10-06 |
| P13 | `_accumulate` adds every level of the book into each of the five tiers on every sample, so it does five passes over the book 20 times a second. | mechanism | `src/booksmart/heatmap/sampler.py`, `_accumulate`, the `for key, size in keyed.items()` loop inside the tier loop | 2026-10-06 |
| P14 | The two lists `_resolve_mid` builds are read only when the best bid and ask are missing or not positive. | mechanism | the same file, `_resolve_mid`: the first branch uses `bbo` alone | 2026-10-06 |
| P15 | No caller passes `tiers=` to `ColumnSampler`, so the tier ladder in production is `(1, 4, 16, 64, 256)`. | measured | `Grep "tiers=" src tests scripts`: the one hit is the constructor's own line | 2026-10-06 |

The profile's percentages are shares of on-CPU samples, not of a core. The thread was on-CPU for
about half of the 3,000 possible samples (1,526), so one point of the profile is about half a
point of a core in that minute. Not measured: the number of levels in the live NQ book.

## Design

### The tier fold

Tier 0 holds the total of one second. Today each sample is added to all five tiers. After the
change a sample is added to tier 0 alone, and tiers 1 to 4 receive tier 0's totals once, when
that second is complete. A second is complete in one of two ways, the same two that emit tier 0's
row today: its last sample arrives, or a sample arrives in a later second.

The totals carry everything a tier keeps: the level sizes, the source count, the diverged source
count, the monotone flags, the seed states, and the last mid.

Each upper tier still checks on every sample whether its bucket has moved, so a bucket that lost
its closing second is emitted on the same sample as today.

Order of work for one sample, which keeps the order of emissions:

1. Tier 0, as today. Its totals are taken before either of its emits, so a failing emit can't
   keep them from the other tiers. A flag on the tier state records that the totals were taken,
   so a retried emit doesn't hand them over twice.
2. For each upper tier: fold a second that tier 0 moved past (after a rollover check against that
   second's own bucket), then the rollover check against this sample's bucket, then this sample
   itself if tier 0 didn't take it, then the second this sample completed, then the close check.

"If tier 0 didn't take it" is the case where tier 0's retried emit fails and the sample is
dropped from tier 0, as it is today. The upper tiers then take that sample directly, as they do
today, so they keep every source through a tier 0 failure at any cadence.

At 1,000 ms every sample completes its second, so each tier does the same steps in the same
order as today.

One difference, accepted: when an upper tier's own rollover emit fails, that tier today drops
each sample it couldn't place. After the change it drops a second's totals only if the retry
still fails on the sample that folds them, and keeps the samples it would have dropped before
the retry succeeded. On a clock that doesn't step back, the tier never loses more than it does
today.

The review found the case outside that (F2 in
`docs/nq-sampler-fold-code-review-2026-10-06.md`). It needs two rare things at once: an upper
tier whose store call keeps failing, and `run()` re-anchoring backward across that tier's bucket
boundary, which takes a wall clock stepped back by 2 s or more. At 500 ms with tier 1 failing,
the samples 3000, 4000, and then 2500 show it: the old code added the third sample to tier 1's
open bucket without a store call, and the new code retries the pending row on it, fails, and
raises. That slot's live frame isn't sent, `failed_slots` counts one more, and the tier's row is
short by one second's sources. Tier 0's rows are the same. Accepted as it stands: removing it
would take out the rollover check that keeps a late row from holding a later bucket's samples.

### The lazy mid

`_resolve_mid` builds the bid and ask price lists inside the branch that needs them.

### Levers left out

| Lever | Share of the thread (P10, P11) | Why not now |
|---|---|---|
| Skip `encode_column` when no client wants the live frame | about 15 points | No saving while a dashboard is open, which is when the load matters |
| One pass over the book in place of `get_resting_levels` and `_to_ticks` | about 18 points | Needs a new `OrderBook` method; a second layer once this one is measured |
| The delta tracker's `_compute_state` each second | about 12 points | A different module and a different question |
| Slow the sampler's cadence | most of the 71 points | Changes what the trader sees (OPEN 1) |

## Results

Measured 2026-10-06 on branch `nq-sampler-fold`.

| Check | Result |
|---|---|
| 1 | The 12 new tests pass with `PYTHONPATH` set to the `src` of `main` (the old sampler) |
| 2 | `git diff --stat d53ac95c..ad37de55` names `sampler.py` and the new test file only; `tests/heatmap` is 193 passed |
| 3 | 25 mutants, 24 killed. One more test (`ad37de55`) was written for a survivor that let a second with no mid erase the bucket's mid |
| 5 | See the benchmark table |

The mutant that isn't killed leaves the handed-up mark set after a reset. Every sample then goes
to every tier directly, as in the old code, so the rows are the same and only the cost returns.
No test of the rows can see it; the benchmark does.

Benchmark: `sample()` with the store arm bound, at 50 ms, on a stub book, best of three runs of
1,280 samples (scratchpad `bench_sampler_2a305b44.py`).

| Levels in the book | Before, microseconds a sample | After | Change |
|---|---|---|---|
| 500 | 1,018 | 697 | -32% |
| 2,000 | 4,722 | 2,762 | -42% |
| 8,000 | 19,145 | 9,307 | -51% |

The stub's `get_resting_levels` is cheaper than the real book's, so these overstate the share
saved on the live process. The profile's own figure is the bound to expect: `_accumulate` was
25.9% of the thread and `_resolve_mid` 6.7%.

Identity: a differential run (scratchpad `diff_sampler_2a305b44.py`) drove the old and the new
sampler through 72 random scenarios: cadences of 50, 250, and 1,000 ms, gaps of 1 to 400 slots,
random flags, seed states, and missing mids, each with and without store failures on tier 0. The
digest of every emitted row and every live frame was the same in all 72.

### After the review

The code review (`docs/nq-sampler-fold-code-review-2026-10-06.md`, range `d53ac95c..ad37de55`)
found no blocker and no major, and four minors. Its own differential run of 1,500 scenarios with
tier 0 failures, gaps, repeated slots, and backward clock steps found no difference between the
old sampler and the new.

| Finding | What was done | Commit |
|---|---|---|
| F1: no test pinned an upper tier closing on a sample tier 0 gave it directly | A test that holds tier 0's store down from 2950 to 3950; it passes on the old sampler | `10234081` |
| F2: "never loses more" is false on a clock that steps back | The sentence in Design is qualified and the case is described there; no code change | this file |
| F3: the fold needs every period to be a multiple of the first | The constructor refuses any other ladder (red `7a215da0`, green `3452577e`); a test on a `(2, 8)` ladder pins the base period in the fold | `10234081`, `3452577e` |
| F4: `accumulator()`'s docstring was wrong below one second | Reworded | `3452577e` |

Re-run on `3452577e`: `tests/heatmap` 196 passed; 28 mutants, 27 killed, the survivor being the
same cost-only one; the 72-scenario differential again gave the same digests.

Changes to the test plan as it ran: tests 4 and 5 grew two more tier 0 failure cases (a short
second whose tier 0 row fails to store, and a sample repeated after a failed close), and the
mutant list grew from 9 to 25.

## Steps

| # | Step | Verify |
|---|---|---|
| 1 | Characterization tests at 50 ms, on the unchanged code | `PYTHONPATH=src python -m pytest tests/heatmap/test_sampler_tier_fold.py -q` passes |
| 2 | The change to `_accumulate`, `_TierState`, and `_resolve_mid` | `PYTHONPATH=src python -m pytest tests/heatmap -q` passes; `git diff --stat` shows no test file |
| 3 | The mutants | each one fails a named test |
| 4 | The benchmark on the old code and the new | numbers recorded here |
| 5 | Full suite and ruff, then the review | check 4; the report under `docs/` |

### Tests of step 1

All at `interval_ms=50`, through `sample(now_ms, emit=...)`, asserting on decoded emitted rows.

1. Four full seconds with a different size in each (10, 30, 50, 70): the tier 1 row at 4,000 ms
   holds 40, with a source count of 80 and no PARTIAL.
2. A second that loses its last five samples: the tier 1 row is emitted on the first sample of
   the next bucket, with a source count of 75 and PARTIAL.
3. A whole missing last second: the row is emitted on the next sample, with a source count of 60.
4. Tier 0's emit fails on its first two calls: the tier 1 row still has a source count of 80,
   and tier 0's own rows are the ones today's code gives.
5. Tier 1's emit fails through a second that also loses its last sample: the late row for the
   old bucket has a source count of 80 and the right size.
6. A diverged flag, an unconfirmed seed state, and a moved mid in one second each reach the
   tier 1 row.
7. Tier 2 over 16 seconds: a source count of 320 and the mean size.

### Mutants

| # | Mutant | Must fail |
|---|---|---|
| M1 | The totals are handed over again on tier 0's retry | test 4 |
| M2 | The completed second is never folded | test 1 |
| M3 | The moved-past second is never folded | test 2 |
| M4 | A sample tier 0 dropped isn't given to the upper tiers | test 4 |
| M5 | The fold skips the rollover check against the old second's bucket | test 5 |
| M6 | The fold drops the diverged count, the seed states, or the mid | test 6 |
| M7 | The upper tier's per-sample rollover check is removed | test 3 |
| M8 | The totals are taken after tier 0's emit | test 4 |
| M9 | The lazy mid ignores the level fallback | `test_mid_fallback_chain` |
