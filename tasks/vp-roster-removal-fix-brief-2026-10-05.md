# Brief: the review fixes for the `volume_profile` roster removal

Written 2026-10-05 by session `booksmart-terminal-da`. Phase 1 of the roster removal is built on
branch `vp-roster-removal` and has passed its gates. One code review found three gaps, and all
three are in tests. This brief closes them. You add tests in three files and write a report. You
change no source file.

## Where you work

| | |
| --- | --- |
| Worktree | `D:\bs-worktrees\bs-vp-roster` |
| Branch | `vp-roster-removal` |
| Tip, which your first command must print | `3ffe87d82e8b20d6b8774093585d362165c27c80` |
| The plan, read from the worktree | `tasks/vp-roster-removal-2026-10-05.md` |
| The review, read from the main tree | `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\docs\vp-roster-removal-code-review-2026-10-05.md` |
| File you create | the report, `tasks/vp-roster-removal-legs/fix1-report.md` |
| Commit message files | `fix-msg-1.txt` to `fix-msg-4.txt` at the worktree root, untracked, never committed |

This brief lives in the main tree, at `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal`.
Write nothing in the main tree. Don't edit the plan: a hook refuses a change to its contract.

**The main tree's `config/` is mounted into the running product containers.** Every mutant
below is applied in the worktree only. Never edit a file under the main tree.

## What to read, by line range

| file | lines | why |
| --- | --- | --- |
| the plan | 12 to 52 | the contract and the anti-goals, which still bind |
| the plan | 204 to 211 | the rules for every step |
| the review | 23 to 48 | finding F1 |
| the review | 50 to 66 | finding F2 |
| the review | 68 to 72 | finding F3 |

## The three fixes

Each fix is one commit that holds test files only. The tests pass on arrival, because the
behaviour they pin already exists. What shows that each test can fail is its mutant, in
"Mutations" below.

### Fix 1 (review F1): restore the five tests the whole-file deletion took

Phase 1 deleted `tests/ai/test_mech_dimensions_volume_profile.py` whole. Five of its tests
never touched the deleted classifier. They guard the `developing_va_enabled` flag, which feeds
live signal geometry, and nothing replaces them.

The deleted file still exists in the main tree, with the same content as the branch point.
Read it there with `Read`:
`C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\tests\ai\test_mech_dimensions_volume_profile.py`,
lines 21 to 155.

Create `tests/indicators/test_developing_window_flag.py` in the worktree. It holds these five
tests, with their names and their asserts unchanged:

| test | what it guards |
| --- | --- |
| `test_the_shipped_default_enables_the_developing_window` | the `VolumeProfileConfig` default is on |
| `test_every_shipped_product_template_enables_it` | the flag is on in each template a product runs |
| `test_the_runtime_templates_cover_all_three_products` | the template list is the three products, so the test above can't check nothing |
| `test_the_real_tracker_returns_an_all_none_developing_window` | flag off: the real tracker returns None on the four developing fields |
| `test_the_developing_window_is_reachable_when_the_flag_is_on` | flag on: the real tracker fills them |

Rules for this file:

- Carry `NOW`, `RUNTIME_TEMPLATES`, and the helper `_tracker_state`, and only the imports
  those five tests use. Don't carry `TEMPLATE_DIR`, `_ctx`, or any classifier import.
- Keep the parametrize ids (`ids=lambda p: p.stem`), so the cases are `gc-default`,
  `es-draft`, and `nq-draft`.
- Keep every assert and its message as it is. Where an assert has no message, add one that
  names what was expected and what was found.
- Write each docstring new, in one or two lines that say what the test guards. Don't copy the
  old docstrings: they carry history, and the comment budget hook scores every added line.
  The history stays in git.

-> verify: `python -m pytest tests/indicators/test_developing_window_flag.py -q` prints
`7 passed`.

### Fix 2 (review F2): pin "a profile finding is unread" across the grid

`test_a_volume_profile_finding_changes_no_field_of_the_directive` in
`tests/ai/test_mech_directive.py` has three vectors. Two mutants that read a profile finding
again survived it. Add two things below it. Don't touch its three existing params, the `GRID`
list, or any case constructor.

**A fourth param for the existing test**, with the id `lifts_r8_on_the_upside`. Its builder is
a new function beside the test that returns `wait_r8()` with the price at 2365.0. That is above
the value area by more than its width (the area is 2340.0 to 2350.0), so R8 fires on the
upside, and no trend is set, so nothing stands it down. Its finding is
`mkf("volume_profile", bias="LONG", state="CONTINUATION")`.

