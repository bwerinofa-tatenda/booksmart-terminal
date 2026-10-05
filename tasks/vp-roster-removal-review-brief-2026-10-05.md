# Review brief: phase 1 of the `volume_profile` roster removal

Written 2026-10-05 by session `booksmart-terminal-da` for one `opus-code-reviewer` pass. This is
round one of two at most (D564).

## What to review

| Item | Value |
| --- | --- |
| Range | `decc8d77..3ffe87d8`, eight commits on branch `vp-roster-removal` |
| Read it in | `D:\bs-worktrees\bs-vp-roster`, on that branch at `3ffe87d8` |
| The request | `tasks/vp-roster-removal-2026-10-05.md`, the same text in the worktree and in the main tree. Its contract is frozen |
| The decision row | D635 in `docs/work-inventory.md`, in the main tree. Find it with `Grep` for `\*\*D635\*\*`; don't read the file from the top |
| The implementer's report | `tasks/vp-roster-removal-legs/phase1-report.md` in the worktree, 129 lines |
| Your report | `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\docs\vp-roster-removal-code-review-2026-10-05.md` |
| Why now | The merge of the branch into `main` is the critical point (the plan's D-13). The merge has the operator's go and waits for this review. No deploy is asked for |

The main tree is `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal`. Your report is the
only file you write there.

Read the plan by section, never in one call:

| Part | Lines | Why |
| --- | --- | --- |
| CONTRACT | 12 to 52 | six deliverables, checks C1 to C11, and the anti-goals |
| Premises | 53 to 101 | the claims the "no signal changes" argument rests on (P3, P4, P7, P9, P11, P17) |
| Decisions | 102 to 120 | D-1 to D-14, each with what it rejected |
| What is deleted, and what is kept | 121 to 199 | the deletion tables. The "Kept" table binds as much as the deletions do |
| Rules and the regression set | 200 to 236 | the two test commands |
| Steps C1 to C7, with their mutations | 237 to 336 | what each commit holds |
| Risks | 370 to 392 | |

## The commits

| Sha | Subject |
| --- | --- |
| `e83c4682` | `test(ai): move examples off the volume_profile key` |
| `1be72146` | `test(fusion): pin the shared level weight at 1.0` |
| `9028a0da` | `fix(fusion): drop the shared level computation` |
| `6eadba36` | `test(directive): pin that a profile finding is unread` |
| `001bcec0` | `fix(directive): stop reading the profile finding` |
| `a18f5338` | `test(ai): state the specialist roster as six keys` |
| `5e5bdefb` | `fix(ai): remove the volume_profile specialist` |
| `3ffe87d8` | `tasks: add the roster removal phase 1 report` |

Against `decc8d77` the range changes 29 files, with 384 lines added and 1,011 deleted.

## Scope

The plan's D-13 sets it: the ten source files under `src/booksmart/ai/` and whatever calls them
or is called by them directly, with the tests in the range. Never the whole project.

The ten: `mech_dimensions.py`, `mech_directive.py`, `orchestrator.py`, `prompt_builder.py`, and
under `specialists/` the files `__init__.py`, `adapters.py`, `contract.py`, `fusion.py`,
`registry.py`, and `runtime.py`.

## Where a defect costs the most

Rank your time by these, in this order.

1. **The claim that no signal changes** (contract deliverable 2). The mechanical panel is the
   live one on all three products. Attack the claim at the three places the range touches the
   signal path:
   - R8 in `mech_directive.py`, with its finding clause deleted. Deliverable 3 says the rule is
     now no more permissive on any input. Is there an input where it is less permissive in a
     way the live system could have produced before? The plan says no, because the deleted
     classifier only ever returned a DEFER.
   - `_select_invalidation`, with its `vp_level` parameter deleted. Could a live finding ever
     have carried a level there?
   - `fuse_panel` in `fusion.py`, with `level_grid` and the shared level call deleted. Does
     the score, the counted set, or `shared_level_weight` differ for any panel the live path
     builds? The field must still read 1.0.

   The oracle is `tests/fixtures/mech_directive_golden_df7beb31.json` with the `GRID` list in
   `tests/ai/test_mech_directive.py`. Confirm neither changed in the range, and that the 23
   golden cases still exercise the code that changed.
2. **A reader the removal missed.** Anything that still iterates seven keys, indexes a map by
   `volume_profile`, or counts on a seventh finding row: the orchestrator's persistence of
   findings, the history and WebSocket payloads, the digest and parity denominators,
   `assert_matrix_consistency`, and the prompt builder. The contract's C1 and C2 greps pass,
   so look for what a grep on those names can't see: a length, an index, a literal 7, a key
   list built somewhere else. The frontend is out of scope for edits, but a payload shape that
   would break it is a finding.
3. **The new image against the mounts as they are.** `config/` and `skills/` are bind-mounted
   live, and phase 1 changes neither. `skills/specialists/volume_profile.md` stays on disk
   until after the deploy, and the `config/templates/` files may still name the key. Does the
   code at `3ffe87d8` start and run a cycle with those files unchanged? A loader that raises on
   an unexpected skill file or an unknown key would crash-loop all three products. Read the
   loaders; don't run a container.
4. **Whether the tests can fail.** This is the signal path, so the full mutation routine
   applies. The implementer reports twelve mutants, each killed on the named test's own
   assert (M1 to M11, and M12 as nine re-runs on the final tree). Nobody has checked that.
   Apply mutants of your own at the seam a user observes (the directive's decision fields,
   the fused panel, the roster's key set) and not at the line a test names. Check the kept
   tests that pin "a stray finding under the key can't vote" (the plan's Kept table) the same
   way.
5. **Two test deletions the plan didn't list for their step**, both in
   `tests/ai/test_mech_dimensions_volume_profile.py`, which the plan deletes whole at C7:
   - `9028a0da` drops the `fuse_shared_level` import and deletes
     `test_the_co_location_weight_is_unchanged_by_deferring`.
   - `001bcec0` deletes `test_r8_is_the_only_rule_that_reads_the_volume_profile_state`.

   The end state is the plan's. The question for you is whether either test guarded
   something that survives the removal and is now unpinned. The second one counted reads of
   the finding in the source; say whether "no rule reads a profile finding" is pinned by
   behaviour at the tip.

## Already known, so don't report it again

- The brief told the implementer to stop at a file outside its step's list, and it edited
  instead (item 5 above). Report the consequence if there is one, not the process.
- Three of the implementer's counts are 1 or 2 under the plan's predictions (C3, C4, C5). The
  two early deletions account for them. C7's `1374 passed` over 35 files matches the plan.
- A comment at `src/booksmart/indicators/volume_profile/config.py:45` and one in
  `config/templates/gc-default.yaml` still name `classify_volume_profile`. The plan's D-11
  leaves both.
- Between the deploy and the Intel redesign, the terminal's VOLUME-PROFILE card reads
  `no reading` (D-10).
- `5e5bdefb`'s body says "tests and fixtures" and no fixture file changed.
- The implementer's M8 needs all three `_EVIDENCE_SENTENCE` rows changed on the final tree.

## What this session measured at `3ffe87d8`

| Check | Result | When |
| --- | --- | --- |
| `PYTHONPATH=src python -m pytest tests -q` in the worktree | `9172 passed, 1 skipped, 26 deselected`, exit 0 | ended 2026-10-05T22:44:53Z |
| `python -m ruff check --no-cache src scripts tests` | `All checks passed!` | 2026-10-05T22:43Z |
| Contract checks C1, C2, C3, C10, C11 | pass | before 2026-10-05T22:40:46Z |
| C4, the golden cases | `23 passed, 144 deselected` | the same |
| The roster check | `6 6 True` | the same |
| Commits on `main` since `decc8d77` under `src`, `tests`, `scripts`, `config`, `skills`, `pyproject.toml` | 0 | 2026-10-05T22:43Z |

## What you may run

- **Mutants go in `D:\bs-worktrees\bs-vp-roster` and nowhere else.** Revert each with
  `git checkout -- <path>`, and leave
  `git -C D:\bs-worktrees\bs-vp-roster status --short --untracked-files=no` printing nothing.
  Eight untracked `roster-msg-*.txt` files sit at the worktree root; leave them.
- File-scoped pytest only, from the worktree in PowerShell with `$env:PYTHONPATH="src"`. The
  regression set is the 35 paths at lines 218 to 230 of the plan, without the first path,
  which no longer exists. The implementer's counts at the tip are `1374 passed` for it and
  `28 passed` for the four `fuse_panel` callers at line 235; this session didn't re-run
  either alone. The 1,425-test baseline took 33 s.
- `python -m ruff check --no-cache` on the files in the range.
- No full suite: the result above stands for the tip. No docker command, no database read,
  nothing under `frontend/`, and never open `.env.prod` or `.env.staging`.
- **The host clock and the deploy guard.** Before each test command, run
  `@(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*deploy.ps1*' }).Count`.
  If it doesn't print 0, a deploy is running: wait five minutes and read it again. Start no
  test command between 13:25 and 20:00 UTC on 2026-10-06. Read the time with
  `(Get-Date).ToUniversalTime().ToString("yyyy-MM-dd HH:mm")`; the host's local clock is two
  hours ahead of UTC.

## What comes back

Findings ranked blocker, major, or minor, each with its `file:line` at `3ffe87d8` and the
command behind it, or the label analytic where you couldn't run one. Say for each mutant
whether you applied it or argued it. Report a suspicion you refuted, with what you checked.
Write the report file as you go, status block first. This session batches the findings into
one fix brief, so describe a fix in one line and don't apply it.
