# D555: candles washed out by the heatmap

**STATUS** OPTION A CLOSED, IN CODE AND IN THE RECORD, NOT DEPLOYED. Every
review finding is worked and nothing on the candle half is left to me. The
deploy is the operator's call, and so are the three questions the review left
open. Option C open and independent.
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
- `0ee819af` the **D555 row** in `docs/work-inventory.md` rewritten from
  DIAGNOSED to SHIPPED, carrying the shas, the five mutants and their kills,
  the two mutants judged equivalent, and the blind-spot finding below. This
  file created in the same commit.
- `11927799` the review dispatch logged here BEFORE dispatching, plus the
  `.gitignore` negation the report needed. The date suffix puts the filename
  outside the `!docs/*-review.md` glob at the bottom of that file, which is the
  same trap the rev-3 block four screens above it records, so it took its own
  line rather than relying on the glob.
- `21f31aae` the review report landed as a tracked file, before acting on any
  finding of it. An artifact that exists only in a context window is an
  incident, not a schedule item.
- `6010c1ec` **the two record corrections the review forced**, F3 and F1, in
  `docs/work-inventory.md` and in this file. Both were false claims I wrote,
  and both are corrected in place with the false version left visible.
- `d7f1d282` the same F3 sentence in its third home, the test file's own
  docstring.
- `472ac807` **F2 red**. A 400-bar fixture at a 1.24 px pitch, the 1M opening
  view the review measured, failing at 1594 ground outlines landing in a
  foreign candle body.
- `48aea26d` **F2 red, boundary**. A second row at 2.92 px, the last pitch
  where the painted band still exceeds its slot, failing at 338. Without it a
  threshold of 2 px would have passed, since at 1.24 px that gate is off too.
  The same rows also pin pass 1's own failure, which is different: its casings
  cannot overwrite ink but their bands merge into one ground slab.
- `4feaaa75` **F2 green**. `const cased = slotW >= 3;` around both ground
  passes, `bw` reading the `slotW` the axis step already computes. Six mutants,
  five killed, one survivor recorded below. `npx tsc -b` exit 0, chart feature
  47 files / 1005 tests.
- `4b9de0ec` **F1, F4, F5, F6 and F7, all green**, plus the row that closes
  survivor G6. Nothing changed in `ChartEngine.ts`, so there is no red state to
  commit: the evidence is 19 applied mutants with 18 killed, eight of them
  newly. `npx tsc -b` exit 0, chart feature 47 files / 1007 tests.
- `c785d240` **the D555 row closed**. The three OPEN questions appended in the
  review's own terms, and the revert sentence corrected: it is two commits and
  not one, because `4feaaa75` rewrote the lines `68c245cf` added, so reverting
  `68c245cf` alone conflicts rather than applying.

### NEXT

**The phase review REPORTED and is committed at `21f31aae`**, as
`docs/d555-casing-phase-review-2026-09-10.md`, 598 lines, un-ignored by its own
line in `.gitignore`. Four majors and three minors, from 13 raw findings with
six refuted. Its citations resolve against `68c245cf`, so read one with
`git show 68c245cf:frontend/src/features/chart/engine/ChartEngine.ts` and not
by opening the working copy, which four sessions share and which moves.

The findings, in the order they are being worked:

| # | Finding | Shape | State |
|---|---|---|---|
| F3 | the blind-spot claim in the record was false | record | corrected, `6010c1ec` and `d7f1d282` |
| F1 | mutant Ma is a survivor, not an equivalent | record, then arm | corrected `6010c1ec`, killed `4b9de0ec` |
| F2 | pass 3's outline lands in the NEIGHBOUR's ink below `slotW 3` | behaviour | red `472ac807` and `48aea26d`, green `4feaaa75` |
| F4 | arm 1 never reads the outline's `lineWidth` | sensitivity | green `4b9de0ec` |
| F5 | no arm pins the doji `h` clamp | sensitivity | green `4b9de0ec` |
| F6 | deleting pass 1's `beginPath()` re-strokes leftover subpaths | sensitivity | green `4b9de0ec` |
| F7 | arm 2's width clause is `>` rather than `>= wick + 2` | sensitivity | green `4b9de0ec` |

