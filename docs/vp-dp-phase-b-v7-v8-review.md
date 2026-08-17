# VP/DP Phase B, V7 and V8 — adversarial per-phase review

```
STATUS: complete
LAST UPDATED: report finished; tree re-checked clean (frontend/src/features/chart/engine/ shows nothing; the
              three other frontend entries are the parallel session's and predate this review)
CHECKED: the four-commit diff and both doc/log commits in the range; bands.ts; profileBand.ts; levelsOverlay.ts;
         ChartEngine.ts draw pass 850-1235 and hitContext 411-427; restingBand.ts; tokens.ts; drawings.ts clip;
         keyLevels.ts composeKeyLevels in full; compose.ts; useOverlayData.ts both setLevels sites;
         GoldenChartPage + mockup-golden.json; ChartEngine.test.ts V6/V7/V8 blocks; bands.test.ts; draw.test.ts
         heat and va blocks; docs/vp-dp-sprint-plan.md:546-590; tasks/vp-dp-phase-b.md.
CONFIRMED: 6 findings, all MINOR. Verdict PASS.
OUTSTANDING: nothing blocking. The one open question (legibility of the trio over full-alpha bars) is a visual
             judgement that cannot be settled headlessly and is the operator's.
```

**Verdict: PASS.** No blocker, no major. Six minors, five of which are record/test-hardening rather than
behaviour. The shipped behaviour of V7 and V8 is correct on both arms and I could not break it.

**Cull: 22 raw candidates → 6 verified findings, 13 refuted, 1 open question.** The refuted list is below,
with the reason each died, because three of them are claims the implementer asked me to check independently
and "I could not break it" is the answer to those.

Scope: commits `1e22c38`, `9e5fc7e`, `8c423a4`, `6db91d2`, plus the two in-range log commits `2d44855` and
`b3b3612`. Reviewed against `6db91d2`; cite with `git show 6db91d2:<path>`. V9 excluded. The other session's
`4c388d9`, `4879d20` (fusion) are in the `065c803...6db91d2` range and are NOT part of this review.

---

## Findings

### [minor] `tasks/vp-dp-phase-b.md:92-100` and `9e5fc7e`'s message: the recorded surviving-mutant measurement does not reproduce, and "redundant width argument" is the wrong description

The DECIDED row says the mutant was measured "by mutating `right - PROFILE_W` to `right - 100` and running the
engine suite, which stayed 140/140".

`right - PROFILE_W` occurs exactly once, as the rect's `x` at `profileBand.ts:221`. Applying only that change,
with `w: PROFILE_W` left alone, moves `band.x + band.w` from `right` to `right + 5`, and
`profileBandLayout:124` reads exactly that sum. Measured:

```
x: right - 100, w: PROFILE_W      -> Tests  10 failed | 133 passed (143)
x: right - PROFILE_W, w: 100      -> Tests  10 failed | 133 passed (143)
x: right - 100,       w: 100      -> Tests  143 passed (143)     <- the one that survives
```

So the mutant that survives is the *consistent pair* change, not the single-site change the log names. Two
consequences:

1. The measurement as written is not reproducible, and this repo's "no claim without a command" rule makes a
   mis-recorded measurement a defect in the record rather than a wording slip. A later session that re-runs it
   to check the reasoning will see 10 red and conclude the whole DECIDED row is wrong.
2. `ProfileBandInput.w` is called "the redundant width argument". It is not redundant: it is one of the two
   terms of the right edge, and changing it alone kills 10 tests. What is over-determined is the *pair*
   `(x, w)` expressing one edge, not the field.

The call itself — leave `ProfileBandInput` alone — is right, and for the reason given elsewhere in the same
row: narrowing a Phase A interface is not what V7 was asked for, and `VOL_W + DELTA_W === PROFILE_W` in
`bands.test.ts:72` is the invariant that actually matters and it dies under mutation `H`.

*Fix:* amend the DECIDED row and, if it is worth the churn, the commit body, to name the surviving mutation as
`{ x: right - 100, w: 100 }` and to say that `w` is load-bearing while the *pair* is over-determined.

