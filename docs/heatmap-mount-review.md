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