⚠️ **F6 is pass 1's `beginPath()`, not pass 3's.** The review's own heading
says pass 3, which has no `beginPath()` to delete, being four `strokeRect`
calls; the mechanism it describes belongs to the batched wick casing at
`ChartEngine.ts:1388`. The finding is right and its label was wrong, so the row
above is corrected and the review's wording is left as it stands.

**F2 is the one that matters and it is a regression I introduced.** Pass 3
draws every outline AFTER every fill and the outline is 1 px wider per side, so
a bar's casing lands inside its NEIGHBOUR's body whenever
`slotW < bw + 1`, which with `bw = max(2, slotW*0.62)` floored at 2 reduces to
**`slotW < 3`**. Measured by the review at 1110 px of plot on the 1M timeframe
with 864 bars visible: `slotW` 1.25 and **58.2% of candle ink retained**, with
ground against ink at 1.68:1. Fit-all over the seven-day buffer, 10,080 bars:
`slotW` 0.107 and **12.8%**, ground against ink 10.62:1. At the 5M default and
coarser the cost is at most 1.2%. 1M is one persisted toolbar click away
(`useChartHistory.ts:24-25`, `view.ts:21`), so this is a view the operator
reaches rather than a corner case.

**The gate is `slotW >= 3` and it covers BOTH ground passes.** Pass 3's own
condition is `slotW >= bw + 1`, which is exactly `slotW >= 3` while `bw` floors
at 2 and is satisfied for free above 3.226. Pass 1 cannot overwrite ink,
because it is all-bars-before-all-ink, but its 3 px halos merge into one
another below `slotW 3` and become a solid ground slab over the map, which is
the option B that D555 rejected. So one gate turns the whole device off exactly
where the device cannot work, degrading to the pre-fix rendering rather than to
something worse.

**Every finding is worked, all seven are listed under DONE, and the record step
landed at `c785d240`. NOTHING ON THE CANDLE HALF IS LEFT TO ME.** A cold reader
picking this up should not start work here. Three things remain and all three
are the operator's:

1. **The deploy.** `scripts/deploy.ps1` is the only build allowed to produce a
   `frontend/dist`, and until it runs none of this reaches a browser. This is
   also the one thing nobody has measured: every number in the record is
   computed geometry or a recorded call, and the complaint was a picture.
2. **The three OPEN questions the review left**, carried in full in the D555
   row and at `docs/d555-casing-phase-review-2026-09-10.md:581-599`: the
   uncased `else` line-chart branch, which is a scope question rather than a
   defect; F6's blast radius; and the recording fake having no contract test
   and nowhere to run one, which amends how D497 binds under jsdom.
3. **Option C**, the near-mid saturation, under OPEN below and independent of
   A. Its product is a picture a human reads, so it is not mine to take.

The candle half of the operator's report is answered; the saturation half is
option C.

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
  doji body clamps to 1.2 px. Since `4b9de0ec` the arm reads the outline's
  PAINTED BAND rather than its rect, which is what pins the offset to the line
  width instead of merely pinning an outline that sits outside the fill: the
  band's inner edge is exactly tangent to the fill, so any width or offset that
  does not match its partner fails. F4 is the finding that forced this, and the
  rect-only form it replaced passed a 3 px and a 6 px outline.
- **NOT extracted into its own module**, even though every sibling drawing
  concern is (`restingBand`, `profileBand`, `levelsOverlay`) and the design
  principles favour it. The D555 row scopes A as additive drawing in one
  branch, revertible in one commit; an extraction exceeds that scope and
  breaks the revert property.
- **A new test file rather than an arm in `ChartEngine.test.ts`**, which a
  peer session owns (stated at `plotFrame.test.ts:6`).
- ⚠️ **Two mutants were judged equivalent rather than force-killed, and ONE
  OF THE TWO WAS A SURVIVOR.** The phase review found it, and this bullet's
  own closing line about an equivalence being a prompt to re-derive is what
  invited the check. **Moving the outline pass ahead of the fill is NOT
  unobservable**, and the reason it is not is asserted three paragraphs above
  it in my own commit message: pass 3's top edge is centred on `y1-0.5`, so at
  `lineWidth 1` it paints `[y1-1, y1]` across `x` in
  `[X-bw/2-1, X+bw/2+1]`, which contains `x = X` for every `bw >= 2`. So it
  crosses the wick wherever `yHigh < y1-1`, which `BARS[0]` satisfies by 98 px
  at `H = 400`. **Last, as shipped, that crossing lands a 1 px band of ground
  over the wick where it leaves the body, which is the pass's stated purpose.
  Moved ahead of pass 2, the coloured wick is drawn over it and the band is
  gone.** The two orders therefore differ in a pixel the arms could have read,
  so it is a gap in the arms and not an unkillable mutant. **Closed at
  `4b9de0ec`**, by the one arm in the file that reads the call order, and Ma is
  the only mutant that arm kills. The **other** one holds on both instruments:
  pass-3 `lineWidth` 1 to 0 is invalid, so canvas keeps the 1 that pass 2
  assigns on every iteration.

