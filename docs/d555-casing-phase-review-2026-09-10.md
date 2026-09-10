# D555 candle-casing phase review (2026-09-10)

```
STATUS: complete
LAST UPDATED: Closed. All seven findings on disk (F1-F4 major, F5-F7 minor), the mechanical
       mutation sheet from both scratchpad harnesses, both gate re-runs with their output,
       the attack-3 change-detector verdict, the attack-4 fake-honesty verdict, the
       restingBand precedent on both counts, the six-entry Refuted list, three OPEN
       questions, the Cull and the Verdict.
TOOLS: Bash is DEAD on this host, confirmed TWICE. D484 preflight at the start, both halves
       failed in one call: `echo d555rev-4c81-content-marker > <scratchpad>/probe-d555rev-4c81.txt;
       git rev-parse HEAD` returned EMPTY stdout, and a PowerShell `Test-Path` on that
       uniquely-named file returned ABSENT. Re-probed at the close with a second unique
       name (`probe-final-d555rev-4c81.txt`) plus `git rev-parse --short HEAD`: file
       ABSENT, stdout EMPTY. So nothing ran and nothing was readable, both times.
       Every gate, git read and script run in this review goes through PowerShell, which
       works: it returned `git rev-parse HEAD` = 11927799a95465d8a60a2abfc56de718f76806c0
       at the start and `c193589c` at the close -- HEAD MOVED under this review, which is
       why every citation here resolves against `68c245cf` and not the working copy.
       Files are read with `Read`, per the 2026-08-13 ruling. `Edit` is disabled for this
       session ("No such tool available: Edit"), so this report was rewritten whole at each
       checkpoint rather than patched.
       Node v25.4.0 works, which is what made F2 and the mutation sheet measured rather
       than analytic.
       Note the false-positive trap AGENTS.md warns about was live: a sibling leg's
       `bashprobe.txt` (16 bytes) IS sitting in that scratchpad, so an existence check on
       that name would have certified a dead Bash as healthy. The unique token saved it.
CHECKED (clean):
       - The coloured per-bar drawing is behaviour-identical to the pre-fix code. `X`,
         `col`, `y1`, `h` compute the same values; `up ? bull : bear` became
         `close >= open ? bull : bear`, the same predicate. `Math.max(1.2, ...)` is
         PRE-EXISTING, carried over unchanged (visible in the removed lines of the diff).
       - Geometry of the outward offset. `strokeRect(X-bw/2-0.5, y1-0.5, bw+1, h+1)` at
         lineWidth 1 covers exactly [X-bw/2-1, X-bw/2], [X+bw/2, X+bw/2+1], [y1-1, y1]
         and [y1+h, y1+h+1]. No overlap with the body's own fill on any of the four
         sides. The doji case is right: h clamps to 1.2 and all 1.2 px of ink survives.
       - Pane top/bottom edge. `computeYRange` (axes.ts) pads by Y_PAD_FRAC = 0.04 each
         side and guards `hi === lo` by returning hi+1/lo-1, so px2y of any bar is
         inset from padT and H-padB by ~3.7% of the plot height. A 0.5 px outward offset
         can never leave the plot, and there is no NaN path.
       - A bar whose high equals its low. Zero-length subpath, butt cap, nothing drawn
         for either the casing or the coloured wick; the body still clamps to 1.2 and is
         outlined, so the bar stays legible. (One Recorder/browser divergence here, in
         the attack-4 verdict: the Recorder records that segment, a browser paints none.)
       - State leakage (attack 2). Cleared exhaustively; see "What I verified".
       - The recording fake's method set is a SUPERSET of the global stub's in
         `frontend/src/test/setup.ts:84-106`, so it is method-complete against the
         boundary the rest of the suite already relies on, not a narrower one.
       - No pre-existing arm in `ChartEngine.test.ts` was weakened. Every candle arm there
         reads `fillRect` (`:106`, `:1427`, `:1477`), and the casing adds only `stroke`
         and `strokeRect`, so no fill count moved. The two `--bg0` fillRect filters at
         `:2119` and `:2176` are width-qualified to the profile column and could not pick
         up a casing, which is a strokeRect in any case.
       - Both arms are NON-VACUOUS, mechanically: deleting pass 1 fails arm 2 and deleting
         pass 3 fails arm 1, with no other arm moving (harness rows Mf, Mg).
       - The record's five-mutant sheet REPRODUCES exactly: M1-M5 each killed by exactly
         one arm, mechanically, on a reconstructed call stream.
       - Mutant (b), pass-3 `lineWidth` 1 -> 0, IS equivalent. Confirmed on both
         instruments; see "Refuted".
       - The per-frame `vb.map(...)` allocation is not a finding; `bars.slice(vo, vo+vc)`
         at `:1206` already allocates an array of the same length every frame.
       - The `restingBand.test.ts` fake precedent the test cites is real and the citation
         is fair (`:552-595`). Its neighbouring arm at `:602` cuts the other way; see F2.
CONFIRMED: F1 (mutant (a) is a survivor, not an equivalent, now mechanical), F2 (the casing
       removes 42% of candle ink at the 1M timeframe's own opening view), F3 (a false
       load-bearing claim in the D555 row and the commit message), F4 (arm 1 never reads
       the outline's lineWidth, so the half-line-width clearance the fix rests on is
       unpinned in BOTH directions and four mutants that eat the fill pass), F5 (the doji
       fixture bar discriminates nothing), F6 (deleting `beginPath()` survives both arms),
       F7 (the casing width is pinned only as `> 1`, not at 3).
OUTSTANDING: nothing. Three items are parked in OPEN as questions rather than findings: the
       `else` line-chart branch, whether F6's mutant is visible in every frame, and the
       absent contract test for the fake.
```

