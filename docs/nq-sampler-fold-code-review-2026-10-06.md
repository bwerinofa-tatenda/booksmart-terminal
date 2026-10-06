# Review: the sampler's tier fold (D638)

```
STATUS: complete
LAST UPDATED: 2026-10-06T11:08:03Z
TOOLS: Bash DEAD (ENAMETOOLONG on spawn, first call). PowerShell live throughout:
       `git rev-parse HEAD` printed ad37de55227e3dafae70b1e7af6220f7fcce9a28 at the start and at the end.
       Every claim below was executed unless it carries the word "analytic".
RANGE: d53ac95c..ad37de55 (four commits), worktree D:\bs-worktrees\bs-nq-sampler, branch nq-sampler-fold
DONE: plan and contract read; diff read; both test files run (90 passed); differential old against new
      (reviewer's own harness, 1,500 + 1,500 + 300 scenarios); 21 reviewer mutants applied and reverted;
      worktree restored (`git status --short` prints only `?? review-report.md`, `git diff --stat` empty)
NEXT: nothing. The dispatching session files this report.
```

Line citations are against `ad37de55`. "Old" is `d53ac95c:src/booksmart/heatmap/sampler.py`.

## Verdict

No blocker and no major. **The claim holds where the brief states it**: on tier 0 failures, gaps,
repeated slots, a clock that steps back, and every cadence tried, the new sampler's rows, live
frames, and raised slots are the same as the old one's, sample for sample.

Four minor findings. Two matter before the merge is called done: one guard no test pins (F1), and
one sentence in the plan that is false when the clock steps back (F2).

## What I ran

| Instrument | Result |
|---|---|
| `pytest tests/heatmap/test_sampler.py tests/heatmap/test_sampler_tier_fold.py -q -p no:cacheprovider` | `90 passed in 0.48s` |
| Differential, tier 0 failures only, clocks with gaps, repeats and backward steps | `ARM1 scenarios=1500 differing=0`, over 583,891 tier 0 rows, 277,032 tier 1, 118,468 tier 2, 53,887 tier 3, 25,359 tier 4, and 526,702 raised slots |
| Same, where only ONE of tier 0's two emits in a sample fails | `ARM1 scenarios=300 differing=0` |
| Same, monotone clocks, upper tier failures added | `ARM2 scenarios=1500 tier0-or-live-differ=0 rows-where-new-has-fewer-sources=0 rows-only-new=178 rows-only-old=0` |
| Same, clocks that step back, upper tier failures added | `ARM2 scenarios=400 tier0-or-live-differ=15 rows-where-new-has-fewer-sources=6` (F2) |
| 21 mutants on `sampler.py`, each applied, run, and reverted | 18 killed, 3 survived (F1, F3, and the survivor already reported) |

The differential is mine, not the implementer's: it loads the old module from `git show d53ac95c`
and compares every event (row bytes, close stamp, tier, the sample that emitted it, the live frame,
and whether the slot raised). Cadences 20, 50, 100, 200, 250, 500 and 1,000 ms; gaps from one slot
to 1,100 s, with jumps aimed at every tier's boundary; random levels, missing and one-sided BBOs,
seed states, flags; tier 0 failures in bursts of 1 to 45 slots. Scripts are in the session
scratchpad (`rev_fold_diff.py`, `rev_fold_min.py`, `rev_fold_mut.py`, `rev_fold_extra.py`,
`rev_fold_m25.py`).

## Findings

### F1 (minor, test gap on a data-integrity path). No test pins an upper tier closing on a sample tier 0 gave it directly

`sampler.py:531`. Mutant applied: `if self._closes(now_ms, period):` becomes
`if completed is not None and self._closes(now_ms, period):`.

```
m25 upper tier closes only on a sample that completed a tier-0 second: SURVIVED | 90 passed in 0.43s
```

It is not an equivalent mutant. My differential sees it (`ARM1 scenarios=150 differing=6`), and so
does this sequence at 50 ms: tier 0's emit fails on every call from 2950 to 3950 inclusive, samples
run 0 to 4050 with no gap.

```
new       tier-1 rows (sample ms, close ms, sources): [(3950, 4000, 80)]
new + m25 tier-1 rows (sample ms, close ms, sources): [(4000, 4000, 80)]
```

