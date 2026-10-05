# Review: volume profile upgrade, layers 1 and 2

## STATUS

- **STATUS:** complete
- **LAST UPDATED:** 2026-10-05T06:16:56Z
- **TOOLS:** `Bash` and `PowerShell` both live (`git rev-parse HEAD` printed `3b514c8d9cc6f6c4f5b6fcc43af611aa3762e580` in `bs-vp-verify`, at the start and after the last mutant)
- **RANGE:** `102db4a3..3b514c8d`, 50 commits on `vp-upgrade`, read and mutated in `C:\Users\Tatenda Bwerinofa\Projects\bs-vp-verify`
- **BRIEF:** `tasks/vp-upgrade-l2-review-brief-2026-10-05.md`
- **WORKTREE:** `git -C bs-vp-verify status --short --untracked-files=no` printed nothing at 06:16:56Z. Nothing was edited in `bs-vp-upgrade`.
- **HOLD:** pytest and ruff were held from 06:07Z to the coordinator's all-clear (deploy ended 06:09:41Z). The script mutants ran after it, one test file per run.
- **DONE:** item 1 (differential run, 10 mutants applied); items 2, 3, 4 read in full; 12 script mutants applied; ruff clean on the eight files; baseline `116 passed`
- **NEXT:** none. The caller batches the findings into one fix brief.
- **QUEUED MUTANTS:** none left

All `file:line` citations are against `3b514c8d`. Round one of two (D564).

## Summary

| Rank | # | Finding | Evidence |
| --- | --- | --- | --- |
| blocker | | none for the merge: the live path is unchanged | differential run, applied |
| major | M1 | No test pins the tracker's default count rule | mutant A1 applied, survived 343 tests |
| major | M2 | The bar tier's agreement figure can't see the gate or the volume it claims to check | analytic, plus the test that pins the ungated shape |
| major | M3 | With no contract filter the race series pools every contract of a product; the bar re-score and gold's fit and holdout run that way | mutant S8 applied, survived; the data half is one query, not run |
| major | M4 | `prior_extremes` "fails" on a cell the fit never chose | `fit.json` and `holdout.md`, read |
| major | M5 | Neither refusal (I16, I17) and none of the holdout's wiring has a test | mutants S1, S2, S9, S10, S19 applied, all survived |
| minor | m1 to m9 | listed below | mixed, labelled at each |

**The bar phase is running as this is written. M2 and M3 are about its output**: read `bar-tier.md` with them in hand before the figures go anywhere.

## Item 1: the merge changes no live behaviour

**The claim holds.** Evidence, all executed:

- `git diff --name-only 102db4a3 3b514c8d -- src config skills alembic frontend services scripts Dockerfile` lists four files: the script, `acceptance.py`, and the two new `research/` modules. `tracker.py`, `config.py`, `config/` and `products/` are untouched.
- The one live construction site, `tracker.py:91`, passes no `count_rule` (Grep over `*.py`). Nothing under `src/` outside `research/` imports the new modules.
- **Differential run (applied).** `acceptance.py` at `102db4a3` and at `3b514c8d`, both on the default rule, were fed the same 1,200 random tapes (late prints, resets, a value area that goes away and moves, zero and negative volumes, prints exactly on both edges) at three gate settings including the shipped 2 closes and 150 contracts. Output: `tapes=1200 events_published_by_old=41720 tapes_where_new_differs=0`.

### Mutants on `acceptance.py`, all applied in `bs-vp-verify` and reverted

| # | Mutant | Result | Killed by |
| --- | --- | --- | --- |
| A1 | default `count_rule` `"minute"` to `"beyond"` (line 41) | **SURVIVED**, 8 files, `343 passed` | nothing |
| A2 | `p > edge` to `p >= edge` (line 187) | killed | `test_beyond_excludes_a_print_at_the_edge` |
| A3 | `p < edge` to `p <= edge` (line 188) | **SURVIVED** | nothing |
| A4 | `_counted_volume(side, self._edge)` to `(side, edge)` (line 165) | killed | `test_beyond_measures_from_the_anchored_edge` |
| A5 | drop `_minute_prices.clear()` at the minute rollover (line 89) | killed | 7 tests |
| A6 | drop `_minute_prices.clear()` in `reset_session` (line 107) | killed | `test_beyond_forgets_the_open_minute_on_reset` |
| A7 | swap the sides in `_counted_volume` (line 186) | killed | 7 tests |
| A8 | delete the `minute` branch of `_counted_volume` (lines 184-185) | killed | 10 or more pre-existing tests |
| A10 | delete the `COUNT_RULES` check (lines 43-44) | killed | `test_unknown_count_rule_is_refused` |
| A11 | per-price tally takes the unclamped volume (line 100) | survived | not a finding: no feed sends a negative volume |

