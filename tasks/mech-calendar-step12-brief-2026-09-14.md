# Mech calendar step 12: implementer brief for the narrative shadow envelope

Written 2026-09-14 by c5, the dispatcher, for one Cline leg on `z-ai/glm-5.3-flash` at xhigh.
Plan: `tasks/mech-calendar-plan-2026-09-08.md`, step 12. DECIDED (xxii) to (xxxi) hold the design,
(xlv) this leg's shape, and (xlvi) the measured results this brief expects.

## What you're doing

Step 12 records a shadow envelope for each narrative outcome on the mech directive row. Migration
0047 adds the JSONB column, `narrative.envelope` builds the record, and both brief cycles write it.

The dispatcher has already built, tested, and mutation-checked this code on the local branch
`mech-calendar-step12-dry`, as five commits. You replay those commits onto your branch one step at
a time. Each step takes its files from the dry commit with `git restore`, checks that they match,
runs the step's tests and lint, updates the progress file, and commits with the dry commit's own
message. You write no code and no test text.

| Step | Dry commit | Subject | Paths |
|---|---|---|---|
| 1 | `44aa04c6` | `refactor(narrative): extract the inputs snapshot parse` | `src/booksmart/ai/narrative.py` |
| 2 | `4b28ed6f` | `tests(narrative): pin migration 0047's envelope column` | `tests/test_migration_0047_schema.py` |
| 3 | `50af3716` | `feat(narrative): add migration 0047's envelope column` | `alembic/versions/0047_narrative_shadow_envelope.py`, `src/booksmart/core/booksmart_data_models.py` |
| 4 | `341963c8` | `tests(narrative): pin the shadow envelope on the mech row` | `tests/ai/test_narrative_envelope.py`, `tests/ai/test_mech_directive_wiring.py` |
| 5 | `e3f24b41` | `feat(narrative): record the shadow envelope on the mech row` | `src/booksmart/ai/narrative.py`, `src/booksmart/ai/orchestrator.py`, `src/booksmart/signals/repository.py` |

Steps 2 and 4 are red on purpose: their tests fail until the next step lands. Every count below is
the one the dispatcher measured replaying this exact sequence, so a step matches only when its count
matches.

## Anti-goals

- Change only the eight paths in the table and `tasks/mech-calendar-step12-progress-2026-09-14.md`.
  Nothing else, including this brief.
- Never edit any of the eight paths by hand. Every change to them comes from `git restore`. If a
  check doesn't match, stop and report it. Don't repair it.
- No full test suite, no docker, no npm, no alembic command, no deploy script, no network.
- No mutation pass. The dispatcher already ran it.
- Never run `git add -A`, `git stash`, `git push`, `git commit --no-verify`, `git reset`,
  `git checkout`, `git cherry-pick`, `git merge`, or `git rebase`.
- Any command is killed at 30 seconds. A timeout is a mismatch to report, never a pass.

## Commands

Run every command from the worktree root. They work the same in PowerShell and cmd.

- **TEST-BASE**:
  `python -c "import sys; sys.path.insert(0, 'src'); import pytest; sys.exit(pytest.main(['tests/ai/test_mech_directive_wiring.py', 'tests/ai/test_narrative_branch.py', 'tests/ai/test_narrative_validator.py', '-q', '-p', 'no:cacheprovider', '--tb=line']))"`
- **TEST-MIG**:
  `python -c "import sys; sys.path.insert(0, 'src'); import pytest; sys.exit(pytest.main(['tests/test_migration_0047_schema.py', '-q', '-p', 'no:cacheprovider', '--tb=line']))"`
- **TEST-A**:
  `python -c "import sys; sys.path.insert(0, 'src'); import pytest; sys.exit(pytest.main(['tests/test_migration_0047_schema.py', 'tests/ai/test_mech_directive_wiring.py', 'tests/ai/test_narrative_branch.py', 'tests/ai/test_narrative_validator.py', '-q', '-p', 'no:cacheprovider', '--tb=line']))"`
- **TEST-ALL**:
  `python -c "import sys; sys.path.insert(0, 'src'); import pytest; sys.exit(pytest.main(['tests/ai/test_narrative_envelope.py', 'tests/ai/test_mech_directive_wiring.py', 'tests/ai/test_narrative_branch.py', 'tests/ai/test_narrative_validator.py', 'tests/test_migration_0047_schema.py', '-q', '-p', 'no:cacheprovider', '--tb=line']))"`
