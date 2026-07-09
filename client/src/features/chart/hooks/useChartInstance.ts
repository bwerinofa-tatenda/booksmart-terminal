/**
 * Phase 5a — `useChartInstance`
 *
 * VERBATIM extraction of the chart create / destroy / theme-rebuild logic from
 * `PriceChart.tsx`. The `buildChart` callback, its visible-logical-range
 * subscription (dynamic rightOffset + live-edge hysteresis + free-zoom
 * detection + timeWindow debounce), the ResizeObserver, the theme-replay of the
 * 200k backing buffer, and the mount/theme/chartType rebuild effect are copied
 * unchanged. The only mechanical change is that the refs/state setters now
 * arrive as arguments (from `ChartShell`) instead of being closure-local.
 */
import { useCallback, useEffect, useRef } from "react";
import {
  createChart,
  LineSeries,
  BarSeries,
  CandlestickSeries,
  HistogramSeries,
  LineStyle,
  CrosshairMode,
  type IChartApi,
  type ISeriesApi,
  type SeriesType,
  type LogicalRange,
  type UTCTimestamp,
} from "lightweight-charts";
import { TIMEFRAME_SECONDS } from "@/store/index.ts";
import type { ChartRefs, OHLCBar } from "../chartRefs.ts";

// ---------------------------------------------------------------------------
// Timeframe Range Helper (VERBATIM from PriceChart.tsx)
// ---------------------------------------------------------------------------

/** Fraction of the visible timeframe padded to the right so the live price
 *  label does not collide with the right price axis. Must match the dynamic
 *  rightOffset handler (5% of visible bars). */
export const RIGHT_PADDING_FRACTION = 0.05;
export const RIGHT_OFFSET_FRACTION = 0.05;
export const MIN_RIGHT_OFFSET_BARS = 12;

export function applyTimeframeRange(
  chart: IChartApi,
  timeframeSec: number,
  lastTime: number,
): void {
  const padding = Math.max(5, timeframeSec * RIGHT_PADDING_FRACTION);
  const from = lastTime - timeframeSec + padding;
  const to = lastTime + padding;
  chart.timeScale().setVisibleRange({
    from: from as UTCTimestamp,
    to: to as UTCTimestamp,
  });
}

// ---------------------------------------------------------------------------
// OHLC Bar Aggregation Helper (VERBATIM from PriceChart.tsx)
// ---------------------------------------------------------------------------

/** Build a full set of OHLC bars from a stream of price ticks. Used when the
 *  chart is switched to bar mode or when the bar period changes — a full
 *  replay from the existing tick buffer. */
export function aggregateTicksToBars(
  ticks: Array<{ time: number; value: number }>,
  periodSec: number,
): OHLCBar[] {
  if (ticks.length === 0 || periodSec <= 0) return [];
  const bars: OHLCBar[] = [];
  let current: OHLCBar | null = null;
  for (const t of ticks) {
    const bucketTime = Math.floor(t.time / periodSec) * periodSec;
    if (!current || current.time !== bucketTime) {
      if (current) bars.push(current);
      current = {
        time: bucketTime,
        open: t.value,
        high: t.value,
        low: t.value,
        close: t.value,
      };
    } else {
      if (t.value > current.high) current.high = t.value;
      if (t.value < current.low) current.low = t.value;
      current.close = t.value;
    }
  }
  if (current) bars.push(current);
  return bars;
}

/** True when the chart type renders OHLC bars (both "bar" and "candle"); line
 *  mode is the only non-OHLC type. */
export function isOHLCMode(t: string): boolean {
  return t === "bar" || t === "candle";
}

/** Re-bucket a stream of finer OHLC bars into a coarser period. Mirrors
 *  `aggregateTicksToBars` but merges existing OHLC bars instead of single
 *  ticks: open = first bar's open in the bucket, high = max high, low = min
 *  low, close = last bar's close. Input bars must be ascending by time. */
