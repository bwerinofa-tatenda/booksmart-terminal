# Heatmap package council: Fable leg 2 (re-dispatch)

Fable 5.1 at xhigh, dispatched 2026-09-06 against revision `dc5dab7e`, scope
`2c0de33e~1..dc5dab7e`. Re-dispatch of the leg whose partial report is
`docs/heatmap-council-fable.md`; that leg's F1 (MAJOR, `main.py:1996` unpinned)
is taken as confirmed and not re-derived here. This leg starts from its NEXT.

NOT YET ADJUDICATED. A finding here is a hypothesis until confirmed against the
code by the adjudicator.

---

STATUS: IN PROGRESS
TOOLS: Bash is DEAD in this session, same wrapper parse failure the earlier leg measured (`/usr/bin/bash: -c: line 93: unexpected EOF while looking for matching`''` on a one-line `echo` with a redirect). PowerShell works, side-effect probe confirmed (`psprobe.txt` written and read back). Every command below ran through PowerShell. Any claim I could not execute is labelled ANALYTIC at the claim.
RANGE: 2c0de33e~1..dc5dab7e, cited against dc5dab7e. Reads are `git show dc5dab7e:<path>` exported into the scratchpad, or the detached worktree at `<scratchpad>/wt` (dc5dab7e, `frontend/node_modules` junctioned to the primary tree's), never the primary working copy, which is moving.
DONE:
  - toolset probe; report file created; earlier leg's report read.
  - S1 MEASURED: `npm run headless:heatmap` in the worktree on HEADLESS_PORT 5231, 1m43s. **All 129 `ok` assertions pass across phases 1 to 12** with `heatFixture.mjs` at 1024 rows entering the 2048-row ring. Exit code 1, and the whole of it is five `403 Forbidden` console errors, each a `@fontsource` woff/woff2 served through `/@fs/` from the PRIMARY tree's `node_modules` (the junction's realpath), which is outside vite's `server.fs.allow` for the worktree. Confirmed by a throwaway response-logging probe (`_probe403.mjs`, port 5233): five bad responses, all fonts, server log says "outside of Vite serving allow list". Harness artifact, not the code. See "checked and clean".
  - `sampleAt` bounds mutant applied and run: SURVIVED. F2 below.
NEXT: run the gate under B6.5's M3 (`offset` forced to 0) and M4 (`base_tick` left alone) in the worktree, to measure whether the pixel gate actually carries the widening case rather than merely passing under it; then the Python producer side and the colour half.

## Findings

### F2. MAJOR, confirmed by an applied mutant. `sampleAt` can go blind to the entire ask side of a 2048-row band and 401 tests stay green.

`frontend/src/features/heatmap/engine/HeatmapEngine.ts:629` is `if (row < 0 || row >= BAND_ROWS)`, the bound that lets the hover readout reach the top half of the widened band. Mutated to `row >= 1024` in the worktree (file hash `65FBA2EB...` to `A91F21DD...`, `git diff --stat` one line):

```
> npx vitest run src/features/heatmap src/store/heatmapSettings.test.ts
 Test Files  33 passed (33)
      Tests  401 passed (401)
```

Why nothing sees it: on a 2048-row band `base_tick = mid - 1024`, so rows 0 to 1023 are the bid side and rows 1024 to 2047 are the ask side. Every `sampleAt` arm in the suite puts its level BELOW the mid. `engineBandWidth.test.ts:22-23` is `MID_TICK = 34_512`, `LEVEL_TICK = 34_007`, row 519 at either width; `engineBins.test.ts` and `engineRingRef.test.ts` sample `3400.7` on the same geometry. No test samples a row at or above 1024.

Proved observable rather than argued: a throwaway arm in the worktree ingesting one 2048-row column with an ask of 33 at tick 34,600 (row 1112) and calling `sampleAt(ts, 3460.0)` **fails under the mutant** (`expected undefined to be 33`) and **passes on dc5dab7e** after the revert. Arm deleted afterwards, tree clean.

Failure scenario: any future edit to that bound, or to `widenColumn`'s centring, that leaves the picture right and the hover wrong on the ask side ships green. The operator's complaint was that far levels disappear; W5 makes them draw, and this is the guard that says the hover names them. The pixel gate cannot help, because it never calls `sampleAt`.

Fix: add the arm above to `engineBandWidth.test.ts` (one ask above the mid on the wide column, sampled through `sampleAt`), which is the seam the trader reads. It is the mirror of the bid-side arm already there.

## Suspected, not yet confirmed

(appended as found)

## Checked and clean

- **S1 from the earlier leg, resolved in the code's favour on the passing half.** The gate at dc5dab7e passes every one of its 129 assertions with the 1024-row fixture re-based into the 2048-row ring, so nothing W5 changed broke phases 1 to 12. The five console errors are the harness (fonts under a junctioned `node_modules` refused by vite's allow list), reproduced with a probe that names the five URLs. The spec's own runs were in `bs-heatmap-w1` with its own `npm ci`, which is why they report zero console errors. Whether the gate would FAIL under a broken widening is the M3/M4 measurement in NEXT.