- **ORIGIN**:
  `python -c "import sys; sys.path.insert(0, 'src'); import booksmart.ai.narrative as m; print(m.__file__)"`
- **RESTORE** `<sha>` `<paths>`: `git restore --source=<sha> --staged --worktree -- <paths>`.
  A line starting with `error:` or `fatal:` is a mismatch.
- **MATCH** `<sha>` `<paths>`: first `git diff <sha> -- <paths>`, which must print nothing. Then
  `git status --porcelain -- <paths>`, which must print one line per path, starting with the letter
  the step gives: `M` for a file that changed, `A` for a new file. This second command can't print
  nothing after a restore, so an empty answer from it means the restore didn't happen.
- **COMMIT** `<sha>` `<paths>`:
  `git commit -C <sha> --reset-author --only -- <paths> tasks/mech-calendar-step12-progress-2026-09-14.md`.
  `-C` reuses the dry commit's message, so you write no message file. The hooks run on commit. If
  a hook refuses, that's a mismatch: stop and report its output.

## Progress file

`tasks/mech-calendar-step12-progress-2026-09-14.md` already exists with a STATUS block. After every
step, before that step's commit:

- set `STATUS` to the step just finished and `LAST UPDATED` to the output of
  `git log -1 --format=%cI` taken before the commit (the time is fine to be approximate),
- append to `DONE` one line naming the step, the dry commit's subject, and the TEST summary line,
- set `NEXT` to the next step number and its first action,
- put any mismatch under `OPEN` with the command and its full output.

Every step's commit includes the progress file. After the commit, run `git log --oneline -1` and
write that sha into the DONE line at the start of the next step's progress update. Step 0 has no
code commit of its own; it commits the progress file alone.

## Step 0: preflight

1. `git status --porcelain --branch` prints `## mech-calendar-step12` first, and no line for a
   tracked file. A line starting with `??` is fine; record it.
2. `git log --oneline -1` ends with `tasks(calendar): brief the step 12 leg`.
3. Write the text `step12-probe-8c2f` to `leg-probe.txt` in the worktree root, then read the file
   back. Its content must be exactly that text. Delete `leg-probe.txt`.
4. ORIGIN prints a path that contains `wt-step12`. Any other path means the test runs would read
   another tree: stop.
5. TEST-BASE prints a summary line starting `66 passed`, with no `failed` or `error`. Record it.
6. `python -m ruff check --no-cache src/booksmart/ai/narrative.py src/booksmart/ai/orchestrator.py src/booksmart/signals/repository.py src/booksmart/core/booksmart_data_models.py tests/ai/test_mech_directive_wiring.py`
   prints `All checks passed!`.
7. Update the progress file and commit it:
   `git commit -m "tasks(calendar): record the step 12 leg preflight" --only -- tasks/mech-calendar-step12-progress-2026-09-14.md`

## Step 1: prefactor

1. RESTORE `44aa04c6` `src/booksmart/ai/narrative.py`.
2. MATCH `44aa04c6` `src/booksmart/ai/narrative.py`: the diff prints nothing, and the status line
   starts with `M`.
3. TEST-BASE prints a summary line starting `66 passed`, with no `failed` or `error`. The prefactor
   changes no behaviour, so the count is the preflight's.
4. `python -m ruff check --no-cache src/booksmart/ai/narrative.py` prints `All checks passed!`.
5. Update the progress file.
6. COMMIT `44aa04c6` `src/booksmart/ai/narrative.py`.
7. `git log --oneline -1` ends with `refactor(narrative): extract the inputs snapshot parse`.

## Step 2: migration tests, red

1. RESTORE `4b28ed6f` `tests/test_migration_0047_schema.py`.
2. MATCH `4b28ed6f` `tests/test_migration_0047_schema.py`: the diff prints nothing, and the status
   line starts with `A`.
3. TEST-MIG prints a summary line starting `5 failed`, with no `passed` and no `error`. Every
   `FAILED` line names `tests/test_migration_0047_schema.py`. The migration these tests read doesn't
   exist until step 3. Any other count, or an `error`, is a mismatch.
4. `python -m ruff check --no-cache tests/test_migration_0047_schema.py` prints
   `All checks passed!`.
