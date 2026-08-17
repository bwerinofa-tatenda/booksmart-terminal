# Chart gutter redesign, G1 to G4: adversarial phase review

```
STATUS: in progress
LAST UPDATED: findings F1 to F8 written up with their verification. F1's two halves
confirmed by a recording-canvas probe against the engine at 1bb670a. Refuted list and
clean list written. Full mutation table still running (background job), and the
verdict/cull header is not yet final.
CHECKED: docs/chart-gutter-redesign-plan.md (sections 0-10 and the reconciliation),
tasks/chart-gutter-redesign.md (whole file), bands.ts, bands.test.ts, axes.ts,
axes.test.ts, ChartEngine.ts (every gut/chrome/plotW/clientWidth site), the reviewed
regions of ChartEngine.test.ts, profileBand.ts, chart.css, chartLayout.contract.test.ts,
gen-golden-fixture.mjs, overlays/compose.ts, store/overlaySettings.ts, and the full
diffs of b63ec5c e83286b ae986a3 a2f998b c074bc5 8c4797e 31e2924 4a1f9b4.
CONFIRMED: F1 (blocker), F2 F3 F4 (major), F5 F6 F7 F8 (minor). Eight findings, all
verified by a run rather than by reading alone. Six candidates refuted, listed below.
OUTSTANDING: the remaining mutants (M2, M3, M8-M11, M13-M16, M18, M19) are running;
the table below is filled for the ones already measured. Also outstanding: eslint on
the touched files, and the final verdict line.
```

## Shape of this report

- Single reviewer, no council. Model: Opus 5 (`claude-opus-5[1m]`), effort xhigh.
- Read-only against the repo. Code read with `git show 1bb670a:<path>`; every
  `path:line` citation resolves against `1bb670a`, not against the working tree,
  which a second session is editing (`ChartEngine.test.ts` and `axes.test.ts`
  already differ from `1bb670a` in the tree as I write).
- Tests were run in a detached `git worktree` pinned to `1bb670a`
  (`scratchpad/rev1bb`), with `node_modules` junctioned from the main checkout, so
  the numbers below are the numbers at the reviewed commit and not at HEAD-of-tree.
- Scope: G1 to G4 (`b63ec5c`, `e83286b`, `ae986a3`, `a2f998b`, `c074bc5`,
  `8c4797e`, `31e2924`, `4a1f9b4`) plus the G11 and G10-generator work folded into
  G4. G5 and later not reviewed. The four pre-existing `no-non-null-assertion`
  eslint errors and the `PROFILE_W`/`BAND_W` duplication are out of scope by the
  caller's instruction.
- What I did **not** do: no browser check, so every claim about what the user sees is
  derived from a recording canvas in jsdom rather than from pixels. No review of the
  Python side, of `ChartController`'s callers beyond the tick-size path, or of G5+.

## Mechanical gates run at 1bb670a

| Gate | Result |
|---|---|
| `npm run test -- --run` (whole frontend suite) | **1440 passed / 1440, 133 files.** Matches the progress log's claim exactly. |
| `npm run typecheck` (`tsc -b --noEmit`) | **exit 0, no output.** |
| `npm run golden:gen`, then `git diff` on the fixture | **No content diff.** The committed `mockup-golden.json` is exactly what the generator produces at `1bb670a` (37 yLabels 4160.0 to 4196.0, tickSize 0.1, decimals 1, 1384x820). The `M` that `git status` shows is CRLF stat-cache noise; `git diff --stat` is empty. |

---

## Findings

### F1 [blocker] The wide arm reserves 105 px that nothing draws into, and it opens on a different condition than the profile draws on

`frontend/src/features/chart/engine/ChartEngine.ts:369-371` against
`frontend/src/features/chart/engine/profileBand.ts:203` and `:209`.

```ts
// ChartEngine.ts:369-371
private layout(W = this.wrap.clientWidth): Bands {
  return layoutBands(W, (this.levels?.vpBand ?? null) !== null);
}
```

```ts
// profileBand.ts:203, :209
if (!ov.kl) return;
...
const band = { x: W - gut - BAND_W, y: padT, w: BAND_W, h: H - padB - padT };
```

**Two defects, one root.** `layout()` opens the 379 px arm on `vpBand !== null` alone.
`drawProfileBand` needs `ov.kl` as well, and computes its rect from `gut` rather than
from the reserved band, so it paints in the plot's last 105 px on **both** arms.

**Measured, not reasoned.** I built the engine at `1bb670a` with a recording 2D context,
a 20-bin `vpBand`, `ov.kl = true`, at 1384x820:

```
bands: chrome=379 plotW=1005 profileX0=1005 profileX1=1110
       axisX0=1110 axisX1=1184 restX0=1184 restX1=1274 labelX0=1274
drawn fills right of plotW-200: n=44, x in [826.6, 1005]
any fill inside the reserved profile column [1005, 1110]?  false
any fill right of profileX1 (1110)?                        false
axis label x's: 1013
rightmost drawn anything: 1013
```

So on the default desktop width the profile paints at **900..1005, inside the plot**,
the reserved **1005..1110 column is empty**, and nothing at all is drawn right of 1110
except the price labels, which land at **1013, inside the profile column** rather than in
the axis band at 1110..1184. Net against pre-G4: the plot is 243 px narrower, 105 px of
that is a column no code can fill, and the profile still overlaps the candles exactly as
it did before.

**Second half, `ov.kl`.** `kl` (`store/overlaySettings.ts:91`, default `true` at `:125`)
and `keyLevelsGear.vpProfileBand` (`:44`, default `true` at `:133`) are independent
booleans. Turning the KEY LEVELS master off leaves `vpProfileBand` true, so
`compose.ts:111` still returns a non-null `vpBand`, so the 379 arm still opens, and
`profileBand.ts:203` returns before drawing anything. Measured:

```
ov.kl=false -> chrome=379 plotW=1005; fills in the plot's last 120 px: 1
```

A user who hides key levels silently loses 105 px of chart to nothing.

**Why this is a blocker and not a mid-sprint intermediate.** The 138 px of blank chrome
on the narrow arm *is* an accepted intermediate: the plan's G5 to G9 fill the axis,
resting and label bands and the risk section explicitly accepts a red golden gate across
them. The profile column is different, because **nothing in this plan fills it**. The
plan deletes G12 (`plan:769-789`) and hands `profileBand.ts` entirely to VP/DP V5, V6 and
V9, with the band rect becoming a layout parameter at **V7, which is Phase B**, and the
ruled order is "VP/DP Phase A, then this whole plan, then VP/DP Phase B"
(`plan:963`, `:973`). So the blank column and the overlapping profile survive G14, this
plan's own full-gate close with browser checks.

The plan's GD2 rationale states the invariant this breaks, in as many words
(`plan:273`): *"That is the 'grow in layers' rule in `AGENTS.md` holding in both
directions: no half-migrated state, and nothing worse than today ever ships."* The
rationale assumed a non-null `vpBand` implies a profile drawn in the band. It does not,
and the gap is a whole plan wide.

**What I would change.** One of two, and both are one line:

1. Make `hasProfile` require what the drawing requires:
   `layoutBands(W, this.ov.kl && (this.levels?.vpBand ?? null) !== null)` fixes the
   `ov.kl` half but leaves the empty column, so it is not sufficient alone.
2. Better, and it is what GD2's own fallback paragraph describes: keep the wide arm
   closed until the code that fills it lands. Gate `hasProfile` to `false` with a
   one-line note naming VP/DP V7 as the removal trigger, so this plan ships the "complete
   correct 274 px layout" the rationale says it should, and the 379 arm appears when V7
   makes `drawProfileBand` read `dc.bands.profileX0`.

The alternative, moving the rect handover into this plan, is a scope change into another
plan's item and is the operator's call, not the reviewer's.

**Test that would have caught it.** None exists: no test asserts anything is drawn inside
`[profileX0, profileX1)`, and no test runs `drawProfileBand` and `bands()` together. A
draw-level assertion that the profile's fills lie inside the reserved column on the wide
arm, and inside the plot on the narrow arm, is the guard. `bands.test.ts` asserting
274/379 cannot catch this, because both numbers are right; it is the drawing that is in
the wrong place.

---

### F2 [major] `rowStep`'s degenerate-height guard catches only `plotH === 0`, and is entirely unpinned

`frontend/src/features/chart/engine/axes.ts:116-129`, guard at `:124`.

```ts
const threshold = (rowMinPx * range) / plotH;
// A pane with no height at all: return the coarsest step rather than the finest, so a
// degenerate frame asks for a handful of rows instead of hundreds of thousands.
if (!Number.isFinite(threshold)) return candidates[candidates.length - 1];
for (const v of candidates) if (v >= threshold) return v;
```

`!Number.isFinite` is true for `plotH === 0` (division gives Infinity) and false for every
negative `plotH`, where `threshold` is a finite negative number, so the first candidate
already satisfies `v >= threshold` and the **finest** step is returned. That is the exact
outcome the comment above the guard says it exists to prevent.

