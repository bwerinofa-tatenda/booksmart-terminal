# W2 report: exposure and contrast, per product, persisted

STATUS: complete and accepted. One defect found during acceptance,
        in the brief rather than in the work, fixed red first. See
        the acceptance section at the end.
LAST UPDATED: 2026-09-06, after the mirror fix and its mutation pass

STOP (scope), raised by the first run and since closed: green exactly
as B2.6 specifies needs an
eleventh and a twelfth file, so per the dispatch SCOPE
paragraph green is not mine to write. What follows is
finished but unapplied: root cause, the exact change, and
why no compliant green exists.

ROOT CAUSE. B2.6 step 1 makes the fields required:
`HeatmapStyle gains exposure: number; gamma: number`. Two
files outside the nine observe the style object and break:
- engineBins.test.ts: six engine.setStyle({...}) literals
  (:246, :259, :275, :282, :304, :317) lack the fields.
  Proven with the repo's own compiler on an equivalent
  shape in /tmp (no repo writes): `error TS2345 ...
  is missing the following properties from type
  'HeatmapStyle': exposure, gamma`. So green breaks
  `npx tsc -b`, contradicting B2.4's claim that those five
  filter tests "keep passing unchanged".
- useChartHeatmap.test.tsx: three assertions observe the
  style OBJECT shape at runtime, so no typing dodge can
  save them: toHaveBeenCalledWith at :1061-1065 and
  :1085-1089, toEqual at :1136-1140. Once styleOf carries
  the two fields, each gains two keys and all three fail.
  B2 never names this file.

WHY NO COMPLIANT GREEN EXISTS. Optional fields
(`exposure?:`) would rescue the six tsc literals but not
the three spy assertions: styleOf must still EMIT the keys
for the engine, and vitest deep-equality fails on the extra
keys whatever the type says. The shape change is the
feature, so the observers must move. That is a tenth-file
(and eleventh-file) edit under any reading.

EXACT AMENDMENT ASKED FOR (one-word decision):
- option 1 (recommended): add engineBins.test.ts and
  useChartHeatmap.test.tsx to B2.2 scope. The edits are
  mechanical identity: `exposure: 1, gamma: 1` into the six
  setStyle literals, and the same two keys into the three
  expected style objects. No assertion logic changes, so
  B2.4's intent (filter behavior unchanged at defaults)
  holds verbatim.
- option 2: bless optional fields with `?? 1` defaults in
  styleUniforms. Still needs the useChartHeatmap assertion
  edits above, so it saves one file and bends B2.6.

NOT DONE: green commit, the four post-green verifications,
the B2.12 mutation pass, the final headless re-run. None
was skipped to save time; each is blocked on the amendment.

TREE STATE: red commit 16c0b5e0 plus report commits
f83461c3, 7628d8a4, 38e03cca. Working tree clean (checked
with git status --porcelain before writing this).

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

GREEN STARTING STATE (confirmed 2026-09-06 before any green edit,
worktree bs-heatmap-w1 @ fe562b5f, tree clean):
- npx tsc -b: exactly one error, no other output:
    src/features/heatmap/engine/palettes.test.ts(2,50): error TS2305:
    Module '"./palettes"' has no exported member 'heatT'.
- npx vitest run src/store/heatmapSettings.test.ts
  src/features/heatmap/engine/palettes.test.ts
  src/features/heatmap/HeatmapPopover.test.tsx:
  Test Files 3 failed (3); Tests 14 failed | 39 passed (53).
  8 heatT arms fail with `TypeError: (0, heatT) is not a function`;
  4 store arms fail on undefined exposure/gamma; 2 popover arms
  fail on getByLabelText('Contrast'/'Exposure'). Matches B2.11.
- npm run headless:heatmap: phases 1 to 9 all green (ramp stop 3
  [51,191,158] and stop 6 [235,41,26] exact across 2504px), then
  `ok the curve arm came back` and exactly one failure:
    FAILED ASSERTIONS (1):
      the probe exposes setStyle -- no style probe in this build
  Exit 1. Matches B2.11. This is the expected red, not a STOP.

GREEN (commit 289335ea, subject exactly
`feat(heatmap): add per-product exposure and contrast`):
- 9 files changed, 131 insertions, 12 deletions. The other two
  of the eleven (HeatmapPopover.test.tsx, headless-heatmap.mjs)
  need no green edit: red already carried their arms.
- No fix(heatmap) commit: no test-helper bug found.
- Two placement calls, both in the commit body: slider readouts
  sit outside their labels so getByLabelText('Contrast') keeps
  matching, as the Threshold row does (B2.7 sketches the readout
  inside the label, which would name it "Contrast 1.00"); the
  shader comment names heatT without backticks because a
  backtick inside FRAGMENT_SRC closes the template literal
  (tsc TS1005, caught before verify).
- Verification, real output:
  - npx tsc -b: exit 0, no output.
  - npx vitest run src/features/heatmap
    src/store/heatmapSettings.test.ts: 30 files, 374 tests,
    all passing (360 baseline plus the 14 red arms).
  - npm run headless:heatmap: HEATMAP GATE OK, exit 0, zero
    console errors. Phase 10 all green: identity draws
    [18,108,162]; gamma 0.5 and exposure 2 both draw
    [51,191,158]; the raw-filter cell stays ground under
    gamma 0.5. Phases 1 to 9 unchanged.
  - npm run check:no-legacy-client: CLEAN, exit 0.
- Never ran npm run build.

