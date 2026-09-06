# Heatmap W1-W4 code council, Fable 5.1 leg

```
STATUS: COMPLETE
TOOLS: Bash executes (probe-fable7731 echoed AND scratchpad/bashprobe.txt created, confirmed by Glob). PowerShell available, not needed.
RANGE: 6551a607..heatmap-w1, tip 9bb08d3c, restricted to frontend/. Worktree: C:\Users\Tatenda Bwerinofa\Projects\bs-heatmap-w1 (HEAD 9bb08d3c, frontend/ clean)
DONE: plan read in full (2,303 lines); whole frontend diff read (15 files, +1,564 -75, 15 commits touch frontend/); gate phases 9-12 read; one mutant set EXECUTED via a scratchpad vitest file that imports the worktree engine by alias and overrides refreshRingRef on the instance (no edit to the worktree); greps for every absence claimed below.
NEXT: none. Report is final. Scratch files: <scratchpad>/hyst/{hyst.test.ts,vitest.hyst.config.mjs}.
```

All `file:NNN` citations are against `9bb08d3c` unless stated otherwise. `npm run headless:heatmap`
was NOT run (no finding turned on it, host is memory-constrained). `npm run build` was not run.
Nothing was killed.

## Verdict

**Merge after fixes. No defect found in the shipped arithmetic on any path I could execute or
recompute; the package's own guard set is weaker than its STATUS block claims in two places (one
shown by execution, one by grep), one B4.2 claim about level 0 is false in the code, and the B1.6
gradient preview is a zero-size element.**

## Findings

### 1. MAJOR (executed): W3 unpinned W4's hysteresis guard. The STATUS claim "W3 unpinned nothing W2 and W4 had pinned" is false.

Plan `tasks/heatmap-range-colour-2026-09-05.md:202` records the hysteresis mutant
(`> this.ringRef * 0.15` to `>= 0`) as killed "by the 10%-move arm", and `:255-262` says the
B4.4 pass "is the evidence that W3 unpinned nothing W2 and W4 had pinned". That evidence is
one direction only: it checked that W2/W4 phases kill W3 mutants, not that W3's edit to
`sampleAt` left W4's kills standing.

Code: `HeatmapEngine.ts:460` is the hysteresis; W3 moved the CPU cut from `filterLevel` to
`filterLevel - band` at `HeatmapEngine.ts:643-646`. The arm is `engineRingRef.test.ts:152-173`
at `percentStyle(48)`: 20 columns at `scale_ref` 20 then 40 at 22, level 10 in every column.
Shipped code holds ringRef 20, share 50%. Mutant adopts 22, share 45.45%. Cut before W3: 48
(45.45 hides, arm fails, mutant dies). Cut after W3: 48 - 7.2 = 40.8 (45.45 shows, arm
passes, mutant lives).

Executed, not argued. Scratch test applies the mutant as an instance override whose body is
`refreshRingRef` @9bb08d3c line for line except the comparison; worktree untouched
(`git status --porcelain -- frontend/` empty before the run).

```
cd bs-heatmap-w1/frontend && npx vitest run --config <scratch>/hyst/vitest.hyst.config.mjs --dir <scratch>/hyst --reporter verbose
[hyst] level 48: shipped=10 alwaysAdopt=10 ringRef shipped=20 mutant=22
[hyst] level 56.47 (cut 48.0): shipped=10 alwaysAdopt=null
[hyst] level 55 (cut 46.75): shipped=10 alwaysAdopt=null
[spike] level 35 (cut 29.75): shipped=10 mean=null max=null
 Tests  4 passed (4)
```

Reading: at the shipped level 48 the arm returns `bid 10` under both the real code and the
always-adopt mutant, so it cannot see the mutant. Level 56.47 reproduces the pre-W3 cut of
48.0 and there the mutant dies, which confirms the STATUS row was true when W4 closed and
stopped being true at W3. Level 55 (cut 46.75, between 45.45 and 50) kills it today.

What fails if this ships: nothing visible now. The hysteresis is the plan's defence against
slot-roll jitter (`:1692-1694`); a regression there (a dropped comparison, an inverted sign)
ships green through vitest, and the gate's phase 11 has no hysteresis arm at all.

