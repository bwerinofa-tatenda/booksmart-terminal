# Chart gutter redesign - progress log

Design authority: `docs/chart-gutter-redesign-plan.md`. That document is the spec; this file is
only the resume state. Where the two disagree about what was ruled, the plan wins; where they
disagree about what has been done, this file wins.

Scheduled as tier 3 item 2 of `docs/implementation-order-2026-08-15.md:566-569`, between VP/DP
Phase A (closed) and VP/DP Phase B (blocked on this work widening `GUT`).

---

## STATUS

**STATUS:** IN PROGRESS. G1 and G2 are done; G3 is next.

**LAST UPDATED:** 2026-08-17.

**DONE:**

- `b63ec5c` G1 red. `bands.test.ts` fails to resolve `./bands`, which is the stated reason.
  Also corrects the plan's third wide-arm boundary from 1200 to 1184 (see DECIDED).
- `e83286b` G1 green. `bands.ts` with `PROFILE_MIN_W`, the `Bands` interface and
  `bands(W, hasProfile)`. 6 tests green, whole frontend suite 1415/1415 across 133 files,
  `npx tsc --noEmit` silent, eslint clean on both files. Mutation 12/12 killed, including the
  plan's two named ones (`>=` to `>`, and 105 to 100).
- `ae986a3` G2 red. 10 of 18 cases in `axes.test.ts` fail on the three exports not existing.
  Also corrects the plan's delete instruction and its false caller list (see DECIDED).
- `<G2 green sha>` G2 green. `LADDER`, `rowStep` and `priceRows` in `axes.ts`. 19 tests green,
  whole frontend suite 1426/1426 across 133 files, `npx tsc --noEmit` silent, eslint clean.
  Mutation 14 of 15 killed; the survivor is equivalent and is recorded in DECIDED.

**NEXT:** G3, plumbing the tick size from the hello payload to the engine. Seven edits, listed
as a table at plan `:605-613`. Red first, and the plan is specific about why: a setter that never
reaches the ladder fails silently, so write the `ChartEngine.test.ts` case that sets the tick to
0.10 and asserts the ladder never returns 0.25 BEFORE any of the plumbing. `0` means the tick is
not known yet and `rowStep` already handles it by using the unfiltered ladder. Mutation: drop the
`setTickSize` call from `ChartController.ts:115` and confirm a controller-level test fails.

**DECIDED:**

- **The four wide-arm boundaries are 1005, 1110, 1184, 1274 at W=1384, not the 1005, 1110, 1200,
  1274 the G1 work item lists.** The work item's third number is an arithmetic slip. The
  specification is the band table at plan §3.1, which is transcribed from the layout study's own
  grid template `cols: "1fr 105px 74px 90px 110px"` (`gutter-contention.html:1310`, `:1333`) and
  gives plot to 1005, profile 105 to 1110, axis 74 to 1184, resting 90 to 1274, labels 110 to
  1384. 1200 would put the resting band before the axis and make the axis 74 px wide starting at
  1200, which contradicts both the table and the study. `1200` appears exactly once in the whole
  plan, at `:558`; every other statement of the layout agrees with 1184. Coded to §3.1 and
  corrected in the plan at the same time.
- No G-number is a `Dnnn`. This plan's decisions are local (`GD1`-`GD14`) by the plan's own
  convention, so nothing here allocates in `docs/work-inventory.md`.
- **The narrow arm's collapsed `profileX0 === profileX1` sits at the PLOT'S RIGHT EDGE.** GD1
  states only that the two are equal when the band is inline and does not say where. The plot's
  right edge is the edge section 4.3 right-anchors the in-plot overlay against, and it makes
  `profileX1` mean the same thing on both arms: the edge the bars grow leftward from. Any other
  value would be a number with no consumer.
