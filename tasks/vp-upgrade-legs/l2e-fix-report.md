# Leg L2e-fix report: the replay's row lists, minute order, and the refusal test

Worktree `bs-vp-upgrade`, branch `vp-upgrade`, started at `bbd77c17`. Brief: `BRIEF-L2e-fix.md`.

## 1. The shell check

First command run, per the brief:

```
PS C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade> $PSVersionTable.PSVersion.Major
5
```

The shell is PowerShell 5, so the leg ran. The second precondition held too: `git rev-parse --short
HEAD` printed `bbd77c17`, and `git status --short` listed only the briefs and the message files, all
untracked.

## 2. The commits

| sha | subject |
| --- | --- |
| `b1d111f8` | `test(vp): pin the replay's minute order and row lists` |
| `7e0a5fe5` | `fix(vp): replay each session's minutes in time order` |
| `d390e13e` | `test(vp): keep the refusal test off the database` |

Two files changed over the three commits, 67 insertions and 6 deletions:

```
 scripts/replay_value_area_acceptance.py            | 10 ++--
 tests/scripts/test_replay_value_area_acceptance.py | 63 +++++++++++++++++++++-
 2 files changed, 67 insertions(+), 6 deletions(-)
```

Each commit was written with `git commit --only -F <message file> -- <paths>`, one message file per
commit, held outside the worktree and deleted after. No `--no-verify`, no `git add`, no stash.

## 3. Step 1, the red state

Both find blocks in the test file were replaced verbatim, and the three new tests went in ahead of
`test_current_cme_day_start_reads_summer_and_winter`. No `I001` came back from ruff, so the
`--fix` fallback was not needed.

```
> python -m pytest -o pythonpath=src tests/scripts/test_replay_value_area_acceptance.py -q -p no:cacheprovider
......FFF.....                                                           [100%]
...
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_a_session_keeps_its_minutes_in_time_order
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_a_bar_session_keeps_its_minutes_in_time_order
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_replay_reads_each_tape_as_a_flat_list_of_rows
3 failed, 11 passed in 1.02s
```

The three failures are the three new tests, each on the cause the brief predicted:

- `test_a_session_keeps_its_minutes_in_time_order` on its `assert`, minutes out of order:
  `At index 0 diff: datetime.datetime(2026, 9, 10, 14, 7, tzinfo=datetime.timezone.utc) !=
  datetime.datetime(2026, 9, 10, 14, 0, tzinfo=datetime.timezone.utc)`
- `test_a_bar_session_keeps_its_minutes_in_time_order` on its `assert`, the same defect through the
  bar path: `At index 0 diff: datetime.datetime(2026, 9, 10, 14, 6, tzinfo=datetime.timezone.utc) !=
  datetime.datetime(2026, 9, 10, 14, 5, tzinfo=datetime.timezone.utc)`
- `test_replay_reads_each_tape_as_a_flat_list_of_rows` on the nesting, with the wrapped lists
  visible in the traceback as `print_rows = [[{...}, {...}]]`:
  `scripts\replay_value_area_acceptance.py:168: TypeError: list indices must be integers or slices,
  not str`

```
> python -m ruff check --no-cache tests/scripts/test_replay_value_area_acceptance.py
All checks passed!
```

## 4. Step 2, the fix

Both replacements went in verbatim: the three `_busiest_by_day` lines now sort the minutes by start
before handing them to `Session`, and `_replay` passes the three `_for_contract` lists through
unwrapped.

```
> python -m pytest -o pythonpath=src tests/scripts/test_replay_value_area_acceptance.py -q -p no:cacheprovider
..............                                                           [100%]
14 passed in 0.79s

> python -m pytest -o pythonpath=src tests/research/test_acceptance_replay.py tests/research/test_acceptance_scoring.py -q -p no:cacheprovider
..........................................................               [100%]
58 passed in 0.31s

> python -m ruff check --no-cache scripts/replay_value_area_acceptance.py tests/scripts/test_replay_value_area_acceptance.py
All checks passed!

> $env:PYTHONPATH="src"; python scripts/replay_value_area_acceptance.py --help
usage: replay_value_area_acceptance.py [-h] --phase
                                       {parity,fit,holdout,r8,bar}
                                       [--product {GC,ES,NQ,all}] [--out OUT]
...
exit 0
```

## 5. Step 3, the refusal test

`import subprocess` joined the imports, and the refusal test gained a `tmp_path` and a
`subprocess.run` guard. The `capsys` assert on the next line was outside the brief's find block, so
it stayed. The test now fails on its own assertion if a subprocess is ever started, without leaving
the process.

```
> python -m pytest -o pythonpath=src tests/scripts/test_replay_value_area_acceptance.py -q -p no:cacheprovider
..............                                                           [100%]
14 passed in 0.72s

> python -m ruff check --no-cache tests/scripts/test_replay_value_area_acceptance.py
All checks passed!
```

## 6. What differed from the brief

One thing, on the step 2 commit message, and one extra command.

**The step 2 commit message does not fit the repo's own gate.** `scripts/hooks/commit_msg_check.py`
enforces rule 6 at 72 columns (`BODY_MAX = 72`, and the check is `len(line) <= BODY_MAX`), and the
brief's two body lines measure 73 and 74:

```
commit-msg: this message does not meet the standard.
commit-msg:   rule 6: wrap the body at 72; body line(s) [1, 2] run past it
```

The brief also forbids `--no-verify`, so the message was rewrapped onto three lines with every word
kept in its original order and nothing added, cut or reworded:

```
The phases handed assemble_sessions a list wrapped in a list, and a
day's minutes came out of a set, so the tracker judged a few minutes
and dropped the rest as late.
```

The subject is unchanged and the step 1 and step 3 messages were copied exactly, as the brief wrote
them; only step 2's body needed the break moved. If the operator wants the two-line form, the gate is
what has to give, and that is a call for the operator rather than this leg.

**The extra command was a pre-validation.** Before committing, the rewrapped file was run through
the hook directly, `python scripts/hooks/commit_msg_check.py <message file>`, which printed nothing
and exited 0. That check is not in the brief's table, and it cost one short command to avoid
discovering the answer from a second refused commit.

Nothing else differed. Both Step 1 and Step 2 predicted counts matched on the first run, no verify
output had to be pasted as a surprise, and no `assert` was edited to make anything pass.

## 7. State left behind

`git status --short` after the last commit lists the same nine untracked files it listed before the
leg started, `BRIEF-L1.md`, `BRIEF-L2a.md`, `BRIEF-L2b.md`, `BRIEF-L2e-fix.md`, `BRIEF-L2e.md` and
`l1-msg-1.txt` through `l1-msg-4.txt`. The briefs were not touched, and no message file remains in
the worktree. No mutant was run; the brief reserves that for the session.
