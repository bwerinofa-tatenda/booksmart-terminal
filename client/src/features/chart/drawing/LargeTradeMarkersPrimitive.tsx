/**
 * LargeTradeMarkers as a v5 ISeriesPrimitive (Phase 6).
 *
 * Replaces the legacy `data-overlay` DOM-host overlay. It reuses the
 * `DrawingPrimitive` renderer machinery: each large trade is a `kind: "marker"`
 * drawable with a LOGICAL `(time, price)` anchor, so the chart re-projects and
 * redraws markers automatically on pan/zoom — no manual canvas / ResizeObserver
 * / rAF scaffold, and no `closest().querySelector('[data-overlay]')` coupling.
 *
 * Markers are filtered by the `threshold` store field and sized by sqrt-scaled
 * volume, exactly as the legacy overlay did. Tooltip hit-areas are registered
 * with the shared `CanvasTooltipManager`, re-projected on every viewport change.
 */
import { useCallback, useEffect, useRef } from "react";
import type { ReactNode } from "react";
import { useChartContext, CanvasTooltipManager } from "../chartContext";
import { useDataSource } from "@/contexts/DataSourceContext";
import { EventType } from "@/services/data-source/DataSource";
import { useStore } from "@/store/index.ts";
import { DrawingPrimitive } from "./DrawingPrimitive";
import { buildMarkerDrawables, type TradeMarker } from "./markerMath";

interface TradeEvent {
  instrument: string;
  exchange_timestamp: string;
  price: number;
  volume: number;
  side: "BUY" | "SELL";
  trade_id: string;
}

const HIT_AREA_ID = "large-trade-markers";
const HIT_RADIUS = 7;
const MAX_MARKERS = 500;

function formatTime(ts: number): string {
  const d = new Date(ts * 1000);
  const hh = String(d.getUTCHours()).padStart(2, "0");
  const mm = String(d.getUTCMinutes()).padStart(2, "0");
  const ss = String(d.getUTCSeconds()).padStart(2, "0");
  return `${hh}:${mm}:${ss}`;
}

