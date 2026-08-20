# Chart bar axis - markers sit one bar left of their candle

STATUS: IN PROGRESS
LAST UPDATED: 2026-08-20, step 1 (plan written)
DONE:
- Diagnosis measured and written: `docs/chart-marker-bar-axis-diagnosis-2026-08-20.md` (uncommitted)
NEXT: write the red tests (step 2 below) in `frontend/src/features/chart/barAxis.test.ts`, run
`cd frontend && npx vitest run src/features/chart/barAxis.test.ts`, confirm they fail for the stated
reason, commit the red state on its own.
DECIDED:
- Fix A (frontend) is applied now. Fix B (re-base stored bars) is NOT applied - it is a production
  data re-base on the live trading path and is the operator's call. Recorded as the removal trigger.
- Fix A is implemented as ONE conversion at ingest, not as a patch to the marker snap. Reasoning in
  section 2 below.
- Server-facing accessors (`oldestRawEpoch`, `newestRawEpoch`) stay on the WIRE axis, so paging
  cursors and the overlay hydration window are untouched.
OPEN:
- Whether Fix B is ever taken. Not blocking.

---

## 1. What is being fixed

`minute_bars.timestamp` is the bar's CLOSING edge: the bar labelled `12:38` covers `[12:37, 12:38)`.
Every timestamp anything else produces is on the OPENING edge. The chart draws candles on the wire
axis and anchors markers with `visibleIndexForTs`, which is written for an opening-edge axis, so
every marker lands one slot left of its own candle.

Full measurement record, including the 13.9M-print containment test across all three products:
`docs/chart-marker-bar-axis-diagnosis-2026-08-20.md`.

## 2. Why the fix is at ingest and not at the snap

The diagnosis proposed patching `visibleIndexForTs` to closing-edge semantics. That is wrong on its
own, and working through the call sites is what showed it:

- `ChartController.applyToBuffer:597` buckets a live tick to `floor(ts/60)*60`, the OPENING edge. So
  the chart's own buffer already mixes the two conventions, and the seam moves forward in real time.
  A snap patched for the closing edge would be correct on the history portion and newly wrong on the
  live-appended portion.
- `aggregateBars:94` buckets by `floor(time/tf)*tf` and stamps the bucket START, which is opening-edge
  reasoning. On 5M the patched snap would miss by up to a full bucket.
- The two trade sources cannot both be served by one comparison on a closing-edge axis: `backfill_vp`
  prints are stamped exactly at the interval start and need `>`, while a real trade needs `>=`.

Every one of those is already correct for an OPENING-edge axis. So convert once, where the wire
enters the chart, and the whole existing frontend becomes right with no further change. The axis
stamps under the candles also become correct, which they are not today.

## 3. Steps

1. Plan written. -> verify: this file exists.
2. RED. Tests in `frontend/src/features/chart/barAxis.test.ts` using the real GCZ6 rows for
   2026-08-19 12:31-12:39Z from the diagnosis. -> verify: `npx vitest run` shows them failing
   because the marker anchors to the bar before the containing one. Commit red alone.
3. GREEN. `BAR_WIRE_STAMP_OFFSET_S` + `normalizeMinuteBarRows` in `aggregate.ts`; use it in
   `useChartHistory`, `useChartLocate`, `useStructureLive`; keep `oldestRawEpoch`/`newestRawEpoch` on
   the wire axis. -> verify: the step-2 tests pass.
4. MUTATE (`pin-the-defect`). Revert each guard one at a time, confirm the new tests are what fail.
5. VERIFY. `npx tsc -b`, `npx vitest run`, `python -m ruff check src scripts tests`. Output shown.
   NEVER `npm run build` - `frontend/dist` is bind-mounted into the live caddy container.
6. RECORD. `Dnnn` row in `docs/work-inventory.md` carrying the ruled-out causes and Fix B as the
   removal trigger.

## 4. Out of scope, deliberately

- Fix B (re-base `minute_bars` to the opening edge at `feeds/bars/feed.py:149` and
  `backfill/orchestrator.py:584`, drop the subtraction at `:1216`, migrate the rows). Operator call.
- The backend wire format is unchanged. Every non-chart consumer of `minute_bars` keeps today's axis.
