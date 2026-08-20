# Chart bar axis - markers sit one bar left of their candle

STATUS: DONE - both phases closed, and SUPERSEDED: Fix A is out of the tree
LAST UPDATED: 2026-08-20, after Fix B commit 6

SUPERSEDED by D303 (`tasks/fix-b-bar-axis-rebase-2026-08-20.md`), which is this work's own recorded
removal trigger and fired the same day. Migration `0037` re-bases the stored rows onto the opening
edge, so the conversion this task added at the frontend ingest boundary became a shift in the wrong
direction and was deleted whole in `0a7d944`. Nothing below is live code any more. It is kept
because the measurements and the mutation results are what Fix B was built on, and because one
number carried straight across: the live session's Δ reads **65** under both fixes, for the same
reason in each - the stub must not serve a bar for the minute now in progress.
PHASE 2 DONE:
- `0f10b3b` step 1, red. Both new tests fail for the predicted reason: ASIA reads 518/1419
  against its own minutes' 419/420, and the prior page asks `endS` rather than `endS + 60`.
- `5d64f3b` step 2, green. The restamp in `parseBars`, `toWireBarEpoch` on the prior cursor,
  a comment pinning the day cursor as a wall clock, and `dayBarsStub` moved onto the wire axis.
  One existing assertion moved with it and the move is a correction: the live session now reads
  65 rather than 66, because the old opening-edge stub served a row for the IN-PROGRESS minute,
  which no server holds.
- step 3, mutate. Four mutants applied and all four killed, against a baseline of 21 passing:
  the `parseBars` restamp to identity (2 failed), its sign flipped (2 failed), the prior cursor
  back to `win.endS` (1 failed), the day cursor to `nowS + 120` (2 failed). File restored
  byte-identical afterwards.
- `c7726b5` step 4, gate. `viz/booksmart-atlas.html` excluded by exact path; the gate prints
  CLEAN, and the control holds - a probe `client/` line added to `viz/verify.mjs` beside it
  still FAILS the gate, so the exclusion is one file and not the directory.
- step 5, verify, and record. `npx tsc -b` clean, eslint clean on all three changed files,
  `npx vitest run` 1549 of 1549 across 138 files (up 2, the two new ones), `ruff` clean,
  `PYTHONPATH=src python -m pytest tests -q` green. D292 extended with the whole of phase 2.
PHASE 2 NEXT: nothing. Closed.

⚠️ **The D292 extension is committed inside `cfcd2d5`, which is the OTHER session's commit.** It
was written into the working tree and swallowed before this session could commit it path-scoped;
the text is intact and identical in HEAD and in the tree, verified phrase by phrase. Nothing is
lost and nothing is being rewritten, because rewriting a shared tree's history to reattribute one
line is worse than the mis-attribution. It is recorded here because a later reader looking for
D292's phase 2 in this task's own commits will not find it.

Phase 1 (steps 1 to 6 below) is CLOSED and recorded as D292. Phase 2 exists because a
completeness sweep of the fix found a FOURTH `get_bars` consumer that phase 1 missed, and a
build gate that has been red since `d56219a`. Its steps are at section 5.
DONE:
- `a302b96` step 1. Diagnosis, plan and the `.gitignore` negation.
- `18f6ace` step 2. `frontend/src/features/chart/barAxis.test.ts`, 5 of 6 failing. The seam
  `normalizeMinuteBarRows` is added in the same commit as a behaviour-preserving alias of
  `normalizeBarRows`, so the red is an assertion about the defect and not a missing export.
- `fc13a33` steps 3 to 5. The shift, the three ingest sites, the `toWireBarEpoch` cursor
  inverse, two new pinning tests, seven mutations killed. `npx tsc -b` clean, eslint clean on
  every changed file, 1547 frontend tests pass, 6004 Python tests pass.
- `01291ee` step 6. **D292** in `docs/work-inventory.md`, carrying the four ruled-out causes,
  the two reversed calls, the tautology the mutation pass caught, and Fix B as the removal
  trigger. The diagnosis doc's status line is corrected in the same commit.
NEXT: nothing. The task is closed. If Fix B is ever taken, D292 is its entry point and the two
seams to delete are `BAR_WIRE_STAMP_OFFSET_S` and `toWireBarEpoch` in
`frontend/src/features/chart/aggregate.ts`. After phase 2 they have SIX call sites, not four:
the three chart ingest sites, the two `get_bars` cursors, and the restamp inside
`sessionCvdHistory.parseBars`. `rg "BAR_WIRE_STAMP_OFFSET_S|toWireBarEpoch" frontend/src` is the
list; Fix B deletes all of them together with `history_api.py:1119`.
DECIDED:
- `parseBars` keeps its own loop rather than being routed through `normalizeMinuteBarRows`. Its
  row shape drops high/low and keeps `volume` nullable on purpose, so a bar missing its volume
  voids the sum without costing the row its Δ. Sharing the chart normaliser would have changed
  that documented behaviour to buy one line.
- The day cursor at `sessionCvdHistory:286` stays the literal `nowS + 60` and is NOT wrapped in
  `toWireBarEpoch`. It is a wall clock, not a bar epoch, and it already clears the newest stored
  bar; converting it would ask for a minute that does not exist. A guard pins the literal, so the
  next reader's instinct to make it consistent fails a test rather than shipping.
- `services/mock/bars.ts` is CORRECT and is not touched. Measured, not read: its newest bar is
  stamped `floor(now/60)*60`, which is what a closing-edge server returns for the last COMPLETED
  minute, and `getLargeTrades` stamps marks on the wall clock independently of the bar series.
