# Volume profile / delta profile sprint

**Opened 2026-08-13.** Design plan for the parked VP/DP sprint. Every ruling that binds this work already exists, spread across `docs/heatmap-architecture-decisions.md`, `docs/heatmap-feasibility.md` and `docs/feature-requests-operator-workflow.md`; none of it had a plan document. This is that document.

**Item IDs use a `V` namespace.** `T` belongs to `docs/tape-svi-sprint-2026-08-06.md` and `#nnn` is the inventory's sequence. Decisions below are numbered `VD1` to `VD14` locally. When they are transcribed into the `## DECISION LOG` in `docs/work-inventory.md` they need real `Dnnn` numbers, ~~and per `AGENTS.md` the number must be grepped across all three carrying files (`docs/work-inventory.md`, `docs/tape-svi-sprint-2026-08-06.md`, `docs/ui-polish-sprint-2026-08-06.md`) and~~ allocated **immediately before** the edit, not now. ~~Measured 2026-08-13, the highest in use is **D218** in the tape/SVI sprint.~~

🛑 **THE THREE-FILE GREP IS RETIRED AND THIS SENTENCE TOLD YOU TO DO THE THING `AGENTS.md` NOW FORBIDS BY NAME. Corrected 2026-08-21 (D336).** `AGENTS.md` reads: *"`Dnnn` numbers are allocated in `docs/work-inventory.md` and nowhere else"*, and it adds *"This replaces the old 'grep all three files' rule; do not restore it."* Grep that one file for the highest `**Dnnn**`, take the next, and commit the append path-scoped straight away. **Measured 2026-08-21, the highest in use is D335**, not D218. ⚠️ **This is not a tidiness correction.** The three-file rule failed by creating a second allocator on one counter, which is what produced **D193 and D194 twice with different content**, and `docs/tape-svi-sprint-2026-08-06.md` is now closed to new numbers by a notice above its own table. A reader following the struck sentence would have gone to a closed allocator and allocated from it. Two sessions share this tree with no branches, so nothing would have warned either one.

⚠️ **Reconciled with `docs/chart-gutter-redesign-plan.md` on 2026-08-13; read that document's final section before starting any work item.** The two plans were written in parallel and collided on eight files. The operator ruled: the gutter plan's **G12 is deleted**, so `frontend/src/features/chart/engine/profileBand.ts` ~~is created once~~ and this sprint owns all of it, including the value-area opacity, the taller POC bar, and the three name tags. ✅ **IT WAS CREATED, at `fdcd293`, and it is 421 lines carrying 81 mentions of opacity, POC, tag, or delta. Re-measured 2026-08-21 (D336).** Last touched at `cfc77e4`. The ownership ruling is unchanged and still binds; only the tense was wrong, and it was wrong in the direction that costs a session, since "is created once" reads as an instruction to create it. The gutter plan keeps the `[4, 4]` dashing of the three level lines and the dedicated levels-payload field that feeds it, which is **not** the same field as `VpBandSpec`'s copy of the same three prices. The ruled order is this sprint's Phase A, then the whole gutter plan, then Phase B, which is what §7.4 below already said.

⚠️ **Cross-linked with `docs/heatmap-poc-plan.md` on 2026-08-14, see its §3.4.** Until that date neither
plan referenced the other in either direction, although both draw into the same right-hand chart gutter and
the heatmap plan is the document that gets opened when chart work starts. The binding fact travelling that
way is the ruled direction in §5 below: the volume bars are right-anchored and grow leftward, with the delta
sub-band to their left. Nothing in the heatmap plan changes any step here.

---

## READ FIRST. Four findings that change the shape of the work

Each of these contradicts something a reader would reasonably assume from the existing documents. All four are measured.

**1. `vpProfile.ts` draws nothing.** C2 (`docs/heatmap-architecture-decisions.md:679-684`) says the profile is "an extension of `frontend/src/features/chart/overlays/vpProfile.ts`, not a new overlay module", which reads as though that file were a renderer. It is not. It is ~~184 lines~~ of pure computation that mirror the backend's POC and value-area math and ~~return five numbers (`vpProfile.ts:129-137`)~~. There is no drawing code in it and no canvas reference. So C2 cannot be honoured literally, and §3 below states exactly how this plan reads it.

✅ **THE SUBSTANCE STANDS, THE MEASUREMENTS DO NOT. Re-measured 2026-08-21 (D336).** Still no `canvas`, `ctx`, `CanvasRenderingContext` or `fillRect` anywhere in the file, so "draws nothing" is as true as when it was written and C2 still cannot be honoured literally. But the file is **244 lines, not 184**, and `computeClientVp` now returns **seven fields, not five numbers**, at `:178-187`: `poc`, `vah`, `val`, `sessionHigh`, `sessionLow`, `priorDay`, and **`bins`**. It also exports `deriveBinWidth` (`:85`) and `parseVpBins` (`:120`), which are the parsers for the `price_buckets` field finding 2 said did not exist. **Read this finding together with finding 2: the growth in this file IS the work item finding 2 declares unstarted.**

**2.** ~~**The live wire carries no profile shape at all.** `serialize_volume_profile_state` (`src/booksmart/websocket/serializers.py:700-733`) emits `poc`, `poc_volume`, `poc_delta`, `vah`, `val`, `session_high`, `session_low`, `hvns` and `prior_day`. It emits no per-bin distribution. `VolumeProfileTracker.get_state()` (`src/booksmart/indicators/volume_profile/tracker.py:216-274`) does not produce one either, although `snapshot()` twenty lines below it does (`:286-294`). So under the default `vpLookback: 'SESSION'` there is nothing to draw today, and that is the first work item.~~

🛑 **INVERTED, AND IT WAS THIS PLAN'S FIRST WORK ITEM. Corrected 2026-08-21 (D336). THE WIRE CARRIES THE PER-BIN DISTRIBUTION.** `serialize_volume_profile_state` emits **`price_buckets`** at `serializers.py:727`, and its own comment at `:723-726` names the decision that put it there: *"The per-bin distribution, passed through in the shape `snapshot()` and `history_api` already ship, so the frontend needs one parser rather than two (VD8)."* **VD8 is this document's own decision**, so the item was built under this plan and the finding that motivated it was never struck. `VolumeProfileTracker.get_state()` produces it too, at `tracker.py:351`, from `_price_buckets()` at `:270`. The serializer also emits `value_area_pct`, which the struck list of nine omits. 🔑 **The consequence is the one that costs a session: a plan whose READ FIRST section opens on "there is nothing to draw today, and that is the first work item" sends whoever reads it to build a thing that exists.** Same failure as D334's and the OIC memory's, one document over: a record saying *not started* about finished work manufactures the work once per session, forever. 📏 **Anchors, re-derived, and the drift is NON-UNIFORM so do not scale one correction onto another.** `serializers.py:700` is **exact** for the function. `get_state` moved `216` to **`294`**, `snapshot` `286` to **`356`**, and "twenty lines below it" is now **62**.

**3. F12c is binding and the brief did not name it.** Ruled by the operator 2026-08-13 at ~~`docs/heatmap-architecture-decisions.md:1732-1757`~~ **`docs/heatmap-architecture-decisions.md:1756`** (corrected 2026-08-21, D336): **the volume profile draws one unsigned total per price bin and is never split buy against sell, in any form.**

⚠️ **The old anchor is the worst shape a drifted anchor takes, and `scripts/check_doc_paths.py` cannot catch it.** `1732-1757` still resolves inside the file, so nothing mechanical flags it, and almost all of it is **F12b revision 5** at `:1729`, a different operator ruling about the same gutter, clipping F12c's heading only on its final line. A reader checking "is F12c really binding" lands on a plausible neighbouring ruling and reads it as confirmation. Anchor on the heading text, not the number. The delta profile is the only consumer that needs the two sides apart. This retires the split design that `docs/heatmap-feasibility.md` §31.7 recommended, and it makes the volume half of C3 trivial.

**4. The only drawing anyone has of the profile shows the design F12c ruled out.** `docs/gutter-contention.html:1126-1145` still builds each profile bar as two stacked `<i>` segments, `--bid` then `--ask`, with widths from `m.BUYP[i]`. That is the split. ✅ **Re-measured 2026-08-21 and this one is EXACT, anchor and claim both** (D336): `:1131-1139` is the `buy`/`sell` pair, `:1132` reads `m.BUYP[i]`. It is recorded as confirmed rather than left silent, because three of the four findings above moved and this one did not, and that unevenness is the hazard: an anchor that lands correctly makes the next one feel trustworthy. Nobody has ever seen a drawing of the ruled arrangement, which is one unsigned total bar plus a separate delta profile. Two consequences: the implementer must not copy that markup, and the delta profile's placement inside the 105 px band is genuinely undrawn, which is why §4.3 below carries it as an open question with a recommendation rather than as an input.

---

## 1. What is being built, and the trader decision it serves

### 1.1 In the operator's own words

`docs/new features.txt` line 1, the original scope for the whole chart feature set:

> New features on the chart: heatmap, resting orders as a volume profile of sorts, with no prices just the number of resting orders, volume+delta profile on the right side of the chart between the chart and the main axis

"Between the chart and the main axis" is exactly what the later ruled band order delivers: the profile sits at 105 px against the plot, and the price axis is outside it.

The fuller statement, from `docs/feature-requests-operator-workflow.md:67-69`:

> **What the operator has today.** Two profiles drawn at the same time on the right of the chart. A greyscale profile showing **total** volume at each price, and a coloured profile showing the **delta** at each price. He reads them together.

### 1.2 The trader decision

From `docs/feature-requests-operator-workflow.md:74-81`. The total profile answers "where did trade happen". It cannot answer "who won there". A high volume node is where price found agreement, a low volume node is where it did not, and the total profile marks both. But agreement at a price is not the same as capitulation at a price, and the total is blind to the difference. The delta profile at the same price says which side did the transacting.

The decision it serves is concrete: when price returns to a known high volume node, do you expect it to hold or to break through. A node built on balanced two-way trade is a genuine acceptance area and tends to hold. A node of the same height built almost entirely on one side is a node where one side was absorbed, and it behaves differently on the retest. The two profiles read together carry that distinction; either one alone does not.

### 1.3 Why it is cheap

`docs/feature-requests-operator-workflow.md:106-110` rated FR-2 "LOW cost, HIGH value. Do it." The reason is that the split already exists at every layer that computes anything:

- Backend: `_BinAccumulator` (`tracker.py:22-30`) holds `total_volume`, `buy_volume` and `sell_volume` with a `delta` property, and `seed_bar` spreads each side through the bin grid separately (`tracker.py:126-127`).
- Frontend: `computeClientVp` reads `bar.bidVolume` and `bar.askVolume` and spreads each side separately (`vpProfile.ts:108-110`, `:121-123`).

Nothing needs to be computed that is not already computed. What is missing is that both producers throw the sides away at the last step, and nothing draws bins at all.

---

## 2. What already exists, measured

Every line reference in this section was read, not inferred.

### 2.1 `vpProfile.ts`, the C2 extension point

