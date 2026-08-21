# Chart gutter redesign, G1 to G4: adversarial phase review

```
STATUS: complete
LAST UPDATED: verdict header written in PASS/NEEDS-FIXES/REJECT terms. The mutation
table is complete: all 19 mutants have a measured result and there are no UNMEASURED
entries. Seven findings written with their verification, seven refutations recorded
with their measurements, eslint run with a positive control.
CHECKED: docs/chart-gutter-redesign-plan.md (sections 0-10 and the reconciliation),
tasks/chart-gutter-redesign.md (whole file, including the DECIDED block),
bands.ts, bands.test.ts, axes.ts, axes.test.ts, ChartEngine.ts (every
gut/chrome/plotW/clientWidth/r.width site), the reviewed regions of ChartEngine.test.ts,
profileBand.ts, chart.css, chartLayout.contract.test.ts, gen-golden-fixture.mjs,
overlays/compose.ts, store/overlaySettings.ts, ChartPage.tsx, guards.ts, and the full
diffs of b63ec5c e83286b ae986a3 a2f998b c074bc5 8c4797e 31e2924 4a1f9b4.
CONFIRMED: F1 (blocker), F2 F3 F4 (major), F5 F6 F7 (minor).
OUTSTANDING: nothing. Not covered by design: no browser check, no G5+, no Python side.
```

**Verdict: NEEDS-FIXES.** A PASS is no blocker and no major; this carries one blocker
and three majors. F1 is a visible layout regression on the default desktop path that
survives this plan's own close gate, and F2 to F4 are three load-bearing guards with no
test behind any of them. Everything else is sound and the arithmetic is right. Not a
REJECT: the geometry, the ladder and four of the five pointer paths are correct and
well pinned, and every finding is a local fix rather than a rethink.

**Cull: 14 raw findings -> 7 verified -> 7 refuted.**

**Not escalating to the max-effort final gate.** Nothing here touches the live trading or
emission path, no irreversible operation, no schema change, and this is a phase review
rather than a whole-plan close. The plan's own risk section reaches the same conclusion.
The one thing that is the operator's rather than mine is which of F1's two fixes to take,
because one of them edits the plan's ruled sequencing.

## Shape of this report

- Single reviewer, no council. Model: Opus 5 (`claude-opus-5[1m]`), effort xhigh.
- Read-only against the repo. Code read with `git show 1bb670a:<path>`; every
  `path:line` citation resolves against `1bb670a`, not against the working tree, which has
  since moved past it (G5 and G5b have landed).
- Tests were run in a detached `git worktree` pinned to `1bb670a`
  (`scratchpad/rev1bb`), with `node_modules` junctioned from the main checkout, so
  the numbers below are the numbers at the reviewed commit and not at HEAD-of-tree.
- Scope: G1 to G4 (`b63ec5c`, `e83286b`, `ae986a3`, `a2f998b`, `c074bc5`,
  `8c4797e`, `31e2924`, `4a1f9b4`) plus the G11 and G10-generator work folded into
  G4. G5 and later not reviewed. The four pre-existing `no-non-null-assertion`
  eslint errors and the `PROFILE_W`/`BAND_W` duplication are out of scope by the
  caller's instruction.
- What I did **not** do: no browser check, so every claim about what a user sees is
  derived from a recording canvas under jsdom rather than from pixels. No review of the
  Python side, of `ChartController`'s callers beyond the tick-size path, or of G5+.

## Mechanical gates run at 1bb670a

| Gate | Result |
|---|---|
| `npm run test -- --run` (whole frontend suite) | **1440 passed / 1440, 133 files.** Matches the progress log's claim exactly. |
| `npm run typecheck` (`tsc -b --noEmit`) | **exit 0, no output.** |
| `npm run golden:gen`, then `git diff` on the fixture | **No content diff.** The committed `mockup-golden.json` is exactly what the generator produces at `1bb670a` (37 yLabels 4160.0 to 4196.0, tickSize 0.1, decimals 1, 1384x820). The `M` that `git status` shows is CRLF stat-cache noise; `git diff --stat` is empty. |
| `npx eslint` on the seven files this work touched (`bands.ts`, `axes.ts`, `ChartEngine.ts`, `bands.test.ts`, `axes.test.ts`, `chartLayout.contract.test.ts`, `gen-golden-fixture.mjs`) | **Clean, no output.** Positive control run so the silence means something: the same command on `ChartEngine.test.ts` reports the four known pre-existing `no-non-null-assertion` errors. |

