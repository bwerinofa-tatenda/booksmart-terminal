# DE-59: score the LLM brain against the mech synthesizer, 2026-09-06

Does the reference LLM produce more Brier resolution than the synthesizer, on the cycles where both
ran off identical inputs? This is the question the DeepSeek reintroduction was gated on.

## STATUS

**STATUS:** CLOSED. Operator said "run DE-59, effort now high" on 2026-09-06; it ran, and the answer
is section 5.
**LAST UPDATED:** 2026-09-06, sixth pass, the record is written and the row is closed.
**DONE:**
- `9b2931e6` the plan.
- `6799a291` red, three failing tests for the cell-key defect of section 4, plus D513.
- Green: `cell_of` carries `primary_p`, `decompose` refuses a mixed cell. 48 cells against 48
  forecasts, identity gap 0.0, reliability identical forwards and reversed. Five mutants, five
  killed. Suite 7,682 passed 1 skipped; ruff clean on both files.
- `589d2499` green on the cell defect.
- Ten red for DE-59: both completion rules, both guards, the rule guard, `brain_cell_of` separating
  two probabilities under one label pair, and the pairing filter.
- `c8f548db` red, ten failing tests for DE-59's own surface.
- Green: the five items of section 3. Nine mutants, eight killed on the first pass; M8 survived,
  earned an arm, and dies on it. Suite 7,699 passed 1 skipped; ruff clean on both files.
- The comparison has run under both distances. The answer is section 5: **no**.
- `3320e08a` green on DE-59. The docstring lost two lines to `comment_budget` on the way in, at 17
  against its cap of 15; nothing else moved and the tests are green either side.
- The record: `docs/de59-brain-vs-mech-2026-09-06.md` with its `!docs/` line, ledger 8.46, D515, and
  the DE-59 row struck through and closed.
**NEXT:** nothing. The task is closed. A re-run needs `mech_shadow` re-enabled first, because the
`mech` era stores no `brain_*` at all, and that puts a paid LLM call back on every hourly brief.
⚠️ **Not an open item, recorded so a resume does not re-chase it: a full-suite run at 07:52 showed
five failures in `tests/scripts/test_tape_coverage.py`. They are NOT from this work.** That file
loads `scripts/tape_coverage.py` by path, the peer session holds it untracked, and it was being
written during the run. In isolation the file passes 7 of 7, and the next full run was **7,699
passed, 1 skipped, 0 failed**, seven tests up from the run that failed, which is the peer committing
mid-run. Two sessions, one working tree.
**DECIDED:** see section 2 for the completion rule and section 4 for the cell key.
**OPEN:** nothing. The operator's word to run it is the only gate and it was given.

**File claim:** this session owns `scripts/score_directives.py` and
`tests/scripts/test_score_directives.py` until this task closes. The operator has told the other
session DE-59 is running here.

## 1. What is measured, and against what

`booksmart_data.staging_mech_directives` carries both engines on one row for the `mech_shadow` era.
Measured 2026-09-06:

| fact | value |
|---|---|
| `mech_shadow` rows | 680, over 2026-07-19 to 2026-08-05 |
| with `brain_bias` | 467 |
| with `brain_primary_p` | 466 |
| `brain_malformed` true | 37 |
| rows with a bias but no probability | 1 |
| distinct `brain_primary_p` values | 13, all on a 0.05 grid from 0.30 to 0.90 |
| tape coverage in the 60-minute forward window | 466 of 466 (ESU6 163, NQU6 160, GCQ6 124, GCZ6 19) |
| `mech` rows carrying any `brain_*` | 0 of 1,753, so no later window can reproduce this |

**Two limits, both of which cut against flattering the LLM, and both are reported rather than
worked around.** The window ends 2026-08-05 while D378's SVI calibration went live 08-25/26, so the
mech side of every pair is the PRE-calibration engine: this answers "did the LLM produce resolution
at all", not "does it beat today's mech". And the 214 shadow rows with no `brain_primary_p` are
reference FAILURES rather than missing data, so excluding them is a non-random exclusion that drops
the LLM's own worst cases. The count goes on its own line in the report.

