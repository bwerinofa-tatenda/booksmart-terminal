STATUS: complete
LAST UPDATED: 2026-10-04
DONE: steps 1 to 3 committed, LK1 to LK7 run and reverted, worktree clean
NEXT: none (review/merge is the caller's)
OPEN: none

# Report: save a posted key under its late time too

Worktree `D:\bs-worktrees\bs-news-marks`, branch `news-marks-fix`, started at `a0c75e79`.

## Steps

| Step | Command | Summary line | Commit |
|---|---|---|---|
| 1 red | `pytest tests/test_calendar_posted_state.py -q` | `3 failed, 6 passed` (each on the assert that starts "a rolled-back image looks") | |
| 1 lint | `ruff check --no-cache tests/test_calendar_posted_state.py` | `All checks passed!` | `c8a75282` |
| 2 green | `pytest tests/test_calendar_posted_state.py -q` | `9 passed` | |
| 2 neighbours | `pytest tests/test_economic_calendar.py tests/test_calendar_actual_capture.py tests/test_wp10_fix_c_esnq.py -q` | `103 passed` | |
| 2 lint | `ruff check --no-cache src/booksmart/news/calendar.py tests/test_calendar_posted_state.py` | `All checks passed!` | `485578e5` |
| 3 docstring | same two pytest commands | `9 passed`, `103 passed` | `00d7ab6e` |

## Mutants (test file `tests/test_calendar_posted_state.py`, id `test_an_actual_posted_after_the_fix_is_saved_under_both_times[...]`)

| Mutant | Summary line | Failed ids | Result |
|---|---|---|---|
| LK1 | `3 failed, 6 passed` | summer-four-hours, winter-five-hours, late-key-on-the-next-day (late-key assert) | killed |
| LK2 | `1 failed, 8 passed` | winter-five-hours | killed |
| LK3 | `2 failed, 7 passed` | summer-four-hours, late-key-on-the-next-day | killed |
| LK4 | `3 failed, 6 passed` | summer-four-hours, winter-five-hours, late-key-on-the-next-day | killed |
| LK5 | `1 failed, 8 passed` | late-key-on-the-next-day | killed |
| LK6 | `3 failed, 6 passed` | summer-four-hours, winter-five-hours, late-key-on-the-next-day (true-key assert, which starts "this image looks") | killed |
| LK7 | `3 failed, 6 passed` | summer-four-hours, winter-five-hours, late-key-on-the-next-day (late-key assert) | killed |

All seven killed as the brief expected. After each revert `git status --porcelain` printed nothing.

## End state

`git log --oneline -4`:

```
00d7ab6e docs(news): say a sweep starts a polling check
485578e5 fix(news): save a posted key under its late time too
c8a75282 test(news): pin a posted key's late twin
a0c75e79 feat(chart): draw a lesser mark for a medium release
```

`git status --porcelain`: empty.

## Differences from the brief

None. Every find text matched once, every count matched. Git printed a harmless
"LF will be replaced by CRLF" warning on the first commit.