Subject: `0309161c` (failing test, alone) and `68c245cf` (the fix), against
`frontend/src/features/chart/engine/ChartEngine.ts` and the new
`frontend/src/features/chart/engine/candleCasing.test.ts`. Line citations resolve against
`68c245cf`.

**Verdict: fix-first.** Four majors. F2 is the one that matters for the operator's own
complaint, because it makes the fix subtract candle ink in exactly the direction the fix
exists to add it; F4 is the one that matters for the test, because the arm does not pin the
property the rationale names. F1 and F3 are corrections to the record. Nothing here touches
an irreversible operation, the live trading or emission path, or a whole-plan close, so this
does not need `opus-reviewer` at max.

**Cull: 13 raw findings -> 7 verified -> 6 refuted.**

## Findings

### F1 [major] Mutant (a) is NOT equivalent, and the record refutes itself on it

`frontend/src/features/chart/engine/ChartEngine.ts:1397-1405` (68c245cf)

The D555 row and the commit message both classify "moving the outline pass ahead of the
fill" as equivalent, on the reason that "the outline is offset outward and never overlaps
the fill". That reason is true and it is not the whole of what pass 3 overlaps. The same
commit message states the opposite conclusion for the same ordering three paragraphs
earlier: the outlines go last "so they sit over the fill **and over the wick where it
leaves the body**". Both cannot hold, and the row itself says the equivalence judgement "is
a prompt to re-derive and not a pass", so this is the invited check landing.

Mechanism, traced against the arithmetic at `:1387-1405`:

- The coloured wick is a 1 px stroke at x = X spanning [yHigh, yLow] (`:1390-1393`).
- Pass 3's TOP edge is centred on y = y1-0.5, so at lineWidth 1 it paints [y1-1, y1]
  across x in [X-bw/2-1, X+bw/2+1], which contains x = X for every bw >= 2.
- Whenever the upper wick is longer than 1 px, i.e. yHigh < y1-1, those two regions
  intersect at x = X. Same at the bottom edge against the lower wick.

So pass 3 last paints a 1 px ground notch across the wick at each body boundary, and pass
3 first leaves the wick continuous through it. Different pixels, so the mutant is a
SURVIVOR and not an equivalent.

*Measured* on the committed fixture, arithmetic from the harness
(`d555rev-4c81-arms.mjs`, run 2026-09-10): BARS[0] is `bar(T0, 100, 108, 98, 105)`, giving
y1 = 129.13 and yHigh = 31.06 at H = 400. The upper wick is 98 px long, so the notch is
reachable on bar 0 alone, never mind the other three.

**Neither arm can see it, and that is now mechanical rather than argued.** Harness row
`Ma  pass 3 BEFORE pass 2` returns `arm 1: pass | arm 2: pass`. Arm 1 compares each body
against `outlines.some(...)` (`candleCasing.test.ts:235-244`), which is order-free by
construction. Arm 2 only pins casing-before-wick (`:263-280`). So the one z-order the fix's
own rationale declares load-bearing is pinned by nothing, and the obvious later
"simplification" -- folding the outlines back into the per-bar loop -- silently removes both
the notch and the over-the-fill property with a green suite.

Honest bound on the impact: the pixel difference is two 1 px segments per bar, so nobody
would see it on a screenshot. The severity is not the pixels. It is that the mutation sheet
claims "five killed, two equivalent" and one of the two is a live survivor, which overstates
the coverage the sheet is offered as evidence of, and D497 makes the sheet the evidence.

Fix: add a third arm asserting every ground `strokeRect` sits later in `calls` than every
coloured `fillRect` and every coloured `stroke`. One `indexOf` comparison, the shape arm 2
already uses. Or, if the notch is not wanted, drop the "over the wick" clause from the
rationale rather than leaving the mutant recorded as equivalent.

### F2 [major] At the 1M timeframe the casing removes 42% of the candle ink it exists to protect

`frontend/src/features/chart/engine/ChartEngine.ts:1360` and `:1403-1405` (68c245cf)

Pass 3 draws every body outline AFTER every body fill, and the outline is 1 px wider than
the body on each side. So bar i+1's LEFT outline band, [X_{i+1}-bw/2-1, X_{i+1}-bw/2],
lands inside bar i's body, [X_i-bw/2, X_i+bw/2], whenever

    slotW < bw + 1,   slotW = (W - gut) / slots

