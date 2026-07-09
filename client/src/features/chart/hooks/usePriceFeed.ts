/**
 * Phase 5a — `usePriceFeed`
 *
 * VERBATIM extraction of the price-feed logic from `PriceChart.tsx`:
 *   - `updateBarFromTick` (OHLC bar extend/rollover)
 *   - the barPeriodSec re-aggregation effect
 *   - the TRADE subscription (volume bars, delta bucket, BBO-priority gate,
 *     monotonic-time dedup, 200k backing buffer, live-edge slide)
 *   - the PRICE_TICK subscription (BBO mid-price primary source + 5s watchdog
 *     that falls back to TRADE when BBO goes silent)
 *   - the bottomOverlay destroy/recreate effect
 *
 * Nothing in the math/control-flow is changed. The only mechanical change is
 * that refs/store-values arrive as arguments (from `ChartShell`) instead of
 * being closure-local, and the shared `MAX_PRICE_POINTS` / `applyTimeframeRange`
 * / `aggregateTicksToBars` come from `useChartInstance`.
 */
import { useCallback, useEffect } from "react";
import { HistogramSeries, type UTCTimestamp } from "lightweight-charts";
import {
  TIMEFRAME_SECONDS,
  type BottomOverlay,
  type BarPeriodSec,
} from "@/store/index.ts";
import { useDataSource } from "@/contexts/DataSourceContext";
import { EventType } from "@/services/data-source/DataSource";
import { timeToLocal } from "@/components/charts/timeUtils";
import type { ChartRefs, OHLCBar } from "../chartRefs.ts";
import {
  applyTimeframeRange,
  isOHLCMode,
  seedSeriesFromBuffer,
  MAX_PRICE_POINTS,
} from "./useChartInstance.ts";

// ---------------------------------------------------------------------------
// TradeEvent shape (VERBATIM from PriceChart.tsx)
// ---------------------------------------------------------------------------

interface TradeEvent {
  instrument: string;
  exchange_timestamp: string; // ISO 8601
  price: number;
  volume: number;
  side: "BUY" | "SELL";
  trade_id: string;
}

function getCssVar(name: string): string {
  return getComputedStyle(document.documentElement)
    .getPropertyValue(name)
    .trim();
}

interface UsePriceFeedArgs {
  refs: ChartRefs;
  chartType: string;
  barPeriodSec: BarPeriodSec;
  chartReady: number;
  bottomOverlay: BottomOverlay;
}

