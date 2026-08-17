# Chart gutter redesign - progress log

Design authority: `docs/chart-gutter-redesign-plan.md`. That document is the spec; this file is
only the resume state. Where the two disagree about what was ruled, the plan wins; where they
disagree about what has been done, this file wins.

Scheduled as tier 3 item 2 of `docs/implementation-order-2026-08-15.md:566-569`, between VP/DP
Phase A (closed) and VP/DP Phase B (blocked on this work widening `GUT`).

---

## STATUS

**STATUS:** IN PROGRESS. G1 started.

**LAST UPDATED:** 2026-08-17.

**DONE:**

- (nothing committed yet)

**NEXT:** Write the red test file `frontend/src/features/chart/engine/bands.test.ts` for G1 and
commit it alone, then write `bands.ts` to turn it green. Run with
`cd frontend && npm run test -- --run src/features/chart/engine/bands.test.ts`.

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

**OPEN:**

- Nothing blocking G1.

---

## Item ledger

| Item | State | Commit | Note |
|---|---|---|---|
| G1 Band geometry module | IN PROGRESS | - | red test first |
| G2 Tick-legal price ladder | not started | - | deletes `yLabels` + `GRID_STEPS` |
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