## Mutation campaign

Nineteen mutants, each applied to the pinned worktree, run against the whole
`src/features/chart` suite (400 tests), then reverted. **13 killed, 6 survived, 0
unmeasured.**

| # | Mutant | Result | Killed by |
|---|---|---|---|
| M1 | `axes.ts`: delete the non-finite-threshold guard | **SURVIVED** | - |
| M2 | `axes.ts`: `ROW_EPS` 1e-9 -> 0 | KILLED | `axes.test.ts` |
| M3 | `axes.ts`: floor comparison `>=` -> `>` | KILLED | `axes.test.ts` |
| M4 | `publishChrome` writes `${chrome * 2}px` | **SURVIVED** | - |
| M5 | `publishChrome` publishes once and never updates | **SURVIVED** | - |
| M6 | `publishChrome` writes to `documentElement`, not the wrap | **SURVIVED** | - |
| M7 | `hitContext` bails on `W<=0` instead of `plotW<=0` | **SURVIVED** | - |
| M8 | `rowMinPx` ignores the text step | KILLED | `ChartEngine.test.ts` |
| M9 | `layout()` always narrow (`hasProfile` ignored) | KILLED | `ChartEngine.test.ts` |
| M10 | `bands.ts`: breakpoint `>=` -> `>` | KILLED | `bands.test.ts` |
| M11 | `debugState` reports the layout at a fixed 1384 | KILLED | `ChartEngine.test.ts` |
| M12 | `publishChrome` does nothing at all | KILLED | `chartLayout.contract.test.ts`, and **only** by its source-text regex |
| M13 | crosshair divides by the whole pane | KILLED | `ChartEngine.test.ts` "picks the hovered bar off the PLOT width, not off the whole pane (G4)" |
| M14 | `rightEdgePad` uses the whole pane | KILLED | `ChartEngine.test.ts` |
| M15 | drag anchor divides by the whole pane | KILLED | `ChartEngine.test.ts` |
| M16 | `draw()`'s `paneMaps` uses the whole pane | KILLED | `ChartEngine.test.ts` |
| M17 | wheel-zoom anchor divides by the whole pane | **SURVIVED** | - |
| M18 | `priceRows` drops `ROW_EPS` on the top edge only | KILLED | `axes.test.ts` "keeps a row that lands exactly on the range edge" |
| M19 | doubling fallback becomes x1.5 | KILLED | `axes.test.ts` |

M1 and M5 were skipped on the first pass because their anchors did not match the CRLF
checkout; both were re-run with CRLF-aware anchors and the results above are the re-run.

The shape of that table is the review's main result. The **arithmetic** of G1 to G4 is
well pinned: every mutant on `bands()`, on the ladder, on the epsilon, on the fallback and
on four of the five pointer paths dies. The **guards and the side effects** are not pinned
at all: every survivor is either a degenerate-input guard or a CSS write.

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
`drawProfileBand` needs `ov.kl` as well, and computes its rect from `gut` rather than from
the reserved band, so it paints in the plot's last 105 px on **both** arms.

**Measured, not reasoned.** I built the engine at `1bb670a` with a recording 2D context, a
20-bin `vpBand`, `ov.kl = true`, at 1384x820:

```
bands: chrome=379 plotW=1005 profileX0=1005 profileX1=1110
       axisX0=1110 axisX1=1184 restX0=1184 restX1=1274 labelX0=1274
drawn fills right of plotW-200: n=44, x in [826.6, 1005]
any fill inside the reserved profile column [1005, 1110]?  false
any fill right of profileX1 (1110)?                        false
axis label x positions: 1013
rightmost drawn anything: 1013
```

