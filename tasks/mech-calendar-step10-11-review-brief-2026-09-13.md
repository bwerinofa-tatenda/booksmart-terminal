# Review brief: mech-calendar steps 10 and 11 plus the rev89 fixes, run 2

Dispatched to `opus-reviewer` (Opus 5 at max) on 2026-09-13 by booksmart-terminal-c4, on the
operator's order: *"actually back to the review, now on max effort you can relaunch it"*.

## Shape of this run

- **You are a single strong leg at max, which D252 makes a valid shape.** Codex has been gone since
  2026-09-12. Do not dispatch or probe a Codex leg, and dispatch no Fable leg either, because the
  operator is asked before any `fable-*` leg. So the Codex dispatch and steps 2 and 3 of your report
  procedure, which wait on the Codex leg, do not apply. Your verdict says this is a single-leg review.
- **Run 1 was stopped by the operator.** It was `opus-phase-reviewer` at xhigh. It wrote a 13-line
  skeleton to the report path at 05:26:19Z and no findings. Overwrite that file with your first write.
  Its one fact: the Bash tool was dead in that leg, so probe your own.

## Subject

- **Commits:** `50253eaa..0de67d95` on `main`, ten commits, `b18031ce` to `0de67d95`. Cite every line
  against `0de67d95` with `git show 0de67d95:<path>`. Never cite the working copy, because other
  sessions keep committing to `main`.
- **Files:** `.env.example`, `src/booksmart/ai/mech_directive.py`, `src/booksmart/ai/mech_inputs.py`,
  `src/booksmart/ai/narrative.py` (new), `src/booksmart/ai/narrative_validator.py` (new),
  `src/booksmart/ai/orchestrator.py`, `src/booksmart/config.py`, `src/booksmart/main.py`,
  `src/booksmart/options/expiration_ledger.py`, `tests/ai/test_mech_directive.py`,
  `tests/ai/test_mech_inputs.py`, `tests/ai/test_narrative_branch.py` (new),
  `tests/ai/test_narrative_validator.py` (new), `tests/fixtures/golden_config_gc.json`.
- **Plan:** `tasks/mech-calendar-plan-2026-09-08.md`, read through
  `git show 0de67d95:tasks/mech-calendar-plan-2026-09-08.md`, because the working copy gets edited
  during your run. At that revision step 10 starts at line 3101, step 11 at line 3352, and DECIDED at
  line 564 carries the calls already taken.
- **The rev89 fixes** answer findings F1 and F2 of the steps 8 and 9 review committed at `487dc2fb`.
- **Deployment:** production runs the image built from `4bff57c6`. Steps 0 to 9 are in it and this
  range is not. `AI_NARRATIVE_ENABLED` defaults to false and the operator has not ordered it on.

## Priorities, in order

1. **The flag-off live path.** Peer session 6f's deploy-safety table,
   `tasks/deploy-2026-09-12-live-gap.md:32`, labels this *mechanism*, meaning nobody tested it: the
   only flag-off change is `directive_producer` (`orchestrator.py:327`), which reads
   `result.directive is not None` in place of `provider == "mech"`; the one constructor stamping
   `provider="mech"` now carries the directive; and the value gates `mech_produced` at `:1394`, the
   candidate and veto logic through `:1468`, the fallback check at `:2841` and the persisted producer
   at `:2862`. **Establish by a test or a driven run, not by reading alone,** whether any input
   reachable in production gives a different producer, `mech_produced`, delivered text, or persisted
   row at `0de67d95` than at `50253eaa` with the flag off. Enumerate every `BriefGenerationResult`
   construction and every path that sets `directive` or `provider`. Include the fallback and repair paths.
2. **The rev89 fixes as live-path code.** `_Totals.add` in `options/expiration_ledger.py` ignores a
   midnight stamp, and `_calendar_facts` in `ai/mech_inputs.py` withholds the front facts when
   `front.as_of` falls on an earlier UTC date than the brief. Attack the date boundary: the CME Globex
   session opens the evening before its trade date, so a brief just after 00:00Z with a front snapshot
   from late the previous UTC day may be marked stale while fresh, or the reverse. Check time zones,
   DST transitions, naive against aware timestamps, and whether a real settle can carry a midnight
   stamp. Give each finding the input that breaks it.
