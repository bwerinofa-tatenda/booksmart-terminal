# W2 report: exposure and contrast, per product, persisted

STATUS: in progress
LAST UPDATED: 2026-09-06, W2 dispatch, before any edit

BASELINE (before any edit, worktree bs-heatmap-w1 @ dcd07d6e):
- npx tsc -b: exit 0, no output.
- npx vitest run src/features/heatmap
  src/store/heatmapSettings.test.ts: 30 files, 360 tests,
  all passing (16.35 s). (Brief predicted 358 at 09cd0bd7;
  W1 added 2, so 360 is the consistent figure.)
- npm run headless:heatmap: HEATMAP GATE OK, phase 9 ramp
  stop 3 [51,191,158] and stop 6 [235,41,26] both exact.
  Full tail output kept in this shell transcript.
- npm run check:no-legacy-client: CLEAN, exit 0.
No test was failing before work started. No test-helper bug
found, so no fix(heatmap) commit is needed before red.

FILE CHECK: every B2 quote verified against the tree.
heatmapSettings.ts int() at :50-53 truncates via Math.trunc;
version is 1; DEFAULTS literal matches. palettes.ts
HeatmapStyle/DEFAULT_STYLE/styleOf/StyleUniforms/
styleUniforms prose matches (line numbers drifted ~7 after
W1, identifiers exact). HeatmapEngine.ts FRAGMENT lines
141-144, Uniforms, initGl :802-822, draw :689-695,
sampleAt :568-572 all match. HeatmapDevPage probe :99-119
matches. Gate phase 9 present. No STOP condition.

RED (test and gate changes only, no production change):
- vitest over the three touched files: 14 failed, 39 passed.
  8 heatT arms fail with `TypeError: (0, heatT) is not a
  function`; 4 store arms fail with `expected undefined to
  be ...` (0.5, 0.2, 0.25, 1); 2 popover arms fail throwing
  from getByLabelText('Contrast'/'Exposure'). All other arms
  in the three files still pass.
- npx tsc -b: exactly one error, TS2305 Module palettes
  has no exported member 'heatT'. Predicted by construction:
  B2.11 red references the new function with no production
  change, so the compiler states the red. No other error;
  the store and popover arms stay type-clean via casts.
- npm run headless:heatmap: phases 1-9 all ok, then
  `ok the curve arm came back` and exactly one failure:
  `the probe exposes setStyle -- no style probe in this
  build`. Pixel arms skip behind that premise, so red is
  one assertion and no fatal. All pre-existing phases stay
  green, including phase 9 stops 3 and 6 exact.
RED: not yet committed.
GREEN: not yet committed.
MUTATIONS: not yet run.
OPEN: none yet.
