/**
 * DrawingPrimitive — a true lightweight-charts v5 `ISeriesPrimitive` (Phase 6).
 *
 * Attached to the price series via `series.attachPrimitive(...)`, so the chart
 * auto-redraws it on every pan / zoom / resize (no manual canvas/ResizeObserver
 * scaffold). It owns:
 *   - a `paneViews()` → `renderer()` pair that paints the lines, and
 *   - re-projection of LOGICAL `(time, price)` anchors to pixels on every paint
 *     (in `updateAllViews`, which LWC calls whenever the viewport changes),
 *     including the explicit off-screen/clamp branch from `drawingMath`.
 *
 * The same renderer machinery is reused by `LargeTradeMarkersPrimitive` (it
 * extends the generic drawable model), so the legacy `data-overlay` DOM host is
 * retired entirely.
 */
import type {
  ISeriesPrimitive,
  IPrimitivePaneView,
  IPrimitivePaneRenderer,
  SeriesAttachedParameter,
  Time,
  SeriesType,
} from "lightweight-charts";
import type { CanvasRenderingTarget2D } from "fancy-canvas";
import {
  projectAnchor,
  type ProjectedPoint,
  type VisibleTimeRange,
} from "./drawingMath";

/** A logical drawable the primitive paints. Anchors are logical (time, price). */
export interface Drawable {
  id: string;
  kind: "horizontal" | "trendline" | "marker";
  anchors: Array<{ time: number; price: number }>;
  color: string;
  /** Marker-only: radius in px. */
  radius?: number;
  /** Optional opacity in [0,1]. */
  opacity?: number;
  /** Whether this drawable is currently selected (drawn with handles). */
  selected?: boolean;
}

/** A drawable whose anchors have been projected to pixels for this paint. */
export interface ProjectedDrawable extends Drawable {
  points: ProjectedPoint[];
}

class DrawingPaneRenderer implements IPrimitivePaneRenderer {
  private readonly projected: ProjectedDrawable[];

  constructor(projected: ProjectedDrawable[]) {
    this.projected = projected;
  }

  draw(target: CanvasRenderingTarget2D): void {
    target.useMediaCoordinateSpace((scope) => {
      const ctx = scope.context;
      for (const d of this.projected) {
        ctx.save();
        ctx.globalAlpha = d.opacity ?? 1;
        ctx.strokeStyle = d.color;
        ctx.fillStyle = d.color;
        ctx.lineWidth = 1.5;

        if (d.kind === "horizontal") {
          const p = d.points[0];
          if (p) {
            ctx.beginPath();
            ctx.moveTo(0, p.y);
            ctx.lineTo(scope.mediaSize.width, p.y);
            ctx.stroke();
            if (d.selected) this.drawHandle(ctx, scope.mediaSize.width / 2, p.y);
          }
        } else if (d.kind === "trendline") {
          const a = d.points[0];
          const b = d.points[1];
          if (a && b) {
            ctx.beginPath();
            ctx.moveTo(a.x, a.y);
            ctx.lineTo(b.x, b.y);
            ctx.stroke();
            if (d.selected) {
              this.drawHandle(ctx, a.x, a.y);
              this.drawHandle(ctx, b.x, b.y);
            }
          }
        } else if (d.kind === "marker") {
          const p = d.points[0];
          if (p) {
            const r = d.radius ?? 5;
            ctx.beginPath();
            ctx.arc(p.x, p.y, r, 0, Math.PI * 2);
            ctx.fill();
          }
        }
        ctx.restore();
      }
    });
  }

  private drawHandle(
    ctx: CanvasRenderingContext2D,
    x: number,
    y: number,
  ): void {
    ctx.save();
    ctx.fillStyle = "#ffffff";
    ctx.strokeStyle = ctx.strokeStyle || "#000";
    ctx.beginPath();
    ctx.arc(x, y, 4, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.restore();
  }
}

class DrawingPaneView implements IPrimitivePaneView {
  private readonly primitive: DrawingPrimitive;

  constructor(primitive: DrawingPrimitive) {
    this.primitive = primitive;
  }

  renderer(): IPrimitivePaneRenderer | null {
    return new DrawingPaneRenderer(this.primitive.projectedDrawables());
  }
}

export class DrawingPrimitive implements ISeriesPrimitive<Time> {
  private _drawables: Drawable[] = [];
  private _projected: ProjectedDrawable[] = [];
  private _params: SeriesAttachedParameter<Time, SeriesType> | null = null;
  private readonly _paneViews: DrawingPaneView[];

  constructor() {
    this._paneViews = [new DrawingPaneView(this)];
  }

  // ----- ISeriesPrimitive lifecycle -----

  attached(param: SeriesAttachedParameter<Time, SeriesType>): void {
    this._params = param;
    this.reproject();
  }

  detached(): void {
    this._params = null;
    this._projected = [];
  }

  /** Called by LWC whenever the viewport changes — re-project every anchor. */
  updateAllViews(): void {
    this.reproject();
  }

  paneViews(): readonly IPrimitivePaneView[] {
    return this._paneViews;
  }

  // ----- Public API used by the React layer -----

  /** Replace the drawable set and request a redraw. */
  setDrawables(drawables: Drawable[]): void {
    this._drawables = drawables;
    this.reproject();
    this._params?.requestUpdate();
  }

  /** The current projected drawables (consumed by the renderer + hit-test). */
  projectedDrawables(): ProjectedDrawable[] {
    return this._projected;
  }

  /** Force a redraw (e.g. after a theme/color change). */
  requestUpdate(): void {
    this._params?.requestUpdate();
  }

  // ----- Projection -----

  private visibleTimeRange(): VisibleTimeRange | null {
    if (!this._params) return null;
    const ts = this._params.chart.timeScale();
    const lr = ts.getVisibleLogicalRange();
    const range = ts.getVisibleRange();
    if (!lr || !range) return null;
    const fromX = ts.timeToCoordinate(range.from);
    const toX = ts.timeToCoordinate(range.to);
    if (fromX === null || toX === null) return null;
    return {
      from: range.from as unknown as number,
      to: range.to as unknown as number,
      fromX,
      toX,
    };
  }

  private reproject(): void {
    if (!this._params) {
      this._projected = [];
      return;
    }
    const ts = this._params.chart.timeScale();
    const series = this._params.series;
    const visible = this.visibleTimeRange();

    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    const timeToCoord = (t: number) => ts.timeToCoordinate(t as any);
    const priceToCoord = (p: number) => series.priceToCoordinate(p);

    const out: ProjectedDrawable[] = [];
    for (const d of this._drawables) {
      const points: ProjectedPoint[] = [];
      let ok = true;
      for (const a of d.anchors) {
        const pt = projectAnchor(
          a.time,
          a.price,
          timeToCoord,
          priceToCoord,
          visible,
        );
        if (!pt) {
          ok = false;
          break;
        }
        points.push(pt);
      }
      if (ok) out.push({ ...d, points });
    }
    this._projected = out;
  }
}
