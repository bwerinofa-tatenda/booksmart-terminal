/**
 * `useHistoryBackfill` — request PAST minute bars on mount and seed the chart.
 *
 * Fetches `get_bars` once on mount, converts each bar to one `{time,value}`
 * tick (close price), local-shifts it via `timeToLocal` to match the live feed,
 * forces strictly-increasing time, PREPENDS into the 200k backing buffer (so the
 * data survives theme/chartType rebuilds AND scroll-back works), seeds
 * `lastTimeRef` so the first live tick sorts after history, then seeds the
 * current series via the shared `seedSeriesFromBuffer` (the identical path used
 * on every rebuild).
 *
 * Mirrors the proven BriefsLab hydrate-on-mount pattern: one effect, a
 * `cancelled` guard, `.then`/`.catch`.
 */
import { useEffect } from "react";
import { useDataSource } from "@/contexts/DataSourceContext";
import { useStore } from "@/store";
import { timeToLocal } from "@/components/charts/timeUtils";
import { MAX_PRICE_POINTS, seedSeriesFromBuffer } from "./useChartInstance";
import type { ChartRefs } from "../chartRefs";

const HISTORY_BAR_LIMIT = 1500; // ~25h of 1-min bars

interface BarWire {
  time: number;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

interface GetBarsReply {
  instrument: string;
  bars: BarWire[];
}

export function useHistoryBackfill(
  refs: ChartRefs,
  onInstrumentResolved?: (instrument: string) => void,
): void {
  const dataSource = useDataSource();
  const connectionStatus = useStore((s) => s.connectionStatus);

  useEffect(() => {
    // Gate on a live connection. The chart is the default landing section, so
    // this hook mounts while the WS socket is still CONNECTING; a request sent
    // before OPEN is dropped by the worker and would otherwise wait out the
    // 15s request timeout with no retry. Likewise in mock mode the request
    // handlers are only registered once the MockGate effect runs. Keying the
    // effect on `connectionStatus` re-fires it the moment the source is ready.
    if (connectionStatus !== "connected") return;
    let cancelled = false;
    dataSource
      .request<GetBarsReply>("get_bars", {
        root: "GC",
        limit: HISTORY_BAR_LIMIT,
      })
      .then((res) => {
        if (
          cancelled ||
          !res ||
          !Array.isArray(res.bars) ||
          res.bars.length === 0
        ) {
          return;
        }
        const { lastTimeRef, priceDataRef, historyBarsRef } = refs;

        // One close-tick per bar (line mode) PLUS the full OHLC bar (bar/candle
        // mode), both local-shifted and forced strictly-increasing on time.
        const ticks: Array<{ time: number; value: number }> = [];
        const histBars: Array<{
          time: number;
          open: number;
          high: number;
          low: number;
          close: number;
        }> = [];
        let prev = -Infinity;
        for (const b of res.bars) {
          let t = timeToLocal(b.time);
          if (t <= prev) t = prev + 1;
          prev = t;
          ticks.push({ time: t, value: b.close });
          histBars.push({
            time: t,
            open: b.open,
            high: b.high,
            low: b.low,
            close: b.close,
          });
        }
        historyBarsRef.current = histBars;

        // PREPEND (history is older than any live point already buffered). Drop
        // overlap with the live buffer, then clamp from the FRONT (oldest) so
        // the most recent points survive.
        const live = priceDataRef.current;
        const firstLive = live.length ? live[0].time : Infinity;
        const merged = [...ticks.filter((p) => p.time < firstLive), ...live];
        priceDataRef.current =
          merged.length > MAX_PRICE_POINTS
            ? merged.slice(-MAX_PRICE_POINTS)
            : merged;

        // Seed lastTimeRef so the first live tick is strictly greater.
        const lastHist = ticks[ticks.length - 1].time;
        if (lastTimeRef.current < lastHist) lastTimeRef.current = lastHist;

        if (res.instrument) onInstrumentResolved?.(res.instrument);

        // Seed the (already-built) series now; rebuilds re-seed via buildChart.
        seedSeriesFromBuffer(refs);
      })
      .catch((err) => {
        console.error("[chart] get_bars failed:", err);
      });
    return () => {
      cancelled = true;
    };
    // Re-runs when the connection becomes ready; the buffer-based seed is
    // rebuild-safe so chartReady is not a dependency. `onInstrumentResolved`
    // is a stable callback from ChartShell and is intentionally omitted.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [dataSource, connectionStatus]);
}