Fix, one line: `engineRingRef.test.ts:169` `percentStyle(48)` to `percentStyle(55)` (any
level whose lower edge `0.85 * level` lies in (45.45, 50], so 53.5 to 58.8). Then re-run
the whole W4 mutant set, not this one row, per "a new guard unpins the old guard".

### 2. MAJOR (analytic, greps executed): B2.6 link 3, `styleOf` passing `exposure`/`gamma` through, is guarded by nothing in the repo.

`palettes.ts:109-110` is the link. Plan `:1459-1472` lists six plumbing links and says
"Miss any one and the uniform silently keeps its default", so it is the plan's own
highest-cost failure for W2. Every instrument stops short of it:

- The gate calls `probe.setStyle(...)` directly (`HeatmapDevPage.tsx`), so phases 9-12
  never execute `styleOf`. `grep -rn "styleOf(" frontend/src` returns exactly two lines:
  the definition `palettes.ts:102` and the one production caller
  `useChartHeatmap.ts:362`.
- Every vitest arm that reaches `styleOf` arranges the identity and asserts the identity.
  `useChartHeatmap.test.tsx:1057,1077-1083,1099,1125,1133` all spread `HEATMAP_DEFAULTS`
  (exposure 1, gamma 1) and `:1061-1067,1087-1093,1140-1146` assert `exposure: 1, gamma: 1`.
  `grep -n "gamma\|exposure" useChartHeatmap.test.tsx` returns only those six `: 1` lines.
- `palettes.test.ts` has no `styleOf` arm at all (grep above), and its `styleUniforms` arms
  (`:155-207`) arrange `exposure: 1, gamma: 1` and never read `u.exposure`/`u.gamma`
  (`grep -n "\.gamma\b\|\.exposure\b" palettes.test.ts` returns nothing).

Mutants that survive every gate: `gamma: 1` hardcoded at `palettes.ts:110`;
`gamma: settings.exposure` (fields swapped); `exposure: settings.gamma`. Under any of them
`tsc` passes, 2,620 vitest tests pass, the headless gate passes, and the two new sliders do
nothing to the picture in the product. Not applied (I do not edit the worktree); the survival
is by inspection of the three greps above, which is why this is labelled analytic.

Fix: one arm in `useChartHeatmap.test.tsx` mounting `settings: { ...HEATMAP_DEFAULTS,
exposure: 2, gamma: 0.5 }` and asserting `spies.style` was called with
`expect.objectContaining({ exposure: 2, gamma: 0.5 })`; plus one `styleOf` row in
`palettes.test.ts` with non-identity values.

### 3. MAJOR (analytic): the two slider tests cannot fail on a dead or mis-wired `onChange`.

`HeatmapPopover.test.tsx:167-179` arranges `gamma: 0.5`, fires a change to `'1.5'`, then
asserts only `typeof g === 'number'`, `g >= 0.2`, `g <= 3`. The arranged 0.5 satisfies all
three, so removing `onChange` at `HeatmapPopover.tsx:149` leaves the test green. So does
writing the wrong field (`set(product, { exposure: Number(e.target.value) })`): gamma stays
0.5, in range. The exposure arm `:181-193` is the same shape (arranged 2, changed to
`'0.5'`, asserts in [0.25, 4]).

Together with finding 2 this leaves the slider-to-picture path pinned only at its two ends
(the store validator `heatmapSettings.ts:63-66,80-81` and the GPU uniform via phase 10),
with the two links a user actually drives unguarded in the middle.

Fix: `expect(g).toBeCloseTo(1.5)` and `expect(e).toBeCloseTo(0.5)`. The `as never` casts at
`:168,182` are red-phase leftovers now that `ProductHeatmapSettings` carries both fields;
they hide a future type drift and should go with the same edit (same for
`heatmapSettings.test.ts:77-103`).

### 4. MINOR: B4.2's "filter is off at level 0 by construction because `styleOf` returns `filter: null`" is false; level 0 with the filter on reaches `smoothstep(0.0, 0.0, x)`.

