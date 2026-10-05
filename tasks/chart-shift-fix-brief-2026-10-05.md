# Fix brief: two fixes from the caller's gates on the chart shift (D629)

You are `sonnet-implementer-high`. This file is your contract. It follows
`tasks/chart-shift-brief-2026-10-05.md`, whose sections 1, 2, 10 and 11 still bind: the worktree,
the deploy guard before every vitest run, the commit rules, and what you don't do.

## 1. Where you work

- Worktree: `D:\bs-worktrees\bs-chart-shift`, branch `chart-shift`. Edit nothing outside it.
- Base: `b897c1fef51248766eb403bc4d4ed98d25a8c2c1`. Your first command is
  `git -C D:\bs-worktrees\bs-chart-shift rev-parse HEAD`, and it must print that sha.
- Report: add a section `## Fix round 1` to `tasks/chart-shift-report-2026-10-05.md` in the
  worktree before your first edit, and update its `STATUS` block. Commit it with your commit.

## 2. Fix 1: the veil helper drops the fields the new arms read

- File: `frontend/src/features/chart/engine/ChartEngine.test.ts`, the `veils` helper inside
  `describe('ChartEngine — session shading under the heatmap')`.
- What is wrong: `npx tsc -p tsconfig.app.json --noEmit` exits 2 with four `TS2339` errors, at
  lines 1704 and 1717: `Property 'x' does not exist on type '{ y: number; h: number; }'`, and the
  same for `w`. The recorder now keeps `x`, `y`, `w` and `h`, but `veils` declares its parameter as
  an array of `{ y, h }`, so its result has that type. Vitest doesn't type check, which is why the
  arms pass.
- What it must do: `veils` returns elements of the type it was given. Make it generic over the rect
  type, with the constraint that a rect carries `y` and `h`. Its filter doesn't change.
- Don't change an assertion, the recorder, or any arm.

## 3. Fix 2: the gate's newest index adds an offset it shouldn't

- File: `frontend/scripts/headless-heatmap.mjs`, phase 3b, the constant `newestAbs`.
- What is wrong: `view.firstAbsIdx` is already an absolute column index, so the newest drawn column
  is `firstAbsIdx + count - 1`. The line adds `ahead.firstOffset` as well. The result is right today
  only because phase 3 asserts that offset is 0.
- What it must do: `newestAbs` is the first drawn index plus the count, less one. Nothing else in
  the phase changes.

## 4. Verify

Run from `D:\bs-worktrees\bs-chart-shift\frontend`. The type check is yours this once, because it
is the check that found fix 1. It takes about a minute.

| Command | Expected |
| --- | --- |
| `npx tsc -p tsconfig.app.json --noEmit` | no output, exit 0 |
| the deploy guard of the first brief's section 2 | prints `0` |
| `npx vitest run src/features/chart/engine/ChartEngine.test.ts --maxWorkers=2 --minWorkers=1` | 156 passed, 0 failed |
| `node --check scripts/headless-heatmap.mjs` | no output, exit 0 |

Don't run the pixel gate or the whole `npx vitest run`. Both are the caller's.

## 5. Commit

One commit, path-scoped, with both files and the report:
`test(chart): repair the chart shift test support`. A body of two plain sentences that names the
type error and the offset. No em dash, no attribution line, never `--no-verify`.

## 6. When to stop

Stop, write why under `OPEN` in the report, and return, if:

- the base sha doesn't match;
- the type check shows any error other than the four above, at any point. Report the lines and
  don't fix them;
- the test file's count isn't 156 passed.

## 7. What you return

The commit (sha and subject), the type check's exit code, the test file's counts, and every `OPEN`
item.
