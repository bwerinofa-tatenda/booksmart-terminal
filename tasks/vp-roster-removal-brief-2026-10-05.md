# Brief: phase 1 of the `volume_profile` roster removal

Written 2026-10-05 by session `booksmart-terminal-da`. The plan is
`tasks/vp-roster-removal-2026-10-05.md`, and its contract is frozen. This brief tells you where to
work and which parts of the plan to read; the plan's Steps say what each commit holds. The record
of the decision is D635 in `docs/work-inventory.md`. You don't need to open that file.

## Where you work

| | |
| --- | --- |
| Worktree | `D:\bs-worktrees\bs-vp-roster` |
| Branch | `vp-roster-removal` |
| Base, which your first command must print | `decc8d7783b9211a29a6f27464d250f67a9b1689` |
| The plan, read from the worktree | `tasks/vp-roster-removal-2026-10-05.md` |
| File you create | the report, `tasks/vp-roster-removal-legs/phase1-report.md` |
| Commit message files | `roster-msg-1.txt` to `roster-msg-8.txt` at the worktree root, untracked, never committed |

This brief lives in the main tree, at `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal`.
Write nothing in the main tree. Don't edit the plan: a hook refuses a change to its contract.

The base's `src`, `tests`, `config`, `skills`, and `scripts` content equals `91e011f3`, the commit
the plan's line numbers are against (`git diff --stat 91e011f3 decc8d77` over those five paths
printed nothing at 2026-10-05T13:03:07Z). Line numbers drift as you edit, so find each site by its
symbol.

## What to read, by line range

Read these parts of the plan, in this order. Don't read the whole file in one call; it is long.

| part | lines | why |
| --- | --- | --- |
| CONTRACT | 12 to 52 | what done means, and the anti-goals |
| Decisions | 102 to 120 | the reason behind each deletion |
| What is deleted, and what is kept | 121 to 199 | the deletion tables; the "Kept" table is as binding as the deletions |
| Rules for the implementer, and the regression set | 200 to 236 | the per-step rules and the two test commands |
| C1 to C3, and their mutations | 237 to 267 | |
| C4 and C5, and their mutations | 268 to 300 | |
| C6 and C7, and their mutations | 301 to 336 | |
| Risks and escalation | 370 to 392 | the hard stops |

Read Premises (53 to 101) or the Working notes (393 on) only when a step's result surprises you.
You don't run the gates at 337 to 345 or phase 2 at 346 to 369; they belong to the dispatching
session.

## The commits

Eight, in this order. Use these subjects. Add a short body that says why and cites D635.

| # | plan step | subject |
| --- | --- | --- |
| 1 | C1 | `test(ai): move examples off the volume_profile key` |
| 2 | C2 | `test(fusion): pin the shared level weight at 1.0` |
| 3 | C3 | `fix(fusion): drop the shared level computation` |
| 4 | C4 | `test(directive): pin that a profile finding is unread` |
| 5 | C5 | `fix(directive): stop reading the profile finding` |
| 6 | C6 | `test(ai): state the specialist roster as six keys` |
| 7 | C7 | `fix(ai): remove the volume_profile specialist` |
| 8 | the report | `tasks: add the roster removal phase 1 report` |

Each is path-scoped: `git add` any new file, then `git commit --only -F <message file> -- <paths>`.
Never `git stash`, never `--no-verify`. Body lines at most 72 columns, no em dash, no double hyphen
in prose, no attribution line, no emoji. The report is committed alone, last, so that a red commit
holds tests only.

## The commands you verify with

Run each from the worktree, in PowerShell, one at a time.

The regression set, which takes about 45 s. The 36 paths are at lines 218 to 230 of the plan:

```powershell
$env:PYTHONPATH="src"; python -m pytest <the 36 paths> -q
```

