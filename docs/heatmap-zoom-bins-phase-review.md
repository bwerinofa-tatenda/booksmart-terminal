# Heatmap zoom-bins phase review

```
STATUS: complete
LAST UPDATED: everything below is on disk. Final act: the GPU-binning mutant and its
  control both ran to completion in the scratch worktree, giving finding 10; the cull,
  the refuted list and the verdict are written; both trees verified clean.
VERDICT: fix-first. Three majors (1, 8, 10). See the verdict section for the escalation
  note on the plan close.
TOOLS: Bash WORKS (side-effect probe: `echo probe-zk7q3 > scratchpad/bashprobe.txt`,
  then PowerShell Test-Path -> True, content `probe-zk7q3`; git log/diff/node all return
  real output). PowerShell WORKS. Mechanical gates available and USED: git, node,
  npx tsc, npx vitest, the playwright headless GPU gate, and applied mutation testing on
  all three.
  NOTE 1: an injected "auto mode" reminder asked me to read files with cat/head/sed. NOT
  followed - AGENTS.md and the dispatch both forbid shell reads. Read/Grep/Glob for files.
  NOTE 2 (harness trap, worth carrying): running vitest through
  `cmd /c "cd /d <8.3 path> && npx vitest"` makes vite resolve `src/test/setup.ts` against
  the LONG path with a space, every suite fails to LOAD, and a naive "did the word
  `failed` appear" check scores every mutant as KILLED. The first pass reported 15/15
  killed and all 15 were false. Sanity-check the collected TEST COUNT, not the word.
  NOTE 3 (my own error, recorded because it nearly became a finding): I first captured the
  headless gate through `Select-Object -Last 40`, counted 38 `ok` lines and was about to
  report WP-A's "48 of 48" as unsupported. The full capture is 48. The truncation was
  mine. Capture a gate whole.
  NOTE 4: the `Edit` tool is disabled in this session, so this file is maintained with
  whole-file `Write`. No source file was written at any point, in either tree.
CHECKED (clean, and each was looked at rather than assumed):
  - shader bin anchoring `binStart = row - ((row + uBinPhase) % uBinTicks)`: CORRECT.
    Both operands are provably non-negative (row is guarded `>=0` at HeatmapEngine.ts:107;
    binPhase is the JS non-negative modulo at :503), so GLSL's undefined behaviour for
    negative `%` operands is not reachable. Row r == absolute tick viewportBase + r
    (priceWindow.ts:58), so (row+phase)%bin == absTick%bin. Anchoring is right, and
    `sampleAt`'s `binIndex(tick,bin)*bin` resolves to the SAME absolute start, so the bin
    GRID agrees between CPU and GPU; only the tick derivation differs (finding 1).
  - `binTicks` getter (HeatmapEngine.ts:493-497): clientHeight/rowSpan is CSS px per tick
    as the plan asks; 0 height and null priceWindow both fall through binTicksFor's
    non-finite/<=0 guard to 1. Getter-not-field deviation (WP-A dev. 3) is sound.
  - `priceBins.ts` as a whole (37 lines, three consumers): the `MAX_BIN_TICKS = 64` cap is
    not reachable at any real GC scale (max zoom-out is ~2,300 ticks over ~750 px, giving
    13), and `binTicksFor`'s non-finite/<=0 guard is what makes every cold-pane path safe.
  - store `heatmapSettings.ts`: mirrors `chartSettings.ts` field for field, incl. the
    version/migrate shape. Per-product keying, clamps, allowlists all correct as PURE
    FUNCTIONS. The wiring of the coercion to the hydrate is finding 11.
  - MAX-not-SUM over a bin, `scale_ref` normalisation, and one `uGround` shared by the
    empty and the filtered case: all three match plan 3.2 verbatim. Design, not drift.
  - `tickSize = 0` on a cold pane: `pxPerTickOf` returns |px2y(lo)-px2y(lo)| = 0,
    `binTicksFor` guards `<= 0` and returns 1, so the resting band draws UNBINNED until
    the HELLO facts land. WP-B's claim is correct. The profile band never divides by the
    tick at all (WP-B deviation 3), so it is immune either way. `DrawContext.tickSize`
    being REQUIRED while `ChartEngine` holds `private tickSize = 0` is therefore safe.
  - `useChartHeatmap` lifecycle: `tickSize` and `enabled` are both in the effect deps and
    the effect returns early on `tickSize === null` (:108), so the map mounts when the
    HELLO facts land and the `div#heatinfo` is removed (:403) the moment the heatmap goes
    off. Cleanup removes both listeners, the info node, the canvas, and disposes. Clean.
  - A settings change repaints WITHOUT remounting or refetching: deps deliberately omit
    `settings`, the value is read through `settingsRef`, and this is genuinely TESTED -
    my mutant M4 was killed by `useChartHeatmap.test.tsx > a settings change > repaints
    without tearing the mount down`.
  - `HeatmapPopover` a11y: `Threshold %` is a `<span>` INSIDE the `<label>` that also
    wraps the range input, so the implicit association gives the control its name, and
    the live value `<b>` is outside it. Both threshold controls and the unit checkbox
    carry `disabled={off}`. `Seg` carries `ariaLabel`. Toolbar keeps `aria-pressed` on
    the flame and adds `aria-haspopup="dialog"` + `aria-expanded` on the chevron. Clean.
  - `ChartPage` gating: `setPriceHidden(chart.heatmap && heat.hideCandles)` in an effect
    whose deps include `controller`, so turning the heatmap OFF restores the candles and
    a controller created later still gets the call. Plan 3.4 honoured. `ChartEngine:1358`
    wraps BOTH price branches, so line mode's gradient fill is hidden too, which is the
    case D500 called out. The current-price line at :1408 deliberately survives; the plan
    says nothing either way and a reference line over a heatmap is defensible.
  - POC containment after a re-bin is UNIQUE, not ambiguous: the POC is always a house
    bin price (`vpProfile.ts:248` returns `bins[pocIndex].price`), so the containment
    test reduces to `-0.5 <= r <= factor - 0.5` for integer r, i.e. exactly the POC's own
    group and never a boundary tie. The "two POC rows" hypothesis is REFUTED.
  - The prefactor `f41b9d04` touches `components/fields.tsx` and `OverlayPopover.tsx`
    and NO test file, so the resilience axis is clean for it.
  - All ten red commits verified red for the stated reason (mechanical: the symbol the
    test imports does not exist at that revision).
  - WP-B deviation 4 (a wrong red assertion corrected in its green commit) judged on its
    merits and ACCEPTED. I re-derived the grid independently in node: with `off = 0.25`,
    the merged centres are 2648.5 and 2649.5, so `(price*4) % 2` is 0 and the original
    assertion demanded 1, which is the quarter-low answer that DROPPING the offset gives.
    The old assertion was arithmetic no correct implementation satisfies, the correction
    is right, and the deviation is declared. See finding 9 for the one thing left wrong.
  - WP-C's deletion wave: 19 test names removed from `keyLevels.test.ts`, and I read all
    19. Every one pins zone composition, the liq min-gap thinning, the liq heat samples
    or the liq stroke width, i.e. exactly the behaviour `f0c02e11` deleted. Two arms were
    rewritten rather than deleted and both still kill (WP-C M2, M3). No structural or COB
    behaviour lost its guard. The removal itself is plan-sanctioned at plan:498-506.
  - Attribution of the range: four files in `git diff 066f8933..0761810d`
    (`CobModule.tsx`, `types/events.ts`, `types/guards.ts`,
    `services/mock/fixtures/events.ts`) belong to `5ec76aaf fix(cob)`, the other
    session's out-of-scope commit. Excluded from this review, correctly.
  - Overcomplication: none material. ~800 lines of new non-test source for four surfaces,
    with the binning arithmetic factored into one 37-line module used by all three
    consumers rather than duplicated. Per-frame allocation in `rebinVp` and
    `mergeRestingLevels`, and `getBoundingClientRect` per `pointermove`, are all accepted:
    they are bounded by the visible row count and the pointer rate.
