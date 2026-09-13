STATUS: step 4 (C4 green) finished, 35 passed.
LAST UPDATED: 2026-09-13T22:14:27+02:00 (commit d0b98c50 time).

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

NEXT: step 5 of the brief, C2 red: move the staleness test's fresh read before the cash close
and append `test_a_front_with_no_settle_stamp_has_settled_by_the_cash_close`.

DECIDED:

- The brief's code and tests are final. The leg writes them as given.
- The dispatcher runs the mutation pass and the full suite after the leg.

OPEN:

- (nothing yet)
