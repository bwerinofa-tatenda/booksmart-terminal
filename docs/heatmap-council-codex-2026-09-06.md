**Report write refused:** the read-only sandbox blocked `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\docs\heatmap-council-codex-2026-09-06.md`. The complete report follows.

**REVISE — three behavior defects and three verification gaps remain in the frontend package.**

Scope: `6551a607..9bb08d3c`, restricted to `frontend/`. **Every citation below is against `9bb08d3c`.** I read the complete plan and frontend diff: 15 files, +1,564/-75. The log from `47472c90` to `9bb08d3c` contains no frontend commits.

Findings are ranked by the cost of the behavior that breaks or could escape its claimed guard. Existing green gates are the caller’s measurements. I made no repository edits, commits, builds or pushes. Mutation replays changed source strings in memory, loaded the revision through `git show`, transpiled TypeScript in memory, and executed existing assertions with Node assertions. React replays used the installed React Testing Library and jsdom. These were targeted replays, not Vitest suite runs.

In commands below, `G` abbreviates this Git prefix, run in the worktree:

```powershell
git -c safe.directory='C:/Users/Tatenda Bwerinofa/Projects/bs-heatmap-w1'
```

Node commands run from `frontend/`.

## 1. Zero is a permitted threshold, but it reaches undefined smoothstep edges

**Citations:** `frontend/src/features/heatmap/engine/HeatmapEngine.ts:152`; `frontend/src/features/heatmap/engine/palettes.ts:108`; `frontend/src/features/heatmap/HeatmapPopover.tsx:121`.

**Contract:** B4.2, `tasks/heatmap-range-colour-2026-09-05.md:2097`, says level zero is the identity because `styleOf` returns `filter: null`. It does not: it tests `volumeFilter` alone.

With the filter enabled and its slider at zero, the uniforms carry unit 1, level 0. Contracts mode similarly carries unit 2, level 0. Both execute `smoothstep(0, 0, x)`, which the supplied GLSL contract explicitly defines as undefined.

**Command executed:** a Node stdin probe loading `palettes.ts` at the review revision and calling its actual `styleOf` and `styleUniforms`. A standalone form is:

```powershell
@'
const cp = require('node:child_process');
const ts = require('typescript');
const src = cp.execFileSync('git', [
  '-c', 'safe.directory=C:/Users/Tatenda Bwerinofa/Projects/bs-heatmap-w1',
  'show', '9bb08d3c:frontend/src/features/heatmap/engine/palettes.ts'
], {encoding:'utf8'});
const out = {};
new Function('exports', ts.transpileModule(src, {
  compilerOptions:{module:ts.ModuleKind.CommonJS}
}).outputText)(out);
for (const unit of ['percent','contracts']) {
  const u = out.styleUniforms(out.styleOf({
    palette:'thermal', lightMode:false, volumeFilter:true,
    filterUnit:unit, filterPercent:0, filterContracts:0,
    exposure:1, gamma:1
  }));
  console.log(JSON.stringify({
    unit, filterUnit:u.filterUnit, filterLevel:u.filterLevel,
    edge0:u.filterLevel-u.filterLevel*.15, edge1:u.filterLevel,
    validEdges:u.filterLevel-u.filterLevel*.15<u.filterLevel
  }));
}
'@ | node
```

**Output:**

```text
{"unit":"percent","filterUnit":1,"filterLevel":0,"edge0":0,"edge1":0,"validEdges":false}
{"unit":"contracts","filterUnit":2,"filterLevel":0,"edge0":0,"edge1":0,"validEdges":false}
```

**Control:** the same calls with `volumeFilter:false` return `filterUnit:0` and `filterLevel:0`, taking the safe identity branch. This isolates the missing zero-level guard from a general plumbing defect.

