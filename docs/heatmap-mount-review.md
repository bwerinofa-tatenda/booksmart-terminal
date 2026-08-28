# Adversarial review report

Reviewed `9e3bc027..c3af317c` at the pinned HEAD. Result: **1 BLOCKER, 10 MAJOR, 4 MINOR**.

## BLOCKER

### 1. History fetches are permanently starved

- **Severity/location:** BLOCKER — `frontend/src/features/heatmap/chart/useChartHeatmap.ts:169`
- **Defect:** Every animation frame clears and restarts the same 250 ms debounce timer, so a normally rendering chart never starts its initial history request.
- **Failure scenario:** With `cov === null` and rAF running at 60 Hz, `scheduleFetch` executes every 16 ms, replaces `pending`, clears the timer at line 175, and rearms it at line 177; the heatmap therefore contains only the two-minute live ring instead of chart history.
- **Smallest fix:** Compare request values and leave an existing timer armed when `fromMs`, `toMs`, and the pixel budget are unchanged; only restart it when the requested window actually changes.
- **Test gap:** `useChartHeatmap.test.tsx:424` stops generating frames before advancing the final 250 ms, so it passes precisely because it omits the production frame clock.

## MAJOR

### 2. The time grid treats bucket-close timestamps as bucket starts and loses window phase

- **Severity/location:** MAJOR — `frontend/src/features/heatmap/engine/ring.ts:33`, `frontend/src/features/heatmap/engine/timeWindow.ts:94`
- **Defect:** `floor(ts / period)` places a column covering `(ts-period, ts]` one bucket late, while calculating the window solely from its duration drops or stretches partial edge buckets.
- **Failure scenario:** For a 64-second tier, window `[60s,180s)` and stored closes at 64s and 128s, the code maps the closes to indices 1 and 2 but selects only indices 0 and 1, so the 64s column is drawn late and the 128s column is omitted.
- **Smallest fix:** Give bucket closes their own index calculation, `ceil(ts / period)-1`, and pass the small sub-period start phase and duration to the shader so partial first and last buckets retain their real widths.
- **Test gap:** `engineTier.test.ts:79` extends the window one full period past the newest close, masking the shift, while `timeWindow.test.ts:112` uses phases for which the incorrect duration formula happens to return the expected count.

### 3. Live columns drained while history is in flight are erased

- **Severity/location:** MAJOR — `frontend/src/features/heatmap/chart/useChartHeatmap.ts:126`
- **Defect:** Frames drain live columns into the old engine while a request is pending, but the reply clears that engine and only joins columns still left in the mailbox.
- **Failure scenario:** During a three-second tier-1 fetch, rAF drains and renders each live second; when the reply arrives, `engine.clear()` deletes them and the final mailbox drain contains only the last few milliseconds, leaving permanent missing one-second buckets.
- **Smallest fix:** Accumulate every live column drained while `inFlight` in a fetch-tail buffer, then join that entire buffer after clearing and ingesting history.
- **Test gap:** `useChartHeatmap.test.tsx:530` enqueues live data and settles the request without running an intervening frame, so its live columns never leave the mailbox.

### 4. The drawable right-edge pad is incorrectly included in history coverage

- **Severity/location:** MAJOR — `frontend/src/features/heatmap/chart/heatRegions.ts:46`
- **Defect:** Extending `toMs` for empty future slots makes the fetch loop demand history for time that cannot exist yet.
- **Failure scenario:** A live 5M chart with four pad slots requests roughly twenty minutes beyond the current bar; the server returns through “now,” `cov.toMs` remains behind the padded `req.toMs`, and the identical request remains eligible after every successful reply.
- **Smallest fix:** Keep the padded window for drawing, but derive the fetch window from the last real bar end before adding the pad.

### 5. Coverage remains stale after the ring evicts its left edge

- **Severity/location:** MAJOR — `frontend/src/features/heatmap/chart/useChartHeatmap.ts:131`
- **Defect:** `cov.fromMs` always remains the request start even as later live columns advance the ring and evict those original slots.
- **Failure scenario:** A trader leaves a ten-minute tier-1 historical window open for more than forty minutes; live ingestion evicts that window from the 2,400-column ring, but its unchanged request is still considered covered and the pane becomes unseeded without refetching.
- **Smallest fix:** Derive the coverage bounds from the engine’s actual oldest and newest drawable indices after every ingest instead of advancing only `cov.toMs`.

