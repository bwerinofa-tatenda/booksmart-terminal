# WP-B progress log: resting bars and profile rows bin by zoom

Plan: `tasks/heatmap-zoom-bins-2026-09-04.md` (§3.5 resting merge, §3.6 profile rebin,
§5 "WP-B"). Base commit `79f66be1` (WP-A closed at `fc0c8e55`, logged at `79f66be1`).

Files owned: `frontend/src/features/chart/engine/restingBand.ts` and its test,
`frontend/src/features/chart/engine/profileBand.ts` and its test, plus
`frontend/src/features/chart/engine/priceBins.ts` and its test if one more pure helper
turns out to be needed. Nothing else. A Sonnet agent holds `engine/types.ts`,
`overlays/compose.ts`, `overlays/keyLevels.ts`, `useOverlayData.ts`, `app/sections.ts`,
`components/KitchenSink.tsx`, `OverlayPopover.tsx`, `docs/work-inventory.md` and
`features/heatmap/` concurrently; a gate failure inside one of those is waited out and
re-run, never fixed here.

## STATUS

- **STATUS**: DONE. All four commits landed and both gates are green.
- **LAST UPDATED**: 2026-09-04, at the profile green commit.
- **DONE**
  - Baseline at `79f66be1` measured before any edit: `npx tsc -b` exit 0,
    `npx vitest run` 193 files / 2549 tests passed. So a later red is this package's.
  - `87fc07b5` test(chart): pin the resting band price bins (red). Failed on
    `(0 , mergeRestingLevels) is not a function` six times, plus three behaviour
    failures at `restingBand.test.ts:371` and `:471`.
  - `a45fe8f0` feat(chart): merge resting levels that share a bin (green).
    `npx tsc -b` exit 0, `npx vitest run` 193 files / 2562 tests passed. Nine mutants
    applied at the seam, all nine killed; the first survived and was fixed by a new
    arm rather than by a code change (see the mutation table below).
  - `50a21f08` test(chart): pin the volume profile re-bin (red). 10 failed of 33
    in `profileBand.test.ts`: eight on `(0 , rebinVp) is not a function`, one on the
    POC row (`['mid','mid']` where the merged bin holding the POC must read `ink`),
    one on the factor (`expected ... to have a length of 3 but got 6`). `npx tsc -b`
    fails on the red for the same missing export, which is the red state.
  - `c066a00e` feat(chart): re-bin the volume profile by zoom (green).
    `npx tsc -b` exit 0, `npx vitest run` 193 files / 2575 tests passed. Twelve mutants
    across the two behaviours; two survived and both were fixed by strengthening an
    assertion, one was killed by `tsc` alone.
- **NEXT**: nothing in WP-B. The package is closed. To re-check it from cold:
  `cd frontend; npx tsc -b; npx vitest run`.
- **DECIDED**
  - The resting bar is drawn at the bin CENTRE while `src.px` stays the size-weighted
    mean the hover reads. A row that moved with where the size happened to sit would
    not tile the column, and the hover still wants the real price.
  - `visibleMax` runs over the MERGED list, so the relative scale is set by the largest
    merged wall rather than by the largest single level inside one.
  - `RestingBandInput.tickSize` and `.binTicks` are REQUIRED, not optional. WP-A took
    the same call on `DrawContext.tickSize`; an optional field would let a caller skip
    the bin silently.
  - The profile factor is measured in pixels per HOUSE BIN off `px2y` directly, not as
    pixels per tick times bins per tick. Same number for a linear scale, and the tick
    size never enters, so the field that reads 0 until the HELLO facts land cannot
    divide anything (Deviation 3).
  - `rebinVp` sorts its output ascending by price. `mergeRestingLevels` deliberately
    does NOT: a resting bar prints its size beside it and a re-ordering reshuffles what
    the trader reads between frames, while a VpBin list carries an ascending invariant
    that the Map's insertion order would break.
  - `rebinVp` guards `binSize > 0` as well as `factor <= 1`. `VpBandSpec.binSize` is
    documented as `cluster_ticks * tick_size`, so it inherits the same not-yet-landed
    problem, and a 0 there would divide every bin to the same group.
  - The two modules are at `features/chart/engine/`, not `features/chart/overlays/` as
    the dispatch prompt wrote them. §5 of the plan has the right path.
  - Where the plan's folded-in code disagrees with the real file, the real file wins on
    names and shapes and the plan wins on behaviour. Deviations are listed below.
  - The rebin stays inside the two band modules at draw time, so no locked file is
    touched. Confirmed reachable: `DrawContext.tickSize` is already required and
    populated, and the profile factor needs no tick at all (see Deviation 2).