So at the golden width the profile paints at **900..1005, inside the plot**, the reserved
**1005..1110 column is empty**, and nothing is drawn right of 1110 at all; the price labels
land at **1013, inside the profile column**, rather than in the axis band at 1110..1184.
Against pre-G4 the plot is 243 px narrower, 105 px of that is a column no code can fill,
and the profile still overlaps the candles exactly as it did before.

**Second half, `ov.kl`.** `kl` (`store/overlaySettings.ts:91`, default `true` at `:125`)
and `keyLevelsGear.vpProfileBand` (`:44`, default `true` at `:133`) are independent
booleans. Turning the KEY LEVELS master off leaves `vpProfileBand` true, so
`overlays/compose.ts:111` still returns a non-null `vpBand`, so the 379 arm still opens,
and `profileBand.ts:203` returns before drawing anything. Measured:

```
ov.kl=false -> chrome=379 plotW=1005; fills in the plot's last 120 px: 1
```

A user who hides key levels silently loses 105 px of chart to nothing.

**Why this is not the plan's accepted mid-sprint intermediate.** The 138 px of blank chrome
on the *narrow* arm is accepted: G5 to G9 fill the axis, resting and label bands, and the
plan's risk section explicitly accepts a red golden gate across them. The profile column is
different, because **nothing in this plan fills it**. The plan deletes G12
(~~`docs/chart-gutter-redesign-plan.md:769-789`~~ `:817-837` at `0de3030`) and hands
`profileBand.ts` entirely to VP/DP
V5, V6 and V9, with the band rect becoming a layout parameter at **V7, which is Phase B**,
under the ruled order "VP/DP Phase A, then this whole plan, then VP/DP Phase B"
(~~`plan:963`, `:973`~~ `plan:1018`, `:1028` at `0de3030`). So the blank column and the
overlapping profile survive G14, this
plan's full-gate close with browser checks.

⚠️ **Both anchors repointed and pinned 2026-08-21 by D338. Drift, not miscitation, and it was
checked rather than assumed:** `git show 5113673:docs/chart-gutter-redesign-plan.md` puts G12 at
`:769` and the Order row at `:963` on the day this review was written, so all three landed exactly.
The plan has grown from 990 lines to 1,045 since. The pins are what stop this recurring.

The plan's GD2 rationale states the invariant this breaks, in as many words
(`plan:273`): *"That is the 'grow in layers' rule in `AGENTS.md` holding in both
directions: no half-migrated state, and nothing worse than today ever ships."* That
rationale assumed a non-null `vpBand` implies a profile drawn inside the band. It does not.

The progress log knew half of it and recorded only that half.
`tasks/chart-gutter-redesign.md:79-83` records the `PROFILE_W`/`BAND_W` duplication and
notes that "they stop being two copies at VP/DP V7, which is where `drawProfileBand` starts
reading its rect from `bands()`". Nothing records that opening the arm before V7 strands
the column, and nothing records the `ov.kl` divergence at all. The same file invokes the
grow-in-layers rule at `:90` to justify a *different* decision, which is what makes this one
stand out.

**What I would change.** One of two, and both are one line:

1. `layoutBands(W, this.ov.kl && (this.levels?.vpBand ?? null) !== null)` fixes the `ov.kl`
   half. It does not fix the empty column, so it is not sufficient alone.
2. Better, and it is what GD2's own fallback paragraph already describes: keep the wide arm
   closed until the code that fills it lands. Force `hasProfile` false with a note naming
   VP/DP V7 as the removal trigger, so this plan ships the "complete correct 274 px layout"
   the rationale says it should, and the 379 arm appears when V7 makes `drawProfileBand`
   read `dc.bands.profileX0`.

The third option, pulling the rect handover into this plan, is scope movement into another
plan's item and is the operator's call.