Old code gives the first line too. Under the mutant the tier 1 row leaves one sample late, and is
lost if no later sample comes. The product code is right; the guard is unpinned. Every existing
tier 0 failure test either ends its failure before a tier 1 close, or fails exactly at the close
(where `completed` is set, so the mutant doesn't bite).

Fix, one line: add that sequence to `test_sampler_tier_fold.py` and assert
`rows.tier(1) == [(3950, 4000, 80, False, 10)]`. It passes on the old sampler too, so it fits the
plan's check 1.

This is a second survivor beside the one the plan reports. The plan's "25 mutants, 24 killed"
is true of its own list; the list did not have this one.

### F2 (minor). With an upper tier failing to store AND a clock that steps back, the new code raises on a slot the old code didn't, and drops a source the old code kept

The plan says of the accepted difference: "The tier never loses more than it does today"
(`tasks/nq-headroom-2026-10-06.md`, "The tier fold", last paragraph). That is true on a monotone
clock (1,500 scenarios, zero rows with fewer sources) and false on one that steps back. I think the
plan's sentence is the defect, not the code, but the caller should decide.

Shortest failing sequence, found by search, at 500 ms, tier 1's emit failing on all three samples:

| Sample | Old | New |
|---|---|---|
| 3000 | tier 1 opens bucket 0, one source | the same sources, held in tier 0 |
| 4000 | tier 1 rollover emit fails, slot raises, sample dropped | fold of second 3, then rollover emit fails, slot raises |
| 2500 (clock back) | bucket 0 is tier 1's open bucket: sample added, **no emit, no raise** | tier 0 moves past second 4, so `sampler.py:520` rolls tier 1 toward bucket 1, that emit fails, **the slot raises**, and both `moved_past` and `completed` (the 2500 sample) are lost |

```
shortest NEW-RAISES-WHERE-OLD-DOES-NOT: ([(3000, True), (4000, True), (2500, True)], [1], [1, 2])
shortest NEW-STORES-FEWER-SOURCES: ([(3000, True), (4000, True), (2500, True)], {4000: 2}, {4000: 1}, [1], [1, 2])
mode: monotone ... None / None
```

What it costs: in `run()` a raising `sample()` skips `live(frame)`, so that slot's live frame is
not sent, `failed_slots` counts one more, and the tier's row is short by the sources of one tier 0
second. It needs two rare things together: a persistent store failure on an upper tier, and
`run()` re-anchoring backward (wall clock stepped back by 2 s or more, `sampler.py:313`) across
that tier's bucket boundary. Tier 0's rows were the same in all 15 differing scenarios; only the
live frame and the raise differed.

Cause: the first `_roll` at `sampler.py:520` attempts a pending emit that the old code had no
reason to attempt on that sample. Analytic: I see no cheap code change that removes it without
giving up the rollover check mutant m07 shows is needed. The cheap fix is the plan's sentence:
"on a clock that doesn't step back".

### F3 (minor, latent). The fold needs every upper period to be a multiple of `tiers[0]`, and nothing says so

`sampler.py:522`, `moved_past.bucket * base_period // period`. A tier 0 bucket is folded whole into
one upper bucket, so an upper period that tier 0's period doesn't divide gets samples in the wrong
bucket. The old code had no such condition.

```
tiers=(1, 4, 16, 64, 256): scenarios=60 differing=0
tiers=(2, 8, 32): scenarios=60 differing=0
tiers=(4, 16): scenarios=60 differing=0
tiers=(2, 3): scenarios=60 differing=60
tiers=(1, 3, 5): scenarios=60 differing=0
```

Not reachable today: the only `tiers=` caller outside the constructor is
`tasks/heatmap-oa-paired-probe-2026-09-13.py:106` with `tiers=(1,)`, which agrees with the plan's
P15 for `src`, `tests` and `scripts`. Two readings, both cheap: guard it in `__init__` beside the
interval check, or drop `base_period` and write 1 (mutant m32, which removes `* base_period`,
survives because no test uses another ladder). The `base_period` generality is code nobody asked
for and nothing exercises; I'd take the guard only if a second ladder is expected. Matter of taste.

### F4 (minor, doc). `accumulator()` no longer means what its docstring says below one second

`sampler.py:210`: "The open bucket's accumulated sizes for one tier above 0". At 50 ms an upper
tier's dict now lags by the samples tier 0 still holds. Analytic for impact: the only callers are
`tests/heatmap/test_sampler.py:532`, `:534`, `:571`, all at 1,000 ms where nothing changed. No
product code reads it.

## The brief's five questions

1. **Handed up twice, or not at all.** Refuted. `reset` is called at two sites and `hand_up` or an
   earlier hand precedes both; the mark clears only in `reset`. Mutants m01 and m02 (hand again)
   and m05 and m06 (hand after the emit) are all killed, and the differential agrees over 526,702
   raised slots, including the case where tier 0's rollover emit succeeds and its close emit fails
   in the same sample.
2. **`hand_up` copies references.** Refuted. `moved_past` and `completed` are locals read inside
   the same `_accumulate` call. The one later write to a shared dict is `base.add` on a handed-up
   bucket (`sampler.py:501`), after every reader has finished; the repeated-slot test and the
   differential's repeated slots cover it.
3. **A moved-past second older or newer than the tier's open bucket.** On a monotone clock the
   tier's bucket can't be newer, and an older one is the pending row the old code also retried.
   On a clock that steps back it can be newer, and that is F2. With tier 0 failures only, both
   directions match the old code.
4. **`direct`: twice, or never.** Refuted. `direct` is true exactly when tier 0 raised before its
   add or added into a handed-up bucket, and in both cases `completed` is `None`. m03 and m04 are
   killed. What the tests miss on this path is the close that follows a direct sample: F1.
5. **Do the new tests fail for the stated reason.** Yes: each of the 12 kills at least one of my
   mutants, and they assert on decoded rows, never on private state. Unpinned: F1; the fold itself
   (the reported survivor, m17, confirmed: `SURVIVED | 90 passed`), which only the benchmark sees;
   and the new behaviour inside the accepted difference (an upper tier keeping samples the old code
   dropped while its own emit failed), which no test can pin while the tests must also pass on the
   old sampler.

## Mutants applied (all reverted)

| Mutant | Result | First killer |
|---|---|---|
| m01 rollover hands up again on a retry | killed | `test_tier_one_keeps_every_source_while_tier_zero_fails_twice` |
| m02 close hands up again | killed | `test_a_sample_repeated_after_tier_zeros_failed_close_counts_once` |
| m03 sample into a handed-up bucket not given directly | killed | the same |
| m04 sample tier 0 dropped not given directly | killed | `..._fails_twice` |
| m05 close: totals taken after the emit | killed | `test_tier_one_closes_once_and_whole_when_tier_zero_fails_at_that_close` |
| m06 rollover: totals taken after the emit | killed | `test_tier_one_keeps_a_short_second_whose_tier_zero_row_fails_to_store` |
| m07 fold skips its own rollover check | killed | `test_a_late_tier_one_row_holds_its_own_bucket_and_nothing_after_it` |
| m08 fold rolls to the current bucket | killed | `test_a_bucket_whose_last_second_runs_short_is_emitted_by_the_next_sample` |
| m09 absorb lets a missing mid erase the mid | killed | `test_a_second_with_no_mid_does_not_erase_the_buckets_mid` |
| m10, m11, m12 absorb drops flags, diverged count, seed states | killed | `test_a_seconds_flags_seed_state_and_mid_reach_the_tier_one_row` and the 1 Hz tests |
| m14 moved-past second folded after the roll | killed | `..._runs_short_...` |
| m15 lazy mid ignores the level fallback | killed | `test_mid_fallback_chain` |
| m17 reset keeps the handed-up mark | **survived** | cost only, as the plan says |
| m24 per-sample rollover check removed | killed | `test_a_bucket_missing_its_whole_last_second_is_emitted_by_the_next_sample` |
| m25 upper tier closes only when a second completed | **survived** | F1 |
| m29 completed second folded before the roll | killed | 31 tests |
| m30 direct sample added before the fold | killed | `..._short_second_whose_tier_zero_row_fails_to_store` |
| m31 hand_up drops the mid | killed | 14 tests |
| m32 `* base_period` removed | **survived** | equivalent on the production ladder; F3 |

## Checked and fine

- **Plan against diff.** Deliverables 1 to 3 are in the range and match the plan's order of work.
  `git diff --stat d53ac95c..ad37de55` names `sampler.py` and the new test file only, so no existing
  test was edited and `main.py` is untouched, as the anti-goals require.
- **The lazy mid** is a pure move of two list builds into the branch that reads them.
- **Deliverable 4 (benchmark)** is recorded in the plan on `main` (`9f21d681`), outside this range.
  I did not re-run it. Its own caveat, that a stub book overstates the share saved, is the right one.
- **`test_a_seconds_flags...` asserts `frame[37] == 3`**, a raw byte offset. It mirrors the frame
  layout, but the layout is the stored contract. Taste; I would leave it.