- **OPEN**
  - Nothing in WP-B. Two observations outside it are at the end of this file.

## Close: the gates, verbatim

```
$ cd frontend; npx tsc -b
tsc -b exit: 0

$ cd frontend; npx vitest run
 Test Files  193 passed (193)
      Tests  2575 passed (2575)
   Duration  116.60s
```

`npm run build` was never run: `frontend/dist` is bind-mounted into the running caddy
container and served to the public TLS edge, so a bare build is a deploy.

## Noticed outside WP-B, acted on by nobody here

- `frontend/src/features/chart/engine/ChartEngine.ts` holds `private tickSize = 0` and
  only fills it from the HELLO facts. Every resting bar therefore draws unbinned until
  those land, which is the documented fallback and not a defect, but it does mean the
  bin is inert on a cold pane for as long as the facts take. WP-A recorded the same
  field; nothing here changes it.
- `binTicksFor` is a `ceil` on a ratio, so it is knife-edge at exactly `minPx` pixels per
  row. Both answers are correct one ULP either side and no real scale lands there, so it
  is left alone; it is recorded because it cost this package one test arm (Deviation 2).

## Deviations from the plan

Filled in as they are taken; see the close for the settled list.

1. **The modules live under `engine/`.** The dispatch prompt names
   `overlays/restingBand.ts` and `overlays/profileBand.ts`; both are at
   `features/chart/engine/`. §5 of the plan agrees with the filesystem.
2. **The zoom-in draw arm moved off the threshold, from 10 px per tick to 20.** It was
   written at exactly `REST_MIN_ROW_PX`, and `(2651 - 2649.1) * 100` is
   `190.00000000000003`, so `pxPerTick` read `9.99999999999997` and
   `ceil(10 / pxPerTick)` returned 2 instead of 1. The arm exists to pin the zoom-in
   identity, so sitting on the knife edge made it measure float noise. The threshold
   itself is not a defect: one ULP either side of it, both answers are correct, and no
   real scale lands on it exactly.
3. **The profile factor is measured per HOUSE BIN, not as pixels per tick times bins per
   tick.** Plan §3.6 writes `binTicksFor(pxPerTickOf(px2y, lo, dc.tickSize) *
   (spec.binSize / dc.tickSize), MIN_ROW_PX)`. The implementation is
   `binTicksFor(Math.abs(px2y(lo) - px2y(lo + spec.binSize)), MIN_ROW_PX)`. Identical for
   a linear `px2y`, since the tick size cancels, and it removes the only division by
   `dc.tickSize` in the profile path, which reads 0 until the HELLO facts land.
4. **One red assertion was wrong and was corrected in the green commit.** The grid-offset
   arm in `50a21f08` asserted `(price * 4) % 2` close to 1, which is arithmetic no correct
   implementation satisfies: the merged centres are 2648.5 and 2649.5. It is now an
   assertion on the prices themselves, which is both correct and stronger. The arm was red
   in `50a21f08` for the right reason, `rebinVp` not existing, but the corrected assertion
   never sat in a red commit of its own. Mutant P1 is what covers it: dropping the offset
   fails this arm and nothing else.

## Mutation pass: the resting merge

Applied at the seam a user observes (the merged level list, and the bars the layout
returns), not at the line each test names. Each mutant was applied, run, then reverted
by hand; `git checkout` is not used on this tree.

