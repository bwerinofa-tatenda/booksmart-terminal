# W4 red: pin one denominator across the ring

STATUS: red complete
LAST UPDATED: 2026-09-06, after the red commit

Starting commit: `a33dc8f8` (branch `heatmap-w1`).
Red commit: `319403af`.

## Starting state, confirmed before any edit

All four commands were run in `frontend/` on the starting
commit and match the dispatch figures.

- `npx tsc -b` -> exit 0, no output.
- `npx vitest run src/features/heatmap
  src/store/heatmapSettings.test.ts` -> Test Files 30 passed
  (30), Tests 376 passed (376), duration 15.53 s.
- `npm run check:no-legacy-client` -> `check-no-legacy-client:
  CLEAN`, exit 0.
- `npm run headless:heatmap` -> `HEATMAP GATE OK`, exit 0,
  zero console errors. No `CONSOLE ERRORS` and no `FAILED
  ASSERTIONS` section. Final line names
  `.artifacts/p3-heatmap-dev.png`.

No file seen so far differs from what the brief quotes.
`ring.ts` holds `scaleRefs` as a private `Uint16Array` with
the `slotIdx` generation check, `frameBytesFor` has the
four-argument signature with `SCALE_REF = 1000` at offset 26,
and the shader still reads `float(meta.r)` with no
`uRingRef`.

## Red commit

Committed as exactly:

  test(heatmap): pin one denominator across the ring

Sha `319403af`. Touching only:

- `frontend/src/features/heatmap/engine/ring.test.ts`
- `frontend/src/features/heatmap/engine/engineRingRef.test.ts`
- `frontend/scripts/heatFixture.mjs`
- `frontend/scripts/headless-heatmap.mjs`

No production file is touched. `engine/ring.ts`,
`engine/HeatmapEngine.ts`, `engine/palettes.ts`,
`HeatmapDevPage.tsx`, and `store/heatmapSettings.ts` are
untouched. `heatFixture.mjs` keeps `SCALE_REF = 1000` and
gains only the trailing `scaleRef` default parameter, so no
existing caller moves.

## Red failures

`npx tsc -b` fails with exactly these three lines, exit 2:

  src/features/heatmap/engine/ring.test.ts(226,17):
    error TS2339: Property 'collectScaleRefs' does not
    exist on type 'ColumnRing'.
  src/features/heatmap/engine/ring.test.ts(238,17):
    error TS2339: Property 'collectScaleRefs' does not
    exist on type 'ColumnRing'.
  src/features/heatmap/engine/ring.test.ts(251,17):
    error TS2339: Property 'collectScaleRefs' does not
    exist on type 'ColumnRing'.

No other tsc error. `engineRingRef.test.ts` uses only the
shipped public surface, so it typechecks.

`npx vitest run src/features/heatmap
src/store/heatmapSettings.test.ts` gives Test Files 2
failed, 29 passed (31), Tests 6 failed, 378 passed (384).
The two failed files are the two touched test files; the
other 29 pass. `npm run check:no-legacy-client` stays
CLEAN.

`ring.test.ts`: the 9 shipped arms pass and the 3 new
`collectScaleRefs` arms fail with `TypeError:
r.collectScaleRefs is not a function` at `:226`, `:238`,
and `:251`.

`engineRingRef.test.ts`: 3 failed, 2 passed. The failures,
through `sampleAt` and never on private state:

  - shows a spike-column level under the ring median it
    hides per column: `expected undefined to be 10`
  - holds the boundary on a 10 percent move: `expected
    undefined to be 10`
  - moves the boundary on a 50 percent move: `expected {
    price: 3400.7000000000003, ...(4) } to be null`

The two passes are the guards: still hides a level below
the median boundary, and falls back to the column
reference after clear. Both pass red by design, since red
is per column everywhere; they kill an always show green
and a clear that keeps the held value.

On the converse wording: the median of 32 at 20 and 8 at
109 is 20, which is the minimum, so green shares are never
below red shares on a spike column and a strict
show per column yet hide under the median arm is
impossible. The second arm therefore pins the other side
of the median boundary under the median itself instead,
which is what stops a vacuous always show green.

`npm run headless:heatmap` runs to completion with phases
1 to 10 green, zero console errors, and no `HEATMAP GATE
OK`. It reports `FAILED ASSERTIONS (2)` and exits
non-zero:

  - the same fed size draws the same pixel in both runs:
    `1252 of 2504px differ from the first`
  - the probe exposes setRingRefEnabled: `no ring switch
    in this build`

The zero-reference arm passes red, since the shipped
shader already carries `max(ref, 1.0)`. It kills the
mutant that drops it.

## Open items

None. The work needs no wire-format, sampler, migration, or
container change.
