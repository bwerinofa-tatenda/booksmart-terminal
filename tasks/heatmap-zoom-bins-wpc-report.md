# WP-C report: overlay row renames and the liquidity zone removal (2026-09-04)

**STATUS:** COMPLETE. Four commits in, mutation pass done and clean, gates run.
**LAST UPDATED:** 2026-09-04
**DONE:**
- `71038e80` test(chart): pin that liquidity zones compose nothing. Three failing
  arms, measured: `composeKeyLevels` composes a line from a `LIQUIDITY_KEY_LEVEL`
  input (two arms), and `withOverlayDefaults` keeps `showLiquidity` /
  `labelLiquidity` on the coerced gear (one arm).
- `d0ad6458` fix(chart): rename the key levels and resting orders rows.
- `f0c02e11` feat(chart): stop composing liquidity zone lines. Turns all three
  red arms green; 8 files, 62 insertions and 555 deletions.
- the comment-orphan fix and this report, shipping together as the fourth commit.
  Sha in the final reply.
**NEXT:** nothing. WP-C is closed. A cold reader resuming here has no step left to
run; re-verify with `cd frontend; npx vitest run src/features/chart/OverlayPopover.test.tsx
src/store/overlaySettings.test.ts src/features/chart/overlays/keyLevels.test.ts
src/features/chart/overlays/draw.test.ts`, which must report 235 passed.
**DECIDED:**
- The red arms assert at the seam the user observes: the composed `lines` array
  from `composeKeyLevels`, and the coerced gear object from `withOverlayDefaults`.
- `KeyLevelsInput.firstSeen` and `KeyLevelsInput.samples` STAY on the interface.
  Removing them would force an edit to `overlays/compose.ts` and
  `useOverlayData.ts`, neither of which this package owns.
- `docs/work-inventory.md` is NOT edited here. The DE-42 closure is a later
  package's, to avoid a shared-file race with WP-A's D-row append.
- `l.alpha ??` STAYS in the `kl` branch of `levelsOverlay.ts`. It is the same
  read the `gex`, `zg` and `hist` branches make of a shared optional field on
  `LevelLine`, and `engine/types.ts` is not this package's. Only the two things
  the scope named, the heatline and the 2 px stroke, are removed.
- `LevelLine.heat` at `engine/types.ts:102-105` is now produced by nothing and
  read by nothing. It is an orphan this package created and it is left in place,
  for the same reason as the line above: `engine/types.ts` is not owned, and the
  concurrency rule forbids editing a file this package was not given.
- Two `keyLevels.test.ts` arms were REWRITTEN rather than deleted, because the
  behaviour they pin survives and only their liquidity fixture did not: the
  nearest-in-range COB suffix (now a POC and a VAH two ticks apart) and the
  structural chip suppression. Both survived as killers, M2 and M3 below.
**OPEN:** two files outside this package still carry the old row label:
`frontend/src/app/sections.ts:30` (a CHART section chip list) and
`frontend/src/components/KitchenSink.tsx:220,224` (the component gallery).
Neither is owned by WP-C, so both are left as they are and reported.

---

## Scope

Plan: `tasks/heatmap-zoom-bins-2026-09-04.md`, section 3.7, work package WP-C.

1. Rename the two overlay rows: `Key levels + descriptions` to `Key Levels`;
   `High resting orders (COB)` to `Resting orders`, and its gear title
   `HIGH RESTING ORDERS` to `RESTING ORDERS`.
2. Remove the liquidity zone lines and the two gear fields (`showLiquidity`,
   `labelLiquidity`) end to end.

## Commits

| # | Sha | Subject |
|---|-----|---------|
| 1 | `71038e80` | test(chart): pin that liquidity zones compose nothing |
| 2 | `d0ad6458` | fix(chart): rename the key levels and resting orders rows |
| 3 | `f0c02e11` | feat(chart): stop composing liquidity zone lines |
| 4 | this one | fix(chart): drop a comment orphaned by the zone removal |

Commit 1 is the red state, committed alone so it is readable in history. Commit 2
is the rename, which is copy and carries no behaviour to pin. Commit 3 is the
deletion that turns commit 1 green. The store deletion and the popover checkbox
deletion had to land in ONE commit, because `OverlayPopover.tsx` reads both gear
fields and neither half type-checks without the other.

## Deleted tests

`frontend/src/features/chart/overlays/keyLevels.test.ts`

- no composed line carries both `va` and `heat`
- suppresses the liquidity chip while the structural chip in the same run survives
- the whole describe `liquidity zones`, 6 arms: the %-only desc and role class,
  the resting-size suffix, the null/absent `avg_volume` label, the contested
  class, the far 0% zone at every density, and density `all` showing every zone
