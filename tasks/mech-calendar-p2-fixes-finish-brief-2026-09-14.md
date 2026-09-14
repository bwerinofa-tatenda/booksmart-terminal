# Mech calendar priority 2 fixes: finishing brief for steps 5 to 7

Written 2026-09-14 by c5, the dispatcher, for a fresh Cline leg on `z-ai/glm-5.3-flash` at xhigh.
It finishes `tasks/mech-calendar-p2-fixes-brief-2026-09-13.md`, called the brief below, in the same
worktree `wt-p2fix` on the same branch `mech-calendar-p2-fixes`.

## Where the first leg stopped

The first leg committed steps 0 to 5, then stopped at step 6 on the brief's stop rule, which was the
right call. The progress file `tasks/mech-calendar-p2-fixes-progress-2026-09-13.md` records why under
OPEN:

1. Commit `600db5e4` carries a one-arm version of step 5's new test. The brief's test has six arms
   and two fixtures, at brief lines 321 to 396.
2. Its step 6 edit didn't match the brief's code. It was never committed and nothing of it is left.

## How you finish it

You don't type any code. The brief's step 5 and step 6 text already exists, byte for byte, in two
commits of the dispatcher's dry run of the same brief, which sit on another branch of this
repository:

- `6ea75160` holds `tests/ai/test_mech_inputs.py` as the brief's step 5 leaves it.
- `77028a54` holds both `src/booksmart/ai/mech_inputs.py` and `tests/ai/test_mech_inputs.py` as the
  brief's step 6 leaves them.

You take each file from its commit with `git restore`, check it with `git diff`, run the brief's
checks, and commit.

## Rules

- The brief's Anti-goals, Commands and Progress file sections still apply, word for word.
- One exception to the anti-goals: you may run exactly the two `git restore` commands in steps A
  and B below, and no other `git restore` or `git checkout`.
- Stop at the first mismatch. Write the command and its full output under OPEN in the progress file,
  commit the progress file alone, and end the task.

## Step 0: preflight

1. `git status --porcelain --branch` prints `## mech-calendar-p2-fixes` first, then
   `?? commit-msg.txt`, and no other line.
2. `git log --oneline -1` ends with `tasks(calendar): add the finishing brief for the p2 fix leg`.
3. Write the text `p2finish-probe-8k2w` to `leg-probe.txt` in the worktree root, then read the file
   back. Its content must be exactly that text. Delete `leg-probe.txt`.
4. ORIGIN prints a path that contains `wt-p2fix`.
5. TEST prints `1 failed, 35 passed`. That one failure is the first leg's one-arm test, which is
   the red state commit `600db5e4` left, so it's expected here.
6. LINT prints `All checks passed!`.

Step 0 makes no commit. Its results go into the progress file at step A.

## Step A: the brief's step 5 test, as a corrective red commit

1. Run `git restore --source=6ea75160 -- tests/ai/test_mech_inputs.py`.
2. `git diff 6ea75160 -- tests/ai/test_mech_inputs.py` prints nothing.
3. `git diff --stat` names `tests/ai/test_mech_inputs.py` and no other file.
4. TEST prints exactly three failures, all in
   `test_a_front_with_no_settle_stamp_has_settled_by_the_cash_close`: `[at_the_cash_close]`,
   `[after_the_cash_close]` and `[early_close_day_after_the_regular_close]`, each with `(2.5, None)`
   against `(None, 'settled')`. The summary line reads `3 failed, 38 passed`, and both arms of
   `test_a_front_context_from_an_earlier_session_date_is_withheld` pass.
5. LINT prints `All checks passed!`.
6. Update the progress file per the brief's Progress file section. Put the step 0 results in DONE
   first, then this step. Under OPEN, add one line directly below the first leg's STOP entry:
   `Resolved 2026-09-14 by the finishing leg: step A replaced the one-arm test, step B applied step 6.`
7. COMMIT A, paths `tests/ai/test_mech_inputs.py tasks/mech-calendar-p2-fixes-progress-2026-09-13.md`:

```text
tests(calendar): pin a stampless front settling at the close

CBOE blocks carry no settle stamp, and stored ES and NQ chains list
the same day expiry after 16:00 ET, so an evening brief reports a
provisional gamma ratio for a settled block. Three arms fail until
the fix lands. The controls read before the close, on the next UTC
date, and for a product with no cash session. This replaces the
one-arm test of the previous commit with the six arms the brief
gives.
```

## Step B: the brief's step 6 code

1. Run `git restore --source=77028a54 -- src/booksmart/ai/mech_inputs.py`.
2. `git diff 77028a54 -- src/booksmart/ai/mech_inputs.py tests/ai/test_mech_inputs.py` prints
   nothing.
3. `git diff --stat` names `src/booksmart/ai/mech_inputs.py` and no other file.
4. TEST prints `41 passed` and no `failed` or `error`.
5. LINT prints `All checks passed!`.
6. Update the progress file, then COMMIT B with the brief's COMMIT 6 message and paths, exactly as
   the brief gives them at its step 6.

## Step `C`: close

Run the brief's step 7 as written, except that its `git log --oneline -8` becomes
`git log --oneline -10`.