**Test that would have caught it.** None exists: nothing asserts that anything is drawn
inside `[profileX0, profileX1)`, and no test runs `drawProfileBand` and `bands()` together.
The guard is a draw-level assertion that the profile's fills lie inside the reserved column
on the wide arm and inside the plot on the narrow one. `bands.test.ts` asserting 274/379
cannot catch this, because both numbers are correct; it is the drawing that is misplaced.

---

### F2 [major] `rowStep`'s degenerate-height guard catches only `plotH === 0`, and has no test at all

`frontend/src/features/chart/engine/axes.ts:116-129`, guard at `:124`.

```ts
const threshold = (rowMinPx * range) / plotH;
// A pane with no height at all: return the coarsest step rather than the finest, so a
// degenerate frame asks for a handful of rows instead of hundreds of thousands.
if (!Number.isFinite(threshold)) return candidates[candidates.length - 1];
for (const v of candidates) if (v >= threshold) return v;
```

`!Number.isFinite` is true for `plotH === 0` (the division gives Infinity) and false for
every negative `plotH`, where `threshold` is a finite negative number, so the first
candidate already satisfies `v >= threshold` and the **finest** step is returned. That is
precisely the outcome the comment above the guard says it exists to prevent.

`plotH = H - padT - padB` with `padT + padB = 44`, so any wrap height in `[0, 43]` gives a
negative `plotH`, including the `clientHeight === 0` a hidden or freshly mounted pane
produces. Measured at `1bb670a`:

| `plotH` | `rowStep(400, plotH, 0.25, 16)` | rows from `priceRows(29700, 30100, step)` |
|---|---|---|
| 776 | 10 | 41 |
| 0 | 25 | 17 |
| -44 | **0.25** | **1601** |

**Why it matters now and more later.** Today `priceRows` is reached only through
`debugState()`, so the blast radius is a slow debug call. G5 puts `priceRows` in the draw
loop, and `draw()` bails on `!H` only, not on `H < 44`, so a 20 px pane would iterate about
1,600 rows per frame with a text measurement on each.

**Completely unpinned.** M1, deleting the guard line outright, **SURVIVED** the whole
`src/features/chart` suite.

**What I would change.** `if (!(threshold > 0)) return candidates[candidates.length - 1];`,
which catches `Infinity`, `NaN`, zero and every negative in one predicate. Pin it with a
test at `plotH = -44` and at `plotH = 0` asserting the coarsest step, then mutate the guard
away and confirm the new test is what fails.

---

### F3 [major] `publishChrome` has no behavioural test; three separate mutants survive, one of them the live G11 bug

`frontend/src/features/chart/engine/ChartEngine.ts:380-384`, with `publishedChrome = -1` at
`:128`.

```ts
private publishChrome(chrome: number): void {
  if (chrome === this.publishedChrome) return;
  this.publishedChrome = chrome;
  this.wrap.style.setProperty('--chart-chrome', `${chrome}px`);
}
```

M4 (publish `${chrome * 2}px`), M5 (publish once and never update) and M6 (write to
`document.documentElement` instead of the wrap) **all survived**. M12, removing the
`setProperty` call entirely, was killed, and only by `chartLayout.contract.test.ts:88`,
which greps the engine's *source text* for `setProperty('--chart-chrome'`, never constructs
the engine and never reads the published value.

So the only thing standing behind G11 is a regex over source code. The value can be wrong,
stale, or written to the wrong element and the suite stays green.

M5 is not hypothetical: it is the shape of a real bug. Crossing `PROFILE_MIN_W` on a resize,
or the profile arriving on a live `setLevels`, changes the chrome and must republish. Under
M5, `#chartctl` stays centred on the first chrome the engine ever saw, permanently.

**What I would change.** One jsdom test that constructs the engine, draws at 800 wide, reads
`wrap.style.getPropertyValue('--chart-chrome')` and asserts `274px`; then widens to 1384
with a `vpBand` present, draws again, and asserts `379px`. That single test kills M4, M5 and
M6 together. The source-text assertion can stay as the name-agreement check it is; it should
just stop being the only guard.

---

### F4 [major] The wheel-zoom anchor is unpinned, and the commit message claims otherwise

`frontend/src/features/chart/engine/ChartEngine.ts:720`.

