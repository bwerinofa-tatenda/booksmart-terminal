/**
 * Phase 5a — `ChartShell`
 *
 * The thin shell that replaces the `PriceChart.tsx` monolith's component body.
 * It OWNS:
 *   - the `ChartContext` provider (chartRef / seriesRef / containerRef /
 *     chartReady / `adjustTime`) — the overlay-alignment contract, preserved
 *     byte-for-byte so the existing overlays keep aligning.
 *   - the `CanvasTooltipManager` singleton + tooltip host.
 *   - the overlay DOM-layer host (`data-overlay` divs, z 1-7).
 *   - all the hot-path refs (created once) and the small set of React state
 *     that the monolith rendered off (`chartReady`, `isAtLiveEdge`, plus the
 *     localStorage-loaded `crosshairEnabled` / `scrollLocked`).
 *
 * The chart create/feed/timeframe logic is delegated VERBATIM to the three
 * hooks. Hot-path values live in refs; the React tree renders only off
 * `chartReady` — a price tick never triggers a `ChartShell` re-render.
 *
 * Phase 5b re-homed the trimmed chart TOOLBAR (`ChartToolbar` — timeframe,
 * line/bar + bar-period, wheel-mode, crosshair/pointer, Home, scroll-lock,
 * settings) and the GC `SymbolSearch` onto this shell. The heatmap / key-level
 * / economic-calendar / holiday overlays + ChartLegendStrip were removed from
 * the rebuild; `LargeTradeMarkers` is kept as-is (→ v5 primitive in Phase 6).
 */
import {
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
  useCallback,
  type ReactNode,
  type RefObject,
} from "react";
import type {
  IChartApi,
  ISeriesApi,
  IPriceLine,
  SeriesType,
} from "lightweight-charts";
import { useStore } from "@/store/index.ts";
import type {
  ChartTimeframe,
  BottomOverlay,
  ChartType,
  BarPeriodSec,
} from "@/store/index.ts";
import { adjustTimeMonotonic } from "@/components/charts/timeUtils";
import type { ChartRefs, OHLCBar, DeltaBucket } from "./chartRefs.ts";
import {
  ChartContext,
  CanvasTooltipManager,
  type ChartContextValue,
} from "./chartContext.ts";
import { useChartInstance } from "./hooks/useChartInstance.ts";
import { usePriceFeed } from "./hooks/usePriceFeed.ts";
import { useTimeframeView } from "./hooks/useTimeframeView.ts";
import { useHistoryBackfill } from "./hooks/useHistoryBackfill.ts";
import ChartToolbar from "./ChartToolbar.tsx";
import VolumeProfile from "./primitives/VolumeProfile.tsx";
import BookmapDepthBars from "./primitives/BookmapDepthBars.tsx";
import LargeTradeMarkersPrimitive from "./drawing/LargeTradeMarkersPrimitive.tsx";
import DrawingLayer from "./drawing/DrawingLayer.tsx";
import DrawingToolbar from "./drawing/DrawingToolbar.tsx";

// ---------------------------------------------------------------------------
// Phase 6 retired the legacy `data-overlay` DOM-layer host entirely.
// LargeTradeMarkers + Drawing Lines are now true v5 ISeriesPrimitives (attached
// directly to the price series); Volume Profile + Bookmap bars are canvas
// overlays that mount their own canvas onto the chart wrapper via the shared
// `useCanvasOverlay` scaffold. No DOM overlay-layer map survives.
// ---------------------------------------------------------------------------

// ---------------------------------------------------------------------------
// ChartShell Component
// ---------------------------------------------------------------------------

