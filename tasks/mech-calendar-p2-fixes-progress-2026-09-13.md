STATUS: DONE, all six commits landed on the branch
LAST UPDATED: 2026-09-14T02:16:17+02:00 (commit 3269ad04 time).

Brief: `tasks/mech-calendar-p2-fixes-brief-2026-09-13.md`. Worktree `wt-p2fix`, branch
`mech-calendar-p2-fixes`.

DONE:

- 80deffd0 step 0, preflight: branch `## mech-calendar-p2-fixes` with no tracked or untracked
  lines; HEAD ends with `tasks(calendar): brief the priority 2 fix leg`; probe bytes exactly
  `p2fix-probe-4e1d`, file deleted; ORIGIN path contains `wt-p2fix`; TEST `29 passed in 3.11s`;
  LINT `All checks passed!`. Commit subject: `tasks(calendar): record the p2 fix preflight`.
- step 1, C3 red: appended `test_a_stale_ledger_withholds_its_largest_block_too`. TEST
  `1 failed, 30 passed in 3.26s`, the only failure the
  `[after_the_utc_date_rolled]` arm on the first assert with `(False, None)` against
  `(True, 'front_context_stale')`. LINT `All checks passed!`. Commit subject:
  `tests(calendar): pin the largest block to the stale gate`.
- step 2, C3 green: moved `_largest` above the stale gate and withheld it with
  `_FRONT_STALE`. TEST `31 passed in 2.48s`. LINT `All checks passed!`. Commit subject:
  `fix(calendar): withhold the largest block of a stale ledger`.
- step 3, C4 red: appended `test_settled_is_decided_again_at_the_brief_clock` and
  `test_a_read_after_the_settle_keeps_a_reason_the_poll_already_gave`. TEST
  `2 failed, 33 passed in 3.48s`, the failures the `[at_the_settle]` and
  `[after_the_settle]` arms, each with `(1.25, 2.5, None)` against `(1.25, None, 'settled')`.
  LINT `All checks passed!`. Commit subject: `tests(calendar): pin settled to the brief clock`.
- step 4, C4 green: imported `SETTLED`, decided settled again against the read clock before
  the `CalendarFacts` return, and passed the settled decision into `front_settles_utc`. TEST
  `35 passed in 2.16s`. LINT `All checks passed!`. Commit subject:
  `fix(calendar): decide settled again when the brief reads`.
- step 5, C2 red: moved the staleness test's fresh read to 19:45Z and its `last_poll` to
  19:25Z, then appended `test_a_front_with_no_settle_stamp_has_settled_by_the_cash_close`.
  TEST `1 failed, 35 passed in 2.68s`, the new test with `(2.5, None)` against
  `(None, 'settled')`. LINT `All checks passed!`. Commit subject:
  `tests(calendar): settle an unstamped front at the cash close`.
- 2026-09-14 finishing leg step 0, preflight: `## mech-calendar-p2-fixes` first and the only
  other line `?? commit-msg.txt`; HEAD ends with `tasks(calendar): add the finishing brief for
  the p2 fix leg` (d860688d); probe bytes exactly `p2finish-probe-8k2w`, file deleted, Test-Path
  False; ORIGIN path contains `wt-p2fix`; TEST `1 failed, 35 passed`, the expected red state
  commit 600db5e4 left; LINT `All checks passed!`. No commit, per the finishing brief.
- edf97d6f finishing leg step A, corrective red: `git restore --source=6ea75160 -- tests/ai/test_mech_inputs.py`;
  diff against 6ea75160 empty; `git diff --stat` names only `tests/ai/test_mech_inputs.py`; TEST
  `3 failed, 38 passed in 3.09s`, the failures the `[at_the_cash_close]`,
  `[after_the_cash_close]` and `[early_close_day_after_the_regular_close]` arms, each
  `(2.5, None)` against `(None, 'settled')`, both arms of
  `test_a_front_context_from_an_earlier_session_date_is_withheld` passing. LINT
  `All checks passed!`. Commit subject: `tests(calendar): pin a stampless front settling at the close`.

- 3269ad04 finishing leg step B, C2 green: `git restore --source=77028a54 -- src/booksmart/ai/mech_inputs.py`;
  diff against 77028a54 over both files empty; `git diff --stat` names only
  `src/booksmart/ai/mech_inputs.py`; TEST `41 passed in 3.55s`, no failed or error. LINT
  `All checks passed!`. Commit subject: `fix(calendar): settle a stampless front at the cash close`.

