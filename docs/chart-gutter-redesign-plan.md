# Chart gutter redesign, opened 2026-08-13

Right-side chrome for the candle chart, replacing today's single 136 px price gutter with four named bands. Operator-ruled on 2026-08-13. The design authority is an HTML artifact; every geometry number below traces either to that artifact or to source that was read.

Item namespace is **`G`**, which collides with nothing: `U` belongs to `docs/ui-polish-sprint-2026-08-06.md`, `T` to `docs/tape-svi-sprint-2026-08-06.md`, and `F` to the F-series in `docs/heatmap-architecture-decisions.md`.

**Decisions are lettered `GD1` to `GD14` locally, not numbered `Dnnn`.** The conclusion stands and `AGENTS.md` endorses it directly, naming a plan's own local identifiers as the right thing to carry until close. ⚠️ **The reason given for it is retired, corrected 2026-08-21 by D338.** It read: `AGENTS.md` records that ~~the `Dnnn` sequence is one count spread over three files, that the inventory and the tape/SVI sprint already overlap by 26 numbers,~~ and that a nine-number block was claimed by the concurrent session inside a single turn on 2026-08-13; and it closed ~~grepping all three files first~~. D241 closed the three-file rule on 2026-08-14. `AGENTS.md` now says the numbers are "allocated in `docs/work-inventory.md` and nowhere else", and adds "do not restore it" about the grep this line prescribes. `docs/tape-svi-sprint-2026-08-06.md` is closed to new numbers by a notice above its own table, and the overlap it caused was two numbers rather than a range: D193 and D194 exist twice with different content, and they stay, because renumbering a shipped decision breaks every reference to it. So: **transcribe each `GD` into `docs/work-inventory.md` at the moment its work item lands, grepping that one file for the highest `**Dnnn**` and committing the append path-scoped straight away.** The concurrent-session race is the half of the old reason that survives, which is why the append is immediate rather than batched.

~~**Nothing here is implemented.** No file was modified in producing this plan.~~ ⚠️ **STALE SINCE 2026-08-17, struck 2026-08-21 by D338. Every work item in section 8 shipped.** `tasks/chart-gutter-redesign.md` is the progress log and its `STATUS` reads DONE: G1 to G14 closed, plus G15 and G16 from the G14 trace pass, with `OPEN` empty. The span is `b63ec5c` (G1 red, 2026-08-17) through `71f2c9d` (2026-08-18), and the plan itself was edited eight times inside that span. **Read section 2 as history, not as the current tree**, and see the pin at the head of it. This sentence is the reason it needed saying: a plan that announces itself unstarted manufactures its own work again on every session that opens it.

⚠️ **Read the reconciliation at the end of this document before starting any work item.** This plan and `docs/vp-dp-sprint-plan.md` were written in parallel and collided on eight files. The operator ruled the resolution on 2026-08-13: **G12 is deleted**, G13 absorbs the half of it that belongs here, GD2's gate is revised, and the ruled order is VP/DP Phase A, then this plan, then VP/DP Phase B. The affected items are edited in place, and the reconciliation section is what they were edited against.

---

## 0. Read this before you read the artifact

The design authority is `docs/gutter-contention.html`, committed on 2026-08-13 as `4d02114`. It is a byte copy of the published artifact, 1,413 lines, titled "Gutter Contention". It holds the markup and a script; the script carries the pixel geometry, the price model and the drawing rules.

⚠️ **The artifact's ruling block contradicts itself in three places and will send you to the wrong layout if you read it literally.**

| Location | What it says | Status |
|---|---|---|
| `gutter-contention.html:796` | "Build D. Keep B in reserve for narrow viewports, not C." | **Stale.** The bullets directly beneath this line argue E, not D. |
| `gutter-contention.html:551` | "Option E · superseded by F" | Correct, and it refutes `:796`. |
| `gutter-contention.html:589` | Option F tagged "Ruled 2026-08-13 · FINAL" | **This is the ruling.** |

Three letters appear for one decision because the document was never updated when F superseded E. **F is correct.** The operator ruled it directly. The file is deliberately left unedited so that it still corresponds byte for byte to the published artifact.

To make sure nobody re-derives the wrong layout from a letter, **section 3 restates F as a band table with no letter in it.** Build section 3. If section 3 and the artifact disagree anywhere, section 3 is what was ruled; the artifact's stale spots are listed in section 10.

**One more artifact staleness, in the drawing rather than the ruling.** `gutter-contention.html:1105-1173` (`profileBand`) still draws a two-tone buy/sell profile bar. That anchor is still exact, because the artifact is a byte copy left deliberately unedited and nothing has touched it since `4d02114`. ~~`docs/heatmap-architecture-decisions.md:1732-1757`~~ **`docs/heatmap-architecture-decisions.md:1756-1758` (repointed 2026-08-21, D338)** (F12c) rules that the volume profile draws **one unsigned total per price bin, with no buy/sell split in any form**, because the delta profile already answers that question. F12c is later and is a ruling; the artifact's two-tone bar is superseded. Do not port it.

⚠️ **On that repoint, because the two causes it sits between need opposite handling.** This one is drift and nothing more: `git show 1bbd788:docs/heatmap-architecture-decisions.md` puts F12c at `:1732` on the day this plan cited it, so the citation was right when written and the file has since grown 24 lines above it. That is worth stating rather than assuming, because the sibling sweep hit the same symptom in `docs/heatmap-poc-plan.md` and the cause there was the opposite one: an anchor that never pointed at what its sentence claimed. Drift wants a repoint. False on arrival means everything the author concluded from the claim is unsupported too, and a repoint quietly launders that. From the outside the two look identical, so run `git show <pinned-rev>:<file>` before choosing. Here the pin already existed and answered it in one command.

**A tooling note, measured today, that corrects the brief this plan was written from.** The brief said `Grep` and `Glob` return zero under `docs/` because the directory is gitignored. That is not what happened. `Grep` with an explicit `docs/<file>.md` path returned correct counts and line numbers (16 hits for `gutter` in `docs/heatmap-feasibility.md`, 24 in `docs/heatmap-architecture-decisions.md`), and `Glob` on `docs/*.md` listed 62 files. So an explicit-path `Grep` under `docs/` works and is the cheap way to find a line number. Reading the content is still `Read`'s job, per the standing rule in `AGENTS.md`. Do not skip `docs/` searches on the belief that they are blind.

---

## 1. What is being built, stated without a letter

Today the chart spends 136 px of its right edge on one strip that carries the price labels, the resting-size bars, the level chips and the last-price chip all on top of each other. This replaces that strip with **four bands, each with one job**, laid out left to right from the edge of the candles:

1. **Volume profile band, 105 px.** Horizontal bars, one per price row, right-anchored against the price axis and growing leftward toward the plot. The value area is carried by bar opacity rather than by a shaded region behind the candles. The POC bar is drawn taller than the others. VAH, POC and VAL are named by text tags inside this band. (Direction corrected 2026-08-14; this line and the band table at §3.1 both had it mirrored. The ruled drawing is `gutter-contention.html:1342`, where option F passes `alignRight = true`, and `docs/vp-dp-sprint-plan.md` VD2 rules the same way and owns this band's contents under VD14.)
2. **Price axis band, 74 px.** Every price row carries a number. Every fourth row is a major and is drawn brighter; the rest recede. The last price sits in this band as a filled chip.
3. **Resting-size band, 90 px.** One horizontal bar per resting order-book level, right-anchored at the band's right edge and growing leftward, with the size printed immediately to the left of the bar. Ask colour above the last price, bid colour below.
4. **Label band, 110 px.** The level chips that have no other representation anywhere on the chart. Each chip carries a short dash in its own colour and no outline of any kind.

Total right-side chrome is **379 px**. Nothing is added to the left edge. The plot keeps the whole of the remaining width.

Three things change about the chart's substance, not only its arrangement:

- **The price rows stop being six equal divisions of the visible range** and become a ladder chosen so that no row is shorter than a legibility floor in pixels. The step therefore moves as you zoom, and the row spacing on screen does not.
- **The RESTING chips leave the label band permanently.** The resting band prints the size itself, so a chip repeating it is duplication.
- **VAH, POC and VAL each get a dashed line across the plot.** Today all three are solid.

Nothing on the left edge, no second canvas, no change to the candle drawing.

⚠️ **This paragraph ended "and no change to any overlay's data", which is FALSE and was false when it was written. Corrected 2026-08-17 by G14's `trace-to-request` pass.** It contradicts two of the three substance changes directly above it. "The RESTING chips leave the label band permanently" is only reachable by deleting `CobLevel.d`, since that field exists to feed the chip and nothing else reads it (GD9, G7). "VAH, POC and VAL each get a dashed line" is only reachable by giving the three an identity the draw pass can see, which is `LevelLine.va` (section 7.4, G13); the alternative, matching on the label string, is what 7.4 rules out. So the payload changes by exactly two fields, both of them ruled later in this document, and the sentence was a leftover from an earlier reading in which the profile band carried the value area and the chips were untouched. What the clause was reaching for and still holds: **no overlay's data SOURCE changes**, no new field is computed from anything the composer did not already have, and no drawing outside the four bands changes.

---

## 2. What exists today, measured

⚠️ **"Today" is 2026-08-13, and this section is now history. Pinned 2026-08-21 by D338, and pinned rather than repointed on purpose.** Every measurement below was taken against `1bbd788`, the commit that added this plan. Section 8 shipped four days later, so the two headline facts this section is built on are both gone from the tree: `const GUT = 136;` no longer exists in `ChartEngine.ts` (the engine reads `b.chrome` from `bands.ts`), and `GRID_STEPS` no longer exists in `axes.ts` (the ladder is `LADDER`, `rowStep`, `priceRows` and `isMajorRow`). Roughly fifty anchors here point into files that were rewritten by the work this section justified.

**Read them with `git show 1bbd788:<path>`.** Repointing them to HEAD would be the wrong repair twice over: the anchors would break again on the next edit, and they would stop describing the before-state, which is the only thing this section is for. The two anchors below that reach into `docs/heatmap-architecture-decisions.md` are pinned by the same revision and have both drifted the same 24 lines as F12c: §2.5's `:1658` and `:1672` are `:1682` and `:1696` today.

### 2.1 The gutter is two overlapping objects that nobody reconciled

| Piece | Where | Width | Contents |
|---|---|---|---|
| Canvas gutter | `frontend/src/features/chart/engine/ChartEngine.ts:46`, `const GUT = 136;` | 136 px | Price labels, crosshair price chip, resting-size bars |
| DOM gutter | `frontend/src/features/chart/chart.css:65-72`, `#lvl-gutter` | 128 px | `.lvl` level chips, `#lastpx` |

Both are anchored to the right edge, so the DOM one sits on top of the inner 128 px of the canvas one. This is deliberate and documented: `ChartEngine.ts:45` says "Geometry constants (mockup, do NOT reconcile with the 128px DOM gutter div)", and `chart.css:3-4` repeats it in the file header. **The redesign ends the overlap**, because the label band is the rightmost 110 px and the canvas bands stop 110 px short of the edge.

### 2.2 The price axis is seven labels and a grid, sharing one loop

This is the whole of it, `ChartEngine.ts:871-884`:

```ts
for (let g = 0; g <= GRID_STEPS; g++) {
  const v = lo + (hi - lo) * (g / GRID_STEPS);
  const y = px2y(v);
  x.beginPath(); x.moveTo(0, y); x.lineTo(W - gut, y); x.stroke();
  x.fillStyle = C.low;
  x.font = `${FS}px Consolas,monospace`;
  x.textAlign = 'left';
  x.fillText(fmt(v), W - gut + 8, y + 3);
}
```

`GRID_STEPS = 6` (`frontend/src/features/chart/engine/axes.ts:13`), so there are seven labels at fixed sixths of the visible range, all in the recessive colour `C.low`, with no major and minor distinction. The prices are whatever a sixth of the range happens to land on, so they are not round numbers and they are not tick-legal. The same seven values are recomputed for the debug channel by `yLabels(range, fmt)` at `axes.ts:83-89`, called from `ChartEngine.ts:399`.

The label font size comes from `FS`, which the engine reads from `data-chtext` at `ChartEngine.ts:779` against `FS_MAP = { xs: 7.5, s: 8.5, m: 9.5, l: 11, xl: 12.5 }` (`frontend/src/features/chart/engine/types.ts:259`).

### 2.3 The plot width budget, and everything that reads it

`gut` reaches the draw code through the pane mapping, `ChartEngine.ts:849`:

```ts
paneMaps({ hi, lo, padT, padB, H, plotW: W - gut, slots })
```

and identically in the hit-test path at `ChartEngine.ts:349`. `PAD_T = 18` and `PAD_B = 26` (`ChartEngine.ts:47-48`), so the usable plot height is `H - 44`. The engine bails when `W <= GUT` at `ChartEngine.ts:342`. The right-edge breathing room is `RIGHT_EDGE_SLOTS = 4` and `RIGHT_EDGE_MIN_PX = 28` (`ChartEngine.ts:52`, `:54`).

The time axis is at `ChartEngine.ts:886-915`. Its step is computed in whole bars: `slotW = (W - gut) / slots`, then `minStep = Math.ceil((x.measureText(axisStampSample()).width + AXIS_LABEL_GAP) / slotW)` and `kstep = Math.max(1, Math.round(vn / 8), minStep)`. `AXIS_LABEL_GAP = 10` (`axes.ts:165`), `axisStampSample()` at `axes.ts:150-160`, and the display timezone is `AXIS_TZ = 'Africa/Harare'` (`axes.ts:94`).

### 2.4 The resting bars are already drawn, inside the plot, on an absolute scale

`frontend/src/features/chart/engine/levelsOverlay.ts:142-150`:

```ts
if (ov.cob) {
  levels.cob.forEach((l) => {
    if (!inRange(l.px)) return;
    const y = px2y(l.px);
    const w = Math.min(90, l.size / 8);
    x.fillStyle = mix(C.mid, 0.5);
    x.fillRect(W - gut - w, y - 2.5, w, 5);
  });
}
```

So today they grow leftward **into the plot** from the gutter edge, they are grey rather than side-coloured, and the length is `size / 8` capped at 90 px, which is an absolute scale, not a relative one. The same levels also push a chip, `levelsOverlay.ts:251`:

```ts
if (ov.cob) levels.cob.forEach((l) => { if (inRange(l.px)) pushGutter({ px: l.px, cls: 'cob', d: l.d }); });
```

and the descriptor that chip prints is built at `frontend/src/features/chart/overlays/cob.ts:33`:

```ts
out.push({ px: b.price, size: b.size, d: `RESTING ${Math.round(b.size)}` });
```

### 2.5 Every key level line is solid, including VAH and VAL

`levelsOverlay.ts:105` passes an empty dash array:

```ts
hline(l.px, color, [], l.alpha ?? 0.55, x0, W - gut, lw);
```

The only dashed lines on the chart today are GEX at `[6, 4]` (`levelsOverlay.ts:113`) and zero-gamma at `[2, 3]` (`levelsOverlay.ts:117`).

⚠️ **This refutes a sentence in the design record.** `docs/heatmap-architecture-decisions.md:1658` reads "All three get a dashed line, where before only VAH and VAL", and `:1672` repeats "keep the dashed VAH and VAL lines and add" a third. That "before" describes the **mockup**, not production. In production none of the three is dashed. So the work item is not "add one dash", it is "make all three dashed". Section 7 states it that way.

### 2.6 The label chip's colour is carried by an outline, which is the exact thing the ruling removes

`chart.css:73-86` gives `.lvl` a background plate and a 3 px transparent right border, and `chart.css:121-138` colours that border per class:

```css
.lvl.res { border-right-color: var(--bear); }
.lvl.sup { border-right-color: var(--bull); }
.lvl.gex { border-right-color: var(--accent); }
.lvl.zg  { border-right-color: var(--ink-mid); }
.lvl.cob { border-right-color: var(--ink-low); }
.lvl.con { border-right-color: var(--warn); }
```

The text itself is uncoloured: `.lvl .p` sets only size and weight (`chart.css:87-90`) and `.lvl .d` is fixed at `var(--ink-mid)` (`chart.css:91-96`). The chip is a two-line column, price above descriptor, right-aligned (`chart.css:77-79`).

This matters more than it looks. The ruling says F "removes every outline, keeps every colour". Today the outline **is** the colour channel. So removing the border is not a cosmetic subtraction; the colour has to move onto the text first, or the class information is simply lost.

The chip markup is written in `ChartEngine.ts:1135`:

```ts
el.innerHTML = `<span class="p num">${l.px.toFixed(this.decimals)}</span><span class="d">${escapeHtml(l.d)}</span>`;
```

### 2.7 The last-price chip, and the machinery that exists only to protect it

`#lastpx` is a DOM element at `right: 0` with the accent fill (`chart.css:139-149`), created into the same gutter as the `.lvl` chips by `renderGutter` (`ChartEngine.ts:1103-1147`) and filled from the last bar's close at `ChartEngine.ts:1144`. `renderGutter` holds `SEP = 24` as the minimum separation between chips and `BAND = 22` as an exclusion band that keeps chips off `#lastpx`.

That exclusion band has two dependants. `frontend/src/theme/uiScale.cssContract.test.ts:53-58` exempts `#lastpx` from the rem conversion **specifically because** of it, in a comment that names `ChartEngine.ts:1088` as the computation and `ChartEngine.test.ts:243` as the pin. Once `#lastpx` leaves the DOM gutter for the price-axis band, the exclusion band has nothing to exclude and all three go together.

### 2.8 The volume profile band does not exist at all

`frontend/src/features/chart/overlays/vpProfile.ts` builds a per-price `bins` Map at `:100` and then throws it away: the return at `:129-137` is only `{ poc, vah, val, sessionHigh, sessionLow, priorDay }`. No per-bin volume series is exported and nothing draws a profile on the chart. `docs/heatmap-architecture-decisions.md:679-684` (C2) names this file as the profile's home.

So when the artifact says the profile "stays exactly where it was", it means relative to earlier drawings in that same document. **In shipped code there is nothing to move.** This is the single largest gap between the design record and the repo, and section 8 handles it by building the band as a container that renders a series supplied from outside, so this plan can land end to end whether or not the series exists yet.

### 2.9 The control row is centred on a number derived from `GUT`

`chart.css:189-192` sets `#chartctl` to `left: calc(50% - 68px)` with `transform: translateX(-50%)`. The comment at `chart.css:181-188` explains that 68 is `GUT / 2` and that the row is centred on what the engine draws rather than on the wrap. `frontend/src/features/chart/chartLayout.contract.test.ts` reads both numbers out of source with regexes and asserts `offset * 2 === gut`, so changing the chrome width without touching that test fails the suite by design.

### 2.10 The tick size is already on the client and already plumbed next to decimals

`frontend/src/types/hello.ts:23` carries `tick_size: number;` and `:25` carries `price_decimals: number;`, both validated at `frontend/src/types/guards.ts:59-88`. `decimals` reaches the engine through a four-link chain that the new tick size can follow exactly:

| Link | Location |
|---|---|
| Engine field | `ChartEngine.ts:105`, `private decimals = 2;` |
| Engine setter | `ChartEngine.ts:284-285` |
| Controller pass-through | `ChartController.ts:115`, `ChartController.ts:333-334` |
| Production call site | `frontend/src/features/chart/useChartData.ts:26`, `controller.setDecimals(facts.price_decimals)` |
| Golden harness call site | `frontend/src/features/chart/GoldenChartPage.tsx:44` |
| Unit-test call site | `frontend/src/features/chart/engine/ChartEngine.test.ts:131` |

The tick values themselves are on the Python side: ES 0.25, NQ 0.25, GC 0.10, in `src/booksmart/products/es.py`, `nq.py` and `gc.py`.

### 2.11 The golden gate, and what this change deliberately breaks

`frontend/scripts/gen-golden-fixture.mjs:9-11` states that the generator is a deliberately **independent** port of the mockup rather than an import of the engine, which is the entire reason the gate has value. It runs at W 1384, H 820, decimals 1, GC tick 0.1, and recomputes the y labels itself at `:152-153`. `ChartEngine.test.ts:128-161` compares `debugState()` against `frontend/src/test/fixtures/mockup-golden.json`, including `yLabels` at `:141`, the gutter chip order and tops, and the `#lastpx` top. `frontend/scripts/headless-golden.mjs:99-100` repeats the y-label comparison in a real browser against `GoldenChartPage.tsx`, which mounts at the fixture's fixed 1384 by 820.

Two consequences, both intended:

- 1384 is above the responsive breakpoint, so **the golden route only ever exercises the wide arm.** The narrow arm needs unit coverage of its own; the golden gate cannot reach it.
- Changing the axis rule changes `yLabels` from seven entries to however many the ladder yields, and removing `#lastpx` from the DOM removes a key the fixture holds. **Both must be regenerated with `npm run golden:gen`, never hand-patched**, and the generator must get its own independent implementation of the new ladder. If the generator imports the engine's ladder instead, the gate stops being a two-implementation comparison and becomes one formula agreeing with itself.

### 2.12 Everything else that hardcodes 136

| File | Lines |
|---|---|
| `frontend/src/features/chart/engine/ChartEngine.test.ts` | 418, 451, 624, 792 |
| `frontend/src/features/chart/overlays/draw.test.ts` | 92, 626 |
| `frontend/src/features/chart/overlays/drawings.test.ts` | 9, 16, 87 |
| `frontend/src/features/chart/chartLayout.contract.test.ts` | reads `GUT` by regex |

---

## 3. The ruled geometry

This is the specification. It contains no option letter on purpose.

### 3.1 Band table, wide arm

Left to right. `W` is the canvas CSS width, `PLOT` is what remains for the candles.

| # | Band | Width | Anchor | Owner | Contents |
|---|---|---|---|---|---|
| 0 | Plot | `W - 379` | left edge of canvas | canvas | Candles, grid, overlays, level lines, time axis |
| 1 | Volume profile | 105 px | left edge at `W - 379`; bars **right-anchored at the band's right edge, growing leftward** | canvas | One bar per price row; value-area rows at full opacity, others reduced; POC bar taller; VAH, POC and VAL name tags |
| 2 | Price axis | 74 px | left edge at `W - 274`; text left-aligned from there | canvas | One number per price row; majors bright, minors recessive; last-price filled chip; crosshair price chip |
| 3 | Resting size | 90 px | right edge at `W - 110`; bars grow leftward from that edge | canvas | One bar per resting level, ask colour above last price and bid colour below, with the size printed to the immediate left of each bar |
| 4 | Labels | 110 px | right edge at `W`; chips left-aligned inside | DOM (`#lvl-gutter`) | Level chips with no outline, each carrying a colour-matched dash |

Widths are from `gutter-contention.html:1310` and `:1333`, which give both the E and the F grid as `cols: "1fr 105px 74px 90px 110px"`. 105 + 74 + 90 + 110 = **379**.

**Band 1's anchor was corrected 2026-08-14 and had been mirrored.** It read "bars grow rightward from that edge", which puts the volume bars against the plot and is the arrangement `docs/vp-dp-sprint-plan.md` VD2 rejects by name. Every one of the five `profileBand(...)` call sites in `gutter-contention.html` passes `alignRight = true`, including option F at `:1342`, which is the ruling; `alignRight` sets `justifyContent: flex-end` (`:1122`) and `flexDirection: row-reverse` (`:1130`). Bands 0, 2, 3 and 4 were correct and are unchanged, as is the narrow arm in §3.2, which never stated a direction and whose §4.3 describes the same right-anchored overlay.

### 3.2 Band table, narrow arm

Below the breakpoint the profile band is not a column; it becomes an overlay drawn inside the plot against the plot's right edge.

| # | Band | Width | Anchor | Owner | Contents |
|---|---|---|---|---|---|
| 0 | Plot | `W - 274` | left edge of canvas | canvas | As above, plus the profile overlay in its rightmost 105 px |
| 1 | Price axis | 74 px | left edge at `W - 274` | canvas | As above |
| 2 | Resting size | 90 px | right edge at `W - 110` | canvas | As above |
| 3 | Labels | 110 px | right edge at `W` | DOM | As above |

274 = 74 + 90 + 110.

### 3.3 GD1: one function owns every x boundary

**Decision.** A new pure module `frontend/src/features/chart/engine/bands.ts` exports

```ts
export interface Bands {
  chrome: number;       // 379 or 274
  plotW: number;        // W - chrome
  profileX0: number; profileX1: number;   // equal when the band is inline
  axisX0: number; axisX1: number;
  restX0: number; restX1: number;
  labelX0: number;
  profileInline: boolean;                  // true on the narrow arm
}
export function bands(W: number, hasProfile: boolean): Bands;
```

**Rationale.** Four bands and two arms is eight boundaries; computed inline in the draw pass they will drift the moment somebody adds a band. A pure function is unit-testable without a canvas, which is the only way the narrow arm gets tested at all given that the golden route is pinned at 1384 px.

### 3.4 GD2: the profile band is present only when there is a series to draw

**Decision.** `hasProfile` is `levels.vpBand !== null && W >= PROFILE_MIN_W`. Both must hold.

**REVISED 2026-08-13 by the reconciliation at the end of this document.** The original read `profileOverlayEnabled && profileSeries !== null && W >= PROFILE_MIN_W`, against a `profileSeries` field this plan would have added to the levels payload itself. That field is deleted. `vpBand` is `docs/vp-dp-sprint-plan.md`'s V6 field on `LevelsData`, resolved in `compose.ts` from `settings.keyLevelsGear.vpProfileBand` and a non-empty bin list, which is where every other gear in this codebase is resolved. The gear check and the data check therefore live in one place and this plan reads one boolean.

**Rationale.** Section 2.8 measured that no per-bin series exists in the repo today. Under the ruled order the VP/DP sprint's Phase A ships first, so by the time this plan runs the series exists and `vpBand` is non-null whenever the gear is on. The gate still earns its place twice over: the gear can be off, and the narrow arm turns the band off by width. And if the order is ever reversed, `vpBand` is simply always null, this plan ships a complete correct 274 px layout on day one, and the 379 px layout appears by itself the moment the series lands. That is the "grow in layers" rule in `AGENTS.md` holding in both directions: no half-migrated state, and nothing worse than today ever ships.

### 3.5 GD3: no band dividers

**Decision.** No rules, hairlines or separators are drawn between bands.

**Rationale.** The artifact does not specify divider strokes, so this is a choice rather than a transcription; **it is not specified in the design and it matters**, because with no divider the axis numbers and the resting sizes float in a shared field. The choice goes to "none" because F's whole direction was subtractive: it removed every outline from the chips. Adding a rule between bands in the same change would contradict that. Reverse it with one `x.strokeRect` per boundary if it reads badly on screen.

### 3.6 GD4: the canvas paints its background across the full width

**Decision.** The background fill keeps spanning `0..W`; the canvas simply draws nothing in the rightmost 110 px, and the DOM chips sit on that background.

**Rationale.** It is what happens today and it needs no new plumbing. **Unverified:** the background fill call was not read, so confirm the fill extends past `W - gut` before relying on it; if it stops at the old gutter edge, the labels band will be transparent.

---

## 4. The responsive rule and where the breakpoint is enforced

### 4.1 GD5: one constant, one call site

**Decision.** `export const PROFILE_MIN_W = 1100;` lives in `bands.ts` and is read in exactly one place, the `hasProfile` expression inside `bands()`. No other file compares a width to 1100.

`W` is the canvas CSS width, which is `#chartwrap`'s client width, and it is the same `W` the draw pass already uses at `ChartEngine.ts:849`. It is **not** the browser viewport width, so a sidebar opening will flip the band exactly as a window resize does, which is the behaviour you want.

The artifact's wording is "below roughly 1100 px of chart width". "Roughly" is the artifact's own word; 1100 is the number it gives and it is what to code.

### 4.2 GD6: no hysteresis at the crossing

**Decision.** The comparison is a plain `>=` with no dead band and no state carried between frames.

**Rationale.** The engine is immediate mode with one `draw()` per rAF, and adding hysteresis means holding a previous-arm flag across frames, which is the first step toward the state the engine deliberately does not keep. The flicker case is a user parked within a pixel of 1100 while dragging a window edge, which resolves the moment they stop. **This is not specified in the design and it matters** if the operator finds the flip distracting during a resize; the fix is a 40 px dead band in `bands()` alone, which is one file.

### 4.3 What the narrow arm draws

The profile becomes a right-aligned overlay inside the plot: same 105 px width, same bars, same right-anchored geometry, drawn at reduced alpha so candles read through it, with the VAH, POC and VAL tags still inside it. One code path draws both arms; only the x origin and the alpha differ.

**105 px for the inline overlay is a reuse, not a transcription.** The artifact's option B has its own grid template which was not read, so it cannot be said that B used 105. Reusing 105 keeps one number in the codebase and keeps the profile's shape identical across the breakpoint, which is the point of the collapse. **The alpha value is not specified in the design and it matters**; start at 0.55 and tune on screen.

### 4.4 Below the narrow arm

At 274 px of chrome, a 600 px wrap leaves 326 px of plot and a 400 px wrap leaves 126 px. **There is no ruling covering widths that small** and this plan does not invent a third arm. Keep the existing guard shape from `ChartEngine.ts:342`, updated to test against the computed chrome rather than `GUT`, so the engine bails rather than drawing a negative-width plot. Listed in section 10.

---

## 5. The label system

### 5.1 The dash, exactly as ruled

From `gutter-contention.html:336-341`:

```css
/* the borderless chip's only mark: a colour-matched dash, same stroke the
   plot uses for a level line, so the two read as one object */
.labels .ldash {
  flex: none; width: 9px; margin-right: 5px;
  border-top: 1px dashed currentColor;
}
```

and the ruled build note, `docs/heatmap-architecture-decisions.md:1729`: the dash is "one element per label row, fixed width, `border-top: 1px dashed currentColor`, its colour taken from the same table the chip's text colour comes from".

**It is not a leader line.** It does not reach the plot, it does not point at anything, and its length does not vary. It is 9 px of the same stroke the level line uses, so that the chip and the line read as one object. Leader lines were considered and rejected earlier in the artifact.

### 5.2 GD7: the class colour moves from the border to the text

**Decision.** Rewrite `chart.css:121-138` from `border-right-color` to `color`, drop the 3 px border (`chart.css:83`), drop the background plate (`chart.css:84`), drop the border radius (`chart.css:85`), and drop `color: var(--ink-mid)` from `.lvl .d` (`chart.css:93`) so the descriptor inherits the class colour too.

```css
.lvl.res { color: var(--bear); }
.lvl.sup { color: var(--bull); }
.lvl.gex { color: var(--accent); }
.lvl.zg  { color: var(--ink-mid); }
.lvl.con { color: var(--warn); }
```

**Rationale.** Section 2.6 measured that the border is currently the only colour channel, so "remove the outline, keep the colour" is only satisfiable by moving it. `currentColor` on `.ldash` then picks the dash colour up for free, which is exactly the mechanism the ruled build note names.

**`.lvl.cob` (`chart.css:133-135`) is deleted, not converted**, because GD9 removes the chips that use it. That is the "replace, do not accumulate" rule; leaving a rule for a class nothing emits is the accumulation it forbids.

### 5.3 GD8: the chip keeps its two-line stack and its price

**Decision.** The chip markup at `ChartEngine.ts:1135` becomes a row containing the dash and a two-line text column:

```ts
el.innerHTML = `<i class="ldash"></i><span class="t"><span class="p num">${l.px.toFixed(this.decimals)}</span><span class="d">${escapeHtml(l.d)}</span></span>`;
```

with `.lvl` changing from `flex-direction: column; align-items: flex-end; right: 6px` to `flex-direction: row; align-items: center; left: 6px`. `transform: translateY(-50%)` (`chart.css:76`) is unchanged, so the chip stays centred on its price.

**This departs from the drawing, and here is why.** The artifact's chips print the level's **name only**, no price (`gutter-contention.html:1068-1103`, where `chip.textContent = spec[0]`). That works in the mockup because its label data is row-indexed by construction: `SCREEN.LABELS` at `gutter-contention.html:855-868` is `{1: GEX HI, 6: PDH, 20: PDL, 21: SESSION LOW}`, four labels each sitting exactly on a row centre. In production a level almost never lands on a row centre, and the chip is now in a column 274 px from the plot with a 9 px dash that does not reach it. Dropping the price would leave the reader nothing to tie the chip to a row. Revision 3 in `docs/heatmap-architecture-decisions.md:1644-1660` records that this exact failure is what the redesign was reacting to.

The cost of keeping it is one line of text. Reversing this is deleting one span, so the operator can overrule it cheaply after seeing it.

**A width arithmetic check, and it is tight.** The band is 110 px, 18 px narrower than today's 128. At the default text step the price is 10 px (`chart.css:88`) and the descriptor is 8.5 px (`chart.css:92`). The dash plus its margin is 14 px. The widest descriptor known is `SESSION LOW` at 11 characters, about 56 px in a 8.5 px monospace face, so the chip is about 76 px wide and fits with room. At the `xl` step the descriptor is 11.5 px (`chart.css:118`), about 76 px, so the chip is about 96 px and still fits in 110. **This is arithmetic from the stylesheet, not a browser measurement.** Add `white-space: nowrap; overflow: hidden` to `.lvl` and `text-overflow: ellipsis` to `.lvl .d`, then confirm in a browser at the `xl` step.

> **MEASURED at G8 and the paragraph above is wrong about its own premise, so the descriptors truncate.** `npm run headless:g8` renders the real chips in Chromium at both text steps and reports the descriptor field at exactly 90 px, which is the 110 band less the 6 px left offset, the 9 px dash and its 5 px margin. That part is as designed. What is not is `SESSION LOW at 11 characters` as the widest descriptor: `keyLevels.ts:184` and `:192` concatenate merge annotations onto the string, so `POC · CONFLUENCE +RESTING · BLK` is 31 characters and is already in the golden fixture. Measured: that chip wants 159 px at the default step and shows 57 percent of itself, and wants 215 px at `xl` and shows 42 percent. At `xl` even `VAH · VALUE EDGE`, at 16 characters, loses its tail at 82 percent. The ellipsis is ruled here, so truncation is the designed behaviour and nothing is broken; what is open is that the ruling was made against 11 characters and production writes 31. **How much of a level's descriptor a trader should see is the operator's decision, not the implementation's**, so G8 ships as ruled and this is recorded rather than fixed. The three ways out, if it is taken up: shorten the annotations at the source, drop the price line and give the descriptor both rows, or widen the band, which moves GD1.
>
> **RULED 2026-08-17: the first way out, taken at `de3488b`.** The operator delegated the remedy and the shortening was chosen over the other two because both of those move ruled geometry for a worst case that still would not fit. `VAH · VALUE EDGE` becomes `VAH`, dropping the mockup's teaching text and making the trio symmetric with POC and VAL; ` +RESTING · BLK` becomes ` +RESTING`, which said "a resting block" twice. The honest markers ` · APPROX`, ` · PARTIAL` and ` · NAKED` all stay.
>
> **And the result is MEASURED, not argued, because arguing it from the stylesheet is the exact mistake this block was opened to record.** `npm run headless:g8` gained a second pass that writes each string production can actually compose into a real chip's descriptor element and reads `scrollWidth` against `clientWidth`, at both text steps. Measured 2026-08-17: `POC`, `VAH`, `VAL`, `POC · APPROX`, `VAH · PARTIAL`, `SESSION HIGH`, `WEEKLY HIGH`, `PD POC`, `PDH · NAKED`, `86% · 234` and `POC +RESTING` all fit uncut at both `m` and `xl`, and those eleven are asserted rather than reported.
>
> **What the measurement changed, twice, and the second correction is the one that matters.** The first draft of this note claimed only the three-annotation stack overflowed; `POC · APPROX +RESTING` already does, at 109 px at `m` and 148 px at `xl`. Then widening the probe to the true worst cases found that **`WEEKLY HIGH · NAKED` overflows as well, at 100 px and 135 px, and that is a plain structural name carrying ONE annotation.** Eleven characters is the ruling's own example and fits on its own; the naked marker is what takes it past. So the shortening fixed the compositions it could reach and does not reach the longest structural NAMES, and the ellipsis is doing real work on an ordinary level rather than only on a pathological stack. Also overflowing, all reported rather than asserted: `POC · PARTIAL +RESTING · NAKED` at 149 px and 201 px, `SESSION HIGH +RESTING · NAKED` at 149 px and 201 px, and a liquidity `100% · 12345 +RESTING · NAKED` at 143 px and 193 px.
>
> **What is left is an operator decision, not an implementation one**, because every remaining remedy is either ruled geometry or product text: shortening `WEEKLY HIGH` or `SESSION HIGH`, or shortening the ` · NAKED` marker, changes what the trader reads on the chart. Recorded here rather than taken.
>
> **RULED 2026-08-17, second ruling on this block: shorten the structural NAMES to the register `PDH` and `PDL` already set, keep ` · NAKED` whole, and leave GD1 at 110 px.** `SESSION HIGH` becomes `HOD`, `SESSION LOW` becomes `LOD`, `WEEKLY HIGH` becomes `WKH` and `WEEKLY LOW` becomes `WKL`. The half-abbreviated `WK HIGH` was rejected on the measurement rather than on taste: `WK HIGH · NAKED` fits at `m` and wants 106 px at `xl`, so it shows 85 % and solves nothing at the step where the overflow was worst. Widening the band was rejected because it moves ruled geometry for a case that would still not fit at the maximal stack. The names chosen are the ones a gold desk already uses out loud, so the abbreviation costs the reader nothing that the spelled-out form was carrying.
>
> **Measured after the rename, all seventeen asserted at both text steps.** `POC`, `VAH`, `VAL`, `POC · APPROX`, `VAH · PARTIAL`, `PD POC`, `PD VAH`, `86% · 234`, `POC +RESTING`, `PDH · NAKED`, and the four new names with and without an annotation: `HOD`, `LOD`, `WKH`, `WKL`, `HOD · NAKED`, `WKH · NAKED`, `HOD +RESTING`. So the whole name-plus-one-annotation class now fits, which is what the ruling was for.
>
> **One survivor, measured and accepted rather than fixed: `PD POC · NAKED`.** It fits at `m` and wants 98 px at `xl`, so about 92 % of it shows. `PD POC` is the longest structural name left at six characters, and the only way past it is compressing the prior-day prefix, which buys 8 px on one level at one text step. Not taken. The maximal stacks are unchanged and are what the ellipsis was ruled for: `POC · APPROX +RESTING` at 109 px and 148 px, `HOD +RESTING · NAKED` at 105 px and 142 px, `POC · PARTIAL +RESTING · NAKED` at 149 px and 201 px, and a liquidity `100% · 12345 +RESTING · NAKED` at 143 px and 193 px.
>
> **`historyLevels.ts` keeps `S-HIGH` and `S-LOW`, and that is not an oversight.** Those segments are one PRIOR session's extremes drawn across it, so "of day" would be false of them, and they carry no gutter chip anyway; the engine draws them as in-plot mini-labels when a segment is wide enough. The two registers were already different before this ruling, since the live layer said `SESSION HIGH` where the history layer said `S-HIGH`.
>
> The golden fixture keeps the old strings on purpose: its chips are the mockup's verbatim, injected pre-composed, so the golden gate pins the renderer against the mockup rather than against this copy. That is also why the probe writes the production strings into a chip instead of reading the ones the route renders. It is also why this rename regenerates the fixture with no content diff.

### 5.4 What the label band is left holding

The artifact says four chips: "What remains is what has no other representation anywhere on the chart: GEX HI, PDH, PDL, SESSION LOW. Four chips in 110 px" (`gutter-contention.html:651-656`).

**Four is a property of the mockup, not a target for production.** The mockup's screen model carries exactly four labels (section 5.3). In production, the band holds every level `pushGutter` receives, which is support and resistance, GEX, zero-gamma, prior-day high and low, session high and low, and the contention class. The ruling thins that list in exactly three ways and no others:

1. **RESTING chips go, permanently.** The resting band prints the size.
2. **POC, VAH and VAL go, unconditionally.**
3. **Liquidity levels go, and this one is scheduled rather than immediate.**

**Items 2 and 3 are operator rulings of 2026-08-17 and they replace what this section said before.** Item 2 used to read *"but only while the profile band is present. The band names them itself."* Item 3 did not exist, and the section closed *"Nothing else is removed."* Both are superseded. The operator's words, given against two screenshots of the label band:

- **On the trio:** *"There should be no VAH/VAL/POC labels in the labels section."* No condition and no fallback. Where the profile band is present it names them itself; where it is not, they are named nowhere.
- **On liquidity:** *"once the heatmap sprint is in, there will be no labels for liquidity levels in the labels section (none)."* The heatmap draws those levels on the plot, so the chip repeats what the reader is already looking at. The parenthetical is the operator's own and rules out a thinned survivor as well as the full set.

**Item 3 takes effect with the heatmap and not before**, which is the whole of the difference between the two. Until the heatmap ships, the chip is the liquidity level's only surface, so removing it early is a straight loss rather than a de-duplication. The same ruling is recorded at `docs/heatmap-poc-plan.md` section 1, so the heatmap sprint finds it without reading this plan.

**What item 2 costs, stated here so nobody rediscovers it as a defect.** With the trio's chips gone unconditionally, and with the in-band name tags themselves behind a toggle the operator asked for on the same day (`tasks/vp-dp-phase-b.md`, the marker item), there is a reachable state in which the trio's dashed lines are drawn and named nowhere on the pane: band gear off, or band on with tags hidden. That is a state the operator can only reach by asking for it twice, so it is accepted rather than guarded. It is worth naming because the previous wording existed precisely to prevent it, and the ruling removes the guard on purpose.

Nothing else is removed. If the band is visually crowded on a busy day, that is a separate question about how many levels the overlay pushes and it is not ruled here.

### 5.5 GD9: remove the RESTING chips and their descriptor together

**Decision.** Delete `levelsOverlay.ts:251`, and delete the `d:` field from the object built at `overlays/cob.ts:33`, along with `.lvl.cob` from `chart.css:133-135`.

**Rationale.** `cob.ts:33`'s `RESTING ${Math.round(b.size)}` string exists only to be printed by that chip. Leaving it behind is dead code that the next reader will assume is live. `npm run knip` will name it if it is missed.

### 5.6 GD10: POC's filled-chip treatment goes to the band tag, not to the gutter chip

**The two ruled sentences point in different directions.** `docs/heatmap-architecture-decisions.md:1715` puts POC, VAH and VAL "inside the profile band, not in the label gutter", while `:1729` says "POC is a filled chip rather than a coloured-text one and takes the dash in the POC colour". A filled chip that takes a dash is a label-gutter object, and POC is not supposed to be in the label gutter.

**Decision.** The filled treatment is applied to the POC **name tag inside the profile band**, which is where the ruling puts POC. In the one case where POC still falls back to a gutter chip (no profile series at all, per GD2), it takes the same coloured-text chip as everything else.

**Rationale.** The artifact's `labelBand` does carry a filled-POC branch (`gutter-contention.html:1068-1103`, `background: col; color: #0A0D13; fontWeight: 700`), but that branch is unreachable in the F rendering, because the F screen model has no POC in `LABELS`. It is left over from options A, B, C and D, where POC was a gutter chip. Porting an unreachable branch would be porting a superseded option.

This is an interpretation of a genuine contradiction in the ruling, so it is in section 10 as an open item.

**The fallback half of this decision is DEAD as of the 2026-08-17 ruling, and the decision is smaller than it was.** The sentence above about "the one case where POC still falls back to a gutter chip" described the state where there is no profile series at all. Section 5.4 item 2 now excludes the trio from the label gutter unconditionally, so there is no case left in which POC takes a gutter chip of any kind, filled or coloured-text. What survives of GD10 is only its first half: the filled treatment belongs to the POC name tag inside the band. The contradiction it was resolving is resolved the same way, by a stronger route: the register's `:1729` sentence about a filled chip taking a dash now has no object at all.

---

## 6. The row step

### 6.1 The ruled rule

`gutter-contention.html:619-626`: "hold the row height at a legibility floor of about 16 px, then take the finest step from a fixed ladder (0.25, 0.5, 1, 2, 5, 10, 25) that still fills the available height. The step moves with the zoom; the look never changes."

Confirmed by the artifact's own footer: E was drawn at 22 rows with step 1.00 above a 16 px row floor, against 24 rows for A, B and C. The mid price 29,911.00 came from a live `rithmic.mbp.NQU6.CME` sample. The artifact is a mockup, not a screenshot.

### 6.2 GD11: the ladder is filtered for tick legality, and the tick is always in it

**Decision.** The candidate steps are

```
LADDER = [0.25, 0.5, 1, 2, 5, 10, 25]
candidates(tick) = sort(unique( [tick] + { v in LADDER : v is a whole multiple of tick } ))
```

**Rationale.** A row at a price that is not a whole multiple of the tick names a price that cannot trade. The ruled ladder was drawn against NQ, where every value is legal, so the artifact never had to face it.

| Product | Tick | Ladder after filtering | Ladder in ticks |
|---|---|---|---|
| ES | 0.25 | 0.25, 0.5, 1, 2, 5, 10, 25 | 1, 2, 4, 8, 20, 40, 100 |
| NQ | 0.25 | 0.25, 0.5, 1, 2, 5, 10, 25 | 1, 2, 4, 8, 20, 40, 100 |
| GC | 0.10 | 0.10, 0.5, 1, 2, 5, 10, 25 | 1, 5, 10, 20, 50, 100, 250 |

ES and NQ reproduce the ruled seven exactly. GC drops 0.25 because 0.25 / 0.10 is 2.5, and gains 0.10 as its own finest step.

**The cost, stated plainly: GC's ladder has a 5x jump from 0.10 to 0.5.** Zooming through that boundary changes the row spacing by a factor of five in one step, where ES and NQ change by two. Nothing in the ruling covers it and no intermediate value is invented here, because 0.2 and 0.3 are not on the ruled ladder. Section 10 carries it.

### 6.3 The float trap, which will bite if you use the modulo operator

`0.5 % 0.1` evaluates to `0.09999999999999995` in IEEE 754, not zero, so a naive modulo test **rejects 0.5 on GC**, which is wrong. Test with an epsilon on the quotient instead:

```ts
const isWholeMultiple = (v: number, tick: number) =>
  Math.abs(v / tick - Math.round(v / tick)) < 1e-6;
```

This accepts 0.5 on GC (`0.5 / 0.1 = 4.999999999999999`, distance from 5 is about 1e-15) and correctly rejects 0.25 (`0.25 / 0.1 = 2.4999999999999996`, distance from 2 is about 0.5).

### 6.4 GD12: the floor scales with the text size, and 16 is the default

**Decision.**

```ts
const ROW_MIN_PX = Math.max(16, FS + 6);
```

**Rationale.** The ruled floor is 16 px, and at the default text step (`FS = 9.5`, `types.ts:259`) this yields exactly 16, so the default behaviour is the ruled behaviour and the golden fixture is unaffected by the scaling clause. At `l` it gives 17 and at `xl` it gives 18.5, which keeps a 12.5 px glyph from filling its row. At `xs` and `s` the 16 floor still binds, which is correct: 16 px is a legibility floor, not a proportion.

### 6.5 The selection, and where the rows land

```ts
const plotH = H - PAD_T - PAD_B;               // ChartEngine.ts:47-48
const threshold = ROW_MIN_PX * (hi - lo) / plotH;
const step = smallest candidate >= threshold;
const first = Math.ceil(lo / step) * step;     // rows anchored in ABSOLUTE price
for (let p = first; p <= hi; p += step) { ... }
```

**Anchoring to absolute price rather than to `lo` is load-bearing.** If the first row were `lo` itself, every row would slide continuously while panning and the numbers would churn on every frame. Anchored absolutely, the rows sit still and only enter and leave at the edges.

### 6.6 What happens when no candidate is large enough

`step = 25` covers a range of at most `25 * plotH / ROW_MIN_PX`. At the golden height (H 820, so `plotH = 776`) that is 1,212.5 points. An NQ range wider than that at that height exhausts the ladder.

**This is not specified in the design and it matters.** The chosen fallback is to double the largest candidate until the floor holds: 25, 50, 100, 200 and so on. Doubling rather than a new ladder because it needs no new numbers and it cannot produce a tick-illegal value from a legal one.

### 6.7 GD13: majors are decided in absolute price space

**Decision.** A row is a major when `Math.round(price / step) % 4 === 0`.

**Rationale.** The artifact uses `i % m.LABEL_EVERY === 1` with `LABEL_EVERY = 4` (`gutter-contention.html:1055-1057`), which is a **row index**. A row index is meaningless in production because it changes with every pan. The absolute-price form gives the identical every-fourth-row cadence and does not move while panning. At step 1 near 29,911, the majors are 29,908, 29,912, 29,916 and so on.

**Every row carries a number**, per the ruling; majors are simply drawn brighter. Take the recessive colour from `C.low`, which is what the axis uses today (`ChartEngine.ts:882`), and the emphasised one from the brighter ink token in `frontend/src/features/chart/engine/tokens.ts`.

### 6.8 GD14: grid lines draw on majors only

**Decision.** The plot's horizontal grid lines are drawn at major rows and nowhere else.

**Rationale.** Today grid and labels share one seven-iteration loop (`ChartEngine.ts:871-884`). Once labels go per row, a grid line per row would be a dense hatch across the candles. Majors keep the grid density close to where it is now: at step 1 across a 22-point range, majors give about six lines against today's seven. **The design does not specify the grid at all and it matters**, since the alternative reading is that the grid disappears entirely. Majors-only is chosen because it preserves both the current density and the alignment between a grid line and a bright number.

### 6.9 The last price

`#lastpx` moves into the price-axis band as a filled chip drawn on the canvas at the exact price, and the DOM element is deleted along with the `BAND = 22` exclusion band that existed only to protect it (section 2.7). The row containing the last price is **not** separately highlighted; the chip is the highlight.

**Width headroom, by arithmetic from `FS_MAP` and not from a browser.** The worst case is NQ at two decimals: `29911.00` is 8 characters. Consolas advances about 0.55 em, so at the default 9.5 px that is about 42 px, and at `xl` 12.5 px it is about 55 px. With the 8 px left inset the axis band uses about 50 px and 63 px of its 74. It fits at every text step, with the least room at `xl`. **Confirm this in a browser at `xl` before closing the item.**

The chip prints the last bar's close, which is what `ChartEngine.ts:1144` prints today. Revision 3 says "the last trade". The engine holds bars, not trades, so the two differ by at most one bar. This is unchanged behaviour, called out so nobody reads it as a regression.

The crosshair price chip (`ChartEngine.ts:1059-1061`, 58 by 16) also moves into this band. 58 fits in 74.

---

## 7. VAH, POC and VAL

### 7.1 Inside the profile band

`docs/heatmap-architecture-decisions.md:1715`: POC and VAL "are named inside the profile band, not in the label gutter, and their dashed lines run the" width of the chart.

Each of the three gets a short text tag placed inside the 105 px band at its own price, vertically centred on it, on a backing plate so the name stays readable where the dashed line crosses it. `docs/heatmap-architecture-decisions.md:1687` records exactly that reason for the backing: "it punches the gap the dashed line needs to stay readable where the name crosses it". The artifact draws the tag at `((row + 0.5) / ROWS * 100)%` with a `--plot-2` backing and no border (`gutter-contention.html:1105-1173`); in production, position it at `px2y(price)` and take the backing from the nearest available token in `engine/tokens.ts`.

POC keeps its own colour. VAH and VAL take the recessive ink.

**Drawn by `docs/vp-dp-sprint-plan.md`, not by this plan.** The three tags come out of that sprint's V5 layout function and are placed by its V9. Sections 7.1 and 7.2 stay here because they are the transcription of the ruling and this plan's band table depends on them, but neither is a work item of this plan. See the reconciliation at the end of this document.

### 7.2 The value area is carried by the bars

No shaded band behind the candles and no shaded band inside the profile. Rows inside the value area draw their bar at full opacity; rows outside draw at reduced opacity; the POC row draws taller as well as at full opacity. The artifact's values are `.pbar { opacity: .34 }`, `.row.inva .pbar { opacity: 1 }` and `.row.pocrow .pbar { height: 88%; opacity: 1 }` (`gutter-contention.html:1105-1173`). Carry 0.34, 1.0 and the taller POC bar directly.

Same handover as 7.1: the VP/DP sprint's V5 owns this classification and already carries these three values, citing the same artifact lines. If the two ever disagree, the artifact settles it.

### 7.3 The dashed lines across the plot

**All three become dashed. Today all three are solid** (section 2.5), so this is a change to production, not a preservation of it, whatever `docs/heatmap-architecture-decisions.md:1658` says about "before".

Use dash pattern `[4, 4]`, which is what the artifact's own heat pass uses for these three lines (`g.setLineDash([4,4])` in `paintHeat`). It is distinct from GEX at `[6, 4]` (`levelsOverlay.ts:113`) and from zero-gamma at `[2, 3]` (`levelsOverlay.ts:117`), so the three level families stay tellable apart.

The lines run the full plot width and continue across the profile band, so a name tag and its line are visually one object. POC keeps its colour; VAH and VAL keep the alphas the artifact uses, 0.55 for the two edges against 0.95 for POC.

**The dashing applies whether or not the profile band is present.** Gating a line style on a band's presence would be a second condition earning nothing.

### 7.4 Where the three levels come from

`frontend/src/features/chart/overlays/keyLevels.ts:90-94` already pushes POC, VAH and VAL as key levels, and `keyLevels.ts:199` resolves the class. Today the POC, VAH and VAL identity survives only inside the label string, so the drawing code cannot tell them apart from any other level. Give the three a dedicated field on the levels payload, following the pattern already used for `heat` at `keyLevels.ts:165`, which sets an optional field by post-assignment after the drafts are built. That gives the renderer the three prices directly, without string matching. **This field is G13's, and it survives the reconciliation.** It was originally added by G12, which is deleted.

⚠️ **It is NOT the same thing as the three levels inside `vpBand`, and merging them breaks 7.3.** The VP/DP sprint's `VpBandSpec` also carries POC, VAH and VAL, for the band's own value-area classification and its tags. The two look like duplicates and are not, because their conditions differ: `vpBand` is null whenever the gear is off or the band is collapsed, while 7.3 rules that the dashing applies **whether or not the profile band is present**. Deduplicating the field into `vpBand` would silently make the dash conditional on the band. Both read the same `vp` source, so there is no risk of them disagreeing, only of one being deleted as redundant.

**The `pushGutter` exclusion moves to the VP/DP sprint's V9.** When the profile band names the three inside itself, they are excluded from `pushGutter` so they do not appear twice; when it does not, they keep their chips exactly as today. That exclusion is the same edit as moving the names into the band, it cannot be verified without the names being there, and V9 already specifies and tests it. This plan does not touch `pushGutter` for these three.

---

## 8. Work items

Ordering is dependency order: the pure functions first, then the wiring, then the per-band drawing, then the gates.

**Verification commands used below**, all from `frontend/package.json:7-31`:

```
cd frontend && npm run typecheck
cd frontend && npm run test -- --run <path>
cd frontend && npm run build
cd frontend && npm run lint
cd frontend && npm run knip
cd frontend && npm run golden:gen
cd frontend && npm run headless:golden
cd frontend && npm run check:no-legacy-client
```

No Python file changes, so `python -m pytest tests -q` and `python -m ruff check src scripts tests` are not required by this work. Run them once at the end anyway, because the tree is shared with a concurrent session and a red suite you did not cause is a STOP condition you want to discover early rather than late.

---

### G1. Band geometry module

**Changes.** New `frontend/src/features/chart/engine/bands.ts` exporting `PROFILE_MIN_W = 1100`, the `Bands` interface and `bands(W, hasProfile)` per GD1, GD2 and GD5. No other file changes.

**Red before green: YES, red first.** This is a function with a computed return value, not layout. `AGENTS.md` exempts "pure layout, colour and copy"; a function that can return the wrong number is none of those.

**Test that pins it.** New `frontend/src/features/chart/engine/bands.test.ts`:

- `bands(1384, true).chrome === 379` and the four boundaries are 1005, 1110, 1184, 1274. ⚠️ **Corrected 2026-08-17 during implementation; this line read 1200 for the third boundary and that was an arithmetic slip.** The specification is the band table in §3.1, transcribed from the study's own grid template `cols: "1fr 105px 74px 90px 110px"`: plot ends at 1005, the profile's 105 ends at 1110, the axis's 74 ends at **1184**, the resting band's 90 ends at 1274 and the labels' 110 ends at 1384. 1200 is what you get if the resting band precedes the axis, which is neither what §3.1 says nor what the study lays out. `1200` appeared exactly once in this document; every other statement of the layout is consistent with 1184.
- `bands(1384, false).chrome === 274`, `profileInline === true`, `profileX0 === profileX1`.
- `bands(1100, true).chrome === 379` and `bands(1099, true).chrome === 274`, which pins the breakpoint on both sides.
- `bands(W, hasProfile).plotW === W - chrome` for a table of widths.

**Mutation to prove the guards are load-bearing.** Change `>=` to `>` in the `PROFILE_MIN_W` comparison and confirm the 1100 case fails; change 105 to 100 and confirm the boundary case fails; revert both and re-run the whole file. Per `AGENTS.md`, a new guard in front of an old one can unpin the old one, so re-run the file rather than the single case.

**Verify.** `npm run test -- --run src/features/chart/engine/bands.test.ts` and `npm run typecheck`.

---

### G2. Tick-legal price ladder

**Changes.** Add to `frontend/src/features/chart/engine/axes.ts`:

```ts
export const LADDER = [0.25, 0.5, 1, 2, 5, 10, 25] as const;
export function rowStep(range: number, plotH: number, tick: number, rowMinPx: number): number;
export function priceRows(lo: number, hi: number, step: number): number[];
```

implementing GD11, GD12, the epsilon quotient test from section 6.3, the absolute anchoring from section 6.5 and the doubling fallback from section 6.6.

⚠️ **CORRECTED 2026-08-17 during implementation. This paragraph said to delete `yLabels` (`axes.ts:83-89`) and `GRID_STEPS` (`axes.ts:13`) in this same item; it now says the opposite, and the reason is that the instruction contradicted this item's own verify step.** `ChartEngine.ts:21` imports both, `:400` calls `yLabels` inside `debugState()` and `:874` reads `GRID_STEPS` in the axis draw loop. Deleting them here leaves the tree unable to compile until G5, so `npm run typecheck` below could not pass, and that half-migrated state is what the "grow in layers" rule forbids. **Each deletion moves to the item that removes its last caller: `yLabels` to G4, which rewires `debugState` to `priceRows`, and `GRID_STEPS` to G5, which replaces the seven-iteration loop.** In the same commit as the rewire, not later. "Replace, do not accumulate" is satisfied by that, because nothing supersedes either symbol until those items run.

⚠️ **And the caller list this paragraph asked you to confirm is FALSE, measured 2026-08-17.** `yLabels` and `GRID_STEPS` are not read only at `ChartEngine.ts:399` and `:871`. `debugState().yLabels` is consumed by `ChartEngine.test.ts:142`, `GoldenChartPage.tsx:20`, `scripts/headless-golden.mjs:99-100` and `src/test/fixtures/mockup-golden.json:1679`. Most importantly `scripts/gen-golden-fixture.mjs:152-153` carries its own hand-written copy of the seven-label formula, independent of `axes.ts`. G10 regenerates the fixture with that script, so unless the script moves to `priceRows` as well, G10 regenerates a fixture that still describes the six-interval axis and the golden gate goes green on the wrong answer. Section 10's "unverified" entry for this is struck.

**Red before green: YES, red first.** Arithmetic with three named traps in it.

**Test that pins it**, extending `frontend/src/features/chart/engine/axes.test.ts` if it exists, otherwise a new file:

- `rowStep` with tick 0.25 returns each of the seven ruled values across a table of ranges.
- **The float trap:** with tick 0.10, 0.5 is in the candidate set and 0.25 is not. This one case is what a modulo implementation fails.
- With tick 0.10 and a very small range, `rowStep` returns 0.10 and not 0.25.
- Every value `rowStep` returns satisfies `Math.abs(v / tick - Math.round(v / tick)) < 1e-6` over a swept range.
- The returned step never produces a row shorter than `rowMinPx`; sweep `range` from 1 to 3000 at `plotH = 776` and assert `step * plotH / range >= rowMinPx` every time. This also exercises the doubling fallback above 1,212.5.
- `priceRows(29907.3, 29929.7, 1)` starts at 29908 and every entry is a whole multiple of the step.
- Anchoring: `priceRows(lo, hi, step)` and `priceRows(lo + 0.3, hi + 0.3, step)` share every row that lies inside both ranges. This is the pan-stability guard.

**Mutation.** Replace the epsilon test with `v % tick === 0` and confirm the GC 0.5 case fails. Change `Math.ceil` to `Math.floor` in `priceRows` and confirm the anchoring case fails. Change `>=` to `>` in the floor comparison and confirm the sweep fails. Revert each, re-run the whole file.

**Verify.** `npm run test -- --run src/features/chart/engine/axes.test.ts` and `npm run typecheck`.

---

### G3. Plumb the tick size to the engine

**Changes.** Following the chain measured in section 2.10, exactly:

| File | Change |
|---|---|
| `frontend/src/features/chart/engine/ChartEngine.ts:105` | add `private tickSize = 0;` beside `decimals` |
| `frontend/src/features/chart/engine/ChartEngine.ts:284` | add `setTickSize(v: number)` beside `setDecimals`, same coalesced-draw shape |
| `frontend/src/features/chart/ChartController.ts:115` | add `if (opts.tickSize !== undefined) this.engine.setTickSize(opts.tickSize);` |
| `frontend/src/features/chart/ChartController.ts:333` | add `setTickSize(v: number)` beside `setDecimals` |
| `frontend/src/features/chart/useChartData.ts:26` | add `controller.setTickSize(facts.tick_size);` beside the decimals call |
| `frontend/src/features/chart/GoldenChartPage.tsx:44` | add `controller.setTickSize(golden.tickSize);` |
| `frontend/src/features/chart/engine/ChartEngine.test.ts:131` | add `engine.setTickSize(golden.tickSize);` |

`0` means "tick not known yet"; in that case `rowStep` uses the unfiltered ruled ladder. The initial frames before the hello payload arrives therefore behave like NQ, which is the artifact's own reference product.

**Red before green: YES, red first**, because a setter that never reaches the ladder is a silent failure that green tests will not notice. Write one test that sets the tick to 0.10 and asserts the resulting `debugState().rowStep` is a legal GC step, before writing any of the plumbing.

**Test that pins it.** A case in `ChartEngine.test.ts` that constructs an engine, calls `setTickSize(0.1)` and `setDecimals(1)`, and asserts the ladder never returns 0.25.

**Mutation.** Drop the `setTickSize` call from `ChartController.ts:115` and confirm a controller-level test fails. Revert.

**Verify.** `npm run test -- --run src/features/chart/engine/ChartEngine.test.ts` and `npm run typecheck`.

---

### G4. Replace `GUT` with the band layout inside the engine

**Changes** in `frontend/src/features/chart/engine/ChartEngine.ts`:

- Delete `const GUT = 136;` (`:46`) and the comment above it (`:45`), which describes an overlap this change ends.
- Call `bands(W, hasProfile)` once per draw and once in `hitContext`; pass `plotW: b.plotW` at `:849` and `:349` in place of `plotW: W - gut`.
- Change the guard at `:342` from `W <= GUT` to a test against the computed chrome.
- Put the band x-ranges on the `DrawContext` (`frontend/src/features/chart/engine/types.ts`), so overlays draw into named bands rather than deriving positions from `gut`. Keep `gut` on the context as `b.chrome` for the overlays that only need the plot's right edge, so this item is not a rewrite of every overlay.
- Set `--chart-chrome` as a CSS custom property on `#chartwrap` whenever the computed chrome changes, for G11.
- Extend `debugState()` (`:394-401`) to return `rowStep` and the `Bands` object alongside `yLabels`, and change `yLabels` at `:399` to come from `priceRows`.

**Red before green: NO for the geometry itself**, which is pure layout, **but YES for `debugState`'s new keys**, because the golden gate reads them and a missing key silently weakens the gate. Assert the keys exist before adding them.

**Test that pins it.** Update the four hardcoded 136 sites in `ChartEngine.test.ts:418,451,624,792` to read the chrome from `debugState().bands.chrome`, so the number stops being duplicated in tests at all. Same for `overlays/draw.test.ts:92,626` and `overlays/drawings.test.ts:9,16,87`.

**Verify.** `npm run test -- --run src/features/chart` and `npm run typecheck`. Expect the golden test to fail here; G10 fixes it, and it must not be silenced before then.

---

### G5. Price-axis band

**Changes** in `ChartEngine.ts:871-884`: replace the seven-iteration loop with a per-row loop over `priceRows`. Grid lines on majors only (GD14). Labels on every row, majors bright and minors in `C.low`. Draw the last-price filled chip in this band and move the crosshair price chip's x origin (`:1059-1061`) to the axis band.

**Red before green: NO.** This is layout and colour, which `AGENTS.md` exempts. The correctness that could break is in `priceRows` and `bands`, both already pinned by G1 and G2, and in the golden gate, which G10 re-arms.

**Verify.** `npm run test -- --run src/features/chart`, then eyeball at the three text steps in the dev server.

---

### G6. Resting-size band

**Changes.** Move the drawing out of `levelsOverlay.ts:142-150` into a new `frontend/src/features/chart/engine/restingBand.ts`, per the "a new concern gets its own module" rule.

Geometry, **derived rather than transcribed**, because the artifact's band is a CSS flex row with percentage widths (`gutter-contention.html:996-1004`) and those do not transfer to a canvas. Within the ruled 90 px:

| Piece | Value | Source |
|---|---|---|
| Right inset | 4 px | derived |
| Maximum bar length | 58 px | derived |
| Gap between size text and bar | 4 px | derived |
| Size text field | 24 px, right-aligned against the bar's left edge | derived, 90 minus the three above |
| Minimum bar length | 3 px | `gutter-contention.html:996-1004` |
| Colour above the last price | `C.bear` | `docs/heatmap-architecture-decisions.md:1644-1660`, "Red above the last trade, green below" |
| Colour below the last price | `C.bull` | same |

**The scale becomes relative, not absolute.** The artifact scales each bar against the largest resting size currently in view (`sz / m.MAXREST`), where today's code uses `Math.min(90, l.size / 8)`, an absolute scale with a cap (`levelsOverlay.ts:146`). Take the artifact's rule: recompute the maximum over the visible price range every frame. The cost is real and is accepted by the design: a bar's length has no meaning across two different frames. The printed size carries the absolute value, which is why the ruling puts it there.

A 24 px text field holds four characters at the default 9.5 px monospace, so the size needs compact formatting. **Corrected during G6: the rule as first written here was two tiers, and it contradicts the four-character constraint from 10,000 up.** It said "print the integer below 1000 and one decimal with a `k` suffix at or above it, giving at most four characters up to 999.9k", but `10.0k` is five characters, `99.5k` is five, and `999.9k` is six; 99,500 is one of this item's own listed test inputs. The constraint is the one derived from the ruled geometry, so it stands and the rule gives. Three tiers:

| Size | Prints | Characters |
|---|---|---|
| 0 to 999 | the integer, `999` | up to 4 |
| 1,000 to 9,949 | one decimal, `9.9k` | 4 |
| 9,950 up | the rounded integer, `100k` | 4 to 999,499 |

The middle tier ends at 9,950 rather than 10,000 because 9.999 rounds up to 10.0, so a cut at 10,000 would emit the five-character form for the last fifty lots below it. The text is right-aligned and grows left, so anything past 999,499 bleeds into the price axis rather than being clipped; no product here has a million lots resting at one price.

**Red before green: MIXED.** The size formatter and the visible-maximum computation are pure functions with return values, so **red first for those two**. The drawing itself is layout and is exempt.

**Test that pins it.** New `restingBand.test.ts`: the formatter across 0, 7, 999, 1000, 1250, 99500; the maximum ignores levels outside `[lo, hi]`; the bar length is never below 3 and never above 58; the colour flips at the last price with a case on each side and one exactly on it.

**Mutation.** Change the maximum to include out-of-range levels and confirm the culling case fails. Change the `>` to `>=` at the last-price colour split and confirm the on-the-price case fails. Revert, re-run the file.

**Verify.** `npm run test -- --run src/features/chart/engine/restingBand.test.ts` and `npm run typecheck`.

---

### G7. Remove the RESTING chips

**Changes.** GD9: delete `levelsOverlay.ts:251`, delete the `d:` field at `overlays/cob.ts:33`, delete `.lvl.cob` at `chart.css:133-135`.

**Red before green: YES, red first.** The contents of the gutter change, which is behaviour. Write the assertion that no gutter item carries `cls: 'cob'` and watch it fail before deleting anything.

**Test that pins it.** In `overlays/draw.test.ts`, feed a levels payload containing COB entries inside the visible range and assert `pushGutter` receives none of them while the resting band still draws bars for all of them. Both halves matter: asserting only the absence would pass if COB data stopped arriving entirely.

**Mutation.** Restore the `pushGutter` line and confirm the new case fails. Revert.

**Verify.** `npm run test -- --run src/features/chart/overlays/draw.test.ts` and `npm run knip`, which should report no newly orphaned export.

---

### G8. Label band restyle

**Changes.** GD7 and GD8 in `frontend/src/features/chart/chart.css` and `ChartEngine.ts:1135`. Also change `#lvl-gutter`'s width from 128 to 110 (`chart.css:70`). Add the `.ldash` rule transcribed from `gutter-contention.html:336-341`, converted from the flex context to the row layout GD8 specifies.

**Red before green: NO.** Colour and layout, both exempt.

**But two contract tests change and they are not exempt.** `frontend/src/theme/uiScale.cssContract.test.ts:42-58` enumerates the selectors held in px, including `.lvl .p` and `.lvl .d`. If `.lvl` gains a new child the list may need `.ldash`; if `#lastpx` leaves in G9 its entry at `:58` must go with the comment at `:53-57` that explains it. Update these deliberately and read the comment before editing, because it records why each exemption exists.

**Verify.** `npm run test -- --run src/theme/uiScale.cssContract.test.ts`, `npm run build`, then a browser check of the widest descriptor at the `xl` text step per section 5.3.

---

### G9. Retire the DOM last-price chip and the exclusion band

**Changes.** Delete `#lastpx` from `chart.css:139-149`, its creation and update from `renderGutter` (`ChartEngine.ts:1103-1147`, including the `:1144` text assignment), the `BAND = 22` exclusion computation at `ChartEngine.ts:1088`, and the exemption entry at `uiScale.cssContract.test.ts:58` with its comment at `:53-57`. `SEP = 24`, the chip-to-chip separation, **stays**; only the last-price exclusion goes.

**Red before green: YES, red first.** `ChartEngine.test.ts:243` currently pins the exclusion band. Removing a pinned behaviour is an un-pinning, and the honest form is to write the replacement expectation (chips may now occupy the whole band, and no `#lastpx` element exists) and watch the old test fail against it before touching the engine.

**Test that pins it.** Replace `ChartEngine.test.ts:243` with a case asserting that a chip at the last price is no longer displaced, plus a case asserting `#lastpx` is absent from the DOM after a draw.

**Mutation.** Reinstate the exclusion band and confirm the new displacement case fails. Revert.

**Verify.** `npm run test -- --run src/features/chart/engine/ChartEngine.test.ts`.

---

### G10. Regenerate the golden fixture

**Changes.**

1. Add the new ladder to `frontend/scripts/gen-golden-fixture.mjs` as **an independent implementation**, replacing the `yLabels` recomputation at `:152-153`. Do not import from `axes.ts`. The header at `:9-11` states why, and importing would quietly convert a two-implementation gate into a tautology.
2. Add `tickSize: 0.1` to the fixture, which the generator already carries as GC's tick.
3. Remove the `#lastpx` top from the fixture and from the comparison at `ChartEngine.test.ts:128-161`.
4. Add `rowStep` and `bands` to the comparison.
5. Run `npm run golden:gen`. **Do not hand-edit `frontend/src/test/fixtures/mockup-golden.json`.**
6. Update `frontend/scripts/headless-golden.mjs:99-100` for the new label set.

**Red before green: NOT APPLICABLE.** The fixture is a regenerated artifact, not an assertion someone writes.

**Verify.** `npm run test -- --run src/features/chart/engine/ChartEngine.test.ts` and `npm run headless:golden`. Both must be green in the same run; a green unit test with a red headless probe means the engine and the browser disagree, which is precisely what this gate exists to catch.

**Expect a large diff in `yLabels`.** Seven entries become however many the ladder yields at the fixture's range, which for a GC range of roughly 20 points at `plotH = 776` will be tens of rows. That is the intended change, not a defect. Sanity-check that every value is a whole multiple of 0.1.

---

### G11. Re-centre the control row

**Changes.** GD1 leaves the chrome variable, so the literal 68 at `chart.css:191` cannot survive. Replace it:

```css
#chartctl {
  left: calc(50% - var(--chart-chrome, 136px) / 2);
}
```

with the property set on `#chartwrap` by G4. `transform: translateX(-50%)` (`chart.css:192`) is unchanged. Rewrite the comment at `chart.css:181-188`, which currently explains the 68 and cites `GUT = 136`.

Rewrite `frontend/src/features/chart/chartLayout.contract.test.ts`: the `offset * 2 === gut` assertion cannot hold against a variable. Assert instead that the CSS reads `--chart-chrome` and that the engine writes a property of that exact name, which pins the same coupling in a form that survives the change.

**Red before green: YES, red first.** The contract test **is** the deliverable here; there is nothing else to verify. Write the new assertions, watch them fail, then make them pass.

**Mutation.** Rename the property in the engine only and confirm the contract test fails. Revert.

**Verify.** `npm run test -- --run src/features/chart/chartLayout.contract.test.ts`, then a browser check that the row sits over the candles' centre in both arms.

---

### G12. DELETED 2026-08-13. `profileBand.ts` belongs entirely to the VP/DP sprint

**The number is left standing rather than reused**, so that anything already referring to G12 lands here instead of on a different item. There are 13 work items, not 14.

**What it was.** A new `frontend/src/features/chart/engine/profileBand.ts` drawing the band container: bars from a supplied series, the three opacity levels, the taller POC bar, the three name tags, and the inline variant for the narrow arm. Plus two fields on the levels payload, the per-bin series and the three level prices.

**Why it goes.** `docs/vp-dp-sprint-plan.md`'s V5 and V6 create the same file, and G12 was written as a stub for them by its own admission: it shipped "drawing nothing until the parallel plan supplies it". It existed because this plan needed something to prove the 105 px slot is real. What it actually needs for that is a boolean, not a module, and its own test said so: "with a null series nothing is drawn and `bands()` reports 274; with a series the bars appear and `bands()` reports 379" is the 274/379 arithmetic, which **G1 already asserts on both arms** at three widths. Nothing was lost in deleting it.

**Where each half went.**

| G12 held | Now owned by |
|---|---|
| `profileBand.ts` and its tests, the whole file | VP/DP V5 (pure layout) and V6 (draw) |
| Value-area alpha, taller POC bar | VP/DP V5, which already carries 0.34 / 1.0 from the same artifact lines |
| The three name tags | VP/DP V9 |
| The per-bin series field on the levels payload | VP/DP V6's `vpBand`, resolved in `compose.ts` |
| The three level prices as a dedicated field | **G13**, kept here, and section 7.4 explains why it must not be folded into `vpBand` |
| The 274 against 379 assertion | **G1**, where it already was |
| The presence gate | GD2, revised, now reading `vpBand !== null` |

**The inline variant for the narrow arm is not orphaned by this.** VD6 in the VP/DP plan rules that the narrow form draws the same geometry in the last 105 px of the plot at reduced alpha, and VD7 makes the band rect a parameter of the layout function from its first commit. Both arms are that sprint's, and this plan supplies `profileInline` and the rect through `bands()`.

---

### G13. Dash VAH, POC and VAL, and give them a dedicated field

**Changes.** Two, and the field comes first because the dash depends on it.

1. Give POC, VAH and VAL a dedicated field on the levels payload per section 7.4, following the `heat` post-assignment pattern at `overlays/keyLevels.ts:165`. **Inherited from the deleted G12**, and read 7.4's warning before touching it: this field is deliberately separate from `vpBand`'s copy of the same three prices, because the dash is unconditional and `vpBand` is not.

   **BUILT 2026-08-17 as a PER-LINE marker, `LevelLine.va?: 'poc' | 'vah' | 'val'`, and not as a triple of prices.** Both readings of "a dedicated field on the levels payload" were open, and the two do not behave the same. A triple would have the renderer compare `l.px` against three numbers, which is float equality standing in for identity: the prior-day trio is pushed from the same `vp` source, so a session whose POC equals its prior-day POC would dash a level section 7.3 does not cover. The per-line marker is also the pattern the item's own sentence names, since `heat` is a per-draft post-assignment. It is guarded on the push having happened, because `pushValid` drops a non-finite price and an unguarded assignment would mark the line before it.
2. In `levelsOverlay.ts`, pass `[4, 4]` rather than `[]` for those three, off the new field rather than by matching on the label string. `levelsOverlay.ts:105` keeps `[]` for every other level.

**Red before green: MIXED, which is a change from this item's original reading.** A dash array is appearance and `AGENTS.md` exempts it. The dedicated field is not appearance: it is a payload change with a wrong answer available, namely attaching the wrong price or attaching nothing and falling back to string matching. Write that half red first.

**Test that pins it.** The three prices arrive on the field and match what `keyLevels.ts:90-94` pushed; a level that is not one of the three leaves the field alone; and the dashed lines draw at `[4, 4]` **with the profile band absent**, which is the assertion that pins 7.3 and is the one a later deduplication into `vpBand` would break.

**Mutation.** Source the three prices from `vpBand` instead of the dedicated field, then run with the gear off. The unconditional-dash test must fail. Revert, re-run the file.

**Unverified:** whether `overlays/draw.test.ts` already asserts on `setLineDash` calls was not checked; if it does, that assertion changes and the change is mechanical.

**Verify.** `npm run test -- --run src/features/chart/overlays/draw.test.ts` and a browser check that the three dashed lines are tellable apart from GEX at `[6, 4]`.

**Ordering against the VP/DP sprint.** V8 (Phase B) changes the `x1` argument on these same three `hline` calls. Different argument, same call sites, and the ruled order puts G13 before V8, so they are sequential and do not collide.

---

### G14. Full-gate close

**Changes.** None.

**Verify, all of them, and paste the output:**

```
cd frontend && npm run typecheck
cd frontend && npm run test -- --run
cd frontend && npm run lint
cd frontend && npm run build
cd frontend && npm run knip
cd frontend && npm run headless:golden
cd frontend && npm run check:no-legacy-client
python -m pytest tests -q
python -m ruff check src scripts tests
```

`AGENTS.md` records 16 pre-existing eslint errors, so judge `lint` against that baseline rather than against zero. A Python failure you did not cause is a STOP condition; surface it, do not fix it.

Then run the `trace-to-request` skill separately from the defect review, against section 1 of this document as the request.

---

## 9. Hand-off to the heatmap renderer

✅ **APPLIED 2026-08-14.** This now lives in `docs/heatmap-poc-plan.md` §3.3, reproduced verbatim except
that its two citations into that document were repointed from line numbers to decision numbers (D3 and D4),
because they had drifted about 140 lines while rev 3 was written. Do not paste it again. This copy stays as
the gutter plan's own record of the constraint; the heatmap plan's copy is the one the renderer answers to.
One thing the paste established that this section could not know: **no step in the POC plan draws a time
axis at all**, so the constraint binds F12's eventual mount rather than any POC step.

**This section is written to be pasted into `docs/heatmap-poc-plan.md` as it stands.** It exists because the ruling left one item open that this design cannot close on its own, and the measurement showed that `docs/heatmap-poc-plan.md` scores zero occurrences of `time axis`, `time-axis`, `column bucket`, `whole multiple` and `axis step`, and also zero on `gutter`, `volume profile`, `delta profile`, `VP` and `DP`. So the constraint has no home in the heatmap plan today and will be lost unless it is carried over deliberately.

---

> ### Hand-off from the chart gutter redesign: the time-axis step must be a whole number of columns
>
> **The constraint, as ruled.** `gutter-contention.html:644-648`: "The real step is not a free choice: it has to be a whole multiple of the heatmap's column bucket, or labels land between columns. That number is fixed by the renderer, so this ruling sets the intent and the renderer sets the value."
>
> **The bucket, measured.** `docs/heatmap-poc-plan.md:237-242` (D3) fixes the sampler cadence at **50 ms, 20 Hz**. `docs/heatmap-poc-plan.md:244-267` (D4) fixes the addressing:
>
> ```
> day_start_ms = now_ms - (now_ms % 86_400_000)
> column_idx   = (now_ms - day_start_ms) // 50
> ring slot    = column_idx % 2400
> client       = absIdx = Math.floor(epoch_ms / 50)
> ```
>
> 1,728,000 columns per day.
>
> **What the renderer must do.** A time-axis label step must satisfy `step_ms % 50 === 0`. Because the heatmap's x unit is the 50 ms column, that is the same as saying the step must be a whole number of columns. Every natural step passes: 1 s is 20 columns, 5 s is 100, 15 s is 300, 30 s is 600, 1 min is 1,200, 5 min is 6,000.
>
> **The one construction that fails it**, and it is the obvious one to reach for: deriving the step by dividing the visible span by a target label count. `span / 8` produces an arbitrary millisecond value, which lands a label inside a column rather than on its boundary and puts the label out of register with the pixels beneath it. So: **choose the step from a ladder of whole-column values; never compute it as a division of the span.**
>
> **Two facts that follow from `absIdx = Math.floor(epoch_ms / 50)` and are easy to get wrong.**
>
> 1. Column boundaries are anchored to the **epoch**, not to the session open. A label at a wall-clock time whose epoch milliseconds are not a multiple of 50 lands inside a column. Every whole second is a multiple of 50 ms, so second-aligned labels are safe and sub-second ones need checking.
> 2. `day_start_ms` uses `now_ms % 86_400_000`, which is a **UTC** day boundary. The chart's own axis renders in `Africa/Harare` (`frontend/src/features/chart/engine/axes.ts:94`, `AXIS_TZ`). If the heatmap draws its own time axis it must use that same constant, or the two axes will disagree by the UTC offset while looking equally plausible.
>
> **What is already satisfied and needs no work.** The candle chart's existing time axis steps in whole bars (`frontend/src/features/chart/engine/ChartEngine.ts:886-915`), and a bar duration in this product is a whole number of seconds, so it is already a whole number of 50 ms columns. The constraint bites only where a new axis is written for the heatmap, or where the heatmap borrows a step computed from a pixel budget rather than from a time ladder.
>
> **What this hand-off does not decide.** The actual ladder of steps and which one is chosen at a given zoom. That is the renderer's call, exactly as the ruling says. This hand-off fixes only the legality rule the choice has to satisfy.

---

## 10. Open items

**Carried as open, not decided.**

- **F12b's two alternative resting-bar placements.** `docs/heatmap-architecture-decisions.md:706-718` is **RECORDED, not RULED**, and offers two placements for the resting-size bars that consume no chart width at all. The 90 px band in section 3 comes from the F ruling and is what to build. F12b is not superseded by it and stays open for the operator. Do not resolve it during implementation; if the 90 px band reads badly on screen, that is the trigger to reopen F12b, not a licence to redesign in place.
- **GD10, POC's filled chip.** Section 5.6 resolves a genuine contradiction between `docs/heatmap-architecture-decisions.md:1715` and `:1729` by an interpretation. If the operator meant the gutter chip, the change is one CSS rule.
- **GD8, keeping the price on the label chip.** A deliberate departure from the drawing, argued in section 5.3. One span to remove if overruled.
- **GC's 5x ladder jump.** Section 6.2. The tick filter drops 0.25 on GC, so the step goes 0.10, 0.5 with nothing between. Nothing in the ruling covers an intermediate value and none was invented.
- **GD6, no hysteresis at 1100 px.** Section 4.2.
- **Widths below about 500 px.** Section 4.4. No ruling, no third arm, and the engine simply bails.

**Not specified in the design, and it matters.**

- Band dividers (GD3 chose none).
- The profile band's own background treatment. GD4 leaves it as the chart background, which may leave the bars floating.
- The inline profile overlay's alpha on the narrow arm (section 4.3).
- The grid-line rule once labels go per row (GD14 chose majors only).
- The exact colour tokens for the major and minor axis text, the profile bars and the three name tags. Take them from `frontend/src/features/chart/engine/tokens.ts` and check on screen; the ten tokens exist, but which one each band should use is a look, not a transcription.

**Unverified claims in this document, listed so they are not read as measured.**

- That the canvas background fill spans the full width past the old gutter edge (section 3.6).
- That the chip width arithmetic in section 5.3 and the last-price width arithmetic in section 6.9 hold in a real browser. Both are calculations from the stylesheet and `FS_MAP`, not measurements.
- ~~Whether `overlays/draw.test.ts` already asserts on `setLineDash` (G13).~~ **MEASURED 2026-08-17: it does not.** All four of its occurrences are `setLineDash() {}` stubs on the context spies, so no existing assertion changed and G13 added its own recording spy. Two recorders do exist elsewhere, `ChartEngine.test.ts:1254` and `:1566`, and neither draws a level carrying `va`, so both stayed green.
- Option B's own profile width in the artifact (section 4.3); 105 is a reuse.
- ~~That `yLabels` and `GRID_STEPS` have no callers beyond `ChartEngine.ts:399` and `:871`.~~ **MEASURED 2026-08-17 and FALSE.** Five more consumers, including a second hand-written copy of the label formula in `scripts/gen-golden-fixture.mjs:152-153` that G10 must be made to update. Full list in G2.

**The G14 trace pass raised two operator items; both are ruled, 2026-08-17.**

- **The descriptor truncation in 5.3.** Ruled TWICE, because the first remedy was measured and did not reach far enough. Ruling one: shorten at the source, the first of the three ways out, which is `de3488b`. Measuring that result found `WEEKLY HIGH · NAKED` overflowing on a single annotation, so ruling two shortens the structural names themselves: `HOD`, `LOD`, `WKH`, `WKL`, keeping ` · NAKED` whole and leaving GD1 at 110 px. Both resolutions and every measurement sit in the 5.3 measured block. The second change ships with this edit and carries its sha in `tasks/chart-gutter-redesign.md`; after it the whole name-plus-one-annotation class is asserted to fit at both text steps.
- **The profile band's wide arm before VP/DP V7.** The question was whether the plan intended the profile to keep its in-plot placement until the VP/DP sprint moves it, in which case G1's breakpoint should have been inert until Phase B. Ruled: the arm is live on purpose. Opening it is G1's whole point, section 3.1 rules the wide-arm layout, and the F1 fix made `drawProfileBand` correct wherever it is reached, with the tests pinning that it draws into the reserved column rather than over the candles. What the trader sees there until Phase B is the Phase A form dimmed by its own `INLINE_ALPHA = 0.6`, whose comment already says the reserved-column form wants full alpha; parameterising that is V7's first bite and is recorded in `docs/vp-dp-sprint-plan.md`'s Phase B inbound-debt note.

---

## 11. Deliberately not in scope

- **Everything drawn inside the profile band, and the delta profile entirely.** **REVISED 2026-08-13.** This plan builds the 105 px **slot**, not the container. It owns where the slot sits, how wide it is, when it collapses to the inline arm, and the boolean that chooses between the 379 px and 274 px layouts. What is drawn inside the slot is all `docs/vp-dp-sprint-plan.md`'s: the bars, the value-area opacity, the taller POC bar and the three name tags. The seam is `LevelsData.vpBand`, which that plan's V6 resolves in `compose.ts` and this plan's GD2 reads as a single boolean. The original wording claimed the container, the value area and the tags for this plan, and that was the collision the reconciliation removed.

  ~~For the VP/DP plan's benefit: `frontend/src/features/chart/overlays/vpProfile.ts:100` already builds the per-price `bins` Map and `:129-137` discards it, so exporting the series is a return-shape change rather than a new computation.~~ ⚠️ **DONE, struck 2026-08-21 by D338.** The VP/DP plan took the change. `vpProfile.ts` is 244 lines now and `computeClientVp` returns `bins: ordered` at `:186`, one of seven fields in the return at `:178-187`; the file also gained `deriveBinWidth` (`:85`) and `parseVpBins` (`:120`). Nothing here is left for anyone to do. ~~`docs/heatmap-architecture-decisions.md:1732-1757`~~ **`:1756-1758`** (F12c) rules the volume profile is one unsigned total per bin with no buy/sell split in any form. That ruling stands; only the anchor moved.

- **Profile settings.** Bin width, lookback window, session boundaries, and the gear-panel shapes in `frontend/src/store/overlaySettings.ts`. All `docs/vp-dp-sprint-plan.md`'s.

- **The heatmap itself.** Section 9 hands one constraint across and stops there. ~~`docs/heatmap-poc-plan.md:891`~~ **`docs/heatmap-poc-plan.md:2737`, repointed 2026-08-21 by D338 after a drift of 1,846 lines** records that the heatmap's own implementation must run at `xhigh` because it touches the live emission path and concurrency; that ruling belongs to that plan and is not inherited by this one. That document is under active edit by the concurrent session and grew from 1,018 lines at `1bbd788` to 2,982 today, so **cite it by its heading and not by a number**: the ruling reads "**Implementation must run at `xhigh`.**" Do not sweep it from here.

- **The label overlay's content.** Which levels get pushed to the gutter at all. This plan removes exactly two categories, RESTING permanently and the three profile levels conditionally (section 5.4), and changes nothing else about what the overlay emits.

- **Anything on the left edge of the chart.** The ruled design puts all four bands on the right and adds nothing on the left.

- **The `HedgingPressureModel` symbol-versus-instrument issue, the `#chartctl` button sizing from U1, and the 16 pre-existing eslint errors.** All pre-existing, none touched.

- **The `client/` legacy tree.** Gone, gated by `npm run check:no-legacy-client`, and not reintroduced.

---

## Risks and escalation

**Implementation effort: `high` is sufficient. This plan does not touch any `xhigh` surface.** It is frontend rendering only. No live trading or emission path, no schema migration, no concurrency, and no irreversible data operation. The one file it regenerates, `frontend/src/test/fixtures/mockup-golden.json`, is a checked-in test fixture reproducible with one command.

Four things could force a hard stop:

1. **A red test that predates the work.** `AGENTS.md` makes this a STOP condition. Capture a baseline with `npm run test -- --run` before item G1 and compare against it, not against zero. The recorded green baseline is 5,185 passing and 27 skipped at `351aa4d`.
2. **The concurrent session.** Two sessions share this working tree with no branches. `frontend/src/features/chart/` is a large surface and a torn read here looks exactly like a flake. Commit path-scoped after each work item rather than at the end.
3. **The golden gate going red for the wrong reason.** G4 through G9 will each leave it red; that is expected and G10 closes it. What is not acceptable is reaching G10 and finding the headless probe disagrees with the unit test, which would mean the engine and the browser have diverged. If that happens, stop and diagnose rather than regenerating the fixture again, because regenerating makes the two agree on the wrong answer.
4. **The design record contradicting itself again.** Three contradictions are already documented here: the D/E/F ruling block, the two-tone profile bar against F12c, and POC's filled chip. If a fourth appears, surface it and let the operator rule; `AGENTS.md` forbids resolving it silently.

---

## Reconciliation with the VP/DP sprint, ruled 2026-08-13

The two plans were written in parallel by planners blind to each other's output, and they collided on eight files. The operator ruled the resolution on 2026-08-13. **This section is the ruling; where it and a work item above disagree, this section wins**, and the items it touches have been edited in place to match.

### What was measured

Intersecting the two plans' work-item sections gave **8 shared files**. Four were hard collisions: `profileBand.ts` and its test, `engine/types.ts`, `ChartEngine.ts`, and `levelsOverlay.ts`. A fifth turned up while writing this section, the `pushGutter` exclusion for the three profile levels, which both plans specified.

### The ruling: no merge, two deletions, one order

**Merging the two plans into one was considered and rejected.** Three reasons. The VP/DP sprint's V1 is Python on the live emission path (`serialize_volume_profile_state` feeding `volume_profile_ws_loop`, ~~`main.py:5184-5198`~~ **`main.py:5718-5732`, repointed 2026-08-21 by D338 after a drift of 534 lines; the range is the same 15 lines, so this is drift and not a wrong anchor. Grep `async def volume_profile_ws_loop` rather than the number**, broadcast to every client every 30 s on all three products, which `:5732` still says), routed to `xhigh` while everything else in both plans is `high`; a merge puts a live WebSocket frame change inside a sprint whose close is a golden-fixture regeneration and browser checks. This plan's section 10 carries six items explicitly undecided, so it is not ready to be anyone's blocker. And the VP/DP sprint's Phase A is the ruled narrow-viewport form, which ships standalone and is permanently needed, so it is not a stopgap.

**The collision existed because G12 was a stub reaching into the other sprint.** It said so itself: it shipped "drawing nothing until the parallel plan supplies it". This plan needed a way to prove the 105 px slot is real, and reached for a module when what it needed was a boolean.

| | Ruling |
|---|---|
| **G12** | **Deleted.** `profileBand.ts` is created once, by V5 and V6. The number is left standing as a tombstone. |
| **G13** | **Kept here**, and it inherits G12's dedicated three-level field, which is the half of G12 that is genuinely this plan's. |
| **GD2** | **Revised** to `levels.vpBand !== null && W >= PROFILE_MIN_W`. The `profileSeries` payload field is deleted; `compose.ts` owns the gear resolution, as it does for every other gear. |
| **`pushGutter` exclusion** | **VP/DP V9's**, removed from section 7.4 here. It is the same edit as moving the names into the band and cannot be verified without them. |
| **Order** | VP/DP Phase A, then this whole plan, then VP/DP Phase B. Already ruled by that plan's §7.4 and unchanged by this. **Executed in that order and closed, recorded 2026-08-21 by D338**: this plan ran `b63ec5c` to `71f2c9d` on 2026-08-17, and Phase B followed on 2026-08-18, its band redraw at `6e0f4be` and its log closed at `cfc77e4`. `tasks/vp-dp-phase-b.md` reads "V7, V8 and V9 all DONE and REVIEWED" and `tasks/vp-band-redraw.md` reads "COMPLETE AND GATED". The order is history now, not a constraint anyone still has to honour. |

**The order gets strictly better under the ruling**, because this plan is then verified against a profile that actually draws rather than against G12's stub, which is what the VP/DP plan's §7.4 point 2 already anticipated.

**What remains shared, re-measured after the edits rather than asserted.** The text scan drops from 8 files to 5, and one of those 5 is `profileBand.ts` appearing only in G12's tombstone above, so **four are real**. None is a conflict, because the ruled order makes every one of them sequential:

| File | This plan | VP/DP | Why it is safe |
|---|---|---|---|
| `engine/ChartEngine.ts` | G4, G5 and the band wiring | V6, one call at `:943` | V6's call lands first, then G4 rewrites the layout around it |
| `engine/types.ts` | G4 puts band x-ranges on `DrawContext` | V6 adds `vpBand` to `LevelsData` | Different interfaces in one file, in order |
| `chartLayout.contract.test.ts` | G11 rewrites the `offset * 2 === gut` assertion | V7 adds one, in Phase B | G11 is finished before Phase B opens |
| `overlays/draw.test.ts` | G3, G6 and G13 | V6 cites it as the canvas-mock precedent, and may add to it | In order, and V6's use may be a read only |

The point is not that the count fell. It is that **no two items on the same file can now be in flight at once**, which is what the two-sessions-one-tree hazard in "Risks and escalation" is actually about. Before the ruling the two plans could have run in parallel and `profileBand.ts` would have been created twice.

**What this costs:** this plan can no longer start first or run in parallel with the VP/DP sprint. Given section 10's six open items, that was not available anyway.

### The correction inside the reconciliation

The transcription note this section replaces listed the two plans' handling of the three profile levels as "consistent and needing no action", on the grounds that both put them on the levels payload as a dedicated field. **That was wrong, and it is the subtlest item here.** V6 carries them inside `VpBandSpec`, which is null whenever the gear is off or the band is collapsed, while section 7.3 rules the dashing applies whether or not the band is present. They are two fields with two lifetimes, not one field stated twice. Section 7.4 now carries the warning, and G13's mutation test exists specifically to catch a later deduplication of them.

### One path correction, unchanged from the transcription note

The settings module is `frontend/src/store/overlaySettings.ts`, not `frontend/src/features/chart/store/overlaySettings.ts`. The VP/DP plan read that file directly and cites line numbers from it.

### Consistent, no action

~~This plan's §2.8 and the VP/DP plan's §2.1 independently measured that `vpProfile.ts` computes per-price bins and discards them.~~ ⚠️ **True on 2026-08-13, false since. Struck 2026-08-21 by D338.** The discard is what the VP/DP sprint removed: `computeClientVp` returns `bins` at `vpProfile.ts:186`. The heading still holds, because the two plans agreeing is what made the change safe to take; it is the tense that expired. Both sections are historical measurements and neither is a work item.