`plotH = H - padT - padB`, so any wrap height in `[0, 43]` gives a negative `plotH`,
including the `clientHeight === 0` case a hidden or freshly mounted pane produces.
Measured at `1bb670a`:

| `plotH` | `rowStep(400, plotH, 0.25, 16)` | rows from `priceRows(29700, 30100, step)` |
|---|---|---|
| 776 | 10 | 41 |
| 0 | 25 | 17 |
| -44 | **0.25** | **1601** |

**Why it matters now and more later.** Today `priceRows` is only reached through
`debugState()`, so the blast radius is a slow debug call. G5 puts `priceRows` in the draw
loop, and `draw()` bails on `!H` only, not on `H < 44`, so a 20 px pane would iterate
about 1,600 rows per frame with text measurement on each.

**Unpinned.** Mutant M1, deleting the guard line outright, **SURVIVED** the whole
`src/features/chart` suite. So the guard has no test at all, and the one behaviour it
encodes is also wrong on half its domain.

**What I would change.** `if (!(threshold > 0)) return candidates[candidates.length - 1];`
which catches `Infinity`, `NaN`, `0` and every negative in one predicate. Pin it with a
test at `plotH = -44` and at `plotH = 0`, asserting the coarsest step, and mutate the
guard away to confirm the test dies with it.

---

### F3 [major] `publishChrome` has no behavioural test; three separate mutants survive, one of them the live G11 bug

`frontend/src/features/chart/engine/ChartEngine.ts:380-384`, with `publishedChrome = -1`
at `:128`.

```ts
private publishChrome(chrome: number): void {
  if (chrome === this.publishedChrome) return;
  this.publishedChrome = chrome;
  this.wrap.style.setProperty('--chart-chrome', `${chrome}px`);
}
```

Mutation results against the whole `src/features/chart` suite:

| Mutant | Result |
|---|---|
| M4: publish `${chrome * 2}px` | **SURVIVED** |
| M5: `if (this.publishedChrome !== -1) return;` (publish once, never update) | **SURVIVED** |
| M6: write to `document.documentElement` instead of `this.wrap` | **SURVIVED** |
| M12: remove the `setProperty` call entirely | KILLED, and **only** by `chartLayout.contract.test.ts:88`, which greps the engine's *source text* for `setProperty('--chart-chrome'`, never runs the engine and never reads the published value |

So the only assertion standing behind G11 is a regex over source code. The value can be
wrong, stale, or written to the wrong element and the suite stays green. M5 is not a
hypothetical: it is the shape of a real bug, since crossing `PROFILE_MIN_W` on a resize,
or the profile arriving on a live `setLevels`, changes the chrome and must republish.
Under M5 `#chartctl` stays centred on the first chrome the engine ever saw, forever.

**What I would change.** One jsdom test that constructs the engine, draws at 800 wide,
reads `wrap.style.getPropertyValue('--chart-chrome')` and asserts `274px`; then widens to
1384 with a `vpBand` present, draws, and asserts `379px`. That single test kills M4, M5
and M6 at once. The source-text assertion in `chartLayout.contract.test.ts` can stay as
the name-agreement check it is, but it should stop being the only guard.

---

### F4 [major] The wheel-zoom anchor is unpinned, and the commit message claims otherwise

`frontend/src/features/chart/engine/ChartEngine.ts:720`.

```ts
const fx = Math.min(1, Math.max(0, (e.clientX - r.left) / (r.width - this.layout().chrome)));
```

Mutant M17, replacing the divisor with the whole pane `r.width`, **SURVIVED** the whole
chart suite. The existing wheel tests assert only the direction and the older-history
intent of a zoom, never the anchor point, so the cursor-anchored zoom is free to drift by
274 or 379 px worth of fraction with nothing failing.

This one is a finding about the *claim* as much as the code: `4a1f9b4`'s message names the
wheel zoom among the paths now reading from `bands()` and says the whole-pane mutants were
killed. For the crosshair, the drag anchor and `paneMaps` that is true; for the wheel it is
not, and no test distinguishes the two. `pin-the-defect` is explicit that a green suite is
only evidence that the test and the code agree.

**What I would change.** A wheel test that fixes the cursor at a known client x, zooms, and
asserts the price under the cursor is unchanged to within a tick. That is the invariant the
divisor exists to hold, and it fails under M17 by construction.

---

### F5 [minor] The golden generator's ladder is a verbatim re-typing, not a second implementation

`frontend/scripts/gen-golden-fixture.mjs:156-171`, whose own comment at `:156-159` says the
ladder is *"written out here rather than imported from `engine/axes.ts` ON PURPOSE. The
gate's whole value is that two independent implementations of the same rule agree."*