| # | Mutant | Result |
|---|---|---|
| 1 | `binIndex(Math.round(px / tickSize))` to `binIndex(px / tickSize)` | SURVIVED, then killed |
| 2 | merged price always the bin centre, never size-weighted | killed, 3 arms |
| 3 | `binTicks <= 1` to `binTicks < 1` | killed, 2 arms |
| 4 | the `tickSize > 0` fallback removed | killed, 1 arm |
| 5 | `REST_MIN_ROW_PX` to `4`, the heatmap row | killed, 1 arm |
| 6 | bar drawn at the weighted price, not the bin centre | killed, 2 arms |
| 7 | `visibleMax` over the unmerged list | killed, 1 arm |
| 8 | `weighted += px * size` to `weighted += px` | killed, 5 arms |
| 9 | bins emitted in price order, not feed order | killed, 1 arm |

**Mutant 1 is the finding.** `2650 / 0.1` is `26500.000000000004`, above the integer, so
the original arms could not tell the rounded index from the raw one. 332 prices in the
2600 to 2700 gold band divide SHORT instead: `2651.2 / 0.1` is `26511.999999999996`,
which floors into bin 6627 while the level is on tick 26512, in bin 6628 with the
neighbour it should merge with. The code was right and the test could not see it, so the
fix is a new arm rather than a code change. Measured across 1000 to 5000 at ticks 0.1 and
0.25: 9,475 prices flip a bin without the rounding.

## Mutation pass: the profile re-bin

| # | Mutant | Result |
|---|---|---|
| P1 | grid offset dropped from the merged centre | killed, 1 arm |
| P2 | merged price at the group FLOOR, not its centre | killed, 5 arms |
| P3 | groups anchored on the first bin in the list | killed, 6 arms |
| P4 | `factor <= 1` to `factor < 1` | SURVIVED, then killed |
| P5 | POC back to `bin.price === poc` | killed, 1 arm |
| P6 | containment widened to a whole bin, not a half | killed, 5 arms |
| P7 | the `poc !== null` guard dropped | survived at runtime, killed by `tsc` |
| P8 | `MIN_ROW_PX` to 1 | killed, 1 arm |
| P9 | pixels measured per price POINT, not per house bin | killed, 1 arm |
| P10 | merged bins passed with the HOUSE `binSize` | SURVIVED, then killed |
| P11 | delta not summed over the group | killed, 1 arm |
| P12 | ascending sort dropped | killed, 1 arm |

**P4 and P10 are the two findings, and both were test defects rather than code defects.**

**P4.** At factor 1 the merge path is semantically the identity, so the guard looked
redundant. It is not: the path rebuilds each price as `g * binSize + off`, and that round
trip drifts **3,200 of 10,000** gold prices by about `4.5e-13`, which is enough to move a
bin across a POC containment or a cull edge. The arm now asserts the caller gets its own
bin OBJECTS back, which is the exact claim and mirrors the resting band's identity arm.

**P7 is genuinely unkillable at runtime here, which is why it is recorded rather than
chased.** `bin.price - null` is `bin.price - 0`, and no futures price is within half a bin
of zero, so the guard changes no drawn pixel. Writing the mutant at all needs an
`as number` cast; without it `npx tsc -b` answers `TS18047: 'poc' is possibly 'null'` at
`profileBand.ts:260`. The type checker is a gate in this package, so the guard is pinned,
just not by a test.

**P10 is the one worth reading, because it is a real defect the arms could not see.**
Passing merged bins with the house `binSize` still places every row at the merged centre,
so the row COUNT and the row SPACING both stay correct and the original arm passed. What
breaks is the row itself: each row is drawn at a third of the extent it covers, so it
collapses to the 1 px floor and the band goes back to reading as noise, and the POC
containment is evaluated on the narrow width so a POC that is not a merged centre finds no
row at all. The arm now asserts that a row fills more than half its own pitch and that
exactly one row is drawn taller than the others, and the draw fixture's POC moved to
2650.5, a house price no merged centre equals.
