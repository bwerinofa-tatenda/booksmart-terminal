# Review brief: both layers of the volume profile upgrade

Written 2026-10-05 for one `opus-code-reviewer` pass. This is round one of two at most (D564).

## What to review

| Item | Value |
| --- | --- |
| Range | `102db4a3..3b514c8d`, 50 commits on branch `vp-upgrade` |
| Read it in | `C:\Users\Tatenda Bwerinofa\Projects\bs-vp-verify`, detached at `3b514c8d` |
| The request | `tasks/vp-upgrade-implementation-2026-09-22.md` in the main tree, `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal` |
| Your report | `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\docs\vp-upgrade-l2-review.md` |
| Why now | The merge of `vp-upgrade` into `main` is the critical point. It waits for the operator's go, and this review comes before the ask |

The plan is long, so read it by section and not from the top: `## CONTRACT` (deliverables, checks,
and anti-goals), `## Premises`, `## Decisions` (I1 to I27), and under `## Steps` the legs L1, L2a,
L2b, L2c, and L2e. Three later fixes each have their own brief under `tasks/` in the main tree:

| Leg | Brief | What it fixed |
| --- | --- | --- |
| L2g | `vp-overflow-exclusion-brief-2026-10-05.md` | Parity leaves the queue overflow spans out, on both sides (D626 in `docs/work-inventory.md`, which amends contract check 7) |
| L2h | `vp-phase-wiring-fix-brief-2026-10-05.md` | The pooling of a verdict kind's runs, the fit medians, and the bar re-score |
| L2i | `vp-r8-standing-fix-brief-2026-10-05.md` | What stands at an R8 WAIT, the signals join, and the WAIT total |

## Scope

Decision I25 sets it: the files the legs touched and whatever calls them or is called by them
directly. Never the whole project.

| File | Lines in the range | What it is |
| --- | --- | --- |
| `src/booksmart/indicators/volume_profile/acceptance.py` | 24 changed | The live acceptance rule. It opens the episodes that the bias ledger files, so it's on the signal path |
| `tests/test_value_area_acceptance.py` | 66 changed | Its tests, 30 at the head |
| `src/booksmart/research/acceptance_replay.py` | 696 new | The replay's pure half |
| `tests/research/test_acceptance_replay.py` | 524 new | 31 tests |
| `src/booksmart/research/acceptance_scoring.py` | 254 new | The scoring |
| `tests/research/test_acceptance_scoring.py` | 261 new | 27 tests |
| `scripts/replay_value_area_acceptance.py` | 1,552 new | The phases: `parity`, `fit`, `holdout`, `r8`, and `bar`. It only reads the database |
| `tests/scripts/test_replay_value_area_acceptance.py` | 543 new | 28 tests |

Out of scope: the reports under `tasks/vp-acceptance-replay/` as prose, the leg reports under
`tasks/vp-upgrade-legs/`, and `fit.json` as data. Read them where a finding needs one as evidence.

## Where a defect costs the most

Rank your time by these, in this order.

1. **The claim that the merge changes no live behaviour.** The plan says layer 1 is inert in
   production by construction: the tracker takes a count rule that defaults to the rule in force
   (premise 40, contract deliverable 1, and the last anti-goal). The change to `acceptance.py` is
   the only product code a running process loads. Attack the claim: at each shipped product's
   config, does the rule open, promote, or invalidate any episode differently from the code at
   `102db4a3`? This is the one file where the full mutation routine applies. Deliverable 2 (S1b)
   isn't in the range because `80928a9b` did it on `main` before the base; that is recorded in
   the plan's DONE.
2. **The numbers the decision row carries.** The holdout has been read and nothing is tuned after
   it (I15, I17). Check that the verdict a kind gets in `_holdout_kind` and `_phase_holdout` is the
   one I13 to I15 define, that the holdout can't run on a `fit.json` that isn't committed and
   unchanged, and that the parity exclusion counts what D626 says.
3. **The bar phase, which has never run.** `_phase_bar`, `_rescore`, `_run_keys`, `_coverage`,
   `assemble_bar_sessions`, and `prints_from_bar`. The session runs it next, one product per run,
   so a defect you find by reading saves a run. I21 is its decision.
4. **What stands at a WAIT** (`_wait_session`, `_standing`, `_wait_rows`). The rule is I20, as the
   plan's DECIDED of 2026-10-05T05:35Z reads it.

## Already known, so don't report it again

- Seven defects of the script, found by running it and fixed: four by leg L2h and three by leg
  L2i. Their reports name them. Report one only if its fix is wrong or its test can't fail.
- Every reference kind fails the holdout. That is the measurement's result, not a defect.
- An `r8` run with `--product GC` prints the WAIT total of every product (`l2i-report.md`).
- `r8-overlap.md` prints "1 WAITs" for gold.

## What you may run

The host has under 1 GB of physical memory free, and another session has a deploy waiting on
memory. So:

- **Edit nothing in `C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade`.** The session runs
  measurement phases from that worktree, and a mutant there would be measured. Apply every mutant
  in `bs-vp-verify`, revert it with `git checkout -- <path>`, and leave
  `git -C "C:\Users\Tatenda Bwerinofa\Projects\bs-vp-verify" status --short --untracked-files=no`
  printing nothing.
- File-scoped pytest only, from `bs-vp-verify` in PowerShell with `$env:PYTHONPATH="src"`. The
  baseline at `3b514c8d`, measured 2026-10-05T05:56Z: the four test files above together give
  `116 passed`.

  ```powershell
  python -m pytest tests/test_value_area_acceptance.py tests/research/test_acceptance_replay.py tests/research/test_acceptance_scoring.py tests/scripts/test_replay_value_area_acceptance.py -q -p no:cacheprovider
  ```

- `python -m ruff check --no-cache` on the eight files.
- `python scripts/replay_value_area_acceptance.py --help`, and no phase of it.
- No full suite, no docker command, no database read, nothing under `frontend/`, and never open
  `.env.prod` or `.env.staging`.

## What comes back

Findings ranked blocker, major, or minor, each with its `file:line` at `3b514c8d` and the command
behind it, or the label analytic where you couldn't run one. Say for each mutant whether you
applied it or argued it. Write the report file as you go, status block first. The session batches
the findings into one fix brief, so describe a fix in one line and don't apply it.
