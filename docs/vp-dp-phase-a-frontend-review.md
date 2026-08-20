# VP/DP Phase A frontend review (V3 to V6)

```
STATUS: complete
LAST UPDATED: verdict, refuted list and verification section written; all ten findings on
              disk. This is the finished report.
CHECKED: docs/vp-dp-sprint-plan.md :225-354 and :420-591; tasks/vp-dp-phase-a.md; the nine
         commits bdc1c78..e17a66c; working tree confirmed IDENTICAL to e17a66c for every
         reviewed file. Production: profileBand.ts, compose.ts, vpProfile.ts,
         engine/types.ts, ChartEngine.ts:918-947, hydrate.ts applyVolumeProfile,
         useOverlayData.ts (resolveVp + VOLUME_PROFILE handler), overlaySettings.ts
         (coercer + persist config), OverlayPopover.tsx. Supporting: axes.ts
         (computeYRange, paneMaps), tokens.ts, levelsOverlay.ts flag gating,
         history_api.py volume_profile domain, tracker.py snapshot/_price_buckets.
         Tests: profileBand.test.ts, compose.test.ts, ChartEngine.test.ts V6 block,
         vpProfile.test.ts V3 block, useOverlayData.hydrate.test.tsx V3 block,
         overlaySettings.test.ts V4 block, OverlayPopover.test.tsx V4 block.
         CLEAN and re-verified by mutation: V3's parse boundary, V4's store coercer and
         its three UI controls, the layout's sign / value-area / right-anchor / row-fill
         geometry, the tag placement and cull, the VD12 draw order, the in-plot alpha,
         and the compose null gate's four arms as written.
CONFIRMED: M1 to M5 and m1 to m5, all below, each with its mutation or probe result.
OUTSTANDING: nothing in this review. One probe was blocked and is named under
             "What I could not check".
```

Subject: adversarial per-phase review of the VP/DP Phase A frontend block, work items V3 to V6,
reviewed against commit `e17a66c`. Line citations resolve with `git show e17a66c:<path>`.

## VERDICT: FIX-FIRST

**10 findings: 5 major, 5 minor. 0 blockers.** Cull: 22 raw candidates, 10 verified, 11 refuted,
1 left open. Nothing here is irreversible, on the live trading path, or a whole-plan close, so this
tier is the right one and no escalation to the max gate is needed.

The block is well built and the pure layout function is genuinely well tested. What it is missing is
a working test of the DRAW half: the canvas recorder throws away `y` and `h`, and the one premise the
value-area assertion rests on turns out to be false. Together they leave eleven mutations of
`drawProfileBand` alive, including "render every bar with zero height". Two behaviour defects sit
behind that blind spot (M1 and M5), and both are the kind that ship as "the feature is just not
there" rather than as a crash.

## Method note, because it changes how much the mutation results are worth

Mutations were executed, not argued. `git archive e17a66c frontend` was extracted into the
scratchpad and `node_modules` junctioned in, so a mutant is applied to a real file and a real
`vitest run` decides it, with the repo working tree never touched. Baseline in that sandbox:
`profileBand.test.ts` 10, `compose.test.ts` 8, `ChartEngine.test.ts` 41, all passing.

One trap worth recording. Run from the `TATEND~1` short-path form of the scratch directory, vitest
resolves no test files, exits non-zero and reports "no tests". A mutation harness reads that as
KILLED, and the first pass of this review scored 20 of 20 killed for exactly that reason. The long
path form fixes it. Any harness that infers a kill from an exit code needs an unmutated control run
first; this one now has one.

---

## MAJOR

### M1. The band is gated on a bin width only the PRIOR session's stored snapshot can supply, so it draws nothing on the first session of every new front month

`compose.ts:114` returns `null` when `binSize` is null, and the only writer of that value in the
whole frontend is `hydrate.ts:285`, inside `applyVolumeProfile`, which reads the newest
`volume_profile_snapshots` row. Verified by grep over `frontend/src` for `vpBinWidth`: `data.ts:139`
(declare), `:160` (init null), `:181` (reset to null), `hydrate.ts:285` (the sole write),
`compose.ts:92` and `useOverlayData.ts:143,188,196` (reads).

