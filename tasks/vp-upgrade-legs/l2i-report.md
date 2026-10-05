# Leg L2i report: fix what the R8 overlap report counts as standing

STATUS: complete, five code commits landed and this report is commit 6
LAST UPDATED: 2026-10-05T05:40:43Z
DONE:
- 65ed37b0 test(vp): pin what stands at each wait (3 failed, 23 passed)
- 052848a6 fix(vp): bound a standing acceptance to its session (26 passed)
- 64c5edc4 test(vp): pin signals with no outcome row (1 failed, 27 passed)
- 3b3c826d fix(vp): keep signals that have no outcome row (28 passed)
- 0d5888f5 fix(vp): reconcile the wait count with the plan (28 passed)
NEXT: nothing in this leg. The caller runs the full suite and the r8 phase.
OPEN: none (see "Decided")

Base was 1ad151fd9c3c049c20b1d767646f4c4515873475, confirmed by the first command.
No phase of the script was run and no query or docker command was issued; `--help`
exited 0 after commits 2, 4, and 5. `_standing(` appears twice in the script after
commit 2, once at its `def` and once inside `_wait_rows`.

## Red runs

### Commit 1 (E): 3 failed, 23 passed

All three failures are `NotImplementedError` from the `_wait_rows` stub.

```
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_an_acceptance_stands_from_its_accepting_close_to_the_close_that_ends_it
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_a_run_left_open_at_its_session_end_stands_only_inside_that_session
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_a_wait_whose_contract_day_was_not_replayed_counts_nothing
3 failed, 23 passed in 2.83s
```

### Commit 3 (F): 1 failed, 27 passed

The failure is the first test's own assertion, `an inner join drops every signal with no
outcome row before the report can list it beside a WAIT`. The second test passed already,
as the brief says.

```
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_the_signals_query_keeps_a_signal_that_has_no_outcome_row
1 failed, 27 passed in 1.76s
```

## Green runs

| Commit | pytest | ruff | `--help` |
| --- | --- | --- | --- |
| 2 | 26 passed in 2.28s | All checks passed! | exit 0 |
| 4 | 28 passed in 2.75s | All checks passed! | exit 0 |
| 5 (final) | 28 passed in 1.36s | All checks passed! | exit 0 |

Final run, from the worktree in PowerShell with `PYTHONPATH=src`:

```
............................                                             [100%]
28 passed in 1.36s
All checks passed!
```

## Decided

- The script file has CRLF line endings. The edits kept them, and the commit diffs show only
  the changed lines (72/42, 5/3, 11/0).
- The commit bodies name I20 and the 159 of 362 count from the brief, as the brief gave them.
  The commit messages carry no attribution line, as the brief and the global rules require.
- Commit 5 counts WAITs across every product in `waits`, not only the selected ones, as the
  brief's code does. A `--product GC` run therefore prints the all-products total.
- Nothing under `src/` or `tasks/vp-acceptance-replay/` was touched. The six message files
  `l2i-msg-1.txt` to `l2i-msg-5.txt` sit untracked at the worktree root.