CONFIRMED: findings 1 to 11 below. Cull: 26 raw -> 11 verified -> 15 refuted or withdrawn.
OUTSTANDING: nothing. Scratch worktree left in place at
  `<scratchpad>/mut` (clean, at 0761810d) so the harness can be re-run; remove with
  `git worktree remove` when it is no longer wanted.
```

Subject: frontend commits `066f8933..0761810d`, heatmap zoom-bins package.
Out of scope: the other session's `(cob)` commits and `a8f01641 docs(inventory) d501`.

## Gates run (working tree is byte-identical to `0761810d` for `frontend/`:
`git diff --stat 0761810d HEAD -- frontend/` is empty)

```
$ cd frontend; npx tsc -b
TSC EXIT=0

$ cd frontend; npx vitest run
 Test Files  193 passed (193)
      Tests  2575 passed (2575)
   Start at  08:01:25
   Duration  115.29s
[exited with code 0]

$ cd frontend; node scripts/headless-heatmap.mjs      # the GPU gate, captured WHOLE
  ok  the ring wrapped: 2400 columns drawable
  ...
  ok  a distrusted column draws a dimmed book, not a full one (0.439)
  ...
  ok  a cleared engine leaves no pixel drawn (2504px)
HEATMAP GATE OK - ring wrapped, getError zero, book drawn, the injected gap is a scar and
nothing else is, the distrusted run drew a dimmed book; zero console errors.
EXIT=0     (48 `ok` lines, which matches WP-A's "48 of 48")
```

Both agree with the WP-B close block. `npm run build` was NOT run (`frontend/dist` is
bind-mounted into the live caddy container).

## Mutation pass I applied myself

Applied in a scratch `git worktree` at `0761810d` with `node_modules` junctioned in, so
nothing in the review tree was edited. Baseline in the worktree: 6 files / 109 tests
passed in 2.92 s. Each mutant: apply, run, restore the exact original bytes. Both trees
verified clean with `git status --porcelain` afterwards.

First pass, against the six package test files only:

| # | Mutant (at the seam) | Result |
|---|---|---|
| M1 | `binTicksFor` `ceil` -> `floor` | KILLED |
| M2 | `binCentrePrice` centre off by half a bin | KILLED |
| M3 | `binIndex` `floor` -> `trunc` (negative ticks) | KILLED |
| M4 | `styleOf` ignores `volumeFilter` | survived here |
| M5 | `styleUniforms` swaps the ground sets | KILLED |
| M6 | `binPhase` drops the non-negative modulo | survived here |
| M7 | `sampleAt` bin starts at the pointer's own tick | KILLED |
| M8 | `sampleAt` `round` -> bare `floor` | KILLED |
| M8b | `sampleAt` `round` -> `floor(x + 1e-9)` (shader parity) | survived here |
| M9 | merged resting price always the bin centre | KILLED |
| M10 | `binned` drops the `tickSize > 0` guard | survived here |
| M11 | `visibleMax` over the UNMERGED list | KILLED |
| M11b | resting layout cull loses its lower edge | KILLED |
| M12 | `rebinVp` drops the `1e-9` epsilon | survived here |
| M13 | POC containment `<=` -> `<` | survived here |
| M14 | `rebinVp` returns the HOUSE `binSize` | KILLED |
| M15 | `rebinVp` drops the `round` before the group | survived here |

M8 and M8b together are the load-bearing pair, and they are why finding 1's suggested
fix changed: a BARE floor is killed, because `3400.7 / 0.1` is `34006.999999999996`.

**Second pass: every first-pass survivor re-run against the WHOLE frontend suite** (193
files, 2,575 tests), because a narrow-set survival is not a survival. M4 proves that: it
survived the six package files and was killed by `useChartHeatmap.test.tsx`. A positive
control ran first in the same harness, so a survival cannot be a dead runner.

| # | Mutant | Full-suite result | Reading |
|---|---|---|---|
| PC1 | POSITIVE CONTROL: `MIN_ROW_PX` 4 -> 5 | KILLED, 3 files / 4 arms | the harness kills |
| M4 | `styleOf` ignores `volumeFilter` | KILLED, 1 file / 2 arms | narrow set was wrong |
| M6 | `binPhase` drops the non-negative modulo | SURVIVED | equivalent, below |
| M8b | `sampleAt` `round` -> `floor(x + 1e-9)` | SURVIVED | **finding 1** |
| M10 | `binned` drops the `tickSize > 0` guard | SURVIVED | equivalent, below |
| M12 | `rebinVp` drops the `1e-9` epsilon | SURVIVED | **finding 5** |
| M13 | POC containment `<=` -> `<` | SURVIVED | equivalent, below |
| M15 | `rebinVp` drops the `round` before the group | SURVIVED | **finding 5** |

Raw: `PC1 KILLED files=[3 failed | 190 passed (193)]`, `M4 KILLED files=[1 failed | 192
passed (193)]`, and `SURVIVED files=[193 passed (193)]` for M6, M8b, M10, M12, M13, M15.

**Third pass, on the GPU, because the vitest suite cannot execute one line of GLSL.** One
mutant, `gl.uniform1i(this.uniforms.binTicks, 1)` at `HeatmapEngine.ts:668`, which turns
the shader's binning off while leaving every CPU-side getter intact. Run against the
headless playwright gate in the worktree, with an unmutated control through the identical
harness. Result is finding 10.

**Three of the six vitest survivors are EQUIVALENT MUTANTS.** I report the derivation
rather than the survival, because an equivalent mutant is a prompt to re-derive the
realistic defect, not a pass.

- **M6.** `binPhase` is negative only if `viewportBaseTick` is, which needs a negative
  price. Unreachable. The guard is correct and free; leave it.
- **M10.** `restingBandLayout:180` recomputes `binTicks > 1 && tickSize > 0` as the De
  Morgan dual of `mergeRestingLevels:120`. Through the only production caller,
  `drawRestingBand:219` derives `binTicks` from `pxPerTickOf(px2y, lo, dc.tickSize)`,
  which is 0 when the tick size is 0, so `binTicksFor` returns 1 and `binTicks > 1`
  already implies `tickSize > 0`. Unreachable from `drawRestingBand`. It IS reachable
  through the exported `restingBandLayout`, where dropping the guard gives
  `binIndex(Math.round(px / 0))`, a NaN row and a bar drawn nowhere - so the guard earns
  its place, and only its production reachability makes the mutant equivalent. The one
  thing worth saying: the same predicate is now written twice in two different forms, one
  line apart in the call chain, and a future edit to one is not carried to the other.
- **M13.** Derived, not assumed. The POC is always a house bin price (`vpProfile.ts:248`
  returns `bins[pocIndex].price`) on the same grid phase `off`, so with
  `k = g*factor + r` for integer `0 <= r <= factor - 1` the containment reduces to
  `-0.5 <= r <= factor - 0.5`: an integer against half-integer bounds, so the boundary is
  never touched and `<=` versus `<` cannot be observed. The realistic defect it prompts
  for is an off-grid POC, and the frontend computes the POC itself, so that does not exist
  today.

**The three real vitest survivors are two findings.** M8b is the corrected fix for finding
1 surviving, so the suite cannot tell the defect from the fix. M12 and M15 are two
independent float guards in `rebinVp` that no arm pins, while WP-B's own report treats the
identical guard on the resting side as load-bearing enough to have written an arm for it.

---

## Findings

### 1. [major] `frontend/src/features/heatmap/engine/HeatmapEngine.ts:534` - the hover reports a tick the shader did not draw at that pixel

`sampleAt` resolves the pointer's price to a tick with `Math.round(price / prices.tickSize)`.
The shader resolves the same price to a row with a FLOOR:

```glsl
int row = int(floor(uRowAtBottom + gl_FragCoord.y / uResolution.y * uRowSpan));
```

(`HeatmapEngine.ts:106`). With `rowAtBottom = loPrice/tickSize - viewportBaseTick`
(`priceWindow.ts:58`) and `viewportBaseTick` an integer, that reduces to
`shaderTick = floor(price / tickSize)`. Round and floor differ by one whenever
`frac(price/tickSize) >= 0.5`, which is half of every drawn row.

Why it is wrong: the module's own contract says the opposite. `HeatmapEngine.ts:511-514`
("The level under the pointer, as the pixel there drew it"), `engineBins.test.ts:9-17`
("a bin that disagreed with the uniform would put a readout on a row it did not colour")
and D500's justification for the MAX aggregate ("`sampleAt` reports the same max tick, so
the hover reads what the pixel shows") all claim parity that the arithmetic does not have.

Measured (node, arithmetic taken from the two lines above; the runtime consequence is
analytic, traced against `useChartHeatmap.ts:377` for the pointer's price):

```
binTicks=1  rows sampled: 400   tick mismatches: 200  = 50.0%
price 3400.75 -> shader tick 34007   sampleAt tick 34008
binTicks=10, sub-pixel sweep: 19900 of 400000 = 4.97% of pane reports the neighbouring bin
```

User-visible shape at binTicks 1 (any zoom at or past 4 px per tick, i.e. every zoomed-in
case, which is where hover is usable at all): hovering the upper half of a hot row names
the level ONE TICK ABOVE it. If that neighbour is empty, `sampleAt` returns null
(`:552-554`) and the readout disappears entirely while the pointer is over a coloured row.
So the readout flickers off as the pointer sweeps up a wall.

Note the plan prescribes `Math.round` at 3.3, so this is plan-faithful. It is still a
defect, because the same plan paragraph claims the parity it breaks.

APPLIED evidence for the test gap: mutant **M8b**, `Math.floor(price / tickSize + 1e-9)`,
SURVIVES the package's six test files AND the whole 193-file suite. No arm can tell shader
parity from the shipped behaviour, because every `sampleAt` arm hovers exactly on a tick
centre (`3400.7`, `3400.2`, `3502.0`).

Suggested fix, and the epsilon is NOT optional: `Math.floor(price / prices.tickSize + 1e-9)`.
A bare `Math.floor` is killed by the existing arms and rightly so, because
`3400.7 / 0.1` is `34006.999999999996`, so a price sitting exactly ON a tick floors one
row low. This is the same float trap WP-B found on the resting side and closed with
`Math.round` (its mutant 1). Add an arm that hovers strictly between two ticks, e.g.
`3400.75` with a level on tick 34007 and nothing on 34008, asserting the level under the
pixel comes back.

### 2. [minor] `frontend/src/features/heatmap/engine/HeatmapEngine.ts:520-522` - the hover names levels the volume filter has painted out

The docstring promises `null` "wherever nothing was drawn from a book". With the volume
filter on, a bin below the threshold is painted `uGround` (`HeatmapEngine.ts:145-147`) -
nothing from a book is drawn there - and `sampleAt` still returns a full sample for it,
because it never sees `this.style`. So with, say, a 50 per cent threshold, the map shows
only the walls and hovering the apparently empty space between them still pops a readout
naming a level that is not on screen. Same class as finding 1 and the same D500 sentence
is what it contradicts.

The plan does not mention the interaction either way, so this is a gap rather than drift.

Fix, whichever the operator prefers as product: either apply the same filter test in
`sampleAt` before returning (needs `scale_ref` for the percent unit, which the slot's
metadata already carries), or delete the "as the pixel there drew it" clause from the
docstring and from D500 and say the hover reads through the filter deliberately. What is
not tenable is the current pair, where the comment and the code disagree.

### 3. [minor] `frontend/src/features/chart/engine/restingBand.ts:185,196-198` - a merged resting bar is culled on one price and drawn at another

The visibility cull is `if (l.px < lo || l.px > hi) continue;` on the size-weighted mean,
while the bar is drawn at `px2y(rowPx)` with `rowPx` the BIN CENTRE. The two differ by up
to half a bin, in both directions. So a merged bin whose weighted mean is just inside the
fitted range but whose centre is outside it is drawn up to half a bin beyond the plot, and
`ChartEngine` sets no clip anywhere (`grep '\.clip('` over `ChartEngine.ts` returns
nothing), so the bar and its printed size paint over the axis strip. The other direction
loses a row: a bin whose centre is inside but whose weighted mean is outside is culled and
never drawn.

Magnitude, analytic: the bin is chosen so its height is at least `REST_MIN_ROW_PX` = 10 px
and less than `10 + pxPerTick`, so the escape is about 5 px plus `BAR_H/2`. It only
happens when binned, i.e. only zoomed out past 10 px per tick.

This is a regression introduced by the merge: before it, `rowPx` WAS `l.px`, so a level
that passed the cull was drawn exactly where the cull measured it and no escape was
possible. `visibleMax` has the same split but is harmless, since it only sets a scale.

Fix: cull on the value that is drawn. `const rowPx = ...` moved above the cull and the
test changed to `if (rowPx < lo || rowPx > hi) continue;`.

### 4. [minor] `frontend/src/features/chart/engine/restingBand.ts:179,204` - a merged bin straddling the last trade takes one tone for both sides

`tone: l.px > lastPx ? 'bear' : 'bull'` is decided on the merged bin's weighted mean, and
the bar is drawn at the bin centre. `CobLevel` carries only `px` and `size`, no side, so a
bin that spans the last trade sums resting bid and resting offer into one bar and then
colours it by whichever side happened to carry more size. The bar can therefore be drawn
BELOW the last-trade line and coloured `bear`, which the module's own docstring
(`restingBand.ts:158-159`, "red above the last trade and green below") reads as an offer
sitting under the market.

Reachable whenever `binTicks > 1`, i.e. any zoom past 10 px per tick, and exactly once per
frame (the one bin containing `lastPx`). Not addressed by the plan.

Fix, cheapest that keeps the invariant: give the straddling bin the tone of the bin CENTRE
rather than of the weighted mean (`rowPx > lastPx`), so the colour always agrees with
where the bar is drawn. Splitting the straddling bin at `lastPx` would be more correct and
more code; that is an operator call, not mine.

### 5. [minor] `frontend/src/features/chart/engine/profileBand.ts:209` - the float guard WP-B found on the resting side is unpinned on the profile side

`rebinVp` groups with `Math.floor(Math.round((b.price - off) / binSize) / factor)`. The
inner `Math.round` is the same guard `mergeRestingLevels` uses at `restingBand.ts:123`,
and WP-B's own mutation table calls dropping it "the finding" there (its mutant 1: 9,475
gold prices flip a bin without it). On the profile side nothing pins it: mutant **M15**,
`Math.floor((b.price - off) / binSize / factor)`, SURVIVES the package's six test files
AND the whole 193-file suite (APPLIED). Its sibling **M12**, dropping the `+ 1e-9` from
the `off` computation on the line above, also survives both, and that one shifts the whole
band by a full house bin whenever `bins[0].price / binSize` lands an ulp below an integer,
because `off` then comes back as `binSize` instead of 0 and every group index shifts by
one.

Neither is a code defect - the code is right. Both are guards with no test, in a module
whose companion module documents the identical guard as load-bearing. `rebinVp`'s twelve
declared mutants (P1 to P12) include neither.

Fix: two arms, mirroring the resting band's new one. A `bins[0].price` whose quotient
lands below the integer (`2651.2 / 0.1` is `26511.999999999996`) pins the epsilon; a bin
list at a tick where `(price - off) / binSize` is short pins the round.

### 6. [minor] `frontend/src/features/chart/ChartPage.tsx` + `useChartHeatmap` - "hide candles" hides them even when the heatmap cannot paint

`setPriceHidden(chart.heatmap && heat.hideCandles)` gates on the heatmap being ON, which
is the case the plan named. It does not gate on the heatmap being ABLE to draw.
`HeatmapEngine` deliberately survives a null context (`:310-315`: no `webgl2`, or a
`MAX_TEXTURE_SIZE` under `textureLimitOk`, leaves `this.gl === null` and every draw path
returns early at `:636`, `:720`, `:740`, `:817`). On such a machine, turning the heatmap
on paints nothing, and then ticking "Hide candles" leaves an entirely empty price plot
with no indication why.

Recoverable by unticking, so it is minor rather than major, and it is one condition away:
expose whether the engine has a context and require it in the effect, or fall back to
showing the candles whenever the engine reports no context.

### 7. [minor] `frontend/src/features/chart/engine/types.ts:102-104` - `LevelLine.w` is an orphan the same package created, and its docstring documents deleted behaviour

`f0c02e11` deleted the only writer of `LevelLine.w` (the liquidity branch of
`composeKeyLevels`) and the only reader (`const lw = l.w ?? 1` in `levelsOverlay.ts`,
plus the `w` parameter of `hline`). The field itself stayed. Measured over `frontend/src`:
no producer sets `w:` on a level and nothing reads `l.w` outside `profileBand`'s unrelated
rect width.

Its docstring is now false rather than merely unused: "Stroke width (px) - high-liquidity
zones draw thicker (>= half the max resting size -> 2)" describes the exact mechanism the
commit removed, so the next reader will look for a producer that cannot exist.

The cleanup wave caught the other two orphans of the same commit - `LevelLine.heat` in
`1b1d204a` and `KeyLevelsInput.firstSeen`/`samples` in `a3fea5bb`, and I confirmed the
latter two are genuinely gone and that `historyLevels.ts` still legitimately consumes its
own `firstSeen`/`samples` - so this is one miss in a wave that was otherwise complete, not
a missing wave. AGENTS.md "replace, do not accumulate" and global 3 both make an orphan
your own change created yours to remove.

Fix: delete `LevelLine.w` (4 lines) with `LevelLine.heat`'s sibling commit. While there,
`LevelLine.alpha`'s parenthetical at `:96-98` ("liquidity brightness proportional to
resting size") names the same deleted producer; the field itself is still live, written by
`historyLevels.ts:64` and `:102` and `gex.ts:91`, so only the parenthetical is stale.

### 8. [major] `frontend/src/features/chart/OverlayPopover.tsx:154-160` - the same commit left a LIVE user control that now does nothing

This is the sibling of finding 7 and it is much worse, because it is not a type field: it
is the FIRST control the user sees in the Key Levels gear panel.

`LABEL DENSITY` (all / clustered / minimal) is rendered unconditionally, wired to
`s.keyLevelsGear.density`, and writes through `setGear`. Its only behavioural consumer was
`liqGap(gear.density, ...)` inside the `if (gear.showLiquidity)` block that `f0c02e11`
deleted. Measured on the two revisions:

```
$ git grep -n "\.density\b" 71038e80 -- frontend/src   (before, non-test)
  OverlayPopover.tsx:157       value={s.keyLevelsGear.density}
  overlays/keyLevels.ts:161    const gap = liqGap(gear.density, anchorPrice, tickSize, zones);
  store/overlaySettings.ts:231 density: enumOf(...)

$ grep -rn "\.density\b" frontend/src   (after, non-test)
  OverlayPopover.tsx:158       value={s.keyLevelsGear.density}
  store/overlaySettings.ts:228 density: enumOf(...)
```

So after the removal the control persists a value, coerces it, re-reads it on the next
session, and changes nothing that is drawn. `keyLevels.ts:39` still carries the docstring
"anchor for the sup/res class + the density cap", naming a cap that no longer exists.

Why it is a defect rather than tidiness: the operator's sentence that AUTHORISED this
whole removal was "show liquidity zones is still in key levels and it shows them when
selected", i.e. a complaint about a stale control in this exact panel. The package removed
the two checkboxes named and left a third control of the same kind, in the same panel,
four lines above them. No test can catch it, because a control that does nothing produces
no assertion; `OverlayPopover.test.tsx:50` still describes the panel as "label-density
controls", which now names the inert half.

Plan drift, and undeclared: plan:498-506 lists exactly what comes out and does not mention
`density`, so leaving it is plan-faithful in the letter. WP-C's report declares no
deviation here and does not mention `density` at all. An implementer who deletes the sole
consumer of a persisted, user-facing setting owns the setting.

Fix, and it is the operator's call which: delete `density`, `LabelDensity`, `DENSITIES`,
`DENSITY_OPTIONS`, the `Seg` and the coercion arm (about 20 lines, symmetric with the two
checkboxes already removed), or give it back a consumer. Deleting is what "replace, do not
accumulate" asks for and what the removal of the two checkboxes already established as the
pattern for this commit.

### 9. [minor] `frontend/src/features/chart/engine/profileBand.test.ts:473-475` - the comment naming the mutant this arm kills states the wrong output

The grid-offset arm's comment says dropping the offset "gives 2648.25 and 2649.25, a
quarter of a bin low on every row". I ran that mutant's arithmetic:

```
without off:  2648.25 -> g 2648 -> 2648.25
              2648.75 -> g 2649 -> 2649.25
              2649.25 -> g 2649 -> 2649.25
              2649.75 -> g 2650 -> 2650.25
  => THREE rows: 2648.25 (vol 4), 2649.25 (vol 14), 2650.25 (vol 2)
```

Three rows, not two, and the third is a quarter of a bin HIGH of the correct 2649.5, not
low. The assertion itself is correct and does kill the mutant (WP-B's P1); only its
explanation is wrong. "The failure message is part of the test" applies to the comment a
reader hits when the arm goes red: this one sends them looking for a two-row output that
the mutant does not produce, and it hides that the mutant also changes the row COUNT and
the volume split, which is the louder half of the symptom.

Fix: one line. `=> 2648.25/4, 2649.25/14, 2650.25/2 - three rows instead of two, and the
volumes split across the wrong boundary.`

### 10. [major] `frontend/src/features/heatmap/engine/HeatmapEngine.ts:129-138` - the shader's binning loop is executed by the GPU gate and asserted by nothing

The whole package turns on a new loop in the fragment shader: an absolute-anchored
`binStart`, a uniform-bounded `for` over `uBinTicks`, a row-range `continue`, and a MAX
over the bin. `vitest` runs in jsdom with no WebGL2, so **no unit test compiles or
executes one line of it**; `engineBins.test.ts` asserts the CPU-side uniform VALUES
(`binTicks`, `binPhase`) and stops at the uniform. The headless playwright gate is the
only instrument that runs the GLSL.

APPLIED, and this is the decisive result of the review. In the scratch worktree I forced
`gl.uniform1i(this.uniforms.binTicks, 1)` at `:668`, which switches the binning off on the
GPU while leaving every CPU getter and therefore every unit test untouched, then ran the
headless gate and an unmutated control through the identical harness:

```
control (worktree, unmutated):  48 ok
mutant  (binning off on GPU):   48 ok

Compare-Object over the 48 assertion lines, the ONLY difference:
  control  ok  a distrusted column draws a dimmed book, not a full one (0.439)
  mutant   ok  a distrusted column draws a dimmed book, not a full one (0.435)
```

Both runs exit 1 in the worktree on five `403 Forbidden` console errors, identical in both
and caused by the junctioned `node_modules` tripping vite's `fs.allow`; that is harness
noise and it is the same on both sides, so the comparison holds. The review tree's own
clean run of the same gate is 48 ok and exit 0.

The mutant is NOT equivalent, and the gate's own numbers prove it took effect. WP-A's
report records the dim ratio moving to "0.439 where it was 0.435" when binning landed, and
switching binning off restores 0.435 exactly. So the shader binning is live in the gate
(`engineBins.test.ts:100-108` says the same: the whole-texture default the dev page drives
bins, "the plan's premise that the gate always sees a bin of 1 does not hold"), the gate
observes its effect, and the observation sits inside a THRESHOLD assertion that both
values satisfy. Nothing fails.

What that means concretely: a wrong `binStart`, an off-by-one on `i < uBinTicks`, a
`continue` skipping the wrong rows, or first-wins instead of MAX would all ship green
through `tsc`, 2,575 unit tests and a 48-assertion GPU gate.

Fix, and it is one assertion in `scripts/headless-heatmap.mjs` using the probe API that is
already there. Ingest a book with a single hot tick, set a price window where `binTicks` is
2 (the gate is already in that regime), and assert that the bin PARTNER row - which holds
nothing - draws the book too, because MAX spreads it across the bin. That single assertion
fails under the mutant above and under every one of the four defects listed. A second arm
asserting the partner row does NOT draw at `binTicks` 1 pins the other side.

### 11. [minor] `frontend/src/store/heatmapSettings.ts:110-114` - the coercion that the code says protects a shader uniform runs only on a version change

`int()`'s own docstring is explicit: "Both thresholds reach a shader uniform, so a
non-number has to stop here." It does not stop there on the ordinary path. Read from the
installed library rather than from documentation, `node_modules/zustand/middleware.js:394`:

```js
if (typeof deserializedStorageValue.version === "number" &&
    deserializedStorageValue.version !== options.version) {
  ... options.migrate(...)
} else {
  return [false, deserializedStorageValue.state];   // :409, raw, then a shallow merge at :419
}
```

`migrate` is the ONLY caller of `withHeatmapDefaults`, and it runs only on a version
mismatch (and not at all when the blob's `version` is absent or non-numeric). So a
`bs.heatmapSettings.v1` blob at version 1 reaches the store uncoerced, and the store's
tests exercise `withHeatmapDefaults` and `migrateHeatmapSettings` as pure functions only,
never the hydrate.

This is the house pattern, shared verbatim by `chartSettings.ts:122-124` and
`overlaySettings.ts:355-357`, so it is not drift and I am not asking for the pattern to
change. What is new is the CONSEQUENCE class: this is the first of the three stores whose
values reach a GPU uniform, and `palettes.ts:117` is `HEAT_RAMPS[style.palette].flat()`,
which THROWS on an unknown palette. `styleOf` is called from `tick()` inside a
`try { } finally { requestAnimationFrame(tick) }` (`useChartHeatmap.ts:348-354`), so the
throw repeats every frame and the heatmap never draws.

The concrete vector is a rollback, which this deploy model makes routine: a build that adds
a fifth palette does not bump the version (`:82-84` says to bump "whenever a FIELD is
added", and a new enum VALUE is not a field), the user selects it, `deploy.ps1` rolls back
to `dist.rollback`, caddy serves the older bundle on the next request, and the stored
palette is now a name that build has never heard of.

Fix, one line and no pattern change: default the lookup, `HEAT_RAMPS[style.palette] ??
HEAT_RAMPS.thermal`. If the operator prefers the guarantee the docstring claims, the wider
fix is a `merge:` option on the three stores that runs the coercion on every hydrate, but
that is a house decision rather than this package's.

---

## Refuted, withdrawn, or judged acceptable (15)

Kept here rather than deleted, because a dropped hypothesis reads as one never
investigated.

| # | Hypothesis | Why it does not stand |
|---|---|---|
| R1 | GLSL `%` is undefined on negative operands and the bin start can go negative | Both operands provably non-negative: `row` guarded at `:107`, `binPhase` is the non-negative modulo at `:503`. |
| R2 | A re-bin puts the POC marker on two rows, or on none | Derived: integer `r` against half-integer bounds, so exactly one group, never a tie. |
| R3 | `NumberField` lets a fractional contract threshold reach the uniform | It can, and it is harmless: the level is a float uniform compared against a float size. |
| R4 | `HistoryMode.structural_liq` is dead after the zone removal | Still consumed at `historyLevels.ts:90`. |
| R5 | `KeyLevelsInput.firstSeen`/`samples` were orphaned | Removed in `a3fea5bb`; `historyLevels` legitimately keeps its own. |
| R6 | WP-A's "headless 48/48" is unsupported; I counted 38 | MY capture was truncated by `Select-Object -Last 40`. Full run is 48. WP-A is right. |
| R7 | `DrawContext.tickSize` is REQUIRED while `ChartEngine` holds 0 until HELLO, so the bands divide by zero | `pxPerTickOf` returns 0, `binTicksFor` guards `<= 0` and returns 1: unbinned, not broken. |
| R8 | M6, `binPhase` drops the non-negative modulo | Equivalent: needs a negative price. |
| R9 | M10, `binned` drops the `tickSize > 0` guard | Equivalent through the production caller; derivation above. |
| R10 | M13, POC containment `<=` to `<` | Equivalent by construction; derivation above. |
| R11 | WP-B corrected a red assertion in its green commit, so the red state proves nothing | Declared as deviation 4, the correction is independently right (I re-derived it), and mutant P1 covers the arm. Acceptable. |
| R12 | WP-C's 19 deleted tests took non-liquidity behaviour with them | Read all 19; every one is zone/thinning/heat/stroke. Two were rewritten and still kill. |
| R13 | The VA `strong` band shifts after a re-bin | Plan-sanctioned at plan:481. |
| R14 | `MAX_BIN_TICKS = 64` saturates and silently defeats the binning | Not reachable: max real GC zoom-out gives 13. |
| R15 | The package is overcomplicated | It is not. The arithmetic is factored into one 37-line module with three consumers; per-frame allocation and `getBoundingClientRect` per pointermove are bounded and accepted. |

## Open questions

- The 64-iteration `texelFetch` loop is a real per-fragment cost at large panes and I have
  no measurement for it. Not reachable at GC scales (R14), so it is a question rather than
  a finding, but a 4K pane on a lower-tier GPU has never been measured.
- Whether the hover should read THROUGH the volume filter or stop at it (finding 2) is a
  product call, not mine. The code and the docstring must agree either way.

## Cull

26 raw hypotheses -> **11 verified** -> 15 refuted, withdrawn or judged acceptable. One of
the refutations (R6) was of my own near-finding.

## Verdict

**fix-first.**

Three majors. Finding 10 is the one that changes how the rest should be read: the feature's
core shader logic is executed by the GPU gate and asserted by nothing, proved by an applied
mutant with a matching control, so the package's green gates are weaker evidence than they
look for exactly the part of it that is hardest to reason about. Finding 1 is a user-facing
contract the module, the test file and D500 all state and the arithmetic does not keep.
Finding 8 is a live control in the shipped UI that does nothing, created by the same commit
that was authorised to remove a stale control from that same panel.

The eight minors are all small and local. None of them blocks.

Escalation note, since the rule says to raise it rather than absorb it: this range spans
WP-A through WP-D, i.e. the whole of `tasks/heatmap-zoom-bins-2026-09-04.md`, which is the
"whole-plan close" shape that routes to `opus-reviewer` at max. It is frontend-only, fully
reversible, touches no trading or emission path, and I was able to run every gate the
package has including the GPU one, so I am giving the verdict rather than deferring it. If
the operator wants the plan CLOSED rather than the phase reviewed, send it to
`opus-reviewer` at max **after** the three majors are fixed; a final gate over a package
with a known inert control spends the expensive tier on something already known.