They are not independent. The generator carries the same `LADDER` array, the same `1e-6`
quotient epsilon, the same `[...new Set([tick, ...legal])].sort()` construction, the same
`find(v => v >= need)`, the same `while (step < need) step *= 2` fallback, and the same
`1e-9` on both edges of `for (let k = Math.ceil(lo / step - 1e-9); k <= Math.floor(hi / step + 1e-9); k++)`.

`1e-9` is the tell. It appears nowhere in the plan; it is `axes.ts`'s `ROW_EPS`. A value
that exists only in the implementation cannot have come from the specification, so this is a
transcription of the code the gate is meant to check. Plan §2.11 warned about exactly this
outcome, that the gate must not become one formula agreeing with itself.

The gate still has real value for the *engine wiring* (that `debugState` reports what the
generator computed at one width), and the fixture does reproduce byte-identically. What it
does not do is what its comment claims.

**What I would change.** Either import `priceRows`/`rowStep` from `axes.ts` and rewrite the
comment to say the gate covers wiring rather than the formula, or write the generator's
ladder from the plan's ruled table (`[0.25, 0.5, 1, 2, 5, 10, 25]`, tick-legal filter, first
step at or above `rowMinPx`) without reading `axes.ts`, and accept that the two may disagree
at edges, which is the entire point. The first is honest and cheap; the second is the stated
intent.

---

### F6 [minor] The degenerate-width window widened from 136 to 274, and neither bail is pinned

`frontend/src/features/chart/engine/ChartEngine.ts:397-400`.

```ts
const b = this.layout(W);
if (!W || !H || b.plotW <= 0) return null;
```

Correct in `hitContext`, and mutant M7 (dropping `b.plotW <= 0`) **SURVIVED**, so it has no
test. More to the point, `draw()` has no matching bail: it guards `!W || !H` only, so the
window in which `plotW` is zero or negative grew from `W <= 136` to `W <= 274` (and `<= 379`
on the wide arm) with no new guard anywhere. `#chartwrap` carries `flex: 1; min-height: 0`
and no `min-width`, so a narrow viewport or a collapsed split reaches it.

`bands.ts:27-29` deliberately declines to clamp a negative `plotW`, on the stated grounds
that "the engine's own guard bails rather than drawing". That is true of `hitContext` and
not of `draw()`.

**What I would change.** Add `|| b.plotW <= 0` to `draw()`'s existing early return, and one
test per site at `W = 200` asserting no draw calls and a null hit context. Then mutate both
guards away and confirm both tests die.

---

### F7 [minor] The `p += step` equivalence claim in `axes.ts` is understated, and its conclusion does not hold for the mutant a maintainer would write

`frontend/src/features/chart/engine/axes.ts:148-152` claims the accumulating form and the
`k * step` form "differ by at most 8.7e-11 over 60 rows" and that "the accumulating form is
an equivalent mutant and no test can honestly kill it".

Measured over a sweep of bases, steps and ranges at `1bb670a`: the largest divergence is
**1.135e-9** (base 100000, step 0.1, 197 rows), an order of magnitude above the quoted
figure, though still far below any `toFixed` boundary; there were **0** label mismatches at
1 and 2 decimals. So the conclusion survives for the mutant as the docstring defines it.

It does not survive for the *natural* accumulating form, which is what a maintainer would
actually write:

```ts
for (let p = Math.ceil(lo / step) * step; p <= hi; p += step) out.push(p);
```

That form produced **56 row-count mismatches** across the same sweep, because it loses the
`ROW_EPS` slack on both edges and drops or adds a boundary row. It is killable, and it is
the mutation the docstring's sentence discourages anyone from trying.

**What I would change.** Narrow the sentence to the exact form it is true of, and add the
boundary-row test the natural form fails, so `ROW_EPS`'s two uses are pinned by behaviour
rather than by a claim in a comment. (M18, dropping `ROW_EPS` from the top edge only, is in
the running mutation set; its result is in the table below.)

---

### F8 [minor] The `--chart-chrome` fallback is a value the engine can no longer produce

`frontend/src/features/chart/chart.css:193`:

```css
left: calc(50% - var(--chart-chrome, 136px) / 2);
```

with the comment at `:179-192` saying the fallback "is the pre-redesign 136 and applies only
before the first draw". The first half is accurate and the second is the problem: after this
change no code path ever computes 136, so the fallback is not a safe default but a
guaranteed-wrong one, and the window it covers is a real first paint. The control row is
centred 69 px off on the narrow arm, then jumps when the first draw publishes 274.

