/**
 * Volume Profile — canvas overlay (Phase 6).
 *
 * Subscribes to TRADE, bins by price (Math.round(price / binSize), binSize =
 * GC tick × the config multiple), and draws RIGHT-AXIS horizontal bars with the
 * POC + VAH/VAL (70% value area). Bars are net-delta two-tone (buy vs sell
 * within each bin). The profile is a SESSION profile labeled "live, since
 * connect" — there is no historical backfill.
 *
 * Session reset mirrors the backend DeltaTracker: the accumulator clears on a
 * killzone transition (KILLZONE_ACTIVATED) and on the UTC-day rollover (the CME
 * 23:00 UTC reset boundary), so bins never carry across sessions.
 *
 * Per-bin `CanvasTooltipManager` hit-areas report buy/sell/total at that price.
 */
import { useCallback, useEffect, useMemo, useRef } from "react";
import type { ReactNode } from "react";
import { useChartContext, CanvasTooltipManager } from "../chartContext";
import { useDataSource } from "@/contexts/DataSourceContext";
import { EventType } from "@/services/data-source/DataSource";
import { useStore, GC_TICK_SIZE } from "@/store/index.ts";
import {
  VolumeProfileAccumulator,
  utcSessionDay,
  type VolumeProfileResult,
  type VPBin,
} from "./volumeProfileMath";
import { useCanvasOverlay } from "./useCanvasOverlay";

interface TradeEvent {
  exchange_timestamp: string;
  price: number;
  volume: number;
  side: "BUY" | "SELL";
  trade_id: string;
}

const HIT_AREA_ID = "volume-profile";
/** Max fraction of the plot width a (the widest) bar may occupy. */
const MAX_BAR_FRACTION = 0.28;

export default function VolumeProfile() {
  const { chartRef, seriesRef, containerRef, chartReady } = useChartContext();
  const dataSource = useDataSource();
  const rightGutter = useStore((s) => s.rightGutter);
  const vpBinMultiple = useStore((s) => s.vpBinMultiple);

  const enabled = rightGutter === "vp";

  const binSize = useMemo(
    () => GC_TICK_SIZE * Math.max(1, vpBinMultiple),
    [vpBinMultiple],
  );

  const accRef = useRef<VolumeProfileAccumulator>(
    new VolumeProfileAccumulator(binSize),
  );
  const resultRef = useRef<VolumeProfileResult | null>(null);
  // Sentinel -1 → "no session seen yet"; the first trade seeds the real day so
  // we avoid an impure `Date.now()` call during render.
  const sessionDayRef = useRef<number>(-1);

  // Rebuild the accumulator when the bin size changes (keeps bins consistent).
  useEffect(() => {
    accRef.current = new VolumeProfileAccumulator(binSize);
    resultRef.current = null;
  }, [binSize]);

  const draw = useCallback((a: {
    ctx: CanvasRenderingContext2D;
    plotWidth: number;
    cssWidth: number;
    cssHeight: number;
  }) => {
    const { ctx, plotWidth, cssWidth } = a;
    CanvasTooltipManager.clear(HIT_AREA_ID);
    const series = seriesRef.current;
    if (!series) return;

    const result = accRef.current.compute();
    resultRef.current = result;
    if (result.bins.length === 0 || result.maxBinVolume <= 0) {
      drawLabel(ctx, plotWidth);
      return;
    }

    const bullish = cssVar("--bullish");
    const bearish = cssVar("--bearish");
    const maxBarPx = cssWidth * MAX_BAR_FRACTION;
    // Bars are pinned to the RIGHT axis: they grow leftward from the plot's
    // right edge (the right price scale starts at `plotWidth`).
    const rightEdge = plotWidth;

    // Bar height: derive from the price-coordinate gap of one bin.
    const binSizePx = estimateBinHeightPx(series, result.bins, binSize);
    const barHeight = Math.max(1, binSizePx * 0.85);

    const hitAreas = [];
    for (const bin of result.bins) {
      const y = series.priceToCoordinate(bin.price);
      if (y === null) continue;
      const total = bin.buyVolume + bin.sellVolume;
      const widthPx = (total / result.maxBinVolume) * maxBarPx;
      if (widthPx <= 0) continue;

      // Two-tone net-delta: buy portion + sell portion of the bar.
      const buyFrac = total > 0 ? bin.buyVolume / total : 0;
      const buyPx = widthPx * buyFrac;
      const sellPx = widthPx - buyPx;
      const top = y - barHeight / 2;

      ctx.save();
      ctx.globalAlpha = 0.7;
      // Sell segment (outer/left), then buy segment (inner/right toward axis).
      const sellLeft = rightEdge - widthPx;
      ctx.fillStyle = bearish;
      ctx.fillRect(sellLeft, top, sellPx, barHeight);
      ctx.fillStyle = bullish;
      ctx.fillRect(sellLeft + sellPx, top, buyPx, barHeight);
      ctx.restore();

      // POC outline.
      if (bin.index === result.pocIndex) {
        ctx.save();
        ctx.strokeStyle = cssVar("--accent-primary");
        ctx.lineWidth = 1.5;
        ctx.strokeRect(rightEdge - widthPx, top, widthPx, barHeight);
        ctx.restore();
      }

      const binCopy = bin;
      const areaTop = top;
      const areaLeft = rightEdge - widthPx;
      hitAreas.push({
        priority: 3,
        id: HIT_AREA_ID,
        test: (hx: number, hy: number) =>
          hx >= areaLeft &&
          hx <= rightEdge &&
          hy >= areaTop &&
          hy <= areaTop + barHeight,
        content: () => VPBinTooltip(binCopy),
      });
    }

    // VAH / VAL guide lines.
    drawValueAreaLines(ctx, series, result, rightEdge, maxBarPx);
    drawLabel(ctx, plotWidth);

    if (hitAreas.length > 0) CanvasTooltipManager.register(hitAreas);
  }, [seriesRef, binSize]);

  const scheduleRedraw = useCanvasOverlay({
    chartRef,
    containerRef,
    chartReady,
    enabled,
    draw,
  });

  // TRADE subscription → bin + session reset on UTC-day rollover.
  useEffect(() => {
    const unsub = dataSource.subscribe<TradeEvent>(EventType.TRADE, (event) => {
      const ms = new Date(event.exchange_timestamp).getTime();
      const day = utcSessionDay(Number.isFinite(ms) ? ms : 0);
      if (sessionDayRef.current === -1) {
        // First trade of the connection — seed the session day, no reset.
        sessionDayRef.current = day;
      } else if (day !== sessionDayRef.current) {
        sessionDayRef.current = day;
        accRef.current.reset();
      }
      accRef.current.add(event.price, event.volume, event.side);
      if (enabled) scheduleRedraw();
    });
    return unsub;
  }, [dataSource, enabled, scheduleRedraw]);

  // Killzone transition → session reset (mirrors DeltaTracker killzone reset).
  useEffect(() => {
    const unsub = dataSource.subscribe(EventType.KILLZONE_ACTIVATED, () => {
      accRef.current.reset();
      if (enabled) scheduleRedraw();
    });
    return unsub;
  }, [dataSource, enabled, scheduleRedraw]);

  return null;
}