```ts
const fx = Math.min(1, Math.max(0, (e.clientX - r.left) / (r.width - this.layout().chrome)));
```

M17, replacing the divisor with the whole pane `r.width`, **SURVIVED** the whole chart
suite, while the equivalent mutants on the crosshair (M13), `rightEdgePad` (M14), the drag
anchor (M15) and `paneMaps` (M16) were all killed by named tests. The existing wheel tests
assert only the direction and the older-history intent of a zoom, never the anchor point, so
the cursor-anchored zoom is free to drift by 274 or 379 px worth of fraction with nothing
failing.

This is a finding about the claim as much as the code. `4a1f9b4`'s message names the wheel
zoom among the paths now reading from `bands()` and says the whole-pane mutants were killed.
For four of the five paths that is true and demonstrated; for the wheel it is not, and no
test distinguishes them. `pin-the-defect` is explicit that a green suite is only evidence
that the test and the code agree.

**What I would change.** A wheel test that fixes the cursor at a known client x, zooms, and
asserts the price under the cursor is unchanged to within a tick. That is the invariant the
divisor exists to hold, and M17 breaks it by construction.

---

### F5 [minor] The golden generator's ladder is a verbatim re-typing, not a second implementation

`frontend/scripts/gen-golden-fixture.mjs:156-171`, whose own comment at `:156-159` says the
ladder is *"written out here rather than imported from `engine/axes.ts` ON PURPOSE. The
gate's whole value is that two independent implementations of the same rule agree."*

They are not independent. The generator carries the same `LADDER` array, the same `1e-6`
quotient epsilon, the same `[...new Set([tick, ...legal])].sort()` construction, the same
`find(v => v >= need)`, the same `while (step < need) step *= 2` fallback, and the same
`1e-9` on both edges of
`for (let k = Math.ceil(lo / step - 1e-9); k <= Math.floor(hi / step + 1e-9); k++)`.

**`1e-9` is the tell, and I checked its provenance rather than assuming it.** `1e-6` is
legitimately shared: the plan specifies it at §6.3 (`plan:432`) and both files can have taken
it from there. `1e-9` appears **nowhere in the plan**; §6.5's pseudocode (`plan:449-455`) has
no epsilon on either edge. It exists only as `ROW_EPS` in `axes.ts:139`. A value that is
absent from the specification cannot have come from the specification, so this is a
transcription of the code the gate is meant to check. Plan §2.11 warned about exactly this,
that the gate must not become one formula agreeing with itself.

The gate keeps real value for the *engine wiring*, that `debugState` reports what the
generator computed at one width, and the fixture does reproduce byte-identically. What it
does not do is what its comment claims.

**What I would change.** Either import `rowStep`/`priceRows` from `axes.ts` and rewrite the
comment to say the gate covers wiring rather than the formula, or write the generator's
ladder from the plan's ruled table without reading `axes.ts`, and accept that the two may
then disagree at edges, which is the entire point. The first is honest and cheap; the second
is the stated intent.

---

### F6 [minor] The degenerate-width window widened from 136 to 274, and neither bail is pinned

`frontend/src/features/chart/engine/ChartEngine.ts:397-400`.

```ts
const b = this.layout(W);
if (!W || !H || b.plotW <= 0) return null;
```

Correct in `hitContext`, and M7 (dropping `b.plotW <= 0`) **SURVIVED**, so it has no test.
More to the point, `draw()` has no matching bail: it guards `!W || !H` only, so the window in
which `plotW` is zero or negative grew from `W <= 136` to `W <= 274`, and to `W <= 379` on
the wide arm, with no new guard anywhere. `#chartwrap` carries `flex: 1; min-height: 0` and
no `min-width`, so a narrow viewport or a collapsed split reaches it.

`bands.ts:27-29` deliberately declines to clamp a negative `plotW`, on the stated grounds
that "the engine's own guard bails rather than drawing". That is true of `hitContext` and not
of `draw()`.