export function usePriceFeed({
  refs,
  chartType,
  barPeriodSec,
  chartReady,
  bottomOverlay,
}: UsePriceFeedArgs): void {
  const {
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
    isAtLiveEdgeRef,
    isFreeZoomRef,
    scrollLockedRef,
    programmaticRangeRef,
    rangeThrottleRef,
    hasBboRef,
    bboWatchdogRef,
    chartTypeRef,
    barPeriodSecRef,
    chartTimeframeRef,
    bottomOverlayRef,
  } = refs;

  const dataSource = useDataSource();

  // -----------------------------------------------------------------------
  // OHLC bar update from a single tick — Phase 2 (VERBATIM)
  // -----------------------------------------------------------------------
  const updateBarFromTick = useCallback(
    (tickTime: number, tickPrice: number) => {
      const series = seriesRef.current;
      if (!series) return;
      const period = barPeriodSecRef.current;
      if (period <= 0) return;
      const bucketTime = Math.floor(tickTime / period) * period;
      const bucket = barBucketRef.current;

      if (!bucket || bucket.time !== bucketTime) {
        // Finalize previous bar into the backing buffer
        if (bucket) {
          barDataRef.current.push(bucket);
          if (barDataRef.current.length > MAX_PRICE_POINTS) {
            barDataRef.current = barDataRef.current.slice(-MAX_PRICE_POINTS);
          }
        }
        // Start a fresh bar for the new period
        const newBar: OHLCBar = {
          time: bucketTime,
          open: tickPrice,
          high: tickPrice,
          low: tickPrice,
          close: tickPrice,
        };
        barBucketRef.current = newBar;
        series.update({
          time: bucketTime as UTCTimestamp,
          open: newBar.open,
          high: newBar.high,
          low: newBar.low,
          close: newBar.close,
        });
      } else {
        if (tickPrice > bucket.high) bucket.high = tickPrice;
        if (tickPrice < bucket.low) bucket.low = tickPrice;
        bucket.close = tickPrice;
        series.update({
          time: bucket.time as UTCTimestamp,
          open: bucket.open,
          high: bucket.high,
          low: bucket.low,
          close: bucket.close,
        });
      }
    },
    [barPeriodSecRef, seriesRef, barBucketRef, barDataRef],
  );

  // -----------------------------------------------------------------------
  // React to barPeriodSec changes — re-aggregate ticks, re-seed bar series
  // (no full chart rebuild needed; only the data).
  //
  // This effect also re-fires on chartType / chartReady (the chart-type-switch
  // swap bumps chartReady). It MUST be history-aware: route through the shared
  // `seedSeriesFromBuffer`, which rebuilds genuine OHLC bars from
  // `historyBarsRef` (re-bucketed to the active period) merged with the live
  // ticks — instead of `aggregateTicksToBars(priceDataRef.current,…)`, which
  // produces flat one-close-tick bars and would clobber the genuine candles the
  // swap's own seed just rendered. `seedSeriesFromBuffer` reads
  // `barPeriodSecRef.current` (kept in sync by ChartShell's useLayoutEffect,
  // which runs before this passive effect), sets barDataRef / barBucketRef, and
  // re-applies the viewing timeframe range. Wrap it in programmaticRangeRef so
  // its range change doesn't trip free-zoom detection.
  // -----------------------------------------------------------------------
  useEffect(() => {
    if (!isOHLCMode(chartType)) return;
    const chart = chartRef.current;
    const series = seriesRef.current;
    if (!chart || !series) return;
    programmaticRangeRef.current = true;
    seedSeriesFromBuffer(refs);
    programmaticRangeRef.current = false;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [barPeriodSec, chartType, chartReady]);

  // -----------------------------------------------------------------------
  // Subscribe to TRADE events → feed the price line (fallback when no BBO)
  // (VERBATIM)
  // -----------------------------------------------------------------------
  useEffect(() => {
    const unsub = dataSource.subscribe<TradeEvent>(EventType.TRADE, (event) => {
      const rawTime = Math.floor(
        new Date(event.exchange_timestamp).getTime() / 1000,
      );
      const tradeTime = timeToLocal(rawTime);

      // ------------------------------------------------------------------
      // Volume bars (Phase 5) — feed regardless of BBO state
      // ------------------------------------------------------------------
      if (volumeSeriesRef.current && bottomOverlayRef.current === "volume") {
        const volTime =
          tradeTime <= lastTimeRef.current ? lastTimeRef.current : tradeTime;
        const color =
          event.side === "BUY"
            ? getCssVar("--bullish")
            : getCssVar("--bearish");
        const volPoint = { time: volTime, value: event.volume, color };
        volumeSeriesRef.current.update({
          time: volTime as UTCTimestamp,
          value: event.volume,
          color,
        });
        const vbuf = volumeDataRef.current;
        vbuf.push(volPoint);
        if (vbuf.length > MAX_PRICE_POINTS) {
          volumeDataRef.current = vbuf.slice(-MAX_PRICE_POINTS);
        }
      }

      // ------------------------------------------------------------------
      // Delta bars (Phase 6) — accumulate per-second bucket
      // ------------------------------------------------------------------
      if (bottomOverlayRef.current === "delta") {
        const bucketTime =
          tradeTime <= lastTimeRef.current ? lastTimeRef.current : tradeTime;
        const bucket = deltaBucketRef.current;
        if (!bucket || bucket.time !== bucketTime) {
          // Flush the completed bucket
          if (bucket && deltaSeriesRef.current) {
            const delta = bucket.buyVol - bucket.sellVol;
            const color =
              delta >= 0 ? getCssVar("--bullish") : getCssVar("--bearish");
            const dPoint = { time: bucket.time, value: delta, color };
            deltaSeriesRef.current.update({
              time: bucket.time as UTCTimestamp,
              value: delta,
              color,
            });
            const dbuf = deltaDataRef.current;
            dbuf.push(dPoint);
            if (dbuf.length > MAX_PRICE_POINTS) {
              deltaDataRef.current = dbuf.slice(-MAX_PRICE_POINTS);
            }
          }
          deltaBucketRef.current = { time: bucketTime, buyVol: 0, sellVol: 0 };
        }
        if (event.side === "BUY") {
          deltaBucketRef.current!.buyVol += event.volume;
        } else {
          deltaBucketRef.current!.sellVol += event.volume;
        }
      }

      // ------------------------------------------------------------------
      // Price line — skipped when BBO is active (PRICE_TICK drives it)
      // ------------------------------------------------------------------
      // When BBO feed is active, PRICE_TICK drives the chart line.
      if (hasBboRef.current) return;

      const series = seriesRef.current;
      if (!series) return;

      let time = tradeTime;

      // LWC requires strictly monotonically increasing time values
      if (time <= lastTimeRef.current) {
        // Same price at same (or earlier) time → skip (dedup)
        if (
          lastPriceRef.current !== null &&
          event.price === lastPriceRef.current
        ) {
          return;
        }
        time = lastTimeRef.current + 1;
      }

      lastTimeRef.current = time;
      lastPriceRef.current = event.price;

      const point = { time, value: event.price };
      if (isOHLCMode(chartTypeRef.current)) {
        updateBarFromTick(time, event.price);
      } else {
        series.update({ time: time as UTCTimestamp, value: event.price });
      }

      // Update live price axis label
      if (livepriceLineRef.current) {
        livepriceLineRef.current.applyOptions({
          price: event.price,
          lineVisible: true,
        });
      }

      // Store in backing buffer so data survives chart rebuild (theme change)
      const buf = priceDataRef.current;
      buf.push(point);
      if (buf.length > MAX_PRICE_POINTS) {
        priceDataRef.current = buf.slice(-MAX_PRICE_POINTS);
      }

      // Slide the visible window forward when at the live edge (throttled 500ms).
      // Free-zoom mode freezes the view regardless of live-edge state.
      if (
        !isFreeZoomRef.current &&
        (isAtLiveEdgeRef.current || scrollLockedRef.current) &&
        chartRef.current &&
        !rangeThrottleRef.current
      ) {
        const chart = chartRef.current;
        const seconds =
          TIMEFRAME_SECONDS[
            chartTimeframeRef.current as import("@/store/index.ts").ChartTimeframe
          ];
        programmaticRangeRef.current = true;
        applyTimeframeRange(chart, seconds, time);
        programmaticRangeRef.current = false;
        rangeThrottleRef.current = setTimeout(() => {
          rangeThrottleRef.current = null;
        }, 500);
      }
    });

    return unsub;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [dataSource, updateBarFromTick]);

  // -----------------------------------------------------------------------
  // Subscribe to PRICE_TICK events → BBO mid-price (primary price source)
  // (VERBATIM)
  // -----------------------------------------------------------------------
  useEffect(() => {
    const unsub = dataSource.subscribe<{ price: number; timestamp: string }>(
      EventType.PRICE_TICK,
      (event) => {
        // Mark BBO as active; reset watchdog so fallback doesn't trigger
        hasBboRef.current = true;
        if (bboWatchdogRef.current) clearTimeout(bboWatchdogRef.current);
        bboWatchdogRef.current = setTimeout(() => {
          // If no PRICE_TICK for 5 seconds, allow TRADE events to drive chart again
          hasBboRef.current = false;
        }, 5000);

        const series = seriesRef.current;
        if (!series) return;

        let time = timeToLocal(
          Math.floor(new Date(event.timestamp).getTime() / 1000),
        );

        if (time <= lastTimeRef.current) {
          if (
            lastPriceRef.current !== null &&
            event.price === lastPriceRef.current
          ) {
            return;
          }
          time = lastTimeRef.current + 1;
        }

        lastTimeRef.current = time;
        lastPriceRef.current = event.price;

        const point = { time, value: event.price };
        if (isOHLCMode(chartTypeRef.current)) {
          updateBarFromTick(time, event.price);
        } else {
          series.update({ time: time as UTCTimestamp, value: event.price });
        }

        // Update live price axis label
        if (livepriceLineRef.current) {
          livepriceLineRef.current.applyOptions({
            price: event.price,
            lineVisible: true,
          });
        }

        const buf = priceDataRef.current;
        buf.push(point);
        if (buf.length > MAX_PRICE_POINTS) {
          priceDataRef.current = buf.slice(-MAX_PRICE_POINTS);
        }

        // Slide the visible window forward when at the live edge (throttled 500ms).
        // Free-zoom mode freezes the view regardless of live-edge state.
        if (
          !isFreeZoomRef.current &&
          (isAtLiveEdgeRef.current || scrollLockedRef.current) &&
          chartRef.current &&
          !rangeThrottleRef.current
        ) {
          const chart = chartRef.current;
          const seconds =
            TIMEFRAME_SECONDS[
              chartTimeframeRef.current as import("@/store/index.ts").ChartTimeframe
            ];
          programmaticRangeRef.current = true;
          applyTimeframeRange(chart, seconds, time);
          programmaticRangeRef.current = false;
          rangeThrottleRef.current = setTimeout(() => {
            rangeThrottleRef.current = null;
          }, 500);
        }
      },
    );

    return () => {
      unsub();
      if (bboWatchdogRef.current) clearTimeout(bboWatchdogRef.current);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [dataSource, updateBarFromTick]);

  // -----------------------------------------------------------------------
  // React to bottomOverlay changes — destroy/recreate histogram series
  // (VERBATIM)
  // -----------------------------------------------------------------------
  useEffect(() => {
    const chart = chartRef.current;
    if (!chart) return;

    // Remove existing histogram series
    if (volumeSeriesRef.current) {
      chart.removeSeries(volumeSeriesRef.current);
      volumeSeriesRef.current = null;
    }
    if (deltaSeriesRef.current) {
      chart.removeSeries(deltaSeriesRef.current);
      deltaSeriesRef.current = null;
    }

    // Clear delta bucket accumulator when leaving delta mode
    if (bottomOverlay !== "delta") {
      deltaBucketRef.current = null;
    }

    if (bottomOverlay === "volume") {
      const volSeries = chart.addSeries(HistogramSeries, {
        priceFormat: { type: "volume" },
        priceScaleId: "volume",
      });
      chart.priceScale("volume").applyOptions({
        scaleMargins: { top: 0.8, bottom: 0 },
      });
      if (volumeDataRef.current.length > 0) {
        volSeries.setData(
          volumeDataRef.current as Array<{
            time: UTCTimestamp;
            value: number;
            color: string;
          }>,
        );
      }
      volumeSeriesRef.current = volSeries;
    } else if (bottomOverlay === "delta") {
      const dSeries = chart.addSeries(HistogramSeries, {
        priceFormat: { type: "price" },
        priceScaleId: "delta",
      });
      chart.priceScale("delta").applyOptions({
        scaleMargins: { top: 0.8, bottom: 0 },
      });
      if (deltaDataRef.current.length > 0) {
        dSeries.setData(
          deltaDataRef.current as Array<{
            time: UTCTimestamp;
            value: number;
            color: string;
          }>,
        );
      }
      deltaSeriesRef.current = dSeries;
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [bottomOverlay, chartReady]);
}
