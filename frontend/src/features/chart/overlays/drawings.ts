/**
 * Drawing tools — the paint half, plus the screen-geometry cache the hit-test
 * reads (docs/chart-drawing-tools-spec.md §1/§2/§3, ruled 2026-07-27). ONE
 * registered `Overlay` in the existing post-price pass (D22 seam); a second
 * synced canvas is FORBIDDEN.
 *
 * The cache is the point of this module. §1 rules that hit-testing reuses the
 * geometry the draw pass just produced rather than projecting a second time, so
 * hit-testing CANNOT disagree with what is painted — because it *is* what was
 * painted. `draw()` writes `segs`, `hitTest()` reads it; nothing else projects.
 *
 * Anchors are data-space `(ts, price)` (§3), so every draw re-projects: price
 * through `dc.px2y` (the y range is recomputed per draw) and time through
 * `tsToFracIndex` + `dc.i2x` (the index space is re-based by history prepends and
 * re-bucketed by a timeframe change). The fractional index is the whole point —
 * `visibleIndexForTs`'s bar-centre snap is a ±half-slot (~±3.7 px) error at EVERY
 * timeframe, more than half the 6 px hit tolerance below.
 *
 * Off-pane anchors CLIP, they do not cull: a drawing that vanishes when you pan is
 * indistinguishable from a drawing you lost. Pins cull, and are right to — they are
 * point marks describing one bar.
 */

import type { Drawing, DrawingKind } from '../../../store/drawings';
import type { DrawContext, Overlay } from '../engine/types';
import { tsToFracIndex } from './format';

/** §1 body tolerance (px). */
export const BODY_HIT_PX = 6;
/** §2 endpoint tolerance (px) — larger than the body's, and tested first, so a grab
 *  near an end always resizes instead of translating the whole line. */
export const HANDLE_HIT_PX = 8;
/** Drawn handle radius. Smaller than its 8 px grab radius on purpose: the target is
 *  meant to be forgiving, the glyph is not meant to be loud. */
const HANDLE_DRAW_PX = 4;

export interface DrawingsPaintState {
  /** The CURRENT product's drawings (the store is per-product, §4). */
  drawings: readonly Drawing[];
  selectedId: string | null;
  /** The in-flight placement — painted dashed and NOT hit-tested (you cannot grab a
   *  line you are still drawing). */
  preview: Drawing | null;
}

/** Which part of a drawing a press landed on. */
export type HitPart = 'a' | 'b' | 'body';

export interface DrawingHit {
  id: string;
  part: HitPart;
}

/** One drawing's screen segment, as painted. */
interface Seg {
  id: string;
  kind: DrawingKind;
  x1: number;
  y1: number;
  x2: number;
  y2: number;
}

export interface DrawingsLayer extends Overlay {
  /** Screen-space hit-test against the geometry the LAST draw produced. Topmost
   *  first, first hit wins (§1); `null` outside the plot rect or on a miss. */
  hitTest: (x: number, y: number) => DrawingHit | null;
}

/**
 * Data space → screen. A `trend` missing its second anchor cannot happen through
 * `coerceDrawing` (it drops them), but the field is optional in the type, so it
 * degenerates to a point rather than throwing.
 */
function project(dc: DrawContext, d: Drawing, plotW: number, plotH: number): Seg {
  if (d.kind === 'hline') {
    const y = dc.px2y(d.a.px);
    return { id: d.id, kind: d.kind, x1: 0, y1: y, x2: plotW, y2: y };
  }
  if (d.kind === 'vline') {
    const x = dc.i2x(tsToFracIndex(dc.vb, d.a.ts));
    return { id: d.id, kind: d.kind, x1: x, y1: 0, x2: x, y2: plotH };
  }
  const b = d.b ?? d.a;
  return {
    id: d.id,
    kind: d.kind,
    x1: dc.i2x(tsToFracIndex(dc.vb, d.a.ts)),
    y1: dc.px2y(d.a.px),
    x2: dc.i2x(tsToFracIndex(dc.vb, b.ts)),
    y2: dc.px2y(b.px),
  };
}