**What I would change.** Add `|| b.plotW <= 0` to `draw()`'s existing early return, and one
test per site at `W = 200` asserting no draw calls and a null hit context. Then mutate both
guards away and confirm both tests die.

---

### F7 [minor] The `--chart-chrome` fallback is a value the engine can no longer produce

`frontend/src/features/chart/chart.css:193`:

```css
left: calc(50% - var(--chart-chrome, 136px) / 2);
```

with the comment at `:179-192` saying the fallback "is the pre-redesign 136 and applies only
before the first draw". The first half is accurate and the second is the problem: after this
change no code path ever computes 136, so the fallback is not a safe default but a
guaranteed-wrong one, and the window it covers is a real first paint. The control row is
centred 69 px off on the narrow arm, then jumps when the first draw publishes 274.

**What I would change.** Make the fallback `274px`, the narrow arm's chrome, which is what
the engine produces in the common case and what makes the pre-draw and post-draw positions
agree at every width below 1100. Keep the comment, correcting the sentence.

---

## Refuted (candidates I raised and then killed)

Seven raw candidates did not survive verification. Recorded so nobody re-opens them.

1. **`#chartctl` does not inherit `--chart-chrome` from `#chartwrap`.** Refuted:
   `ChartPage.tsx:84` makes `#chartctl` a child of `#chartwrap`, so the custom property
   inherits. The G11 wiring is correct.
2. **`tick_size` can arrive undefined and reach the engine as `NaN`.** Refuted: `guards.ts`
   validates it as a finite number before the hello payload is accepted, and `rowStep`'s
   `tick > 0` branch handles the zero case explicitly.
3. **The wheel divisor can produce `NaN`.** Refuted as a new defect: only in the exact
   `0 / 0` case with the cursor on the pane's left edge at a degenerate width, and that shape
   predates this change. F6's `draw()` bail would close it.
4. **A tick that is not on the ladder yields a tick-illegal step.** Refuted by measurement:
   over ticks {0.25, 0.1, 0.05, 0.01, 1, 5} crossed with ranges 1 to 3000, every returned
   step was a whole multiple of the tick. M19 (x1.5 fallback) is killed, which pins the one
   path that could have produced an illegal value.
5. **The GD12 floor (`ROW_MIN_PX`) can be violated at small `plotH`.** Refuted: 0 violations
   across `plotH` in {776, 400, 200, 100, 60, 50, 45} crossed with ranges 1 to 3000 and ticks
   {0.25, 0.1}. The negative-`plotH` case is F2 and is a different defect.
6. **`ChartEngine.test.ts` deriving expectations from `bands()` makes those tests
   tautological.** Refuted, with a caveat. The three G4 band tests pair `toEqual(bands(...))`
   with a literal `chrome` assertion (274, 379), so the arithmetic is anchored to a constant
   the test states itself, and `dragSlots(dx, slots)` deriving from `bands(800, false).plotW`
   is legitimate because the invariant under test is that the drag maps through the plot
   width, not that the plot width is 664. M13 to M16 dying confirms the derivation did not
   hollow those tests out. The caveat is F4: derivation is safe where a literal pins the
   scale somewhere in the same file, and the wheel path has no such anchor, which is exactly
   where the mutant lived.
7. **The `8.7e-11 over 60 rows` claim at `axes.ts:148-152` is wrong and the accumulating form
   is killable.** *This was my largest refutation and it cost the most to settle.* I first
   measured 56 row-count mismatches for "the accumulating form" and was ready to report the
   docstring as overreaching. Re-running with the two variables separated shows I had
   conflated two different mutants:

   | Form compared against shipped `k * step` | Row-count mismatches over 448 cases |
   |---|---|
   | Plan §6.5 verbatim (`p += step`, **no epsilon**) | 19 |
   | Accumulating **with the same epsilon bounds** | **0** |

   So the mismatches come from dropping `ROW_EPS`, not from accumulating, and dropping
   `ROW_EPS` is already pinned: M2 (`ROW_EPS` to 0) and M18 (dropping it on the top edge)
   are both killed by named tests in `axes.test.ts`. For the mutant the docstring actually
   defines, accumulation drift alone, the measured maximum divergence at row counts the
   engine can produce (60 or fewer) is **1.75e-10**, with **0** label mismatches at 1 and 2
   decimals across all 448 cases including a 30,001-row case. The docstring's conclusion is
   correct and its number is right to within a factor of two. The only residue is that the
   quoted bound is exceeded 2x at base 100000 with step 0.1; it changes nothing, and it is
   not worth a code change.