**What fails:** the promised deterministic identity at a valid UI setting. I do not claim a particular bad pixel on a particular driver; no GPU result was measured here. Normalize zero to filter-off or explicitly bypass `smoothstep`. Pin zero in both units through the pixel gate, including comparison with an unfiltered draw.

## 2. W3 made W4’s hysteresis guard blind

**Citations:** `frontend/src/features/heatmap/engine/engineRingRef.test.ts:169` and `:172`; production comparison at `frontend/src/features/heatmap/engine/HeatmapEngine.ts:460`.

**Contract:** B3.3 requires 15% hysteresis; B3.10 names the 10%-move arm as the killer when that comparison is removed. The STATUS claim that W3 unpinned nothing from W4 is false.

The test uses size 10, reference 20 followed by a median of 22, and threshold 48. Before W3, shares 50% and 45.45% lay on opposite sides of 48. After W3, `sampleAt` cuts at 40.8%, so both references report the level.

**Command executed:**

```powershell
@'
for (const ref of [20,22]) {
  const share=10/ref*100, lower=48*(1-.15);
  console.log(JSON.stringify({ref,share,lower,passes:share>=lower}));
}
'@ | node
```

**Output:**

```text
{"ref":20,"share":50,"lower":40.8,"passes":true}
{"ref":22,"share":45.45454545454545,"lower":40.8,"passes":true}
```

I also executed all six original `engineRingRef.test.ts` bodies twice through the in-memory loader. The sole production mutation replaced:

```ts
Math.abs(next - this.ringRef) > this.ringRef * 0.15
```

with:

```ts
Math.abs(next - this.ringRef) >= 0
```

**Replay output:**

```text
{"mode":"original","mutations":0,"passed":6,"failed":0}
{"mode":"no hysteresis","mutations":1,"passed":6,"failed":0}
```

**Control:** changing only the test’s `percentStyle(48)` to `percentStyle(56)` in memory leaves the original six green and kills exactly the named mutant:

```text
no hysteresis FAIL holds the boundary on a 10 percent move: Expected values to be strictly equal:

undefined !== 10

{"mode":"no hysteresis","mutations":1,"passed":5,"failed":1}
```

**What fails:** a regression that recolors the whole ring on small reference moves now passes the guard claimed to prevent it. At threshold 56, the lower edge is 47.6%, between 45.45% and 50%. That is a verified minimal repair. Re-run this mutation after W3, not only at W4’s acceptance commit.

## 3. Both curve-control tests pass when their write handlers do nothing

**Citations:** `frontend/src/features/heatmap/HeatmapPopover.test.tsx:175` and `:189`.

**Contract:** B2.7 requires moving each slider to write the selected number. Each new arm arranges an already valid value, changes the input, then checks only type and bounds. The old value satisfies every post-change assertion.

**Command executed:**

```powershell
@'
for (const [name,oldValue,want,lo,hi] of [
  ['Contrast',.5,1.5,.2,3], ['Exposure',2,.5,.25,4]
]) console.log(JSON.stringify({
  name,afterNoOp:oldValue,want,
  passes:typeof oldValue==='number' && oldValue>=lo && oldValue<=hi
}));
'@ | node
```

**Output:**

```text
{"name":"Contrast","afterNoOp":0.5,"want":1.5,"passes":true}
{"name":"Exposure","afterNoOp":2,"want":0.5,"passes":true}
```

I also replayed the actual two test bodies, using their real component, stores, `render` and `fireEvent`. Each handler was replaced with `onChange={() => {}}` independently in memory; the other handler remained intact.

**Replay output:**

```text
{"mode":"original","mutations":0,"passed":2,"failed":0}
{"mode":"no gamma handler","mutations":1,"passed":2,"failed":0}
{"mode":"no exposure handler","mutations":1,"passed":2,"failed":0}
```

**What fails:** either UI knob can become inert while its claimed writeback guard stays green. The Playwright gate calls `engine.setStyle` directly, so it cannot cover the missing UI write. Assert gamma 1.5 and exposure 0.5 in the store after their respective events, then kill each handler mutant independently.

