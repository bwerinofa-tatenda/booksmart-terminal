# D555: candles washed out by the heatmap

**STATUS** OPTION A SHIPPED, NOT DEPLOYED. Option C open and independent.
**LAST UPDATED** 2026-09-10

## STATUS block

The operator reported on 2026-09-09 that the heatmap fill around current price
washes the candles out, worst on ES and also visible on NQ, with two
screenshots. D555 diagnosed and measured it, then offered four devices. The
operator said "continue with the recommended for d555", so **option A is a
decision I recommended and they ratified. Per D298 it is MINE, not theirs, and
it must not be described back to them as their choice.**

Option A cases the candle layer in the chart ground colour. It is built, green,
mutation-tested and committed. Nothing is deployed.

### DONE

- `0309161c` **red**. New file
  `frontend/src/features/chart/engine/candleCasing.test.ts`, two arms, both
  failing on the casing rather than on the fixture: the two `toHaveLength`
  checks passed on that commit, so the pass really did draw four bodies and
  four wicks and what was absent was any ground-coloured stroke around them.
- `68c245cf` **green**. `ChartEngine.ts:1359-1405`, three passes where there
  was one. `npx tsc -b` exit 0; the whole chart feature 47 files / 1003 tests.
- The **D555 row** in `docs/work-inventory.md` rewritten from DIAGNOSED to
  SHIPPED, carrying the shas, the five mutants and their kills, the two
  mutants judged equivalent, and the blind-spot finding below. Committed with
  this file.

### NEXT

**A phase review is RUNNING.** Logged here before dispatch, because a running
leg is the one kind of state a resume cannot rebuild.

| Fact | Value |
|---|---|
| Agent | `opus-phase-reviewer` |
| Report path | `docs/d555-casing-phase-review-2026-09-10.md` |
| Un-ignored at | `.gitignore`, beside the band-collision precedent |
| Reviewing | `0309161c` (red) and `68c245cf` (green) |
| Scope | the candle casing only: the fix, the two arms, the mutation reasoning, whether the arms are change detectors |
| Did it leave anything? | `Get-ChildItem docs/d555-casing-phase-review-2026-09-10.md` |

Its findings cite lines against `68c245cf`, so resolve a citation with
`git show 68c245cf:frontend/src/features/chart/engine/ChartEngine.ts` rather
than by opening the working copy, which four sessions share and which moves.

While it runs, `ChartEngine.ts`, `candleCasing.test.ts`, the D555 row and this
file are the leg's inputs and are not to be edited.

Once it reports: act on the findings, then option A is closed. The candle half
of the operator's report is answered and the saturation half is option C,
which is a separate question listed under OPEN.

If a viewer wants to see it, the frontend dev server is
`cd frontend && npm run dev` on Vite :5173. **Never run a bare
`npm run build`**: `frontend/dist` is bind-mounted into the running caddy
container on the public TLS edge, so a build deploys.

### DECIDED

- **A over B, C and D.** The measurement is what picks it. Candle ink measures
  5.20:1 to 7.98:1 against the chart ground, over WCAG's 4.5:1, so candles are
  legible everywhere the map is not; against the thermal ramp it is under
  3.0:1 at six of the seven stops, worst pair 1.02:1. The heatmap is opaque
  (`HeatmapEngine.ts:157` mixes the ramp over the ground and `fragColor` takes
  alpha 1.0), so there is no partial escape. The casing works whatever the
  ramp does because the outline is the ground colour, whose contrast against
  candle ink IS that 5.20:1 figure: the candle's own inner edge always has
  known contrast, and where the ramp happens to sit near the ground colour,
  ramp against ink is high instead. At least one boundary is always strong.
- **Three passes, batched.** The wick casings are one path for the pane rather
  than a stroke per bar, `geom` precomputes so `px2y` runs once per bar
  instead of once per pass, and the outlines go last so they sit over the fill
  and over the wick where it leaves the body.
