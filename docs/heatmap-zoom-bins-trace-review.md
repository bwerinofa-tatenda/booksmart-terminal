# Heatmap zoom-bins package: trace-to-request review (REQUEST axis only)

**STATUS:** COMPLETE
**LAST UPDATED:** 2026-09-04
**VERDICT:** **GAPS**, two of them, plus four readings worth the operator's eye. All seven
request items are delivered in substance. Nothing asked for is silently dropped.
**AXIS:** request only. What is missing, what nobody asked for, what implements a different
reading of the request. The defect axis is a separate concurrent reviewer and is deliberately
not merged here; nothing below is ranked against it.

**DIFF:** `066f8933..0761810d`, the **39** commits whose subjects carry `(heatmap)`, `(chart)`,
`(store)` or `(inventory)`, excluding `a8f01641`. Count confirmed by command. Every path touched
by those 39 is under `frontend/`, `docs/` or `tasks/`: no Python, no `config/`, no `skills/`, no
`deploy/`, no `.env.prod`.

⚠️ **One commit inside the package's own prefix set is NOT this package**, named so the next
reader does not trace it: `6edf576b test(chart): pin the chip dwell against a moving clock`
touches only `features/flow/FlowModules.test.tsx` and `features/flow/modules/CobModule.test.tsx`,
which is the other session's COB regime-chip work carrying a `(chart)` prefix. Excluded.

**REQUEST, most authoritative first:**
1. The operator's own words, at `tasks/heatmap-zoom-bins-2026-09-04.md:104-119` (seven numbered
   items), plus `docs/Screenshots/Screenshot 2026-08-07 074501.png` and the four zoom
   screenshots named in item 5. ⚠️ **There is no verbatim operator record outside the plan** -
   `tasks/operator-rulings.md` holds no 2026-09-04 entry - so §1 of the plan is itself the
   implementer's transcription. See **M4**.
2. The plan's §6 completion criteria and §8 "not built" list. These are the IMPLEMENTER's
   reading and are checked against (1), not taken as the request.
3. `docs/work-inventory.md` D500 (`:529`) and the DE-42 closure (`:712`).

---

## SUMMARY TABLE

| Question asked of this trace | Answer | Evidence |
|---|---|---|
| Each screenshot control: built, reported, or silently dropped | 11 controls; 1 excluded by the operator; 8 built; 2 reported. **Nothing silently dropped.** §8's claim is TRUE | §A |
| "Hide Algo Channel" absent as asked | YES | `HeatmapPopover.tsx:40-115`, no such control |
| Flame icon exists | YES | `ChartToolbar.tsx:105` |
| Heatmap controls gone from OVERLAYS | YES, but the premise was false: there were never any | §B |
| Renames exact, everywhere a user sees them | YES, all four sites | §C |
| Liquidity zones out of the key-levels gear | YES | §D |
| Liquidity zones off the chart | YES | §D |
| DE-42 closed | YES | `work-inventory.md:712`, cites `f0c02e11` |
| Resting bars merge at zoom-out | YES | §E |
| Resting bars stay separate at zoom-in | YES, identity at `binTicks` 1 | §E |
| Volume profile rebinned by zoom | YES | §F |
| Line thickness in the operator's sense or the plan's | **The plan's** (pixels per tick). Stated on disk in 3 places, in no operator-facing record | **R1** |
| Anything built that nobody asked for | Nothing structural. Two invented pieces of user-facing content | **U1, U2** |

**Counts: Missing 4 (2 of them correctly reported rather than dropped), Unasked 2 (both
judgement calls), Misread 4 (three judgement calls, one delivered-and-recorded).**

---

## MISSING

### M1. Depth Levels - asked for, not built, REPORTED with a reason
`docs/Screenshots/Screenshot 2026-08-07 074501.png` shows `Depth Levels (chart reload): 128`.
Not built. Reported at plan §8 (`:624-628`) and in D500: the column count is BKH2's `row_count`,
fixed at 1024 on the wire (`reDerive.ts:22`, D426) and chosen server-side as `mid_tick - 512`, so
a client control needs the sampler, the wire header, `COLUMN_ROWS`, `TEX_ROWS` and the texture
allocation to move together. Backend change, separate task. **This is correct bin-2 handling and
not a defect.** What the trace cannot see is whether the two reports reached the operator's
screen or only the two files; they exist on disk in both.