export function aggregateBarsToBars(
  bars: OHLCBar[],
  periodSec: number,
): OHLCBar[] {
  if (bars.length === 0 || periodSec <= 0) return [];
  const out: OHLCBar[] = [];
  let current: OHLCBar | null = null;
  for (const b of bars) {
    const bucketTime = Math.floor(b.time / periodSec) * periodSec;
    if (!current || current.time !== bucketTime) {
      if (current) out.push(current);
      current = {
        time: bucketTime,
        open: b.open,
        high: b.high,
        low: b.low,
        close: b.close,
      };
    } else {
      if (b.high > current.high) current.high = b.high;
      if (b.low < current.low) current.low = b.low;
      current.close = b.close;
    }
  }
  if (current) out.push(current);
  return out;
}

// ---------------------------------------------------------------------------
// CSS var reader (VERBATIM from PriceChart.tsx)
// ---------------------------------------------------------------------------

function getCssVar(name: string): string {
  return getComputedStyle(document.documentElement)
    .getPropertyValue(name)
    .trim();
}

// ---------------------------------------------------------------------------
// MAX_PRICE_POINTS — 200k monotonic backing buffer (VERBATIM)
// ---------------------------------------------------------------------------
export const MAX_PRICE_POINTS = 200000;

// ---------------------------------------------------------------------------
// seedSeriesFromBuffer — replay the 200k backing buffer into the current series
//
// EXTRACTED VERBATIM from buildChart's inline replay block so the identical
// path runs (1) on first historical backfill and (2) on every theme/chartType
// rebuild. Bar mode aggregates the tick buffer into OHLC bars; line mode sets
// the {time,value} buffer directly. Both re-apply the viewing timeframe range
// anchored to the last point. No-op when the buffer is empty.
// ---------------------------------------------------------------------------
export function seedSeriesFromBuffer(refs: ChartRefs): void {
  const chart = refs.chartRef.current;
  const series = refs.seriesRef.current;
  if (!chart || !series) return;

  const {
    priceDataRef,
    barDataRef,
    barBucketRef,
    barPeriodSecRef,
    chartTimeframeRef,
    chartTypeRef,
    historyBarsRef,
  } = refs;

  if (isOHLCMode(chartTypeRef.current)) {
    // Rebuild bars for the active period. Real historical OHLC bars (from
    // get_bars) are re-bucketed to the chosen period so the backfilled range
    // renders genuine candles/bars instead of flat one-close-tick bars; live
    // ticks beyond the history range are aggregated as before. The final bar
    // becomes the "open" bar that subsequent ticks will extend.
    const period = barPeriodSecRef.current;
    const histBars = historyBarsRef.current;
    const histEnd = histBars.length ? histBars[histBars.length - 1].time : -Infinity;
    const histPart = aggregateBarsToBars(histBars, period);
    const liveTicks = priceDataRef.current.filter((t) => t.time > histEnd);
    const livePart = aggregateTicksToBars(liveTicks, period);
    // Merge, keeping strictly ascending + unique time. If the live part opens
    // the same bucket the history part closes, live wins that boundary bucket.
    if (
      histPart.length > 0 &&
      livePart.length > 0 &&
      livePart[0].time === histPart[histPart.length - 1].time
    ) {
      histPart.pop();
    }
    const bars = [...histPart, ...livePart];
    barDataRef.current = bars;
    barBucketRef.current = bars.length > 0 ? { ...bars[bars.length - 1] } : null;
    if (bars.length > 0) {
      series.setData(bars as Array<OHLCBar & { time: UTCTimestamp }>);
      const lastTickTime = priceDataRef.current[priceDataRef.current.length - 1].time;
      // When the bar period is larger than (viewing timeframe − padding)
      // the last bar's open time can fall outside the default visible
      // range, making the bar invisible. Anchor the range to the END of
      // the current bar bucket so at least one full bar is guaranteed
      // visible, then let the live tick push it forward as usual.
      const lastBarEnd = bars[bars.length - 1].time + barPeriodSecRef.current;
      const anchorTime = Math.max(lastTickTime, lastBarEnd);
      const seconds =
        TIMEFRAME_SECONDS[
          chartTimeframeRef.current as import("@/store/index.ts").ChartTimeframe
        ];
      applyTimeframeRange(chart, seconds, anchorTime);
    }
  } else if (priceDataRef.current.length > 0) {
    series.setData(
      priceDataRef.current as Array<{ time: UTCTimestamp; value: number }>,
    );
    // Re-apply visible range after replay so theme change preserves timeframe
    const lastTime = priceDataRef.current[priceDataRef.current.length - 1].time;
    const seconds =
      TIMEFRAME_SECONDS[
        chartTimeframeRef.current as import("@/store/index.ts").ChartTimeframe
      ];
    applyTimeframeRange(chart, seconds, lastTime);
  }
}

