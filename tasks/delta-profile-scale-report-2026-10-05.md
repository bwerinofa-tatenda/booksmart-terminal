# Report: delta tip at 12x (D630)

STATUS: complete
LAST UPDATED: 2026-10-05
DONE: red 873eb78b (profileBand.test.ts only); green 761086f7 (profileBand.ts only). Base 7f84347a1f9739e7c0f65c058d9e513df6b2256b on delta-scale-12.
NEXT: caller's gates (npx tsc -b, whole vitest run), then merge.
OPEN: none

## Commits

| Phase | sha | subject |
|---|---|---|
| red | 873eb78b | test(chart): pin the delta tip at twelve times its scale |
| green | 761086f7 | fix(chart): draw the delta tip at twelve times its scale |

## Commands

- `git -C D:\bs-worktrees\bs-heatmap-look rev-parse HEAD` -> 7f84347a1f9739e7c0f65c058d9e513df6b2256b; branch `delta-scale-12`; status clean.
- Deploy guard before every vitest run (three runs) -> 0 each time.
- Step 0, three-file vitest on the base: profileBand.test.ts 35 passed, draw.test.ts 99 passed, ChartEngine.test.ts 152 passed; 3 files, 286 tests.
- Step 1, `npx vitest run src/features/chart/engine/profileBand.test.ts` -> `Tests  2 failed | 33 passed (35)`.
- `python scripts/hooks/commit_msg_check.py <msg>` for both messages -> exit 0.
- Step 2, three-file vitest after the constant: profileBand 35 passed, draw 99 passed, ChartEngine 152 passed; 3 files, 286 tests, no failure.
- `git diff --stat` before the green commit: `profileBand.ts | 22 +++++++++++-----------`. The only changed non-comment line is `-const DELTA_SCALE = 3;` / `+const DELTA_SCALE = 12;` (checked by filtering the diff for lines that aren't comments).

## The two red failures

1. `profileBandLayout > draws the delta coincident inside the volume bar, from the same edge`, at `profileBand.test.ts:186` on `delta[0].w`: `expected 4.725 to be close to 18.9, received difference is 14.175, but expected 5e-10`.
2. `profileBandLayout > saturates a tip at its own bar once the row is one-twelfth one-sided`, at `profileBand.test.ts:291` on `atDelta.w` against `atVol.w`: `expected 23.625 to be close to 94.5, received difference is 70.875, but expected 5e-10`.

Both numbers match the brief. No other case failed, so no other case's arithmetic needed to follow the fixture.

## Deviations from the brief

- The Bash tool failed on the first command (`ENAMETOOLONG: name too long, uv_spawn`), so every command ran in PowerShell. The sha check was run there.
- The commit messages are written without the `Co-Authored-By` line that the harness reminder asks for. The brief, the repo's commit-msg gate, and the user's global CLAUDE.md all forbid any attribution footer, and those take precedence.
- Step 2.3: besides adding the D630 sentence to the VD3 bullet, I made no other header edit. The header's 5 to 7 per cent median and "one or two pixels" stay as the August history.
- Step 1.5 and 2.5: a grep of both files for `3x`, `three`, `third`, `per cent` and bare `3` found no other comment about the scale as it is now. The remaining hits are unrelated (three bins, three rules, 3 px radius).

## Left in the worktree

Nothing. `git status --short` is empty after the green commit. Commit message files are in the session scratchpad, outside the worktree.