### The finding worth carrying out of this task

**No test observed `strokeStyle` or `strokeRect` geometry through `draw()`,
and that is the blind spot this defect sat in.** `ChartEngine.ts:1153-1154` is
`const x = this.canvas.getContext('2d'); if (!x) return;`. The `canvas`
package is not installed, so under jsdom that call answers null and `draw()`
returns; the global stub at `src/test/setup.ts:82-117` is the only reason
`draw()` runs at all, and it is a no-op. Every engine-level recorder in the
suite discards strokes: `ChartEngine.test.ts:107` and `:222` are both
`strokeRect: () => undefined`, and the only files recording `strokeStyle` at
all are the overlay-module tests, which drive the overlay functions through
their own `DrawContext` and never enter `draw()`.

⚠️ **I first wrote this as something stronger and FALSE, and the correction
stays visible because the false version is a licence to delete drawing
code.** It claimed every line after the guard could have been deleted with
all 1,003 chart tests still green. It could not: `ChartEngine.test.ts`
installs four per-canvas recorders of its own at `:88`, `:137`, `:185` and
`:1773`, shadowing `getContext` exactly as this new file does and so never
touching the global stub, and three assertions refute the counterfactual
outright (`:1452` counts candle-body `fillRect`s and would read 0, `:596`
needs the crosshair stroke, `:620` needs the eleven grid strokes). One grep
of the sibling test file would have caught it before it was committed.

The seam that fixes it is honest rather than a reach into private state:
`getContext` is called on a **test-supplied** canvas, so shadowing it on one
element with a recording context is a fake at a real collaborator boundary.
Precedent for implementing only the members the pass calls is
`restingBand.test.ts:560-604`. Unlike the GLSL path, which has no WebGL2 in
jsdom at all, the 2D path has always been reachable and nobody had reached it.

The arms assert the property and not the call sequence, per D497's second
axis: SOME ground outline encloses each body, SOME earlier and wider ground
stroke covers each wick. Re-batching the casings or reordering them among
themselves leaves them green; removing the casing is what fails them.

⚠️ **One arm added at `4b9de0ec` reads the sequence deliberately, and the
paragraph above read as a blanket rule until then.** The z-order between the
outlines and the coloured ink is not a refactor axis: it is the behaviour, for
the reason the Ma bullet gives. An arm that could not tell the two orders apart
would be blind to a defect rather than tolerant of a rewrite, which is the
distinction D497's second axis turns on and not an exception to it.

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

Two more were applied and NOT killed. Both were recorded as equivalent, which
the review refuted for the first of them.

| # | Mutant | Recorded | True verdict |
|---|---|---|---|
| Ma | pass 3 moved ahead of pass 2 | equivalent | ⚠️ **SURVIVOR**, mechanism in DECIDED above; killed at `4b9de0ec` |
| Mb | pass-3 `lineWidth` 1 to 0 | equivalent | equivalent, holds |

⚠️ **Mb holds on the browser and is UNKILLABLE in this harness for a second
and weaker reason, which the record should not conflate.** In a browser the
canvas spec ignores a zero, negative, infinite or NaN `lineWidth`, so the width
stays at the 1 pass 2 assigned and the two versions draw the same pixels. The
recording context does not model that rule, so it faithfully reports a width of
0, and the arms pass anyway because a zero pad is still tangent to the fill.
The verdict is right; only one of the two reasons is about the product. This is
the same gap the OPEN question about the fake having no contract test names.

The review reproduced all five kills and both gates exactly, and it ran a
further 19-mutant mechanical sheet of its own. Nine of those survived at the
time of the review and are what F4 to F7 existed to kill: N1, N3, N4, N5 and
N7 among them.