The live `VOLUME_PROFILE` handler at `useOverlayData.ts:333-351` now parses `ev.price_buckets` into
`data.vp.bins` (V3) but does not derive a bin width from the same payload, even though
`deriveBinWidth` takes exactly that argument and sits in the same module as `parseVpBins`.

Concrete failure. The history domain is instrument-keyed
(`src/booksmart/websocket/history_api.py:831-838`, with `_DomainSpec.key_attr = "instrument"` at
`:777`), and snapshots are written at session end (sprint plan `:322`). So on the first session
after a contract roll there is no snapshot row for the new instrument at all: `applyVolumeProfile`
returns false at `hydrate.ts:259`, `vpBinWidth` stays null, `composeVpBand` returns null, and the
band is dark for the whole session while the live frame carries a complete `bins` array. The
progress log's own measurement shows GCZ6 snapshots beginning 2026-08-04 with nothing before it, and
the ES/NQ roll is due mid-September. A second, smaller arm: `deriveBinWidth` needs two distinct
bucket prices, so a prior session with a single occupied bin also yields null (the log records
2026-08-13 as a 2-to-3 bucket day on all three products).

Why it is wrong rather than merely unlucky: V1's whole justification (§5.3 option A, VD8) was that
the SESSION profile must not depend on a stored artifact. V6 reintroduces exactly that dependency one
field over, and it fails silently, with no marker and nothing logged.

Smallest fix: mirror `hydrate.ts:284-285` in the live handler, one line after `bins:` is set,
`const bw = deriveBinWidth(ev.price_buckets); if (bw !== null) data.vpBinWidth = bw;`. Red test: a
VOLUME_PROFILE frame with populated `price_buckets` and no prior hydrate leaves `vpBand` null today.

### M2. The draw half is effectively untested: the canvas recorder discards `y` and `h`, so eleven mutations of `drawProfileBand` survive, including one that renders every bar with zero height

`ChartEngine.test.ts:924-926` records `fillRect: (x, _y, w) => ops.push({op: 'fillRect', x, w,
fill})`. Height and vertical position are dropped, and the three assertions that read the ops
(`:987`, `:1005`, `:1015`) filter on `x`, `w` and `fill` only. Everything `drawProfileBand` does with
the vertical axis, and everything it does when copying `VpBandSpec` into `profileBandLayout`, is
therefore unobserved.

Executed, each applied to `profileBand.ts` and run against `profileBand.test.ts` + `compose.test.ts`
+ `ChartEngine.test.ts` (59 tests):

| mutation | site | result |
|---|---|---|
| `fillRect(b.x, b.y, b.w, 0)` (every bar zero height, band invisible) | `:211` | SURVIVED |
| `fillRect(b.x, band.y, b.w, b.h)` (every bar at the band top, price ignored) | `:211` | SURVIVED |
| `fillRect(zeroRuleX, band.y, 1, 0)` (zero rule invisible) | `:216` | SURVIVED |
| `h: H - padT` (band height ignores the bottom pad) | `:193` | SURVIVED |
| `binSize: 1` (every row height wrong on every product) | `:197` | SURVIVED |
| `poc: spec.vah` (the taller POC row drawn on the wrong level) | `:198` | SURVIVED |
| `vah: spec.val` (value area collapses to one price) | `:199` | SURVIVED |
| `vpGrey: spec.deltaGrey` (the two C3 toggles crossed) | `:204` | SURVIVED |
| `mix(C.bull, ...)` for every bar (tone ignored) | `:210` | SURVIVED |
| `mix(C.bull, INLINE_ALPHA)` for the rule (wrong token) | `:215` | SURVIVED |
| `mix(C.line, 1)` (rule at full alpha, VD6 ignored) | `:215` | SURVIVED |

The `vpGrey: spec.deltaGrey` survivor is the same shape the V4 mutation round already caught one
layer up and recorded as a lesson in its commit message: two identical-looking wires, one pinned
twice and the other not at all. It survived here because the ChartEngine block never draws with
`grey` and `deltaGrey` different from each other, and because tone is unobservable in the recorder
(see M3).