function dist(ax: number, ay: number, bx: number, by: number): number {
  return Math.hypot(ax - bx, ay - by);
}

/** Point-to-SEGMENT distance (clamped projection) — not point-to-line: the ends of a
 *  trend line are ends, and a click far past one is a miss. */
function segmentDistance(px: number, py: number, s: Seg): number {
  const dx = s.x2 - s.x1;
  const dy = s.y2 - s.y1;
  const len2 = dx * dx + dy * dy;
  if (len2 === 0) return dist(px, py, s.x1, s.y1);
  const t = Math.max(0, Math.min(1, ((px - s.x1) * dx + (py - s.y1) * dy) / len2));
  return dist(px, py, s.x1 + t * dx, s.y1 + t * dy);
}

export function makeDrawingsOverlay(getState: () => DrawingsPaintState): DrawingsLayer {
  let segs: Seg[] = [];
  let plotW = 0;
  let plotH = 0;

  return {
    draw(dc) {
      const { drawings, selectedId, preview } = getState();
      // The plot rect: the grid stops at `W − gut` and the session bands at
      // `H − padB`, so those are the pane's own edges.
      plotW = dc.W - dc.gut;
      plotH = dc.H - dc.padB;
      segs = drawings.map((d) => project(dc, d, plotW, plotH));
      if (segs.length === 0 && !preview) return;

      const x = dc.ctx;
      x.save();
      // CLIP, not cull (§3). Also what keeps an extrapolated endpoint out of the
      // price gutter and off the time axis — both are painted BEFORE this pass.
      x.beginPath();
      x.rect(0, 0, plotW, plotH);
      x.clip();
      // Ink, not accent (operator 2026-08-22): near-white on dark, near-black on
      // light, in every scheme — and distinct from the accent-coloured crosshair.
      x.strokeStyle = dc.colors.ink;
      for (const s of segs) {
        x.lineWidth = s.id === selectedId ? 2 : 1.5;
        x.beginPath();
        x.moveTo(s.x1, s.y1);
        x.lineTo(s.x2, s.y2);
        x.stroke();
      }
      if (preview) {
        const p = project(dc, preview, plotW, plotH);
        x.lineWidth = 1.5;
        x.setLineDash([4, 3]);
        x.beginPath();
        x.moveTo(p.x1, p.y1);
        x.lineTo(p.x2, p.y2);
        x.stroke();
        x.setLineDash([]);
      }
      // Handles LAST so they sit above every stroke, and only on the selected object
      // (§2 — selection is the disclosure; always-on handles are noise on a chart
      // that already carries levels, chips, pins and session shading). Horizontal and
      // vertical lines span the pane and have no endpoints: the whole line is the
      // handle, so they get none.
      const sel = selectedId ? segs.find((s) => s.id === selectedId) : undefined;
      if (sel && sel.kind === 'trend') {
        x.fillStyle = dc.colors.ink;
        x.strokeStyle = dc.colors.bg;
        x.lineWidth = 1.5;
        for (const [hx, hy] of [
          [sel.x1, sel.y1],
          [sel.x2, sel.y2],
        ]) {
          x.beginPath();
          x.arc(hx, hy, HANDLE_DRAW_PX, 0, Math.PI * 2);
          x.fill();
          x.stroke();
        }
      }
      x.restore();
    },

    hitTest(px, py) {
      // The canvas extends under the price gutter and the time axis; a press there is
      // not a press on the plot, even where a clipped-away segment would extrapolate.
      if (px < 0 || px > plotW || py < 0 || py > plotH) return null;
      for (let i = segs.length - 1; i >= 0; i--) {
        const s = segs[i];
        if (s.kind === 'trend') {
          if (dist(px, py, s.x1, s.y1) <= HANDLE_HIT_PX) return { id: s.id, part: 'a' };
          if (dist(px, py, s.x2, s.y2) <= HANDLE_HIT_PX) return { id: s.id, part: 'b' };
        }
        if (segmentDistance(px, py, s) <= BODY_HIT_PX) return { id: s.id, part: 'body' };
      }
      return null;
    },
  };
}