### M1 (major). No test pins the default count rule, which is the whole of the inertness claim

`acceptance.py:41`. A1 (applied) survives `tests/test_value_area_acceptance.py`,
`tests/episodes/test_break_accept.py`, `tests/episodes/test_episode_runner.py`,
`tests/indicators/test_volume_profile_tracker.py`, `tests/indicators/test_value_reject.py`,
`tests/ai/test_context_engine_excursion_onset.py`, `tests/episodes/test_level_resolution.py` and
`tests/research/test_acceptance_replay.py`: `343 passed`.

Why: the S2 commit made `_Harness` pass `count_rule=count_rule` explicitly
(`tests/test_value_area_acceptance.py:92`), so the 24 older tests stopped exercising the tracker's
own default. The two paths that still use it (`test_it_is_wired_into_the_volume_profile_tracker`,
`tests/episodes/test_break_accept.py:560`) feed no minute with prints on both sides of the edge.

Cost: nothing today. The cost is the next edit: the live site gets its rule from this default
alone, layer 3 is planned to touch exactly this, and a changed default moves every product's
acceptance volume, and so which `BREAK_ACCEPT` episodes open, with the suite green.

Fix: one test through `VolumeProfileTracker` (or the tracker with no `count_rule`) with an
outside-closing minute that has volume on both sides, asserting `volume_outside` is the whole minute.

## Item 3: the bar phase

Read in full: `_phase_bar`, `_rescore`, `_run_keys`, `_coverage`, `_bar_replay`,
`assemble_bar_sessions`, `prints_from_bar`, and `replay` as the bar tier drives it. **I found nothing
that crashes it by reading.**

### M2 (major). The agreement figure can't see what I21 asks it to measure

`scripts/replay_value_area_acceptance.py:1404-1412` and `:1474-1483`. I21 gates the re-score on the
bar tier's "agreement with the exact tier at 2 and 150", and the report line says "runs at 2 closes
and 150 contracts". `_run_keys` applies no gate: it keys every run on (kind, rule, side, first-close
minute). Three consequences, all analytic:

1. **The gate isn't in the key.** A one-close, 100-contract run is a key.
   `test_a_verdict_kind_keys_only_the_runs_it_scores` (test file `:424-431`) pins exactly that: its
   expected set holds the run at minute 6, which never reaches two closes.
2. **`rule` in the key is decoration.** `segment_runs` cuts the same runs under both rules; only the
   counted volume differs. So each kind's keys are counted twice, and the `beyond` volume, the thing
   `prints_from_bar`'s even spread approximates worst, is not compared at all.
3. **It's recall only**: `shared / len(exact_keys)` (`:1476`). A bar tier that opens twice as many
   runs still scores 1.0.

So a product can clear 0.90 on where runs start while its acceptances at 2 and 150 differ, and it
is then re-scored and reported. I think the code is the defect, not the plan: the plan's leg text
("the share of runs at 2 and 150") only makes sense as accepted runs.

Fix: key on `accepted_at(run, ARM_CLOSES, ARM_FLOOR)` and its accepting minute, per rule, and print
both directions (shared over exact, shared over bar).

### M3 (major). With `contract=None` the race series pools every contract of the product

`:527-537` (`_race_series`), reached with `None` from `_rescore` (`:1433`), and from gold's fit and
holdout because `FIT_CONTRACT["GC"]` and `HOLDOUT_CONTRACT["GC"]` are `None` (`:97-98`).
`load_bars` (`scripts/replay_ledger.py:131`) returns every instrument since the window start, and
`_race_series` concatenates them and sorts by time only. The judged minutes come from one
instrument a day (`_busiest_by_day`), but each is raced against all of them.

Where two contracts of a product have bars in the same hour, `forward_window` takes its reference
from whichever bar sorts last and its window holds both contracts' highs and lows. Contract spreads
are far wider than the race distance (ES roughly 50 points against 5.375, gold tens of dollars
against 6.1), so such a race is decided at once, by the spread.

- **Mutant S8 (applied): `_on_contract` returns `True` always. Survived, `28 passed`.** Nothing
  tests the contract filter that keeps ES and NQ clean in the fit and the holdout either.
