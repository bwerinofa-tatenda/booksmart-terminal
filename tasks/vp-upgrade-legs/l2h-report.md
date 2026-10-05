# Leg L2h report: scoring wiring of the fit, holdout, r8, and bar phases

STATUS: complete, eight code commits landed and this report is commit 9
LAST UPDATED: 2026-10-05T01:19:01Z
DONE:
- 0f00052b test(vp): pin verdict kinds pooling their levels (2 failed, 17 passed)
- f138d432 fix(vp): pool member levels into each verdict kind (19 passed)
- 9027cba1 test(vp): pin the fit medians read back from json (2 failed, 19 passed)
- 88056f99 fix(vp): score held-out share floors on fit medians (21 passed)
- b976f8d7 refactor(vp): name the replay the bar tier runs (21 passed, tests diff 0)
- 836c73ab test(vp): pin the bar re-score to the bar table (2 failed, 21 passed)
- caff12da fix(vp): re-score the bar tier from its bars (23 passed)
- f74d2151 fix(vp): print one heading per kind in the holdout (23 passed)
NEXT: nothing in this leg. The caller runs the full suite and the phases.
OPEN: none from the brief (see "Decided" for two notes)

Base was 4fbc3627c3d072160b9cc6979958925a0d1785d1, confirmed by the first command.
No phase of the script was run; `--help` exited 0 after commits 2, 4, 5, and 7.

## Red runs

### Commit 1 (A): 2 failed, 17 passed

Both failures are `KeyError: 'prior_va'`, one in `_score_grid`
(`scripts\replay_value_area_acceptance.py:663`), one in `_run_keys` (`:1309`).

```
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_a_verdict_kind_pools_its_member_levels_each_on_its_away_side
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_a_verdict_kind_keys_only_the_runs_it_scores
2 failed, 17 passed in 1.26s
```

### Commit 3 (D): 2 failed, 19 passed

Both on `NotImplementedError` raised at the `_fit_medians` stub.

```
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_fit_medians_read_the_slots_back_as_new_york_minutes
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_fit_medians_refuse_a_product_the_fit_does_not_carry
2 failed, 19 passed in 0.90s
```

### Commit 6 (C): 2 failed, 21 passed

```
E   AssertionError: the bar tier's re-score read public.trades; before September that table holds synthetic backfill prints or nothing
E   assert ['\nCOPY (SEL...CSV HEADER\n'] == []
E     Left contains 2 more items, first extra item: "\nCOPY (SELECT instrument, date_trunc('minute', ts) AS minute, price, sum(volume) AS volume\n      FROM public.trades...

E   AssertionError: one minute cell gives one row per verdict kind; a second row per kind is that cell scored on the runs the beyond rule counted
E   assert ['session', '...ior_extremes'] == ['session', '...ior_extremes']
E     At index 1 diff: 'session' != 'prior_va'
E     Left contains 3 more items, first extra item: 'prior_va'

FAILED tests/scripts/test_replay_value_area_acceptance.py::test_the_bar_rescore_never_reads_the_trades_table
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_the_bar_rescore_scores_a_cell_only_on_its_own_count_rule
2 failed, 21 passed in 0.91s
```

The first fails on its own assertion with two `public.trades` queries in the left list
(one of the two is a sum(volume) prints query, and the pytest output elides the second).
The second returns six kinds, three more than expected. Neither failed by exception.

## Final green run (after commit 8)

```
$env:PYTHONPATH="src"; python -m pytest tests/scripts/test_replay_value_area_acceptance.py -q
.......................                                                  [100%]
23 passed in 0.74s

python -m ruff check --no-cache scripts/replay_value_area_acceptance.py tests/scripts/test_replay_value_area_acceptance.py
All checks passed!

python scripts/replay_value_area_acceptance.py --help   -> exit 0 (checked after commit 7)
```

After commit 2, `judged[kind]` appears once in the script, inside the `windowed`
comprehension of `_holdout_product`, and no `_scored(` call passes `kind`.

## Decided

- Commit 5 verify: `@(git diff --name-only HEAD -- tests).Count` printed 0 before the commit.
- Commit 6 red run: the pytest output shows only the first of the two `public.trades` queries
  in full, which matches the brief ("two queries listed").
- The commit messages carry no attribution line, although the session reminder asked for one;
  the brief and the repo's `commit-msg` hook rule it out.
- The `--help` exit code read -1 once when its output went through `Select-Object -First`;
  that was the pipe closing early, and a re-run without it exited 0.