MUTATIONS (B2.12, one at a time, each reverted before the next):
| mutant | what actually failed | verdict |
|---|---|---|
| shader `pow(clamp(raw * uExposure, 0, 1), uGamma)` to `pow(raw, uGamma)` | gate phase 10 step 4 only: both exposure-2 arms (`0 of 2504px within 2 of [51,191,158]`); gamma arm stayed green | killed by the named test |
| same to `clamp(raw * uExposure, 0, 1)` | gate phase 10 step 3 only: both gamma-0.5 arms; exposure arm stayed green | killed by the named test |
| `gamma` via `int()` not `num()` | exactly one vitest arm: `keeps a fractional gamma instead of truncating it to zero` (16 passed) | killed by the named test |
| shader filter on `t * 100.0` not `raw * 100.0` | gate phase 10 step 5 only: `a cell below the raw threshold stays ground under gamma 0.5` (`0 of 2504px are ground`) | killed by the named test |
| drop `gl.uniform1f(... gamma ...)` from draw | 16 gate assertions incl. phase 10 step 3 (both gamma arms), both exposure arms, and the phase 1 book check (3 distinct colours: the book went solid top stop) | killed; named test among the failures with the wider blast radius B2.6 predicts for a 0.0 gamma |

FINAL (reverted tree, `git status --porcelain` empty before the run):
- npx tsc -b: exit 0, no output.
- npx vitest run src/features/heatmap
  src/store/heatmapSettings.test.ts: 30 files, 374 tests, all passing.
- npm run headless:heatmap: HEATMAP GATE OK, exit 0, zero console
  errors; phase 10 identity [18,108,162], gamma and exposure both
  [51,191,158], raw-filter cell ground. Full tail kept in shell
  transcript.
- npm run check:no-legacy-client: CLEAN, exit 0 (from the green run;
  no file it observes changed since).

NOT DONE: nothing. No twelfth file needed, no STOP fired, no
test-helper bug found. Green sha 289335ea.

---

ACCEPTANCE, and one defect found in it (2026-09-06, by the operator's
session rather than by this run).

W2's report is accurate. All four gates re-run independently on the
final tree: tsc exit 0, vitest 30 files and 374 tests, headless GATE OK
at exit 0 with zero console errors and every phase 10 arm green,
check:no-legacy-client clean.

THE DEFECT, and it is in the BRIEF rather than in this run's work.
B2.4 defines heatT with the clamp AFTER the gain. B2.5's target shader
code clamps the raw share BEFORE it. The implementation matches B2.5
exactly, so the run built what it was given; the two halves of the
brief disagree with each other.

Measured over nine inputs with both forms in plain JS: they agree
everywhere except size above the column's reference with exposure below
1, where they diverge by 0.05 to 0.5 in t. At size 2000 against ref
1000 with exposure 0.5, heatT answers 1.0 and the shader answered 0.5,
which is the top stop against stop 3. The region is not rare by
construction: scale_ref is a p99, so about 1 percent of levels sit
above it.

Why it slipped: the pre-W2 line was `float t = clamp(size / max(...))`,
W2 renamed t to raw and added the pow line under it, and the brief
carried the rename forward without asking where the clamp then
belonged. Nothing in the suite looked above the reference with the gain
turned down. The heatT value table has a row at size 2000 and a row at
exposure 8, and no row that is both.

FIXED, red first:
  - red  4d64c46f test(heatmap): pin the transfer above the reference
    Gate arm: size 2000 against SCALE_REF 1000 at exposure 0.5, wanting
    the top stop. Failed with `0 of 2504px within 2 of [235,41,26]`,
    behind three green premises (book drawn, arm came back, sampled y
    on the hot row). Two heatT rows added in the same commit pass on
    arrival; they pin the CPU half against a later change in the other
    direction.
  - green 59a34cd9 fix(heatmap): clamp the transfer after the gain
    `float raw = size / max(float(meta.r), 1.0);` and the filter reads
    `min(raw, 1.0) * 100.0`, mirroring rawShare rather than borrowing a
    clamp that moved.

MUTATIONS on the fix:

| mutant | what actually failed | verdict |
|---|---|---|
| restore `clamp(...)` on raw before the gain | gate: exactly one assertion, `a level above the reference holds the top stop at exposure 0.5` (`0 of 2504px`), every other arm green | killed by the named arm alone |
| `heatT` clamps early too | vitest: exactly the two new rows, `expected 0.5 to be close to 1` and `expected 0.5 to be close to 0.75`, 21 others pass | killed by the named rows |
| filter reads `raw * 100.0` instead of `min(raw, 1.0) * 100.0` | nothing: gate OK, engineBins green | SURVIVED, and equivalent |

The survivor is equivalent by construction and no test can kill it.
`filterPercent` is clamped to [0, 100] at heatmapSettings.ts:75, so for
a share above 1 both forms compare something at or above 100 against a
threshold at or below 100 and both answer that the level is not hidden.
The `min` stays for two reasons: it mirrors rawShare, which sampleAt
uses for the same comparison, and it is what keeps the two agreeing if
that upper bound is ever widened.

FINAL, every mutant reverted, `git diff 59a34cd9 -- frontend/` empty
and `git status --porcelain` empty:
- npx tsc -b: exit 0, no output.
- npx vitest run src/features/heatmap src/store/heatmapSettings.test.ts:
  30 files, 376 tests, all passing.
- npm run headless:heatmap: HEATMAP GATE OK, exit 0, zero console
  errors.
- npm run check:no-legacy-client: CLEAN, exit 0.
