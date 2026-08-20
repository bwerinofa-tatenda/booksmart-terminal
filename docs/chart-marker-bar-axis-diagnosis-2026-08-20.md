# Chart markers sit one bar left of their candle - diagnosis

**Date:** 2026-08-20
**Trigger:** operator screenshot `docs/Screenshots/GC/Screenshot 2026-08-20 040643.png` (GC, 1M,
19 Aug 14:27-14:52 SAST), markers visibly detached from the candlesticks.
**Status:** root cause MEASURED and confirmed on all three products. **Fix B is BUILT and NOT
DEPLOYED** (D303, commits `c140041` through `0a7d944`): the write path now stamps the opening edge,
migration `0037` re-bases the stored rows, and Fix A is reverted whole, so the tree no longer carries
the conversion at all. Fix A shipped first as `fc13a33` (D292) and this is its recorded removal
trigger.

The remaining step is a DEPLOY, and code and data must land together - there is no honest
intermediate state where one is on the opening edge and the other is on the closing edge. Rehearse
`0037` with `scripts/test_migrations_timescale.ps1` against a scratch TimescaleDB, take a dedicated
`pg_dump -t public.minute_bars` (the daily backup EXCLUDES this table), stop the three product feeds,
run `scripts/deploy.ps1`, then re-run the containment query at §3.2 below. **That query is the
acceptance criterion**: the 99.4% column must move from `M+1` to `M`.

---

## 1. Symptom

Every overlay marker on the chart draws one 1M slot to the LEFT of the candle whose price action it
came from. During the 12:32-12:53 UTC rally in the screenshot the candle one slot left is lower, so
the markers float above the candles. In the 12:50 pullback the same error puts them below. Nothing
about the marker's price is wrong, and nothing about the candle is wrong; the two are on time axes
that differ by exactly one minute.

## 2. Root cause

`minute_bars.timestamp` is the bar's **closing edge**. The bar labelled `12:38` covers the market
window `(12:37, 12:38]`. Every timestamp the system produces for anything else - a real trade's
`exchange_timestamp`, a synthetic backfill print, a live tick - is on the **opening edge**.

The chart's marker snap is written for an opening-edge axis. `visibleIndexForTs`
(`frontend/src/features/chart/overlays/format.ts:51-71`) returns *the greatest bar whose time is
<= ts*. On a closing-edge axis that is the bar BEFORE the one containing the trade, every time.

That single mismatch is the whole defect.

### 2.1 The two conventions sit in one file

`src/booksmart/backfill/orchestrator.py` writes both halves from the same `HistoricalBar` object and
treats its `timestamp` differently in each:

| Line | Writer | Treatment |
|---|---|---|
| `orchestrator.py:584` | `_write_minute_bars` | `epoch=int(bar.timestamp.timestamp())` - stored **as-is** (closing edge) |
| `orchestrator.py:1216` | `_vp_bars_to_trade_rows` | `minute_start = bar.timestamp - timedelta(minutes=1)` - converted to the **opening edge** |

`:1216` is the only place in the backfill that knows the plant's convention. `feeds/bars/feed.py:149`
(the live bar writer) matches `:584` - it also stores the bridge's bar timestamp unchanged - so the
closing-edge axis is systemic, not a backfill artifact.

`_minute_markers` (`orchestrator.py:1165`) also adds a minute when building coverage markers, which
is further evidence the plant's bars are closing-edge and that `:584` is the writer out of step.

## 3. Measurements

All probes are `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U
booksmart -d booksmart -c "..."`.

### 3.1 Prediction

A large print is a trade inside its own bar by construction, so if the marker anchoring is coherent
essentially 100% of prints fall inside the `[low, high]` of the bar they snap to. Anything well below
100% means the print and the bar are on different axes.

### 3.2 The containment test, all real live tape, whole stored history