Six more on the F2 gate, at `4feaaa75`. The two dense rows are the 1.24 px and
2.92 px fixtures.

| # | Mutant | Result |
|---|---|---|
| G1 | never cased | arms 1 and 2 |
| G2 | always cased | both dense rows |
| G3 | pass 1 ungated | both dense rows, on the MERGE half |
| G4 | pass 3 ungated | both dense rows, on the OUTLINE half |
| G5 | threshold 3 to 2 | the 2.92 px row alone |
| G6 | threshold 3 to 4 | ⚠️ **SURVIVOR** at `4feaaa75`, killed at `4b9de0ec` |

G3 and G4 together are why the merge assertion is worth its lines: the two
passes fail in different ways and each mutant kills exactly one half.

G5 is the whole reason for the second fixture. At 1.24 px a 2 px threshold is
also off, so the extreme row passes it; only a row inside the band between the
two candidate thresholds can tell them apart.

⚠️ **G6 is a real gap, not an equivalence.** Nothing asserts the casing is ON
between 3 px and 4 px, so a threshold tightened into that band silently drops
the device on a pitch where it works. The arms bracket the number from below
only. **Closed at `4b9de0ec`** by a 155-bar row at a 3.207 px pitch, the
tightest pitch at which the device fits: above the 3 px threshold and below the
3.226 px where `bw` stops flooring at 2, so it is the narrowest slot the floored
width ever has to sit in. That row asserts enclosure AND both bleed properties,
which pins the threshold from both sides at one pitch.

Eight more at `4b9de0ec`, the sensitivity set. Nineteen were applied in that
pass and eighteen killed, the survivor being Mb above; these eight are the ones
that were surviving before it and are what each finding's arm exists for. Each
is killed by the arm written for it, and M1 to M5, G1 to G5 were all re-run and
all still die, so no new guard unpinned an old one.

| # | Mutant | Newly killed by |
|---|---|---|
| Ma | pass 3 moved ahead of pass 2 | F1's ordering arm, and nothing else |
| N4 | pass 3 `lineWidth` 1 to 3 | F4's band predicate, arms 1 and the tight row |
| N5 | pass 3 `lineWidth` 1 to 6 | F4's band predicate, arms 1 and the tight row |
| N7 | outward offset 0.5 px to 0.05 px | F4's band predicate, arms 1 and the tight row |
| N8 | the doji's 1.2 px `h` clamp removed | F5's clamp assertion |
| N9 | pass 1's `beginPath()` deleted | F6's segment count |
| N10 | pass 1 `lineWidth` 3 to 2 | F7's `>= wick + 2` clause |
| G6 | threshold 3 px to 4 px | the 3.207 px row |

N4, N5 and N7 are one finding's worth: all three move the painted band while
leaving the rect outside the fill, so the rect-only predicate passed all three
and the band predicate kills all three. N10 is the pair of M1: M1 took the halo
to the wick's own width and died on `>`, N10 took it to one more than the wick
and needed `>= wick + 2`.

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
- **The `else` line-chart branch is not cased**, and the review could not tell
  whether that is a decision or an omission. `ChartEngine.ts:1356-1357`'s D500
  comment treats the two branches as peers, and the same opaque heatmap sits
  behind a 1.6 px `C.acc` stroke. The D555 row scopes A to the candle branch
  and gives no reason for excluding the other. The operator's report named
  candles, so it may be correctly out of scope; that is the request axis, which
  `trace-to-request` owns and neither of us has run here.
- **F6's blast radius.** The mechanism is settled: canvas `stroke()` never
  clears the path, so deleting pass 3's `beginPath()` re-strokes whatever
  subpaths are current, and the time-axis tick at `:1288-1291` guarantees at
  least one while `kstep < vn - 2`. What is not established is whether any of
  the four pre-price overlay calls at `:1347-1353` can leave the path empty on
  some inputs, which decides whether the mutant shows in every frame or only
  some. It does not change the finding.
- **The recording fake has no contract test and there is nowhere to run one.**
  D497 wants the same assertions run against the fake and the real thing; the
  real thing is a browser canvas, which this suite does not have by
  construction. That deserves a recorded decision rather than leaving the rule
  silently unmet, and the decision is not mine to take quietly, because it
  amends how D497 binds this repo.