### M2. Smart Navigation - asked for, not built, REPORTED with a reason
Same shape. Plan §8 (`:629-632`): the reference does not define it in the screenshot, and the two
readings that could be guessed at (follow the live edge, auto-fit the y-range) are already the
behaviour. It carries an open question for the operator - *what does this mean* - which is the
right place for it. Correct bin-2 handling.

### M3. The zone removal left one of its own orphans behind, and its docstring still describes the deleted behaviour
`frontend/src/features/chart/engine/types.ts:102-104`:

```ts
  /** Stroke width (px) - high-liquidity zones draw thicker (>=half the max resting
   *  size -> 2). Absent -> 1. */
  w?: number;
```

Nothing produces it any more (no `w:` in any level composer, measured across `frontend/src`), and
nothing reads it: `f0c02e11` dropped `w` from `hline`'s signature at `levelsOverlay.ts:67` and
made `lineWidth` a constant 1. **Its sibling orphan `LevelLine.heat` WAS removed**, at `1b1d204a`
(`fix(chart): drop orphan LevelLine.heat field`), so the cleanup pass found one of the pair and
not the other. The field is now a live description, in a type a reader trusts, of a feature this
package deleted. AGENTS.md puts this in bin 1: orphans your change created are yours to remove.

Related but NOT a finding: `types.ts:96-98`'s `alpha` docstring also cites liquidity brightness as
its example, but `alpha` is still produced by `overlays/gex.ts:91` and `overlays/historyLevels.ts:64,102`,
so the field is alive and only the example is stale.

### M4. The 2026-09-04 request has no row in `tasks/operator-rulings.md`
`grep 2026-09-04 tasks/operator-rulings.md` returns **no matches**. AGENTS.md's own rule - *an
operator ruling is written to a tracked file in the turn it is given*, with the register recording
the **destination** and an empty destination being the alarm - is not satisfied for this request.

**Why this is the most consequential item in the report and not bookkeeping.** Everything else in
this package can be re-derived by reading the repo; the operator's seven sentences cannot. They
exist in exactly one place, `tasks/heatmap-zoom-bins-2026-09-04.md:104-119`, and that is the same
document that reinterprets them (§2, §4). So the request and its reading share a file, with no
independent record of the words to check the reading against. That is precisely the failure the
register exists to prevent, one level up from the gate-report case. It also makes **R1**
unauditable from outside: nothing outside the implementer's own plan says what the operator
actually said about the timeframe.

The comparison is `tasks/operator-rulings.md`'s own 2026-08-28 entry (`:2656-2704`), which quotes
four corrections verbatim and carries a destination table. This request got none of that.

---

## UNASKED

### U1. Census result: nothing structural is unasked for
Every hunk in the 39 commits traces to a request line. The candidates, and why each is
asked-for rather than creep:

| Hunk | Traces to |
|---|---|
| `components/fields.tsx` (`f41b9d04`, +73) | Enabling work the request created: `HeatmapPopover` needs `Check`/`NumberField`/`GearLabel`, which were module-private in `OverlayPopover`. Two callers after the change, and it is the prefactor `pin-the-defect` requires for the resilience axis |
| `ChartEngine.ts` +92 (`855c6854`) | Re-indentation under one `if (!this.priceHidden)` plus `DrawContext.tickSize`. No behaviour beyond item 2's Hide Candles and item 5's bin input |
| `1b1d204a`, `a3fea5bb`, `34a5ba7c` | Orphans this change created (`LevelLine.heat`, `KeyLevelsInput.firstSeen`/`.samples` and their `compose.ts` producers, a comment) |
| `7c9e8ee6` (`sections.ts`, `KitchenSink.tsx`) | Item 4's renames, at the two other sites a user sees them |
| 4 `DrawContext` fixture builders +1 line each | Required by `tsc` once `tickSize` is a required field. WP-A deviation 8 records it and the rejected alternative (`tickSize?: number`) |
| `MAX_BIN_TICKS = 64` | A GLSL `for` needs a compile-time bound |
| `heatmapLayout.contract.test.ts` +2 | Required by the new required `settings` option |

No refactors of adjacent code, no speculative configurability, no single-caller abstractions, no
defensive handling for cases that cannot occur.

