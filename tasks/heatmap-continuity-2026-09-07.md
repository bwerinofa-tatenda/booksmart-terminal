STATUS: PROPOSED IMPLEMENTATION PLAN, GATED 2026-09-07. HC2 accepted. HC1 held on O6. No implementation or deployment has been performed. The measurements in OPEN are blocking gates, not assumed results. The gate report is `tasks/heatmap-continuity-gate-2026-09-07.md`.
LAST UPDATED: 2026-09-07, after source inspection, screenshot pixel counts, and in-memory sampling probes.
DONE:
- No task commits were created by this planning run.
- The implementation baseline was checked against `32a6b839`. HEAD was `04ff8c89`, whose intervening commit records the planning dispatch. The inspected implementation paths had no diff against `32a6b839`.
NEXT:
- RETURNED AND ADJUDICATED 2026-09-07. The blind second plan-review leg is at `docs/heatmap-continuity-plan-fable.md`; the adjudication is a section of `tasks/heatmap-continuity-gate-2026-09-07.md`. Verdict ACCEPT WITH FIXES for HC2, HC1 stays held. Its B1 supersedes the gate's G1 and closes the band attribution at BRANCH level, measured: the bands are the `unconfirmed` dim at `HeatmapEngine.ts:158-160`. Its M1 corrects both the gate's and D529's evidence. All 12 findings accepted. The next edit to this plan is the fold: B1's three extra hypothesis rows with blocking outcomes plus an outcome for hypothesis 3 into C1, M4's split of C2, then M2, M3, M5 and m1 to m6 into the steps they name.
- Superseded dispatch record, kept because a resume may still need it: a blind second plan-review leg on `fable-plan-reviewer`. Report path `docs/heatmap-continuity-plan-fable.md`. It reads this plan at commit `3df755fc`, so its line citations resolve with `git show 3df755fc:tasks/heatmap-continuity-2026-09-07.md` rather than against the working copy. Scope: the Premises table for one-row-one-claim-one-label violations and unrowed load-bearing claims; whether C1's hypothesis table is collectively exhaustive over every renderer path that can paint a full-height vertical region; commit sequencing and the mutation matrix for change-detector shapes; blast radius for a missed `MIN_ROW_PX` consumer; implementer-facing ambiguity. It was told NOT to read `tasks/heatmap-continuity-gate-2026-09-07.md`, so the leg is genuinely blind and the two gates can be adjudicated against each other. Existence check: `ls docs/heatmap-continuity-plan-fable.md`.
- Then adjudicate that leg against the gate report, and fold both into C1 before any measurement runs.
- Then begin C1 in an environment that permits the browser measurement: from `frontend/`, run `node scripts/headless-heatmap.mjs` to establish the existing GPU baseline, then capture the actual chart state specified in C1.
DECIDED:
- HC1: Paint confirmed unavailable-time regions as ground. Preserve their flags and the absence of a liquidity readout. Do not carry an observed column into an unobserved interval.
- HC2: Replace the heatmap’s fixed price bins with MAX over the tick cells intersecting each device pixel’s price interval.
- Preserve the volume profile’s four-CSS-pixel floor and the resting band’s ten-CSS-pixel floor.
- Replace the heatmap’s bin-phase mechanism and its 64-tick reduction cap as part of HC2. Preserve the shared constants for their other consumers.
OPEN:
- O1: Attribute the operator’s reported bands to the actual rendering branch and captured columns. The screenshot does not establish the brief’s proposed `meta.g == empty` diagnosis.
- O2: Measure unavailable-time coverage, flags, and tier over a normal session, with a scheduled-session denominator and a healthy control.
- O3: Measure the actual chart canvas, drawing buffer, DPR, price window, and draw regions. No real chart geometry was available in this run.
- O4: Measure completed-frame cost for the proposed pixel reduction on the target browser/GPU. Arithmetic counts below are not GPU timings.
- O5: PARTLY CLOSED 2026-09-07, D529, and it splits. **(a) The partial supersession of D500 is ACCEPTED.** HC2 supersedes the mechanism (`binTicks`, `binPhase`, `MAX_BIN_TICKS`, the heatmap's own 4 px floor) and not D500's finding, which was that a wall between two sampled ticks is absent rather than thin; the profile's `MIN_ROW_PX` and the resting band's `REST_MIN_ROW_PX` survive. The trader's cost is that a lone tick with size renders 1 px tall instead of 4. **(b) HC1's information-loss tradeoff stays OPEN and blocking.** Its price is set by how much of a normal session is unseeded or no-mid, which is O2, and O2 needs a normal session. Per D298 the recommendation behind this split is the gating session's own and stays so if it proves wrong.
- O6: ACCEPTED BY THE OPERATOR 2026-09-07, D529, verbatim *"yes to G1"*. What that buys is a row in C1's ranked table, ranked first, with its discriminator and a blocking outcome; it does NOT authorise a `sampler.py` edit, because if the cause is rollup amplification the fix is server-side and belongs to a different package. HC1 is held. The gate at `tasks/heatmap-continuity-gate-2026-09-07.md` finds a fifth hypothesis that outranks all four in C1 and that neither HC1 branch touches: the `unconfirmed` dim at `HeatmapEngine.ts:158-160`, reached by `FLAG_DIVERGED` through the monotone rollup at `sampler.py:48`, which a prior session measured at 1.8% of columns at tier 0 against 38.1% at tier 4. The bands in the screenshot retain internal structure, so they are not any flat fill. C1's ranked table needs that row, and it needs a blocking outcome for its own hypothesis 3, before the measurement runs. HC2 is unaffected.

# Heatmap continuity and price compression

This plan answers two requests recorded verbatim in the brief:

> those vertical grey areas are making the heatmap hideous, I want it to be continuous.

> it looks like zooming out doesnt combine levels that are close to each other, levels just look closer together cause the price scale is changing, this makes it look smooth when its zoomed out and in. I want us to implement this in our own project.

The recommended result is a common background through unavailable time and price levels that compress to display resolution without a four-pixel minimum thickness. Missing observations remain missing. The renderer must never extend a resting wall through an interval merely because that wall existed before it.

The second change goes beyond changing a floor constant. This run found counterexamples to the brief’s candidate one-device-pixel floor: fixed bins can omit a clipped edge tick and paint a wall in a neighbouring pixel whose price interval does not contain that wall. The chosen reduction therefore follows the actual pixel interval.

The first recommendation is gated on attribution. It is a specified treatment for confirmed unavailable-time regions; it is not a verified diagnosis of the interior stripes in the supplied screenshot. If C1 identifies valid-book intensity variation as the complaint, HC1 must be replanned at that boundary. Changing the colour ramp or normalisation is not an authorised substitute.

## Completion criteria

The implementation is complete only when all of these are demonstrated:

1. Every reported grey interval used for acceptance has a captured timestamp range, draw-region mapping, branch classification, and column evidence.
2. Confirmed unavailable-time regions use ground and produce no invented liquidity or liquidity readout.
3. Missing ring slots retain their scar treatment. Price regions outside the texture retain their existing unavailable-price treatment.
4. Price reduction includes every tick cell intersecting the displayed pixel, including clipped first and last cells.
5. A wall outside a pixel’s price interval cannot determine that pixel’s colour.
6. Hover names the largest observed level contributing to that pixel and reports the contributing tick range.
7. Changing DPR, resizing, panning, and re-deriving the texture preserve the pixel/hover contract.
8. Volume-profile and resting-band behaviour remains unchanged.
9. The baseline, red states, green states, mutations, performance measurements, and both review axes are recorded against explicit commits.
10. All verification gates pass, and any production acceptance is performed through the repository’s deployment procedure.

A background change alone cannot establish that historical book coverage has improved.

## Premises

All entries below were checked during this run. Source citations refer to the implementation at `32a6b839`; the relevant implementation paths were unchanged at the measured HEAD.

M1–M4 are the reproducible commands and outputs included later in this document. They are evidence from this run, not citations to earlier diagnoses. Synthetic dimensions in those probes are explicitly fixtures.

| ID | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| P01 | HEAD had advanced to `04ff8c89` during the planning dispatch. | measured | `git rev-parse HEAD` returned `04ff8c89b085a4c6f199791d8855545d2fd66d5f`; `git log --oneline 32a6b839..HEAD` returned the dispatch-record commit. | 2026-09-07 |
| P02 | The inspected implementation paths were unchanged from `32a6b839`. | measured | `git diff --name-only 32a6b839 -- frontend src scripts services AGENTS.md` returned no paths. | 2026-09-07 |
| P03 | The supplied terminal screenshot is 1726 × 947 pixels. | measured | M1: `image (1726, 947)`. | 2026-09-07 |
| P04 | The terminal screenshot’s displayed time axis identifies 4 September. | observed | Visual inspection of `docs/Screenshots/Screenshot 2026-09-07 154752.png`, bottom axis. | 2026-09-07 |
| P05 | The inspected interior screenshot crop contains zero pixels equal to RGB(33,33,41). | measured | M1: crop `(53,106,1561,920)`, 1,227,512 pixels, `unseeded 0`. | 2026-09-07 |
| P06 | The same interior crop contains zero pixels equal to the dominant right-edge grey, RGB(39,38,46). | measured | M1: that crop returned `right_grey 0`. | 2026-09-07 |
| P07 | The right-edge control crop contains 58,887 pixels equal to RGB(39,38,46). | measured | M1: crop `(1562,110,1640,910)`, 62,400 pixels, `right_grey 58887`. | 2026-09-07 |
| P08 | A time-window column outside the ring intersection paints `uUnseeded`. | mechanism | `frontend/src/features/heatmap/engine/HeatmapEngine.ts:98-102`. | 2026-09-07 |
| P09 | A sampled price row outside the texture paints `uUnseeded`. | mechanism | `frontend/src/features/heatmap/engine/HeatmapEngine.ts:112-115`. | 2026-09-07 |
| P10 | A missing ring slot receives the scar treatment. | mechanism | `frontend/src/features/heatmap/engine/renderState.ts:62-70`; shader treatment at `HeatmapEngine.ts:119-121`. | 2026-09-07 |
| P11 | Either `FLAG_UNSEEDED` or `FLAG_NO_MID` produces the empty treatment. | measured | M2 invokes the actual `columnTreatment`: flags `2` and `128` each returned `empty`. | 2026-09-07 |
| P12 | The empty-treatment branch returns before the shader reads book levels. | mechanism | `frontend/src/features/heatmap/engine/HeatmapEngine.ts:123-125`, before the book fetch at `:142`. | 2026-09-07 |
| P13 | Areas between draw regions are cleared transparently. | mechanism | `frontend/src/features/heatmap/engine/HeatmapEngine.ts:749-753`, `:789-803`. | 2026-09-07 |
| P14 | Dark-mode unseeded colour is `[0.13,0.13,0.16]`. | mechanism | `frontend/src/features/heatmap/engine/palettes.ts:65-70`. | 2026-09-07 |
| P15 | Coarse UNSEEDED is computed from the contributing seed states rather than inherited by blanket OR. | mechanism | `src/booksmart/heatmap/sampler.py:48`, `:420-421`, `:459-466`. | 2026-09-07 |
| P16 | A coarse bucket can be marked partial when fewer samples contributed than expected. | mechanism | `src/booksmart/heatmap/sampler.py:452-457`. | 2026-09-07 |
| P17 | A missing mid produces a header-only `FLAG_NO_MID` frame. | mechanism | `src/booksmart/heatmap/column.py:118-122`. | 2026-09-07 |
| P18 | The ring indexes received timestamps as bucket closes. | mechanism | `frontend/src/features/heatmap/engine/ring.ts:37-47`; `HeatmapEngine.ts:384`. | 2026-09-07 |
| P19 | History selection uses server tiers of 1, 4, 16, 64, and 256 seconds. | mechanism | `src/booksmart/heatmap/sampler.py:43`; `repository.py:64-74`. | 2026-09-07 |
| P20 | The client installs the returned history period in the engine. | mechanism | `frontend/src/features/heatmap/chart/useChartHeatmap.ts:216`. | 2026-09-07 |
| P21 | Price-window scaling maps price directly to tick rows. | mechanism | `frontend/src/features/heatmap/engine/priceWindow.ts:53-60`. | 2026-09-07 |
| P22 | The current heatmap bin derives from CSS height and the four-pixel floor. | mechanism | `frontend/src/features/heatmap/engine/HeatmapEngine.ts:577-580`. | 2026-09-07 |
| P23 | The drawing buffer height is rounded from CSS height multiplied by DPR. | mechanism | `frontend/src/features/heatmap/engine/HeatmapEngine.ts:741-747`. | 2026-09-07 |
| P24 | The volume profile independently consumes the shared four-pixel floor. | mechanism | `frontend/src/features/chart/engine/profileBand.ts:80`, `:374`; `priceBins.ts:9`. | 2026-09-07 |
| P25 | The resting band has its own ten-pixel floor. | mechanism | `frontend/src/features/chart/engine/priceBins.ts:12`; `restingBand.ts` consumes `REST_MIN_ROW_PX`. | 2026-09-07 |
| P26 | Fixed heatmap bins use an absolute-tick phase. | mechanism | `frontend/src/features/heatmap/engine/HeatmapEngine.ts:135`, `:585-588`. | 2026-09-07 |
| P27 | The existing heatmap reduction takes MAX of bid-plus-ask size within a bin. | mechanism | `frontend/src/features/heatmap/engine/HeatmapEngine.ts:135-144`. | 2026-09-07 |
| P28 | The current shader reduction is capped indirectly by `MAX_BIN_TICKS = 64`. | mechanism | `frontend/src/features/chart/engine/priceBins.ts:15-21`; `HeatmapEngine.ts:137`, `:770`. | 2026-09-07 |
| P29 | `sampleAt` returns the winning level and the current fixed bin’s endpoints. | mechanism | `frontend/src/features/heatmap/engine/HeatmapEngine.ts:618-638`, `:655-660`. | 2026-09-07 |
| P30 | The chart’s hover string consumes `binLo` and `binHi`. | mechanism | `frontend/src/features/heatmap/chart/useChartHeatmap.ts:74-80`, `:392-400`. | 2026-09-07 |
| P31 | The texture has 4096 rows and the client’s column stride has 2048 rows. | measured | M4 prints actual imported values: `TEX_ROWS:4096`, `BAND_ROWS:2048`. | 2026-09-07 |
| P32 | Point sampling visits 1362 of 4096 rows in the 1362-device-pixel fixture. | measured | M3: `pointSampledRows 1362`, `pointMissedRows 2734`. | 2026-09-07 |
| P33 | A fixed one-device-pixel-floor bin omits one row in the 1703-pixel, 4096-row fixture. | measured | M3: `fixedBin 3`, `fixedCovered 4095`. | 2026-09-07 |
| P34 | The fixed-bin candidate paints the third pixel with a wall outside that pixel’s interval in the six-tick fixture. | measured | M3: pixel `y=2`, `fixedMax 900`, intersecting ticks `[3,4]`, `footprintMax 0`. | 2026-09-07 |
| P35 | Pixel-interval reduction covers all 4096 rows in the 1703-pixel fixture. | measured | M3: `footprintCovered 4096`. | 2026-09-07 |
| P36 | A four-pixel-high view of 4096 rows needs 1024 intersecting rows per pixel. | measured | M3: `maxFetch 1024`; the 64-tick candidate covers only 256 rows overall. | 2026-09-07 |
| P37 | The actual current hover method returns the neighbouring wall in the six-tick fixture. | measured | M4: querying price `103.5` returns price `102`, bid `900`, range `102..107`. | 2026-09-07 |
| P38 | Changing texture filtering alone would not replace the explicit reduction. | mechanism | Integer texture allocation at `HeatmapEngine.ts:286-288`; explicit `texelFetch` at `:142`. | 2026-09-07 |
| P39 | Reseeding cycles a market-data subscription. | mechanism | `services/rithmic-bridge/src/Rithmic/SubscriptionManager.cs:248-275`. This method sends unsubscribe/subscribe requests; it does not reconstruct historical columns. | 2026-09-07 |
| P40 | Docker inspection was unavailable to this sandbox. | measured | `docker ps --format '{{.Names}}\|{{.Ports}}'` returned permission denied connecting to `npipe:////./pipe/docker_engine`. | 2026-09-07 |
| P41 | No browser surface was connected through the available browser tool. | measured | `await cua.getState()` returned `{"apps":[],"browsers":[]}`. | 2026-09-07 |
| P42 | The existing GPU gate starts Vite and writes screenshots. | mechanism | `frontend/scripts/headless-heatmap.mjs:111-114`, `:144-145`, `:183`. | 2026-09-07 |
| P43 | TypeScript build checking can write build metadata. | mechanism | `frontend/tsconfig.app.json:3` and `frontend/tsconfig.node.json:3` declare `tsBuildInfoFile`. | 2026-09-07 |
| P44 | The deployment configuration mounts `frontend/dist` into caddy. | mechanism | `deploy/docker-compose.caddy.yml:54`. The running mount was not independently inspected because of P40. | 2026-09-07 |

These premises do **not** establish which branch produced the operator’s reported interior bands, their duration, a normal-session gap percentage, actual chart DPR, or GPU performance. Those remain O1–O4.

## What this run changes about the brief

The source confirms three `uUnseeded` returns and one separate scar return in the four-site table. Their geometry is not sufficient to identify the screenshot’s cause. An out-of-ring edge can occur at the edge of any draw region, not just the whole canvas.

The screenshot is dated 7 September by filename, but its displayed chart time is 4 September. Its interior crop lacks both the shader’s nominal grey and the dominant grey found at the right edge. This is evidence against treating the interior as already identified empty columns. It is not proof that every interior column is healthy: the screenshot is composited output, and neither its columns nor its rendering state were captured with it.

The rollup claim also needs narrower wording. UNSEEDED means all **contributing** seed states were unseeded. A partial bucket can have missing expected samples. That flag alone cannot establish that every instant in the bucket was observed to be unseeded.

D500’s height remains an earlier measurement. This run used 1362 as a synthetic input and reproduced the current bin of 13; it did not remeasure a 1362-pixel chart canvas. Point sampling at 1362 pixels over 4096 rows omits 2734 rows, approximately two thirds. “Twelve of every thirteen rows” is not the point-sampling count for that geometry.

Finally, the four-CSS-pixel choice was deliberate. DPR 2 makes its physical pixel count larger, but that does not independently prove a perceptual defect twice as strong. The new request changes the desired display policy.

## Decisions and trader tradeoffs

### HC1: ground through unavailable time

Accept reading 1, **paint the gap as ground**, for confirmed unavailable-time branches. Keep the source classifications intact.

| Branch or region | Planned treatment | Consequence |
|---|---|---|
| `k < 0 || k >= uCount` | Change its return to `uGround`. | Unavailable history and an unobserved right edge no longer form grey columns. No book is stretched into them. |
| `meta.g == empty` | Change its return to `uGround`. | UNSEEDED and NO_MID columns remain unreadable as liquidity. |
| `meta.g == scar` | Preserve `uScar`. | Missing received columns retain their existing conspicuous loss cue. |
| Price interval wholly outside the texture | Preserve `uUnseeded`. | The unavailable-price boundary remains visible. This task does not widen the captured band. |
| Between draw regions | Preserve transparent clearing. | Closed-session geometry is not filled with invented time. |

The trader loses the at-a-glance distinction between an unseeded/no-mid interval and a valid interval containing no visible size. That is the material cost of HC1. Flags remain available to diagnostics, and hover must continue returning no liquidity for unavailable columns, but those facts do not replace the lost visual cue.

Do not introduce a new legend, status rail, setting, or tooltip vocabulary in this package. The proposed UI decision is the simple ground treatment and its stated loss of information. If that loss is unacceptable at O5, revise HC1 before implementation.

Reject reading 2, **carry the last column forward**. It represents persistence of orders through time the system did not observe. The previous wall may have been cancelled, moved, or traded. A distinct carried-data visual treatment would be a different product decision; this plan does not propose it.

Reject reading 3, **reseed as this rendering fix**. The existing lever changes a current subscription; it does not recover the historical observations missing from this screenshot. No current seeding fault was measured here. If C1 finds a server or feed cause, record the boundary evidence and stop that implementation branch. Do not add automatic reseeding, change its policy, or modify server tiering.

HC1 must not be reported as resolving the operator’s pictured complaint until O1 ties that complaint to the branches it changes.

### HC2: reduce over each device pixel’s price interval

Accept the operator’s outcome: changing the price scale should compress levels without imposing a minimum block height.

Keep MAX as the display reduction, but replace fixed price bins with the actual pixel footprint. This retains an observed wall when several tick cells share a pixel. It also avoids assigning that wall to a neighbouring pixel merely because both pixels sampled the same fixed bin.

| Option | Decision | What the trader loses |
|---|---|---|
| Keep D500’s four-CSS-pixel bins | Reject. The fixed bins impose the block thickness being removed, P22 and P27. | Nearby prices remain indistinguishable across those bins. |
| Force one tick per sample | Reject. P32 demonstrates omitted rows during minification. | Resting walls between samples disappear entirely. |
| Give the heatmap a one-device-pixel floor while retaining fixed bins | Reject. P33 and P34 are counterexamples to complete, correctly located pixel coverage. | A clipped edge level can disappear; a wall can colour an adjacent pixel outside its price interval. |
| Reduce by MAX over each pixel’s actual interval | Accept. P35 verifies coverage in the tested geometry; the interval definition is specified below. | Levels sharing a pixel cannot be distinguished. The strongest masks weaker levels within that pixel. |
| Sum levels within a pixel | Reject. It changes the quantity feeding the existing per-level colour normalisation, P27 and `HeatmapEngine.ts:150-157`. | A cluster’s combined size can appear as a stronger individual wall. |
| Change texture filtering | Reject as a standalone fix. The renderer explicitly fetches integer texels, P38. | It does not supply the required observed-level reduction or hover range. |
| Change shared `MIN_ROW_PX` | Reject. The volume profile consumes it independently, P24. | The profile would lose its current row granularity without a request to change that surface. |

MAX over a partially covered tick cell can light a whole output pixel. That is the unavoidable display-resolution tradeoff chosen here. It uses a level observed in that column; it does not invent an observation at another time.

### Explicit supersession of D500

Read and preserve `docs/work-inventory.md:531` and `tasks/heatmap-zoom-bins-2026-09-04.md` as the historical decision.

Before changing implementation, record that this recommendation supersedes D500’s heatmap-specific choices for:

- The four-CSS-pixel minimum row height.
- Fixed absolute-tick bin grouping through `binPhase`.
- The heatmap’s 64-tick reduction ceiling.

Retain D500’s MAX reduction, volume-profile policy, resting-band policy, and unrelated settings decisions.

Absolute **prices** remain anchored. Fixed **groups of prices** do not. As the pane moves, a pixel can cover a different combination of source cells; its readout must follow that combination. Do not claim the old invariant that a bin never changes under a pan.

The recommendation remains the planner’s if the operator accepts it.

## Rendering and hover contract

Let:

- `H` be the actual drawing-buffer height produced by the existing rounded CSS-height/DPR calculation.
- `y` be an integer framebuffer row counted from the bottom.
- `bottom` be `priceView.rowAtBottom`.
- `span` be `priceView.rowSpan`.

The pixel covers:

```text
a = bottom + y       * span / H
b = bottom + (y + 1) * span / H
```

Retain the existing tick-cell convention: texture row `r` represents `[r, r + 1)`.

The contributing rows are:

```text
first = max(0, floor(a))
end   = min(TEX_ROWS, ceil(b))     // exclusive
```

If `first >= end`, the pixel has no intersection with the texture and takes the existing unavailable-price treatment. Otherwise, take MAX of `bid + ask` over `[first, end)` in the selected time column.

Apply the existing reference, exposure, gamma, filter, palette, and unconfirmed dimming to that maximum. Their definitions do not change.

### Loop bound

Do not silently retain the 64-row ceiling. P36 demonstrates a reachable renderer input for which it omits most texture rows.

Clamp the interval **before** fetching and bound the loop by the clamped interval, whose maximum length is `TEX_ROWS`, currently 4096. This changes the heatmap’s worst-case per-fragment bound from 64 to 4096. It changes neither texture dimensions nor transport width.

The common tested geometries require three to five fetches per fragment, but that is not a GPU speed claim. The four-pixel stress fixture requires 1024. O4 gates this decision on measured frame cost. A failed performance gate triggers replanning; it does not authorise truncating the interval, imposing a new zoom limit, or widening the texture.

### Hover

Keep the `HeatSample` fields, including `binLo` and `binHi`, to avoid an unrelated readout-format migration. Their range becomes the inclusive tick-price range contributing to the displayed pixel.

`sampleAt(tMs, price)` must:

1. Resolve the same time column as today.
2. Reject columns without drawable book data.
3. Locate the device pixel containing the pane-derived pointer price.
4. Resolve that pixel’s interval using the same drawing-buffer height and price view as rendering.
5. Intersect the interval with both the texture and the selected column’s band.
6. Return the largest contributing level, preserving the current lowest-tick tie behaviour.
7. Apply the existing hover/filter eligibility rule.

Pointer bounds follow the canvas convention: top-inclusive and bottom-exclusive. A pointer outside the rendered pane produces no readout.

Use one shared drawing-buffer-height calculation for drawing and sampling. Do not read a stale `canvas.height` before a resize has been applied. Verify the first draw and hover after resize and DPR changes.

CPU/GPU parity must be tested at fractional viewport origins, tick size `0.1`, and exact interval boundaries. Passing integer-centred fixtures alone is insufficient.

## Blast radius

| Path | Planned responsibility |
|---|---|
| `frontend/src/features/heatmap/engine/HeatmapEngine.ts` | Pixel reduction, loop bounds, hover interval selection, shared buffer-height calculation, and the two HC1 return colours. Remove superseded bin getters, uniforms, and imports. |
| `frontend/src/features/heatmap/engine/priceWindow.ts` | A small pure pixel-interval helper alongside the existing price-window mapping. Keep the current price mapping intact. |
| `frontend/src/features/heatmap/engine/engineBins.test.ts` | Replace obsolete fixed-bin policy assertions with observable pixel/hover contracts. Preserve unrelated filter and data-quality guards. |
| `frontend/src/features/heatmap/engine/engineBandWidth.test.ts` | Adjust only arrangements that query outside their declared pane, preserving the assertions about narrow/wide frame placement and the wide-frame ask. |
| `frontend/src/features/heatmap/chart/useChartHeatmap.test.tsx` | Verify that the displayed hover names the contributing level and range. |
| `frontend/src/features/heatmap/chart/useChartHeatmap.ts` | Only changes required to pass the pixel-consistent hover contract. Keep the readout format and settings behaviour. |
| `frontend/src/features/heatmap/HeatmapDevPage.tsx` | DEV-only forwarding of existing draw and sample methods for GPU/hover comparison and timing. |
| `frontend/scripts/headless-heatmap.mjs` | Behavioural pixel tests, revised fixed-bin phases, continuity tests, and opt-in performance measurement. |
| `frontend/scripts/heatFixture.mjs` | Only fixture support needed for sparse levels and individual metadata flags. |
| `frontend/src/features/chart/engine/priceBins.ts` | Constants and functions remain unchanged. Correct only consumer comments made inaccurate by removing the heatmap dependency. |
| Task, decision, and review records | Plan status, measurements, supersession, mutation results, and review artifacts. |

The shader, hover range, phase mechanism, and loop bound are one coordinated behaviour change. This is not a one-line constant edit.

No planned edits to the volume-profile or resting-band implementation, Python runtime, bridge, server tiers, storage, captured band width, colour-ramp definitions, exposure, gamma, filter policy, configuration, or environment files.

## Commit sequence and gates

All commands below are for the later writable implementation session. They were not run as verification gates in this read-only planning session.

Commit only owned paths or explicitly staged owned hunks. Do not sweep the existing shared index into a commit. Do not stash. Update this document’s STATUS block with every state-changing step and record committed SHAs as they become available.

### C0 — Preserve the plan and review state

**Completion criterion:** This complete plan is tracked, its owning task points to it, and the plan review reports identify their reviewed revision and OPEN blockers.

**Verification:**

```powershell
git ls-files --error-unmatch tasks/heatmap-continuity-2026-09-07.md
git diff --check
```

Save this document verbatim. Link it from `tasks/todo.md` without creating a competing specification. Route it through the repository’s plan-review process. Persist full reports before acting on them.

For each dispatch, record the report path, reviewed commit, scope, and the command that checks whether the report exists. Reports under `docs/` require a verified matching ignore exception.

Do not allocate a decision number in this commit.

### C1 — Measure the reported bands and establish the baseline

**Completion criterion:** O1–O4 each have either measured results or an explicit blocking result. Synthetic GPU tests are not accepted as attribution of the screenshot.

**Verification commands:**

From `frontend/`:

```powershell
node scripts/headless-heatmap.mjs
npx tsc -b
npx vitest run
```

From the repository root:

```powershell
$env:PYTHONPATH = "src"
python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

A pre-existing failing test invokes the repository STOP condition.

First establish the running bundle and the working-tree version separately. Capture the actual chart through the existing engine draw path, using a debugger breakpoint in `HeatmapEngine.draw` if necessary. Do not change production behaviour to obtain the measurement.

Capture:

- Product and exact instrument.
- Displayed date range and timezone.
- Canvas CSS width/height and bounding rectangle.
- Drawing-buffer width/height and DPR.
- `priceView`, each `DrawRegion`, and the ring intersection for each region.
- Returned `tier_seconds`.
- Decoded headers for each candidate interval and adjacent controls.
- Raw pixel samples from the corresponding rendered columns.

The ring does not retain every original header field. Capture `source_count`, tier, and flags from the decoded history reply rather than inventing them from `RingSlot`.

Run the following ranked hypotheses against the captured state:

| Rank | Hypothesis | Discriminator |
|---|---|---|
| 1 | A draw window extends past available history. | The affected pixels resolve to `k` outside the region’s ring intersection. Adjacent covered columns resolve inside it. |
| 2 | Columns are classified empty. | The corresponding headers carry UNSEEDED or NO_MID and enter the empty branch. Separate the two bits and combinations. |
| 3 | A region boundary or clipping seam is involved. | The pixels fall between regions or at independently mapped region edges; transparent and opaque pixels separate the cases. |
| 4 | The apparent stripes contain valid book data. | Normal or unconfirmed columns render varying book colours at those x positions. A metadata-background edit leaves them unchanged. |

The ordering is provisional; the result decides attribution.

For each unavailable run, report its start/end, bucket count, period, whole-bucket duration, visible clipped duration, and pixel extent. Convert through the captured region mapping and close-stamped grid. Do not infer the tier from “1m”, use the 50 ms live period for history, or convert the screenshot’s width using an assumed two-hour span.

Measure a retained normal session, preferably the screenshot’s session if its necessary data remains available. Use the product’s session schedule to define the denominator. Report separately:

- Outside coverage.
- Missing slots.
- UNSEEDED only.
- NO_MID only.
- Both bits.
- Partial buckets.
- Drawable normal/unconfirmed columns.

Use adjacent valid NQ columns and the same-period GC/ES results as controls where available. Do not pool overlapping tiers or multiply every coarse flag by its period and call that exact feed downtime. Do not use 7 September’s holiday data as a normal-session estimate.

An incident claim must include the query that could refute it and its result. The brief’s illustrative “twenty percent” is not an incident threshold established by this run.

For GPU timing, add only DEV forwarding and harness instrumentation needed to time repeated draws. This is measurement support, not the production prefactor. Preserve the existing baseline assertions.

Measure completed draws with `draw()` followed by GPU completion, excluding screenshot writing and fixture construction. Record browser, GPU/backend, geometry, warm-up, sample count, p50, and p95. If GPU timer queries are available, record them separately; completed-draw wall time must not be labelled pure shader time.

**Blocking outcomes:**

- If the pictured issue is valid-book colour variation, stop HC1 and revise its scope at the colour-policy boundary.
- If the cause is server-side, record the exact input/response evidence and stop at that boundary.
- If the original scenario cannot be recovered, state that loss. A synthetic empty column does not close O1.
- HC2 may proceed once its own geometry, baseline, review, and performance-measurement prerequisites are available. HC1 remains blocked independently.

Commit the measurement record and any necessary DEV measurement support. Do not claim the baseline suite or GPU timing passed without its output.

### C2 — Record the accepted decisions

**Completion criterion:** The operator has accepted HC1’s lost availability cue and HC2’s D500 supersession; the decision record identifies the recommendation’s author and preserved policies.

**Verification:**

```powershell
git diff --check
python scripts/vale_changed.py
```

Immediately before editing `docs/work-inventory.md`, read its current allocator and allocate the next decision number there. Do not reserve one earlier.

Record:

- The verified branch attribution and ruled-out hypotheses.
- The exact unavailable-time treatment.
- Pixel-interval MAX.
- Removal of the heatmap floor, fixed bin phase, and 64-tick cap.
- Unchanged profile/resting policies.
- The measured counterexamples to the fixed one-device-pixel-floor candidate.
- The trader tradeoffs and remaining blockers.

Add an explicit supersession pointer to D500 and the old task. Preserve their historical text rather than rewriting the earlier decision as though it had always chosen this design.

Record the operator’s acceptance as acceptance of this recommendation.

### C3 — Prefactor the drawing-buffer calculation

**Completion criterion:** The existing height calculation has moved into one named helper/accessor without changing dimensions, rendering policy, public sampling behaviour, test selection, or assertions.

**Verification:** Run the frontend typecheck, full Vitest suite, and existing GPU gate before and after. Compare test selections and outputs.

Move the exact current drawing-buffer-height expression out of `draw()` and call it from the original location. The later pixel sampler will use the same calculation.

Do not change bin selection yet. Do not move unrelated engine code. Touch no test assertion.

This is the production resilience measurement. If an assertion must change, first prove whether the prefactor changed behaviour. Do not classify an assertion change as test brittleness merely because the commit was called a prefactor.

Commit the prefactor alone, with its status record.

### C4 — Commit the red pixel and hover contracts

**Completion criterion:** The current implementation fails the new observable pixel contracts for the stated reasons, and the failing tests are committed without the implementation.

**Verification:**

```powershell
npx vitest run src/features/heatmap/engine/engineBins.test.ts src/features/heatmap/engine/engineBandWidth.test.ts src/features/heatmap/chart/useChartHeatmap.test.tsx
node scripts/headless-heatmap.mjs
```

Name the principal red tests:

- `hover_does_not_name_a_wall_outside_the_display_pixel`
- `compression_keeps_separate_resolvable_levels`
- `gpu_reduces_only_the_ticks_intersecting_the_pixel`

Use the literal six-tick fixture: a four-device-pixel pane over prices `[100,106)`, tick size 1, bid 700 at 101 and bid 900 at 102. At pointer price 103.5, the contributing pixel contains tick cells 103 and 104 and must report no liquidity. M4 demonstrates the current incorrect return.

Include the guards listed in the test matrix below. Some controls already pass before the change; label them as controls rather than claiming each was red.

Replace only assertions that prescribe the superseded fixed-bin policy. Retain filter, missing-data, wide-band, and price-placement coverage. Adjust an off-pane arrangement when its purpose is testing band width, keeping its band-width assertions.

Replace the old GPU phase’s mirrored `binFor` oracle and its assumption that every neighbouring source tick has its own sampleable pixel. Expectations must come from explicit fixture intervals, not the production helper or renamed floor arithmetic.

The red failure must be a wrong price, extent, or rendered pixel. A missing import, absent method, or GLSL compilation error is not the required red state.

### C5 — Implement pixel-interval MAX and hover parity

**Completion criterion:** C4 passes; the pixel and hover contracts agree; all new guards kill their assigned mutations; profile/resting tests remain green.

**Verification:**

```powershell
npx tsc -b
npx vitest run
node scripts/headless-heatmap.mjs
node scripts/headless-heatmap.mjs --continuity-perf
```

`--continuity-perf` is a harness mode added for this task, not an existing command claimed to have run.

Implement the interval definition in the price-window helper and shader. Update `sampleAt` to select the displayed pixel and return its winning observed level and range.

Remove the now-superseded heatmap:

- `binTicks` and `binPhase` getters.
- Bin uniforms, declarations, lookups, and uploads.
- Fixed-bin-start calculation.
- Imports from `priceBins.ts`.

Keep `HeatSample.binLo` and `.binHi` as the readout contract. Correct only comments made inaccurate by this removal.

Test resizing and DPR changes through the actual draw path, then sample pixels and hover in the same browser evaluation so a later animation frame cannot invalidate the comparison.

Performance acceptance budgets for this change, chosen here rather than asserted as measurements:

- On the measured normal chart panes, the median of three p95 completed-draw measurements must not regress by more than 5% against the matched baseline.
- The compressed stress cases, including the four-pixel-high pane, must complete within a 16.7 ms p95 draw budget on the acceptance device.
- WebGL errors, missing context, or an unmeasured fallback backend cannot be reported as performance passes.

A failed budget triggers replanning before the green commit is accepted. Do not hide it with a truncated reduction.

### C6 — Commit the red unavailable-time treatment

**Entry gate:** O1 and O2 are closed for the scenario HC1 is intended to address.

**Completion criterion:** Named continuity tests fail because unavailable-time pixels are grey, while neighbouring observed data and preserved scar/out-of-texture controls are correct.

**Verification:**

```powershell
npx vitest run src/features/heatmap/engine/engineBins.test.ts
node scripts/headless-heatmap.mjs
```

Name the red tests:

- `unseeded_interval_uses_ground_without_carrying_a_wall`
- `no_mid_interval_uses_ground_without_a_liquidity_readout`
- `uncovered_time_uses_ground_without_stretching_history`

Use seeded–unavailable–seeded columns with distinct walls on the two sides. Include flagged payloads with nonzero dense data so the CPU no-book guard cannot pass merely because the fixture is zero-filled.

Test dark and light ground sets. Keep null-slot scars and wholly out-of-texture price regions as explicit controls.

Commit these failing tests alone.

### C7 — Apply HC1’s two branch changes

**Completion criterion:** C6 passes; source flags and classifications are unchanged; unavailable intervals contain no carried wall and no liquidity readout.

**Verification:**

```powershell
npx tsc -b
npx vitest run
node scripts/headless-heatmap.mjs
```

Change only the out-of-ring time return and the empty-metadata return to `uGround`.

Do not change palette definitions globally: `uUnseeded` still serves the unavailable-price branch. Do not change `columnTreatment`, rollup rules, ring contents, or subscription behaviour.

Replay the attributed original scenario. Record what changed in the picture and what remained absent from the underlying observations.

Commit the green change with mutation results and updated status.

### C8 — Run final verification and the two review axes

**Completion criterion:** All checks pass on the recorded implementation revision, both reviews are persisted, and every finding is fixed, refuted with evidence, or held under a named STOP condition.

**Verification from `frontend/`:**

```powershell
npx tsc -b
npx vitest run
node scripts/headless-heatmap.mjs
npm run check:no-legacy-client
```

**Verification from the repository root:**

```powershell
$env:PYTHONPATH = "src"
python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
python scripts/vale_changed.py
git diff --check
```

Show complete result summaries and exit codes. Record the start/end revision if another session commits during a run; investigate a straddled failure before attributing it to this change.

Run separately:

1. A defect review of rendering, bounds, precision, hover parity, performance, mutation results, and implementation size.
2. `trace-to-request` over the operator’s two requests, with Missing, Unasked, and Misread findings kept separate.

Persist the full reports before the next action. Log dispatch state with the report path, reviewed SHA, scope, and existence-check command.

Fix review findings through their own red/green sequences. Re-run the affected gates and the final required checks. Do not count a surviving mutant, skipped mutation, missing GPU result, or unresolved original-scenario attribution as complete.

### C9 — Production acceptance through the existing deployment procedure

**Completion criterion:** If deployment is authorised, the approved bundle is served through caddy and the accepted scenarios pass on that bundle. Otherwise, record “verified, not deployed” accurately.

**Verification procedure:** Re-read and execute `scripts/deploy.ps1` under the repository’s current deployment gates; then verify the served bundle identity, edge response, chart behaviour, and rollback pairing.

The script builds more than this frontend change. Re-establish the complete deploy contents and current shared-tree state immediately before running it. Do not presume a frontend-only mode.

Only the deployment script produces and swaps the distributable. Do not build directly into the mounted directory or recreate part of the deployment sequence manually.

Record any deployment refusal as the actual blocked action and reason. Do not substitute an inferred production result.

## Test size and mutation matrix

Every new test declares its size. Small tests use a 30-second timeout and only memory/source-tree operations, with no sockets, subprocesses, sleep, database, or wall clock. GPU/local-browser tests are medium, with a 300-second budget. Production replay/acceptance is large, with a 900-second budget per bounded case.

| Contract | Size | Observable assertion | Required mutation |
|---|---|---|---|
| `hover_does_not_name_a_wall_outside_the_display_pixel` | small | Price 103.5 in the literal fixture returns no liquidity. | Restore fixed-bin sampling in the hover path. |
| `compression_keeps_separate_resolvable_levels` | small + medium | Distinct visible tick cells keep distinct winners and pixels. | Restore the four-CSS-pixel grouping. |
| `gpu_reduces_only_the_ticks_intersecting_the_pixel` | medium | The third pixel in the six-tick fixture stays ground. | Restore fixed-bin grouping in the shader alone. |
| `clipped_edge_tick_remains_visible` | small + medium | A wall in the fractional last tick cell remains represented. | Replace the upper `ceil` boundary with `floor`. |
| `minification_keeps_a_wall_between_pixel_centres` | medium | An intersecting wall missed by centre sampling remains visible. | Reduce to the centre tick only. |
| `pixel_reduction_reports_maximum_not_sum` | small + medium | Winner, size, and colour reflect the largest individual level. | Use SUM in the CPU or shader path, separately. |
| `hover_matches_pixels_after_dpr_or_resize` | small + medium | The first resulting draw and readout use the rounded physical height. | Use CSS height or the previous buffer height in one path. |
| `absolute_prices_survive_texture_rederivation` | small + medium | The same observed wall remains at the correct displayed price after a base change. | Anchor the interval to a column base instead of the texture/price view. |
| `pixel_reduction_reads_beyond_sixty_four_rows` | medium | A wall beyond the first 64 intersecting cells is rendered. | Reintroduce the 64-row cap. |
| `partial_texture_intersection_keeps_in_bounds_levels` | small + medium | A partially intersecting pixel keeps its valid level without reading outside the texture. | Reject by centre row alone or cut the valid interval short. |
| `unseeded_interval_uses_ground_without_carrying_a_wall` | medium | The unavailable interval is ground between distinct observed controls. | Restore grey or render a neighbouring observed wall into the interval, separately. |
| `no_mid_interval_uses_ground_without_a_liquidity_readout` | small + medium | Ground pixels and no returned liquidity despite nonzero test payload data. | Remove the CPU no-book eligibility condition for NO_MID. |
| `uncovered_time_uses_ground_without_stretching_history` | medium | Uncovered time is ground; adjacent covered time still renders. | Stretch or clamp the observed column into uncovered time. |
| Preserved scars and unavailable-price regions | medium | The two preserved treatments remain distinguishable from HC1 ground. | Redirect the relevant preserved branch to ground. |

Use existing filter and band-width tests as retained controls; do not rewrite them to mirror the new helper.

Apply each mutation independently, prove it reached the intended path, record the named test that failed, restore byte-exact source, and confirm green. Compilation failures are not behavioural kills.

Run mutations away from the shared deployable working tree, using a disposable detached checkout with independently managed test dependencies. Do not use a directory junction whose cleanup can traverse into the shared tree.

## Measurements reproduced from this run

### M1 — Screenshot pixels

Run from the repository root:

```powershell
@'
from PIL import Image
from collections import Counter

im = Image.open(
    'docs/Screenshots/Screenshot 2026-09-07 154752.png'
).convert('RGB')
print('image', im.size)

for box in [(53, 106, 1561, 920), (1562, 110, 1640, 910)]:
    counts = Counter(im.crop(box).getdata())
    print(
        box, 'pixels', sum(counts.values()),
        'right_grey', counts[(39, 38, 46)],
        'unseeded', counts[(33, 33, 41)]
    )
'@ | python -B -
```

Observed output:

```text
image (1726, 947)
(53, 106, 1561, 920) pixels 1227512 right_grey 0 unseeded 0
(1562, 110, 1640, 910) pixels 62400 right_grey 58887 unseeded 156
```

The right crop is a control for the screenshot’s visible grey signature. These counts do not recover raw flags or establish normal-session coverage.

### M2 — Actual TypeScript functions, in memory

```powershell
@'
const fs = require('node:fs');
const ts = require('./frontend/node_modules/typescript');

require.extensions['.ts'] = (m, f) => m._compile(
  ts.transpileModule(fs.readFileSync(f, 'utf8'), {
    compilerOptions: {
      module: ts.ModuleKind.CommonJS,
      target: ts.ScriptTarget.ES2022
    }
  }).outputText,
  f
);

const { HeatmapEngine } =
  require('./frontend/src/features/heatmap/engine/HeatmapEngine.ts');
const { columnTreatment } =
  require('./frontend/src/features/heatmap/engine/renderState.ts');

const engine = new HeatmapEngine({
  clientHeight: 1362,
  getContext: () => null
});

console.log(engine.priceView.rowSpan, engine.binTicks);
for (const flags of [0, 2, 128, 16, 18, 130]) {
  console.log(flags, columnTreatment({ flags }));
}
'@ | node
```

Observed values:

```text
4096 13
0 normal
2 empty
128 empty
16 unconfirmed
18 empty
130 empty
```

This executes the CPU path with a canvas stub. It is not a browser or GPU measurement.

### M3 — Sampling counterexamples

```powershell
@'
const cases = [
  [1362, 1, 4096],
  [1362, 2, 4096],
  [1362, 1.25, 4096],
  [400, 1, 1000],
  [400, 2, 1000],
  [4, 1, 4096]
];

for (const [css, dpr, span] of cases) {
  const H = Math.max(1, Math.round(css * dpr));
  const bin = Math.min(64, Math.max(1, Math.ceil(span / H)));
  const points = new Set();
  const fixed = new Set();
  const footprint = new Set();
  let maxFetch = 0;
  let totalFetch = 0;

  for (let y = 0; y < H; y++) {
    const centre = Math.floor((y + 0.5) * span / H);
    points.add(centre);
    const start = Math.floor(centre / bin) * bin;
    for (let r = start; r < start + bin && r < span; r++) fixed.add(r);

    const first = Math.max(0, Math.floor(y * span / H));
    const end = Math.min(4096, Math.ceil((y + 1) * span / H));
    maxFetch = Math.max(maxFetch, end - first);
    totalFetch += end - first;
    for (let r = first; r < end; r++) footprint.add(r);
  }

  console.log({
    css, dpr, span, H, bin,
    pointSampledRows: points.size,
    pointMissedRows: span - points.size,
    fixedCovered: fixed.size,
    footprintCovered: footprint.size,
    maxFetch, totalFetch
  });
}

const levels = [0, 700, 900, 0, 0, 0];
for (let y = 0; y < 4; y++) {
  const centre = Math.floor((y + 0.5) * 6 / 4);
  const start = Math.floor(centre / 2) * 2;
  const first = Math.floor(y * 6 / 4);
  const end = Math.ceil((y + 1) * 6 / 4);
  console.log({
    y,
    fixedMax: Math.max(...levels.slice(start, start + 2)),
    footprintTicks: [first, end - 1],
    footprintMax: Math.max(...levels.slice(first, end))
  });
}
'@ | node
```

Measured reduction counts:

| Fixture CSS height | DPR | Rows | Physical height | Fixed candidate bin | Fixed rows covered | Pixel-interval rows covered | Maximum fetches per pixel | Pixel-interval fetches per x position |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1362 | 1 | 4096 | 1362 | 4 | 4096 | 4096 | 5 | 5456 |
| 1362 | 2 | 4096 | 2724 | 2 | 4096 | 4096 | 3 | 6816 |
| 1362 | 1.25 | 4096 | 1703 | 3 | 4095 | 4096 | 4 | 5798 |
| 400 | 1 | 1000 | 400 | 3 | 999 | 1000 | 3 | 1200 |
| 400 | 2 | 1000 | 800 | 2 | 1000 | 1000 | 2 | 1600 |
| 4 | 1 | 4096 | 4 | 64 | 256 | 4096 | 1024 | 4096 |

The first fixture’s point sampler visited 1362 rows and omitted 2734.

The six-tick fixture returned:

```text
y=0 fixedMax=700 footprintTicks=[0,1] footprintMax=700
y=1 fixedMax=900 footprintTicks=[1,2] footprintMax=900
y=2 fixedMax=900 footprintTicks=[3,4] footprintMax=0
y=3 fixedMax=0   footprintTicks=[4,5] footprintMax=0
```

These are arithmetic measurements of specified fixtures. They do not establish GPU timings or the actual chart’s geometry.

### M4 — Actual current hover counterexample

Using M2’s in-memory TypeScript loader:

```javascript
const { BAND_ROWS, TEX_ROWS } =
  require('./frontend/src/features/heatmap/engine/reDerive.ts');

const engine = new HeatmapEngine({
  clientHeight: 4,
  getContext: () => null
});
const dense = new Uint16Array(BAND_ROWS * 2);
dense[2] = 700;
dense[4] = 900;

engine.ingest([{
  ts: 1800000000000,
  header: {
    version: 2, flags: 0, symbol_id: 0,
    epoch_ms: 1800000000000,
    base_tick: 100,
    row_count: BAND_ROWS,
    scale_ref: 1000,
    mid_tick: 100 + BAND_ROWS / 2,
    level_count: 2, dropped: 0, tier: 0, source_count: 1
  },
  dense
}]);
engine.setPriceWindow({ loPrice: 100, hiPrice: 106, tickSize: 1 });

console.log({
  TEX_ROWS, BAND_ROWS,
  currentBin: engine.binTicks,
  sample: engine.sampleAt(1799999999975, 103.5)
});
```

Observed output:

```json
{
  "TEX_ROWS": 4096,
  "BAND_ROWS": 2048,
  "currentBin": 6,
  "sample": {
    "price": 102,
    "bid": 900,
    "ask": 0,
    "binLo": 102,
    "binHi": 107
  }
}
```

## Scope and stop boundaries

NQ band width remains with its normal-session capture and existing work item. This plan does not use the holiday snapshot to settle it.

The colour ramp, exposure, gamma, filter policy, ring reference, server tiering, and storage remain outside this request. Current code was inspected where necessary to preserve those contracts; their files are not a cleanup list.

The prose and comment gates apply only to new or changed material. Do not sweep existing plans, comments, manuals, or decision history.

The repository STOP conditions still apply, including pre-existing failing tests, substantial deletion beyond the specified supersession, feed-interface changes, a new Python Rithmic path, and environment-file writes.

No tests, typecheck, GPU gate, mutations, deployment, or decision-number allocation were performed by this planning run. The deliverable is this plan and its explicitly bounded evidence.