## 2. The one real design call: the brain publishes no alternatives

**The asymmetry.** Mech publishes a full three-class distribution (`bias`/`primary_p`,
`alt1_bias`/`alt1_p`, `alt2_bias`/`alt2_p`) summing to 0.95. The brain publishes a headline call and
one probability: `brain_bias` and `brain_primary_p`, with no alternatives at all. So the two arms
cannot be scored as like-for-like three-class forecasts without supplying the mass the brain never
published.

**Rejected: score each engine on its own named class as a binary event.** It needs no invention, but
the two engines often name different classes, so the two arms would be scored on different events and
the numbers would not be comparable. That is worse than a stated assumption.

**Taken: complete the brain's vector, and run the comparison under TWO completion rules so the
verdict cannot rest on either one.** This is the discipline the script already applies to the race
distance, where a T3 and an ATR bar disagreeing on the sign of skill makes the result bar-dependent
and the report says so.

- **`equal`**: the remainder is split evenly over the two classes the brain did not name. Maximum
  entropy given what it published, and the primary rule.
- **`neither`**: the remainder goes entirely to NEITHER when the brain named a direction; when it
  named NEUTRAL there is no third option, so it falls back to an even split over UP and DOWN.

**Both rules are given the same 0.95 total mech publishes**, so the unassigned residual is identical
on both arms and cannot contaminate the difference. DE-53 measured that residual as worth +0.0006 to
+0.0014, small but not nothing, and matching it removes the question.

**Cells.** Mech's cell is `(instrument, bias, conviction, alt1_bias)` and its forecast is constant
within it, which is what makes the Murphy decomposition exact rather than binned. The brain's
`primary_p` is NOT determined by its conviction: NEUTRAL/WAIT alone carries 12 distinct values from
0.30 to 0.90 over 372 rows, measured 2026-09-06. So the
brain's cell must carry the probability, `(instrument, brain_bias, brain_conviction, brain_primary_p)`,
or the exact-bin invariant this script states in its own docstring is quietly broken. That is the
reason for the fourth component, and it is not cosmetic.

**Read the held-out column, not the raw skill.** The two arms bin differently, so their in-sample
resolution is not comparable on its face. `leave_one_out` is already in the script and is the honest
comparator.

## 3. Shape of the change

Default output stays byte-identical: the comparison sits behind `--compare-brain`, because DE-54
re-runs this script in four weeks and that run's output has to stay comparable to the first.

1. `DIRECTIVES_SQL` and `Directive` gain the four `brain_*` fields.
2. `brain_forecast_vector(bias, primary_p, rule, total)`.
3. `brain_cell_of(directive)`.
4. A pairing filter: a row scores on both arms or on neither.
5. `compare()` printing both arms side by side over the identical corpus.

Red first, one commit, then green, then a mutation pass at the seam the reader observes.

## 4. A defect in the shipped scorer, found on the way in and fixed here

`score_directives.py`'s own docstring claims "a cell is an exact forecast bin, so the Murphy
decomposition is the quantity and not an estimate". **It is not, and it never was.** Measured
2026-09-06 over all 2,439 stored directives:

| keyed by | distinct |
|---|---:|
| `(instrument, bias, conviction, alt1_bias)`, the shipped cell | 19 |
| the full forecast vector | 48 |
| the shipped cell plus `primary_p` | 48 |

The mechanism is systematic rather than noise. Every violating cell holds exactly **two** forecasts
and they differ by one 0.05 step in `primary_p`: WAIT ships 0.30 or 0.35, WEAK 0.40 or 0.45,
MODERATE 0.55 or 0.60. So conviction names a pair of probabilities, not one.

Two symptoms, both measured on the real corpus at a 60-minute horizon and T3 distance:

- **The identity does not hold.** `brier` 0.680805 against `rel - res + unc` 0.681738, a gap of
  0.000933. 2,310 of the 2,327 scored rows sit in a mixed cell.
- **Reliability is not a function of the data.** `decompose` reads `members[0].forecast` as the
  cell's forecast, so reversing the row order and changing nothing else moves reliability from
  0.028509 to 0.028795, a 1.0% swing.

`brier`, `resolution` and `uncertainty` never read the forecast of a nominated member, so **skill is
unaffected** and DE-52's and DE-54's conclusions do not move. The damage is confined to the `rel`
column and to the exactness claim.

**The fix is the cell key, not the decomposition.** The label quadruple was a proxy for the forecast
and the forecast itself is available, so `cell_of` carries `primary_p` and the measurement above
shows that closes it exactly. `decompose` then refuses a cell holding more than one forecast, which
is what turns the invariant from a belief into something enforced: the next label that stops
determining the forecast fails loudly instead of quietly returning an order-dependent number.

This has to be fixed before DE-59 rather than after, because a comparison of two arms cannot rest on
a decomposition whose reliability depends on the order the rows arrived in.

## 5. The result: no

`PYTHONPATH=src python scripts/score_directives.py --compare-brain`, run 2026-09-06. **433 rows
score on both arms at the T3 distance**, out of 2,439 raced: 1,967 carry no brain forecast at all
and 39 of the remaining 472 have no scorable race. None of the 433 is flagged `brain_malformed`.

| arm | n | cells | brier | rel | res | skill | ceiling | **loo** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| MECH | 433 | 24 | 0.6657 | 0.0566 | 0.0376 | -0.029 | 0.058 | **-0.050** |
| BRAIN `equal` | 433 | 85 | 0.7826 | 0.2662 | 0.1303 | -0.210 | 0.201 | **-0.119** |
| BRAIN `neither` | 433 | 85 | 0.8127 | 0.2963 | 0.1303 | -0.257 | 0.201 | **-0.119** |

**The brain is worse on every measure that survives being held out, on every product, under both
completion rules, and at both race distances.** The ATR arm agrees on direction with a much smaller
sample: 104 paired rows, mech `loo` -0.010 against the brain's -0.175 under both rules. Per product
at T3 the mech `loo` runs -0.061 ES, -0.062 GCQ6, -0.029 GCZ6 and -0.070 NQ, against the brain's
-0.132, -0.183, -0.422 and -0.068; NQ is the single group where the brain is ahead, by 0.002, on
152 rows.

**The one number that reads the other way is in-sample resolution, and it is an artefact.** The
brain's 0.1303 is 3.5 times mech's 0.0376, which taken alone says the LLM separates outcomes better.
It does not: the brain's forecasts fall into **85 cells** against mech's **24** over the identical
433 rows, and resolution rises mechanically with bin count. `leave_one_out` is what prices that, and
held out the brain loses more than twice as much skill as mech. This is why the `cells` column is
printed next to `res` rather than left for the reader to derive.

**Neither engine beats climatology.** Both `loo` figures are negative, so the honest reading is not
that the synthesizer is good; it is that the LLM is worse than something that is itself worse than
the base rate. DE-52's finding stands and this does not soften it.

**Three limits, and all three cut toward flattering the LLM rather than away from it.** The window
ends 2026-08-05, so the mech side of every pair is the pre-D378 engine and this answers "did the
reference call produce resolution at all", not "does it beat today's mech". The 214 shadow rows
carrying no `brain_primary_p` are reference *failures*, so excluding them drops the LLM's own worst
cases. And GCZ6 has 17 paired rows, which is too few to read on its own and is left in the table
only because dropping a group after seeing its number is worse.

**What this closes.** The DeepSeek reintroduction was gated on the reference call showing resolution
the synthesizer does not have. It does not have it. No further LLM work is justified by this
measurement, and the `mech` era carries no `brain_*` at all, so no later window can reproduce the
comparison without re-enabling `mech_shadow` first.