function estimateBinHeightPx(
  series: { priceToCoordinate: (p: number) => number | null },
  bins: VPBin[],
  binSize: number,
): number {
  // Use the POC bin price and one bin above to estimate pixel height per bin.
  const ref = bins[Math.floor(bins.length / 2)];
  const y0 = series.priceToCoordinate(ref.price);
  const y1 = series.priceToCoordinate(ref.price + binSize);
  if (y0 === null || y1 === null) return 2;
  const h = Math.abs(y0 - y1);
  return h > 0 ? h : 2;
}

function drawValueAreaLines(
  ctx: CanvasRenderingContext2D,
  series: { priceToCoordinate: (p: number) => number | null },
  result: VolumeProfileResult,
  rightEdge: number,
  maxBarPx: number,
): void {
  const left = rightEdge - maxBarPx;
  for (const price of [result.vah, result.val]) {
    if (price === null) continue;
    const y = series.priceToCoordinate(price);
    if (y === null) continue;
    ctx.save();
    ctx.strokeStyle = cssVar("--text-secondary");
    ctx.globalAlpha = 0.5;
    ctx.setLineDash([3, 3]);
    ctx.beginPath();
    ctx.moveTo(left, y);
    ctx.lineTo(rightEdge, y);
    ctx.stroke();
    ctx.restore();
  }
}

function drawLabel(ctx: CanvasRenderingContext2D, plotWidth: number): void {
  ctx.save();
  ctx.fillStyle = cssVar("--text-tertiary");
  ctx.font = "10px 'JetBrains Mono', monospace";
  ctx.textAlign = "right";
  ctx.textBaseline = "top";
  ctx.fillText("VP · live, since connect", plotWidth - 6, 6);
  ctx.restore();
}

function cssVar(name: string): string {
  return getComputedStyle(document.documentElement)
    .getPropertyValue(name)
    .trim();
}

function VPBinTooltip(bin: VPBin): ReactNode {
  const total = bin.buyVolume + bin.sellVolume;
  return (
    <div style={{ fontSize: 12, lineHeight: 1.5 }}>
      <div style={{ fontWeight: 600, marginBottom: 2 }}>
        {bin.price.toLocaleString("en-US", { minimumFractionDigits: 2 })}
      </div>
      <div style={{ color: "var(--bullish)", fontFamily: "monospace" }}>
        Buy: {bin.buyVolume.toLocaleString()}
      </div>
      <div style={{ color: "var(--bearish)", fontFamily: "monospace" }}>
        Sell: {bin.sellVolume.toLocaleString()}
      </div>
      <div style={{ color: "var(--text-secondary)", fontFamily: "monospace" }}>
        Total: {total.toLocaleString()}
      </div>
    </div>
  );
}