### 6. The headroom predicate repeats a request that cannot improve its state

- **Severity/location:** MAJOR — `frontend/src/features/heatmap/chart/fetchPolicy.ts:34`
- **Defect:** Any request spanning more than 90% of the ring remains unconditionally refetchable even when the reply uses the same tier and fits the ring.
- **Failure scenario:** A 2,300-column tier-1 request fits the 2,400-column ring, but exceeds the 2,160-column threshold; every reply reconstructs the same coverage and the next quiet debounce fetches the same page again.
- **Smallest fix:** Remove the headroom predicate and refetch from actual retained bounds; if even the largest tier exceeds capacity, fail closed for that span rather than repeatedly loading the same partial tail.
- **Test gap:** `fetchPolicy.test.ts:52` pins the predicate itself without asserting that the resulting fetch can change coverage.

### 7. The frame-gap detector misses gaps that cross two buckets

- **Severity/location:** MAJOR — `frontend/src/features/heatmap/chart/useChartHeatmap.ts:185`
- **Defect:** Waiting for more than two periods misses shorter pauses that cross two grid boundaries and therefore lose an entire intermediate bucket.
- **Failure scenario:** On the 64-second tier, frames at 63s and 163s are only 100s apart, so the detector does not invalidate coverage even though ingestion jumps from bucket 0 to bucket 2 and bucket 1 is permanently absent.
- **Smallest fix:** Invalidate after a gap greater than one period, or more precisely compare consecutive live absolute indices and refetch whenever their delta exceeds one.
- **Test gap:** `useChartHeatmap.test.tsx:586` exercises only a three-period pause.

### 8. Session-anchor shifts are rendered with overlapping or missing time

- **Severity/location:** MAJOR — `frontend/src/features/heatmap/chart/heatRegions.ts:35`
- **Defect:** A non-nominal daily or four-hour step is split as a gap, but the preceding region still ends at `open + tfSec` instead of the actual next session boundary.
- **Failure scenario:** Daily opens at 0 and 82,800 seconds produce a first region ending at 86,400 and a second beginning at 82,800, duplicating one hour of liquidity across adjacent candle slots; a 25-hour step instead omits an hour.
- **Smallest fix:** Classify known session-anchor transitions separately from missing bars and terminate such a region at the actual next open.
- **Test gap:** `heatRegions.test.ts:25` covers only a fixed 5M missing-bar gap.

### 9. Region splitting can issue an unbounded number of WebGL draw calls per frame

- **Severity/location:** MAJOR — `frontend/src/features/heatmap/engine/HeatmapEngine.ts:424`
- **Defect:** There is no bound between one region per discontinuous bar and one `drawArrays` call per region, including regions rounded to zero device-pixel width.
- **Failure scenario:** Ten thousand sparse 1M bars whose opens differ by 120 seconds produce ten thousand regions and ten thousand GL calls every animation frame, many with zero-width viewports, stalling the UI.
- **Smallest fix:** Drop regions whose rounded device width is zero and fail closed when the remaining region count exceeds a fixed draw-call budget.

### 10. A tick-size disagreement knowingly renders against incompatible row units

- **Severity/location:** MAJOR — `frontend/src/features/heatmap/chart/useChartHeatmap.ts:136`
- **Defect:** The hook warns only after ingesting a reply whose base ticks use a different tick size from the price-window conversion.
- **Failure scenario:** Product facts report `0.25` while history reports `0.10`; a price near 5,000 converts to about 20,000 fact ticks while the texture base is near 50,000 server ticks, pushing the book off-texture and producing a false unseeded pane.
- **Smallest fix:** Check `reply.tick_size` before clearing or ingesting and fail closed on a mismatch.

### 11. The 2,400-column texture exceeds WebGL2’s guaranteed texture dimension

