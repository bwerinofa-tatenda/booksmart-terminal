/**
 * Phase 5a — shared ref/state bundle for the chart hooks.
 *
 * The original `PriceChart.tsx` monolith kept every hot-path value in a closure
 * of `useRef`s shared between its create/feed/timeframe effects. To split that
 * monolith into `useChartInstance` / `usePriceFeed` / `useTimeframeView` WITHOUT
 * changing any behaviour, the exact same refs are created once in `ChartShell`
 * and passed verbatim into each hook through this bundle. No value here is
 * re-derived — this is a pure mechanical container so the ported code can read
 * the same `*.current` it always did.
 */
import type { RefObject, MutableRefObject } from "react";
import type {
  IChartApi,
  ISeriesApi,
  IPriceLine,
  SeriesType,
} from "lightweight-charts";
import type {
  ChartTimeframe,
  BottomOverlay,
  ChartType,
  BarPeriodSec,
} from "@/store/index.ts";

/** OHLC bar shape — identical to the monolith's internal type. */
export interface OHLCBar {
  time: number;
  open: number;
  high: number;
  low: number;
  close: number;
}

/** Per-second delta accumulation bucket — identical to the monolith's type. */
export interface DeltaBucket {
  time: number;
  buyVol: number;
  sellVol: number;
}

/**
 * The complete set of refs the monolith shared across its effects. Owned by
 * `ChartShell` (created once via `useRef`), threaded into every hook so the
 * ported logic keeps reading/writing the same instances.
 */
export interface ChartRefs {
  // Chart + series (also exposed on ChartContext for overlays).
  containerRef: RefObject<HTMLDivElement | null>;
  chartRef: RefObject<IChartApi | null>;
  seriesRef: RefObject<ISeriesApi<SeriesType> | null>;

  // Price backing buffer + last-emitted tracking.
  lastTimeRef: MutableRefObject<number>;
  lastPriceRef: MutableRefObject<number | null>;
  priceDataRef: MutableRefObject<Array<{ time: number; value: number }>>;

  // Live price line (axis highlight).
  livepriceLineRef: MutableRefObject<IPriceLine | null>;

  // Bottom sub-chart series + backing buffers.
  volumeSeriesRef: MutableRefObject<ISeriesApi<SeriesType> | null>;
  deltaSeriesRef: MutableRefObject<ISeriesApi<SeriesType> | null>;
  volumeDataRef: MutableRefObject<
    Array<{ time: number; value: number; color: string }>
  >;
  deltaDataRef: MutableRefObject<
    Array<{ time: number; value: number; color: string }>
  >;
  deltaBucketRef: MutableRefObject<DeltaBucket | null>;

  // Bar (OHLC) aggregation state.
  barBucketRef: MutableRefObject<OHLCBar | null>;
  barDataRef: MutableRefObject<OHLCBar[]>;

  // Real historical OHLC bars from get_bars (ascending, local-shifted). Used to
  // render genuine candles/bars for the backfilled range instead of the flat
  // one-close-tick-per-bar approximation that priceDataRef holds.
  historyBarsRef: MutableRefObject<OHLCBar[]>;

  // Live-edge / free-zoom / range bookkeeping.
  isAtLiveEdgeRef: MutableRefObject<boolean>;
  isFreeZoomRef: MutableRefObject<boolean>;
  scrollLockedRef: MutableRefObject<boolean>;
  programmaticRangeRef: MutableRefObject<boolean>;
  currentRightOffsetRef: MutableRefObject<number>;
  rangeThrottleRef: MutableRefObject<ReturnType<typeof setTimeout> | null>;

  // BBO priority + watchdog.
  hasBboRef: MutableRefObject<boolean>;
  bboWatchdogRef: MutableRefObject<ReturnType<typeof setTimeout> | null>;

  // Store-mirror refs (read on the hot path without re-subscribing effects).
  chartTypeRef: MutableRefObject<ChartType>;
  barPeriodSecRef: MutableRefObject<BarPeriodSec>;
  chartTimeframeRef: MutableRefObject<ChartTimeframe>;
  bottomOverlayRef: MutableRefObject<BottomOverlay>;
}