## Checked and clean

Recorded so a resumed run does not redo them.

- **`bands.ts` arithmetic against plan §3.1.** `bands(1384, true)` gives chrome 379, plotW
  1005, profileX1 1110, axisX1 1184, restX1 1274, labelX0 1274. `bands(1384, false)` gives
  chrome 274, plotW 1110, `profileX0 === profileX1 === plotW`. `labelX0` is `W - 110` on both
  arms at every width tested. The ruled table is reproduced exactly, including the DECIDED
  block's correction of the plan's 1200 slip to 1184.
- **The `PROFILE_MIN_W` boundary.** `>=` at `bands.ts:76` puts exactly 1100 on the wide arm,
  matching GD5, and `bands.test.ts` asserts both sides (M10 killed). No hysteresis is correct
  per GD6; I looked for a resize path that could oscillate and there is none, because the
  chrome never feeds back into the wrap's width.
- **Every horizontal position in `ChartEngine.ts` now derives from the layout.** I grepped the
  whole file: no literal 136 survives, and every x is `b.plotW`, `b.chrome` or `W - gut` with
  `gut = b.chrome` (`:894`), which is identical by construction. The `W - gut` spellings at
  `:929`, `:938-939`, `:958`, `:963`, `:970`, `:982`, `:1031`, `:1088`, `:1138`, `:1143-1149`
  are all the plot's right edge and all correct.
- **Four of the five pointer paths are pinned**: crosshair (`:570`), `rightEdgePad` (`:585`),
  drag anchor (`:614`) and `paneMaps` (`:929`) all die under their whole-pane mutants. The
  fifth is F4.
- **`r.width` versus `wrap.clientWidth`.** `:570`, `:614` and `:720` mix the canvas's
  `getBoundingClientRect().width` with a chrome computed from `wrap.clientWidth`. Not a
  finding: the canvas is sized from the same `W`, so the two agree to a sub-pixel, and the
  chrome is a step function that only cares which side of 1100 it is on.
- **G3's tick-size plumbing.** Hello payload to `ChartController` to `setTickSize`, with
  `invalidate()` on the setter. The six tick tests use literal expectations at ranges chosen
  to discriminate between adjacent ladder entries, which is the right shape, and M8 confirms
  `rowMinPx`'s text-step dependency is load-bearing.
- **`debugState()`'s new keys.** `rowStep`, `tickSize` and `bands` are present, `yLabels` now
  comes from `priceRows`, and M11 confirms `bands` is read at the live width rather than a
  constant.
- **The golden fixture reproduces byte-identically**, the whole frontend suite is green, the
  typecheck is clean and eslint is clean on the seven touched files, all at `1bb670a` (gate
  table above).
- **Noted, not a finding:** `ChartEngine.ts:1032` and `:1049` name the `forEach` bar
  parameter `b`, shadowing the outer `Bands` object also called `b`. Nothing inside either
  callback needs the outer `b` today, so it is harmless now; it is worth a rename before G5
  or G6 adds anything to those loops.

## Open questions

- **Is the wide arm meant to be reachable before VP/DP V7 at all?** F1 assumes not, on GD2's
  own rationale. If the intent was that the wide arm ships now and the overlap is tolerated
  until Phase B, then F1 collapses to its `ov.kl` half plus a recorded decision with a
  removal trigger. That is a decision whose product is the plan's text, so it is the
  operator's rather than the reviewer's or the implementer's.
- **The alpha for the inline profile overlay** is still unspecified (plan §4.3 says start at
  0.55 and tune on screen). Not this phase's, noted because F1 touches the same drawing.
