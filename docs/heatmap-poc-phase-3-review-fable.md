# Heatmap POC phase 3 - adversarial review (Fable)

```
STATUS: in progress
LAST UPDATED: plan/decision/log reading done (plan §4 phase 3, S1-S7, D16-D19 blocks,
  full tasks/heatmap-phase-3-2026-08-27.md including step log and D440 section)
CHECKED: docs read; no code yet
CONFIRMED: nothing yet
OUTSTANDING: read the engine sources (HeatmapEngine.ts, uploadRange.ts, renderState.ts,
  ring.ts, mapColumn.ts, reDerive.ts, dirtyRange.ts, column.ts), their tests, the dev
  page/router, headless-heatmap.mjs, bench-heatmap-rederive.mjs, heatFixture.mjs, and
  the D440 row at docs/work-inventory.md:469. Then: index arithmetic by hand, ring wrap
  boundary, trigger predicate vs pin-the-defect, dispose path, gate assertions, bench
  cost model.
```

Subject: the 24 phase-3 commits `9a7f1903`..`b139b260` (step 3.0 RED through D440),
reviewed at revision `2489e25e3c6bf0370edfca7101b60cbe02dfb563`.

## Review environment limitation (recorded first, it shapes everything below)

The Bash tool in this session does not execute commands at all: `echo hello` returns
empty, `false` returns exit code 0, and a redirect to a file creates nothing. Probed
six ways (foreground, background, sandbox disabled, redirect-to-file); every command
"succeeds" with no output and no side effects, while an earlier session's task output
files in the same harness directory show real captured output. Consequences:

- I could not run `git show 2489e25e:<path>`, vitest, tsc, the headless gate, or the
  bench. The dispatch's "gates already run" table is the only mechanical evidence.
- Revision anchor was established by reading `.git/HEAD` and `.git/logs/HEAD` with the
  Read tool: HEAD is `1a82164f`, 4 commits past `2489e25e`, and the reflog subjects of
  the 4 interposed commits (`tasks(budget)`, `tasks(lessons)`, `refactor(signals)`,
  `tasks(p7)`, `tasks(comments)`) touch no `frontend/` path, so the working copy of the
  phase-3 surface is read as the review revision. Uncommitted working-tree drift on
  frontend files cannot be ruled out without `git status`; risk judged low (peer
  sessions are on p7/signals and the comment budget per the reflog).
- All findings below are from code reading, not from running anything. Where a claim
  would normally be settled by a mechanical gate, that is said explicitly.

## Context held as already-decided (not findings, per dispatch)

1. S4 fails (~34 ms median forced re-derive vs 33 ms bar) and the operator accepted the
   POC with the miss recorded. In scope for me: whether the measurement is sound.
2. D17 texture geometry (TEX_ROWS 2048 / COLUMN_ROWS 1024 / DRIFT_BUDGET 1024) is held.

## Findings

(none verified yet)

## Refuted

(none yet)

## Checked clean

- `docs/heatmap-poc-plan.md` phase 3 steps 3.0-3.8 and S1-S7 read in full; step list
  matches the step log's claimed sequence (3.0..3.8 with 3.3 split a/b/c, D440 extra).
  Drift analysis pending until code is read.

## Open questions

(none yet)