function formatPrice(price: number): string {
  return price.toLocaleString("en-US", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

export default function LargeTradeMarkersPrimitive() {
  const { chartRef, seriesRef, chartReady, adjustTime } = useChartContext();
  const dataSource = useDataSource();
  const visibility = useStore((s) => s.visibility);
  const threshold = useStore((s) => s.threshold);
  const markerSizes = useStore((s) => s.markerSizes);

  const primitiveRef = useRef<DrawingPrimitive | null>(null);
  const markersRef = useRef<TradeMarker[]>([]);
  const tradeIdSetRef = useRef<Set<string>>(new Set());
  const latestMidRef = useRef<number | null>(null);

  // Rebuild + push drawables into the primitive, and refresh the tooltip
  // hit-areas (re-projected against current coordinates).
  const refresh = useCallback(() => {
    const primitive = primitiveRef.current;
    const chart = chartRef.current;
    const series = seriesRef.current;
    if (!primitive || !chart || !series) return;

    CanvasTooltipManager.clear(HIT_AREA_ID);

    if (!visibility.ltm) {
      primitive.setDrawables([]);
      return;
    }

    const bullish = getComputedStyle(document.documentElement)
      .getPropertyValue("--bullish")
      .trim();
    const bearish = getComputedStyle(document.documentElement)
      .getPropertyValue("--bearish")
      .trim();

    const drawables = buildMarkerDrawables(
      markersRef.current,
      threshold,
      markerSizes.ltmMin,
      markerSizes.ltmMax,
      bullish,
      bearish,
    );
    primitive.setDrawables(drawables);

    // Re-register tooltip hit-areas at current pixel coordinates.
    const hitAreas = [];
    for (const m of markersRef.current) {
      if (m.volume < threshold) continue;
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const x = chart.timeScale().timeToCoordinate(m.timestamp as any);
      const y = series.priceToCoordinate(m.price);
      if (x === null || y === null) continue;
      const px = x;
      const py = y;
      const markerCopy = m;
      hitAreas.push({
        priority: 1,
        id: HIT_AREA_ID,
        test: (hx: number, hy: number) => {
          const dx = hx - px;
          const dy = hy - py;
          return dx * dx + dy * dy <= HIT_RADIUS * HIT_RADIUS;
        },
        content: () => TradeMarkerTooltipContent(markerCopy),
      });
    }
    if (hitAreas.length > 0) CanvasTooltipManager.register(hitAreas);
  }, [chartRef, seriesRef, visibility, threshold, markerSizes]);

  // Attach the primitive to the series (and re-attach on chart rebuild).
  useEffect(() => {
    const series = seriesRef.current;
    if (!series) return;
    const primitive = new DrawingPrimitive();
    primitiveRef.current = primitive;
    series.attachPrimitive(primitive);
    refresh();

    // Keep tooltip hit-areas current as the user pans/zooms.
    const chart = chartRef.current;
    const onRange = () => refresh();
    chart?.timeScale().subscribeVisibleLogicalRangeChange(onRange);

    return () => {
      chart?.timeScale().unsubscribeVisibleLogicalRangeChange(onRange);
      try {
        series.detachPrimitive(primitive);
      } catch {
        /* series already removed on chart rebuild */
      }
      primitiveRef.current = null;
      CanvasTooltipManager.clear(HIT_AREA_ID);
    };
  }, [chartRef, seriesRef, chartReady, refresh]);

  // PRICE_TICK → track latest BBO midpoint (markers snap to the chart line).
  useEffect(() => {
    const unsub = dataSource.subscribe<{ price: number; timestamp: string }>(
      EventType.PRICE_TICK,
      (event) => {
        latestMidRef.current = event.price;
      },
    );
    return unsub;
  }, [dataSource]);

  // TRADE → accumulate markers (append-only, capped).
  useEffect(() => {
    const unsub = dataSource.subscribe<TradeEvent>(EventType.TRADE, (event) => {
      if (tradeIdSetRef.current.has(event.trade_id)) return;
      const rawSeconds = Math.floor(
        new Date(event.exchange_timestamp).getTime() / 1000,
      );
      const tsSeconds = adjustTime(rawSeconds);
      const markerPrice = latestMidRef.current ?? event.price;
      const marker: TradeMarker = {
        trade_id: event.trade_id,
        timestamp: tsSeconds,
        price: markerPrice,
        volume: event.volume,
        side: event.side,
      };
      tradeIdSetRef.current.add(event.trade_id);

      const updated = [...markersRef.current, marker];
      if (updated.length > MAX_MARKERS) {
        const removed = updated.slice(0, updated.length - MAX_MARKERS);
        for (const r of removed) tradeIdSetRef.current.delete(r.trade_id);
        markersRef.current = updated.slice(-MAX_MARKERS);
      } else {
        markersRef.current = updated;
      }
      refresh();
    });
    return unsub;
  }, [dataSource, adjustTime, refresh]);

  // Redraw when visibility / threshold / sizes change.
  useEffect(() => {
    refresh();
  }, [refresh]);

  return null;
}

function TradeMarkerTooltipContent(marker: TradeMarker): ReactNode {
  const sideColor = marker.side === "BUY" ? "var(--bullish)" : "var(--bearish)";
  return (
    <div style={{ fontSize: 12, lineHeight: 1.5 }}>
      <div style={{ fontWeight: 600, color: sideColor, marginBottom: 2 }}>
        {marker.side}
      </div>
      <div style={{ color: "var(--text-secondary)" }}>
        <span style={{ fontFamily: "'JetBrains Mono', monospace" }}>
          Size: {marker.volume.toLocaleString()}
        </span>
      </div>
      <div style={{ color: "var(--text-secondary)" }}>
        <span style={{ fontFamily: "'JetBrains Mono', monospace" }}>
          Price: {formatPrice(marker.price)}
        </span>
      </div>
      <div style={{ color: "var(--text-secondary)" }}>
        <span style={{ fontFamily: "'JetBrains Mono', monospace" }}>
          Time: {formatTime(marker.timestamp)}
        </span>
      </div>
    </div>
  );
}