- thinned liquidity zones drop before COB merge/naked annotation
- the whole describe `liquidity min-gap thinning`, 5 arms: the $2-spaced cluster,
  the nearer-zone conflict, minimal against clustered, the null-anchor median
  gap, and structural lines never being thinned
- liquidity: firstSeen anchors the line; brightness scales with resting size
- the whole describe `liquidity heatline`, 2 arms
- the whole describe `liquidity stroke width`, 1 arm

`frontend/src/features/chart/overlays/draw.test.ts`

- heatline draws step segments with per-sample alphas
- LevelLine.w flows to the stroke width
- pushes ONE band for a heatline, which draws as many segments

`draw.test.ts` is the de-facto test for `engine/levelsOverlay.ts`; there is no
`levelsOverlay.test.ts` on this tree.

## Mutation pass

Applied one at a time, each reverted before the next. Mutants are placed at the
seam the tests observe rather than at the line a test names: the composed `lines`
array out of `composeKeyLevels`, and the coerced gear object out of
`withOverlayDefaults`.

| # | File | Mutant | Killer | Result |
|---|------|--------|--------|--------|
| M1 | `keyLevels.ts` | re-push every `input.keyLevels` zone as a draft before the COB merge | both arms of `liquidity zones are not composed (DE-42)` | KILLED |
| M2 | `keyLevels.ts` | `...(gear.labelStructural ? {} : { chip: false })` becomes `...(true ? {} : { chip: false })` | `labelStructural=false suppresses every structural chip` | KILLED |
| M3 | `keyLevels.ts` | `if (dist <= eps && dist < bestDist)` becomes `if (dist <= eps)` | `the NEAREST level in range takes the suffix, not the last one found` | KILLED |
| M4 | `overlaySettings.ts` | re-add `showLiquidity: bool(...)` to the coercion | 4 arms, including `drops the two retired liquidity-zone fields from a persisted gear (DE-42)` | KILLED |
| M5 | `overlaySettings.ts` | `labelStructural: bool(kl.labelStructural, d.keyLevelsGear.labelStructural)` becomes `labelStructural: true` | `keeps a stored choice and coerces a non-boolean back to the default` and `is NOT swept into the defaultsRev re-base` | KILLED |

M2 and M3 are the two arms that were rewritten rather than deleted. Both still
kill, which is the evidence that the rewrite preserved the sensitivity the
original liquidity fixture happened to carry.

`git status --porcelain` after the pass shows no modification to any file this
package owns, so no mutant survives on disk.

## Gates

`npx tsc -b` from `frontend/` exits 2. Every one of the 21 errors is in a file
WP-C does not own and did not touch:

```
src/features/heatmap/engine/engineBins.test.ts(79,19): error TS2339: Property 'binTicks' does not exist on type 'HeatmapEngine'.
... 18 further errors, all engineBins.test.ts ...
src/features/heatmap/engine/palettes.test.ts(2,10): error TS2305: Module '"./palettes"' has no exported member 'DEFAULT_STYLE'.
src/features/heatmap/engine/palettes.test.ts(2,50): error TS2305: Module '"./palettes"' has no exported member 'styleUniforms'.
EXIT=2
```

Both are WP-A's red tests, committed ahead of the implementation they pin, which
is the red-before-green shape this project requires. No WP-C file appears.

`npx vitest run` from `frontend/`:

```
 Test Files  3 failed | 189 passed (192)
      Tests  19 failed | 2488 passed (2507)
```

The three failing files are `src/features/heatmap/engine/engineBins.test.ts`
(WP-A, in flight) and `src/services/mock/fixtures/regimeCoherence.test.ts` plus
`src/types/guards.test.ts` (the other session's uncommitted COB work under
`features/flow/`, `types/` and `services/mock/`). None is owned here.

The four owned files, run alone:

```
 ✓ src/store/overlaySettings.test.ts (33 tests) 31ms
 ✓ src/features/chart/overlays/keyLevels.test.ts (21 tests) 12ms
 ✓ src/features/chart/overlays/draw.test.ts (158 tests) 72ms
 ✓ src/features/chart/OverlayPopover.test.tsx (23 tests) 620ms

 Test Files  4 passed (4)
      Tests  235 passed (235)
EXIT=0
```

`npm run build` was never run. `frontend/dist` is bind-mounted into the live
caddy container, so a bare build is a deploy.

## COB in-plot lines

`engine/levelsOverlay.ts` draws NO in-plot COB level lines and holds no COB code
at all: the file's own comment records that the resting-order blocks moved to the
ruled resting column, and `composeKeyLevels` now emits only the ` +RESTING`
descriptor suffix on a structural level. Nothing was removed on this point.
