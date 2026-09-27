# First screen, review round 1: the fix brief

The findings of `docs/first-screen-code-review.md` (step 6.3, range `543a32df..15412d95`),
adjudicated by the dispatching session on 2026-09-26. Each fix goes first into the plan
`tasks/first-screen-2026-09-25.md`, by the planner, as 6.3 says: edit each file's block where it
stands, note the blob ids it supersedes, and write the steps as `### Phase R1: review fixes`, which
`python first_screen_brief.py R1` turns into the implementer's brief. Then a Cline leg makes the
commits, as in phases 1 to 5.

## Decisions (the session's, not the operator's)

1. **Finding 1 (major), fixed.** The tests have to see the wiring. Do what the review's fix
   paragraph says (review lines 79 to 82): stats-fixture sessions whose prior-session extreme is the
   only level in reach and whose norms differ by session; a bracket case with `reach / d != 2` and a
   touch before the last bar; a mirrored firing for F1, F4 and A5; an A4 case with a prior session.
   Each of the review's 15 surviving mutants (review lines 28 to 42; the driver that applied them is
   `review_mutants.py` in the dispatching session's scratchpad) becomes a row of the mutation table
   with the test that kills it. A mutant you judge equivalent is argued in Working notes, never
   dropped silently.
2. **Finding 2 (major), fixed.**
   - `CODE` covers every module file whose code decides the result: at least the review's table
     (`signal_outcomes`, `score_state_expectancy`, `episode_outcomes`, `construction`, the
     `products` package, `replay_ledger`). You decide the exact list and whether it is file paths
     or directories, from the imports.
   - `holdout_gate` diffs from the head the discovery ran at (the `Code at <head>` line the results
     section records), not from the commit that last touched the CSV. Then decide whether 6.7's
     manual diff is still needed, and edit 6.7 to match.
   - P7's six numbers (tick and T3 for GC, ES and NQ) are checked at run time, and a difference
     refuses the run (answer E of P15), because a test protects only the runs that follow a test
     run. The refusal gets a test.
   - `holdout_gate` gets a committed test before anything edits it (review lines 189 to 198):
     small, with a fake `git_lines`, covering each refusal and the `committed` computation.
3. **Finding 3 (minor), measured first.** The review's `sqrt(2)` is analytic. Measure it: simulate
   `tc` under a null (an arm whose trades and controls come from the same distribution, with a
   session effect, at this screen's `G` and `n`) and report the false-pass rate at the bar next to
   the nominal `0.05 / 132`. If it is materially above nominal, amend P11 with a corrected SE: the
   CONTRACT is frozen, so the change carries `**AMENDED:** Dnnn <reason>` inside the block, in the
   same commit, with the `Dnnn` row allocated in `docs/work-inventory.md` (grep for the highest
   `**Dnnn**`, take the next straight before the edit, and commit that append path-scoped at
   once). If it is not, correct row 32's reasoning and record the measurement. Either way, the
   numbers go in Premises.
4. **Finding 4 (minor), fixed.** No discovery trade or control reads a bar of a holdout session.
   Choose the mechanism, for example capping the tape at the half's boundary so that the window is
   incomplete and the firing drops under the existing rule, and say whether it amends a P rule. If
   it does, the same AMENDED procedure applies.
5. **Finding 5 (taste), not taken.** The suggested replacement asserts on the rendered rows of the
   permutation table, which is no stronger under the testing rules than the recorded calls. The
   `startswith` asserts are harmless, and the review itself keeps the SQL substrings. One line in
   Working notes.
6. **Rows 63, 69, and 70.** The review agrees no test is needed for the early exits or the
   rendering. `holdout_gate` is covered by decision 2.

## What the plan must carry after the round

- The superseded and new blob ids for every file that changes, and the leg's expected outputs
  (extractor lines, red and green pytest counts, ruff).
- The new counts wherever a count appears: 6.2's `killed N of N`, 6.4's baseline plus the new
  total, 6.5's pytest count, Premises rows that state counts, and CONTRACT check 1 if it names one.
- A red commit before each green commit wherever behaviour changes (decisions 2 and 4, and 3 if it
  amends). A test-only change (decision 1) has no red state against correct code; its evidence is
  the mutants it kills, so say that in the step.
- Every leg command finishes inside Cline's 30,000 ms cap, file-scoped. The full suite and the full
  mutation table stay with the session (6.4 and 6.2).

## Constraints

- **Host memory is short.** Claude Code stopped the session's 6.2 run at 54 of 89 mutants for low
  memory (2,481 MB free of 16,075). In your scratch clone, run test files one at a time, and run
  only the mutants whose file or killing test changes, one at a time. Don't run the whole suite or
  the whole table; the session does both.
- **Anti-goals:** the CONTRACT's anti-goals hold. No arm rule, threshold, window, or cell changes
  except where a decision above names it. No product code, no database, no docker.
- **The plan file is yours for the run.** Keep the STATUS block's existing lines, and log your
  progress in its `NEXT` and `DONE` as you go. Commit path-scoped (`git commit --only -F <msg> --
  <paths>`), in the repo's commit style (lowercase `tasks(screen):` prefix, subject at most 72
  characters, no em dash, no AI attribution), whenever a section is finished, so a dead run leaves
  its work behind. Another session shares this tree: never `git add -A`, never `git stash`.
