# W4 red: pin one denominator across the ring

STATUS: red in progress
LAST UPDATED: 2026-09-06, at the W4 red dispatch

Starting commit: `a33dc8f8` (branch `heatmap-w1`).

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

Not yet committed. Will be exactly:

  test(heatmap): pin one denominator across the ring

Touching only:

- `frontend/src/features/heatmap/engine/ring.test.ts`
- `frontend/src/features/heatmap/engine/engineRingRef.test.ts`
- `frontend/scripts/heatFixture.mjs`
- `frontend/scripts/headless-heatmap.mjs`

No production file is touched.

## Red failures

Not yet recorded. To be filled with the exact text of the
`tsc`, `vitest`, and gate failures.

## Open items

None. The work needs no wire-format, sampler, migration, or
container change.
