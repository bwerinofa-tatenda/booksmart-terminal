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

- **STATUS**: IN PROGRESS. Step 3 of 4 done, the profile-rebin red commit.
- **LAST UPDATED**: 2026-09-04, at the profile red commit.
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
  - `<this commit>` test(chart): pin the volume profile re-bin (red). 10 failed of 33
    in `profileBand.test.ts`: eight on `(0 , rebinVp) is not a function`, one on the
    POC row (`['mid','mid']` where the merged bin holding the POC must read `ink`),
    one on the factor (`expected ... to have a length of 3 but got 6`). `npx tsc -b`
    fails on the red for the same missing export, which is the red state.
- **NEXT**: make the profile red green. Edit
  `frontend/src/features/chart/engine/profileBand.ts`: add `rebinVp` per plan §3.6,
  change `:221` to `const isPoc = poc !== null && Math.abs(bin.price - poc) <= binSize
  / 2`, and in `drawProfileBand` derive
  `const factor = binTicksFor(Math.abs(px2y(lo) - px2y(lo + spec.binSize)), MIN_ROW_PX)`
  then pass the re-binned `bins` and `binSize` into `profileBandLayout`. Then
  `cd frontend; npx vitest run src/features/chart/engine/profileBand.test.ts`, the
  mutation pass, and the full gates.
- **DECIDED**
  - The resting bar is drawn at the bin CENTRE while `src.px` stays the size-weighted
    mean the hover reads. A row that moved with where the size happened to sit would
    not tile the column, and the hover still wants the real price.
  - `visibleMax` runs over the MERGED list, so the relative scale is set by the largest
    merged wall rather than by the largest single level inside one.
  - `RestingBandInput.tickSize` and `.binTicks` are REQUIRED, not optional. WP-A took
    the same call on `DrawContext.tickSize`; an optional field would let a caller skip
    the bin silently.
  - The two modules are at `features/chart/engine/`, not `features/chart/overlays/` as
    the dispatch prompt wrote them. §5 of the plan has the right path.
  - Where the plan's folded-in code disagrees with the real file, the real file wins on
    names and shapes and the plan wins on behaviour. Deviations are listed below.
  - The rebin stays inside the two band modules at draw time, so no locked file is
    touched. Confirmed reachable: `DrawContext.tickSize` is already required and
    populated, and the profile factor needs no tick at all (see Deviation 2).
- **OPEN**
  - Nothing.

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