### U2. Two pieces of user-facing CONTENT were invented (judgement call)
Neither is scope creep - a style selector needs styles and a hover readout needs something to
say - but both are text a trader reads, and under AGENTS.md's own split ("a decision that
produces text a human reads as the product comes back to the operator") these are the parts of
this package the operator has not seen:

1. **The four palette identities.** `palettes.ts` defines `thermal`, `inferno`, `viridis`, `grey`
   with their stop tables. The reference screenshot shows a dropdown reading only "Thermal", so
   the other three and their names are invented.
2. **The hover readout string.** `useChartHeatmap.ts` `readout()` renders `4521.3  ask 143
   (4521.0-4522.2)` - price, side, size, and the bin extent when the bin spans more than a tick.
   The reference shows a "Hover Info" checkbox and nothing of what it displays.

### U3. The Heatmap Style control is a different SHAPE from the reference (judgement call)
The screenshot's control is a gradient swatch plus a dropdown. What shipped
(`HeatmapPopover.tsx:49-55`) is a four-button text `Seg` reading THERMAL / INFERNO / VIRIDIS /
GREY, with **no ramp preview**. The operator's item 2 names it "Heatmap Style (colour ramp)". The
control exists and works, so this is not a miss; it is the one place the build visibly departs
from the reference it was told to model, and a trader cannot see a ramp before choosing it.

---

## MISREAD

### R1. Item 1 ships as "dependent on pixels per tick", not "dependent on the timeframe"
**The request:** *"Heat lines are too thin. 'thickness must be dynamic and dependent on the
timeframe'."*

**What shipped:** `HeatmapEngine.ts:493-496`

```ts
  get binTicks(): number {
    return binTicksFor(this.canvas.clientHeight / this.priceView.rowSpan, MIN_ROW_PX);
  }
```

The timeframe reaches this only through the y-range auto-fit: a longer timeframe shows more price
range per pixel, which lowers pixels per tick, which widens the bin. The same three consumers -
shader, resting band, profile - all read `binTicksFor`.

**Is the reinterpretation stated to the operator anywhere?** On disk, in three places, and each
one is explicit rather than buried:

- plan §2, `tasks/heatmap-zoom-bins-2026-09-04.md:128-131`: *"The timeframe drives this only
  through the y-range auto-fit ... That is the interpretation of 'dependent on the timeframe'."*
- plan §4 decision 1, `:481-485`.
- **D500, `docs/work-inventory.md:529`**, which names the literal reading and rejects it by name:
  *"REJECTED: bin by the timeframe enum, which is what the request literally said. It is wrong on
  both axes: at 1s zoomed out the rows are just as thin, and at 1h zoomed in they would be
  needlessly fat."* D500 also opens with *"Per D298 every call below is MINE and stays mine if it
  proves wrong; the operator asked for the outcome, not for these mechanisms"*, which is the
  correct attribution.

**In no operator-facing record.** No `tasks/operator-rulings.md` row exists for 2026-09-04
(**M4**), so there is no index from the operator's sentence to the document that reinterpreted it.

**Assessment.** The shipped reading is a strict superset of the literal one: thickness does move
with the timeframe, and also with zoom, and the zoom half is what actually fixes the complaint
(the operator's own screenshot `Screenshot 2026-09-04 003454.png` is one timeframe at one zoom,
and the hairlines are a zoom artefact). The rejection reasoning is sound and the record is honest.
The gap is durability and visibility, not the call.

### R2. "Heat lines are too thin" has a second honest reading, and this package DELETED that thing rather than thickening it (judgement call, low confidence)
The codebase contained something literally called a *heatline*, on the liquidity zone lines:
`LevelLine.heat`, drawn by `levelsOverlay.ts` at a variable stroke width `l.w ?? 1`, documented
as *"high-liquidity zones draw thicker (>=half the max resting size -> 2)"*. Under that reading,
item 1 asks for those strokes to be thicker and dynamic. `f0c02e11` removed them entirely, on the
strength of item 4.

**Both readings cannot be right, and nothing in the plan notices that the two items pull opposite
ways on the same word.** The evidence favours the shipped reading and I am not disputing it: the
reference screenshot's heatmap is thick red and blue bands where BookSmart draws hairlines, a
1-versus-2 px level stroke is not naturally "dependent on the timeframe", and the 2026-08-28
ruling independently orders the zone lines gone. Recorded so that if the operator meant the
zone strokes, the fact that they were deleted in the same package is visible in one line rather
than discovered later.