For each print, is its price inside the bar labelled with its own minute (`M`), or the next one
(`M+1`)? Restricted to `trades.source='live'` with a non-zero seconds field, so only genuine tape
with true sub-minute timestamps scores.

| Instrument | Bar writer | Prints | Inside bar `M` | Inside bar `M+1` |
|---|---|---:|---:|---:|
| GCZ6 | `live` | 481,911 | 233,755 (48.5%) | **479,303 (99.46%)** |
| GCZ6 | `history` | 283,569 | 137,269 (48.4%) | **281,483 (99.26%)** |
| ESU6 | both | 8,354,485 | 5,108,474 (61.1%) | **8,304,274 (99.40%)** |
| NQU6 | both | 5,247,220 | 2,768,016 (52.8%) | **5,228,008 (99.63%)** |

13.9M prints. Both bar writers, all three products, one answer: a trade in minute `M` lands in the
bar labelled `M+1`. The `M` column sits near half because a print often falls inside the neighbouring
bar's range by chance; it is not evidence of correct anchoring.

### 3.3 The sharper open/close test

Range containment can succeed by luck. Bar `open` and `close` cannot. Over 79 minutes of GCZ6 live
tape on 2026-08-19 00:00-02:00 UTC:

| Field | Matches bar `M` | Matches bar `M+1` |
|---|---:|---:|
| `open` == first print of minute `M` | 2 | **58** |
| `close` == last print of minute `M` | 1 | **61** |

The ~25% residual is expected and is not a counter-signal: `public.trades` has documented permanent
RTH holes with no backfill, so the first/last *stored* print is often not the minute's true first or
last trade.

### 3.4 The screenshot reproduces quantitatively

Bar labelled `12:32` is `O 4423.8 H 4425.8 L 4423.4 C 4425.3 VOL 45`, which is exactly the toolbar
readout under the crosshair at `14:32` - confirming the pane is live production data on a SAST axis,
not the mock source (mock GC is based at 2650).

The prints stamped `12:32` are 4427.9 and 4428.0. They belong to the bar labelled `12:33`
(`4424.9-4429.4`). Drawn at slot `12:32`, whose high is 4425.8, the marker sits 2.2 points above the
candle's high. The pane scale is ~12.7 px per point, so the predicted gap is ~28 px. Measured off the
screenshot: ~30 px.

### 3.5 Ruled out

- **Mock or synthetic data.** Refuted at 3.4 - the bars are production GCZ6 and match the DB row for
  row.
- **A half-slot error in the coordinate map.** `paneMaps.i2x` (`engine/axes.ts:69`) is
  `((i + 0.5) / slots) * plotW` and the candle body draws through the same `i2x(i)`
  (`ChartEngine.ts:1080`, `:1097`). Markers and candles share one map, so the map is not the source.
- **The `backfill_vp` synthetic prints being mis-stamped.** They are stamped at the opening edge by
  `:1216`, which is the correct convention for a trade timestamp. They inherit the defect from the
  bar axis like everything else. The window in the screenshot happens to be entirely `backfill_vp`
  (3,104 rows, 28 distinct timestamps), but 3.2 reproduces the same result on 13.9M real prints.
- **Price being wrong on the marker.** The marker's y is correct; only its x is displaced.

## 4. Two more consequences of the same root cause

Both follow from the axis mismatch and neither is what the operator reported.

1. **The chart's own bar buffer mixes the two conventions.**
   `ChartController.applyToBuffer:597` buckets a live tick to `floor(ts/60)*60`, the opening edge,
   while `get_bars` history rows arrive on the closing edge. The same minute of market activity
   therefore carries two different identities at the live/history seam, and the `time`-keyed dedup in
   `normalizeBarRows` cannot merge them.
2. **Aggregated timeframes inherit a variable version of the error.**
   `aggregateBars` (`aggregate.ts:88-118`) buckets by `floor(time / tf) * tf` and stamps the bucket
   start, so a 5M bar labelled `12:35` actually spans `(12:34, 12:39]`. The marker displacement is
   uniform at 1M and varies within the bucket at 5M and above.