and `bw = Math.max(2, slotW * 0.62)` (`:1360`). With the floor active, the condition is
`slotW < 3`. Above that the fix is clean. Below it, every bar's ground casing paints over
its neighbours' ink, and because adjacent minute bars have overlapping bodies, the
overwrite lands on real ink rather than on background.

**This regime is not hypothetical and not an edge case: it is the 1M timeframe's own
opening view.** The chain, each link cited:

| fact | evidence | label |
|---|---|---|
| initial load is 1440 one-minute bars | `useChartHistory.ts:24-25`, `HISTORY_INITIAL_HOURS = 24`, `HISTORY_INITIAL_BARS = HISTORY_INITIAL_HOURS * 60` | mechanism |
| `1M` is a user-selectable, persisted timeframe | `aggregate.ts` `TF_SECONDS['1M'] = 60`; `ChartToolbar.tsx:27`; `chartSettings.ts:39` | mechanism |
| at 1M, `aggregateBars(raw, 60)` is the identity, so n = 1440 | `aggregate.ts` comment above `'1M': 60` | mechanism |
| the opening view is 60% of the buffer, so 864 visible | `view.ts:21` `viewLive`, `cnt = max(30, round(n*0.6))`; `ChartEngine.ts:326` | mechanism |
| 860 visible slots is the author's own figure for a dense 1M view | `ChartEngine.ts:856`, "at dense views (1M ~ 860 visible slots)" | observed |
| the 1-min buffer ceiling is 7 days = 10,080 bars, and fit-all reaches it | `ChartController.ts:46-50` `RAW_BUFFER_SPAN_S = 168*3600`; `view.ts` `clampView` treats `cnt === 0` as the full buffer and `zoomView` clamps `nc` only at `n` | mechanism |

Rasterised with the engine's own arithmetic (`px2y`, `i2x`, `bw`, `rightEdgePad`,
`computeYRange`, PAD_T 18, PAD_B 29, Y_PAD_FRAC 0.04) at H = 820, 4x2 supersampling,
scratchpad `d555rev-4c81-raster3.mjs`. "retained" is post-fix candle-ink coverage as a
fraction of pre-fix; "ground:ink" is casing coverage over ink coverage in the same frame.
*Measured* 2026-09-10:

| plot width | tf | visible | slotW | bw | ink retained | ground:ink |
|---|---|---|---|---|---|---|
| 1110 px (1920 display) | 1M | 864 | 1.25 | 2.00 | **58.2%** | 1.68 |
| 1110 px | 5M | 173 | 6.24 | 3.87 | 98.8% | 1.06 |
| 1110 px | 15M | 58 | 17.90 | 11.10 | 99.6% | 0.49 |
| 1826 px (2560 display) | 1M | 864 | 2.08 | 2.00 | **69.7%** | 1.64 |
| 3566 px (4K full-bleed) | 1M | 864 | 4.09 | 2.54 | 96.5% | 1.41 |
| 1110 px | 1M fit-all, 7-day buffer | 10080 | 0.107 | 2.00 | **12.8%** | 10.62 |
| 3566 px | 1M fit-all, 7-day buffer | 10080 | 0.351 | 2.00 | **20.1%** | 6.38 |

So on a 1920-class display, selecting 1M -- one toolbar click, and the setting persists --
replaces 42% of the candle ink with the chart ground colour, and the ground casing then
outnumbers the ink 1.68 to 1 inside the candle field. Zooming out to the buffer ceiling
takes it to 87% replaced and 10.6 to 1. The device whose purpose is "the candle's own
inner edge always has known contrast" is, in that regime, painting most of the candle in
the background colour, which is the same visual outcome the operator reported.

**In-repo precedent that this class is treated as a defect here, and it is in the very
file the new test cites for its fake.** `restingBand.test.ts:602` is
`it('merges neighbours at max zoom-out and leaves the bars clear of each other')`, built on
a fixture whose comment at `:545-546` is "GC max zoom-out: 2,300 ticks over a 750 px plot,
so 0.3261 px per tick", and whose docstring at `:598-601` says "without the bin these four
draw four bars inside 3.3 px of each other, **which is the overlap the operator reported**".
So the local convention is (a) neighbour overlap at max zoom-out is a real defect with an
operator report behind it, and (b) the way it gets pinned is a second fixture at the dense
end. The author cited that file for the fake precedent (`candleCasing.test.ts:64-67`) and
did not carry over the density-fixture precedent sitting eight lines below it.

Two honest counterpoints, because they bound the finding rather than dissolve it:

- At 5M (the default, `ChartController.ts:89`) and coarser, the cost is 1.2% or less. The
  fix is correct everywhere candles are individually readable, so this is a density
  regression and not a wrong device. This is a correction I made to my own first reading,
  which had 1M as the default and would have made this a blocker.
- No pixel column loses ALL its ink at the highest densities (1 or 2 columns of ~1083,
  scratchpad `d555rev-4c81-raster2.mjs`), so the field thins and desaturates toward the
  ground colour rather than developing holes. There is a narrower band around slotW ~2.7
  where 65 of 1081 columns do go to pure ground, which reads as fine vertical striping.