- **`PROFILE_W = 105` is a second copy of `profileBand.ts`'s `BAND_W`, deliberately.** G1's
  "no other file changes" forbids touching `profileBand.ts`, and the reconciliation gives that
  file to the VP/DP sprint outright. `bands.test.ts` asserts the two are equal, so a change to
  either without the other fails there rather than drifting. They stop being two copies at VP/DP
  V7, which is where `drawProfileBand` starts reading its rect from `bands()`.

- **G2 does NOT delete `yLabels` and `GRID_STEPS`; G4 and G5 do, each in the item that removes
  the last caller.** The work item says to delete both in G2 and to verify with
  `npx tsc --noEmit`, and those two instructions contradict each other: `ChartEngine.ts:21`
  imports both, `:400` calls `yLabels` inside `debugState()` and `:874` reads `GRID_STEPS` in
  the axis draw loop, so deleting them in G2 leaves the tree unable to compile until G5. That
  is the half-migrated state the "grow in layers" rule forbids, and "replace, do not accumulate"
  is satisfied either way, because nothing supersedes `yLabels` until G4 rewires `debugState` to
  `priceRows`. Trigger for the delete: G4 for `yLabels`, G5 for `GRID_STEPS`, in the same commit
  as the rewire. The plan is corrected in place.
- **The plan's unverified claim that `yLabels` and `GRID_STEPS` have no callers beyond
  `ChartEngine.ts:399` and `:871` is now MEASURED and it is FALSE.** `debugState().yLabels` is
  consumed by `ChartEngine.test.ts:142`, `GoldenChartPage.tsx:20`,
  `scripts/headless-golden.mjs:99-100` and `src/test/fixtures/mockup-golden.json:1679`, and
  `scripts/gen-golden-fixture.mjs:152-153` carries its own hand-written copy of the same
  seven-label formula. That last one is the one that will bite: G10 regenerates the fixture with
  that script, so unless the script moves to `priceRows` too, G10 regenerates a fixture that
  still describes the six-interval axis and the gate passes on the wrong answer.

- **G2's floor comparison needed a test the work item did not list.** The item expects the
  `>=` to `>` mutation to be caught by the row-floor sweep, and it is not: a coarser step still
  clears the floor, so the sweep passes either way. It takes a case whose threshold lands
  exactly on a candidate, which the sweep's integer ranges never produce. Two were added,
  `rowStep(12.5, 800, 0.25, 16)` and `rowStep(97, 776, 0.25, 16)`, both exact in floating point.
- **One G2 mutant survives and it is equivalent, not a hole.** Accumulating `p += step` instead
  of indexing `k * step` cannot be told apart at the row counts `rowStep` produces: measured
  across the whole ladder over 60 rows, the two forms differ by at most 8.7e-11, which is under
  a displayed decimal. The docstring claimed accumulation "drifts" and has been corrected to say
  why the indexed form is used, which is that it is the direct expression of absolute anchoring.
  No test is invented for a difference nothing can observe.

**OPEN:**

- Nothing blocking G3.

---

## Item ledger

| Item | State | Commit | Note |
|---|---|---|---|
| G1 Band geometry module | DONE | `b63ec5c` red, green below | 12/12 mutants killed |
| G2 Tick-legal price ladder | DONE | `ae986a3` red, green below | 14/15; the survivor is equivalent |
| G3 Plumb the tick size | not started | - | |
| G4-G9 | not started | - | each leaves the golden gate red by design |
| G10 Regenerate the golden fixture | not started | - | closes the gate G4-G9 leave red |
| G11 Re-centre the control row | not started | - | |
| G12 | DELETED | - | tombstone; `profileBand.ts` is the VP/DP sprint's |
| G13 Dash VAH, POC and VAL | not started | - | inherits G12's three-level field |
| G14 Full-gate close | not started | - | |

## Baseline

The frontend suite was green at 1409 passing across 132 files immediately before this work started,
measured at the close of VP/DP Phase A (`2d588eb`). That is the number a red suite is compared
against, per the plan's risk 1 and the STOP condition in `AGENTS.md`. The plan's own recorded
baseline of "5,185 passing and 27 skipped" is the PYTHON suite's number and does not apply to
`npm run test`.
