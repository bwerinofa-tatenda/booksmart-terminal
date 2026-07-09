/**
 * Bookmap bars — canvas overlay (Phase 6, replaces the legacy LiquidityHeatmap).
 *
 * Renders from the LATEST DEPTH_SNAPSHOT only (the backend depth path is now
 * latest-only), so there is no time-history smear — one axis-pinned horizontal
 * bar per resting level. Bar width ∝ (bs + as), percentile-normalized so a
 * single wall doesn't flatten the rest. Bids sit below the mid, asks above.
 *
 * REUSES `DepthRingBuffer` (capacity 1 — latest snapshot) and `colorRamp` for
 * theme-aware bar coloring, and the shared `useCanvasOverlay` host scaffold.
 */
import { useCallback, useEffect, useRef } from "react";
import { useChartContext } from "../chartContext";
import { useDataSource } from "@/contexts/DataSourceContext";
import { EventType } from "@/services/data-source/DataSource";
import { useStore } from "@/store/index.ts";
import type { DepthSnapshotEvent, DepthLevel } from "@/types/events";
import { DepthRingBuffer } from "@/components/charts/overlays/DepthRingBuffer";
import { lerpColor, resolveColorStops } from "@/components/charts/overlays/colorRamp";
import { buildBookmapBars } from "./bookmapMath";
import { useCanvasOverlay } from "./useCanvasOverlay";

/** Max fraction of the plot width the widest (saturated) bar occupies. */
const MAX_BAR_FRACTION = 0.28;

export default function BookmapDepthBars() {
  const { chartRef, seriesRef, containerRef, chartReady } = useChartContext();
  const dataSource = useDataSource();
  const rightGutter = useStore((s) => s.rightGutter);
  const bookmapPercentile = useStore((s) => s.bookmapPercentile);
  const theme = useStore((s) => s.theme);

  const enabled = rightGutter === "bookmap";

  // Capacity-1 ring → latest snapshot only (reuses the buffer verbatim).
  const ringRef = useRef<DepthRingBuffer>(new DepthRingBuffer(1));

  const draw = useCallback((a: {
    ctx: CanvasRenderingContext2D;
    plotWidth: number;
    cssWidth: number;
    cssHeight: number;
  }) => {
    const { ctx, plotWidth, cssWidth } = a;
    const series = seriesRef.current;
    if (!series) return;

    // Read the single latest slot out of the ring.
    let mid: number | null = null;
    const levels: DepthLevel[] = [];
    ringRef.current.forEachVisible((_t, m, base, count) => {
      mid = Number.isNaN(m) ? null : m;
      for (let i = 0; i < count; i++) {
        levels.push(ringRef.current.readLevel(base, i));
      }
      return false; // capacity-1, but stop after the first regardless
    });
    if (levels.length === 0) return;

    const bars = buildBookmapBars(mid, levels, bookmapPercentile);
    if (bars.length === 0) return;

    const stops = resolveColorStops("bookmap", theme === "light" ? "light" : "dark");
    const maxBarPx = cssWidth * MAX_BAR_FRACTION;
    const rightEdge = plotWidth;

    for (const bar of bars) {
      const y = series.priceToCoordinate(bar.price);
      if (y === null) continue;
      const widthPx = bar.width * maxBarPx;
      if (widthPx <= 0) continue;

      const [r, g, b, a] = lerpColor(stops, bar.width);
      ctx.save();
      ctx.fillStyle = `rgba(${r},${g},${b},${a})`;
      // Slight side tint so bid/ask are distinguishable beyond position.
      ctx.globalAlpha = bar.side === "bid" ? 0.85 : 0.7;
      ctx.fillRect(rightEdge - widthPx, y - 1.5, widthPx, 3);
      ctx.restore();
    }
  }, [seriesRef, bookmapPercentile, theme]);

  const scheduleRedraw = useCanvasOverlay({
    chartRef,
    containerRef,
    chartReady,
    enabled,
    draw,
  });

  // DEPTH_SNAPSHOT → keep only the latest (capacity-1 ring overwrites).
  useEffect(() => {
    const unsub = dataSource.subscribe<DepthSnapshotEvent>(
      EventType.DEPTH_SNAPSHOT,
      (event) => {
        ringRef.current.push(event.t, event.mid, event.levels);
        if (enabled) scheduleRedraw();
      },
    );
    return unsub;
  }, [dataSource, enabled, scheduleRedraw]);

  // Repaint on theme / percentile change while enabled.
  useEffect(() => {
    if (enabled) scheduleRedraw();
  }, [theme, bookmapPercentile, enabled, scheduleRedraw]);

  return null;
}