`frontend/src/features/chart/overlays/vpProfile.ts`, 184 lines, exports two functions:

```ts
export function deriveBinWidth(priceBuckets: unknown): number | null
export function computeClientVp(bars: readonly MinuteBar[], binSize: number | null): VpLive | null
```

It mirrors the house math faithfully. `pyRound` (`:31-42`) reproduces Python's banker's rounding because `Math.round` is half-up and the backend's `round()` is half-to-even; `CLOSE_LUMP_RANGE = 50.0` mirrors `_bar_requires_close_lump` (`tracker.py:432-433`); `VALUE_AREA_PCT = 0.7` mirrors the value-area expansion.

The load-bearing detail is at `:100` and `:121-123`:

```ts
const bins = new Map<number, number>(); // bin price -> total volume
...
spreadSide(bins, list, closeBin, buy);
spreadSide(bins, list, closeBin, sell);
```

The two sides are spread separately, correctly, into **one shared map**. The distinction survives the spread and is then destroyed by the accumulation. The return at `:129-137` is `{poc, vah, val, sessionHigh, sessionLow, priorDay}`. No bins leave the function.

### 2.2 The overlay data and compose layer

`frontend/src/features/chart/overlays/data.ts:30-38` defines `VpLive` with those five fields plus `priorDay`. `OverlayLiveData` (`:111-140`) carries `vp: VpLive | null` and `vpBinWidth: number | null`. The comment at `:125-127` records why the bin width exists at all: it is captured from a hydrated snapshot's `price_buckets` because the live frame omits them. **There is no per-bin field anywhere in the frontend overlay state.**

`overlays/compose.ts` takes `vp`, `vpMarker`, `vpWindowStart` in `ComposeInput` and returns `LevelSets`. This is where a new profile slice is assembled.

`useOverlayData.ts:107-144` is `resolveVp`, which switches on `vpLookback`: `SESSION` returns `data.vp` untouched (`:112`), every other value filters the loaded bars and calls `computeClientVp` (`:139`). Note the marker discipline at `:134-137`: an empty window falls back to the SESSION profile but is **marked**, so a fallback is never passed off as the requested lookback. That is the house pattern for degradation and this sprint should follow it.

### 2.3 The engine

`ChartEngine.ts:45-54`:

```ts
const GUT = 136;
const PAD_T = 18;
const PAD_B = 26;
```

Price labels draw at `W - gut + 8` (`:883`). The `DrawContext` is composed at `:919-942` and `drawLevelLines(dc)` runs at `:943`, immediately before the candles at `:945`. Registered overlays run at `:1014`, after the candles and after `drawLargeTrades`. The overlay contract is `interface Overlay { draw: (dc: DrawContext) => void }` (`engine/types.ts:215-217`), and `registerOverlay` (`:308-316`) just pushes onto an array.

`levelsOverlay.ts:63` is the shared line drawer:

```ts
const hline = (v: number, color: string, dash: number[], alpha: number, x0 = 0, x1 = W - gut, w = 1) => {
```

Every level line stops at `W - gut`, the plot's right edge. F12b revision 4 requires the VAH, POC and VAL lines to carry across the profile band as well (`:1688-1690`), which is a change to `x1` at three call sites and nothing else.

`levelsOverlay.ts:142-150` draws today's resting bars **inside** the plot, right-anchored at the plot edge, capped at 90 px by `Math.min(90, l.size / 8)`. The ruled layout moves them outside the price axis into a band of their own. That move is not this sprint's work; see §7.

`engine/axes.ts:83-89` is `yLabels`, which draws seven price labels on a fixed six-interval fractional grid (`GRID_STEPS = 6`, `:13`). It is not a price-row ladder. Replacing it with the pixel-floor ladder is the gutter redesign's work, not this sprint's; see §7.3.

`engine/tokens.ts:27-40` gives the palette the draw pass actually has: `bg, line, ink, mid, low, bull, bear, acc, bg3, warn`. There are no `--heat-*`, `--bid` or `--ask` tokens in `ChartTokens`, although the layout study uses those names. The palette design in §4.4 uses only tokens that exist.

### 2.4 The settings surface

`frontend/src/store/overlaySettings.ts`:

```ts
export type VpLookback = 'SESSION' | '30M' | '1H' | '4H' | '8H' | '24H' | '72H' | 'VISIBLE';

export interface KeyLevelsGear {
  density: LabelDensity;
  showLiquidity: boolean;
  showStructural: boolean;
  vpLookback: VpLookback;
  history?: HistoryMode;
}
```

(`:25`, `:32-41`.) Defaults at `:123`. The coercer `withOverlayDefaults` (`:167-232`) validates every field; the `keyLevelsGear` block is `:188-194`. The precedent for adding an optional field without a store version bump is spelled out at `:209-212`: `minSize` is optional on the gear because pre-existing persisted gears lack it, so it takes a literal fallback in the coercer. `OVERLAY_DEFAULTS_REV = 2` (`:112`) and the re-base rule (`:180-183`) currently apply only to `cob` and `lqm`.

`OverlayPopover.tsx:196-208` is the existing VP control, a `<select>` for the lookback inside the KEY LEVELS gear. `Check` (`:372-389`) and `GearLabel` (`:368-370`) are the primitives the two new toggles use. So "the same settings surface as the current volume profile overlay" (C2) means concretely: the `keyLevelsGear` panel, directly under that select.

### 2.5 The backend

`tracker.py:276-305`, `snapshot()`, carries everything:

```python
price_buckets = [
    {
        "price": price,
        "volume": acc.total_volume,
        "buy_volume": acc.buy_volume,
        "sell_volume": acc.sell_volume,
    }
    for price, acc in sorted(self._bins.items(), key=lambda item: item[0])
]
```

(`:286-294`.) `get_state()` (`:216-274`) returns eighteen scalars and two lists of nodes, and no buckets.

`main.py:5184-5198` is `volume_profile_ws_loop`, broadcasting `serialize_volume_profile_state(...)` every 30 seconds behind `market_data_allowed()`. The snapshot is persisted at only two sites: `main.py:4113-4120` (daily session reset, then `set_prior_day(snap)` and `reset_session()`) and `main.py:2230-2234` (contract rollover). **So the newest row in `volume_profile_snapshots` is always the prior completed session, never today's.**

`history_api.py:416-429`, `normalize_volume_profile_history`, passes `price_buckets` through untouched. The domain spec is at `:830-837` with `cap=VOLUME_PROFILE_CAP` (`:95-98`, value 10, with a comment that per-bin distributions saturate the byte budget) against `PAGE_BYTE_BUDGET = 240 * 1024` (`:103`).

### 2.6 Where the two sides are actually lost

Three places, and none of them is the backend's fault:

| Site | What it does |
|---|---|
| `vpProfile.ts:121-123` | spreads buy and sell separately into one shared map, then returns no bins at all |
| `hydrate.ts:278-282` | reads `newest.price_buckets` only through `deriveBinWidth` to get the grid step, then discards the buckets |
| `useStructureHistory.ts:89-100` | `parseBuckets` builds `{price, volume}` and drops `buy_volume` / `sell_volume`; `HistogramBin` (`components/micro/Histogram.tsx:7-10`) has no field for them |

The third is the structure page, not the chart, and is out of scope (§8).

### 2.7 Bin sizes and counts, measured

Bin grid is `cluster_ticks x tick_size` (`docs/feature-requests-operator-workflow.md:116-127`): GC 20 ticks = **$2.00**, ES 16 = **4.00 points**, NQ 60 = **15 points**.

Bucket counts measured 2026-07-23 (`docs/work-inventory.md:1434-1459`): GCQ6 **41 buckets** at 100.0% session coverage, ESU6 **13** at 37.6%, NQU6 **24** at 46.6%. The ES and NQ figures are truncated by the restart defect in that same item.

✅ **MEASURED 2026-08-17 over every recorded session, as V1 requires; the full table and the byte cost are in `tasks/vp-dp-phase-a.md`.** Across 19 ES, 18 NQ and 34 GC sessions the means are ES **17**, NQ **27**, GC **40**, and the widest profile on any product ever recorded is **84 buckets at 6,207 bytes of JSON**, which is 2.5% of `PAGE_BYTE_BUDGET`. ⚠️ **The surprise runs the other way from the one this paragraph predicted**: the full-session ES and NQ figures are *lower* than the truncated ones, because the bucket count is set by the session's price RANGE against a fixed bin grid and not by how much of the session was captured. Coverage was the wrong variable. The byte cost is not a constraint on V1.

---

## 3. The binding constraints, and how this plan reads each one

| Ref | Source | What it binds | Status |
|---|---|---|---|
| **C2** | `heatmap-architecture-decisions.md:679-684` | the profile inherits the existing VP overlay settings surface; no new panel | binding, read as §3.1 below |
| **C3** | `:686-704` | volume colour and delta colour are two independent settings, each with its own greyscale option | **WITHDRAWN 2026-08-18** by the operator. Both settings are the two greyscale toggles themselves (`vpGrey`, `vpDeltaGrey`), so nothing of C3 survives. See the ruled box after VD4 |
| **F12c** | `:1732-1757` | the volume profile is one unsigned total per bin; never split, in any form | binding |
| **F12b rev 2** | `:1599-1607` | price step from a pixel floor (16 px), ladder 0.25/0.5/1/2/5/10/25; every row prints its price | binding, but owned by the gutter redesign (§7.3) |
| **F12b rev 3** | `:1644-1660` | band order `plot + time axis \| profile 105 \| axis 74 \| resting 90 \| labels 110`; value area carried by the bars; POC bar taller; VAH/POC/VAL named inside the profile band, all three with dashed lines, POC keeps its colour | binding |
| **F12b rev 4** | `:1685-1690` | level names lose outlines, keep colours and solid backing; the three lines carry across the profile band at the same y as the plot | binding |
| **F12b rev 5** | `:1705-1730` | option F is final; the arrangement is locked | binding |
| **F12b narrow fallback** | `:1665-1667` | below roughly 1100 px of chart width the profile drops into the plot as an overlay | binding, and it is the key to sequencing (§7.4) |
| **F12b recorded fork** | `:706-718` | two unruled placements for the resting bars | see §4.5; I read it as settled by rev 3 |

### 3.1 How this plan reads C2

C2 has two halves and they are not equally strong.

The **requirement** is the settings surface: no new panel, no eighth master toggle, the profile's controls go into the existing `keyLevelsGear`. This plan follows that exactly.

The **consequence clause**, "the profile is an extension of `vpProfile.ts`, not a new overlay module", was written from a belief that `vpProfile.ts` is the renderer. Finding 1 above shows it is not; it draws nothing. Following the clause literally would mean putting a canvas draw pass inside a pure math module, or putting a 150-line band renderer inline in `ChartEngine.draw()`. Both are worse than the alternative under this repo's own design principles ("a new concern gets its own module, not another branch inside an existing one", `AGENTS.md`).

**VD1. This plan reads C2 as: the computation extends `vpProfile.ts`, the settings extend `keyLevelsGear`, and the drawing goes in a new module `engine/profileBand.ts` next to `levelsOverlay.ts`.** Rationale: `vpProfile.ts` gaining per-bin output is a real and substantial extension of exactly that file, which satisfies the clause's intent; and there is no existing gutter renderer to extend, so "not a new module" has no referent on the drawing side.