export default function ChartShell() {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const chartRef = useRef<IChartApi | null>(null);
  const seriesRef = useRef<ISeriesApi<SeriesType> | null>(null);

  const [tooltip, setTooltip] = useState<{
    x: number;
    y: number;
    content: ReactNode;
  } | null>(null);
  const [chartReady, setChartReady] = useState(0);
  // Phase 5b: the toolbar now owns the crosshair/pointer + scroll-lock toggles.
  // The initial values are still loaded from localStorage (Phase 5a); the
  // `useTimeframeView` hook persists them back on change.
  const [crosshairEnabled, setCrosshairEnabled] = useState(() => {
    const stored = localStorage.getItem("booksmart:chart:crosshair");
    return stored !== null ? stored === "true" : true;
  });
  // `isAtLiveEdge` drives the snap-to-live toolbar button.
  const [isAtLiveEdge, setIsAtLiveEdge] = useState(true);
  const [scrollLocked, setScrollLocked] = useState(() => {
    const stored = localStorage.getItem("booksmart:chart:scrollLock");
    return stored === "true";
  });

  // Store values driving the chart (read for the store-mirror refs + hooks).
  const isFreeZoom = useStore((s) => s.isFreeZoom);
  const chartType = useStore((s) => s.chartType);
  const barPeriodSec = useStore((s) => s.barPeriodSec);
  const chartTimeframe = useStore((s) => s.chartTimeframe);
  const bottomOverlay = useStore((s) => s.bottomOverlay);
  const wheelMode = useStore((s) => s.wheelMode);
  const theme = useStore((s) => s.theme);
  const setTimeWindow = useStore((s) => s.setTimeWindow);
  const setIsFreeZoom = useStore((s) => s.setIsFreeZoom);
  const setResolvedInstrument = useStore((s) => s.setResolvedInstrument);

  // ----- Hot-path refs (created once; shared with the three hooks) -----
  const scrollLockedRef = useRef(scrollLocked);
  const isFreeZoomRef = useRef<boolean>(isFreeZoom);
  const chartTypeRef = useRef<ChartType>(chartType);
  const barPeriodSecRef = useRef<BarPeriodSec>(barPeriodSec);
  const chartTimeframeRef = useRef<ChartTimeframe>(chartTimeframe);
  const bottomOverlayRef = useRef<BottomOverlay>(bottomOverlay);

  useLayoutEffect(() => {
    scrollLockedRef.current = scrollLocked;
    isFreeZoomRef.current = isFreeZoom;
    chartTypeRef.current = chartType;
    barPeriodSecRef.current = barPeriodSec;
    chartTimeframeRef.current = chartTimeframe;
    bottomOverlayRef.current = bottomOverlay;
  }, [barPeriodSec, bottomOverlay, chartTimeframe, chartType, isFreeZoom, scrollLocked]);

  const programmaticRangeRef = useRef(false);
  const currentRightOffsetRef = useRef(12); // MIN_RIGHT_OFFSET_BARS

  const livepriceLineRef = useRef<IPriceLine | null>(null);

  const lastTimeRef = useRef(0);
  const lastPriceRef = useRef<number | null>(null);
  const isAtLiveEdgeRef = useRef(true);
  const rangeThrottleRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  // BBO priority + watchdog.
  const hasBboRef = useRef(false);
  const bboWatchdogRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  // Backing store for all price data points — survives chart rebuild on theme
  // change. 200k points (see useChartInstance.MAX_PRICE_POINTS).
  const priceDataRef = useRef<Array<{ time: number; value: number }>>([]);

  // Volume / Delta sub-chart refs (Phase 5 + 6)
  const volumeSeriesRef = useRef<ISeriesApi<SeriesType> | null>(null);
  const deltaSeriesRef = useRef<ISeriesApi<SeriesType> | null>(null);
  const volumeDataRef = useRef<
    Array<{ time: number; value: number; color: string }>
  >([]);
  const deltaDataRef = useRef<
    Array<{ time: number; value: number; color: string }>
  >([]);
  const deltaBucketRef = useRef<DeltaBucket | null>(null);

  const barBucketRef = useRef<OHLCBar | null>(null);
  const barDataRef = useRef<OHLCBar[]>([]);
  // Real historical OHLC bars (from get_bars), kept separate from the live tick
  // buffer so bar/candle mode renders genuine historical candles (not flat
  // one-close-tick bars).
  const historyBarsRef = useRef<OHLCBar[]>([]);

  // adjustTime: maps a raw unix-seconds timestamp to the same adjusted time
  // used by the price series (monotonically increasing). Overlays MUST use
  // this so their markers line up with the price line. Core logic lives in
  // `adjustTimeMonotonic` (pure, unit-tested). (VERBATIM)
  const adjustTime = useCallback((rawSeconds: number): number => {
    return adjustTimeMonotonic(rawSeconds, lastTimeRef.current);
  }, []);

  // The shared ref bundle passed into every hook. The ref objects themselves
  // are stable for the component's life, so this object is built once.
  const refs = useMemo<ChartRefs>(
    () => ({
      containerRef,
      chartRef,
      seriesRef,
      lastTimeRef,
      lastPriceRef,
      priceDataRef,
      livepriceLineRef,
      volumeSeriesRef,
      deltaSeriesRef,
      volumeDataRef,
      deltaDataRef,
      deltaBucketRef,
      barBucketRef,
      barDataRef,
      historyBarsRef,
      isAtLiveEdgeRef,
      isFreeZoomRef,
      scrollLockedRef,
      programmaticRangeRef,
      currentRightOffsetRef,
      rangeThrottleRef,
      hasBboRef,
      bboWatchdogRef,
      chartTypeRef,
      barPeriodSecRef,
      chartTimeframeRef,
      bottomOverlayRef,
    }),
    [],
  );

  // ----- Chart lifecycle + feed + view-control hooks (VERBATIM logic) -----
  useChartInstance({
    refs,
    theme,
    chartType,
    setChartReady,
    setIsAtLiveEdge,
    setIsFreeZoom,
    setTimeWindow,
  });

  usePriceFeed({
    refs,
    chartType,
    barPeriodSec,
    chartReady,
    bottomOverlay,
  });

  useTimeframeView({
    refs,
    chartTimeframe,
    wheelMode,
    scrollLocked,
    crosshairEnabled,
    theme,
    chartReady,
    setIsAtLiveEdge,
  });

  // Backfill PAST minute bars on connect → seed the series + enable scroll-back.
  // Buffer-based seed is rebuild-safe, so this runs once on mount.
  useHistoryBackfill(refs, setResolvedInstrument);

  // Memoized context value — refs are stable, chartReady triggers overlay re-init
  const ctxValue: ChartContextValue = {
    chartRef: chartRef as RefObject<IChartApi | null>,
    seriesRef: seriesRef as RefObject<ISeriesApi<SeriesType> | null>,
    containerRef: containerRef as RefObject<HTMLDivElement | null>,
    chartReady,
    adjustTime,
  };

  // -----------------------------------------------------------------------
  // Tooltip handlers (VERBATIM)
  // -----------------------------------------------------------------------
  const handleMouseMove = useCallback((e: React.MouseEvent<HTMLDivElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    const hit = CanvasTooltipManager.hitTest(x, y);
    if (hit) {
      setTooltip({ x, y, content: hit.content() });
    } else {
      setTooltip(null);
    }
  }, []);

  const handleMouseLeave = useCallback(() => {
    setTooltip(null);
  }, []);

  return (
    <ChartContext.Provider value={ctxValue}>
      <div
        style={{
          position: "relative",
          width: "100%",
          height: "100%",
          overflow: "hidden",
        }}
        onMouseMove={handleMouseMove}
        onMouseLeave={handleMouseLeave}
      >
        {/* LWC chart target */}
        <div ref={containerRef} style={{ width: "100%", height: "100%" }} />

        {/* Phase 6 drawing capture layer (z-6). Only intercepts pointer events
            while a draw tool is active; in cursor mode it is transparent to
            pan/zoom/crosshair. */}
        {chartReady > 0 && <DrawingLayer />}

        {/* Drawing toolbar (cursor / horizontal / trendline / delete). */}
        <DrawingToolbar />

        {/* Trimmed chart toolbar (timeframe / type / wheel / crosshair / home /
            scroll-lock / settings) + symbol switcher (z-9, above overlays). */}
        <ChartToolbar
          chartRef={chartRef}
          lastTimeRef={lastTimeRef}
          programmaticRangeRef={programmaticRangeRef}
          isAtLiveEdgeRef={isAtLiveEdgeRef}
          crosshairEnabled={crosshairEnabled}
          setCrosshairEnabled={setCrosshairEnabled}
          scrollLocked={scrollLocked}
          setScrollLocked={setScrollLocked}
          isAtLiveEdge={isAtLiveEdge}
          setIsAtLiveEdge={setIsAtLiveEdge}
        />

        {/* Canvas tooltip */}
        {tooltip && (
          <div
            style={{
              position: "absolute",
              left: tooltip.x + 12,
              top: tooltip.y + 12,
              background: "var(--bg-elevated)",
              border: "1px solid var(--border-subtle)",
              borderRadius: 6,
              padding: "8px 10px",
              zIndex: 20,
              pointerEvents: "none",
            }}
          >
            {tooltip.content}
          </div>
        )}
      </div>

      {/* Phase 6 chart visualizations. Each is self-contained and renders no
          DOM (canvas overlay or v5 primitive). Mounted once the chart exists. */}
      {chartReady > 0 && (
        <>
          <VolumeProfile />
          <BookmapDepthBars />
          <LargeTradeMarkersPrimitive />
        </>
      )}
    </ChartContext.Provider>
  );
}