**What I would change.** Make the fallback `274px`, the narrow arm's chrome, which is the
value the engine produces in the common case and the one that makes the pre-draw and
post-draw positions agree at every width below 1100. Keep the comment, correcting the
sentence.

---

## Refuted (candidates I raised and then killed)

Six raw candidates did not survive verification. They are kept here so nobody re-opens them.

1. **`#chartctl` does not inherit `--chart-chrome` from `#chartwrap`.** Refuted:
   `ChartPage.tsx:84` makes `#chartctl` a child of `#chartwrap`, so the custom property
   inherits. The G11 wiring is correct.
2. **`tick_size` can arrive undefined and reach the engine as `NaN`.** Refuted: `guards.ts`
   validates it as a finite number before the hello payload is accepted, and `rowStep`'s
   `tick > 0` branch handles the 0 case explicitly.
3. **The wheel divisor can produce `NaN`.** Refuted as a new defect: only at the exact
   `0 / 0` case with the cursor on the pane's left edge at a degenerate width, and the same
   shape exists before this change. Pre-existing, and F6's `draw()` bail would close it.
4. **A tick that is not on the ladder yields an illegal step.** Refuted by measurement: over
   ticks `{0.25, 0.1, 0.05, 0.01, 1, 5}` crossed with ranges 1 to 3000, every returned step
   was a whole multiple of the tick. The quotient-epsilon filter and the `tick` itself being
   prepended cover the cases I could construct.
5. **The GD12 floor (`ROW_MIN_PX`) can be violated at small `plotH`.** Refuted: 0 violations
   across `plotH` in {776, 400, 200, 100, 60, 50, 45} crossed with ranges 1 to 3000 and ticks
   {0.25, 0.1}. The negative-`plotH` case is F2 and is a different defect.
6. **`ChartEngine.test.ts` deriving expectations from `bands()` makes those tests
   tautological.** Refuted, with a caveat. The three G4 band tests pair `toEqual(bands(...))`
   with a literal `chrome` assertion (274, 379), so the arithmetic is anchored to a constant
   the test states itself; and `dragSlots(dx, slots)` deriving from `bands(800, false).plotW`
   is legitimate, because the *invariant* under test is that the drag maps through the plot
   width, not that the plot width is 664. The caveat is F4: derivation is fine where a
   literal pins the scale somewhere in the same file, and the wheel path has no such anchor,
   which is why its mutant lives.

**Cull so far: 14 raw candidates, 8 verified, 6 refuted.**

## Checked and clean

Recorded so a resumed run does not redo them.

- **`bands.ts` arithmetic against plan §3.1.** `bands(1384, true)` returns chrome 379,
  plotW 1005, profileX1 1110, axisX1 1184, restX1 1274, labelX0 1274. `bands(1384, false)`
  returns chrome 274, plotW 1110, with `profileX0 === profileX1 === plotW`. `labelX0` is
  `W - 110` on both arms at every width tested. The ruled table is reproduced exactly.
- **The `PROFILE_MIN_W` boundary.** `>=` at `bands.ts:76` puts exactly 1100 on the wide arm,
  which matches GD5, and `bands.test.ts` asserts both sides of it. No hysteresis is correct
  per GD6; I looked for a resize path that could oscillate and there is none, because the
  chrome does not feed back into the wrap's width.
- **G3's tick-size plumbing.** Hello payload to `ChartController` to `ChartEngine.setTickSize`,
  with `invalidate()` on the setter. The six tick tests use literal expectations at ranges
  chosen to discriminate between adjacent ladder entries, which is the right shape.
- **The crosshair, drag-anchor and `paneMaps` rewiring.** All three read from `layout()`, and
  their whole-pane mutants (M13, M15, M16) are in the running set; the drag tests were
  correctly re-based onto `bands(800, false).plotW`.
- **`debugState()`'s new keys.** `rowStep`, `tickSize` and `bands` are present and `yLabels`
  now comes from `priceRows`, as G4 specifies. The golden fixture consumes them.
- **The golden fixture reproduces byte-identically** at `1bb670a` (gate table above).
- **The whole frontend suite and the typecheck are green** at `1bb670a` (gate table above).

## Open questions

- **Is the wide arm meant to be reachable before VP/DP V7 at all?** F1 assumes not, on
  GD2's own rationale. If the operator's intent was that the wide arm ships now and the
  overlap is tolerated until Phase B, then F1 collapses to its `ov.kl` half and a recorded
  decision with a removal trigger. That is a decision whose product is the plan's text, so
  it is the operator's, not mine.
- **The alpha for the inline profile overlay** is still unspecified (plan §4.3 says start at
  0.55 and tune on screen). Not this phase's, noted because F1 touches the same drawing.
