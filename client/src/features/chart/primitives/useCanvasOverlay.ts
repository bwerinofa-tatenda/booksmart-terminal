/**
 * useCanvasOverlay — shared canvas-overlay scaffold for VP + Bookmap (Phase 6).
 *
 * Both Volume Profile and Bookmap bars are CANVAS OVERLAYS (locked in the plan,
 * not series primitives): they draw against the right price axis. This hook
 * copies the host / ResizeObserver / rAF / clip scaffold pattern from the legacy
 * `LargeTradeMarkers` overlay so each visualization only supplies its `draw`
 * function.
 *
 * The canvas is appended as a sibling layer over the chart container's parent
 * (the same relatively-positioned wrapper `ChartShell` uses), sized to the
 * container, DPR-scaled, redrawn on a single rAF, and torn down on unmount.
 */
import { useCallback, useEffect, useRef, type RefObject } from "react";
import type { IChartApi } from "lightweight-charts";

export interface CanvasOverlayDrawArgs {
  ctx: CanvasRenderingContext2D;
  /** Plot width (excludes the right price scale). */
  plotWidth: number;
  /** CSS width of the canvas. */
  cssWidth: number;
  /** CSS height of the canvas. */
  cssHeight: number;
}

interface UseCanvasOverlayArgs {
  chartRef: RefObject<IChartApi | null>;
  containerRef: RefObject<HTMLDivElement | null>;
  /** Re-init dependency (e.g. chartReady) so the canvas re-homes on rebuild. */
  chartReady: number;
  /** Whether the overlay is active; when false the canvas is cleared. */
  enabled: boolean;
  /** The visualization's draw routine. Already clipped to the plot area. */
  draw: (args: CanvasOverlayDrawArgs) => void;
}

const TIME_AXIS_HEIGHT = 28;

/** Returns a `scheduleRedraw` the caller can invoke on data/state changes. */
export function useCanvasOverlay({
  chartRef,
  containerRef,
  chartReady,
  enabled,
  draw,
}: UseCanvasOverlayArgs): () => void {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const rafIdRef = useRef<number>(0);
  const enabledRef = useRef(enabled);
  const drawRef = useRef(draw);

  // Mirror the latest props into refs in an effect (not during render) so the
  // stable `paint` callback always sees current values without re-subscribing.
  useEffect(() => {
    enabledRef.current = enabled;
    drawRef.current = draw;
  }, [enabled, draw]);

  const paint = useCallback(() => {
    const canvas = canvasRef.current;
    const chart = chartRef.current;
    if (!canvas || !chart) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const dpr = window.devicePixelRatio || 1;
    const cssWidth = canvas.width / dpr;
    const cssHeight = canvas.height / dpr;
    ctx.clearRect(0, 0, cssWidth, cssHeight);
    if (!enabledRef.current) return;

    const plotWidth = chart.timeScale().width();
    const plotHeight = cssHeight - TIME_AXIS_HEIGHT;

    ctx.save();
    ctx.beginPath();
    ctx.rect(0, 0, cssWidth, plotHeight);
    ctx.clip();
    drawRef.current({ ctx, plotWidth, cssWidth, cssHeight });
    ctx.restore();
  }, [chartRef]);

  const scheduleRedraw = useCallback(() => {
    cancelAnimationFrame(rafIdRef.current);
    rafIdRef.current = requestAnimationFrame(paint);
  }, [paint]);

  useEffect(() => {
    const container = containerRef.current;
    const chart = chartRef.current;
    if (!container || !chart) return;

    const host = container.parentElement;
    if (!host) return;

    const canvas = document.createElement("canvas");
    canvas.style.position = "absolute";
    canvas.style.inset = "0";
    canvas.style.width = "100%";
    canvas.style.height = "100%";
    canvas.style.pointerEvents = "none";
    // Sit above the chart canvas but below the toolbar (z-9) + tooltip (z-20).
    canvas.style.zIndex = "5";
    host.appendChild(canvas);
    canvasRef.current = canvas;

    const syncSize = () => {
      const rect = host.getBoundingClientRect();
      const dpr = window.devicePixelRatio || 1;
      canvas.width = rect.width * dpr;
      canvas.height = rect.height * dpr;
      const ctx = canvas.getContext("2d");
      if (ctx) ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      scheduleRedraw();
    };
    syncSize();

    const ro = new ResizeObserver(syncSize);
    ro.observe(host);

    const onRange = () => scheduleRedraw();
    chart.timeScale().subscribeVisibleLogicalRangeChange(onRange);

    return () => {
      ro.disconnect();
      chart.timeScale().unsubscribeVisibleLogicalRangeChange(onRange);
      cancelAnimationFrame(rafIdRef.current);
      if (canvas.parentElement) canvas.parentElement.removeChild(canvas);
      canvasRef.current = null;
    };
  }, [chartRef, containerRef, chartReady, scheduleRedraw]);

  // Repaint when the enabled flag flips.
  useEffect(() => {
    scheduleRedraw();
  }, [enabled, scheduleRedraw]);

  return scheduleRedraw;
}
