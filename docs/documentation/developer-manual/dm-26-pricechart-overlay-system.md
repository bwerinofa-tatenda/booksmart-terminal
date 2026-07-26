# Section 26 — PriceChart and Overlay System

> **STATUS — LEGACY / OPTIONAL.** Part of the dormant React frontend (see Section 23 banner). Preserved for reference; not part of the default Telegram-first runtime.

> **Scope:** `PriceChart`, `ChartContext`, `CanvasTooltipManager`, overlay architecture, time enforcement, and chart settings.

---

## 26.1 Lightweight Charts v5 Integration

**File:** `client/src/components/charts/PriceChart.tsx`

`PriceChart` creates a Lightweight Charts instance attached to a `<div>` container via `useRef`. The chart is created once on mount and destroyed on unmount:

```typescript
const chart = createChart(containerRef.current, options);
const series = chart.addSeries(LineSeries, { color: ... });
```

`LineSeries` is used (not `CandlestickSeries`) because tick-by-tick trade data does not aggregate into OHLC bars — each trade event appends a single price point. This produces a continuous line chart of last-trade prices.

**Design Decision:** Lightweight Charts renders to `<canvas>` outside React's reconciliation. Trade events are fed directly to `series.update(point)` without triggering any React re-renders. At 50 trades/second this would cause React to thrash if the price line were React state — canvas rendering sidesteps this entirely.

---

## 26.2 Theme-Driven Chart Rebuild

When the theme toggles, `PriceChart` reads CSS variable values via `getComputedStyle()` and recreates the chart with new colour options. Lightweight Charts v5 does not support dynamic theme updates — the chart must be destroyed and recreated. The `chartReady` counter in `ChartContext` increments on each rebuild, signalling overlay children to re-register their markers.

---

## 26.3 `ChartContext` — Sharing Refs with Overlay Children

**File:** `client/src/components/charts/PriceChart.tsx`

```typescript
interface ChartContextValue {
  chartRef: RefObject<IChartApi | null>;
  seriesRef: RefObject<ISeriesApi<SeriesType> | null>;
  containerRef: RefObject<HTMLDivElement | null>;
  chartReady: number;
  adjustTime: (rawSeconds: number) => number;
}
```

All overlay components (`LiquidityHeatmap`, `KeyLevelLines`, `SpoofPullStackOverlay`, etc.) are rendered as children of `PriceChart` and access the shared chart and series instances via `useChartContext()`. They never create their own chart instances.

`adjustTime()` provides monotonically increasing timestamps for the chart API — Lightweight Charts requires strictly increasing time values. If two trades arrive with the same unix timestamp, the second is incremented by 1 second.

---

## 26.4 Overlay Layer Architecture

Six overlay components render inside `PriceChart` as React children:

| Overlay | Source Event | What It Renders |
|---|---|---|
| `LiquidityHeatmap` | `LIQUIDITY_MARKER` | Resting order density heatmap |
| `KeyLevelLines` | `LIQUIDITY_KEY_LEVEL` | Horizontal support/resistance lines |
| `EconomicCalendarOverlay` | `ECONOMIC_CALENDAR` | Vertical event markers |
| `HolidayLines` | `MARKET_HOLIDAY` | Holiday closure lines |
| `SpoofPullStackOverlay` | `LIQUIDITY_DYNAMICS` | Spoof ◆ / Pulling ▽ / Stacking △ dots |
| `LargeTradeMarkers` | `TRADE` | Large trade ● circles |

Each overlay subscribes to its event type via `useDataSource()` and calls `chart.addSeries()` or places custom canvas markers using the series primitives API.

Visibility of each overlay is controlled by `useStore((s) => s.visibility.{key})` — toggling visibility in the Chart Settings popover hides/shows the overlay's markers without unmounting the component.

---

## 26.5 `CanvasTooltipManager` — Singleton Hit-Area Registry

**File:** `client/src/components/charts/PriceChart.tsx`

`CanvasTooltipManager` is a singleton that overlays register hit-areas with for canvas-based tooltip resolution:

```typescript
class CanvasTooltipManagerImpl {
  register(areas: HitArea[]): void { ... }
  hitTest(x: number, y: number): HitArea | null { ... }
}
```

When the user hovers over the chart canvas, `PriceChart` calls `CanvasTooltipManager.hitTest(x, y)` and renders the first matching `HitArea.content()` as a React tooltip. Priority (lower = higher priority) resolves conflicts when multiple markers overlap at the same pixel.

---

## 26.6 Trade → Price Line Pipeline — Monotonic Time Enforcement

Each `PRICE_TICK` event from the backend drives `series.update({ time, value })`. The `adjustTime()` function maintains a `lastTime` ref and increments by 1 if the incoming timestamp equals or precedes the last:

```typescript
adjustTime: (rawSeconds) => {
  if (rawSeconds <= lastTimeRef.current) {
    lastTimeRef.current += 1;
  } else {
    lastTimeRef.current = rawSeconds;
  }
  return lastTimeRef.current;
}
```

**Warning:** Never pass raw `Date.now() / 1000` directly to `series.update()` — always go through `adjustTime()`. Lightweight Charts throws a runtime error on non-monotonic timestamps.

---

## 26.7–26.9 Resize Observer, Time Window Sync, Chart Settings Popover

- **ResizeObserver** on `containerRef` calls `chart.applyOptions({ width, height })` when the container resizes, keeping the canvas fill correct across layout changes.
- **`subscribeVisibleLogicalRangeChange`** updates `store.setTimeWindow()` with a 16ms debounce when the user pans/zooms — downstream components use `timeWindow` to filter which overlay markers are visible.
- **Chart Settings Popover** renders controlled `<input type="range">` elements bound to `markerSizes`, `threshold`, `keyLevelMinSize`, `keyLevelMinPersist`, and `visibility` from the Zustand store. All changes persist to `localStorage` via the store's setters.
