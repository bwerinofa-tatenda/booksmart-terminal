# BookSmart — Architecture Decisions

> **Status: All decisions finalized and answered.**
> Cascade: Do not re-open these questions. Do not re-propose architecture. Implement exactly as specified below.
> Prepend every Cascade conversation with: *"The architecture decisions in open-questions.md have been finalized. Do not re-propose architecture."*

---

## Decision 1 — Chart Rendering Architecture

**Chosen approach: Hybrid — Lightweight Charts v5 (LWC) for the price line + custom HTML5 Canvas layers for overlays.**

**Why:** LWC handles the price line, time-axis, pan/zoom, and theme reapply natively. Custom canvas layers positioned absolutely over the chart (with `pointer-events: none` except the topmost hit-test layer) give pixel-perfect control for all overlay types without fighting library internals.

**Layering (bottom to top, all absolutely positioned):**
1. Heatmap canvas (z-index: 1)
2. LWC container (z-index: 2) — price line
3. Key levels canvas (z-index: 3)
4. Calendar lines canvas (z-index: 4)
5. Absorption bubbles canvas (z-index: 5)
6. Spoof/Pull/Stack dots canvas (z-index: 6)
7. Large trade markers canvas (z-index: 7)
8. Tooltip overlay div (z-index: 8) — DOM element

**Theme change:** Call `chart.applyOptions()` with new color values and trigger a full repaint of all canvas layers.

**Critical: Coordinate transforms are computed at draw-time (never cached):**
```ts
const x = chart.timeScale().timeToCoordinate(timestamp)
const y = series.priceToCoordinate(price)
```
If either returns `null`, skip that element. Recompute on every pan/zoom event.

**LWC v5 API — required correct calls:**
- Series creation: `chart.addSeries(LineSeries, options)` — NOT `chart.addLineSeries()`
- Markers: `createSeriesMarkers(series, markers)` plugin — NOT `series.setMarkers()` (removed in v5)

---

## Decision 2 — Chart Synchronization

**Chosen approach: Zustand global `chartSlice` with `{ startTime, endTime, visibleLogicalRange }`.**

**Flow:**
1. User pans/zooms main chart → LWC fires `subscribeVisibleLogicalRangeChange()`
2. Main chart writes to Zustand with 16ms debounce
3. CVD chart subscribes to slice, calls `cvdChart.timeScale().setVisibleLogicalRange()` on change
4. Economic calendar overlay re-renders visible lines

**Render loop prevention:**
- Each chart maintains a `isInternalUpdate: React.MutableRefObject<boolean>` ref
- Before applying an external time window change, set `isInternalUpdate.current = true`, then clear after
- The `subscribeVisibleLogicalRangeChange` callback checks this flag and returns early if true

**CVD chart is read-only** for time window state during user interaction. Only the main chart writes.

---

## Decision 3 — Large Trade Threshold: Single Source of Truth

**Chosen approach: Single `threshold` value in Zustand `chartSlice`.**

Both `LargeTradeTracker` and `LargeTradeMarkers` read from `useChartStore(s => s.threshold)`. The Large Trade Tracker settings popover dispatches `setThreshold(value)`. Both consumers react to the same update automatically.

No prop drilling, no separate state. Panel header label reads the same store value.

---

## Decision 4 — WebSocket Event Distribution

**Chosen approach: Singleton `DataSource` with pub/sub, swappable behind an interface.**

**Interface:**
```ts
interface DataSource {
  subscribe<T>(eventType: string, callback: (event: T) => void): () => void
  publish(eventType: string, event: unknown): void
}
```

**Development:** `MockDataSource` — implements the interface, runs generators in `setInterval`, delivers events synchronously.

**Production:** `WebSocketDataSource` — same interface, wraps a real WebSocket.

**Components never import MockDataSource directly.** They receive a `DataSource` instance via React Context (`DataSourceContext`).

**Subscription deduplication (React Strict Mode guard):**
Every `useEffect` subscription must deduplicate incoming events in the state updater:
```ts
setTrades(prev => {
  if (prev.some(t => t.trade_id === incoming.trade_id)) return prev  // guard
  return [...prev, incoming].slice(-100)
})
```
This is required because React Strict Mode double-invokes effects in development, creating two active subscriptions that both fire for each event.

---

## Decision 5 — Tooltip System

**Chosen approach: `CanvasTooltipManager` singleton + a single DOM tooltip div.**

Canvas overlays register hit areas with the manager:
```ts
tooltipManager.register(overlayType, hitAreas)  // call on every data update
tooltipManager.clear(overlayType)               // call before re-registering
```

On `mousemove` over the chart:
1. Manager iterates registered hit areas in priority order (see `components.md §15`)
2. First match: show overlay-specific tooltip at computed DOM position
3. No match: show generic price/time card

The tooltip DOM element is a single div at z-index 8. Content is set imperatively (not via React state) to avoid re-render cost on every mouse move.

DOM elements (hedging pressure, SVI, killzone, signal cards) use native CSS `:hover` + the standard `::after` tooltip pattern or a lightweight `title`-replacement div — same visual style, same 100ms delay via CSS `transition-delay`.