## 5. The fork - RULED, both branches taken in order

**Resolved 2026-08-20.** The operator took Fix A first (D292, `fc13a33`) and then Fix B (D303),
which is what the removal trigger asked for: the stopgap shipped so the markers were right the same
day, and the source was corrected afterwards without the chart ever being wrong in between. Fix A is
now removed from the tree. The section is kept as written because the reasoning either branch turned
on is what the record needs, not the choice.

### Fix A - correct the marker snap (frontend only)

Change `visibleIndexForTs` to closing-edge semantics: the containing bar is the smallest bar whose
`time >= ts`, not the greatest with `time <= ts`. Callers: `overlays/pins.ts:56,91,122`,
`overlays/largeTrades.ts:80`, `engine/levelsOverlay.ts:190`.

- Markers land on the right candle immediately. No data migration, no backend change, reversible.
- Leaves the system storing bars on one axis and every timestamp producer on the other. It is a
  stopgap in the sense the design principles name, and §6 asks that a stopgap be a recorded decision
  with an owner and a removal trigger rather than a default.
- One rough edge: `backfill_vp` prints are stamped exactly on the opening edge (`T-60` for bar `T`),
  so they need `time > ts` while a real trade landing exactly on a minute boundary needs
  `time >= ts`. The two trade sources cannot both be satisfied by one comparison, which is itself
  the argument that the inconsistency is in the data and not in the snap.
- Must NOT touch `tsToFracIndex` (`format.ts:89`). User drawings are placed by eye against the
  candles, so they are already self-consistent and shifting them would break them.

### Fix B - re-base the bars to the opening edge (correct, larger)

Subtract the bar interval at `feeds/bars/feed.py:149` and `orchestrator.py:584`, drop the subtraction
at `orchestrator.py:1216`, and migrate the stored rows.

- Removes the inconsistency rather than encoding it, and fixes 4.1 and 4.2 as a side effect.
- Re-bases the time axis of every stored bar on the live trading path, and changes what
  `minute_bars.timestamp` means for every consumer: the replay seeder, `ai/specialists/history.py`,
  `indicators/liquidity/historical_levels.py`, `ai/cross_context.py`, `core/contract_state.py`, all
  research SQL, and the pooling rules already recorded in memory.
- This is a production data re-base, not a local coding call.

**Recommendation:** Fix A now so the operator's chart is correct, recorded as a `Dnnn` decision with
Fix B named as the removal trigger; then scope Fix B on its own, with a migration and a sweep of the
consumers above. Applying B blind is how a one-minute shift gets pushed into the seeder and every
indicator's warm-up state.

## 6. Red-before-green note for whichever fix is taken

The regression test is `frontend/src/features/chart/barAxis.test.ts`, built from the real GCZ6 rows
and the real prints quoted above. Mutate the fix afterwards and confirm the new test is the one that
fails (`pin-the-defect`).

⚠️ **Correction, same day.** This section first said the test belonged in
`overlays/format.test.ts`, whose `:51-64` assertions "encode the defect and must be rewritten". That
followed from Fix A as sketched at §5, which patched `visibleIndexForTs`. Working the call sites
showed that patch is wrong on its own - `ChartController.applyToBuffer:597` buckets a live tick to
the opening edge, so a closing-edge snap would be right on history and newly wrong on the live tail;
`aggregateBars:94` stamps the bucket start, so on 5M the patched snap would miss by up to a full
bucket; and the two trade sources cannot both be served by one comparison. **Fix A as built converts
once at ingest instead**, which leaves `visibleIndexForTs` untouched and correct. Those assertions
are about the snap on an abstract axis, they were never wrong, and they stay. Reasoning:
`tasks/chart-bar-axis-2026-08-20.md` §2.
