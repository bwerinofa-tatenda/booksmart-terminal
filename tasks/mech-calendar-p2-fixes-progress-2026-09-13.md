STATUS: step 1 (C3 red) finished, expected failure confirmed.
LAST UPDATED: 2026-09-13T22:07:01+02:00 (commit 80deffd0 time).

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

NEXT: step 2 of the brief, C3 green: move the `_largest` call above the stale gate in
`_calendar_facts`.

DECIDED:

- The brief's code and tests are final. The leg writes them as given.
- The dispatcher runs the mutation pass and the full suite after the leg.

OPEN:

- (nothing yet)
