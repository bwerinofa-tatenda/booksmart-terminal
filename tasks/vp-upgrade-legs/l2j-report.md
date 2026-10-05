# Leg L2j report

STATUS: complete; A1 to A4 committed, A5 is this report
LAST UPDATED: 2026-10-05T07:11:55Z
DONE:
- A1 `9ebcb2b8` test(vp): pin the holdout's labels and replacement test (13 failed, 28 passed)
- A2 `7a9e0a9e` fix(vp): mark the holdout verdicts read without a fit (41 passed)
- A3 `610c8dba` test(vp): pin the report's missing lines and its out path (3 failed, 41 passed)
- A4 `510b24fb` fix(vp): print the lines the plan asked each report for (44 passed)
- A5 this report, `tasks(vp): report leg L2j`
NEXT: none for this leg; the dispatching session runs the phases
OPEN: see the end of this file

Base `3b514c8d9cc6f6c4f5b6fcc43af611aa3762e580` confirmed by `git rev-parse HEAD`.

## Red runs

A1, `13 failed, 28 passed`, ruff `All checks passed!`. Eight fail on the three stubs
(`NotImplementedError`: `_cell_source` once, `_kind_rows` twice, `_winner` five times). Five fail on
an assertion against the old rows:

```
assert ['replaces'] == ['does not beat both']
assert ['replaces'] == ['beats both']
assert ['keeps arm 0'] == ['no fitted cell']
assert [] == ['minute wins']
assert ['beyond wins'] == ['tie']
```

A3, `3 failed, 41 passed`, ruff clean:

```
assert None == 'cross-check: zero mismatches for every kind and rule'
NotImplementedError   (_per_day)
assert WindowsPath('reports') == (tmp_path / 'repo') / 'reports'
```

## Green runs

A2: `41 passed`, ruff `All checks passed!`, `--help` exit 0.
A4 (final): `44 passed in 1.29s`, ruff `All checks passed!`, `--help` exit 0.

## Decided

- `_rescore`'s existing test helper reads `lines[2:]` as table rows, so `_rescore` still returns the
  table alone. The re-score's cross-check line is printed by `_phase_bar` under the "Re-score from"
  paragraph from the module constant `CROSS_CHECK_LINE`, which `_guard_cross_check` also returns.
  The guard runs inside `_rescore` and exits on a mismatch, so a table that came back means it
  passed. Leg L2k changes `_rescore` too and may fold the line into its return.
- `main` uses `ROOT_DIR / args.out`; an absolute `--out` replaces the root in a pathlib join, so
  absolute paths are used as given.
- `_per_day_lines` is a small helper beside `_per_day`; it prints the day list in today's format with
  `- none` when empty, and the parity report uses it for both lists.
- `_fit_product` carries `_cross_check` and `_window`; `_phase_fit` already drops `_` keys, so
  `fit.json` is unchanged. Checked by reading `_phase_fit`, not by running the phase.

## Not run

Full suite, other test files, and every phase of the script (the brief forbids them).

## OPEN

- The brief's A1.5 says "Six fail on the three stubs, the other seven are replacement tests". The
  true split is eight on the stubs and five on the replacement rows; the total of 13 is right.
- The script still has several lines over 100 columns that predate this leg (for example the
  `_for_contract` return, the `_fit_lines` arm table row, and the `_rescore` row). Left alone; ruff
  passes.