---

## Decision 6 — State Management

**Chosen approach: Zustand with partitioned slices.**

| State category | Location | Persisted |
|---|---|---|
| Theme preference | `uiSlice.theme` | `booksmart:theme` |
| Sidebar panel collapse | `uiSlice.collapsed` | per-panel localStorage keys |
| Large trade threshold | `chartSlice.threshold` | `booksmart:chart:threshold` |
| Chart marker size settings | `chartSlice.markerSizes` | `booksmart:chart:marker:*` |
| Chart visibility toggles | `chartSlice.visibility` | `booksmart:chart:show:*` |
| Chart time window | `chartSlice.timeWindow` | memory only |
| Live streaming data | Component-local state (via `useEffect` + DataSource) | no |
| Active signals list | Component-local in `AISignals` | no |
| Latest market brief | Component-local in `MarketBrief` | no |
| Current killzone | Component-local in `DateTimeKillzone` | no |

**Rule:** High-frequency streaming data (price ticks, trades, SVI updates) stays local. Only config and view-state crosses components via Zustand.

---

## Decision 7 — Development Without a Live Backend

**Chosen approach: `MockDataSource` with realistic generators.**

Generator classes live in `client/src/services/mocks/fixtures/`:
- `TradeEventGenerator` — produces trade events with realistic price movement (GBM with volatility ×10 multiplier applied, tick size $0.10 for GC). Uses monotonic `T${counter}` IDs.
- `AbsorptionGenerator` — emits `AbsorptionEvent` at configurable frequency
- `LiquidityGenerator` — emits `LiquidityMarkerEvent` + `LiquidityKeyLevelEvent`
- `LiquidityDynamicsGenerator` — emits `LiquidityDynamicsEvent` (SPOOF/PULLING/STACKING)
- `CalendarGenerator` — produces `EconomicCalendarModel` events at realistic times

`MockOrchestrator` wires generators to `MockDataSource` and starts all intervals.

**Swap path to production:** Replace `MockDataSource` with `WebSocketDataSource` in the `DataSourceContext` provider. Component code is unchanged.

---

## Decision 8 — Performance Under High-Frequency Updates

**Chosen approach: `requestAnimationFrame` batching + dedup guards + no shared state for streaming data.**

1. **Canvas redraws** are batched: each overlay stores a `rafId: number` ref and cancels the previous frame before scheduling a new one:
   ```ts
   cancelAnimationFrame(rafIdRef.current)
   rafIdRef.current = requestAnimationFrame(redraw)
   ```

2. **DOM component re-renders** are isolated: streaming data (trades, SVI, delta) lives in component-local state. Components that don't need a given event type don't subscribe and don't re-render.

3. **Dedup guards** in every state updater (see Decision 4) prevent duplicate entries from appearing even if an event fires twice.

4. **Marker accumulation caps**: accumulate at most the last 500 events per overlay type, sliced as `prev.slice(-500)`.

---

## Decision 9 — Canvas Overlay Pan/Zoom Synchronization (lesson from sprint 1)

**Problem encountered:** In Sprint 1, canvas overlays computed pixel coordinates once at mount time. When the user panned or zoomed, markers drifted away from their price/time positions because the coordinates were stale.

**Decision:** Overlay canvases subscribe to `chart.timeScale().subscribeVisibleLogicalRangeChange()`. On every callback, they run a full redraw using freshly computed coordinates. The redraw is batched via `requestAnimationFrame`.

**Do NOT:** Store pixel coordinates in state. **Do:** Compute them in the draw function from the time/price values.

---

## Decision 10 — LWC v5 Series Markers (lesson from sprint 1)

**Problem encountered:** Sprint 1 code used `series.setMarkers()` (LWC v4 API, removed in v5) and `chart.addCandlestickSeries()` (wrong series type). Both silently failed or threw runtime errors.

**Correct LWC v5 pattern:**
```ts
// Line series (NOT candlestick)
const series = chart.addSeries(LineSeries, { color: 'var(--text-primary)', lineWidth: 2 })

// Markers via plugin (NOT series.setMarkers)
import { createSeriesMarkers } from 'lightweight-charts'
const markerPlugin = createSeriesMarkers(series, [])
markerPlugin.setMarkers(markerArray)
```

Large Trade Markers use the `createSeriesMarkers` plugin with `position: 'inBar'` so markers appear **on** the price line, not above/below the bar.

---

## Decision 11 — Marker Immutability (lesson from sprint 1)

**Problem encountered:** Sprint 1 markers disappeared and reappeared (repainting) because the marker array was rebuilt from the current data snapshot rather than accumulated.

**Decision:** All overlay markers are accumulated append-only:
```ts
setMarkers(prev => {
  if (/* duplicate check */) return prev
  return [...prev, newMarker].slice(-500)  // cap at 500
})
```
Never clear the marker array on data update. Only clear on explicit user action (e.g. time range reset) or threshold change.

For threshold changes in LargeTradeMarkers: filter the accumulated array rather than clearing it. Trades below the new threshold disappear from view but are retained in memory so raising the threshold again brings them back.
