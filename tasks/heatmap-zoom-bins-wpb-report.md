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

- **STATUS**: IN PROGRESS. Step 1 of 4, the resting-merge red commit.
- **LAST UPDATED**: 2026-09-04, at the resting red commit.
- **DONE**
  - Baseline at `79f66be1` measured before any edit: `npx tsc -b` exit 0,
    `npx vitest run` 193 files / 2549 tests passed. So a later red is this package's.
  - `<this commit>` test(chart): pin the resting band price bins (red).
- **NEXT**: make the resting red green. Edit
  `frontend/src/features/chart/engine/restingBand.ts`: add `mergeRestingLevels`, add
  `tickSize` and `binTicks` to `RestingBandInput`, merge at the top of
  `restingBandLayout`, draw the bar at `binCentrePrice` when `binTicks > 1`, and derive
  `binTicks = binTicksFor(pxPerTickOf(px2y, lo, dc.tickSize), REST_MIN_ROW_PX)` in
  `drawRestingBand`. Then
  `cd frontend; npx vitest run src/features/chart/engine/restingBand.test.ts`.
- **DECIDED**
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