3. **Wiring.** Does `narrative_enabled` reach every orchestrator that can take the `mech_override`
   path? Check every product and every construction site. A site that drops it is a silent defect the
   day the operator turns the flag on.
4. **`_narrate` failure handling,** around its `asyncio.timeout(_NARRATIVE_TIMEOUT_SECONDS)` block:
   cancellation (`CancelledError` is not an `Exception`), a timeout inside the provider fallback chain,
   a fallback helper that returns error text instead of raising, `None` or empty `content`, and
   whether any failure can deliver prose without the mech directive block.
5. **Validator gaps** in `ai/narrative_validator.py`. The operator's contract is that the model strings
   facts into prose and never invents numbers or facts. Find prose the validator accepts that carries
   an invented number or fact: numbers written as words, times, dates, percentages, price levels,
   ordinals, and anything `substitute` could turn into an unbound value. Judge against the plan's
   stated contract for step 10, and say where that contract is narrower than the operator's words.
6. **Test strength on both axes,** per the `pin-the-defect` skill. Sensitive: a mutant at the seam the
   user observes fails the test. Resilient: a behaviour-preserving restructure leaves it alone; the
   prefactor `142d3c50` is this range's instrument for that. The author's earlier mutation passes are
   not evidence you may cite, so attack what a test does not pin.

## Not findings: calls already recorded

- The wording of the fact lines and of `narrative.SYSTEM_PROMPT` belongs to the operator under plan
  §5.2. Report wording only where it causes a correctness defect.
- `AI_NARRATIVE_ENABLED` defaults to false, and there is no fifth `brief_mode`, both by design.
- DECIDED (xiii) to (xv): the narrated result reuses the mech parse, a pytest-timeout kill counts as
  the kill for the unbounded-await mutant, and the golden fixture gained the key on the `c0fbfcbd`
  precedent. Challenge one only with evidence that it is wrong.

## Rules

- **No edits in the shared tree** `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal` apart
  from the report. A deploy captures the working tree, so a mutant there can ship. No commit, no push,
  no `git stash`, no `git checkout --`.
- **Mutate only in the scratch worktree**
  `C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\7b595b82-5d5f-47f2-a56f-85fd75723529\scratchpad\wt-step10`,
  branch `mech-calendar-rev89-fixes`, HEAD `cabc93f9`, whose landed files are byte-identical to
  `0de67d95`. Before applying a mutant, write its exact old and new text into the report, so a kill
  mid-run leaves a record to restore from. Apply it through a script whose `finally` restores the
  bytes, prove the mutant landed, and end by recording that `git status --porcelain` in the worktree
  returns empty.
- **Tests:** `$env:PYTHONPATH="src"; python -m pytest <paths> -q -p no:cacheprovider`, run from the
  tree under test. A pytest-timeout kill prints no summary line, so read the exit code and the
  `+ Timeout +` banner. The full suite already ran at `0de67d95`: 8079 passed, 1 skipped, 26
  deselected. Re-run it only if a finding needs it.
- **No docker, no deploy, no alembic, no database.** Never open `.env.prod` or `.env.staging` with any
  tool, and never run `docker compose config`.
- **Probe your tools first:** a uniquely named side-effect file checked by its content, plus a stdout
  read-back whose empty output is impossible, such as `git rev-parse HEAD`. Label every claim you
  could not execute as analytic, at the claim.
- **Write the report incrementally** to `tasks/mech-calendar-step10-11-review-2026-09-13.md`: the
  STATUS block first, then each finding the moment it is confirmed. State the cull as raw, verified,
  and refuted.
- **Verdict:** ACCEPT, ACCEPT WITH FIXES, or REJECT. Rank findings blocker, major, minor, each with
  `file:line` at `0de67d95`, the input that breaks it, and the smallest fix. A pass means no blocker
  and no major.