Model caveat, stated at the claim: the raster is a hard-edged coverage model. A real
canvas antialiases a 1 px stroke on a fractional coordinate across two columns at partial
alpha, so what happens on screen is a blend toward the ground colour rather than a hard
replacement. "Ink retained" is therefore ground-coverage-over-ink, which is the right
quantity for colour dilution and an upper bound on hard pixel loss.

Neither arm can see any of this: the fixture is four bars at W = 800, so slotW is 65.75 px
and bw is 40.77 px (*measured*, harness header line), an order of magnitude clear of the
floor. The D555 row discusses the doji, the strict enclosure, the opaque heatmap and four
options, and mentions bar density nowhere, so this is an unconsidered case rather than a
recorded decision.

Fix, cheapest first: skip pass 3 when `slotW < bw + 1` (one guard, and it degrades to the
pre-fix rendering exactly where the outline cannot fit), or clamp the outline inset to
`min(1, (slotW - bw) / 2)` so it never crosses into a neighbour. Either way the arm that
pins it is a second fixture at a dense view, asserting no ground `strokeRect` overlaps a
coloured `fillRect` of a different bar -- which is a property, so it stays green under
re-batching, and it is the same shape as `restingBand.test.ts:602`.

### F3 [major] "Every line after that guard could have been deleted with all 1,003 chart tests still green" is false

`docs/work-inventory.md:583` (the D555 row), and the same claim in `68c245cf`'s message
as "every line after that guard has been unobservable to the suite".

This is the load-bearing premise for the whole new fake -- "the blind spot this defect sat
in" -- and it is refuted by the file next door. `ChartEngine.test.ts` already installs
FOUR per-canvas recording contexts that shadow `getContext` in exactly the way the new
test does, so they do not use the global stub at all:

- `recordingEngine` at `:88-117`, `fillRect: (x, _y, wid) => fills.push({x, wid})`
- `textRecordingEngine` at `:137-177`, records `fillText` with the fill, font and align
- `lineRecordingEngine` at `:185-233`, records every stroked segment and its `lineWidth`
- an ordered `fillRect`/`setLineDash` op log at `:1773-1800`

Three assertions contradict the counterfactual directly, without needing the deletion run:
`:1452` `expect(fillCount()).toBe(3)` counts candle-body fillRects and would read 0;
`:596` `expect(vertical[0].w).toBe(1)` needs the crosshair stroke to exist; `:620`
`expect(majors.filter((t) => ruled.has(rowY(t)))).toEqual(majors)` needs the eleven grid
strokes. There are also `:2119`, `:2154` and `:2176` on the profile band's fillRects.

The *narrow* claim is true, defensible, and fully justifies the new file. I verified it:
no test anywhere in `frontend/src` observes `strokeStyle` or `strokeRect` geometry through
`ChartEngine.draw()`. Every `strokeRect` in every engine-level recorder is
`() => undefined`, at `ChartEngine.test.ts:107`, `:156`, `:222`, `:1369`, `:1428`,
`:1794`, `:2457` and `ChartController.test.ts:656`; and the only files that record
`strokeStyle` at all are the overlay-module tests (`overlays/draw.test.ts`,
`overlays/drawings.test.ts`, `overlays/rollMarker.test.ts`), which drive the overlay
functions with their own `DrawContext` and never go through `draw()`.

Why the overstatement is worth a finding rather than a note: it is a recorded fact in a
shipped decision row, it would have been refuted by one grep of the sibling test file, and
the next session that reads it will believe the engine's drawing path is untested. That is
a licence to rewrite or delete drawing code. Under this repo's premises rule the row's
claim column and its evidence column disagree, which is exactly the one-row-one-claim
failure D555's own file set is meant to catch.

Fix: replace the sentence with the narrow one -- "no test observes `strokeStyle` or
`strokeRect` geometry through `draw()`; every engine-level recorder discards them" -- and
cite two of the `strokeRect: () => undefined` sites. The conclusion and the new test
survive unchanged.

### F4 [major] Arm 1 never reads the outline's lineWidth, so the half-line-width clearance the fix rests on is unpinned in both directions

`frontend/src/features/chart/engine/candleCasing.test.ts:235-244` against
`ChartEngine.ts:1402-1405` (68c245cf)

This is the attack-6 finding: behaviour no chosen mutant would have perturbed.

The fix's stated property is a *clearance*, not an *enclosure*. The commit message: the
outlines "are offset half a line width OUTWARD: stroked on the body's own rect a 1 px line
straddles the edge, which eats half of a doji". The code satisfies it by pairing two
numbers, `lineWidth = 1` at `:1402` and the `0.5` offsets at `:1404`. The property holds iff
`offset >= lineWidth / 2`.

Arm 1's predicate reads `o.rect` and `o.style` and nothing else (`:235-244`). It never
reads `o.lineWidth`, **which the Recorder already records** (`:141-148`, `lineWidth:
this.lineWidth`). So the pairing is invisible to it, and the arm degenerates to strict
enclosure of the rect coordinates: any offset strictly greater than 0 passes at any
lineWidth. *Measured*, scratchpad `d555rev-4c81-arms2.mjs`, run 2026-09-10:

| mutant | arm 1 | arm 2 | does the ground stroke eat the fill? |
|---|---|---|---|
| N0 baseline, offset 0.5, outline lw 1 | pass | pass | no |
| N4 outline lineWidth 1 -> 3, offset unchanged | **pass** | pass | YES by 1.00 px per side |
| N5 outline lineWidth 1 -> 6, offset unchanged | **pass** | pass | YES by 2.50 px per side |
| N6 offset 0.5 -> 2, lineWidth unchanged | pass | pass | no (more clearance) |
| N7 offset 0.5 -> 0.05, lineWidth unchanged | **pass** | pass | YES by 0.45 px per side |

N7 is the one that matters. The record's mutant M3, "outline back on the body's own rect",
IS killed -- I reproduced that (`d555rev-4c81-arms.mjs`, `M3 -> arm 1 FAIL`). But M3 sits at
offset exactly 0, which is the single point where a strict inequality fires. At offset 0.05
the ground stroke eats 0.45 px per side, i.e. **37% of a 1.2 px doji, which is essentially
the exact defect M3 was written to prevent**, and arm 1 is green. The guard is a
discontinuity at one point rather than a bound on the property.

Two things make this worse than an academic gap. First, it fails in the direction that
matters: N4 and N5 are the shapes a later "make the casing more visible" edit takes, and
both eat the candle while the suite stays green. Second, M3's kill creates the *appearance*
that the coupling is pinned, so the mutation sheet reads stronger than it is -- the same
failure mode as F1.

Fix, one line and no new fixture, using data the fake already captures:

    s.x + o.lineWidth / 2 <= r.x && s.y + o.lineWidth / 2 <= r.y
    && s.x + s.w - o.lineWidth / 2 >= r.x + r.w
    && s.y + s.h - o.lineWidth / 2 >= r.y + r.h

That asserts the stroke BAND clears the fill, which is the property the rationale states,
and it kills M3, N4, N5 and N7 together. It also stays resilient: it reads only recorded
draw calls, so it survives extraction, renaming and re-batching exactly as the current
predicate does.

### F5 [minor] The doji fixture bar discriminates nothing, and the rationale is repeated three times

`frontend/src/features/chart/engine/candleCasing.test.ts:168-176` (68c245cf)

The fixture's docstring says "the doji is the arm that matters for where the outline sits: a
1 px stroke on the body's own rect would consume most of a 1.2 px body", the same rationale
appears in the commit message and again in the D555 row. It is a correct statement about
*rendering* and it is not a statement about either arm.

*Measured*: under M3 (the mutant the doji exists to catch) arm 1 fails on
`body y=129.13 h=163.43`, which is BARS[0], not the doji at h = 1.2. Arm 1 iterates
`bodies` in draw order and returns on the first failure, so the doji is never reached under
the only mutant it was chosen for. Removing bars 1-3 entirely would leave the sheet
unchanged.

Separately, the doji clamp itself is unpinned: harness row
`Md  drop the Math.max(1.2, ...) doji clamp` returns `arm 1: pass | arm 2: pass`, because at
h = 0 the outline rect is still 1 px taller than the fill and strict enclosure still holds.
In a browser a `fillRect` of height 0 paints nothing, so the doji would disappear. I am
holding this at minor rather than major for one reason: `Math.max(1.2, y2 - y1)` is
PRE-EXISTING, visible in the removed lines of `68c245cf`'s own diff, so it is not this
change's behaviour and §3's "adjacent code is not yours" applies.

Fix: either add `expect(dojiBody.rect.h).toBeCloseTo(1.2)` so the fixture's stated purpose
becomes an assertion, or drop the doji claim from the two prose records and keep the bar as
a smoke case. Repeating an unpinned rationale in three places is what makes it read as
verified.

### F6 [minor] Deleting `beginPath()` from the batched casing pass survives both arms

`frontend/src/features/chart/engine/ChartEngine.ts:1381` (68c245cf)

*Measured*, harness row `N1  DELETE beginPath() at :1381` -> `arm 1: pass | arm 2: pass`.

Mechanism: canvas `stroke()` does not clear the current path. The frame's last
`beginPath()`-initiated subpaths before the candle branch are therefore still current when
pass 1 runs -- at minimum the time-axis tick at `:1288-1291`, plus whatever the four
pre-price overlay calls at `:1347-1353` left. Without `beginPath()`, pass 1's
`x.stroke()` re-strokes all of them in `C.bg` at lineWidth 3, which is a visible 3 px
ground-coloured line over chrome the user is looking at.

Arm 2 cannot see it because its predicate is `(c.segs ?? []).some(...)`: the leftover
subpath is *prepended* to the wick segments, and `.some` still finds a matching wick
segment. Arm 1 is untouched. So a mutant with real visible damage passes.

Fix: this is cheap to pin as part of the F1 arm -- assert the pass-1 stroke's `segs` has
exactly `BARS.length` entries. That is still a property (one batched ground path covering
exactly the wicks) rather than a transcription of the implementation.

### F7 [minor] The casing width is pinned only as "wider than 1", not at 3

`frontend/src/features/chart/engine/candleCasing.test.ts:272` against `ChartEngine.ts:1379`