### [minor] `ChartEngine.test.ts:1889-1898` and `:1900-1904`: the V8 control is not a control, and the narrow-arm case is a pure negative

Case 2 is described in its own comment as the control that makes case 1 mean something: "the same five levels
at the same prices with `va` dropped, so anything that changes between the two runs changed because of `va`".
Its second assertion, `spans(lines).filter((l) => l.x1 === b.plotW).length` `toBeGreaterThanOrEqual(5)`
(`:1897`), is meant to prove those five levels drew.

It does not. Probe: `levelsOverlay.ts:28`'s `inRange` forced always-false, which culls every kl, gex and hist
line while leaving the grid rules, the time axis and the last-price line untouched:

```
Tests  5 failed | 73 passed (78)
FAIL ... golden-frame parity
FAIL ... gutter culling + candles-fit (x3)
FAIL ... V8 > runs the three across the reserved column, and nothing else with them
```

Case 2 and case 3 both **pass with no level line drawn at all**. `>= 5` is satisfied by the price-row grid
plus the time axis plus the last-price line on their own, and case 3's `toEqual([])` is a negative that a
draw pass emitting nothing also satisfies. This is the "positive control can BE the defect" shape: the arm
that is supposed to prove good input renders is the one no mutation touches.

Both cases are still load-bearing against the mutations they were written for — `I` (extend everything) kills
case 1 and case 2, `J` (constant 105 instead of `bands()`) kills case 3 and nothing else — and case 1's
`toHaveLength(3)` protects the pair, so this is a hardening item and not a hole today.

*Fix, smallest form:* make case 2 differential instead of absolute. The relation holds exactly by
construction (the grid, axis and last-price spans are identical between the two runs, and exactly three kl
lines move):

```ts
// control run and va run, same five levels
expect(spans(ctrl.lines).filter((l) => l.x1 === ctrl.b.plotW)).toHaveLength(
  spans(va.lines).filter((l) => l.x1 === va.b.plotW).length + 3,
);
```

Note the engine-lifecycle caveat: `drawn()` assigns the module-level `live`, so two calls in one `it` leave
the first engine undestroyed. Either destroy it explicitly or hoist both runs into a `beforeAll`. I reasoned
this fix rather than executing it, because writing it would mean editing the test file under review.

### [minor] `levelsOverlay.ts:114`: the heat branch's new `x1` is an unkillable line, and the invariant it rests on is itself unpinned

Mutating `const xb = i + 1 < pts.length ? pts[i + 1].x : x1;` back to `: W - gut` survives the whole chart
feature suite: **449 passed (449)**. So the line is untested, exactly as the phase log admits.

The justification — a `va` line can never carry `heat` — is **correct, and I verified it independently rather
than taking it**:

- `keyLevels.ts:108-115`: `va` is set only inside `if (gear.showStructural) { if (vp) ... }`, by `pushVa`,
  which guards on the push having happened.
- `keyLevels.ts:184-189`: `heat` is set only inside `if (gear.showLiquidity)`, on `drafts[drafts.length - 1]`
  immediately after `pushValid` at `:184`. That `pushValid` cannot drop, because `:156` pre-filters the zones
  on `Number.isFinite(z.price)`, so the draft it writes to is always the zone's own.
- `pushValid` (`:292-307`) never dedups and `:220-229` maps drafts one-to-one onto lines. The COB merge
  (`:196-210`) and the naked pass (`:214-216`) mutate `d` only.
- `kl` has exactly one producer in production (`compose.ts:83` ← `composeKeyLevels`), one in the golden route
  (`GoldenChartPage.tsx:52`), and the golden fixture's six `kl` entries carry only `px`, `cls`, `d`.

What is *not* pinned is that invariant. Nothing in `keyLevels.test.ts` asserts that no composed line carries
both fields, so the justification for an untested line is a property of two disjoint loops that any future
edit can break silently — and the COB merge already reaches across the two groups to annotate a `va` draft,
so "the two halves never touch" is not obviously true to a reader.

