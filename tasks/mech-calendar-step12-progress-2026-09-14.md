STATUS: step 4 finished, matched.
LAST UPDATED: 2026-09-14T07:48:33+02:00, taken before this step's commit.

Brief: `tasks/mech-calendar-step12-brief-2026-09-14.md`. Worktree `wt-step12`, branch
`mech-calendar-step12`.

DONE:

- Step 0, preflight: branch line with no tracked-file line and no `??` line, HEAD on the brief
  commit, probe read back and deleted, ORIGIN inside `wt-step12`, TEST-BASE `66 passed in 6.73s`,
  ruff `All checks passed!`.
- Step 1 `9d3e20f4`, `refactor(narrative): extract the inputs snapshot parse`: TEST-BASE `66 passed in 8.06s`.
- Step 2 `84973f6d`, `tests(narrative): pin migration 0047's envelope column`: TEST-MIG `5 failed in 1.45s`.
- Step 3 `a34bb560`, `feat(narrative): add migration 0047's envelope column`: TEST-A `71 passed in 9.07s`.
- Step 4 (sha pending), `tests(narrative): pin the shadow envelope on the mech row`: TEST-ALL `25 failed, 72 passed in 12.62s`.

NEXT: step 5, RESTORE `e3f24b41`

DECIDED:

- Every change to the eight step paths comes from `git restore` off the dry commits. The leg
  writes no code and no test text.
- The dispatcher verifies the final blobs, runs the full suite, and dispatches the review after
  the leg.
- The Cline leg exited on the free daily limit for GLM 5.3 Flash after running step 0's checks,
  with nothing committed. c5 runs the same steps from step 0 in this worktree, per the plan's
  DECIDED (xlvii).

OPEN:

- (nothing yet)