## 4. The contracts branch of the new shader fade is never exercised by the pixel gate

**Citations:** `frontend/src/features/heatmap/engine/HeatmapEngine.ts:155`; `frontend/scripts/headless-heatmap.mjs:1692`.

**Contract:** B4.2 changes both filter units. Phase 12 sets `unit:'percent'` in every draw. There is no contracts draw elsewhere in the script either.

**Command executed:**

```powershell
G grep -n contracts 9bb08d3c -- frontend/scripts/headless-heatmap.mjs
```

**Output:**

```text
(no output; exit 1)
```

A second source census printed:

```text
contracts occurrences in pixel gate: 0
```

The contracts assertions in `engineBins.test.ts:284`, `:293` and `:332` run `sampleAt`, not `FRAGMENT_SRC`. Their cases also sit outside the new fade’s interior or exactly at the upper threshold. They cannot establish a GPU fade for contracts.

**What fails:** replacing just the shader’s contracts `smoothstep` with the old hard cut would preserve every existing pixel-gate observation while removing the advertised smoothing in contracts mode. This is a source-proven coverage gap, not a claim that I ran a mutated GPU gate. Add contracts draws below, inside and at the top of the band; a shader-only hard-cut mutant must kill the interior arm.

## 5. The exact lower edge reports a level that the shader paints as ground

**Citations:** `frontend/src/features/heatmap/engine/HeatmapEngine.ts:645` and `:646`; shader at `:154` and `:155`.

**Contract:** B4.3 and `sampleAt`’s public contract at `:599` say the readout names a visible level and returns null where the filter paints ground. The strict less-than comparison admits equality at the lower edge; `smoothstep` returns zero there.

The STATUS block acknowledges this boundary but discounts it as float32-versus-float64 noise. Contracts give a counterexample with exact integer edges: threshold 100, band 15, lower edge 85.

**Command executed**, alongside an actual `sampleAt` fixture replay:

```powershell
@'
const f=Math.fround;
const lower=f(100-f(100*f(.15)));
console.log(JSON.stringify({
  lower,shaderPassAt85:0,cpuHides85:85<100-100*.15
}));
'@ | node
```

**Output:**

```text
{"lower":85,"shaderPassAt85":0,"cpuHides85":false}
```

The replay loaded `HeatmapEngine` at `9bb08d3c`, reused the column builder from `engineRingRef.test.ts`, and compared `sampleAt` with float32 evaluation of the documented smoothstep formula:

```text
{"size":84,"lower":85,"shaderPassFloat32":0,"sampleAt":null}
{"size":85,"lower":85,"shaderPassFloat32":0,"sampleAt":85}
{"size":86,"lower":85,"shaderPassFloat32":0.012740741483867168,"sampleAt":86}
{"size":100,"lower":85,"shaderPassFloat32":1,"sampleAt":100}
```

The `shaderPass` figures are arithmetic, not GPU readbacks. At `x=edge0`, the specified result is zero, and the edge arithmetic here resolves to the same integers in float32 and float64.

**What fails:** hovering the fully filtered 85-contract level reports an order where the heatmap shows ground. Exclude equality at the lower edge and pin lower-minus-one, equality, lower-plus-one and the upper edge. This resolves the counterexample without inventing a floating-point tolerance.

## 6. The palette swatches have no area to paint

**Citations:** `frontend/src/features/heatmap/HeatmapPopover.tsx:32`, `:41`, `:50` and `:59`; test at `frontend/src/features/heatmap/HeatmapPopover.test.tsx:69`.

**Contract:** B1.6 requires a gradient preview. Each new swatch is an empty span with only a background. Its parent button is a flex container with `align-items:center` (`frontend/src/components/Seg.css:16`), and nothing gives the span width, height, padding or flex growth. An empty flex item with these styles has no painted area.