Plan `:2097-2099`. Code: `styleOf` nulls the filter only on `!settings.volumeFilter`
(`palettes.ts:108`), never on `level === 0`. Level 0 is storable: `heatmapSettings.ts:75`
`int(p.filterPercent, 20, 0, 100)` and `:76` `filterContracts` lower bound 0; the percent
slider is `min={0}` at `HeatmapPopover.tsx:121`, and `NumberField` is `min={0}`
(`components/fields.tsx:71`). So the shader at `HeatmapEngine.ts:~150-155` computes
`band = 0.0` and `smoothstep(0.0, 0.0, x)`, which the plan itself (`:2103`) and the brief
both call undefined.

Cost, and why this is minor rather than major: on the common `clamp((x-e0)/(e1-e0))`
implementation, `size > 0` gives `x > 0`, `+inf`, clamp 1, `pass = 1`, the identity; and
`size == 0` is caught by the ternary before `mix`. So on ANGLE I expect no visible defect.
It is spec-undefined, it contradicts the plan's stated invariant, and no gate arm draws at
level 0 (phases 9-12 use 22, 25, 35, 40, 48 and the raw-filter ground arm). Analytic; no
browser run.

Fix, either: `filter: settings.volumeFilter && level > 0 ? {...} : null` at
`palettes.ts:108` (makes the plan sentence true, and `sampleAt` agrees for free), or
correct `:2097-2099` and add a level-0 identity arm to phase 12.

### 5. MINOR (analytic): the B1.6 gradient preview is a zero-size element. The test pins the style attribute of something that does not render.

`HeatmapPopover.tsx:32,41,50,59`: `<span data-testid="palette-swatch-…" style={{ background }} />`,
empty, no `className`, no width/height. `grep -rn "palette-swatch" frontend/src --include=*.css`
returns 0. Its container is `.seg button{display:flex;…}` (`Seg.css:16`), so the span is an
empty flex item: content width 0, no line box, height 0. The gradient has nothing to paint
on. The test `HeatmapPopover.test.tsx:63-71` inspects `swatch.style.background` only, so it
is satisfied by an invisible element; it pins the string, not the preview.

The plan is partly at fault: its B1.6 snippet (`:1146-1151`) also gives the span no size and
its acceptance (`:1156-1158`) is the same string count. The operator asked for a preview the
trader can see; what ships is a hidden span with the right inline style.

Fix: a rule in `Seg.css` or `chart.css` for the span (for example `width:28px;height:8px;
margin-left:6px;border-radius:2px`) or a `className` on it. Not verified in a browser.

### 6. MINOR: `heatT` has no production caller, so the B2.10 value table pins dead code.