5. Update the progress file.
6. COMMIT `4b28ed6f` `tests/test_migration_0047_schema.py`.
7. `git log --oneline -1` ends with `tests(narrative): pin migration 0047's envelope column`.

## Step 3: migration, green

1. RESTORE `50af3716`
   `alembic/versions/0047_narrative_shadow_envelope.py src/booksmart/core/booksmart_data_models.py`.
2. MATCH `50af3716` with the same two paths: the diff prints nothing, the status line for
   `alembic/versions/0047_narrative_shadow_envelope.py` starts with `A`, and the one for
   `src/booksmart/core/booksmart_data_models.py` starts with `M`.
3. TEST-A prints a summary line starting `71 passed`, with no `failed` or `error`.
4. `python -m ruff check --no-cache alembic/versions/0047_narrative_shadow_envelope.py src/booksmart/core/booksmart_data_models.py`
   prints `All checks passed!`.
5. Update the progress file.
6. COMMIT `50af3716`
   `alembic/versions/0047_narrative_shadow_envelope.py src/booksmart/core/booksmart_data_models.py`.
7. `git log --oneline -1` ends with `feat(narrative): add migration 0047's envelope column`.

## Step 4: envelope tests, red

1. RESTORE `341963c8` `tests/ai/test_narrative_envelope.py tests/ai/test_mech_directive_wiring.py`.
2. MATCH `341963c8` with the same two paths: the diff prints nothing, the status line for
   `tests/ai/test_narrative_envelope.py` starts with `A`, and the one for
   `tests/ai/test_mech_directive_wiring.py` starts with `M`.
3. TEST-ALL prints a summary line starting `25 failed, 72 passed`, with no `error`. Every `FAILED`
   line names `tests/ai/test_narrative_envelope.py` or `tests/ai/test_mech_directive_wiring.py`.
   The envelope these tests read doesn't exist until step 5. Any other count, or an `error`, is a
   mismatch.
4. `python -m ruff check --no-cache tests/ai/test_narrative_envelope.py tests/ai/test_mech_directive_wiring.py`
   prints `All checks passed!`.
5. Update the progress file.
6. COMMIT `341963c8` `tests/ai/test_narrative_envelope.py tests/ai/test_mech_directive_wiring.py`.
7. `git log --oneline -1` ends with `tests(narrative): pin the shadow envelope on the mech row`.

## Step 5: envelope, green

1. RESTORE `e3f24b41`
   `src/booksmart/ai/narrative.py src/booksmart/ai/orchestrator.py src/booksmart/signals/repository.py`.
2. MATCH `e3f24b41` with the same three paths: the diff prints nothing, and all three status lines
   start with `M`.
3. TEST-ALL prints a summary line starting `97 passed`, with no `failed` or `error`.
4. `python -m ruff check --no-cache src/booksmart/ai/narrative.py src/booksmart/ai/orchestrator.py src/booksmart/signals/repository.py`
   prints `All checks passed!`.
5. Update the progress file.
6. COMMIT `e3f24b41`
   `src/booksmart/ai/narrative.py src/booksmart/ai/orchestrator.py src/booksmart/signals/repository.py`.
7. `git log --oneline -1` ends with `feat(narrative): record the shadow envelope on the mech row`.

## Step 6: close

1. `git status --porcelain` prints no line for a tracked file, and no `??` line other than the ones
   step 0 recorded.
2. `git diff --stat e3f24b41 HEAD -- alembic/versions/0047_narrative_shadow_envelope.py src/booksmart/ai/narrative.py src/booksmart/ai/orchestrator.py src/booksmart/core/booksmart_data_models.py src/booksmart/signals/repository.py tests/ai/test_mech_directive_wiring.py tests/ai/test_narrative_envelope.py tests/test_migration_0047_schema.py`
   prints nothing. Then the same command with `a2059a69` in place of `e3f24b41` names all eight
   paths. The first says your files equal the dry branch's; the second can't print nothing, so it
   proves the first one ran.
3. TEST-ALL prints a summary line starting `97 passed`, with no `failed` or `error`.
4. Set `STATUS` in the progress file to `DONE, all five commits landed on the branch`, append the
   output of `git log --oneline -7` under DONE, set `NEXT` to
   `dispatcher: verify the blobs, run the full suite, dispatch the review`, and commit:
   `git commit -m "tasks(calendar): close the step 12 leg" --only -- tasks/mech-calendar-step12-progress-2026-09-14.md`
5. End the task.