**Commands executed:**

```powershell
G grep -n palette-swatch 9bb08d3c -- frontend/src/features/heatmap/HeatmapPopover.tsx
G show 9bb08d3c:frontend/src/components/Seg.css
```

**Relevant output:**

```text
32: <span data-testid="palette-swatch-thermal" style={{ background: swatch('thermal') }} />
41: <span data-testid="palette-swatch-inferno" style={{ background: swatch('inferno') }} />
50: <span data-testid="palette-swatch-viridis" style={{ background: swatch('viridis') }} />
59: <span data-testid="palette-swatch-grey" style={{ background: swatch('grey') }} />
```

I also rendered the actual component to markup, loaded every `frontend/src` CSS file at the revision into jsdom, and enumerated selectors matching each swatch. One output row:

```json
{"id":"palette-swatch-thermal","empty":true,"inlineProperties":["background-image","background-position","background-size","background-repeat","background-origin","background-clip","background-attachment","background-color","background"],"matchingRules":["* { box-sizing: border-box; }"]}
```

Inferno, viridis and grey produced the same empty state and matching rule.

A targeted Playwright layout measurement was attempted without starting Vite or running a build. It was **BLOCKED** by the read-only environment:

```text
browserType.launch: EPERM: operation not permitted, mkdtemp 'C:\Users\TATEND~1\AppData\Local\Temp\playwright-artifacts-XXXXXX'
```

This finding is established from markup/CSS layout rules; actual browser dimensions were not measured. The jsdom test checks the background string, so it passes without any visible preview.

**What fails:** all four promised previews remain invisible. Give the spans explicit dimensions and verify nonzero painted area in a browser. Keep the palette names and generated colors.

## Suspicions refuted and scope checked

- **W1 omitted the wider price band:** refuted against the contract. B1 is the seven-stop palette; B6 explicitly defers band expansion. The dispatch’s opening W1 summary conflicts with the plan. This is not a missing frontend implementation.
- **D509 clamp order regressed:** refuted. The shader reads `pow(clamp(raw * uExposure, 0.0, 1.0), uGamma)`. Executing `heatT` gives 1 for size 2000/ref 1000/exposure 0.5 and 0.75 for size 1500; phase 10 contains the over-reference top-stop arm.
- **W3 also destroyed the median-versus-mean discriminator:** refuted. Threshold 35 now cuts at 29.75%; median share is 50%, mean share 26.455%. They remain separated. It is the 48% hysteresis arm that lost separation.
- **Palette distances do not support the threshold:** refuted by recomputation. Minimum adjacent distances were thermal 25.0, inferno 21.6, viridis 21.7 and grey 13.4, matching Part A. All four have seven stops; the peak/luma/tail checks pass.
- **Typed-array sorting is lexical:** refuted by execution: `new Uint16Array([109,20,9]).sort()` returned `9,20,109`.
- **Rollback still leaves the readout on the ring reference:** refuted for the documented switch path. `draw` and `sampleAt` both call `activeRingRef`; the original rollback assertion passes, and phase 11 explicitly toggles the switch off and back on.
- **The repaired zero-reference pixel arm still samples an unpositioned book:** refuted by reading the entire phase. It sets the price window and asserts the exact `ramp(0.5)` color rather than merely “not saturated.”
- **New private-state assertions or unauthorized shape changes:** none found. The new ring tests observe `sampleAt` or the public collector output. The three existing whole-style assertions gained fields explicitly authorized by B2.4a; this was not a behavior-preserving prefactor.
- **Unasked production scope:** none found. The fixture parameter and DEV probe methods are required by B2/B3. Every changed frontend path traces to B1–B4.

No full gate was rerun. The only browser attempt was blocked by a temporary-directory permission error, not KILLED and not a failing product gate. The final `diff --check` emitted no errors; `git status` listed no changed paths, with warnings about an inaccessible global ignore file.