# Leg L1 report: the acceptance tracker's count rule

Worktree `bs-vp-upgrade`, branch `vp-upgrade`, started at `102db4a3`. Plan: `tasks/vp-upgrade-implementation-2026-09-22.md`.

## 1. The shell check

First command run, per the brief:

```
PS C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade> $PSVersionTable.PSVersion.Major
5
```

The shell is PowerShell 5, so the leg ran.

## 2. The commits

| sha | subject |
| --- | --- |
| `a887eda0` | `refactor(vp): route the run's volume through one helper` |
| `9c84223d` | `test(vp): pin counting only the volume past the edge` |
| `9fddd802` | `feat(vp): add the beyond count rule to acceptance` |

Full shas: `a887eda011a35c3f29bc523cadde3bb608356cb4`, `9c84223d4335c5e38f53f40cb2d2f7d820d7e867`, `9fddd80248c6a68edd71480b51eba17d824310f8`.

## 3. Verify output

Every command run from the worktree root with `PYTHONPATH` removed first, in the form
`python -m pytest -o "pythonpath=src ." <files> -q -p no:cacheprovider`.

### S1 prefactor, before `a887eda0`

```
........................................................                 [100%]
56 passed in 1.13s
```

```
PS> python -m ruff check --no-cache src/booksmart/indicators/volume_profile/acceptance.py
All checks passed!
```

The resilience check, after the commit:

```
PS> @(git diff --name-only HEAD~1 HEAD -- tests).Count
0
```

### S2 red, before `9c84223d`

```
........................FFFFF.                                           [100%]
5 failed, 25 passed in 1.27s
```

The FAILED names, and the reason each failed, all the same one:

```
FAILED tests/test_value_area_acceptance.py::test_beyond_counts_only_volume_past_the_edge
FAILED tests/test_value_area_acceptance.py::test_beyond_excludes_a_print_at_the_edge
FAILED tests/test_value_area_acceptance.py::test_beyond_measures_from_the_anchored_edge
FAILED tests/test_value_area_acceptance.py::test_beyond_counts_below_the_low_edge
FAILED tests/test_value_area_acceptance.py::test_beyond_forgets_the_open_minute_on_reset
```

Each traceback ends at the same line, while the harness is being built:

```
        count_rule: str = "minute",
    ) -> None:
        if count_rule not in COUNT_RULES:
>           raise ValueError(f"unknown count rule {count_rule!r}")
E           ValueError: unknown count rule 'beyond'

src\booksmart\indicators\volume_profile\acceptance.py:44: ValueError
```

`test_unknown_count_rule_is_refused` passed here, as the brief predicted, because S1 already refuses
an unknown rule.

```
PS> python -m ruff check --no-cache tests/test_value_area_acceptance.py
All checks passed!
```

### S2 green, before `9fddd802`

```
..............................................................           [100%]
62 passed in 1.34s
```

```
PS> python -m ruff check --no-cache src/booksmart/indicators/volume_profile/acceptance.py
All checks passed!
```

## 4. The mutation pass

Run after `9fddd802` was committed, each mutant applied by hand, each restored with
`git checkout HEAD -- src/booksmart/indicators/volume_profile/acceptance.py`, and `git diff --stat`
confirmed empty for that file before the next mutant. The command throughout was
`python -m pytest -o "pythonpath=src ." tests/test_value_area_acceptance.py -q -p no:cacheprovider`.