- **Severity/location:** MAJOR — `frontend/src/features/heatmap/engine/HeatmapEngine.ts:512`
- **Defect:** The book texture is allocated as `2048 × 2400` without checking `MAX_TEXTURE_SIZE`, although a conforming implementation may support only 2,048 pixels per dimension.
- **Failure scenario:** With `MAX_TEXTURE_SIZE === 2048`, `texStorage2D` rejects the 2,400-pixel height, subsequent uploads operate on incomplete storage, and the heatmap is blank or emits persistent GL errors. WebGL2 derives from OpenGL ES, whose guaranteed minimum is 2,048. [Khronos WebGL 2 specification](https://registry.khronos.org/webgl/specs/latest/2.0/), [OpenGL ES implementation limits](https://registry.khronos.org/OpenGL/specs/es/3.1/es_spec_3.1.pdf).
- **Smallest fix:** Cap the effective ring capacity to the queried `MAX_TEXTURE_SIZE` and propagate that instance capacity through the ring, staging arrays, uniforms, and budget.

## MINOR

### 12. Resizing cannot request the newly available history resolution

- **Severity/location:** MINOR — `frontend/src/features/heatmap/chart/useChartHeatmap.ts:119`
- **Defect:** The server pixel budget affects tier selection but is absent from `Coverage`, so changing plot width or device-pixel ratio does not trigger a fetch.
- **Failure scenario:** A 30-minute span fetched at 300 pixels selects the 16-second tier; widening to 1,200 pixels could select four seconds, but the unchanged time window is considered covered and remains four times coarser.
- **Smallest fix:** Store the completed request’s `maxColumns` in coverage and refetch when the effective budget changes materially.

### 13. Closed-session time consumes the tier budget despite occupying no chart width

- **Severity/location:** MINOR — `frontend/src/features/heatmap/chart/useChartHeatmap.ts:214`
- **Defect:** Fetching the union of all runs makes the server choose a tier from wall-clock gaps that the bar-index chart has removed.
- **Failure scenario:** Fifty Friday 1M bars and fifty Monday 1M bars on a 1,000-pixel plot span an entire weekend in the request, selecting approximately the 256-second tier instead of the roughly 16-second tier each 500-pixel run could support.
- **Smallest fix:** Fetch each run using its proportional pixel budget and merge same-tier replies before ingesting.

### 14. Clearing an empty replacement does not deterministically clear the displayed canvas

- **Severity/location:** MINOR — `frontend/src/features/heatmap/engine/HeatmapEngine.ts:338`
- **Defect:** `clear()` resets only CPU state, after which `draw()` returns at line 389 before resizing or clearing the framebuffer.
- **Failure scenario:** At market close, an empty history reply replaces a previously drawn window while no live column arrives; implementations retaining the last composited frame can continue showing stale liquidity, while other implementations have undefined buffer contents.
- **Smallest fix:** Size and clear the framebuffer before the empty-ring early return, and add a browser test for data → clear → empty draw.

### 15. The teardown test does not pin WebGL resource release

- **Severity/location:** MINOR — `frontend/src/features/heatmap/chart/useChartHeatmap.test.tsx:231`
- **Defect:** The test verifies only that `dispose()` was called, so an empty `dispose` body would still pass.
- **Failure scenario:** Removing the texture/program deletion and `WEBGL_lose_context` call leaves this test green while repeated HEAT toggles eventually exhaust the browser’s context allowance and produce a black canvas.
- **Smallest fix:** Inject a WebGL-capable test canvas or mocked context and assert deletion plus `loseContext`, or add a browser gate that remounts beyond the context limit.

## Requested judgments with no additional finding

- **Price window:** A null tick size prevents mounting; `computeYRange` expands an equal high/low; and ranges wider than 2,048 rows deliberately render out-of-texture prices as `UNSEEDED`. Those paths are safe.
- **Lifecycle:** Ordinary rerenders do not recreate the engine because the refs, controller, memoized client, and primitive options remain identity-stable. Product, contract, timeframe, tick-size, client, or enabled changes do recreate it, but cleanup cancels the frame and timer, removes the canvas, deletes GL objects, and explicitly loses the context. StrictMode’s setup-cleanup-setup sequence is sound, subject to finding 15’s missing regression coverage.
- **Region draw mechanics:** The clear covers the full framebuffer, region boundaries remain monotonic, the viewport and held window are restored, and the headless gate pins `uOriginX` and per-region resolution. Negative widths cannot arise from valid `PlotFrame` input; zero widths can and are covered by finding 9.
- **Subscription doors and scoping:** `ProductProvider.tsx:46` correctly ORs the URL flag with the active product’s setting, and only the active product receives `HEAT_COLUMN`; neither door closes the other.
- **Known boot ordering:** “Late by one effect” correctly describes the call order but not the elapsed delay. Normally the cost is one additional subscribe RPC round-trip plus up to one 50 ms sampler interval, with those live frames not replayed; if that replacement fails while the connection remains up, HEAT can remain absent until a dependency change or reconnect. The smallest ordering fix belongs in `providers.tsx`, where the initial topic set is assembled; generic retry for a failed replacement belongs in the connection layer.

---

# Adjudication

Opus 5 at `max`, 2026-08-28, against the tree at `c3af317c`. Every finding was resolved by reading
the file it cites, and where the finding turns on a fact outside the diff, by reading that source
too. **15 raw, 15 accepted, 0 refuted, 1 severity downgraded, 2 scenarios corrected.**

⚠️ **A cull of zero is a weak result and it is reported as one.** The rule this repo applies to a
review is that one refuting nothing has not looked hard enough, and it applies to the adjudication
just as well. Two things make me report it rather than manufacture a refutation: the leg was given
an explicitly scoped file list, so it spent no budget on the two peer sprints in the range and had
no filler to pad with; and the two findings I attacked hardest, 8 and 10, both survived on evidence
outside the diff, which is where a wrong finding usually dies. What the zero does mean is that the
leg's own severities are not independently corroborated, so they are re-derived below rather than
inherited.

## Verdicts

| # | sev as filed | verdict | severity taken | the line that settles it |
|---|---|---|---|---|
| 1 | BLOCKER | **ACCEPT** | BLOCKER | `useChartHeatmap.ts:214` runs every frame; `fetchPolicy.ts:28` is `cov === null → true`, so `:174-177` rearms the timer at 16 ms forever |
| 2 | MAJOR | **ACCEPT**, both halves | BLOCKER | `sampler.py:385` "floor, then report the CLOSE", emitting `(bucket + 1) * period * 1000` |
| 3 | MAJOR | **ACCEPT**, narrowed | MAJOR | `:190` drains while `inFlight`; `:126` clears; `:129` re-drains an already-emptied mailbox |
| 4 | MAJOR | **ACCEPT** | MAJOR | `heatRegions.ts:46` pads `toMs`; `unionWindow` returns it; `fetchPolicy.ts:30` can then never be satisfied |
| 5 | MAJOR | **ACCEPT**, scenario corrected | MAJOR | `cov.fromMs` is written once at `:131` and never re-derived from `oldestDrawable()` |
| 6 | MAJOR | **ACCEPT** | MAJOR | `fetchPolicy.ts:34` compares against a constant the reply cannot move |
| 7 | MAJOR | **ACCEPT** | MAJOR | `:185` is `> 2 * columnPeriodMs`; any gap over ONE period can straddle two boundaries |
| 8 | MAJOR | **ACCEPT** | MAJOR | `aggregate.ts:3-5`: 1D is session-anchored to 18:00 ET, not `floor(epoch/86400)` |
| 9 | MAJOR | **ACCEPT** | MAJOR | `HeatmapEngine.ts:424` loops unbounded; `:427` can compute a zero device width |
| 10 | MAJOR | **ACCEPT**, reclassified | MAJOR | `:136` warns after the `:126` clear and the `:129` ingest have already run |
| 11 | MAJOR | **ACCEPT** | **MINOR** | true against the spec; no device in this deployment reports the guaranteed minimum |
| 12 | MINOR | **ACCEPT** | MINOR | `Coverage` carries no budget field, so `needsRefetch` cannot see a resize |
| 13 | MINOR | **ACCEPT** | MINOR | `:214` fetches `unionWindow`, so the tier is chosen from wall-clock the chart does not draw |
| 14 | MINOR | **ACCEPT** | MINOR | `draw()` returns at `:389` on a null `lastAbsIdx`, before the `:421-422` clear |
| 15 | MINOR | **ACCEPT**, constrained | MINOR | true, and jsdom has no WebGL2, so the prescribed fix needs the headless gate |

## Where I disagree with the leg, and why

**Finding 2 is promoted to BLOCKER.** The leg filed it MAJOR. Alignment between the heatmap and the
candles is the entire requirement F12 states, so a systematic one-bucket shift of every history
column is not a degraded version of the feature, it is the feature not working. At the default view
that is a 64-second offset and at 168 h it is 256 seconds. It is also the cheapest of the fifteen to
get wrong twice, because the live column comes off the same emitter and therefore carries the same
convention, so the two halves agree with each other while both sit one bucket right of the candles.
That mutual agreement is what would have made it survive a look at the screen.

**Finding 11 is downgraded to MINOR.** The spec claim is correct: WebGL2 inherits OpenGL ES's
guaranteed `MAX_TEXTURE_SIZE` minimum of 2,048 and the book texture is `RING_CAPACITY` = 2,400 wide.
Severity here is a property of this deployment, not of the specification, and this dashboard runs in
desktop Chrome behind the TLS edge, where the reported limit is 8,192 or higher. Accepted because a
queried cap is a few lines and fails closed; not MAJOR because the failing device does not exist on
this system.

**Finding 5's scenario is wrong and the defect is real anyway.** The leg's case is a ten-minute
tier-1 window left open past forty minutes. That case is caught: `req.toMs` advances with each new
bar, so `req.toMs - cov.fromMs` crosses `fetchPolicy.ts:34`'s 2,160,000 ms at about thirty-six
minutes and refetches before the eviction it describes. **The reachable case is a view panned OFF
live**, where `req` is frozen: the left rule cannot fire because `cov.fromMs` never moves, the right
rule cannot because `:194` keeps advancing `cov.toMs`, the zoom rule sees no span change, and the
headroom rule compares two constants. Live ingestion still evicts the ring's left edge underneath a
window nothing will refetch, and the pane empties in place.

**Finding 3 is narrower than filed.** On the FIRST fetch the loss is by design and is written down
as such: live columns before the first reply sit on the default 50 ms grid and the reply's `clear()`
is what puts them on the tier grid. The defect is every fetch after that, where a zoom or a pan
silently drops the live columns that arrive during the request and leaves permanent holes at the
tier grid.

**Finding 10 changes a decision rather than repairing a deviation.** The plan ruled that a
`tick_size` disagreement is a server defect that is logged and never corrected client-side, and the
code implements exactly that. The leg's point stands on top of the decision: logging it while still
ingesting renders the book against incompatible row units and shows the trader a confidently blank
pane. Failing closed is a coding call and I am taking it, so the plan's rule narrows to "logged,
never corrected, and never ingested".

**Finding 8 nearly died and the surviving half is narrow.** `4H` and every tier below it bucket by
`floor(epoch / tfSec)` (`aggregate.ts:16-25`), so their steps are exact multiples by construction and
the overlap the leg describes cannot arise. **`1D` is the exception**: it is `daily_bars` pages plus a
developing candle on the house 18:00 ET trade-date anchor (`aggregate.ts:3-5`, `currentSessionAnchor`),
which is a local-time convention, so a US DST transition puts a 23-hour or 25-hour step between
consecutive opens and `heatRegions.ts:35` overshoots or undershoots the next open by an hour. The fix
belongs on the 1D path alone.

## What the leg did not find, added here

**The two live-path defects compose, and fixing the blocker alone makes the system worse.** Finding
1 starves the timer, so today nothing is ever fetched and findings 4 and 6 are latent. Apply only
finding 1's stated fix and both wake up: finding 4 keeps `fetchPolicy.ts:30` permanently unsatisfied
at live, and finding 6 does the same for any span between 2,160 and 2,400 columns at the chosen
tier. The request value is unchanged in both cases, so a fix keyed on "leave the timer armed when
the window is unchanged" fires, resolves, and immediately qualifies again: a 250 ms refetch loop
against production. **1, 4 and 6 are therefore one fix set and must land together**, which is the
single most important thing to carry into the implementation.