- **Not measured, and it decides the size of this:** whether `public.minute_bars` holds two
  contracts of one product in the same minutes inside the windows. The table's key is
  `(timestamp, instrument)` (`src/booksmart/feeds/bars/repository.py:54-55`), so it can. I was
  barred from the database. The query:
  `select left(instrument,2), min(timestamp), max(timestamp), count(*) from (select timestamp, left(instrument,2) as p, count(distinct instrument) from public.minute_bars where timestamp >= '2026-06-30T21:00Z' group by 1,2 having count(distinct instrument) > 1) x join public.minute_bars b using (timestamp) where left(b.instrument,2) = x.p group by 1;`
  Zero rows means the re-score races are clean except at each roll's seam. Any rows inside
  2026-09-01 to 2026-10-04 for GC mean gold's fit and holdout tallies are touched too.
- `_coverage` (`:1415-1419`) has the same shape: it counts rows over all contracts, so a day with
  two contracts' bars reads as up to twice its minutes.

Fix: race each session's minutes against that session's own instrument, and count coverage per
kept instrument.

### Smaller points on the bar phase (minor, analytic)

- **m1.** `_phase_bar` gathers fitted cells from every kind into one list (`:1488-1494`) and
  `_rescore` scores each on every kind of the same rule (`:1435-1444`). The table shows gold's
  `session` cell scored on `prior_va` with nothing saying which kind it was fitted for. The one
  test (`:458`) pins the rule and not the kind. Fix: carry the kind with the cell.
- **m2.** A cross-check failure in `_rescore` exits before `_write`, so the coverage and agreement
  already computed are lost. One product per run limits this.

## Item 2: the numbers the decision row carries

Checked and fine, by reading: `product_verdict` and `kind_verdict` are I15's rule
(`acceptance_scoring.py:218-233`); the verdict cell is the `beyond`, absolute one
(`:1109`, `:1163`); the holdout scores CME days from 2026-09-18 only (`:1172-1178`);
`holdout.md` names `720eccee`, which is the commit of `fit.json`; the parity counts add up
(GC 665 - 42 = 623, ES 549 - 78 = 471, NQ 533 - 201 = 332; recall and precision recompute from the
printed counts) and the span rule in `overflow_spans` is D626's.

### M4 (major). `prior_extremes` fails on a cell the fit never chose

`:733-735` (`_held_cell`) falls back to 2 closes and 150 contracts when `fit.json` holds `null`.
`fit.json` holds `null` for `prior_extremes|beyond|absolute` on all three products and for
`prior_va|beyond|absolute` on ES (lines 1372-1379, 2852, 4397). I15 says the verdict "uses its
fitted `beyond`, absolute-floor cell" and names no fallback. The plan's STATUS records the fallback,
then states the result as "every kind fails on the fitted `beyond` absolute cell".

What this changes: `prior_extremes` reads `fail` only because gold fails at 2 and 150 on `beyond`
(32/65 against 14/27), where no product has a fitted cell at all. Read strictly, I15 gives that
kind no verdict, which is `insufficient`, not `fail`. ES's `prior_va` pass is on the same footing.
`holdout.md` prints these cells under the column "fitted beyond cell". `session` and `prior_va`
fail either way, on fitted cells (GC, and all three for `session`).

The plan is the gap here, and the report's label is the defect. Fix: the `Dnnn` row says which
verdicts were scored at 2 and 150 for want of a fitted cell, and the column reads
"2/150, no fitted cell" on those rows. Whether `prior_extremes` is `fail` or `insufficient` is the
operator's reading of I15.

### M5 (major). The two refusals and the holdout's wiring have no test

All applied, each against `tests/scripts/test_replay_value_area_acceptance.py`, all `28 passed`:

| # | Mutant | Line | Result |
| --- | --- | --- | --- |
| S1 | `_fit_commit` returns the sha without the `git diff --quiet` check | 1008 | **SURVIVED** |
| S19 | the holdout runs when `_fit_commit` is `None` | 1201 | **SURVIVED** |
| S2 | the fit runs without `PARITY: PASS` | 972 | **SURVIVED** |
| S9 | the holdout scores the prior day as well as the held-out days | 1174 | **SURVIVED** |
| S10 | the verdict reads the share cell instead of the absolute one | 1109 | **SURVIVED** |

By reading, all five lines are right today, so no number already recorded is wrong because of
this. But the script's docstring calls these refusals "I16 and I17, not politeness", contract
check 8 rests on `_fit_commit`, and any later edit to them goes green. The plan asked for tests of
the pure helpers only, so this is a gap in the plan that the code inherited. Fix: `_fit_commit`
with `_git` stubbed (no log, dirty diff, clean), `main` on `fit` with a `parity.md` ending `FAIL`,
and one `_holdout_product` test over a two-day result.

### Minor, item 2