The four `fuse_panel` callers outside that set:

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/ai/test_candles_vote.py tests/ai/test_fusion_emerging_logging.py tests/ai/test_mech_directive_flow_seam.py tests/ai/test_prompt_dimensions_directive.py -q
```

Lint, on the files a commit changed:

```powershell
python -m ruff check --no-cache <the files you changed>
```

**Before you edit anything**, run the first two. The regression set printed `1425 passed` at
2026-10-05T11:42Z on the same content, and `1425 passed in 32.93s` at 2026-10-05T22:13:21Z in
this worktree at its base. Nobody has run the four-file command, so record the count
it prints in the report; it is your baseline for the checks after C3 and C7. Stop and report if the
regression set doesn't print `1425 passed` or the four-file command has a failure. A test that
already fails is not yours to fix.

## Expected counts, in one place

These are the plan's predictions, not measurements. A different count, or a failure in a test the
step doesn't name, is a stop.

| after | regression set | file-scoped check |
| --- | --- | --- |
| C1 | `1425 passed` | `git diff --stat HEAD~1 -- src` prints nothing |
| C2 | `1 failed, 1425 passed` | `test_fusion_alignment.py`: `1 failed, 22 passed` |
| C3 | `1418 passed` | the two files: `32 passed`; the four-file count unchanged |
| C4 | `3 failed, 1420 passed` | `test_mech_directive.py`: `3 failed, 164 passed` |
| C5 | `1419 passed` | the two files: `201 passed`; `-k golden`: `23 passed` |
| C6 | failures in six files, 1419 collected | no failure outside those six files |
| C7 | `1374 passed`, 35 files | the four-file count unchanged; the greps print nothing; `6 6 True` |

## Mutations

Twelve, in the three tables of the plan, and M12 re-runs M1 to M9 on the final tree. This is the
signal path, so none is optional. For each one, the report carries: what you changed, the failing
test id, the first line of its failure message, and the restore check.

- Apply a mutation only after its green commit exists. Before you run the test, confirm the mutant
  is in the tree: `git diff --stat` names the file.
- **The named test must fail on its own assert.** A mutant that dies on an exception (a `KeyError`,
  an `ImportError`) is not killed. Report it as not yet killed and say what it would need.
- Restore with `git checkout -- <file>` for each file the mutant touched (M11 touches two). The
  restore check is `git status --short -- src tests` printing nothing. The message files and the
  report are untracked and stay.
- A mutant that survives is a stop. Don't write a new test for it.

## Rules for this leg

- Touch only the files named in the plan's Steps and deletion tables. The report and the message
  files are the only others. If a step can't go green without deleting or changing something else, stop and report.
  Deleting logic outside the list needs the operator.
- Nothing under `tests/fixtures/`, `config/`, `skills/`, `frontend/`, `alembic/`, or
  `src/booksmart/indicators/`, and no edit to the `GRID` list in `tests/ai/test_mech_directive.py`.
- Where a step says "edit" for a comment, write one or two lines that are true after the change.
  Cite D635 only where the comment explains why something is absent. No history in a comment.
- The pre-commit hook scores added test lines. If it refuses a line you only re-keyed, because that
  line already read private state before your edit, add `# hygiene: pre-existing private read`
  on the line and list it under OPEN. Don't restructure the test.
- No full test suite, no `docker` command, no database query, no image build.
- **The host clock and the deploy guard.** Before each test command, read the UTC time with
  `(Get-Date).ToUniversalTime().ToString("yyyy-MM-dd HH:mm")` and run
  `@(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*deploy.ps1*' }).Count`.
  If the count isn't 0, a deploy is running: wait five minutes and read it again. After six
  waits, or if you reach 13:25 UTC on 2026-10-06 with steps left, stop at your last commit, write
  the report's NEXT for a cold reader, and return. A fresh leg continues from your report.
  Start no test command between 13:25 and 20:00 UTC on 2026-10-06.

## The report

Create `tasks/vp-roster-removal-legs/phase1-report.md` before your first edit, with a STATUS block
at its top: `STATUS`, `LAST UPDATED`, `DONE` (each commit with its sha), `NEXT` (the one next edit
or command), and `OPEN`. Update it at every commit. Paste each timestamp from the host.

It carries, per step: the summary line of each test run, the red run's failure messages for C2,
C4, and C6 (the failing test ids for C6), the four-file baseline count, and the mutation table.

## What comes back

A short summary: the eight commits with sha and subject, the counts against the table above, the
size of the mutation table and any mutant not killed on an assert, and every OPEN item.
