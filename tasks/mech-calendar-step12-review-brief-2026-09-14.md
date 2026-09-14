# Review brief: mech-calendar step 12, the narrative shadow envelope

Written 2026-09-14 by booksmart-terminal-c5 for `opus-reviewer` (Opus 5 at max). Reviewers on this
plan run at max effort by the operator's standing order.

## Shape of this run

- **You are a single strong leg at max, which D252 makes a valid shape.** Codex has been gone since
  2026-09-12. Dispatch or probe no Codex leg and no Fable leg, because the operator is asked before
  any `fable-*` leg. The steps of your procedure that wait on a second leg don't apply, and your
  verdict says this is a single-leg review.
- **You review the dispatcher's dry branch.** The branch `mech-calendar-step12` replays it commit by
  commit, and `git rev-parse` gives the same blob at `e3f24b41` and at that branch's head for all
  eight paths, so a finding against the dry branch is a finding against what lands.

## Subject

- **Commits:** `a2059a69..e3f24b41` on the local branch `mech-calendar-step12-dry`: a prefactor
  `44aa04c6`, then two red-green pairs, `4b28ed6f` with `50af3716` and `341963c8` with `e3f24b41`.
  Cite every line against `e3f24b41` with `git show e3f24b41:<path>`.
- **Files:** `alembic/versions/0047_narrative_shadow_envelope.py`, `src/booksmart/ai/narrative.py`,
  `src/booksmart/ai/orchestrator.py`, `src/booksmart/core/booksmart_data_models.py`,
  `src/booksmart/signals/repository.py`, and the tests `tests/test_migration_0047_schema.py`,
  `tests/ai/test_narrative_envelope.py` and `tests/ai/test_mech_directive_wiring.py`.
- **Plan:** `tasks/mech-calendar-plan-2026-09-08.md`, read through `git show
  f5248f5c:tasks/mech-calendar-plan-2026-09-08.md`, because the working copy gets edited
  during your run. Step 12 is the section headed `### Step 12 (E). The shadow record envelope`, and it
  holds the envelope's key table. DECIDED is line 564: (xxii) to (xxxi) are this step's design calls
  and (xlvi) records the calls taken while building the dry branch.
- **Deployment:** production runs the image built from `4063a247`, which carries none of step 12, and
  migration 0047 hasn't run anywhere. `AI_NARRATIVE_ENABLED` defaults to false.

## Priorities, in order

1. **The live path.** `orchestrator.py` and `repository.py` sit on the path that persists every mech
   directive row, whether the narrative flag is on or off. Establish by a test or a driven run, not by
   reading alone, whether any input reachable in production gives a different persisted row, apart
   from `narrative_envelope`, or different delivered text at `e3f24b41` than at `a2059a69` with the
   flag off. Then, with the flag on, find any way that building or writing the envelope can raise
   and cost the row or the brief. Attack serialization into JSONB in particular: a `datetime`, a
   `Decimal`, a NumPy scalar, and a NaN or infinity in `bound_values` or `reference_price`. The unit
   tests persist through SQLite rather than Postgres, so say what a Postgres `JSONB` column would
   refuse that they can't see.
2. **Migration 0047 and its deploy order.** `scripts/deploy.ps1` migrates from the new image before
   it recreates. Check the migration against the plan's box and the 0033 and 0046 precedents, the
   schema taken from the model, and what the currently deployed image does against a database that
   already has the column. Don't run alembic in any form.
3. **The envelope's contract.** Hold `narrative.envelope` and its callers to the plan's key table and
   to (xxii) to (xxxi): every key present on every status with null standing in for an absent value,
   `version` 1, a closed status vocabulary, prose recorded after the validator but before
   substitution, `regime` taken from the directive, values in `bound_values` rather than names, and
   the first valid reference. Rejections and provider failures are in the denominator, so trace every
   way a narrative attempt can end (a validator refusal, a reply that isn't JSON, a timeout,
   cancellation, the fallback chain) and name any that writes no envelope or a wrong status.
4. **Wiring.** Both brief cycles must write the envelope. Enumerate every construction site that can
   take the `mech_override` path, and check that `mech_now` reaches `_narrate` at each one.
5. **Test strength on both axes,** per the `pin-the-defect` skill. Sensitive: a mutant at the seam the
   user observes fails a test. Resilient: a behaviour-preserving restructure leaves the tests alone,
   and the prefactor `44aa04c6` is this range's instrument for that. The dispatcher's 26 mutants in
   (xlvi) aren't evidence you may cite, so attack what the tests don't pin.

## Not findings: calls already recorded

- The wording of the fact lines and of `narrative.SYSTEM_PROMPT` belongs to the operator. Report
  wording only where it causes a correctness defect.
- `AI_NARRATIVE_ENABLED` defaults to false by design. Nothing reads the envelope to change behaviour,
  and `inputs_json` and `rules_fired` stay `Text`; both are the step's anti-goals.
- The design calls (xxii) to (xxxi) and the four calls in (xlvi). Challenge one only with evidence
  that it's wrong.

## Rules

- **No edits in the shared tree** `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal` apart
  from the report. A deploy captures the working tree, so a mutant there can ship. No commit, no push,
  no `git stash`, no `git checkout --`.
- **Don't touch the replay worktree** `<scratchpad>\wt-step12` or its branch `mech-calendar-step12`.
- **Mutate only in the dry-branch worktree**
  `C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\7b595b82-5d5f-47f2-a56f-85fd75723529\scratchpad\dry-step12`,
  on `mech-calendar-step12-dry` at `e3f24b41`. Before applying a mutant, write its exact old and new
  text into the report, so a kill mid-run leaves a record to restore from. Apply it through a script
  whose `finally` restores the bytes, prove the mutant landed, and end by recording that `git status
  --porcelain` in that worktree returns empty.
- **Tests:** `$env:PYTHONPATH="src"; python -m pytest <paths> -q -p no:cacheprovider`, run from the
  tree under test. A pytest-timeout kill prints no summary line, so read the exit code. The full suite already ran
  on `mech-calendar-step12` at `8c64c980`, whose eight step paths match `e3f24b41`: 8156 passed, 1
  skipped, 26 deselected, with uncached ruff clean. Re-run it only if a finding needs it, because
  other sessions share the host.
- **No docker, no deploy, no alembic, no database.** Never open `.env.prod` or `.env.staging` with any
  tool, and never run `docker compose config`.
- **Probe your tools first:** a uniquely named side-effect file checked by its content, plus a stdout
  read-back whose empty output is impossible, such as `git rev-parse HEAD`. The Bash tool was dead in
  the dispatching session, so expect to use PowerShell. Label every claim you couldn't execute as
  analytic, at the claim.
- **Write the report incrementally** to `tasks/mech-calendar-step12-review-2026-09-14.md`: the
  STATUS block first and kept current, then each finding the moment it's confirmed. State the cull as
  raw, verified, and refuted.
- **Verdict:** ACCEPT, ACCEPT WITH FIXES, or REJECT. Rank findings blocker, major, minor, each with
  `file:line` at `e3f24b41`, the input that breaks it, and the smallest fix. A pass means no blocker
  and no major.
