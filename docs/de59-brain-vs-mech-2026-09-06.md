# DE-59: the LLM brain scored against the mech synthesizer

**Run 2026-09-06.** `PYTHONPATH=src python scripts/score_directives.py --compare-brain`, at commit
`3320e08a`.

**The question.** Does the reference LLM call produce more Brier resolution than the mech
synthesizer, on the cycles where both ran off identical inputs? This is what the DeepSeek
reintroduction was gated on.

**The answer is no.** The brain is worse on every measure that survives being held out, on every
product, under both completion rules, and at both race distances. The one number that reads the
other way is in-sample resolution, and it is a bin-count artefact.

---

## 1. The corpus, and why no later window can reproduce it

`booksmart_data.staging_mech_directives` carries both engines on one row while
`AI_BRIEF_MODE=mech_shadow`: the synthesizer is canonical and one reference brain call fires
alongside it, persisting `brain_regime`, `brain_bias`, `brain_conviction` and `brain_primary_p` on
the same row as the mech directive. That is a concurrent control, and it exists only for that era.

| fact | value |
|---|---|
| `mech_shadow` rows | 680, over 2026-07-19 to 2026-08-05 |
| with `brain_bias` | 467 |
| with `brain_primary_p` | 466 |
| `brain_malformed` true | 37 |
| rows with a bias but no probability | 1 |
| distinct `brain_primary_p` values | 13, all on a 0.05 grid from 0.30 to 0.90 |
| `mech`-mode rows carrying any `brain_*` | 0 of 1,753 |

The last row is the one to carry forward: since 2026-08-05 no reference call fires at all, so this
comparison cannot be re-run on newer data without re-enabling `mech_shadow` first.

## 2. The design call: the brain publishes no alternatives

Mech publishes a full three-class distribution (`bias`/`primary_p`, `alt1_bias`/`alt1_p`,
`alt2_bias`/`alt2_p`) summing to 0.95. The brain publishes a headline call and one probability, and
nothing else. The two arms cannot be scored as like-for-like three-class forecasts without supplying
mass the brain never published.

**Rejected: score each engine on its own named class as a binary event.** It invents nothing, but
the two engines often name different classes, so the arms would be scored on different events and
the numbers would not be comparable. A stated assumption is better than an incomparable number.

**Taken: complete the brain's vector, under two rules, so the verdict cannot rest on either one.**

- **`equal`** splits the remainder evenly over the two classes the brain did not name. Maximum
  entropy given what it published, and the primary rule.
- **`neither`** gives the remainder to NEITHER when the brain named a direction, falling back to an
  even UP/DOWN split when it named NEUTRAL and there is no third option.

Both rules are given mech's own 0.95 total, so the unassigned residual DE-53 measured at +0.0006 to
+0.0014 is identical on both arms and cannot contaminate the difference between them.

**Cells.** `brain_primary_p` is not determined by `brain_conviction`: NEUTRAL/WAIT alone spans 0.30
to 0.90 over 372 rows. So the brain's cell is `(instrument, brain_bias, brain_conviction,
brain_primary_p)`. Without the fourth component the exact-bin invariant the script states in its own
docstring is quietly broken, which is the same defect D513 fixed on the mech side.

## 3. The result

**433 rows score on both arms at the T3 distance**, out of 2,439 raced. 1,967 carry no brain
forecast at all, and 39 of the remaining 472 have no scorable race. None of the 433 is flagged
`brain_malformed`.

```
arm      group       n    cells  brier   rel     res     skill   ceiling  loo
-------  ----------  ---  -----  ------  ------  ------  ------  -------  ------
MECH     ALL         433  24     0.6657  0.0566  0.0376  -0.029  0.058    -0.050
MECH     ESU6:CME    156  7      0.6765  0.0719  0.0226  -0.079  0.036    -0.061
MECH     GCQ6:COMEX  108  9      0.6556  0.0406  0.0495   0.013  0.075    -0.062
MECH     GCZ6:COMEX  17   2      0.6654  0.1321  0.0618  -0.118  0.104    -0.029
MECH     NQU6:CME    152  6      0.6617  0.0438  0.0182  -0.040  0.029    -0.070
equal    ALL         433  85     0.7826  0.2662  0.1303  -0.210  0.201    -0.119
equal    ESU6:CME    156  27     0.8163  0.2892  0.1001  -0.302  0.160    -0.132
equal    GCQ6:COMEX  108  24     0.7349  0.2050  0.1347  -0.106  0.203    -0.183
equal    GCZ6:COMEX  17   9      0.6768  0.4062  0.3246  -0.137  0.545    -0.422
equal    NQU6:CME    152  25     0.7938  0.2704  0.1128  -0.248  0.177    -0.068
neither  ALL         433  85     0.8127  0.2963  0.1303  -0.257  0.201    -0.119
neither  ESU6:CME    156  27     0.8614  0.3343  0.1001  -0.373  0.160    -0.132
neither  GCQ6:COMEX  108  24     0.7474  0.2175  0.1347  -0.125  0.203    -0.183
neither  GCZ6:COMEX  17   9      0.6639  0.3933  0.3246  -0.116  0.545    -0.422
neither  NQU6:CME    152  25     0.8258  0.3025  0.1128  -0.298  0.177    -0.068
```

The ATR distance agrees on direction with a much smaller sample: 104 paired rows, mech `loo` -0.010
against the brain's -0.175 under both rules.

## 4. Reading it

**The brain's higher in-sample resolution is an over-binning artefact.** 0.1303 against mech's
0.0376 is 3.5 times, which taken alone says the LLM separates outcomes better. It does not. The
brain's forecasts fall into **85 cells** against mech's **24** over the identical 433 rows, and
resolution rises mechanically with bin count. `leave_one_out` is what prices that, and held out the
brain loses more than twice as much skill as mech. This is why the `cells` column is printed beside
`res` rather than left for the reader to derive.

**Neither engine beats climatology.** Both `loo` figures are negative. The honest reading is not
that the synthesizer is good; it is that the reference call is worse than something that is itself
worse than the base rate. DE-52's finding stands and this does not soften it.

**One group runs the other way and it is not enough to move anything.** At T3, NQ is the single
group where the brain's `loo` leads, by 0.002 on 152 rows, against mech losses of 0.061 to 0.070 on
the other three. At the ATR distance NQ inverts, the brain trailing by 0.331.

**Three limits, and all three cut toward flattering the LLM rather than away from it.**

1. The window ends 2026-08-05 while D378's SVI calibration went live 08-25/26, so the mech side of
   every pair is the pre-calibration engine. This answers "did the reference call produce resolution
   at all", not "does it beat today's mech".
2. The 214 shadow rows carrying no `brain_primary_p` are reference *failures*, not missing data, so
   excluding them drops the LLM's own worst cases.
3. GCZ6 has 17 paired rows at T3 and 6 at ATR, too few to read alone. It is left in the table
   because dropping a group after seeing its number is worse than reporting it small.

## 5. What this closes

The DeepSeek reintroduction was gated on the reference call showing resolution the synthesizer does
not have. It does not have it, and the gap is not marginal. No further LLM spend is justified by
this measurement.

A re-run needs `mech_shadow` re-enabled first, because the `mech` era stores no `brain_*` at all.
The comparison sits behind `--compare-brain` so the default output stays byte-identical for DE-54's
re-run in four weeks.

**Found on the way in and fixed first: D513.** The scorer's cell key did not determine the forecast
it stood for, so the reliability it printed was a function of row order. A comparison of two arms
cannot rest on that. The fix is committed at `589d2499`, and the record is D513 in
`docs/work-inventory.md`.
