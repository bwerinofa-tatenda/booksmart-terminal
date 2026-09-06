# DE-59: score the LLM brain against the mech synthesizer, 2026-09-06

Does the reference LLM produce more Brier resolution than the synthesizer, on the cycles where both
ran off identical inputs? This is the question the DeepSeek reintroduction was gated on.

## STATUS

**STATUS:** IN PROGRESS. Operator said "run DE-59, effort now high" on 2026-09-06.
**LAST UPDATED:** 2026-09-06, first pass, at the plan.
**DONE:**
- Nothing committed yet.
**NEXT:** write the red tests for `brain_forecast_vector`, `brain_cell_of` and the pairing filter in
`tests/scripts/test_score_directives.py`, commit them alone, then implement.
**DECIDED:** see section 2. The completion rule is the one real design call and it is taken there.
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
| distinct `brain_primary_p` values | 13, all on a 0.05 grid from 0.40 to 0.80 |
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
`primary_p` is NOT determined by its conviction: NEUTRAL/WAIT alone carries 0.40 through 0.75. So the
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