The `vah: spec.val` survivor is the "positive control can be the defect" shape. The alpha test picks
its two bars by width (`:1006-1008`), so `inside` is the POC bar, and the POC bar stays inside the
value area under any collapse of `[val, vah]` onto the POC. The assertion cannot fail for the
mutation it looks like it covers.

Smallest fix, part one: record `y` and `h` in the mock and add three assertions. The POC bar is
taller than its neighbours (kills the `binSize`, `poc` and `fillRect(b.x, b.y, b.w, 0)` mutants);
the bars' `y` order follows price descending (kills the `band.y` mutant); the zero rule's height
equals `H - padT - padB` (kills both rule mutants). Part two is M3.

### M3. The "jsdom resolves no CSS variables" premise is false, and it is what leaves every colour decision in the draw half unpinned

`ChartEngine.test.ts:1000-1003` and the `e17a66c` commit message both state that jsdom resolves no
CSS variables, so every token reaches `mix` empty and returns its grey fallback, and conclude that
alpha is the only channel left carrying information. That conclusion is then used to justify
asserting the value area through alpha alone.

The premise is wrong. Probed in the sandbox with a throwaway spec, which passed:

```ts
document.documentElement.style.setProperty('--accent', '#ff0000');
expect(readTokens().acc).toBe('#ff0000');
```

jsdom does expose an inline custom property to `getComputedStyle`, which is what `tok()` calls
(`engine/tokens.ts:11`). So the colour channel is available and was simply not used, and its absence
is what lets two of the M2 survivors stand. VD4's whole claim is that the greyscale toggle is a pure
palette swap, and VD13 is a table of which token each thing draws in; neither is checked anywhere
past the pure layout function, so nothing tests that `drawProfileBand` uses `tone` at all.

Smallest fix: set `--accent`, `--ink`, `--ink-mid`, `--bull`, `--bear` and `--line-soft` to six
distinct hex values in the V6 block's setup, then assert (i) the POC bar's fill is `--accent` with
`grey: false` and `--ink` with `grey: true`, and (ii) a spec with `grey: true, deltaGrey: false`
draws the volume bars grey while the delta bars stay `--bull`/`--bear`. That second assertion is the
one that kills the crossed-flags mutant, and it needs the two flags to differ.

### M4. VD3's shared scale is taken over the bins left after the viewport cull, and no test distinguishes that from the alternative