*Fix:* one assertion in `keyLevels.test.ts` over a fixture that has both structural and liquidity input:
`expect(lines.every((l) => !(l.va && l.heat))).toBe(true)`. That converts the comment into a guard and costs
three lines. Alternatively drop `x1` from the heat branch and leave it at `W - gut`, since the branch is dead
for the trio; I prefer the assertion, because the current form is the one that stays right if the invariant
ever changes.

### [minor] `docs/vp-dp-sprint-plan.md:576`: V8's specified change is wrong and the implementation silently departs from it

The spec says: *Change:* pass `x1 = W - gut + bandWidth` for those three lines only.

Taken literally that is a defect. On the narrow arm `W - gut` is `plotW` and `plotW + 105` lands inside the
axis and resting columns, so the trio would paint 105 px of dashed line across the price axis at every pane
width below 1100. The implementation correctly used `bands().profileX1` instead, and mutation `J`
(`l.va ? W - gut + 105 : W - gut`, i.e. the spec's literal form) is caught by exactly one test, the narrow-arm
case — which is the whole reason that case exists.

The departure is a good call. What is missing is the record. The spec line still reads as the ruling; the
phase log's DECIDED has five V7 rows and one V8 row (the heat branch) and no row for this. Compare V7, whose
departure from its specified red test got both a DECIDED row and an annotation in the plan. The asymmetry is
the finding: a reader who returns to `:576` gets the wrong formula with nothing next to it.

*Fix:* strike or annotate `:576` the way `:566` was annotated, and add one DECIDED line: the end-x is read off
`bands().profileX1`, not off `W - gut + bandWidth`, because the two are not the same pixel on the narrow arm.

### [minor] `docs/vp-dp-sprint-plan.md:555`: the closure marker's cross-reference does not resolve, and it interrupts the numbered list

The inserted line reads: "What V7 actually wrote is not the red test item 1 of the paragraph above describes".

Item 1 of that list (`:554`) is the V9 name-tags item and describes no red test. The red test in question is
at `:570`, under **V7**, and the paragraph that records it as already satisfied is `:550`, three paragraphs
up. So "item 1 of the paragraph above" points at the wrong thing, in the one sentence whose whole job is to
explain why the specified test was not written.

Second, smaller: the marker is placed between list items 1 and 2 with a blank `>` line after it, which ends
the ordered list and restarts it at `2.`. GitHub honours the start number so it renders, but the note also
says "the list below is the shape it was handed over in" while item 1 is above it and the next sentence says
"Item 1 remains" — the placement fights the wording.

*Fix:* move the marker above item 1 (or below item 3) and reword the reference to name `:570` and V7
explicitly.

### [minor] Three added lines in code files carry an em dash, against the absolute ruling

Scanned every added line of the four commits under `frontend/`:

```
ChartEngine.test.ts: * V8 of `docs/vp-dp-sprint-plan.md` — the three value-area lines run across the band, and
ChartEngine.test.ts: describe('ChartEngine — the value-area lines cross the band (V8)', () => {
profileBand.ts:      *  vertical extent are read — the sub-band split is in px from the right edge, not a
```

The ruling in the global instructions is absolute and names "any file". Two mitigations, both real: the
`describe('ChartEngine — ...')` form matches every other describe in that file, and the `profileBand.ts` one
is text carried over unchanged from the line it replaced. The files are already saturated
(`ChartEngine.test.ts` 42, `levelsOverlay.ts` 10, `profileBand.ts` 6), so §3 forbids sweeping them.

Clean: **the four commit messages carry zero em dashes and zero prose double hyphens**, and there is no emoji
in any added code line (the `✅` at `vp-dp-sprint-plan.md:555` is in a docs file, where they are allowed).

*Fix:* those three lines only. A colon or a comma reads the same.

---

## Open question

**The two items interact on legibility and neither commit mentions it.** V7 raised the wide-arm bars from
`0.6`/`0.204` to `1.0`/`0.34`, and V8 then runs the trio across them. A VAH or VAL line strokes at `0.55`
(`levelsOverlay.ts:121`) in bull or bear over accent bars that are now fully opaque inside the value area,
which is precisely where the three lines sit. The POC gets `0.95` and will be fine; the two edges are the
question. This cannot be settled headlessly, it is a judgement about what a trader sees, and by the standing
rule a decision whose product is what a human looks at is the operator's. Raise it with V9, where the tags
land in the same column.

---

## Refuted (13)

Recorded so a later run does not re-derive them, and because three are claims I was asked to check
independently.

1. **`b` shadowing in `drawProfileBand` is harmless.** Upheld. `bands: b` is destructured at `:210`; `right`
   and `alpha` are both computed at `:218-220`, outside the loop; inside `for (const b of bars)` the only
   reads are `b.tone`, `b.strong`, `b.x/.y/.w/.h`, all bar fields; after the loop the code reads `band.y` and
   `band.h`, not `b`. No other reader of the outer `b` is inside the loop. Mutation `F`, which pushes the arm
   test *into* the loop by using `INLINE_ALPHA` there, dies on the new wide-arm case, so the comment at `:219`
   is guarded rather than decorative.
2. **`mix(hex, 1)` is fine.** `tokens.ts:18-24` interpolates the alpha verbatim into `rgba(...)`. Nothing
   downstream parses it back except the tests' `alphaOf`.
3. **A `va` line cannot carry `heat`.** Verified in full — see finding 3 for the trace. Also checked the
   golden fixture (0 of 6 `kl` entries carry either field) and both `setLevels` call sites in
   `useOverlayData.ts`.
4. **The trio does not overrun into the price axis.** `bands.ts:92` sets `axisX0 = profileX1`, the axis labels
   draw at `axisX0 + 6` (`ChartEngine.ts:998`), the default `lineCap` is butt so a stroke ending at `x1` does
   not extend horizontally, and `l.w` is only ever set on liquidity drafts (`keyLevels.ts:181`), which never
   carry `va`, so a `va` line is always 1 px.
5. **Nothing else in the draw pass assumes a level line stops at the plot edge.** `drawProfileBand` runs at
   `:1062` and `drawLevelLines` at `:1063`, so the trio strokes *over* the bars, which is what VD12 asks for.
   Candles (`:1070+`) are confined by `i2x`. `drawRestingBand` (`:1067`) paints in `[restX0, restX1]`, right
   of the axis. The last-price chip and the crosshair chip are drawn later and cover the axis band. The
   crosshair's own horizontal rule still ends at `W - gut` (`:1191`) and the current-price line at `:1129`,
   both correctly unchanged. `hitContext` (`:411-427`) works off `plotW` only. Gutter chips are DOM and keyed
   on price. `ChartEngine.test.ts:483`'s stray-text guard covers `fillText`, and V8 adds strokes, not text.
6. **No clipping interaction.** The only `clip()` in the tree is `drawings.ts:131`, which clips to
   `(0, 0, plotW, plotH)` inside a `save()`/`restore()` and runs at `:1151`, after the level pass.
7. **`clampX` was right to leave alone.** It maps a *time* to an x, and times only exist inside the plot;
   pointing its upper clamp at `profileX1` would place a time anchor inside the profile column. The final
   heat segment already runs from the last sample's x to `x1`, so the line stays continuous across the band
   without touching `clampX`. Mutation `N` survives, but only because no test drives a heat line on the wide
   arm at all — that is finding 3's territory, not a defect in the decision.
8. **No emoji in code files.** Zero in any added code line.
9. **`const BAND_W = 105` at `ChartEngine.test.ts:1499` does not defeat V7's "one constant".** A test-side
   literal is deliberate by the same reasoning the DECIDED row gives for turning `bands.test.ts`'s assertion
   into a literal: a test that imports the constant it checks asserts nothing. Only the *name* now collides
   with a production symbol V7 deleted, which is cosmetic.
10. **The eight duplicated setup lines between `:1754` and `:1782` are not worth extracting.** A shared
    helper would have to touch the V6 test, which is outside V7's blast radius.
11. **An empty reserved column with three lines crossing it is not reachable.** `drawProfileBand` bails on
    `bars.length === 0`, but a `va` price inside `[lo, hi]` implies a bin at or beside that price is also
    inside it and carries volume, so the bars are non-empty whenever the trio is visible.
12. **No new lint errors.** `npx eslint src/features/chart/engine/` reports 4 errors, all
    `no-non-null-assertion` at `ChartEngine.test.ts:1704-1706`, which is the V6 tone test and predates this
    work.
13. **No golden drift.** `npm run headless:golden` passes. It does not, however, exercise either item: the
    fixture has no `vpBand`, so the narrow arm is taken, and no `kl` entry carries `va`. Treat its pass as
    "nothing else moved", not as coverage.

---

## What I verified, and how

Every number below is from a run in this session, at `6db91d2` with the engine directory byte-identical to
HEAD (two unrelated test files and one untracked helper from the parallel session were present in the tree
for the full-suite run; the engine directory was not).

| check | result |
| --- | --- |
| `npx vitest run` (full) | **1489 passed (1489)**, 134 files |
| `npx vitest run src/features/chart/engine/` | **143 passed (143)** |
| `npx vitest run src/features/chart/` | **449 passed (449)** |
| `npx tsc -b --noEmit` | clean, exit 0 |
| `npx eslint src/features/chart/engine/` | 4 errors, all pre-existing (see refuted 12) |
| `npm run headless:golden` | `P4a GOLDEN-FRAME OK`, zero console errors |
| `git status --short frontend/src/features/chart/engine/` after every mutation and at close | empty |

### Mutation results (15 applied, each reverted and the tree re-checked)

| # | mutation | file | result |
| --- | --- | --- | --- |
| A | `x: right - 100`, `w: PROFILE_W` | profileBand.ts | **10 killed** — refutes the recorded claim |
| B | `x: right - PROFILE_W`, `w: 100` | profileBand.ts | **10 killed** — `w` is load-bearing |
| C | `x: right - 100`, `w: 100` | profileBand.ts | **survives 143/143** — the real surviving mutant |
| D | `alpha = INLINE_ALPHA` (both arms reduced) | profileBand.ts | 1 killed: the new wide-arm case |
| E | `alpha = 1` (both arms full) | profileBand.ts | 2 killed: the two narrow-arm cases |
| F | bars keep `INLINE_ALPHA`, rule keeps `alpha` | profileBand.ts | 1 killed: the wide-arm case |
| G | rule keeps `INLINE_ALPHA`, bars keep `alpha` | profileBand.ts | 1 killed: the wide-arm case |
| H | `PROFILE_W = 104` | bands.ts | **7 killed**, exactly as the commit message claims, the seventh being `VOL_W + DELTA_W === PROFILE_W` |
| I | `x1 = bnd.profileX1` (extend everything) | levelsOverlay.ts | 2 killed: V8 cases 1 and 2 |
| J | `x1 = l.va ? W - gut + 105 : W - gut` | levelsOverlay.ts | 1 killed: V8 case 3, the narrow arm, and nothing else |
| K | `x1 = W - gut` (no extension) | levelsOverlay.ts | 1 killed: V8 case 1 |
| L | heat branch back to `W - gut` | levelsOverlay.ts | **survives 143/143 and 449/449** — see finding 3 |
| M | plain branch back to `W - gut` | levelsOverlay.ts | 1 killed: V8 case 1 |
| N | `clampX` upper clamp to `profileX1` | levelsOverlay.ts | survives — no heat line is driven on the wide arm |
| P | `inRange` always false (vacuity probe) | levelsOverlay.ts | 5 killed, and **V8 cases 2 and 3 both survive** — see finding 2 |

Claims of the implementer's I verified: the `b` shadowing is harmless (upheld); a `va` line cannot carry
`heat` (upheld, traced through `composeKeyLevels`, both `setLevels` sites and the golden fixture); the alpha
mutations die by different tests (upheld, and two partial variants die too); the constant mutation fails
seven (upheld, exactly seven); `J` is caught only by the narrow arm (upheld). Claims I refuted: the
surviving-width-mutant measurement as recorded (finding 1); the description of `ProfileBandInput.w` as
redundant (finding 1); the V8 control being what makes case 1 mean something (finding 2).

Could not check: anything visual. The open question above needs a human looking at a wide pane.