- `history_api.py:1119` is handed to Fix B rather than fixed here. Reasoning at section 5.4.
- `overlays/format.test.ts:51-64` is CORRECT as written and is NOT touched. The diagnosis doc's
  §6 assumed Fix A would patch `visibleIndexForTs`; the ingest design leaves the snap alone, and
  those assertions are about the snap on an abstract axis. Doc corrected.
- `oldestRawEpoch`/`newestRawEpoch` return the CHART axis after all, reversing the entry below.
  Making them return the wire axis would have made them report an epoch no bar in the buffer
  carries, broken four `ChartController.test.ts` identity assertions that read them as bar times,
  and narrowed `useOverlayData`'s hydration window by a minute at its left edge. The conversion
  is instead explicit at the two places that send a cursor to the server, through
  `toWireBarEpoch`, which is where the axis actually changes.
- The `StructureLive.test.tsx` fixtures moved onto the wire axis, via a `+ WIRE` in the three
  row helpers rather than by editing any assertion. Those fixtures are `get_bars` replies and
  were stamped on the opening edge, which is the same wrong wire contract this task fixes.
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

## 5. Phase 2 - what the completeness sweep found

The sweep was `rg "get_bars" frontend/src` plus `rg "normalizeBarRows"`, run to prove phase 1
had reached every ingest site. It had not.

### 5.1 `sessionCvdHistory.ts` - the session Δ and volume are one minute early

`parseBars` (`:199`) reads `raw.time` unchanged, so the SESSION CVD card's bars are on the
wire's closing edge while `sessionDelta`/`sessionVolume` filter `b.time >= win.startS &&
b.time < win.endS`, which is written for the opening edge. The window therefore slides one
minute early at BOTH ends: the bar stamped `startS` covers the PREVIOUS session's last minute
and is wrongly included, and the bar covering this session's last minute is stamped `endS` and
is wrongly excluded. So the card's "close - open" is measured over `[startS-60, endS-60)`, and
the first minute of a killzone - often its most violent - is attributed to the session before.

Second, smaller: the prior-session read at `:320` passes `before: win.endS`, and the server
pages STRICTLY before the stored stamp, so the bar stamped `endS` is never fetched at all. The
cursor has to be `toWireBarEpoch(win.endS)`.

NOT changed: `readClose` (`:174`) reads `get_history {domain: 'session_cvd'}`, a different
table stamped on the event's own time, so its `before: win.endS` is already right. And the day
block's `before: nowS + 60` (`:286`) is a WALL-CLOCK cursor, not a bar epoch; it already clears
the newest stored bar. Both get a comment rather than a change.

### 5.2 The mock was checked and needs no change

`services/mock/bars.ts` looked wrong on a first read, because its header says the anchor is
chosen to match the live tick stream. The emitted VALUE is right: the newest mock bar is
stamped `floor(now/60)*60`, which is exactly what a closing-edge server returns for the last
completed minute. And `MockDataSource.getLargeTrades` stamps marks at `now - i*45`, wall-clock
trade times independent of the bar series. So mock mode gains the fix rather than losing to it.

### 5.3 `check:no-legacy-client` has been red since `d56219a`

`viz/booksmart-atlas.html:690` contains the sentence "The legacy client/ tree is retired and a
build gate fails on any surviving reference to it", inside a JSON description block. It is
prose describing the gate, and it trips the gate. The atlas is tracked, is not generated by
anything in this repo, and is a descriptive surface - the exact class the gate already excludes
for `docs/`, `tasks/`, `tests/`, `AGENTS.md` and, self-referentially, for the gate script.

### 5.4 One consumer handed to Fix B rather than fixed

`websocket/history_api.py:1119` `_aggregate_daily_from_minutes` buckets each minute bar by its
house trade date, so the bar stamped exactly at a session boundary is counted on the wrong
trade date. It is real, it is one minute in 1440 of a fallback aggregate, and fixing it alone
would put the offset in a second place on the server that Fix B then has to unpick. Added to
D292's removal-trigger consumer list instead.

### 5.5 Steps

1. RED. `frontend/src/features/flow/sessionCvdHistory.test.tsx`, a nested describe with a
   wire-stamped, STEP-priced day stub. A ramp cannot detect a uniform shift, because
   `last - first` over a linear series is invariant under it. -> verify: ASIA reads 518/1419
   instead of 419/420, and the prior cursor is `endS` instead of `endS + 60`.
2. GREEN. `BAR_WIRE_STAMP_OFFSET_S` inside `parseBars`, `toWireBarEpoch` on the `:320` cursor,
   and `dayBarsStub` moved onto the wire axis so the existing slice assertions keep meaning
   what they say. -> verify: the step-1 tests pass and nothing else moves.
3. MUTATE. Both guards.
4. GATE. Exclude `viz/booksmart-atlas.html` by exact path, the way `AGENTS.md` is excluded.
   -> verify: the gate prints CLEAN, and re-adding a `client/` line to `viz/verify.mjs` still
   fails it.
5. VERIFY + RECORD. Same commands as phase 1; extend D292.

## 4. Out of scope, deliberately

- Fix B (re-base `minute_bars` to the opening edge at `feeds/bars/feed.py:149` and
  `backfill/orchestrator.py:584`, drop the subtraction at `:1216`, migrate the rows). Operator call.
- The backend wire format is unchanged. Every non-chart consumer of `minute_bars` keeps today's axis.