```
3269ad04 fix(calendar): settle a stampless front at the cash close
edf97d6f tests(calendar): pin a stampless front settling at the close
d860688d tasks(calendar): add the finishing brief for the p2 fix leg
d272fb94 tasks(calendar): stop the p2 fix leg at a mismatched check
600db5e4 tests(calendar): settle an unstamped front at the cash close
dde189d3 fix(calendar): decide settled again when the brief reads
d0b98c50 tests(calendar): pin settled to the brief clock
da4f9982 fix(calendar): withhold the largest block of a stale ledger
762da5a1 tests(calendar): pin the largest block to the stale gate
80deffd0 tasks(calendar): record the p2 fix preflight
```

NEXT: dispatcher: verify red and green, run the mutation pass, dispatch the review

DECIDED:

- The brief's code and tests are final. The leg writes them as given.
- The dispatcher runs the mutation pass and the full suite after the leg.
- 2026-09-13: Per the operator's stop rule, the leg stopped at the first mismatched check
  instead of fixing forward. The step 5 red commit is already in history, so correcting it is
  an amend or a corrective commit, and that call is the dispatcher's.

OPEN:

- STOP, 2026-09-13. Step 5's committed test deviates from the brief, and the step 6 TEST check
  failed. Two transcription deviations, both mine:
  1. The brief's step 5 test (brief lines 321-396) is `test_a_front_with_no_settle_stamp_has_
     settled_by_the_cash_close` parametrized over SIX arms (`before_the_cash_close`,
     `at_the_cash_close`, `after_the_cash_close`, `next_utc_date_before_its_own_close`,
     `early_close_day_after_the_regular_close`, `product_without_a_cash_session`) plus the
     `_EARLY_CLOSE_QUOTES` and `_NO_CASH_SESSION` fixtures, and expects exactly THREE failures.
     Commit 600db5e4 carries a single-arm version (one read at 21:00Z, no fixtures), so the
     committed red is `1 failed, 35 passed` where the brief expects exactly three failures, and
     the commit subject is `tests(calendar): settle an unstamped front at the cash close` where
     the brief's COMMIT 5 message is `tests(calendar): pin a stampless front settling at the
     close`.
  2. The step 6 code I typed compared `now >= cash_close`, where `cash_close` is a
     `datetime.time`, instead of the brief's `et.time() >= cash[1]` with
     `front_expiration == et.date()` (brief lines 432-440). That edit was never committed.

  The check that failed (run after the step 6 edit, before the restore):

  ```
  python -c "import sys; sys.path.insert(0, 'src'); import pytest; sys.exit(pytest.main(['tests/ai/test_mech_inputs.py', '-q', '-p', 'no:cacheprovider']))"
  ```

  Output (summary and the decisive traceback; the full capture was ~48k characters and is
  middle-truncated by the shell tool, the 27 failing names are in the summary line below):

  ```
  FF.....FFF.FFFFFFFFFFFFFFFFFFFFF...F                                     [100%]
  TypeError: '>=' not supported between instances of 'datetime.datetime' and 'datetime.time'
  src\booksmart\ai\mech_inputs.py:298: TypeError
  27 failed, 9 passed in 3.96s
  ```

  The brief expects step 6 TEST to print no failures.

  State after the stop: `git checkout -- src/booksmart/ai/mech_inputs.py` restored the file to
  commit 600db5e4, so the tree carries only the step 5 red state. Verified at that state:
  TEST `1 failed, 35 passed in 2.63s` (the deviating single-arm test, the expected red for what
  is committed) and LINT `All checks passed!`. `git status --porcelain` prints only
  `?? commit-msg.txt`, which step 0 recorded.

  Resume path, in order: (1) rewrite step 5's test to the brief's six-arm version verbatim
  (brief lines 321-396), rerun the red check and confirm exactly three failures
  (`at_the_cash_close`, `after_the_cash_close`, `early_close_day_after_the_regular_close`,
  each `(2.5, None)` against `(None, 'settled')`) and both arms of the staleness test passing;
  (2) decide amend-versus-corrective-commit for 600db5e4 and retitle it to the brief's COMMIT 5
  message; (3) apply the brief's step 6 code verbatim (brief lines 432-440), expecting no
  failures; (4) run step 7 close as written.

Resolved 2026-09-14 by the finishing leg: step A replaced the one-arm test, step B applied step 6.