### R3. The resting column and the heatmap now bin at DIFFERENT granularities (judgement call)
`priceBins.ts:9` `MIN_ROW_PX = 4` (heatmap, profile) against `:12` `REST_MIN_ROW_PX = 10`
(resting band). Item 5 ties the merge to *"the first point where resolution is governed by
timeframe"*, which reads most naturally as *the same* resolution as item 1's. What shipped is the
same **mechanism** at a different **floor**, so a merged resting bar can span two or three heatmap
rows at the same zoom.

The reason is good and is recorded (D500 call 1, and `restingBand.ts`'s own comment): a resting
bar prints its size beside it, so its floor is the glyph height, not the pixel floor. Naming it
because a trader reading both surfaces at once sees two grids and nothing on screen says why.

### R4. "Light Mode" ships as a heatmap-only light ground, not an app light theme
`palettes.ts` swaps the `ground` / `unseeded` / `scar` uniforms; the chart, the toolbar and the
app stay dark. Almost certainly the right reading - the control sits inside the Heatmap tab of a
depth-settings panel in the reference, not in an app preferences page - and recorded only so the
census is complete. No action implied.

---

## EVIDENCE

### §A Screenshot control census

Read from `docs/Screenshots/Screenshot 2026-08-07 074501.png` (Oflow Depth Settings, Heatmap
tab), top to bottom:

| # | Screenshot control | Reference shape | Status | Evidence |
|---|---|---|---|---|
| 1 | Show Heatmap | checkbox | BUILT | `HeatmapPopover.tsx:43-48` -> `chartSettings.heatmap` |
| 2 | Heatmap Style | gradient swatch + dropdown "Thermal" | BUILT, different shape (U3) | `:49-55`, four-option `Seg` |
| 3 | Volume Filter | checkbox | BUILT | `:56-61` |
| 4 | Use Contracts | indented checkbox | BUILT | `:63-69`, in `div.ov-sub`, disabled while the filter is off |
| 5 | Threshold %: | slider with the number beside it | BUILT | `:78-93`, `input type=range` 0..100 plus `<b className="mono">` |
| 6 | Hide Algo Channel (Beta) | checkbox | **ABSENT, as asked** | nothing in the file matches |
| 7 | Hover Info | checkbox | BUILT | `:96-101` |
| 8 | Depth Levels (chart reload): 128 | number field | NOT BUILT, reported | M1 |
| 9 | Light Mode | checkbox below a separator | BUILT | `:102-108`, `<hr className="ov-sep" />` then the check |
| 10 | Hide Candles | checkbox | BUILT | `:109-114` |
| 11 | Smart Navigation | checkbox | NOT BUILT, reported | M2 |

11 rows, one excluded by the operator, 10 asked for, 8 built, 2 reported. **§8's claim that Depth
Levels and Smart Navigation are the only two omissions is TRUE.**

All 8 built controls are wired to an effect, so none is decorative: palette / lightMode / filter
reach the shader through `styleOf()` (`palettes.ts`) -> `engine.setStyle` -> the uniforms
(`useChartHeatmap.ts`, the `engine.setStyle(styleOf(settingsRef.current))` call ahead of `draw`);
`hoverInfo` gates the `pointermove` listener that writes `#heatinfo`; `hideCandles` reaches
`ChartEngine.setPriceHidden` through `ChartPage.tsx`'s effect; `Show heatmap` keeps its existing
`enabled` path. The store (`heatmapSettings.ts:14-36`) holds exactly those fields and nothing
extra.

The plan's §6 criterion says "the nine controls of §3.4" while §3.4 lists eight; the plan's own
STATUS block already records that as a criterion error (`:12-13`). Counting from the reference,
10 asked minus 2 reported is 8, which is what shipped.

### §B Heatmap settings and the OVERLAYS popover
Item 3 asks that heatmap settings "move out of the OVERLAYS popover into the toolbar where the
toggle is". **The premise is false: there were never any heatmap settings in the OVERLAYS
popover.** `git show 066f8933:frontend/src/features/chart/OverlayPopover.tsx | Select-String
"heat|Heat|HEAT"` returns nothing. The toggle was already in the toolbar, as a text button
reading `HEAT` in a `div.seg.tf` with `aria-label="Heatmap"`.

The outcome asked for is delivered anyway: `ChartToolbar.tsx:96-125` puts the flame and a chevron
in one `seg` group with the popover anchored to the chevron, and the current `OverlayPopover.tsx`
carries no heatmap control.

### §C The two renames
- `OverlayPopover.tsx:44` `label: 'Key Levels', title: 'KEY LEVELS'`
- `OverlayPopover.tsx:45` `label: 'Resting orders', title: 'RESTING ORDERS'`
- `app/sections.ts:30` `'Key Levels'`
- `components/KitchenSink.tsx:220` `Key Levels`, `:224` `Resting orders`

A grep of `frontend/src` for `Key levels + descriptions`, `High resting orders` and `HIGH RESTING
ORDERS` returns nothing. Exact, including the capitalisation the operator wrote.

### §D Liquidity zones
Off the gear: `OverlayPopover.tsx:151-236` has no `showLiquidity` and no `labelLiquidity` control;
`overlaySettings.ts:157` no longer carries either field in the defaults, `:226`/`:243` no longer
coerces them, and `overlaySettings.test.ts:374-377` pins that a persisted blob carrying them
coerces to a gear without them.

Off the chart: `f0c02e11` deletes the whole `showLiquidity` branch of `composeKeyLevels` and, in
`levelsOverlay.ts`, the heatline branch and the per-line stroke width. Surviving
`LIQUIDITY_KEY_LEVEL` readers are the data layer and the resting column, which the 2026-08-28
ruling keeps by name.

⚠️ **One inaccuracy in D500's own hazard paragraph**, worth a line because D500 is text the
operator reads: it says *"`overlaySettings`'s version bump (WP-C) drops the two retired zone
fields from persisted gears, which is a one-way migration"*. **There is no version bump.**
`f0c02e11` touches no version and no `migrate`; `withOverlayDefaults` simply stops reading the two
fields, which is what plan §3.7 specified ("no version bump is needed because `withOverlayDefaults`
builds the object field by field"). The consequence for a persisted blob is the same, so nothing
behaves wrongly; the record describes a mechanism that did not ship.

### §E Resting bars: merge at zoom-out, separate at zoom-in
`restingBand.ts` `drawRestingBand` derives `binTicks = binTicksFor(pxPerTickOf(px2y, lo,
dc.tickSize), REST_MIN_ROW_PX)` and `mergeRestingLevels` folds levels sharing a bin: sizes summed,
hover price at the size-weighted mean, the bar drawn at the bin centre so rows tile the column.
`binTicks <= 1` returns `[...cob]`, so zoom-in is the identity on both the list and the geometry.

Both directions are pinned by name in `restingBand.test.ts`:
- `:481` `merges neighbours at max zoom-out and leaves the bars clear of each other`
- `:500` `leaves every level its own bar at max zoom-in, drawn at its own price`
- `:403` `leaves the layout and the hover mark exactly as they were at binTicks 1` (the resilience arm)

The complaint is visible in the operator's own `Screenshot 2026-09-04 003454.png`: the resting
column's printed sizes stack on each other down the whole right edge.

Transient noted by the implementer and confirmed here, not a gap: `ChartEngine.tickSize` is 0
until the HELLO facts land (`useChartData.ts:30` `controller.setTickSize(facts.tick_size)`), and
`mergeRestingLevels` falls back to no binning while it is, so a cold pane draws unbinned for the
first moments.

### §F Volume profile
`profileBand.ts` `drawProfileBand` computes `factor = binTicksFor(Math.abs(px2y(lo) - px2y(lo +
spec.binSize)), MIN_ROW_PX)` - pixels per HOUSE BIN - and passes `rebinVp`'s output into
`profileBandLayout`. `rebinVp` sums volume and delta over `factor` consecutive house bins, keeps
the grid phase, scales `binSize`, and returns the caller's own bins at `factor <= 1`. The POC test
moves from equality to containment (`Math.abs(bin.price - poc) <= binSize / 2`), which is required
once bins merge. Item 6's "folded in if simple" is satisfied.

---

## What this trace did NOT check
The defect axis, by instruction: correctness of the bin arithmetic, mutation coverage, whether the
headless GPU gate's 48/48 is sound, whether `tsc`/`vitest` were actually green. Those belong to
the concurrent reviewer and are deliberately not ranked against anything above.