// ---------------------------------------------------------------------------
// createPriceSeries — create the price series matching chartTypeRef.current
//
// EXTRACTED from buildChart's inline series-creation block so the build path and
// the chart-type-switch swap path share one definition (no drift between the two
// option sets). Sets seriesRef and returns the series. Does NOT seed data — the
// caller runs seedSeriesFromBuffer. The chart must already be assigned on
// refs.chartRef.current.
// ---------------------------------------------------------------------------
export function createPriceSeries(refs: ChartRefs): ISeriesApi<SeriesType> {
  const chart = refs.chartRef.current!;
  const ctype = refs.chartTypeRef.current;
  const bullish = getCssVar("--bullish");
  const bearish = getCssVar("--bearish");
  const textPrimary = getCssVar("--text-primary");
  let series: ISeriesApi<SeriesType>;
  if (ctype === "candle") {
    series = chart.addSeries(CandlestickSeries, {
      upColor: bullish,
      downColor: bearish,
      borderUpColor: bullish,
      borderDownColor: bearish,
      wickUpColor: bullish,
      wickDownColor: bearish,
      lastValueVisible: false,
      priceLineVisible: false,
    });
  } else if (ctype === "bar") {
    series = chart.addSeries(BarSeries, {
      upColor: bullish,
      downColor: bearish,
      thinBars: false,
      openVisible: true,
      lastValueVisible: false,
      priceLineVisible: false,
    });
  } else {
    series = chart.addSeries(LineSeries, {
      color: textPrimary,
      lineWidth: 2,
      lastValueVisible: false,
      priceLineVisible: false,
      crosshairMarkerVisible: false,
    });
  }
  refs.seriesRef.current = series;
  return series;
}

// ---------------------------------------------------------------------------
// swapPriceSeries — swap ONLY the price series on the LIVE chart for a
// chart-type change. No chart.remove() → no post-dispose internal redraw → no
// uncaught "Object is disposed". Removes the old price series, creates the new
// one for the current chartType, re-seeds it from the 200k buffer, recreates the
// live price line, and bumps chartReady — the same fan-out signal buildChart
// fires — so every overlay re-binds to the new series and the bottomOverlay
// effect cleanly recreates the histogram. The histogram series is left untouched
// here (it is independent of the price series and owned by the chartReady-keyed
// bottomOverlay effect).
// ---------------------------------------------------------------------------
export function swapPriceSeries(
  refs: ChartRefs,
  setChartReady: (updater: (n: number) => number) => void,
): void {
  const chart = refs.chartRef.current;
  const old = refs.seriesRef.current;
  if (!chart || !old) return;

  // Drop the live price line (owned by the OLD series) BEFORE removeSeries.
  refs.livepriceLineRef.current = null;

  // Remove the old price series. Overlays (LTM/Drawings) detach from `old` in
  // their own chartReady-keyed cleanup (fired by the bump below); that detach is
  // wrapped in try/catch for the already-removed series, so it is silent.
  // removeSeries does NOT schedule a post-dispose chart redraw the way
  // chart.remove() does, so there is no "Object is disposed".
  chart.removeSeries(old);
  refs.seriesRef.current = null;

  // Create + seed the new series for the current chartType.
  const series = createPriceSeries(refs);
  seedSeriesFromBuffer(refs);

  // Recreate the live price line on the new series.
  const initialPrice = refs.lastPriceRef.current ?? 0;
  refs.livepriceLineRef.current = series.createPriceLine({
    price: initialPrice,
    color: "#22c55e",
    lineWidth: 1,
    lineStyle: LineStyle.Dashed,
    lineVisible: initialPrice > 0,
    axisLabelVisible: true,
    axisLabelColor: "#22c55e",
    axisLabelTextColor: "#ffffff",
    title: "",
  });

  // Fan out to overlays (re-bind to the new series) + the bottomOverlay effect
  // (cleanly recreates the histogram series) — same signal buildChart fires.
  setChartReady((n) => n + 1);
}