**A new test, `test_no_grid_case_reads_a_volume_profile_finding`**, parametrized over every
`GRID` case crossed with five findings. For each pair it builds the case's inputs twice, once
without a `volume_profile` entry and once with the finding, runs `synth` on both with the
case's own carry, and asserts the two directives are equal field by field. The failure message
names the case, the finding's id, and the fields that differ with both values of each. Reuse
`_without_profile_finding` and `_with_finding`.

The five findings, all with the key `volume_profile`. The two levels bracket every price in
`GRID`, which runs 2325.0 to 2360.0:

| id | bias | state | level | role |
| --- | --- | --- | --- | --- |
| `continuation_long_support_below` | LONG | CONTINUATION | 2300.0 | SUPPORT |
| `continuation_short_resistance_above` | SHORT | CONTINUATION | 2400.0 | RESISTANCE |
| `reversal_level_above` | NEUTRAL | REVERSAL | 2400.0 | RESISTANCE |
| `reversal_level_below` | NEUTRAL | REVERSAL | 2300.0 | SUPPORT |
| `balance_no_level` | NEUTRAL | BALANCE | none | none |

-> verify: `python -m pytest tests/ai/test_mech_directive.py -q` prints `283 passed`. That is
167 today, plus 1, plus 23 cases times 5. It is arithmetic, not a measurement.
`python -m pytest tests/ai/test_mech_directive.py -q -k golden` still prints `23 passed`.

If a new case fails on arrival, the directive reads a profile finding somewhere. Stop and
report the case, the finding, and the fields. Don't change a vector to make it pass.

### Fix 3 (review F3): pin the digest's roster filter for a retired key

`summarize_staging_specialist_findings` in `src/booksmart/signals/repository.py` scans the
findings table with a roster filter, `specialist_key.in_(SPECIALISTS)`. After the deploy that
filter is what keeps the stored `volume_profile` rows out of the digest's counts. No test pins
it: the retired-key row the existing test seeds has no instrument, so it reaches a different
filter.

Add one test to `tests/ai/test_specialist_digest.py`, named
`test_a_retired_specialist_key_stays_out_of_the_findings_counts`. Follow the fixtures and the
seeding helpers the file already uses.

- Seed one roster panel with the instrument `GCQ6:COMEX`.
- Seed one more findings row inside the window with the same instrument, the key
  `volume_profile`, and `degraded` true.
- Call `summarize_staging_specialist_findings` twice: scoped with `instrument="GC"`, and
  unscoped.
- Assert, for each call, that `findings_total` equals the roster panel's size, and that
  `degraded_by_key` has no `volume_profile` key. Each message gives the value found.

-> verify: `python -m pytest tests/ai/test_specialist_digest.py -q` prints `11 passed`.

## The commits

Four, in this order. Use these subjects. Each body says why in two or three lines and cites
D635 and the review finding.

| # | subject | holds |
| --- | --- | --- |
| 1 | `test(indicators): restore the developing window tests` | the new file of fix 1 |
| 2 | `test(directive): pin the unread profile finding by grid` | `tests/ai/test_mech_directive.py` |
| 3 | `test(digest): pin the roster filter for a retired key` | `tests/ai/test_specialist_digest.py` |
| 4 | `tasks: add the roster removal fix report` | the report, alone |

Each is path-scoped: `git add` a new file, then `git commit --only -F <message file> -- <paths>`.
Never `git stash`, never `--no-verify`. Body lines at most 72 columns, no em dash, no double
hyphen in prose, no attribution line, no emoji.

## The commands you verify with

Run each from the worktree, in PowerShell, one at a time, with `$env:PYTHONPATH="src"` set.