**This is the one place in the plan where a binding ruling is interpreted rather than followed literally. It is flagged here so the operator can overrule it in one sentence before the work starts.**

---

## 4. The open questions, with options and a recommendation for each

`docs/feature-requests-operator-workflow.md:83-84` names three open parameters verbatim: "Net delta per price bucket, or the two sides drawn separately. Session scoped, day scoped, or both. Whether it overlays the total profile or sits beside it." Sections 4.1 to 4.3 answer those three. Section 4.4 answers the harder question C3 raises. Sections 4.5 and 4.6 are two more I found while reading.

### 4.1 Net delta, or the two sides drawn separately

**Options.**

- **A. Net delta per bin**, one bar per row whose length is `|buy - sell|`.
- **B. Two bars per row**, buy and sell each at full length, back to back or stacked.

**Recommended: A, net delta.**

Rationale, and it is F12c's own argument applied one band over: the total is already drawn 65 px to the right, and `buy + sell` plus `buy - sell` recovers both sides exactly, so option B spends ink on a fact that is already on the row. F12c ruled that "putting it in both places spends the gutter twice on one fact" (`:1736-1737`); drawing buy and sell at full length beside a total bar is the same expenditure in the other direction. Option B also has to fit two quantities into 40 px whose interesting property is their difference, not their sizes.

**The cost, stated.** A bin with 500 buy against 500 sell and a bin with 5 against 5 both draw zero delta. The volume bar on the same row distinguishes them, which is exactly the paired reading the operator described at `:67-69`. The pairing is doing real work here, so this cost is only a cost if the two profiles are ever shown apart, which §4.3 forbids.

### 4.2 Session scoped, day scoped, or both

**Recommended: neither. The delta profile inherits `vpLookback` and gains no scope control of its own.**

This is not a preference, it is what C2 requires. The existing control already has eight positions (`overlaySettings.ts:25`): `SESSION`, seven fixed lookbacks from `30M` to `72H`, and `VISIBLE`. `SESSION` is the backend's session, `24H` is effectively day-scoped, and `VISIBLE` follows the viewport. Adding a second scope control would be a new setting for the profile, which C2 rules out, and it would create the question of what happens when the two disagree.

**The consequence is the whole of §5.** Under `SESSION` the data comes from `data.vp`, which is the backend's `VOLUME_PROFILE` frame, and that frame carries no per-bin data. So the default setting is the one setting that cannot draw a profile today. That forces work item V1.

### 4.3 Overlay the total profile, or sit beside it

**This is the question the layout study never drew** (finding 4), so it is answered here rather than inherited.

**Options.**

- **A. Beside**, splitting the ruled 105 px into a volume sub-band and a delta sub-band.
- **B. Overlaid**, both profiles sharing the full 105 px on the same anchor, the delta drawn over the volume at reduced height.
- **C. One bar**, length from total volume and colour from the sign of delta.

**Recommended: A, beside, at a 65 px / 40 px split inside the ruled 105 px band.**

Rationale. Option C is a single bar carrying two facts, which is elegant and is what several platforms do, but the operator explicitly described **two** profiles drawn at the same time and read together (`:67-69`), and F12c's "one unsigned total per bin" leaves no room for the total bar's own colour to carry delta. Option B fails on the sign: if the delta shares the volume profile's right anchor then it can only grow in the same direction, so its sign has to be carried by hue, and C3 then has nowhere to put the sign when greyscale is on. That is the trap §4.4 exists to avoid, and option A avoids it structurally.

**The exact geometry.**

```
| plot .......... | delta 40 | volume 65 | price axis 74 | ...
                    ^zero at                ^bars right-anchored here,
                     the sub-band centre     growing left
```

- **Volume sub-band, the right 65 px**, against the price axis. Bars right-anchored, growing left, exactly as options E and F of the layout study draw them (`gutter-contention.html:1319`, `:1342`, both pass `alignRight = true`). Max bar length 90% of the sub-band, following `:1129`.
- **Delta sub-band, the left 40 px**, against the plot. A 1 px vertical zero rule at its centre. Positive delta grows right toward the volume profile, negative grows left toward the plot. Max half-length 18 px.
- **VAH, POC and VAL tags** move from the band's left edge to the **volume sub-band's** left edge. In the study they sit at `left: 5px` of the band (`.ptag`, `:367-368`), which is the far end from the bars' anchor, where bars rarely reach. Moving them to `left: 45px` in band coordinates preserves that relationship exactly.

**VD2. Volume against the axis, delta against the plot, not the mirror.** Rationale: the drawing the operator ruled on shows the total-volume bars touching the price axis, and that is the only part of this arrangement anyone has actually seen; the mirror would un-anchor them for no gain. The alternative (delta against the axis) has one real advantage, that the tags would need no offset at all, and it is a one-constant change if the operator prefers it on sight.

**VD3. Both profiles share one scale, set by the volume profile's maximum in the window; a delta bar that would exceed 18 px clips at the sub-band edge.** Rationale: the two bars sit on the same row and a trader will compare their lengths, so independent normalisation would make that comparison a lie, and it would make a near-balanced session draw large deltas. The cost is that on a genuinely balanced session the delta profile is nearly flat, which is the true reading. Clipping is visible without a glyph, because a clipped bar touches the sub-band boundary.

### 4.4 Where greyscale puts the sign of a signed quantity

This is C3's real question, stated at `heatmap-architecture-decisions.md:694-696`: "Delta is signed: buy against sell, and its colour is carrying the sign, not the magnitude. Greyscale on a signed quantity has to find somewhere else to put the sign, which is a real design question."

**Options.**

| | Encoding | Verdict |
|---|---|---|
| **A** | **Sign is the growth direction about a zero rule.** Magnitude is length. Colour is free. | **Recommended** |
| B | Lightness ramp with a midpoint: zero is mid grey, buy lighter, sell darker | Reject |
| C | Two ramps distinguished by fill style: positive solid, negative hatched or outlined | Reject |
| D | Sign is vertical position within the row: positive in the upper half, negative in the lower | Reject |

**Recommended: A.**

The answer to "where does greyscale put the sign" is: **nowhere, because the sign was never in the colour.** Make the sign structural and the greyscale toggle becomes a pure palette swap that changes nothing about the geometry. Colour mode adds hue on top of a bar whose direction already says the sign, so the hue is redundant reinforcement rather than the sole carrier, which is the property that makes the toggle safe.

This is also the encoding a trader already reads in every footprint and DOM product, so it needs no learning.

Why the others fail:

- **B** puts sign on lightness against a dark chart background, where a dark bar reads as small rather than as negative. Worse, lightness is already carrying magnitude on the volume profile's greyscale two centimetres to the right, so the same visual channel would mean two different things on the same row. The register anticipates this exact failure at `:1755`: "a single-hue ramp means either a midpoint or two ramps".
- **C** needs hatching inside a bar roughly 12 px tall (74% of a row at the 16 px legibility floor) and as narrow as 2 px, which is not legible. It also collides with an occupied channel: the study already uses opacity to carry the value-area distinction (`.pbar { opacity: .34 }` against `.row.inva .pbar { opacity: 1 }`, `gutter-contention.html:363-364`).
- **D** encodes sign as vertical offset on an axis whose entire meaning is price, so a positive and a negative bin at the same price would draw at two different heights and read as two different prices. That is the one error a price-axis surface must not make.

**VD4. The delta profile's sign is carried by growth direction about a zero rule, in both palettes. The C3 greyscale toggle changes fill colour only and never moves the sign.**

> ⚠️ **RULED 2026-08-17, and it supersedes the arrangement VD1, VD2, VD3 and VD6 describe, which takes VD4's zero rule with it.** The operator produced the layout study's own band as the picture they want and described its two colours in their own words: *"green is the delta profile (abs), red is the volume profile"*, then confirmed it against the alternative with *"what I described"*. That is **one bar per row, right-anchored, whose full length is the unsigned volume total and inside which the delta profile is drawn coincident at `|delta|`**. It is an overlay of two profiles in one bar, not a bar split into two quantities, and not the two sub-bands this section built.
>
> **Nothing here is implemented. The instruction was to pause before implementation**, and the tree still draws the 65/40 arrangement. The working notes, the six measured divergences from the study and the open collision below are in `tasks/vp-dp-phase-b.md` under OPEN.
>
> **The study's own construction is NOT the alternative, because F12c already retired it.** `profileBand()` at `gutter-contention.html:1129-1139` sets the bar's length from volume and splits it into a **buy** child and a **sell** child. F12c, ruled by the operator on 2026-08-13 and quoted at section 1 item 3 of this plan, says the volume profile "does not draw buy against sell, either as two bars **or as one bar split into two colours**" (`heatmap-architecture-decisions.md:1758-1761`). That is the study's construction named exactly. So the study is the design of record for the band's **geometry, tags, opacities and ground**, and its bar **semantics** were superseded four days before the operator was asked about them. This entry existed as an open fork for one turn and it should not have: the ruling that closes it was already in the register, and re-deriving it from the picture is what made it look open. The operator's answer agrees with F12c.
>
> **What the overlay keeps of F12c.** The volume profile is still one unsigned total per bin, since it is the bar's whole length. The buy-against-sell question is still answered once, by the delta profile, which is F12c's stated reason. What changes is that the delta profile no longer needs 40 px of its own: it is drawn inside the volume bar, so the 105 px carries both and the tags return to `left + 5` as the study has them.
>
> **VD4 does not survive the move, and the replacement is the one thing still open.** With no zero rule there is no growth direction, and `|delta|` is unsigned, so the sign has nowhere structural to sit and lands in the colour. The operator ruled the colourway in the same message: the delta segment takes the chart's own up and down colours, `--bull` for positive and `--bear` for negative, over a greyscale volume remainder, **with an option to make it greyscale**. Under that option a `+310` row and a `-310` row draw identically. Section 4.4's table cannot resolve it, because B, C and D were rejected against a bar that had a zero rule; a fifth encoding that only the overlay makes available is the delta segment's **anchor end**, positive growing from the axis end and negative from the far end, which keeps the sign structural at no cost in width. Held for the operator with a recommendation rather than taken, because its product is a picture a trader reads. Detail and the recommendation in `tasks/vp-dp-phase-b.md`.
>
> **`data-updown="cb"` is unaffected either way** and is the colour-vision path. The delta segment reads `C.bull` and `C.bear`, which the palette re-tints at the token level, so the accessibility case never depends on the greyscale toggle.
>
> **The arrangement above was confirmed from a picture on 2026-08-18** and did not change: the operator drew the band as a grey volume bar per row, right-anchored, with a small coloured tip at the axis end, green on positive rows and red on negative ones. That is the overlay this box rules, and it is the picture the redraw is built to.
>
> **CLOSED 2026-08-18, and the close removes the toggle rather than picking a sign carrier.** The operator ruled *"greyscale on delta profile does not make sense, we'll remove it"*, given together with *"section 2: option A"*, which is the first of the three ways out held open above: the sign lives in the colour and VD4 is rewritten to say so. Removing the delta from the toggle then leaves the toggle with nothing to change, because the ruling of the day before already made the volume remainder grey by default, so **C3 goes with it and the band has one appearance rather than two**. With no greyscale state to enter, nothing can erase the sign, and the collision this box was opened to record cannot arise.
>
> **VD4 is replaced. The delta profile's sign is carried by the segment's colour, `--bull` for positive and `--bear` for negative, in every palette.** The anchor-end encoding of the paragraph above stays rejected and unbuilt; it is not held in reserve, because the thing it was insurance against no longer exists.
>
> **Both C3 settings die, and only one of them dies by this ruling.** `vpDeltaGrey` is removed because the operator removed it. `vpGrey` is removed as a consequence of the colourway ruled on 2026-08-17: its two states are grey and accent, that ruling makes grey the only volume appearance, and its other state is the arrangement the ruling replaced. That second half is a reading rather than a second ruling, and it is flagged here as one; if the operator wants an accent-coloured volume profile kept as an option, `vpGrey` survives and nothing else in this box changes.