interface UseChartInstanceArgs {
  refs: ChartRefs;
  theme: string;
  chartType: string;
  setChartReady: (updater: (n: number) => number) => void;
  setIsAtLiveEdge: (v: boolean) => void;
  setIsFreeZoom: (v: boolean) => void;
  setTimeWindow: (timeWindow: number | null) => void;
}

/**
 * Owns the chart lifecycle. Returns nothing — it drives the chart via the
 * shared refs and the mount/theme/chartType rebuild effect, exactly as the
 * monolith did.
 */
export function useChartInstance({
  refs,
  theme,
  chartType,
  setChartReady,
  setIsAtLiveEdge,
  setIsFreeZoom,
  setTimeWindow,
}: UseChartInstanceArgs): void {
  const {
    containerRef,
    chartRef,
    seriesRef,
    lastPriceRef,
    priceDataRef,
    livepriceLineRef,
    volumeSeriesRef,
    deltaSeriesRef,
    volumeDataRef,
    deltaDataRef,
    isAtLiveEdgeRef,
    isFreeZoomRef,
    scrollLockedRef,
    programmaticRangeRef,
    currentRightOffsetRef,
    bottomOverlayRef,
  } = refs;

  // -----------------------------------------------------------------------
  // Create / recreate chart on theme change (VERBATIM)
  // -----------------------------------------------------------------------
  const buildChart = useCallback(() => {
    const el = containerRef.current;
    if (!el) return;

    // Destroy previous chart
    if (chartRef.current) {
      chartRef.current.remove();
      chartRef.current = null;
      seriesRef.current = null;
    }

    const accentPrimary = getCssVar("--accent-primary");
    const bgSecondary = getCssVar("--bg-secondary");
    const crosshairColor =
      theme === "dark" ? "rgba(255,255,255,0.5)" : "rgba(0,0,0,0.4)";

    const textSecondary = getCssVar("--text-secondary");
    const gridColor =
      theme === "dark" ? "rgba(255,255,255,0.08)" : "rgba(0,0,0,0.08)";
    const borderColor = theme === "dark" ? "#555" : "#ccc";

    const chart = createChart(el, {
      width: el.clientWidth,
      height: el.clientHeight,
      layout: {
        background: { color: bgSecondary },
        textColor: textSecondary,
        fontFamily: "'JetBrains Mono', 'SF Mono', monospace",
      },
      grid: {
        vertLines: { color: gridColor },
        horzLines: { color: gridColor },
      },
      crosshair: {
        mode: CrosshairMode.Normal,
        vertLine: {
          color: crosshairColor,
          width: 1,
          style: LineStyle.Dashed,
          labelBackgroundColor: accentPrimary,
        },
        horzLine: {
          color: crosshairColor,
          width: 1,
          style: LineStyle.Dashed,
          labelBackgroundColor: accentPrimary,
        },
      },
      rightPriceScale: {
        borderColor: borderColor,
      },
      timeScale: {
        borderColor: borderColor,
        timeVisible: true,
        secondsVisible: true,
        // Keep a few bars of empty space to the right of the last data point
        // so the live price axis label doesn't collide with the price scale.
        rightOffset: 12,
      },
    });

    // LWC v5 API: chart.addSeries(LineSeries | BarSeries, options)
    // Branch on chartType — bar mode uses OHLC bars aggregated from ticks.
    // createPriceSeries reads refs.chartRef.current, so assign the chart first;
    // it also sets seriesRef.current.
    chartRef.current = chart;
    const series = createPriceSeries(refs);

    // Volume / Delta histogram series (Phase 5 + 6)
    volumeSeriesRef.current = null;
    deltaSeriesRef.current = null;

    const currentOverlay = bottomOverlayRef.current;

    if (currentOverlay === "volume") {
      const volSeries = chart.addSeries(HistogramSeries, {
        priceFormat: { type: "volume" },
        priceScaleId: "volume",
      });
      chart.priceScale("volume").applyOptions({
        scaleMargins: { top: 0.8, bottom: 0 },
      });
      volumeSeriesRef.current = volSeries;
      if (volumeDataRef.current.length > 0) {
        volSeries.setData(
          volumeDataRef.current as Array<{
            time: UTCTimestamp;
            value: number;
            color: string;
          }>,
        );
      }
    } else if (currentOverlay === "delta") {
      const dSeries = chart.addSeries(HistogramSeries, {
        priceFormat: { type: "price" },
        priceScaleId: "delta",
      });
      chart.priceScale("delta").applyOptions({
        scaleMargins: { top: 0.8, bottom: 0 },
      });
      deltaSeriesRef.current = dSeries;
      if (deltaDataRef.current.length > 0) {
        dSeries.setData(
          deltaDataRef.current as Array<{
            time: UTCTimestamp;
            value: number;
            color: string;
          }>,
        );
      }
    }

    // Replay accumulated price data into the new series (theme change
    // persistence + historical backfill). Identical path on first fetch and
    // on every rebuild. chartRef/seriesRef are already assigned above.
    seedSeriesFromBuffer(refs);

    // ----- Live price line (Bookmap-style axis highlight) -----
    const initialPrice = lastPriceRef.current ?? 0;
    const priceLine = series.createPriceLine({
      price: initialPrice,
      color: "#22c55e",
      lineWidth: 1,
      lineStyle: LineStyle.Dashed,
      lineVisible: initialPrice > 0,
      axisLabelVisible: true,
      axisLabelColor: "#22c55e",
      axisLabelTextColor: "#ffffff",
      title: "",
    });
    livepriceLineRef.current = priceLine;

    setChartReady((n) => n + 1);

    // ----- Visible range change → Zustand timeWindow (16ms debounced) -----
    let debounceTimer: ReturnType<typeof setTimeout> | null = null;

    // Hysteresis tolerance (in logical bars) to prevent snap-to-price flicker
    // as the chart auto-slides on new ticks. Only flip off when the user has
    // clearly scrolled back beyond this window.
    const AT_EDGE_TOLERANCE = 20;

    chart
      .timeScale()
      .subscribeVisibleLogicalRangeChange((range: LogicalRange | null) => {
        if (debounceTimer) clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
          if (range) {
            setTimeWindow(range.from as number);
          } else {
            setTimeWindow(null);
          }
        }, 16);

        // Track whether user is at the live edge with hysteresis:
        // ENTER live-edge when range.to >= dataLength - 2 (tight),
        // LEAVE live-edge only when range.to < dataLength - AT_EDGE_TOLERANCE (wide).
        const dataLength = priceDataRef.current.length;
        const prevAtEdge = isAtLiveEdgeRef.current;
        let atEdge: boolean;
        if (!range || dataLength === 0) {
          atEdge = true;
        } else if (prevAtEdge) {
          // Already at edge — only flip off if we've genuinely scrolled back
          atEdge = range.to >= dataLength - AT_EDGE_TOLERANCE;
        } else {
          // Not at edge — flip on only when right at the live bar
          atEdge = range.to >= dataLength - 2;
        }
        if (atEdge !== prevAtEdge) {
          isAtLiveEdgeRef.current = atEdge;
          setIsAtLiveEdge(atEdge);
        }

        // Dynamic rightOffset — keep the live-price line endpoint ≥5% of the
        // visible view away from the right price scale, at any zoom level.
        // Guarded by ≥2-bar delta so we don't re-apply identically.
        if (range && chartRef.current) {
          const visibleBars = Math.max(1, range.to - range.from);
          const desiredOffset = Math.max(
            MIN_RIGHT_OFFSET_BARS,
            Math.ceil(visibleBars * RIGHT_OFFSET_FRACTION),
          );
          if (Math.abs(desiredOffset - currentRightOffsetRef.current) >= 2) {
            currentRightOffsetRef.current = desiredOffset;
            chartRef.current
              .timeScale()
              .applyOptions({ rightOffset: desiredOffset });
          }
        }

        // Free-zoom detection: the user intentionally zoomed/scrolled.
        // Programmatic applyTimeframeRange sets programmaticRangeRef first
        // and is ignored here. Only flip into free mode when the user has
        // moved AWAY from the live edge and scrollLock is off.
        if (
          !programmaticRangeRef.current &&
          !scrollLockedRef.current &&
          !atEdge &&
          !isFreeZoomRef.current
        ) {
          isFreeZoomRef.current = true;
          setIsFreeZoom(true);
        }
      });

    // ----- Resize observer -----
    // `disposed` guard: on unmount/logout the container collapses and a late
    // resize callback can fire applyOptions against the just-removed chart
    // ("Object is disposed"). Set in cleanup before chart.remove() so any
    // queued callback no-ops.
    let disposed = false;
    const ro = new ResizeObserver(() => {
      if (disposed || !chartRef.current || !containerRef.current) return;
      const w = containerRef.current.clientWidth;
      const h = containerRef.current.clientHeight;
      // Skip collapse-to-zero (section switch / unmount): applying a 0x0 resize
      // makes lightweight-charts schedule an internal redraw that then fires
      // after chart.remove() -> uncaught "Object is disposed".
      if (w === 0 || h === 0) return;
      chartRef.current.applyOptions({ width: w, height: h });
    });
    ro.observe(el);

    return () => {
      disposed = true;
      ro.disconnect();
      if (debounceTimer) clearTimeout(debounceTimer);
      livepriceLineRef.current = null;
      chartRef.current = null;
      seriesRef.current = null;
      // Defer dispose one frame so any lightweight-charts internal redraw already
      // queued runs first on the live chart — a synchronous remove() lets that
      // queued redraw fire afterwards and throw an uncaught "Object is disposed".
      // rAF FIFO also means a theme/chartType rebuild removes the old chart
      // before the new one is built (queued earlier), so there is no overlap.
      // Dispose one frame later so any lightweight-charts internal redraw
      // already queued paints on the still-live chart first; a synchronous
      // remove lets that queued redraw fire post-dispose -> uncaught "Object is
      // disposed" on section unmount. (Chart-type switches no longer rebuild
      // the chart — they swap only the price series via swapPriceSeries — so the
      // only remaining callers of this teardown are section unmount and theme
      // change.)
      const dying = chart;
      requestAnimationFrame(() => dying.remove());
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [setIsFreeZoom, setTimeWindow, theme]);

  // Rebuild chart on mount AND theme change (NOT chartType — see the type-switch
  // effect below, which swaps only the price series). Defer via rAF so the
  // data-theme attribute is applied before we read CSS vars.
  useEffect(() => {
    let cleanup: (() => void) | undefined;
    const raf = requestAnimationFrame(() => {
      cleanup = buildChart();
    });
    return () => {
      cancelAnimationFrame(raf);
      cleanup?.();
    };
  }, [buildChart, theme]);

  // Chart-TYPE switch: swap ONLY the price series on the live chart (no full
  // rebuild → no chart.remove() → no uncaught "Object is disposed"). Skips the
  // first run — buildChart already created the correct series from chartTypeRef
  // on mount. ChartShell's useLayoutEffect updates chartTypeRef.current before
  // this passive effect runs, so createPriceSeries / seedSeriesFromBuffer read
  // the new type.
  const didMountTypeRef = useRef(false);
  useEffect(() => {
    if (!didMountTypeRef.current) {
      didMountTypeRef.current = true;
      return;
    }
    swapPriceSeries(refs, setChartReady);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [chartType]);
}