`grep -rn "heatT(" frontend/src frontend/scripts` (non-test, non-comment) returns only the
definition `palettes.ts:154`. The one caller is `palettes.test.ts:119`. B2.4 (`:1302`) puts
the transfer in "ONE place" with the CPU path calling it; B2.9 (`:1549`) then forbids the
only CPU candidate, `sampleAt`, from calling it because the filter compares the raw share.
Both are defensible on their own; together they leave `heatT` as a specification that
nothing executes in the product, and the table's 12 rows (including the `[0,0,1,1,0]` row
added to fix the saturation survivor) test the spec against itself. The GPU copy is pinned
by the gate alone, which is fine, but the docstring at `:147-148` ("the headless gate pins
the two together") overstates it: the gate pins the shader against expected pixels, not
against `heatT`.

Not a behaviour defect. Either give `heatT` a caller (the hover readout could report `t`,
which is a product decision) or say plainly in the docstring that it is the reference
implementation and the gate is the only pin.

### 7. MINOR (design tension, not a code-vs-plan defect): in history mode the ring denominator is recomputed on every fetch reply, which is the artefact B3.2 rejects for the view-based statistic.

`useChartHeatmap.ts:215-222`: every history page does `engine.clear()` then
`engine.ingest(joinColumns(...))`. `clear()` at `HeatmapEngine.ts:684-685` nulls `ringRef`,
and `ingest` at `:411` refreshes when it is null. So after each pan or zoom that triggers a
fetch, the median is taken over the new page, and the same column can be drawn against a
different denominator in consecutive replies. B3.2 (`:1667-1670`) rejected the painted-window
statistic precisely because "the denominator would then move on every pan and every zoom".
The code follows B3.3 (`:1681`, "`clear()` resets the counter and drops the held value")
literally, so this is the plan disagreeing with itself, and the hysteresis cannot help
because the held value is dropped before the compare. Live mode (`:355`, no `clear()`) is
unaffected. Flagging for the caller; I have not measured how far the median moves between
adjacent pages on real data.

### 8. MINOR: phase 11 step 1 has no off-ground premise.

`headless-heatmap.mjs:1463-1467` asserts `mismatched === 0` across the arm's width. A run
that painted ground on every pixel satisfies it vacuously; the premise at `:1447-1451`
checks column count and row resolution, not that any pixel left ground. Step 3
(`halvesDiffer`, `:1561-1615`) does require a difference, so the phase as a whole is not
vacuous; this is the same shape as the vacuity defect the STATUS block already found once,
one step over, and costs one `check` to close.

## Refuted suspicions

Each was examined and is clean, so the caller can tell a clean area from an unexamined one.

- **CPU/GPU transfer divergence (brief point 2).** `palettes.ts:154-157`
  `pow(min(1, max(0, raw * exposure)), gamma)` with `raw = size / max(ref, 1)`; shader
  `pow(clamp(raw * uExposure, 0.0, 1.0), uGamma)` with `raw = size / max(ref, 1.0)`. Same
  order, clamp after gain, same floor on `ref`. Identical.
- **Int-to-float in the template (brief point 3).** `FILTER_BAND.toFixed(2)` yields `0.15`,
  a float literal. `uRamp[7]`, `s = t * 6.0`, `min(floor(s), 5.0)` all float. Clean.
- **smoothstep edge order (brief point 4) for level > 0.** `edge0 = 0.85 * level < level`.
  Clean; the level-0 case is finding 4.
- **Gate expected colours, recomputed by hand.** Phase 9 stop 3 `[51,191,158]`, stop 6
  `[235,41,26]`; phase 10 identity `[18,108,162]`, gamma 0.5 and exposure 2 both land on
  stop 3; over-reference arm (size 2000, exposure 0.5) clamps to the top stop. All match
  `HEAT_RAMPS.thermal` at `palettes.ts:27-35`. Phase 12 collinearity: ratio about 0.343
  with spread about 0.024, inside the `<= 0.1` band; the `ramp(t * pass)` mutant gives
  spread about 0.19, so that assertion discriminates.
- **Spike arm after W3.** Executed above: at level 35 (cut 29.75) mean (26.5%) and max
  (9.2%) both return null while the shipped median returns 10. The W4 statistic mutants
  are still killed.
- **50%-move, rollback and clear-fallback arms after W3.** Analytic: 33.3% < 34 still hides
  (`:175-202`); rollback divides by the column's 109 giving 9.2% < 29.75 (`:94-113`); clear
  then one column at 109 is the same (`:132-150`). All three still kill their mutants.
- **Zero-reference divergence.** `activeRingRef() ?? slot.scaleRef` on the CPU vs
  `uRingRef > 0.0 ? uRingRef : meta.r` on the GPU differ only when the held ring median is
  exactly 0 and the column's own `scale_ref` is not, which needs a median of zeros over
  columns the server clamps to `[1, 65535]`. Unreachable in production; the gate's zero-ref
  arm (`:1471-1559`) is a fixture-only case and its `[51,191,158]` expectation is right.
- **`Uint16Array.prototype.sort()` at `HeatmapEngine.ts:458`** sorts numerically (typed
  arrays, unlike `Array`, default to numeric order). The median index is correct.
- **Persist coercion on the ordinary reload path.** `heatmapSettings.test.ts:157-171` pins
  that `merge` coerces a blob at the current version, and `:80-81` bound both new floats.
  Clean.
- **`.ov-range` markup vs the plan's B2.7 snippet.** The code's `<div className="ov-range">
  <label className="ov-field">…<input/></label><b>` matches the existing rules at
  `chart.css:370-386`; the plan's `className` on the input was the mismatch, and the code is
  right.
- **Exact-threshold and 100 behaviour.** A cell at exactly the threshold gets `pass = 1`
  (upper edge inclusive), `engineBins.test.ts:300-324` still hold; level 100 gives a cut at
  85 and still hides all but the hottest tier.
- **Commit shape.** 15 commits touch `frontend/` in the range; path-scoped commits were not
  read as incomplete (brief point 5).