### 4.5 F12b's two recorded placements for the resting bars

The brief asks that these be carried as open. Read against the rest of the register, I believe they are already settled and this is worth saying rather than leaving.

F12b at `:706-718` records two unruled alternatives: cob bars **to the right of** the price axis with the line labels further right again, or cob bars **behind** the price axis as a background layer. F12b revision 3 (`:1644-1654`) then ruled the band order as `plot + time axis | profile 105 | axis 74 | resting 90 | labels 110`, with "Resting bars get their own 90 px band, outside the axis. Right-anchored, growing left, with the size printed immediately to the left of each bar" and "The price axis is clean. No wash, no backdrop."

That is materially the first alternative, and it explicitly rejects the second (the "behind the axis" idea became revision 2's intensity wash, which revision 3 withdrew at `:1637-1642` after it was "rejected on sight by the person who asked for it"). Revision 5 then locked the arrangement (`:1707-1709`).

**VD5. This plan treats the F12b fork as closed in favour of the first alternative, by revisions 3 and 5.** Rationale: the later ruling describes the same arrangement and the register never revisited the earlier entry to say so. If the operator disagrees, nothing in this sprint moves: the resting band is not VP/DP work, and only the gutter redesign is affected.

### 4.6 What the narrow form draws

F12b rules the narrow-viewport fallback ("below roughly 1100 px of chart width the profile drops to an in-plot overlay", `:1665-1667`) but says nothing about the delta profile, because the delta profile is not drawn anywhere in the study. The register's own hedge, "roughly 1100 px", is preserved here; the exact breakpoint is **not measured and it matters**, since it decides how often each form is seen.

**VD6. The narrow form draws both profiles, with the same 65/40 geometry, in the last 105 px of the plot, at reduced alpha.** Rationale: one geometry, two placements. The breakpoint then changes only where the band is drawn and how strongly, not what is in it, which keeps a single layout function and a single set of tests. If it reads badly over the candles the fix is a lower alpha, not a second layout.

**VD7. The band rect is a parameter of the layout function from the first commit.** This is what makes VD6 nearly free and it is what makes the sequencing in §7 work. It is not speculative flexibility: both forms are ruled today, so the parameter is required today.

---

## 5. The data path, and the change that keeps buy and sell apart

### 5.1 The trace, end to end

**Live path.** `main.py:5184-5198` broadcasts every 30 s, then `serializers.py:700-733` builds the payload, then the frontend handler at `useOverlayData.ts:329` sets `data.vp`. **Per-bin data: absent at the source.**

**Persisted path.** `tracker.snapshot()` (`tracker.py:286-294`) produces the four-field buckets, written at `main.py:4113-4120` and `main.py:2230-2234` only, so the newest row is the **prior completed session**.

**History read path.** `history_api.py:416-429` passes `price_buckets` through untouched, capped at 10 rows (`:95-98`), then `hydrate.ts:256-284` reads them, and at `:278-282` uses them **only** to derive the bin width, then discards them.

**Client path.** `MinuteBar` carries `bidVolume` and `askVolume` (`engine/types.ts:22-23`), then `computeClientVp` splits them (`vpProfile.ts:108-110`), then sums them into one map (`:121-123`).

### 5.2 The finding

**The backend does ship buy and sell apart, on the REST-shaped history path, and does not ship them at all on the live path. The chart frontend drops them on both.** So the answer to the brief's question is: the aggregation is a frontend drop for the history path, and a backend omission for the live path. Both need a change, and they are separate work items.

### 5.3 Filling the SESSION gap

Under the recommended §4.2 (inherit `vpLookback`), `SESSION` is the default and it has no bins. Three ways to fix it:

- **A. Extend the live `VOLUME_PROFILE` frame with `price_buckets`.** The tracker already holds the data; `get_state()` simply omits what `snapshot()` includes.
- **B. Client-compute the SESSION profile too**, from loaded minute bars filtered to the session window.
- **C. Draw bars from the client computation under every lookback while keeping `data.vp` for the levels under SESSION.**

**Recommended: A.**

B and C are the same defect wearing different clothes. Under either, the bars would be a client approximation while the POC, VAH and VAL lines beside them stay backend-authoritative, so the picture would contain two profiles that disagree, with nothing on screen to say so. The existing code is explicit that a client-computed profile is an approximation: `resolveVp` marks every non-SESSION result `'APPROX'` or `'PARTIAL'` (`useOverlayData.ts:143`). Silently making the default setting approximate while its own labels are exact is the kind of quiet inconsistency this repo's marker discipline exists to prevent.

A is a small change to code that already exists twenty lines apart in the same file.

**VD8. Extend the live frame, using the same bucket shape the snapshot and the history API already use: `{price, volume, buy_volume, sell_volume}`.** Rationale: `history_api.py:416-429` ships that shape, `parseBuckets` in `useStructureHistory.ts:89-100` already reads it, and inventing a compact wire form for the same fact would need a second parser and would violate replace-do-not-accumulate for a few kilobytes.

**The byte cost, honestly.** GC measured 41 buckets on a fully covered session (`work-inventory.md:1434-1459`), so roughly 3 to 4 KB of JSON every 30 seconds per product. That is small against `PAGE_BYTE_BUDGET = 240 * 1024`.

✅ **Measured 2026-08-17 and the estimate held. See §2.7 and `tasks/vp-dp-phase-a.md`.** The widest profile on any product across every recorded session is 84 buckets at 6,207 bytes, so the worst case is 2.5% of the page budget. ES and NQ came back *below* their truncated figures rather than above them; §2.7 carries why.

### 5.4 The shape the frontend carries

**VD9. `VpBin` is `{price, volume, delta}`, converted at each producer's boundary.**

```ts
export interface VpBin {
  /** house grid price (the bin's rounded value). */
  price: number;
  /** buy + sell, summed AFTER the per-side spread. */
  volume: number;
  /** buy - sell, per bin. */
  delta: number;
}
```

Rationale: `buy` and `sell` are exactly recoverable as `(volume +/- delta) / 2`, so three numbers are complete, and the render module then never sees the wire's naming. `VpLive` gains `bins: VpBin[]`.

**The F12c constraint on this conversion is load-bearing and easy to get wrong.** From `:1748-1752`:

> `vpProfile.ts:106-123` keeps computing `buy` and `sell` separately and spreading each side through the bin grid independently. That is not a split *view*, it is how `seed_bar` distributes volume, and **the two sides' remainders divide differently, so summing after the spread is not the same number as spreading the sum.**

So `volume` must be computed as `buy + sell` per bin **after** both sides are spread, never by spreading a summed total. The existing test at `vpProfile.test.ts:52-62` already pins this for the total; V1 extends it to pin it for the delta.

---

## 6. Work items, ordered, red before green

Red before green is binding for behaviour changes in this repo (`AGENTS.md`). Each item below names the failing test, what it must fail on, and the mutation that proves the guard is load-bearing.

**Gates.** Frontend: `cd frontend; npx vitest run`, `npx tsc -b --force` (plain `--noEmit` typechecks nothing here, see `docs/chart-drawing-tools-spec.md:265-266`), `npm run lint` against the 16 pre-existing errors, `npm run build`. Backend: `PYTHONPATH=src python -m pytest tests -q` and `python -m ruff check src scripts tests`. Note `npm run test` is vitest in **watch** mode (`frontend/package.json:10`); use `npx vitest run` for a one-shot.

### Phase A. The profile, in the in-plot form. Ships alone and is useful alone.

---

**V1. Live `VOLUME_PROFILE` frame carries `price_buckets`.**

*Files:* `src/booksmart/indicators/volume_profile/tracker.py` (`get_state`, `:216-274`), `src/booksmart/websocket/serializers.py` (`serialize_volume_profile_state`, `:700-733`).

*Change:* `get_state()` gains a `price_buckets` key built the same way `snapshot()` builds it (`:286-294`); factor the comprehension into one private helper so the two cannot drift. `serialize_volume_profile_state` passes it into the payload.

*Before the change:* run the bucket-count measurement against production for ES and NQ on a fully covered session, and record it in the work item. This is the "not measured and it matters" from §5.3.

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb \
  psql -U booksmart -d booksmart -c \
  "select instrument, date, jsonb_array_length(price_buckets::jsonb) \
   from volume_profile_snapshots order by date desc limit 12;"
```

(The database is `booksmart`, not `booksmart_data`; `AGENTS.md` records that trap. Adjust the column type cast if `price_buckets` is already `jsonb`.)

*Red test:* new case in the existing tracker test module asserting `get_state()["price_buckets"]` equals `snapshot()["price_buckets"]` for a tracker fed three known trades. Fails on `KeyError`.

*Second red test:* a serializer test asserting the emitted payload carries the buckets with all four fields for a non-empty profile. Fails on the missing key.

*Mutation:* have `get_state` emit `{price, volume}` only. The serializer test must fail on the missing `buy_volume`.

*Verify:* `PYTHONPATH=src python -m pytest tests -q` and `python -m ruff check src scripts tests`.

**This item touches the live emission path. See §9.**

---

**V2. `computeClientVp` returns per-bin volume and delta.**

*Files:* `frontend/src/features/chart/overlays/vpProfile.ts`, `frontend/src/features/chart/overlays/vpProfile.test.ts`.

*Change:* replace the single `bins` map at `:100` with two maps (or one map of a `{buy, sell}` pair), keep both `spreadSide` calls at `:121-123` exactly as they are, and emit `bins: VpBin[]` sorted by price with `volume = buy + sell` and `delta = buy - sell`. **The POC and value-area computation keeps operating on the total and does not change**, so all five existing tests stay green unmodified.

*Red test 1, the basic shape:* one bar, `bidVolume: 6`, `askVolume: 2`, bin 1, single bin at price 10. Assert `vp.bins` equals `[{price: 10, volume: 8, delta: 4}]`. Fails because `bins` does not exist.

*Red test 2, the F12c per-side spread, the important one:* reuse the exact fixture at `vpProfile.test.ts:52-62` (low 10, high 12, close 11, buy 2, sell 2, bin 1). Assert `vp.bins` is exactly `[{price: 11, volume: 4, delta: 0}]`, with bins 10 and 12 **absent**. A summed-then-spread implementation would produce three bins of 1, 2, 1.

*Red test 3, delta survives the spread:* one bar, low 10, high 12, close 11, `bidVolume: 3`, `askVolume: 1`, bin 1. Buy floor-shares 1 to each of the three bins with remainder 0; sell floor-shares 0 with its whole remainder of 1 landing on the close bin. Assert deltas of `+1`, `0`, `+1` at prices 10, 11, 12. Pins that delta is per bin after the spread, not derived from bar-level totals.

*Mutations:* (a) flip to `delta: sell - buy`, test 1 fails; (b) collapse back to one shared map, test 2 fails; (c) compute delta as `(bar.bidVolume - bar.askVolume)` distributed uniformly, test 3 fails.

*Verify:* `cd frontend; npx vitest run src/features/chart/overlays/vpProfile.test.ts`.

---

**V3. `VpLive` carries bins, and hydrate stops discarding them.**

*Files:* `frontend/src/features/chart/overlays/data.ts` (`VpLive`, `:30-38`), `frontend/src/features/chart/overlays/hydrate.ts` (`applyVolumeProfile`, `:256-284`), `frontend/src/features/chart/useOverlayData.hydrate.test.tsx`.

*Change:* `VpLive` gains `bins: VpBin[]`. `applyVolumeProfile` maps `newest.price_buckets` into `VpBin[]` alongside the existing `deriveBinWidth` call at `:281`; the frame handler at `useOverlayData.ts:329` does the same for the live payload from V1. Both do the `{buy_volume, sell_volume}` to `delta` conversion at the boundary.

*Red test:* extend the hydrate test with a snapshot fixture whose `price_buckets` carry asymmetric buy and sell, and assert `data.vp.bins` is populated with the right signs. Fails because `bins` is undefined.

*Second red test:* a malformed bucket (missing `sell_volume`, a string price) is dropped rather than producing `NaN`. This mirrors the defensive parse already in `parseBuckets` (`useStructureHistory.ts:89-100`) and matters because the payload crosses the wire.

*Mutation:* drop the boundary conversion and pass `buy_volume` straight through as `delta`. The sign assertion fails.

*Verify:* `cd frontend; npx vitest run src/features/chart/useOverlayData.hydrate.test.tsx`.

---

**V4. Three settings in the existing gear.**

*Files:* `frontend/src/store/overlaySettings.ts` (`KeyLevelsGear` `:32-41`, `OVERLAY_DEFAULTS` `:123`, `withOverlayDefaults` `:188-194`), `frontend/src/store/overlaySettings.test.ts`, `frontend/src/features/chart/OverlayPopover.tsx` (`:196-208`), `frontend/src/features/chart/OverlayPopover.test.tsx`.

*Change:* `KeyLevelsGear` gains three optional booleans, following the `history?` and `minSize?` precedent so **no store version bump and no `defaultsRev` change are needed** (`overlaySettings.ts:209-212` documents that precedent):

```ts
  /** draw the volume + delta profile band. */
  vpProfileBand?: boolean;
  /** C3: greyscale palette for the VOLUME profile. */
  vpGrey?: boolean;
  /** C3: greyscale palette for the DELTA profile, set independently of vpGrey. */
  vpDeltaGrey?: boolean;
```

Defaults: `vpProfileBand: true`, `vpGrey: false`, `vpDeltaGrey: false`. Each takes a literal fallback in the coercer's `keyLevelsGear` block. Three `Check` controls go into `OverlayPopover.tsx` directly under the VOLUME PROFILE LOOKBACK select at `:196-208`, using the existing `GearLabel` and `Check` primitives (`:368-389`).

**VD10. `vpProfileBand` defaults on.** Rationale: this is the requested feature and defaulting it off ships it invisible. It is a gear sub-toggle like `showLiquidity`, not a new master toggle, so C2 is satisfied.

**VD11. There is no separate on/off for the delta profile.** Rationale: the operator asked for the pair, read together; a separate toggle is a setting nobody requested. One line to add later if wanted.

*Red test:* in `overlaySettings.test.ts`, assert `withOverlayDefaults({keyLevelsGear: {vpGrey: 'yes' as unknown as boolean}})` yields `vpGrey === false`, and that setting `vpGrey: true` leaves `vpDeltaGrey === false`. The second assertion is the one that pins C3's independence requirement. Fails on `undefined`.

*Second red test:* a persisted blob with no `defaultsRev` and no VP fields still comes back with `vpProfileBand === true`, proving existing stored settings pick up the new default rather than being re-based away.

*Third red test:* in `OverlayPopover.test.tsx`, toggling the volume greyscale control does not change the delta greyscale value in the store.

*Mutation:* wire both toggles to one store field. The independence assertions fail.

*Verify:* `cd frontend; npx vitest run src/store/overlaySettings.test.ts src/features/chart/OverlayPopover.test.tsx`.

---

**V5. The band layout function, pure and tested.**

*Files:* new `frontend/src/features/chart/engine/profileBand.ts`, new `frontend/src/features/chart/engine/profileBand.test.ts`.

**This sprint creates the file and owns all of it.** The gutter redesign's G12 also created it and was deleted in the 2026-08-13 reconciliation, so there is nothing to extend and nothing to merge with. The container concerns G12 held (value-area opacity, the taller POC bar, the three name tags) are already specified below and in V9. The gutter plan supplies the band rect and the `profileInline` flag through its `bands()` function and draws nothing inside the slot.

*Change:* export a pure function that takes the band rect, the bins, the POC/VAH/VAL, the y map and the palette flags, and returns the rects and tags to draw. No canvas, no DOM, so it is fully testable.

```ts
export interface ProfileBandRect { x: number; y: number; w: number; h: number; kind: 'vol' | 'delta'; strong: boolean; sign: -1 | 0 | 1; }
export function profileBandLayout(input: ProfileBandInput): { bars: ProfileBandRect[]; zeroRuleX: number; tags: ProfileTag[] };
```

Geometry, per §4.3 and VD3:
- Sub-band split: volume 65 px right, delta 40 px left, of the 105 px rect.
- Row extent per bin: `px2y(price + binSize/2)` to `px2y(price - binSize/2)`; bar height `max(1, extent * 0.74 - 1)`, POC row `0.88` (the study's proportions, `gutter-contention.html:360`, `:365`, carried as the study's values not as a ruling).
- Scale: one px-per-contract for both, set by `0.9 * 65 / maxVolume`. Delta half-length clipped at 18 px.
- `strong` is `price >= val && price <= vah` (full alpha) against outside (the study's `.34`, `:363-364`).
- Bins outside `[lo, hi]` are culled, matching the engine's off-range rule (`levelsOverlay.ts:10-12`, `:26`).

*Red test 1:* a three-bin fixture with a known POC produces three volume bars, right-anchored at the sub-band's right edge, with the POC bar taller than the others. Fails because the module does not exist.

*Red test 2, the C3 pin:* the same fixture with `vpDeltaGrey: true` produces **byte-identical rect geometry** to `vpDeltaGrey: false`, differing only in the returned colour. This is the test that pins VD4, that greyscale never moves the sign.

*Red test 3, the sign pin:* a bin with negative delta produces a rect whose `x + w === zeroRuleX` (it ends at the rule, having grown left), and a positive bin produces `x === zeroRuleX`. Pins that the sign is structural.

*Red test 4, the value-area pin:* a bin outside `[val, vah]` returns `strong: false`; one inside returns `strong: true`; the POC bin returns a taller `h` than its neighbours.

*Red test 5, the shared-scale pin:* a bin whose `|delta|` equals its `volume` (one-sided) produces a delta bar clipped at exactly 18 px while its volume bar is longer. Pins VD3 against the independent-normalisation implementation, which would draw them equal.

*Mutations:* (a) normalise delta by `maxAbsDelta`, test 5 fails; (b) make the greyscale branch also change the anchor, test 2 fails; (c) drop the value-area gate so every bar is strong, test 4 fails.

*Verify:* `cd frontend; npx vitest run src/features/chart/engine/profileBand.test.ts`.

---

**V6. Compose the band spec, and draw it.**

*Files:* `frontend/src/features/chart/overlays/compose.ts`, `frontend/src/features/chart/engine/types.ts` (`LevelsData`, `:127-144`), `frontend/src/features/chart/engine/profileBand.ts` (the draw half), `frontend/src/features/chart/engine/ChartEngine.ts:943`.

*Change:*
- `LevelsData` gains `vpBand?: VpBandSpec | null`, where `VpBandSpec` carries the bins, the three levels, and the three resolved gear booleans.
- `composeLevels` builds it from the `vp` it already receives plus `settings.keyLevelsGear`, returning `null` when `vpProfileBand` is off or `bins` is empty. Settings resolution stays in compose, where every other gear is resolved, so `OverlayFlags` (`engine/types.ts:147-155`) is not touched and no new master toggle appears.

**`vpBand` is also the gutter redesign's gate**, by the 2026-08-13 reconciliation: its revised GD2 reads `levels.vpBand !== null && W >= PROFILE_MIN_W` and it adds no payload field of its own. So this null-return is load-bearing for both plans, and returning an empty `VpBandSpec` rather than `null` when the gear is off would silently give the gutter a 379 px layout with nothing in it.

⚠️ **`VpBandSpec`'s three levels are NOT the gutter plan's dedicated three-level field, and the two must not be merged.** That plan's G13 puts POC, VAH and VAL on the levels payload separately, because its §7.3 rules the `[4, 4]` dashing applies whether or not the band is present, while `vpBand` is null exactly when it is not. The two read the same `vp` source so they cannot disagree; the only failure available is someone deleting one as redundant, and G13 carries a mutation test for that. `VpBandSpec`'s copy exists for the value-area classification in V5 and the tags in V9, both of which only run when the band is drawn.
- `drawProfileBand(dc)` is called from `ChartEngine.draw()` **immediately before `drawLevelLines(dc)` at `:943`**, that is, in the pre-price layer.

**VD12. Pre-price layer, not the `registerOverlay` seam.** Rationale: registered overlays draw at `ChartEngine.ts:1014`, after the candles and after `drawLargeTrades`. F12b revision 4 requires the VAH, POC and VAL dashed lines to be visible across the band (`:1688-1690`), and those lines are drawn by `drawLevelLines` at `:943`. A registered overlay would paint over them. Drawing the bars first also puts the in-plot form behind the candles, which reads better than over them.

*Red test:* a `ChartEngine` draw test asserting that with a populated `vpBand` the canvas receives `fillRect` calls inside the band region, and none when `vpProfileBand` is false. `frontend/src/features/chart/overlays/draw.test.ts` is the precedent for the canvas mock.

*Second red test:* a compose test asserting `vpBand` is `null` when the gear is off and non-null when it is on, so the gate is in compose and not only in the renderer.

*Mutation:* move the `drawProfileBand` call to after `drawLevelLines`. Add an ordering assertion to the draw test (the band's `fillRect` is recorded before the levels' `stroke`) so this mutation is caught; without that assertion the ordering is untested and the rev-4 requirement is unpinned.

*Verify:* `cd frontend; npx vitest run` then `npx tsc -b --force` then `npm run build`.

---

**End of Phase A.** At this point the chart draws both profiles in the last 105 px of the plot, under every lookback including SESSION, with three working settings. That is a complete, useful, shippable feature and it is also exactly the ruled narrow-viewport form (`:1665-1667`), so shipping it first is not a stopgap.

### Phase B. Move the band into the gutter. Blocked on the gutter redesign.

> **UNBLOCKED 2026-08-17, and here is exactly what the gutter redesign handed over.** That plan closed at its G14 full gate (`docs/chart-gutter-redesign-plan.md`, log at `tasks/chart-gutter-redesign.md`). Its trace pass reported the profile band's contents as the one thing section 1 asked for that its diff does not deliver, which is correct and is by the 2026-08-13 reconciliation: the contents are this sprint's. This note enumerates the residue so Phase B starts from a list rather than from a rediscovery.
>
> **What already arrived, ahead of schedule.** V7's rect handover is done. The gutter plan's F1 review fix made `drawProfileBand` read its right edge off `bands()` rather than computing it from `gut`, because the wide arm was reserving 105 px that nothing drew into. `ChartEngine.test.ts:1749` pins "draws into the reserved column on the wide arm, not over the candles". So V7's call-site change is already in the tree, and V7's own red test (the geometry contract assertion that `105 + 74` fits inside `GUT`) is satisfied by G4's band-driven layout rather than by anything Phase B will write. Re-read V7 against the tree before writing its test; the item as specified is partly banked.
>
> **What is genuinely still owed, and it is three things.**
>
> 1. **The three name tags are computed and never drawn (V9).** `profileBandLayout` already returns `tags: ProfileTag[]`, positioned at `tagX = right - VOL_W + TAG_INSET`, and `drawProfileBand` destructures `{ bars, zeroRuleX }` and drops them on the floor. V9 is therefore a draw-pass addition plus the conditional `pushGutter` exclusion, not a layout computation. The exclusion's conditionality is the warning three paragraphs down and it has not changed.
>
> 2. **`INLINE_ALPHA` is applied unconditionally, including on the wide arm (V7).** `profileBand.ts` dims every bar by `INLINE_ALPHA = 0.6` regardless of which arm is drawing, and its own comment says the gutter form wants full alpha. This is why the reserved column currently reads as the dimmed Phase A form sitting in a full-width slot. Parameterise it on the arm; the operator ruled on 2026-08-17 that the wide arm is deliberately live before Phase B, so this is a look to correct rather than a breakpoint to close (`docs/chart-gutter-redesign-plan.md` §10).
> 3. **`PROFILE_W` and `BAND_W` are still two copies of 105 (V7).** One in `engine/bands.ts`, one in `engine/profileBand.ts`, pinned equal by `bands.test.ts` rather than unified. The F1 note in the gutter log records that the handover is the point at which they were scheduled to stop being two copies, and it did not happen there.
>
> ✅ **Items 2 and 3 are closed at `9e5fc7e`, red at `1e22c38`. Item 1 remains, and it is V9.** The list above is the shape Phase B was handed over in and is kept as written. What V7 actually wrote is not the red test specified for it at `:571` below: `GUT` no longer exists for that assertion to fail against, so pinning it would have pinned G4's work rather than V7's, which is what the paragraph three above predicted. It wrote the two halves that were genuinely still owed, one test each.
>
> **Two operator items are inherited with the band, both ruled 2026-08-17 and neither blocking.** The label descriptors truncating in the 90 px field was ruled twice: the annotations were shortened at the source (`de3488b`), and when the widened G8 probe showed that a spelled-out structural name plus one honest annotation still did not fit, the names themselves were cut to the register `PDH` and `PDL` already set (`102ee55`, `SESSION HIGH` to `HOD`, `WEEKLY HIGH` to `WKH`). What survives is measured, not estimated: `PD POC · NAKED` wants 98 px against the 90 px field at `xl`, which is accepted rather than fixed, and the maximal stacks ellipse as ruled. And the wide arm is live on purpose, which is item 2 above.
>
> **One thing V8 should check before it starts.** It extends the three level lines across the band; the gutter plan's G13 already dashes those same three lines at `[4, 4]` off `LevelLine.va`, which is a payload field distinct from `VpBandSpec`'s copy of the same prices. Read `va` rather than adding a third source of the trio's identity.

**V7. Adopt the 105 px gutter slot.**

*Blocked on:* ~~the gutter redesign widening `GUT` and publishing the band rect. See §7.~~ **Delivered 2026-08-17; see the note above, which also records that this item is partly banked already.**

*Change:* pass the gutter rect into `profileBandLayout` instead of the in-plot rect, chosen on the width breakpoint. Because of VD7 this is a call-site change, not a layout change.

*Red test:* a geometry contract test in the style of `frontend/src/features/chart/chartLayout.contract.test.ts`, which reads constants out of the source with regexes and asserts both were found and are `> 0` before asserting the relationship (that premise check is what stops two zeroes agreeing). Assert the profile band constant plus the axis width does not exceed `GUT`. Fails today because `GUT = 136` and `105 + 74 = 179`.

**V8. Extend the three level lines across the band.**

*Files:* `frontend/src/features/chart/engine/levelsOverlay.ts` (the `hline` calls for VAH, POC and VAL).

*Change:* ~~pass `x1 = W - gut + bandWidth` for those three lines only~~, per F12b revision 4 (`:1688-1690`). Every other line still stops at `W - gut` (`levelsOverlay.ts:63`).

> **DEPARTED FROM AS SPECIFIED, and the specified form is a defect. Delivered 2026-08-17 at `6db91d2`.** The end-x is read off `bands().profileX1` and not off `W - gut + bandWidth`. Those are not the same pixel: on the narrow arm `W - gut` IS `plotW` and `plotW + 105` lands inside the price axis and the resting column, so the literal form paints 105 px of dashed line across the axis at every pane width below `PROFILE_MIN_W`. The narrow-arm case in `ChartEngine.test.ts` exists for exactly this and is the only test that catches it.

*Red test:* assert the VAH line's `lineTo` x exceeds `W - gut` while a GEX line's does not. **Written as three cases rather than one, because the single case above passes for a draw pass that extends everything: the wide arm crosses and exactly three lines do, the same five levels with `va` dropped cross nothing, and the narrow arm extends nothing at all.**

**V9. VAH, POC and VAL tags inside the band.**

> **RULED 2026-08-17: the trio's annotations are dropped, not relocated.** The item as written moves
> three NAMES into the band, and the band tag is the bare literal `'POC'`. But the chip it replaces
> carries the DESCRIPTOR, and a trio level can pick up ` +RESTING` from the COB merge
> (`overlays/keyLevels.ts:207`) and ` · NAKED` from the naked pass (`:215`), so `POC +RESTING ·
> NAKED` is producible. The tag has about 60 px to the band's right edge (`tagX = right - VOL_W +
> TAG_INSET`), which holds a three-letter name and nothing else; the volume bars reach 58.5 px in
> from that same edge, so any longer tag needs a solid backing over the profile it labels.
>
> The operator ruled that these two annotations are not ones they read on a VP/DP level. **So the
> chip goes entirely and the annotations go with it. No chip stays behind on the row in any form.**
> What that costs, stated so nobody rediscovers it as a bug: `· NAKED` has no other visual anywhere
> on the chart and is genuinely gone for these three. `+RESTING` is not lost, because it is the D9
> dedup marker for a resting block at that price and G6's resting band already draws that block at
> the same y in its own column.
>
> The rejected alternative was a chip carrying the annotation without the name, on the reasoning
> that the tag supplies the name at the same y. It would also have left a nameless `NAKED` chip in
> one case: the exclusion condition below is `vpBand !== null`, while `drawProfileBand` returns
> early when no bin is visible (`engine/profileBand.ts:243`), so a composed-but-empty band gives a
> chip with no tag beside it. Dropping the chip removes that edge rather than accepting it.

*Change:* the three names move out of the DOM label gutter (`ChartEngine.renderGutter`, `:1103-1147`) and are drawn inside the band by `drawProfileBand`, with the solid backing and no outline (F12b revision 4, `:1685-1687`), POC in its own colour. The label gutter then holds only GEX HI, PDH, PDL and SESSION LOW (`:1659-1660`).

**The `pushGutter` exclusion is this item's, by the 2026-08-13 reconciliation.** The gutter redesign's §7.4 specified it too and has handed it over, because it is the same edit as moving the names in and cannot be verified without them.

⚠️ **The exclusion is conditional, and reading the sentence above as unconditional loses the three names entirely.** Exclude only when `vpBand !== null`; with the gear off there is no band to name them in and they must keep their chips exactly as today. Both viewport arms draw the band whenever the gear is on (VD6 puts the narrow form in the last 105 px of the plot), so the gear is the only condition that matters.

*Red test:* assert the gutter items pushed via `pushGutter` no longer contain POC, VAH or VAL, and that the band's tag list does.

*Second red test, pinning the conditional:* with `vpProfileBand` off, all three are still pushed to the gutter. Without it the exclusion can be written unconditionally and nothing fails.

> **DELIVERED 2026-08-17 at `b5b5497`, red at `a25e1d5` and `d6f10e7`. Written as four cases rather than two, and the two extra ones are not padding.** The specified pair pins which names appear and which chips survive, which is two of the three things the layout study rules; a name drawn in one flat ink over no backing passes both. So the colour split is asserted (`C.acc` for POC, `C.mid` for VAH and VAL) and so is the backing, which is the part that has a stated reason: it punches the hole the dashed line reads through, which is why the study gives the tag no border. **The mapping is VD13's and not the study's**, corrected after the V9 review; the study gives the names `--plot-ink` and §6.1 below departs from it. It is also not "the pair the lines already stroke in", which is what this paragraph and two code comments first said: the trio's lines take `C.bull`/`C.bear` by `cls` (`levelsOverlay.ts:83`), and 0.95 against 0.55 is their ALPHA pair, a different axis.
>
> **Two of the study's `.ptag` values are deliberately not carried, and the reason is recorded at the constants in `profileBand.ts` rather than only here.** The `.06em` tracking, because `letterSpacing` is not in the 2D context this engine draws through; and the 3 px `border-radius`, because a rounded corner costs a path per tag per frame and is invisible on an 11 px box.
>
> **The shipped condition is TRUTHINESS, not the `!== null` this item specifies twice at `:602` and `:610`, and here the spec is the defect.** `undefined` is a producible state for `vpBand` and `undefined !== null` is true, so the literal form strips all three names with no band to replace them, which is exactly the failure the warning above exists to prevent. Same shape as V8's departure at `:579`.
>
> **`composeVpBand` returns `null` rather than an empty spec when the profile carries no bins** (`overlays/compose.ts:99-101`), so the condition also covers the composed-but-empty case the ruling above worries about, and the nameless-chip edge cannot occur. Stronger than that, and measured after the review asked: `poc`, `vah` and `val` are bin prices and every bin carries volume above zero, so a trio price inside the visible range implies a visible bin, which implies bars. There is no truthy-band-with-no-tag state either.

> **REVIEWED and REWORKED 2026-08-17. `docs/vp-dp-phase-b-v9-review.md`, verdict NEEDS-FIXES with three majors, all three fixed at `1f105e2`, red at `b99ca0a`.** All three were things the four cases above could not see, and two of them were losses rather than blemishes.
>
> **Z-order.** VD12 puts the band before `drawLevelLines`, and the tags were inside the band pass, so each name was struck through by the very dashed line it names. The tag draw is now its own exported pass, `drawProfileTags`, called after the lines; the study has that order (`.ptag` z-index 2 over `.pline` z-index 1) and the absent outline depends on it, since a hole can only be punched in something already painted. Pinned twice on purpose: `draw.test.ts` pins the contract and `ChartEngine.test.ts` pins the CALL SITE, because the defect was in the call site alone and the contract test calls the two functions itself.
>
> **The provenance marker, and this one revises the RULED blockquote above.** That ruling drops the trio's chip on a list of two annotations, `+RESTING` and `· NAKED`. There is a third and it is not a level attribute: `composeKeyLevels` appends ` · APPROX`, ` · PARTIAL` or ` · SESSION` to these three descriptors and to nothing else on the pane (`overlays/keyLevels.ts:103`), and the chip was its only surface. `SESSION` is the sharp one, since it means the requested lookback held no bars and the session profile was substituted, which `useOverlayData.ts:138-141` marks precisely so a stale window is not passed off as the window the trader asked for. Interim, pending the operator: **a profile carrying a marker keeps the old gutter behaviour and draws no tags**, so the marker still reaches the trader and no name appears twice. The marker moves onto `VpBandSpec` as `mark`, since it describes the profile rather than the three prices.
>
> **Tag collision.** The backings are opaque and share one x, so two prices within a tag height destroyed a name outright, last drawn wins; VAH and VAL converge as the visible range grows, which is what the 24H and 72H lookbacks in the same gear do. `drawProfileTags` now runs the same forward separation the chips have had since G8, over three items, sorted by y so it holds whichever way the caller's `px2y` runs. The accepted cost is recorded at the code: a separated tag sits up to one tag height off its line, and only where leaving it would have erased a name.

**With V9 delivered and reworked, Phase B's implementation is complete.** V7 at `9e5fc7e`, V8 at `6db91d2`, V9 at `b5b5497` plus its review rework. V7 and V8 were reviewed together (`docs/vp-dp-phase-b-v7-v8-review.md`, PASS, six minors, all applied). Two items are open and both are the operator's, not the code's: whether VAH and VAL, stroked at `0.55`, stay legible over the value-area bars V7 raised to full alpha; and what surface the provenance marker should get, which decides whether a marked profile can take the tags after all. Neither can be settled headlessly.

### 6.1 Palette, using only tokens that exist

`readTokens()` (`engine/tokens.ts:27-40`) provides `bull`, `bear`, `acc`, `mid`, `ink`, `low`. The study's `--heat-*`, `--bid` and `--ask` are not in `ChartTokens`.

**VD13. No new tokens and no CSS change.**

| | Colour mode | Greyscale mode |
|---|---|---|
| Volume bars | `C.acc`, alpha 0.34 outside the value area / 1.0 inside | `C.mid`, same alphas |
| POC bar | `C.acc` full | `C.ink` full |
| Delta positive | `C.bull` | `C.ink` |
| Delta negative | `C.bear` | `C.ink` |
| Zero rule | `C.line` | `C.line` |
| VAH / VAL tags | `C.mid` | unchanged by either toggle |

The greyscale toggles change the fill string and nothing else, which is what red test 2 of V5 pins. VAH and VAL tags are not affected by either toggle, because C3 governs the profiles' colour, not the level names.

---

## 7. Sequencing against the heatmap, and against the gutter redesign

### 7.1 The register's claim, verified

`heatmap-architecture-decisions.md:703-704` says C3 "belongs to the parked volume/delta profile sprint and does not touch anything on the heatmap critical path". `heatmap-feasibility.md:2832-2833` says "The profile itself is a separate sprint and can ship before, after or without the heatmap. What the heatmap work needs from it is the space allocation above, not the implementation."

**The claim holds for code and for data, and fails for layout.** Taking the three separately:

- **Code: decoupled, confirmed.** The heatmap renders inside the plot band in every arrangement considered (`:1590-1591`). The profile renders in the gutter, or in the last 105 px of the plot in the narrow form. The heatmap is texture work; the profile is 2D-pass work. They share the single `draw()` pass and the single canvas, which is a shared resource but not a shared module, and F12b explicitly calls the two alternatives "2D-pass work in the existing gutter region, not heatmap-texture work" (`:716-717`). No file in §6 is a heatmap file.
- **Data: decoupled, confirmed.** The heatmap consumes book depth from the MBP path. The profile consumes traded volume from `VolumeProfileTracker` and `MinuteBar`. Nothing in §5's trace touches an order-book message.
- **Layout: coupled, and this is the finding.** Both features assume the ruled 379 px of right-side chrome (`:1662-1663`). Today `GUT = 136` (`ChartEngine.ts:47`) and the price labels draw at `W - gut + 8` (`:883`), so **the ruled 105 px profile band plus the 74 px axis needs 179 px and there is not room for it.** The gutter form of this sprint literally cannot be drawn against today's constants.

So the register's own sentence at `:2832-2833` is precise and correct: what is shared is the space allocation, not the implementation. The word "heatmap" in that claim is doing less work than it looks, because the space allocation is not the heatmap's either. It belongs to a third piece of work.

### 7.2 The real dependency is the gutter redesign, not the heatmap

The band order, the axis ladder, the resting band and the label gutter are a chart-chrome sprint of their own. As of 2026-08-13 a separate planning effort is in flight for exactly that surface. This sprint must not touch `GUT`, `yLabels` or the resting bars, or the two will collide on `ChartEngine.ts` and `chartLayout.contract.test.ts`, on a working tree that two sessions share with no branches.

**VD14. This sprint owns the profile's contents and its in-plot form. The gutter redesign owns `GUT`, the band allocation, the price-axis ladder, the resting band, the label gutter and the per-label dash. Phase B is this sprint's adaptation once the gutter redesign publishes the band rect.**

**Sharpened by the 2026-08-13 reconciliation, which moved the boundary rather than restating it.** "Contents" now means the whole of `profileBand.ts` and everything drawn inside the 105 px slot, because that plan's G12 is deleted; it builds the **slot**, not the container. Two things move the other way: the `[4, 4]` dashing of the three level lines and the dedicated levels-payload field it reads are the gutter plan's G13, since §7.3 there rules the dashing unconditional and this sprint's `vpBand` is not. The full ruling is at the end of `docs/chart-gutter-redesign-plan.md`.

### 7.3 What that hands off, specifically

The gutter redesign owns, and this sprint must not touch:

- `GUT` in `ChartEngine.ts:45-54`, and its reconciliation (or continued deliberate non-reconciliation) with the 128 px DOM `#lvl-gutter`. **Whether the 136 already overlaps any of the DOM gutter's 128 px is not measured here and it matters** for the arithmetic; the gutter redesign owns that measurement.
- `yLabels` and `GRID_STEPS` in `engine/axes.ts:13`, `:83-89`, which today draw seven labels on a six-interval fractional grid and must become the pixel-floor ladder of F12b revision 2 (16 px floor, ladder 0.25/0.5/1/2/5/10/25).
- The resting-size band at 90 px, replacing the in-plot cob bars at `levelsOverlay.ts:142-150`.
- The label gutter's dash-per-row rendering (F12b revision 5, `:1728-1730`).
- **Added by the 2026-08-13 reconciliation:** the `[4, 4]` dashing of the VAH, POC and VAL lines, and the dedicated field on the levels payload that feeds it. That is the gutter plan's G13. This sprint's V8 changes the `x1` argument on the same three `hline` calls and the ruled order puts G13 first, so the two are sequential rather than concurrent. Do not source the dash from `vpBand`.

**And one thing the handoff runs the other way.** `frontend/src/features/chart/engine/profileBand.ts` is created once, here, by V5 and V6. The gutter plan's G12 also created it and is deleted.

**One trap for whoever writes the gutter plan.** The profile's rows come from the VP bin grid (`cluster_ticks x tick_size`, so $2.00 on GC) and the axis rows come from the pixel-floor ladder. **These are different steps and they will not line up.** The layout study drives both from one `m.ROWS` (`gutter-contention.html:1117`, `:1126`), which makes them look aligned; that is a study simplification, not a requirement. Re-binning the profile onto the axis ladder would move it off the house math that `vpProfile.ts` deliberately mirrors, and must not be done.

### 7.4 The resulting order

1. **Phase A ships first and alone**, against today's `GUT`. It is the ruled narrow-viewport form, so this is building the ruled fallback before the ruled primary, not a stopgap that gets thrown away.
2. **The gutter redesign ships next**, independently, and can be verified with the profile already drawing.
3. **Phase B is three small items** once the band rect exists.

The heatmap is nowhere in that chain. It can land at any point.

---

## 8. Deliberately not in scope

- **The gutter redesign**, all of it. See §7.3 for the itemised handoff.
- **The heatmap.**
- **The volume-profile restart-safety defect.** `docs/work-inventory.md:1434-1459`, still open: `price_buckets` and the session extremes are populated only by live `on_trade()` (`tracker.py:79-88`) and cleared by `reset_session()` (`:149-164`); `seed_bar()` (`:90-133`), the only method that could rebuild from history, has zero call sites in `src/booksmart`. So any mid-session restart silently truncates the profile and the snapshot carries no partial marker. **This sprint does not cause that defect, but it makes it visible for the first time**, as a profile with a hole in it. `AGENTS.md` forbids an autonomous fix. It is named in §9 as a risk.
- **Giving `seed_bar` a call site.**
- **The structure page's histogram.** `useStructureHistory.ts:89-100` drops the same two fields and `Histogram.tsx:7-10` has nowhere to put them. Different surface, not requested.
- **Per-row numbers in the profile.** Recovered from transcript, §10: the operator asked for the reference layout "without the numbers". The resting band prints its sizes (that is `new features.txt` line 1 and F12b revision 3 `:1648-1649`); the profile does not.
- **A prior-day profile overlay.** `VpLive.priorDay` exists (`data.ts:30-38`) and `computeClientVp` returns `null` for it (`:136`). Not requested here.
- **Any change to the POC or value-area math.** `vpProfile.ts` mirrors the backend deliberately and the five existing tests stay untouched and green.
- **Any change to the history API.** `history_api.py:416-429` already ships `price_buckets` intact.
- **A second master overlay toggle.** C2 forbids it.
- **The exact narrow-viewport breakpoint.** The register's "roughly 1100 px" (`:1665-1667`) is carried as written. Setting it precisely wants a look at a real viewport, not a plan.

---

## 9. Risks, and where implementation must escalate

**V1 touches the live emission path.** `serialize_volume_profile_state` feeds `volume_profile_ws_loop` (`main.py:5184-5198`), which broadcasts to every connected client every 30 seconds for all three products. A malformed payload breaks the VOLUME_PROFILE frame for every consumer, including the existing POC and VAH lines that work today. **V1 must be implemented at `xhigh`.** Everything else in this plan is frontend rendering and store code with no emission or persistence consequence, and `high` is appropriate for those.

**No schema migration, no data rewrite, no delete.** V1 adds a key to an existing in-memory dict and an existing wire payload. It does not touch `alembic/versions/`, does not change `volume_profile_snapshots`, and destroys nothing. That is the one piece of good news about the blast radius.

**The restart defect becomes visible.** Once bars are drawn, a mid-session restart shows as a profile with a chunk missing and no marker saying so. The existing marker mechanism (`vpMarker`, `useOverlayData.ts:143`) is the obvious place to surface it, but building that is a fix to a known open defect and `AGENTS.md` forbids doing it autonomously. If it fires during implementation, stop and report it with the coverage numbers rather than adding a marker.

**C2's consequence clause is interpreted, not followed.** §3.1. If the operator reads C2 as forbidding `engine/profileBand.ts`, the alternative is a large inline block in `ChartEngine.draw()` and the plan should be re-cut before V5. This is the single most likely hard-stop and it costs one sentence to resolve.

**Two sessions share this working tree with no branches.** `ChartEngine.ts`, `overlaySettings.ts` and `OverlayPopover.tsx` are all files the gutter redesign will also want. Commit path-scoped immediately after each work item, use targeted `Edit` rather than `Write`, and never stage `docs/work-inventory.md` wholesale.

**A long suite can read the tree mid-edit.** A torn read looks exactly like a flake here. If a test fails in a way that does not reproduce, re-run before believing it.

**Decision numbers are one sequence over three files.** Grep all three immediately before appending, not now. D218 was the highest in use on 2026-08-13 and a nine-number block was claimed by the other session inside a single turn that day.

---

## 10. Transcript archaeology

Everything in this section was recovered from session JSONL under `C:\Users\Tatenda Bwerinofa\.claude\projects\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\`. **Its provenance is weaker than any committed document.** A session transcript is a record of what was said in one conversation, not a ruling, and where it conflicts with the register the register wins.

**R1. The operator's original request for this feature, and its "without the numbers" constraint.**
*Recovered from transcript, session `daa1c241-cfec-48e4-9ccf-fe4f4c303ee2`, line 10.* Operator, verbatim (the tail is truncated by the grep window):

> yes I have both but neither appear on the chart now, i was thinking of something like this for a volume and/or delta profile(this might require its own sprint)[Image #4] **without the numbers**, and perhaps we have the lines like vah/l poc etc extend from the profile on screen. the heatmap implementation and this should also solve the issue of the right side of the price axis being too cluttered:[Image #5] now it will show the other lines with the e...

Three things this carries that no document does:

- **"without the numbers"** is an explicit exclusion. The reference image printed a figure on every profile row and the operator does not want that. This is why per-row numbers are in §8. It is also consistent with `new features.txt` line 1, which asks for numbers on the **resting** orders specifically.
- **"this might require its own sprint"** is the origin of this document existing at all.
- **"should also solve the issue of the right side of the price axis being too cluttered"** states the motive that produced the whole F12b thread. Decluttering the gutter is part of the point, not a side effect.

**R2. What the reference image showed.**
*Recovered from transcript, same session and line, but this is an agent's paraphrase of the operator's screenshots, so it is weaker again.*

> a horizontal green/red/grey delta profile with per-row numbers, and a chart whose right gutter is cluttered with per-level "100% - 8"/"69% - 101" readouts mixed with POC, VAL, GEX, PDL, SESSION LOW labels

Green, red **and** grey in one picture, at each row, which corroborates the two-profiles-read-together description and supports the beside arrangement of §4.3.

**R3. The operator's earlier description of the pairing.**
*Recovered from transcript, session `f9bc3ec7-bdde-411a-8c71-001a6faefa90`, line 2450.* Operator, verbatim:

> the volume profile is on the right of the page, greyscale volume profile is the total volume profile and the color is delta volume profile, then the columns on the other side of price on the right are supposed to be resting liquidity(the data was poor...

**This one is already committed**, transcribed into `docs/feature-requests-operator-workflow.md:67-69` and its table. It is listed here only because it is the source of the greyscale-is-the-total convention, and it explains why C3 exists: greyscale started as the operator's default for the total profile, so making it optional on both is the generalisation.

**Nothing else was recovered that is not already in a document.** Searches for `delta profile`, `volume profile`, `greyscale`, `VAH`, `POC`, `VAL`, `value area`, `buy_volume`, `vpProfile`, `gutter` and `profile band` across the project's transcripts returned, apart from R1 to R3, only echoes of the register's own text and of the gutter-contention study's numbers, all of which are cited from the committed files in §2 and §3.

**Method note, so this is repeatable.** JSONL records are one very long line each, so `Grep` in content mode returns `[Omitted long matching line]` for nearly every hit. Bounded `-o` patterns of the form `.{0,150}TERM.{0,220}` return text; windows past roughly 400 characters on either side get suppressed again. Note also that this session's own transcript and its subagents' transcripts contain copies of every earlier grep result, so the same quote appears under several file names; the original is the one in a different session's file.

---

## 11. Verification, end to end

**Per work item:** the red test named in §6, shown failing for its stated reason, then the code, then the mutation applied, killed, reverted and reported. `pin-the-defect` binds here.

**Per phase:**

```
cd frontend
npx vitest run
npx tsc -b --force
npm run lint          # against the 16 pre-existing errors, no new ones
npm run check:no-legacy-client
npm run build
```

```
PYTHONPATH=src python -m pytest tests -q
python -m ruff check src scripts tests
```

`PYTHONPATH=src` is required in this repo because the editable install points at a sibling repo.

**Definition of done for Phase A**, as a binary list rather than a narrative:

1. `get_state()` and the live `VOLUME_PROFILE` payload carry `price_buckets` with all four fields, and the ES and NQ full-session bucket counts are recorded.
2. `computeClientVp` returns `bins` with per-bin `volume` and `delta`, and the three F12c spread tests pass with their mutations killed.
3. `data.vp.bins` is populated under both the hydrate path and the live frame.
4. The three gear booleans exist, coerce, persist, and the two greyscale ones are provably independent.
5. `profileBandLayout` passes all five geometry tests, including the one that proves greyscale changes no rect.
6. The band draws in the pre-price layer, before `drawLevelLines`, with the ordering asserted.
7. All six gate commands pass.
8. `graphify update .` has been run, since `src/` changed.

**Definition of done for Phase B:** items V7 to V9 green, plus the layout contract test asserting the profile band and the axis fit inside `GUT`.

---

## Appendix A. Decisions, collected

| | Decision | Rationale |
|---|---|---|
| VD1 | C2 read as: computation extends `vpProfile.ts`, settings extend `keyLevelsGear`, drawing goes in a new `engine/profileBand.ts` | `vpProfile.ts` draws nothing, so the clause has no referent on the drawing side |
| VD2 | Volume sub-band against the price axis, delta against the plot | the ruled drawing shows the total bars touching the axis; that is the part actually seen and approved |
| VD3 | One shared px-per-contract scale, set by the volume maximum; delta clips at 18 px | two bars on one row will be compared, so separate scales would be a lie |
| VD4 | Delta's sign is growth direction about a zero rule, in both palettes | makes the C3 greyscale toggle a pure palette swap with nowhere new to put the sign |
| VD5 | F12b's recorded fork is closed in favour of the first alternative by revisions 3 and 5 | the later ruling describes the same arrangement and explicitly rejects the second |
| VD6 | The narrow form draws both profiles with the same 65/40 geometry, at reduced alpha | one geometry, two placements; the breakpoint changes placement only |
| VD7 | The band rect is a parameter of the layout function from the first commit | both forms are ruled today, so the parameter is required today |
| VD8 | The live frame uses the same `{price, volume, buy_volume, sell_volume}` shape as the snapshot | a second wire form would need a second parser for the same fact |
| VD9 | `VpBin` is `{price, volume, delta}` | complete (buy and sell are exactly recoverable) and keeps wire naming out of the renderer |
| VD10 | `vpProfileBand` defaults on | it is the requested feature; off by default ships it invisible |
| VD11 | No separate on/off for the delta profile | the operator asked for the pair read together; one line to add later |
| VD12 | The band draws in the pre-price layer, not via `registerOverlay` | registered overlays run after the level lines and would paint over the rev-4 dashed lines |
| VD13 | No new colour tokens and no CSS change | `readTokens()` already provides everything the palette needs |
| VD14 | This sprint owns the whole of `profileBand.ts` and everything drawn in the 105 px slot; the gutter redesign owns `GUT`, the slot, the ladder, the resting band, the label gutter, and the dashing of the three level lines | avoids a collision on `ChartEngine.ts` between two sessions on one working tree; sharpened by the 2026-08-13 reconciliation, which deleted the gutter plan's G12 |

## Appendix B. Files this sprint touches

**Phase A, backend:**
- `src/booksmart/indicators/volume_profile/tracker.py` (`get_state`, `:216-274`)
- `src/booksmart/websocket/serializers.py` (`serialize_volume_profile_state`, `:700-733`)

**Phase A, frontend:**
- `frontend/src/features/chart/overlays/vpProfile.ts` and `vpProfile.test.ts`
- `frontend/src/features/chart/overlays/data.ts` (`VpLive`, `:30-38`)
- `frontend/src/features/chart/overlays/hydrate.ts` (`applyVolumeProfile`, `:256-284`)
- `frontend/src/features/chart/useOverlayData.ts` (`:329`) and `useOverlayData.hydrate.test.tsx`
- `frontend/src/store/overlaySettings.ts` and `overlaySettings.test.ts`
- `frontend/src/features/chart/OverlayPopover.tsx` (`:196-208`) and `OverlayPopover.test.tsx`
- `frontend/src/features/chart/overlays/compose.ts`
- `frontend/src/features/chart/engine/types.ts` (`LevelsData`, `:127-144`)
- **new** `frontend/src/features/chart/engine/profileBand.ts` and `profileBand.test.ts`
- `frontend/src/features/chart/engine/ChartEngine.ts` (one call at `:943`)

**Phase B, frontend:**
- `frontend/src/features/chart/engine/levelsOverlay.ts` (three `hline` call sites)
- `frontend/src/features/chart/engine/ChartEngine.ts` (`renderGutter`, `:1103-1147`)
- `frontend/src/features/chart/chartLayout.contract.test.ts` (new assertion)

**Documents to update on close:** `docs/work-inventory.md` (DECISION LOG rows for VD1 to VD14 with allocated `Dnnn` numbers, and item 4's note that the restart defect is now user-visible), and `docs/heatmap-architecture-decisions.md` (a line under F12b recording VD5, and a line under F12c noting that `docs/gutter-contention.html:1126-1145` still draws the retired split).