- **The outlines are offset half a line width OUTWARD.** Stroked on the body's
  own rect a 1 px line straddles the edge, which eats half of a doji, and a
  doji body clamps to 1.2 px. The test arm asserts STRICT enclosure, which is
  what pins this rather than merely pinning that an outline exists.
- **NOT extracted into its own module**, even though every sibling drawing
  concern is (`restingBand`, `profileBand`, `levelsOverlay`) and the design
  principles favour it. The D555 row scopes A as additive drawing in one
  branch, revertible in one commit; an extraction exceeds that scope and
  breaks the revert property.
- **A new test file rather than an arm in `ChartEngine.test.ts`**, which a
  peer session owns (stated at `plotFrame.test.ts:6`).
- **Two mutants judged equivalent rather than force-killed.** Moving the
  outline pass ahead of the fill is unobservable, because the outline is
  offset outward and never overlaps the fill. Pass-3 `lineWidth` 1 to 0 is
  invalid, so canvas keeps the 1 already set. An equivalent mutant is a
  prompt to re-derive, not a pass, and both were re-derived to that
  conclusion rather than assumed.

### The finding worth carrying out of this task

**Everything after `ChartEngine.ts:1154` was unobservable to the suite, and
that is the blind spot this defect sat in.** `:1153-1154` is
`const x = this.canvas.getContext('2d'); if (!x) return;`. The `canvas`
package is not installed, so under jsdom that call answers null and `draw()`
returns; the global stub at `src/test/setup.ts:82-117` is the only reason
`draw()` runs at all. Because the stub is a no-op and records nothing, every
line after that guard could have been deleted with all 1,003 chart tests
still green.

The seam that fixes it is honest rather than a reach into private state:
`getContext` is called on a **test-supplied** canvas, so shadowing it on one
element with a recording context is a fake at a real collaborator boundary.
Precedent for implementing only the members the pass calls is
`restingBand.test.ts:560-604`. Unlike the GLSL path, which has no WebGL2 in
jsdom at all, the 2D path has always been reachable and nobody had reached it.

Both arms assert the property and not the call sequence, per D497's second
axis: SOME ground outline strictly encloses each body, SOME earlier and wider
ground stroke covers each wick. Re-batching the casings or reordering them
among themselves leaves both green; removing the casing is what fails them.

### Mutation

Five applied, five killed, each by exactly one arm and nothing else,
`1 failed | 279 passed` every time against a 10 files / 280 tests baseline.

| # | Mutant | Killed by |
|---|---|---|
| M1 | casing `lineWidth` 3 to 1 | arm 2 |
| M2 | casing `C.bg` to `C.line` | arm 2 |
| M3 | outline back onto the body's own rect | arm 1 |
| M4 | outline `C.bg` to `C.line` | arm 1 |
| M5 | casing drawn AFTER the coloured wick, so it erases it | arm 2 |

M5 is the one the ordering clause exists for: arm 2 requires the ground stroke
to be EARLIER in the pass than the wick it cases, which is what makes a casing
drawn over the wick observable at all.

### OPEN

- **Option C: the near-mid saturation.** Separable from A and untouched by it.
  `HeatmapEngine.ts:143` takes `size = max(size, ...)` across the whole drawn
  row's `uBinTicks`, so a row shows its loudest tick rather than its typical
  one, and `:150-151` normalises by the ring-median `uRingRef`. Near the mid,
  where resting size is largest, that drives `t` to 1.0 across a contiguous
  block, which is the saturated slab the operator photographed. ES shows it
  worst because ES rests its size nearest the mid of the three, which is
  D514's own reasoning. **It is a decision to reopen rather than a knob**:
  `:133-134` records MAX-over-SUM as a deliberate D500 ruling, and C changes
  the meaning of every pixel on the chart to fix a legibility problem in one
  band. It also belongs to the operator, because its product is a picture a
  human reads.
- **Not measured: how A looks on a live ES chart.** A residue table says what
  the code draws, never how it reads. The arms pin the geometry and the
  colour; only a rendered frame answers whether 3 px of casing is the right
  weight.