`profileBand.ts:127-132` computes `maxVolume` over `visible`, the post-cull list. Mutating that loop
to run over `bins` (the pre-cull list, i.e. the whole profile's maximum) SURVIVED all 59 tests. To
kill it a fixture needs its maximum-volume bin culled, and no fixture in the block has one:
`profileBand.test.ts:152-156` culls the 10-contract bin and leaves the 30-contract maximum in view,
so both readings compute the same scale.

This is not a cosmetic gap, because the two readings are visibly different products and VD3 is the
ruling that chose between them. Under the shipped reading, every bar's length changes as the chart is
scrolled or zoomed vertically, the same bin draws at different lengths at different zooms, and the
18 px delta clip fires or does not fire depending on scroll position. Under the other reading the
bars are stable and simply shorten when the POC scrolls off screen.

Which is right is contestable and is the operator's call, not mine, because the product is a design a
human reads. The text of VD3 is "set by the volume profile's maximum in the window", and §4.2 spends
its whole length defining "window" as the `vpLookback` scope, with `VISIBLE` as one of its eight
positions; on that reading "the window" is the profile's measurement window and the shipped code
implements the viewport instead. The module docstring at `profileBand.ts:14-16` silently restates it
as "the bins actually in view", which is the re-decision rather than the ruling.

Two things are mine to report regardless of how it is ruled: the mutant survives, so the choice is
pinned nowhere; and the docstring records the new reading as though it were VD3.

Smallest fix for the test half: a fixture whose maximum-volume bin sits outside `[lo, hi]`, asserting
the remaining bars scale to the visible maximum (or to the profile maximum, once ruled).

### M5. The band ignores the KEY LEVELS master toggle, so switching KEY LEVELS off leaves 105 px of profile bars with none of the lines they are drawn against

`drawProfileBand` (`profileBand.ts:188-217`) reads no `OverlayFlags` at all, while every other thing
built from `keyLevelsGear` is gated: `levelsOverlay.ts:76` draws the key-level lines under `if
(ov.kl)`, `:121` the history segments, `:246` the gutter chips.

Measured rather than argued. A probe added to the V6 block in the sandbox:

```
engine.setOverlayFlags({ kl: false, ... });
engine.setLevels(levels(BAND));
engine.draw();
// PROBE vol bars with kl=false: 3
```

Three volume bars still draw. So with KEY LEVELS off the VAH, POC and VAL dashed lines vanish, and
the band that classifies its own bars by that value area stays on screen with nothing to read it
against. The only way to clear it is to open the gear.

VD10's own words are that this is "a gear sub-toggle like `showLiquidity`, not a new master toggle",
and `showLiquidity` is gated by `ov.kl` at draw. The spec sentence the implementation followed
("`OverlayFlags` is not touched and no new master toggle appears", V6) forbids ADDING a flag; it does
not say the existing one stops applying. So this reads as an oversight rather than a decision, and
nothing in the nine commit messages mentions it.

Smallest fix: `if (!dc.ov.kl) return;` at the top of `drawProfileBand`, next to the existing `if
(!spec) return;`. Red test: the probe above, asserting zero bars. Worth one line of thought first, in
case the operator wants the band independent of the lines, but the default should match every other
`keyLevelsGear` consumer.

---

## MINOR

### m1. The ruled 18 px delta clip is asserted only against itself, and the comment defending the value inverts the spec's own rationale

`profileBand.test.ts:147` reads `expect(bigDelta.w).toBe(DELTA_HALF_MAX)`, with `DELTA_HALF_MAX`
imported from the module under test. Mutating `profileBand.ts:46` from `18` to `20` SURVIVED every
test. The value the implementer explicitly chose, over the alternative the spec's prose implies, is
defended by nothing. (`VOL_W` and `DELTA_W` are safe, because `ChartEngine.test.ts:988` and `:1013`
spell `0.9 * 65` and `BAND_RIGHT - 65 - 20` as literals rather than as imports.)

On whether 18 is right: the ruled literal appears twice in §4.3, so taking it is defensible. But the
clip does not read as a clip at 18, and would not at 20 either, so the comment at
`profileBand.ts:44-45` is wrong in both directions. It says the bar "sits 2 px inside the sub-band's
20 px half rather than on it, so a clipped bar reads as clipped and not as merely long", which is the
exact opposite of VD3's "clipping is visible without a glyph, because a clipped bar touches the
sub-band boundary". Neither claim survives contact with the drawing: nothing strokes the sub-band
boundary, and the volume bars stop at `0.9 * 65` so they never reach the delta sub-band's right edge
either. There is no visible edge for a clipped bar to touch or to fall short of, and a clipped bar is
indistinguishable from an unclipped one at 17.9 px whatever the constant is.

Smallest fix: assert the literal `18` in the ChartEngine block the way `65` and `20` already are, and
replace the comment's reasoning with the plain statement that 18 is the ruled literal and that the
clip is currently not legible as a clip. Whether to MAKE it legible (stroke the edge, notch the bar)
is a design decision for the operator, not a coding one.

### m2. The row clamp is unpinned and inverts when a bin is taller than the band

`profileBand.ts:235` clamps with `Math.min(Math.max(y, band.y), band.y + band.h - h)`. Deleting the
clamp entirely and returning `{ y, h }` SURVIVED all 59 tests: the fixture's rows are 8 px inside an
800 px band, so the clamp never binds.

It is also wrong at the one input it exists for. When `h > band.h` the outer bound `band.y + band.h -
h` is smaller than `band.y`, so the result is ABOVE the band top and the bar paints over the top pad.
That state is reachable: `h > band.h` needs roughly `binSize > 0.74 * (hi - lo)`, and `hi - lo` is
the visible price range from `computeYRange` (`axes.ts:29-43`), so on ES with a 4.00 point grid any
view whose bars span under about three points does it. A quiet overnight ES session at a close zoom
is exactly that.

Smallest fix: clamp the height first, `const hh = Math.min(h, band.h)`, then clamp `y` against `hh`.
Test: one bin with `binSize` larger than `hi - lo`, asserting `y >= band.y` and `y + h <= band.y +
band.h`.

### m3. The inclusive upper edge of the price cull is unpinned

`profileBand.ts:120`, `const inRange = (v) => v >= lo && v <= hi`. Mutating `<=` to `<` SURVIVED. The
lower bound IS pinned: `profileBand.test.ts:169-174` puts VAH exactly on `lo` and asserts it is kept.
No fixture puts anything exactly on `hi`. The plan cites `levelsOverlay.ts:10-12,:26` as the rule
being matched and that rule is inclusive at both ends, so the missing half is a real gap. Smallest
fix: extend the existing test with a level or a bin exactly at `hi`.

### m4. Both popover fallbacks are reachable in production and unpinned

`OverlayPopover.tsx:210` reads `checked={s.keyLevelsGear.vpProfileBand ?? true}` and `:216`
`vpGrey ?? false`. Mutating them to `?? false` and `?? true` both SURVIVED `OverlayPopover.test.tsx`
+ `overlaySettings.test.ts`, because every test renders from the store defaults, where the field is
present.

They are reachable, and this is worth stating precisely because the V4 test that looks like it covers
this does not. The store persists at `version: 2` with only `name`, `version` and `migrate`
configured (`overlaySettings.ts:312-316`), and zustand runs `migrate` only on a version mismatch. V4
did not bump the version, so an existing user's blob is already v2, `migrateOverlaySettings` never
runs, and zustand's default shallow merge puts the persisted `byProduct` map over the initial state
untouched. Every existing user therefore reaches the popover with all three fields `undefined`, and
the `??` fallbacks are the actual runtime defaults. `overlaySettings.test.ts`'s "stale persisted
blob" case exercises `withOverlayDefaults`, which is not on that path.

The behaviour is correct; only the guard is missing. Smallest fix: one test rendering the popover
with a gear whose three fields have been deleted, asserting the band box is checked and both
greyscale boxes are not. Compose's identical fallback already has exactly this test
(`compose.test.ts:76-84`), so this is the same test one component over.

### m5. Two comments in `profileBand.ts` describe parameters that do not exist

`:57-59` says "V7 passes 1 for the gutter form" of `INLINE_ALPHA`, and `:184-186` says V7 swaps the
rect and "by VD7 that is a call-site change and nothing here moves". Neither is true of the file as
written: `drawProfileBand` takes only `dc`, builds the rect itself at `:193` from `W - gut - BAND_W`,
and reads `INLINE_ALPHA` from a module-private const. V7 cannot pass either one without editing this
file. VD7 only requires the rect to be a parameter of the LAYOUT function, which it is, so this is a
comment defect rather than a spec violation, but it will send the V7 implementer looking for a
parameter that is not there.

Related, and worth one line for V7 rather than for now: `profileBandLayout` derives both sub-bands
from `band.x + band.w` by subtracting the fixed 65 and 40, and never checks `band.w`. Passing a rect
narrower than 105 silently draws the delta sub-band outside the rect, to the left. Today
`drawProfileBand` always passes `BAND_W`, and `BAND_W` in fact cancels out of every observable, which
is why mutating it from 105 to 90 also survived; that mutant is equivalent rather than a gap.

---

## Refuted (11 raw candidates that did not survive checking)

1. **Non-finite or non-monotonic `px2y` reaching `fillRect`.** Refuted at the source:
   `computeYRange` (`axes.ts:29-43`) returns `hi > lo` in every branch, including the empty-buffer
   (`{1, -1}`) and flat-bar (`{hi+1, lo-1}`) ones, and `paneMaps` (`:71`) is affine in price.
2. **NaN reaching `fillRect` from the wire.** Refuted: `parseVpBins` drops any bucket with a
   non-finite field (`vpProfile.ts:129`) and `computeClientVp` builds from `Math.round`ed volumes. A
   non-finite `poc`/`vah`/`val` makes `strong` false and culls all three tags, but produces no NaN
   rect.
3. **A zero-delta bin losing information (the implementer's open call (b)).** Sound as taken. The
   two cases it could hide are distinguished on the same row: 500-against-500 versus 5-against-5 by
   the volume bar's length, which is §4.1's own stated answer, and "zero delta" versus "no bin here"
   by the volume bar's presence.
4. **A fifth null arm missing in `composeVpBand`.** The four arms are right. The case I looked for
   (every bin culled by the viewport, so a non-null spec draws nothing) is not compose's to know:
   compose has no `lo`/`hi`, and the gutter plan's GD2 gate is viewport-independent by design.
   `drawProfileBand` already returns early on an empty bar list (`:207`).
5. **`!(binSize > 0)` as a second arm of the null gate.** The mutant survives, but it is equivalent:
   `deriveBinWidth` returns either null or `round6(min)` with `min > 1e-9`, so zero and negative are
   unreachable. Not a defect and not a useful test.
6. **The `b.volume > 0` filter dropping a bin that has a real lean.** Would need `volume === 0` with
   `buy != sell`, which the producer cannot emit: `Side` is binary and the total comes from the same
   accumulator (`tracker.py:216-234`).
7. **`INLINE_ALPHA` applied twice, or to the wrong thing.** Refuted by reading: one multiplication
   per fill, once for bars (`:210`) and once for the rule (`:215`).
8. **The zero rule drawn at a fractional x on a DPR-scaled canvas.** `zeroRuleX = W - gut - 85` and
   `W` is `clientWidth`, an integer, so the rule lands on an integer CSS px. The DPR half-pixel
   question applies identically to every 1 px line this engine already draws.
9. **`BAND_W` unpinned by any test.** True but equivalent: only `band.x + band.w` is read, and that
   sum is `W - gut` whatever `BAND_W` is. Folded into m5 as a note for V7 rather than a finding.
10. **The POC bar failing `bin.price === poc` on float identity.** Refuted at the producer:
    `snapshot()` takes `poc` from `compute_poc(self._bins)` and the buckets from the same `_bins`
    keys (`tracker.py:301-322`), so they are the same float, and the live frame is built the same
    way.
11. **V4 needing a store version bump.** The `??` fallbacks make the un-migrated path correct; what
    was missing was the guard, which is m4 rather than a bug.

**Left open, neither confirmed nor refuted.** `deriveBinWidth` returns the minimum positive gap
between occupied bucket prices, which equals the grid step only if some two adjacent grid bins are
both occupied. On a very sparse profile it returns a multiple of the true step and every row is drawn
taller than the real bin spacing, so adjacent bars would overlap. The V1 measurement (ES 10 to 45
buckets a session) suggests profiles are contiguous in practice, but I did not measure the gap
distribution.

---

## What I verified

- **Full frontend suite at `e17a66c`**, run in the sandbox so the two unrelated dirty test files in
  the working tree could not colour it: **1386 passed, 0 failed, 131 of 132 files**. The single
  non-loading file is `src/features/heatmap/bkh2.test.ts`, which reads
  `tests/fixtures/heatmap/*.bin` from outside the `frontend/` subtree that `git archive` extracted;
  it is a sandbox artifact, not a repo failure, and it accounts for the difference from the progress
  log's 1,397.
- **Targeted specs**, sandbox: `profileBand.test.ts` 10, `compose.test.ts` 8, `ChartEngine.test.ts`
  41, all green, which is the control every mutation was scored against.
- **Typecheck, real repo:** `cd frontend; npx tsc --noEmit -p tsconfig.json` exits 0 with no output.
- **Production build**, sandbox: `npm run build` succeeds, `built in 1.54s`, 693.99 kB bundle. This
  is the third step of V6's own verify line and the commit message reports only the first two, so it
  had not been shown before.
- **26 mutations executed** across `profileBand.ts`, `compose.ts` and `OverlayPopover.tsx`. Nine
  killed (row centring, both row-fill constants, the tag emission, the negative-delta half length,
  the strong/weak alpha swap, and three more), **17 survived**. Fifteen of the survivors are cited
  above; the other two (`BAND_W`, the `binSize > 0` arm) are equivalent and are in the refuted list.
- **One behaviour probe executed:** the KEY LEVELS master toggle case in M5, which printed
  `PROBE vol bars with kl=false: 3`.

~~**What I could not check.** One production probe was refused by the permission layer, so its
question is recorded rather than answered: `docker compose --env-file .env.prod -p booksmart exec -T
timescaledb psql ...` comparing `poc_price` against the stored `price_buckets` prices, which would
have measured finding 10 of the refuted list against the database rather than against the producer
code.~~ ✅ **RUN AND ANSWERED. It was never refused, and the producer argument holds.** Closed first
as **D318** on 80 stored sessions, and re-confirmed 2026-08-20 on all **83** now stored: `poc_price`
lands exactly on a stored bucket price and is the highest-volume bucket, **83 of 83, on every one of
ESU6, GCQ6, GCZ6 and NQU6** with no exception. ⚠️ **Two traps this item walked into**, both worth
carrying: the table is `public.volume_profile_snapshots`, so a probe qualifying it as `booksmart_data`
fails and reads as a second refusal; and this is the **second copy** of an item already closed
elsewhere, since `tasks/vp-dp-phase-a.md:217` carries the D318 close. The closing sentence below was
right: the producer argument did not need the query, and the query agrees with it.

**The direct evidence, recorded so it re-runs rather than being re-argued.** Per instrument, rows /
`poc_price` on grid / `poc_price` is the max-volume bucket: **ESU6 23/23/23, GCQ6 26/26/26, GCZ6
12/12/12, NQU6 22/22/22.** One observation that is not part of this finding and is not a defect:
`jsonb_array_length(price_buckets)` runs as low as **2** on ES and **3** on GCZ6 and NQU6, so very
thin stored profiles exist. That is the truncation ledger 3.23 describes, not a POC problem.

## Trace to request, run as its own pass

Read against V3 to V6 and against VD2, VD3, VD4, VD6, VD7, VD10 to VD13. Nothing is missing from the
four work items except the two behaviour gaps above, and nothing unrequested was added. Specifically
checked and clean:

- V3's two producers both call `parseVpBins` (`hydrate.ts:277`, `useOverlayData.ts:348`), the
  boundary conversion happens once, and `VolumeProfileEvent.price_buckets` is optional for an older
  backend. The two calls the implementer took (producer total rather than buy + sell; drop a
  malformed bucket) are both recorded in the commit message and both match the `parseBuckets`
  precedent the plan named.
- V4's three fields are optional with literal fallbacks, no version bump, no `defaultsRev` change,
  and are deliberately outside the re-base, which is right: sweeping a default-on field into the
  cob/lqm re-base would ship the band off to every existing gear. The three controls sit under the
  lookback select as specified.
- V5 returns `{bars, zeroRuleX, tags}` with the band rect as a parameter (VD7), computes the tags
  V9 will draw, and puts the sign in growth direction with colour as a separate `tone` field (VD4).
  The `tone` field is an addition the interface in the plan did not list, and it is required by
  VD13, so it is not scope drift.
- V6 puts `vpBand` on `LevelsData` as `VpBandSpec | null`, keeps the gate in compose, does not touch
  `OverlayFlags`, and calls `drawProfileBand` immediately before `drawLevelLines`
  (`ChartEngine.ts:946`), which is VD12. `VpBandSpec` was correctly NOT merged with the gutter
  plan's G13 three-level field.
- Phase B (V7 to V9) is untouched, as the plan requires.

The one place where the code decides something the plan had already decided is M4's docstring, and
the one place where it silently drops an existing behaviour is M5.
