/**
 * DrawingLayer — the React glue for the drawing tools (Phase 6).
 *
 * Owns one `DrawingPrimitive` attached to the price series and keeps it fed with
 * the store's per-symbol drawings (re-projected each paint by the primitive).
 * Renders a transparent CAPTURE LAYER that only intercepts pointer events while
 * a draw tool is active (`pointerEvents:'auto'` iff `activeDrawTool !== 'cursor'`)
 * so panning/crosshair stay live in cursor mode.
 *
 * Click flow:
 *   - horizontal: one click → a horizontal line at the clicked price.
 *   - trendline:  two clicks → start + end anchors (logical time+price).
 *   - delete:     click hit-tests existing lines; the topmost hit is removed.
 *
 * All anchors are stored as LOGICAL `(time, price)`; the primitive re-projects
 * them (with the off-screen clamp) on every paint.
 */
import { useEffect, useMemo, useRef } from "react";
import { useChartContext } from "../chartContext";
import { useStore } from "@/store/index.ts";
import { DrawingPrimitive, type Drawable } from "./DrawingPrimitive";
import { hitTestDrawings, type HitTestableDrawing } from "./drawingMath";
import type { DrawingAnchor } from "@/store/drawingsSlice";

let drawingSeq = 0;
function nextId(): string {
  drawingSeq += 1;
  return `draw-${Date.now()}-${drawingSeq}`;
}

export default function DrawingLayer() {
  const { chartRef, seriesRef, chartReady } = useChartContext();

  const activeSymbol = useStore((s) => s.activeSymbol);
  const activeDrawTool = useStore((s) => s.activeDrawTool);
  const drawingColor = useStore((s) => s.drawingColor);
  const drawingsBySymbol = useStore((s) => s.drawingsBySymbol);
  const addDrawing = useStore((s) => s.addDrawing);
  const removeDrawing = useStore((s) => s.removeDrawing);

  const drawings = useMemo(
    () => drawingsBySymbol[activeSymbol.id] ?? [],
    [drawingsBySymbol, activeSymbol.id],
  );

  const primitiveRef = useRef<DrawingPrimitive | null>(null);
  // Pending first anchor for a two-click trendline.
  const pendingRef = useRef<DrawingAnchor | null>(null);

  const captureActive = activeDrawTool !== "cursor";

  // Attach a primitive to the series (re-attach on chart rebuild).
  useEffect(() => {
    const series = seriesRef.current;
    if (!series) return;
    const primitive = new DrawingPrimitive();
    primitiveRef.current = primitive;
    series.attachPrimitive(primitive);
    return () => {
      try {
        series.detachPrimitive(primitive);
      } catch {
        /* series already removed */
      }
      primitiveRef.current = null;
    };
  }, [seriesRef, chartReady]);

  // Push the current drawings (as drawables) into the primitive.
  useEffect(() => {
    const primitive = primitiveRef.current;
    if (!primitive) return;
    const drawables: Drawable[] = drawings.map((d) => ({
      id: d.id,
      kind: d.kind,
      anchors: d.anchors,
      color: d.color,
    }));
    primitive.setDrawables(drawables);
  }, [drawings, chartReady]);

  // Reset the pending trendline when the tool changes.
  useEffect(() => {
    pendingRef.current = null;
  }, [activeDrawTool]);

  const handleClick = (e: React.MouseEvent<HTMLDivElement>) => {
    const chart = chartRef.current;
    const series = seriesRef.current;
    if (!chart || !series) return;

    const rect = e.currentTarget.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    const time = chart.timeScale().coordinateToTime(x) as any as number | null;
    const price = series.coordinateToPrice(y);
    if (price === null) return;

    if (activeDrawTool === "delete") {
      const projectable: HitTestableDrawing[] = drawings
        .map((d) => {
          const points = d.anchors.map((a) => {
            // eslint-disable-next-line @typescript-eslint/no-explicit-any
            const px = chart.timeScale().timeToCoordinate(a.time as any);
            const py = series.priceToCoordinate(a.price);
            return { x: px ?? x, y: py ?? 0, clamped: px === null };
          });
          return { id: d.id, kind: d.kind, points };
        });
      const hit = hitTestDrawings(x, y, projectable);
      if (hit) {
        removeDrawing(activeSymbol.id, hit);
      }
      return;
    }

    const anchorTime = time ?? 0;

    if (activeDrawTool === "horizontal") {
      addDrawing(activeSymbol.id, {
        id: nextId(),
        kind: "horizontal",
        anchors: [{ time: anchorTime, price }],
        color: drawingColor,
      });
      return;
    }

    if (activeDrawTool === "trendline") {
      if (!pendingRef.current) {
        pendingRef.current = { time: anchorTime, price };
      } else {
        const first = pendingRef.current;
        pendingRef.current = null;
        addDrawing(activeSymbol.id, {
          id: nextId(),
          kind: "trendline",
          anchors: [first, { time: anchorTime, price }],
          color: drawingColor,
        });
      }
    }
  };

  return (
    <div
      data-drawing-capture
      onClick={handleClick}
      style={{
        position: "absolute",
        inset: 0,
        zIndex: 6,
        // Only intercept while a draw tool is active — cursor mode keeps
        // pan/zoom/crosshair fully live on the chart beneath.
        pointerEvents: captureActive ? "auto" : "none",
        cursor: captureActive ? "crosshair" : "default",
      }}
    />
  );
}
