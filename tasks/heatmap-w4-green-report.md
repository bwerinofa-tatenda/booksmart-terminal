# W4 green report: normalise heat across the drawable ring

STATUS: green complete
LAST UPDATED: 2026-09-06, after the final gates

## Starting state (confirmed before any edit)

Branch `heatmap-w1` at `2cdf0f0b`. See the deviation note below for
why the tip is not `671b8bbb`.

### 1. npx tsc -b

Exactly three errors, all TS2339 at the predicted lines:

```text
src/features/heatmap/engine/ring.test.ts(226,17): error TS2339:
  Property 'collectScaleRefs' does not exist on type 'ColumnRing'.
src/features/heatmap/engine/ring.test.ts(238,17): error TS2339:
  Property 'collectScaleRefs' does not exist on type 'ColumnRing'.
src/features/heatmap/engine/ring.test.ts(251,17): error TS2339:
  Property 'collectScaleRefs' does not exist on type 'ColumnRing'.
```

### 2. npx vitest run src/features/heatmap src/store/heatmapSettings.test.ts

```text
Test Files  2 failed | 29 passed (31)
Tests  6 failed | 378 passed (384)
```

The six failures, all in the two red-half files:

- `ring.test.ts > ColumnRing.collectScaleRefs > writes only live slots in range`
- `ring.test.ts > ColumnRing.collectScaleRefs > skips a hole rather
  than contributing a stale reference`
- `ring.test.ts > ColumnRing.collectScaleRefs > stops at the output length`
- `engineRingRef.test.ts > HeatmapEngine.ringRef > shows a spike-column
  level under the ring median it hides per column`
- `engineRingRef.test.ts > HeatmapEngine.ringRef > holds the boundary
  on a 10 percent move`
- `engineRingRef.test.ts > HeatmapEngine.ringRef > moves the boundary
  on a 50 percent move`

### 3. npm run headless:heatmap

Runs to completion, phases 1 to 10 green, no CONSOLE ERRORS block
(the gate prints one only when the count is nonzero), exit 1 with
exactly the two predicted phase 11 failures:

```text
FAILED ASSERTIONS (2):
  the same fed size draws the same pixel in both runs
    - 1252 of 2504px differ from the first
  the probe exposes setRingRefEnabled - no ring switch in this build
```

### 4. npm run check:no-legacy-client

```text
check-no-legacy-client: CLEAN
```

## Deviation from the dispatch note

The tip is `2cdf0f0b` ("merge: carry the corrected B3 into the
heatmap branch"), one merge past `671b8bbb`. The merge touches six
files, all under `docs/` and `tasks/`, and `git log 671b8bbb..HEAD`
over `frontend/` is empty, so no production or test file moved and
the red state above holds exactly as dispatched. Not a STOP: the
brief itself (lines 157 to 160) predicts this merge.

## Quoted-code check (all match the brief)

- `ring.ts`: `scaleRefs` at :72 and :91, written at :142; `read()`
  carries the `slotIdx` generation check; no `collectScaleRefs` yet.
- `HeatmapEngine.ts`: `RING_CAPACITY` imported at :34; `rawShare`
  imported at :31; `Uniforms` ends at :229-230; field block :297-306;
  disposed return :358-360; ingest loop closes at :397; `sampleAt`
  :576 reads `rawShare(best, slot.scaleRef)`; `clear()` :607-615;
  `oldestDrawable()` :780-785 returns `number`, 0 when unseeded;
  initGl literal at :812; shader reference block :141-149.
- `heatmapSettings.ts`: docstring at :18 reads "Percent of the
  column's `scale_ref`...".
- `HeatmapDevPage.tsx`: probe type :35-58 with `setStyle` at :54,
  object built at :102-123 with `setStyle` at :117.

## Green commit

`95f654b9`, subject exactly `feat(heatmap): normalise heat across
the drawable ring`. Four files, 84 insertions, 5 deletions:

- `frontend/src/features/heatmap/engine/ring.ts` (B3.5, accessor)
- `frontend/src/features/heatmap/engine/HeatmapEngine.ts`
  (B3.6 fields, setter, recompute, trigger, clear; B3.7 uniform
  at all three sites plus the draw upload; B3.8 sampleAt line)
- `frontend/src/features/heatmap/HeatmapDevPage.tsx` (B3.6 probe,
  type entry plus object entry)
- `frontend/src/store/heatmapSettings.ts` (B3.8 docstring line)

No test or gate file touched. No fifth file needed.

## Final gates (run on the final tree, after the last edit)

All four commands green:

```text
npx tsc -b
  exit 0, no output

npx vitest run src/features/heatmap src/store/heatmapSettings.test.ts
  Test Files  31 passed (31)
  Tests  384 passed (384)

npm run headless:heatmap
  HEATMAP GATE OK, exit 0, zero console errors, including the
  three phase 11 arms:
    ok  the same fed size draws the same pixel in both runs
    ok  the probe exposes setRingRefEnabled
    ok  the runs draw different pixels with the ring denominator off
    ok  the runs draw the same pixel with the ring denominator on
    ok  a zero reference does not saturate the row

npm run check:no-legacy-client
  check-no-legacy-client: CLEAN
```

The two message-only amends after the runs changed no tree
content (`git status` clean throughout), so these figures stand
for the committed tree.

## Deviations from the brief

One, accepted before any edit: the branch tip is `2cdf0f0b`
rather than `671b8bbb`, a docs and tasks only merge with an
empty `git log 671b8bbb..HEAD` over `frontend/`. Red state
confirmed exactly as dispatched.

## Not done

Nothing. No STOP fired: every quoted block was present as
quoted, no committed test looked wrong, and no fifth file,
wire change, sampler change, migration, or rebuild was needed.

`npm run build` was never run.