- **m3. `_fit_commit` and the reader can look at different files** (`:1004-1008`, `:1207`). Git
  runs with `cwd=ROOT_DIR` on the relative `--out` path; the script reads it relative to the
  process's directory. Run from another checkout (this repo has three), the guard can pass on one
  `fit.json` while the holdout reads another. Analytic. Fix: resolve `out` before both.
- **m4. A tie prints "beyond wins"** (`:1076-1089`). `holdout.md:350-351` shows it: ES
  `prior_extremes`, 0.008 against 0.008. Fix: a third label for a tie.
- **m5. The replacement rows don't compute I15's conjunction** (`:1040-1050`). I15 wants a fitted
  cell to beat both arm 0 and the kind's `beyond` at 2 and 150; each row compares against the same
  rule's 2 and 150 only, and "replaces" also prints for a cell whose spread is negative. I checked
  every "replaces" row in the committed `holdout.md` against both spreads and none contradicts
  I15, so this is the code, not the report.
- **m6. A one-product holdout prints a kind verdict from one product** (`:1219-1228`).
  `--product GC` can print `pass` where I15 needs all three. The committed run used all three.
- **m7. The first held-out day of ES and NQ takes its prior levels from a session I10 would not
  have kept** (`:1169-1170`, `:460-462`). The holdout filters to Z6 before the busiest-contract
  rule, so 2026-09-17's thin Z6 tape (ES 1,859 contracts that UTC day, premise 10) becomes the
  prior session of 2026-09-18. Under I10 the day after a switch runs with no prior levels. It
  touches one of eleven scored days, for `prior_va` and `prior_extremes` on ES and NQ. Analytic.
- **m8. `_parity_precision` counts a duplicated key as wrong twice** (`:803-804`): `missed` is a
  set, so a key replayed twice and matched once marks both copies. It can only lower precision.

## Item 4: what stands at a WAIT

**Holds, as the DECIDED of 05:35Z reads I20.** `_standing` (`:1292-1308`) and `_wait_session`
(`:1283-1289`), mutants applied:

| # | Mutant | Result | Killed by |
| --- | --- | --- | --- |
| S3 | accepting minute not read one minute on | killed | `test_an_acceptance_stands_from_its_accepting_close_to_the_close_that_ends_it` |
| S4 | ending minute not read one minute on | killed | the same, and one more |
| S5 | a run stands across sessions | killed | `test_a_run_left_open_at_its_session_end_stands_only_inside_that_session` |
| S6 | `_wait_session` ignores the contract | killed | `test_a_wait_whose_contract_day_was_not_replayed_counts_nothing` |
| S18 | `_kind_runs` keeps a fixed level's inward side | killed | two tests |
| S11 | a target at the stop's own timestamp counts as hit (`:1255`) | **SURVIVED** | nothing |

- **m9.** S11: `_target_one`'s strict `<` (I19's rule) has no test. No signal lies within 30
  minutes of a WAIT today, so no printed number depends on it.
- **A number to word carefully, not a defect.** One WAIT sits on the boundary the DECIDED note
  describes: `r8-overlap.md:331-332`, the WAIT at 2026-09-11T07:00:00.418Z counts a `prior_va`
  acceptance whose accepting minute is 06:59. Live, that close is known only when the first print
  of 07:00 arrives (premise 33), so "stands at 11 of 17" for `prior_va` is 10 if that print came
  after 418 ms.
- The test for the signals join asserts on the SQL text (`:514-518`). It fails on a reformat and
  passes on a left join with a filter on the joined table. Taste; the behaviour test below it
  (`:521`) is the one that matters.

## Refuted suspicions

- **The bar phase crashing on `int(row["volume"])`** (`:220`), the first place a bar's volume is
  parsed. `minute_bars.volume` is `BigInteger` (`repository.py:61`), so the CSV value is an integer.
- **`.env` or host settings re-tiering the replay.** `_refuses` runs before anything else in
  `main`, and its test stubs `subprocess.run` to prove nothing ran.
- **The overflow exclusion picking spans by whether keys matched.** It reads the counter only, and
  the stored span for precision is taken before the filter on purpose (`:427`).
- **A standing run leaking past its session through `ended_at is None`.** The session filter
  precedes it and S5 is killed.

## Not asked for

Nothing material. `_table`'s `lines or [...]` fallback (`:606`) can't be reached, since the header
rows are always there.

## Gates

- Baseline, four files: `116 passed in 6.26s` (run once).
- `python -m ruff check --no-cache` on the eight files: `All checks passed!`, exit 0.
- `--help` was not run; the test files import the script, which covers its import path.
