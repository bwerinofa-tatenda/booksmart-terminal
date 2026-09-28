# Deploy batch 3, review fixes: report

Tests only. No source file is changed in any of the three commits, and each new test was
proven by a mutant that it kills.

## Shell check

`$PSVersionTable.PSVersion.Major` printed `5`, so the brief's stop condition did not fire and
the work continued. `git rev-parse --short HEAD` printed `db67d85d` on branch `batch-0927c`,
and `git status --short` listed only `?? BRIEF-B3FIX.md`, which is the untracked brief itself.

## Commits

| sha | subject |
| --- | --- |
| `5cccaa1c174b73adf955ebfa30c46dd5e6fa36a4` | `test(mech): pin r3b's moderate to weak step` |
| `6b94351507d974d1bf70c18ab381e8e64f8015cf` | `test(mech): pin r3b out of the primary_p penalty` |
| `a8831cd9c209f77593d87230cc23c6d19007ba3c` | `test(range): pin the sunday before the open` |

Each is a commit of one test file only, written through `fix-msg.txt` with
`git commit --only`, and `fix-msg.txt` was removed after each one. The pre-commit hook ran on
all three and reported `All checks passed!` each time.

## Verifications

`PYTHONPATH` was left unset, and the file path went in through `-o pythonpath=src`.

| when | command | result |
| --- | --- | --- |
| after fix 1 | `python -m pytest -o pythonpath=src tests/ai/test_mech_directive.py -q -p no:cacheprovider -k "r3b"` | `5 passed, 155 deselected in 2.65s` |
| after fix 1 | `python -m pytest -o pythonpath=src tests/ai/test_mech_directive.py -q -p no:cacheprovider` | `160 passed in 3.58s` |
| after fix 1 | `python -m ruff check --no-cache tests/ai/test_mech_directive.py` | `All checks passed!` |
| under M1 | `python -m pytest -o pythonpath=src tests/ai/test_mech_directive.py -q -p no:cacheprovider` | `2 failed, 158 passed in 3.26s` |
| after fix 2 | `python -m pytest -o pythonpath=src tests/ai/test_mech_directive.py -q -p no:cacheprovider -k "r3b"` | `7 passed, 155 deselected in 2.52s` |
| after fix 2 | `python -m pytest -o pythonpath=src tests/ai/test_mech_directive.py -q -p no:cacheprovider` | `162 passed in 2.55s` |
| after fix 2 | `python -m ruff check --no-cache tests/ai/test_mech_directive.py` | `All checks passed!` |
| under M2 | `python -m pytest -o pythonpath=src tests/ai/test_mech_directive.py -q -p no:cacheprovider` | `2 failed, 160 passed in 2.57s` |
| after fix 3 | `npx.cmd vitest run src/products/tradingCalendar.test.ts` (from `frontend`) | `Test Files 1 passed (1)`, `Tests 9 passed (9)` |
| under M3 | `npx.cmd vitest run src/products/tradingCalendar.test.ts` (from `frontend`) | `Test Files 1 failed (1)`, `Tests 1 failed \| 8 passed (9)` |
| final, clean tree | `python -m pytest -o pythonpath=src tests/ai/test_mech_directive.py -q -p no:cacheprovider` | `162 passed in 2.75s` |
| final, clean tree | `python -m ruff check --no-cache tests/ai/test_mech_directive.py` | `All checks passed!` |
| final, clean tree | `npx.cmd vitest run src/products/tradingCalendar.test.ts` (from `frontend`) | `Test Files 1 passed (1)`, `Tests 9 passed (9)` |

## Mutants

| mutant | change | tests that failed | verdict |
| --- | --- | --- | --- |
| M1 | In the R3b map only, the one after the `# R3b (D610)` comment, `"MODERATE": "WEAK"` became `"MODERATE": "MODERATE"`. The R5 map at line 745 was left alone. | `test_r3b_drops_a_moderate_continuation_to_weak[up]`, `test_r3b_drops_a_moderate_continuation_to_weak[down]` | killed |
| M2 | `if r5 or r7:` on the `p -= 0.05` line became `if r5 or r7 or inputs.delta_divergent_timeframes:` | `test_r3b_leaves_primary_p_at_its_new_tier[up]`, `test_r3b_leaves_primary_p_at_its_new_tier[down]` | killed |
| M3 | Line 47 of `frontend/src/products/tradingCalendar.ts` deleted, so the Sunday-before-open clause of `isOpenIgnoringBreaks` is gone | `presetRange > clamps an end on Sunday before the open back to the Friday close` | killed |

Under M3 the failure was `expected '2026-09-20T16:00:00.000Z' to be '2026-09-18T21:00:00.000Z'`,
which is the Sunday instant in place of the Friday close.

Each mutant was applied only after the test that checks it was committed, and each was undone
with `git checkout HEAD -- <file>`. After all three restorations `git diff --stat` printed
nothing and `git status --short` listed only `?? BRIEF-B3FIX.md`.

No mutant killed more tests than the one it targets, and no mutant was left un-killed. M1 and
M2 killed exactly the two parametrised cases of their own new test and nothing else in the
160-test file, which says the two new tests are not duplicates of each other and that the
preexisting R3b coverage is untouched by both changes.

## Notes on the two Python fixes

The brief asked for a MODERATE continuation built from the existing constructors, starting
with `case(2)`. `case(2)` was already a continuation regime at `conviction == "MODERATE"`, so
no new constructor was added, and the test asserts that precondition before anything else.

The fix 2 test compares two MODERATE results rather than a hard-coded number. It takes the
preconditions the brief asked for: both inputs come out MODERATE, both carry the same
`flow_agreement`, and both have fewer than 4 dimensions on the dominant side, so the only term
of `primary_p` that could differ is the `r5 or r7` penalty.

## Deviations

Two. Both are narrow, and neither touches product code.

The repo's prose gate, `python scripts/vale_changed.py`, could not run on this host. Vale is
installed and reachable, but `.vale/styles` holds no Google package, so every run ends in
`E100 [loadStyles] Runtime error` and `style 'Google' does not exist on StylesPath`. A
`vale sync` would be the fix, and it was not run because it is a network fetch outside the
brief's command set. As it stands this filename matches none of the governed sections in
`.vale.ini`, so the `[*.md]` base section is the only one that would have applied to it.

The one thing the brief flagged as not worth a test, the Friday `>=` at line 46, was
left alone for the reason given: a `>` there produces the same `end` at exactly 17:00, so the
mutant is equivalent and a test could not kill it.