Arm 2's width clause is `c.lineWidth > wick.lineWidth`, i.e. `> 1`. *Measured*: `Mc  casing
lineWidth 3->2` and `N3  casing lineWidth 3->1.01` both return `arm 2: pass`; the record's
M1 (`3 -> 1`) is killed. So the kill boundary is at exactly 1, and the surviving region
starts immediately above it.

At lineWidth 2 the ground casing leaves 0.5 px per side around a 1 px wick, which at a
fractional X is a partially-covered subpixel rather than the "5.20:1 or better" edge the
comment at `:1361-1365` claims. So the arm's property is strictly weaker than the fix's own
rationale, in the same way as F4 and for the same reason: the arm asserts the comparison
that is easy to write rather than the quantity that carries the contrast.

I am holding this at minor because `> wick.lineWidth` is a defensible property assertion
and D497 prefers a property to a literal. The point is only that M1's kill should not be
read as pinning the 3.

## Refuted

- **Mutant (b), pass-3 `lineWidth` 1 -> 0, IS equivalent. The author is right, and right
  on both instruments.** Spec: the HTML canvas `lineWidth` setter ignores zero, negative,
  infinite and NaN values and leaves the value unchanged, so in a browser the width stays
  at whatever pass 2 last assigned, which is unconditionally 1 (`:1389`, set every
  iteration). When `vb` is empty neither pass 2 nor pass 3's loop runs, so there is no
  path on which the retained value is pass 1's 3. Under the test's Recorder the field is a
  plain number and DOES take 0 (`candleCasing.test.ts:75`, `:145`), so the two instruments
  diverge -- but *measured*, harness rows `Mb` and `Mb*` both return `pass | pass`, because
  no arm reads `lineWidth` on a `strokeRect` (which is F4). So the divergence is inert and
  the equivalence holds either way. One footnote for whoever reorders the passes: this
  equivalence is contingent on pass 2 running immediately before pass 3. Under F1's Ma
  ordering, pass 3 would inherit 3 from pass 1 and the ignored 0 would leave a 3 px outline.
- **Per-frame allocation of `geom`.** `vb.map(...)` allocates an object per visible bar
  every frame, which looked like a hot-path regression next to the buffer-reallocation
  guard at `:1149`. Refuted: `:1206` already does `bars.slice(vo, vo + vc)` every frame,
  an array of the same length, so the map is consistent with the surrounding style and
  adds no new order of allocation.
- **px2y call count.** The commit says geom "precomputes so px2y runs once per bar instead
  of once per pass". Pre-fix and post-fix both call px2y four times per bar, so nothing
  was saved; but the claim is about the three-pass structure it enables, not a measured
  reduction, and it is not wrong. No finding.
- **Downstream state leakage.** Claimed clean and it is clean; see "What I verified". This
  is the one axis where the author's claim was narrower than what I checked and still held
  at every consumer, not only the one named.
- **Body at the pane's top or bottom edge.** Bounded by the 4% y-pad; no clipping needed.
- **`bw` at its `Math.max(2, ...)` floor swallowing the candle it reveals.** Refuted as
  stated: at bw = 2 the outline sits entirely outside the 2 px body, so the candle's own
  ink is untouched by its own casing. The real problem at that width is the NEIGHBOUR's
  casing, which is F2 and a different mechanism.

## The mutation sheet, mechanically

Both harnesses reconstruct the pass's canvas call stream from the engine's own arithmetic
(gut = 274 per the `:1130` comment, so plotW = 526, slots = 8, slotW = 65.75, bw = 40.77)
and evaluate the two arms' OWN predicates, transcribed verbatim from `:218-283`. The
read-only rule forbids applying mutants to the repo, so this is the substitute; the
reconstruction is validated by the baseline reproducing four bodies, four wicks and two
green arms, which is what `0309161c`'s red state measured.

| mutant | arm 1 | arm 2 | record says | review says |
|---|---|---|---|---|
| M0 baseline | pass | pass | green | green, reconstruction valid |
| M1 casing lineWidth 3 -> 1 | pass | **FAIL** | killed by one arm | reproduced |
| M2 casing colour -> unset token | pass | **FAIL** | killed by one arm | reproduced |
| M3 outline on the body's own rect | **FAIL** | pass | killed by one arm | reproduced (but see F4, F5) |
| M4 outline colour -> unset token | **FAIL** | pass | killed by one arm | reproduced |
| M5 casing drawn after the wick | pass | **FAIL** | killed by one arm | reproduced |
| Ma pass 3 before pass 2 | pass | pass | equivalent | **SURVIVOR, F1** |
| Mb pass-3 lineWidth 1 -> 0 | pass | pass | equivalent | equivalent, confirmed |
| Mc casing lineWidth 3 -> 2 | pass | pass | not applied | survivor, F7 |
| Md drop the doji clamp | pass | pass | not applied | survivor, F5 |
| Me outline h+1 -> h | **FAIL** | pass | not applied | killed |
| Mf drop pass 1 | pass | **FAIL** | not applied | killed (non-vacuity of arm 2) |
| Mg drop pass 3 | **FAIL** | pass | not applied | killed (non-vacuity of arm 1) |
| N1 delete `beginPath()` at :1381 | pass | pass | not applied | survivor, F6 |
| N3 casing lineWidth 3 -> 1.01 | pass | pass | not applied | survivor, F7 |
| N4 outline lineWidth 1 -> 3 | pass | pass | not applied | survivor, F4 |
| N5 outline lineWidth 1 -> 6 | pass | pass | not applied | survivor, F4 |
| N6 offset 0.5 -> 2 | pass | pass | not applied | survivor, benign |
| N7 offset 0.5 -> 0.05 | pass | pass | not applied | survivor, F4 |

Positive result worth stating plainly: **all five of the author's mutants reproduce exactly
as recorded, each killed by exactly one arm and nothing else, and neither arm is vacuous.**
The failures are all mutants nobody applied.

## Attack 3: are the two arms change detectors?

**No. Both pass D497's resilience axis, and I could not construct a behaviour-preserving
restructure that moves either one.** This is a genuinely good result and it is the strongest
thing about the change.

- **Extraction into an overlay module, the way `restingBand` is.** Both arms filter
  `rec.calls` produced by `engine.draw()`, so they observe the seam a user observes: the
  frame. Moving the pass into `overlays/candleCasing.ts` called from `draw()` changes no
  recorded call, and neither arm names any symbol from the pass. Neither would move. (This
  is also why the D555 row's decision NOT to extract, taken to preserve the one-commit
  revert, costs the tests nothing -- the arms are indifferent to it either way.)
- **Rename.** Neither arm names `geom`, `bw`, `y1`, `h`, `col` or any local. Both would
  survive `git mv` and a full symbol rename.
- **Inlining / re-batching.** Arm 2's own comment at `:264-266` says the quiet part out
  loud: "Any ground stroke covering the segment satisfies this, batched with the other
  bars' casings or not." Arm 1 uses `outlines.some(...)`, so one strokeRect per bar and one
  merged path per pane both pass. *Measured*: the harness's `casingLast` reorder is the only
  restructure that moves an arm, and that one is a behaviour CHANGE (M5), which is the arm
  working correctly.
- **Private state.** Neither arm touches any. `engine.setSeeded/setChartType/setBars` are
  the public arrange; the assert is entirely on recorded draw calls. This is exactly the
  "private state may ARRANGE, never ASSERT" rule satisfied without needing the exception.

The one coupling that does exist is to the **choice of canvas primitive**: an outline drawn
as four `fillRect` calls, or as a `Path2D` + `stroke`, would fail arm 1 while rendering
identically. That is the instrument's floor rather than the author's error -- there is no
pixel gate here (jsdom returns `null` from `getContext` without the `canvas` package, which
is why `src/test/setup.ts` exists at all), so a call-stream assertion is the only available
seam, and it is a much better one than reaching into the engine. Noting it so the next
person does not read a red arm after a primitive swap as a real defect.

The genuine weakness is on the OTHER axis, sensitivity, and it is F4 and F7: both arms
assert a *weaker* property than the fix's rationale states, in the same direction.

## Attack 4: is the recording fake honest?

**Yes, it is a fake at a real collaborator boundary, and it is not vacuous.** Three
independent checks:

1. **It is a superset of the boundary the whole suite already trusts.** The global stub at
   `src/test/setup.ts:82-117` replaces `HTMLCanvasElement.prototype.getContext`, and the
   Recorder's method set is that stub's plus the style fields plus real `beginPath`/`moveTo`/
   `lineTo` bookkeeping. So it implements strictly more of the interface than the
   established double, and the shadow is per-canvas (`candleCasing.test.ts:205-206`), so no
   other test's context changes. `ChartEngine.test.ts` does the same shadow four times
   (`:88`, `:137`, `:185`, `:1773`), so the technique is the file-local convention, not a
   new reach.
2. **Nothing it stubs out makes an arm vacuous.** The engine has exactly three `strokeRect`
   sites: the one under review at `:1405`, and `:1525` and `:1542`, both inside the
   crosshair block gated on `cursorMode === 'cross'`, which the fixture never sets. So
   arm 1's `outlines` filter cannot be satisfied by anything but the pass under test. And
   the mechanical non-vacuity check settles it from the other side: `Mf` and `Mg` each fail
   exactly one arm, so each pass is load-bearing for one arm.
3. **The precedent it cites is real.** `restingBand.test.ts:552-595` supplies "only the
   twelve fields `drawRestingBand` destructures" through `as unknown as
   CanvasRenderingContext2D`, with the same stated reason ("transcribing it would have to be
   redone every time an unrelated overlay gains a field"). The Recorder is a class rather
   than a literal for the reason its docstring gives at `:69-71`, which TypeScript does
   enforce -- members reading their own mutable style fields in an object literal is a
   circular inference.

Three Recorder/browser divergences I found, all inert on the shipped fixture but worth
recording because each is a latent vacuity if the fixture is extended:

- **`lineWidth` accepts 0.** The Recorder is a plain field (`:75`); a browser ignores an
  invalid width. Inert only because no arm reads `strokeRect`'s lineWidth -- which is F4.
- **Zero-length subpaths are recorded.** A bar with `high === low` records a segment the
  Recorder will happily match, while a browser with butt caps paints nothing. So an arm-2
  pass on such a bar would be vacuous. Not in the fixture today.
- **`save`/`restore` are no-ops** (`:89-90`), so the Recorder cannot detect a style leak
  that a real context would contain. This is why I checked state leakage by reading every
  consumer rather than trusting the test.

No contract test exists for the fake, and I am not raising that as a finding: the "real
implementation" here is a browser canvas, which is not available in this suite at all, so
the contract test D497 asks for has nowhere to run. That is worth an explicit OPEN rather
than a finding.

## What I verified

| gate | command | result |
|---|---|---|
| typecheck | `npx tsc -b` in `frontend/` | **exit 0**, 28.4 s, no output. Matches the author's claim. |
| chart suite | `npx vitest run src/features/chart` | **47 files / 1003 tests passed, exit 0**, 78.28 s. Matches the author's claim exactly. |
| arm predicates under 14 mutants | `node d555rev-4c81-arms.mjs` | table above; M1-M5 reproduce, Ma/Mb/Mc/Md survive |
| arm predicates under 8 more mutants | `node d555rev-4c81-arms2.mjs` | table in F4; N1/N4/N5/N6/N7 survive |
| ink coverage across tf and plot width | `node d555rev-4c81-raster3.mjs` | table in F2 |
| body-band census and empty columns | `node d555rev-4c81-raster2.mjs` | counterpoint 2 in F2 |

No bare `npm run build` was run at any point, per the standing rule about the
`frontend/dist` bind mount on the public TLS edge. No repo file was edited: this report is
the only file this review wrote inside the tree, and the four harnesses live in the
session scratchpad.

**State leakage (attack 2), cleared at every consumer rather than only the one the author
named.** Pass 3 leaves `strokeStyle = C.bg` and `lineWidth = 1`. Checked, in `draw()` order
after `:1405`:

| consumer | site | sets its own? |
|---|---|---|
| current-price line | `:1438-1465` | yes, and wrapped in `save`/`restore` -- the author's claim, confirmed |
| `drawLargeTrades` | `levelsOverlay.ts:309-333` | yes, `lineWidth = 2; strokeStyle = C.bg` before every stroke |
| registered overlays (all four) | `overlays/{drawings,largeTrades,pins,rollMarker}.ts` | yes, every one sets both before every stroke; `drawings.ts:126-172` also uses `save`/`restore` and `clip()` |
| flash ring | in the current-price block | inside the same `save`/`restore` |
| crosshair | `:1500-1547` | yes, and `:1505` says so: "Set, not inherited" |
| next frame's first stroke | `:1251-1252` | yes, `strokeStyle = C.line; lineWidth = 1` before the first grid stroke |
| the `else` line-chart branch | `:1406+` | yes, `strokeStyle = C.acc; lineWidth = 1.6` |

Also checked the reverse direction, which the author did not claim: nothing pass 1 or pass 3
reads is inherited from upstream. Both set `strokeStyle` and `lineWidth` before stroking,
and pass 1 calls `beginPath()` (see F6 for what happens if it does not).

**What I could not check.** No pixel gate: there is no real canvas in this suite, so every
rendering claim in F1, F2, F4 and F5 rests on the coverage model or on canvas mechanism
rather than on a screenshot diff. The F2 figures are the engine's own arithmetic in a
hard-edged rasteriser, labelled at the claim. Nothing in this review was run against the
running frontend. No mutant was applied to the repo, because the read-only rule forbids it;
every mutation result here is the arms' own predicates evaluated over a reconstructed call
stream, which is weaker evidence than an applied mutant and is labelled as such at each
claim. The reconstruction's validity rests on the baseline row reproducing the four bodies,
four wicks and two green arms that `0309161c` measured.

## Open questions

- **The `else` line-chart branch is not cased, and I cannot tell whether that is a decision
  or an omission.** `:1356-1357`'s D500 comment treats both branches as peers ("the gate is
  around BOTH branches, because the line chart's gradient fill covers the map as thoroughly
  as a candle body does"), and the same opaque heatmap sits behind a 1.6 px `C.acc` stroke.
  The D555 row scopes option A to the candle branch and gives no reason for excluding the
  other. The operator's report named candles, so this may be correctly out of scope --
  it is the request axis, which `trace-to-request` owns and I did not run.
- **Is F6's mutant visible in every frame, or only some?** The mechanism is sound (canvas
  `stroke()` never clears the path, so the last subpaths before `:1381` are still current),
  and `:1288-1291` guarantees at least one when `kstep < vn - 2`. What I did not establish
  is whether one of the four pre-price overlay calls at `:1347-1353` can leave the path
  empty on some inputs. It does not change the finding, only its blast radius.
- **The fake has no contract test, and there is nowhere to run one.** D497 asks for the same
  assertions against the fake and the real implementation. The real implementation is a
  browser canvas, absent from this suite by construction. Worth a recorded decision rather
  than leaving the rule silently unmet.