| Mutant | Change | Tests that failed | Verdict |
| --- | --- | --- | --- |
| M0 | `_counted_volume` always returns `self._minute_volume` | `test_beyond_counts_only_volume_past_the_edge`, `test_beyond_excludes_a_print_at_the_edge`, `test_beyond_counts_below_the_low_edge` (3 failed, 27 passed) | killed, exactly the three predicted |
| M1 | `p > edge` becomes `p >= edge` | `test_beyond_excludes_a_print_at_the_edge` (1 failed, 29 passed) | killed, as predicted |
| M2 | `_close_minute` passes the local `edge` | `test_beyond_measures_from_the_anchored_edge` (1 failed, 29 passed) | killed, as predicted |
| M3 | below branch's `p < edge` becomes `p > edge` | `test_beyond_counts_below_the_low_edge` (1 failed, 29 passed) | killed, as predicted |
| M4 | `if count_rule not in COUNT_RULES` becomes `if count_rule in COUNT_RULES` | all 30 tests in the file (30 failed) | killed, as predicted |
| M5 | drop the `.clear()` in the rollover branch | all five `test_beyond_*` tests (5 failed, 25 passed) | killed |
| M6 | drop the `.clear()` in `reset_session` | `test_beyond_forgets_the_open_minute_on_reset` (1 failed, 29 passed) | killed, as predicted |

**No mutant survived.** No test was changed to kill one.

M5 killed more than the brief predicted. The brief names `test_beyond_counts_only_volume_past_the_edge`
as the killer, and that test did fail; the other four `test_beyond_*` tests failed with it, because a
price map never cleared at a minute boundary keeps every earlier price in the run's pool and every
minute's counted volume grows. The prediction was a subset of the truth, not a disagreement with it.

After M6:

```
PS> git status --porcelain -- src tests
```

printed nothing.

## 5. Deviations from the brief

None in the code. Three points of record:

- **Indentation of the brief's code blocks.** The three `__init__` body lines, the `_counted_volume`
  method, the `on_trade` tail, the `_counted_volume` body and the six new tests are written three
  spaces deeper in the brief than the file's own indentation. They were written at the file's
  indentation (8 spaces for a method body, 4 for a `def`), since anything else is an
  `IndentationError` against the neighbouring `self._config = config` and the other `def`s.
- **M0's exact form.** "Always returns `self._minute_volume`" was applied as a second
  `return self._minute_volume` where the two `sum(...)` lines stood, leaving the `if` in place. The
  behaviour is the one named.
- **Line length.** The new line in `on_trade` is 101 characters, past the 100 in `pyproject.toml`.
  `E501` is not in ruff's `select` list, and `python -m ruff check --no-cache` passes, so the line was
  left as written rather than reflowed.
- **One `git add` the brief did not sanction, on the report alone.** The brief's commit form,
  `git commit --only -F l1-msg-4.txt -- tasks/vp-upgrade-legs/l1-report.md`, cannot take a path git
  does not already track, so the first attempt failed:

  ```
  error: pathspec 'tasks/vp-upgrade-legs/l1-report.md' did not match any file(s) known to git
  ```

  `git add -- tasks/vp-upgrade-legs/l1-report.md` put that one file in the index, and the brief's
  commit form then worked unchanged. Nothing else was staged at any point, so no `-A` was implied and
  no other session's work could ride along. The other three commits needed no `add`, because those
  files were already tracked.

`scripts/score_ledger_output.py` was not touched: step S1b is done on main by `80928a9b`, so it was
skipped as the brief directs.

## 6. The tree at the end

Taken after the mutation pass and before this report was committed, which is the only state at which
the report's own commit does not appear in the log.

```
PS> git log --oneline 102db4a3..HEAD
9fddd802 feat(vp): add the beyond count rule to acceptance
9c84223d test(vp): pin counting only the volume past the edge
a887eda0 refactor(vp): route the run's volume through one helper
```

```
PS> git status --porcelain
?? BRIEF-L1.md
?? l1-msg-1.txt
?? l1-msg-2.txt
?? l1-msg-3.txt
?? l1-msg-4.txt
```

The five untracked files are the brief and its four message files, which arrived with the dispatch and
were never mine to commit. Nothing under `src` or `tests` is outstanding.

Both edited files kept their CRLF line endings throughout: `acceptance.py` read 222 CRLF and 0 bare LF
before the leg, and 242 CRLF and 0 bare LF after it; `test_value_area_acceptance.py` read 548 and 0
before, and 610 and 0 after.

## What the dispatching session still owes

The full suite. This leg ran only the two files the brief named, and never the whole tree.
