# Review brief: mech-calendar priority 2 fixes for `C3`, `C4` and `C2`

Dispatched to `opus-reviewer` (Opus 5 at max) on 2026-09-13 by booksmart-terminal-c5. Reviewers on
this plan run at max effort by the operator's standing order.

## Shape of this run

- **You are a single strong leg at max, which D252 makes a valid shape.** Codex has been gone since
  2026-09-12. Dispatch or probe no Codex leg and no Fable leg, because the operator is asked before
  any `fable-*` leg. The steps of your procedure that wait on a second leg don't apply, and your
  verdict says this is a single-leg review.
- **You review the dispatcher's dry run of the implementer brief, not the implementer's commits.** A
  GLM leg is writing the same brief right now in its own worktree. The dry run applied the brief's
  exact code, so it is the code that leg is told to write, and the dispatcher compares the leg's final
  blobs with the dry run's before anything lands.

## Subject

- **Commits:** `9d464c0d..77028a54` on the local branch `mech-calendar-p2-fixes-dry`: six commits
  from `f54f717e` to `77028a54` in three red-green pairs. Cite every line against `77028a54` with
  `git show 77028a54:<path>`.
- **Files:** `src/booksmart/ai/mech_inputs.py` and `tests/ai/test_mech_inputs.py`.
- **The findings being fixed:** C3 (major), C4 (minor) and C2 (open) in
  `tasks/mech-calendar-step10-11-review-2026-09-13.md`.
- **Plan:** `tasks/mech-calendar-plan-2026-09-08.md`, read through
  `git show 01b898c8:tasks/mech-calendar-plan-2026-09-08.md`, because the working copy gets edited
  during your run. DECIDED at line 564 carries the calls, and (xxxiv), (xxxv) and (xxxviii) to (xli)
  are this fix's. The implementer brief is `tasks/mech-calendar-p2-fixes-brief-2026-09-13.md` at
  `01b898c8`.
- **Deployment:** production runs the image built from `4063a247`, deployed at 19:22Z, which
  carries steps 10 and 11 and none of these fixes. `AI_NARRATIVE_ENABLED` defaults to false.

## Priorities, in order

1. **The three rules at their boundaries.** C3 withholds the largest block of a ledger polled on an
   earlier UTC date. C4 decides SETTLED again at the brief clock for a stamped front. C2 settles a
   stampless front when the product has a cash session, the front expires on the brief's ET date and
   the ET clock is at or past `cash[1]`. Attack DST transitions, naive against aware clocks, the
   20:00 to 24:00 ET window where the UTC date has already rolled, days that close early, weekends and
   holidays, a product with no cash session, and a stale ledger read after its settle. Give each
   finding the input that breaks it.
2. **Reason precedence.** The override withdraws the ratio only when the poll published no reason.
   `derive_front_context` (`expiration_ledger.py:366-374`) ranks the pool reason first, then SETTLED,
   then `GAMMA_MEDIAN_NOT_POSITIVE`, then dark volume. The guard keeps the pool reason ahead of
   SETTLED as intended, and it also keeps the two reasons the ledger ranks below SETTLED, so a read
   after the settle can print one of those where the ledger would print `settled`. The dispatcher
   saw this after the brief went out. Rule on whether it is a defect, its severity given that the
   ratio is withheld either way, and the smallest fix.
3. **What reaches a trader.** State whether the changed facts reach delivered brief text with
   `AI_NARRATIVE_ENABLED` off, citing the path, because that decides how soon the fix must deploy.
4. **Test strength on both axes,** per the `pin-the-defect` skill. Sensitive: a mutant at the seam the
   user observes fails a test. Resilient: a behaviour-preserving restructure leaves the tests alone.
   The staleness test's changed arrange is recorded in (xl) as an ARRANGE edit. The dispatcher's
   eleven mutants in (xli) aren't evidence you may cite, so attack what the tests don't pin.

## Not findings: calls already recorded

- The wording of the fact lines belongs to the operator. Report wording only where it causes a
  correctness defect.
- The regular 16:00 close on a day that closes early and the AM-settled monthly limit are recorded in
  (xxxix), with a row due at the 4.1 close. Challenge either only with evidence that it's wrong.

## Rules

- **No edits in the shared tree** `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal` apart
  from the report. A deploy captures the working tree, so a mutant there can ship. No commit, no push,
  no `git stash`, no `git checkout --`.
- **Don't touch the implementer's worktree** `<scratchpad>\wt-p2fix` or its branch
  `mech-calendar-p2-fixes`.
- **Mutate only in the dry-run worktree**
  `C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\7b595b82-5d5f-47f2-a56f-85fd75723529\scratchpad\dry-p2fix`,
  detached at `77028a54`. Before applying a mutant, write its exact old and new text into the report,
  so a kill mid-run leaves a record to restore from. Apply it through a script whose `finally`
  restores the bytes, prove the mutant landed, and end by recording that `git status --porcelain` in
  that worktree returns empty.
- **Tests are file-scoped only,** because an implementer leg shares the host: no full suite.
  `$env:PYTHONPATH="src"; python -m pytest <paths> -q -p no:cacheprovider`, run from the tree under
  test. A pytest-timeout kill prints no summary line, so read the exit code.
- **No docker, no deploy, no alembic, no database.** Never open `.env.prod` or `.env.staging` with any
  tool, and never run `docker compose config`.
- **Probe your tools first:** a uniquely named side-effect file checked by its content, plus a stdout
  read-back whose empty output is impossible, such as `git rev-parse HEAD`. The Bash tool was dead in
  the dispatching session, so expect to use PowerShell. Label every claim you couldn't execute as
  analytic, at the claim.
- **Write the report incrementally** to `tasks/mech-calendar-p2-fixes-review-2026-09-13.md`: the
  STATUS block first and kept current, then each finding the moment it's confirmed. State the cull as
  raw, verified, and refuted.
- **Verdict:** ACCEPT, ACCEPT WITH FIXES, or REJECT. Rank findings blocker, major, minor, each with
  `file:line` at `77028a54`, the input that breaks it, and the smallest fix. A pass means no blocker
  and no major.