| command | measured at the tip, 2026-10-05T23:04:29Z | after your commits |
| --- | --- | --- |
| `python -m pytest tests/ai/test_mech_directive.py -q` | `167 passed` | `283 passed` |
| `python -m pytest tests/ai/test_specialist_digest.py -q` | `10 passed` | `11 passed` |
| `python -m pytest tests/indicators/test_developing_window_flag.py -q` | no such file | `7 passed` |
| `python -m pytest tests/indicators/test_volume_profile_tracker.py -q` | `60 passed` | `60 passed` |
| the regression set, 35 paths | `1374 passed` (the first leg's count) | `1491 passed` |

The regression set is the list at lines 218 to 230 of the plan, without its first path. Run it
once before your first edit and once after commit 3. If the first run doesn't print
`1374 passed`, stop and report. A test that already fails is not yours to fix.

Lint each commit's files: `python -m ruff check --no-cache <the files you changed>`.

At the end, this must print nothing:

```powershell
git diff --stat decc8d77 -- tests/fixtures src/booksmart/indicators config skills frontend alembic src/booksmart/core src/booksmart/websocket src/booksmart/signals src/booksmart/telegram
```

## Mutations

Nine. This is the signal path and the data the digest reports, so none is optional. Apply each
one only after the commit that holds its test exists. Before you run the test, confirm the
mutant is in the tree: `git diff --stat` names the file. Restore with `git checkout -- <file>`,
and confirm `git status --short --untracked-files=no` prints nothing.

For the developing-window tests (`tests/indicators/test_developing_window_flag.py`):

| id | change, in the worktree | test that must fail |
| --- | --- | --- |
| T1 | `config/templates/es-draft.yaml`: `developing_va_enabled: false` | `test_every_shipped_product_template_enables_it[es-draft]` |
| T2 | `config/templates/nq-draft.yaml`: the same | `test_every_shipped_product_template_enables_it[nq-draft]` |
| T3 | `src/booksmart/indicators/volume_profile/config.py`: the dataclass default of `developing_va_enabled` becomes `False` | `test_the_shipped_default_enables_the_developing_window` |
| T4 | `src/booksmart/indicators/volume_profile/tracker.py`: the developing window is computed whatever the flag says | `test_the_real_tracker_returns_an_all_none_developing_window` |
| T5 | the same file: the developing window is never computed | `test_the_developing_window_is_reachable_when_the_flag_is_on` |

For the directive (`src/booksmart/ai/mech_directive.py`, tests in
`tests/ai/test_mech_directive.py`):

| id | change | test that must fail |
| --- | --- | --- |
| X1 | in `_select_invalidation`, `REVERSAL_BOTTOM` also considers the level of a `volume_profile` finding below price, and takes the lower of it and the liquidity level (thread it through, as the plan's M7 did for the top) | `test_no_grid_case_reads_a_volume_profile_finding`, the `reversal_bottom` case with `reversal_level_below` |
| X2 | R8 gets a finding escape back on the upside only: with price above `vah`, a non-degraded `volume_profile` finding in state CONTINUATION stands R8 down | `test_a_volume_profile_finding_changes_no_field_of_the_directive[lifts_r8_on_the_upside]` |
| X4 | in `_select_invalidation`, `CONTINUATION_UP` treats the level of a `volume_profile` finding as support when its role is SUPPORT and it is below price | `test_no_grid_case_reads_a_volume_profile_finding`, a `continuation_up` case with `continuation_long_support_below` |

For the digest (`src/booksmart/signals/repository.py`):

| id | change | test that must fail |
| --- | --- | --- |
| R2 | drop `specialist_key.in_(SPECIALISTS)` from the findings scan in `summarize_staging_specialist_findings` (the scan that fills `findings_total`, not the `excluded_findings` count below it) | `test_a_retired_specialist_key_stays_out_of_the_findings_counts` |

Rules:

- **The named test must fail on its own assert.** A mutant that dies on an exception isn't
  killed. Report it as not yet killed and say what it would need.
- Other tests may fail too. What counts is that the named one does.
- A mutant that survives is a stop. Report it, and don't change the test to catch it.
- T1 to T5, X1, X2, X4, and R2 all edit paths this leg may not commit. Mutate, run, restore.

## Rules for this leg

- Commit three test files and the report, and nothing else. No file under `src/`,
  `tests/fixtures/`, `config/`, `skills/`, `frontend/`, or `alembic/` is in any commit.
- No edit to the `GRID` list, the case constructors, or the three existing params of the
  directive test.
- If the pre-commit hook refuses an added test line, read its message and fix the line. Don't
  use `--no-verify`.
- No full test suite, no `docker` command, no database query, no image build.
- **The host clock and the deploy guard.** Before each test command, read the UTC time with
  `(Get-Date).ToUniversalTime().ToString("yyyy-MM-dd HH:mm")` and run
  `@(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*deploy.ps1*' }).Count`.
  If the count isn't 0, a deploy is running: wait five minutes and read it again. After six
  waits, or if you reach 13:25 UTC on 2026-10-06 with steps left, stop at your last commit,
  write the report's NEXT for a cold reader, and return. Start no test command between 13:25
  and 20:00 UTC on 2026-10-06.

## The report

Create `tasks/vp-roster-removal-legs/fix1-report.md` before your first edit, with a STATUS
block at its top: `STATUS`, `LAST UPDATED`, `DONE` (each commit with its sha), `NEXT` (the one
next edit or command), and `OPEN`. Update it at every commit. Paste each timestamp from the
host.

It carries, per fix: the summary line of each test run, and the mutation table with what you
changed, the failing test id, the first line of its failure message, and the restore check.

## What comes back

A short summary: the four commits with sha and subject, the counts against the table above,
each of the nine mutants with the test that killed it, and every OPEN item.
