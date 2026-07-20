/**
 * The reference level overlay — a VERBATIM port of the mockup `draw()` level
 * rendering (key-level / GEX / zero-γ hlines, COB blocks, liquidity stack/pull
 * markers, large-trade bubbles, and the right-gutter chip collection). This is
 * the first consumer of the engine's overlay seam; P4b replaces the injected
 * static `LevelsData` with live-derived data + per-overlay gears + D10 sizing,
 * reusing this exact geometry. A second synced canvas is FORBIDDEN — everything
 * here draws onto the ONE pass's context.
 *
 * Off-range culling (operator order A/D1, 2026-07-18): the y-range is candles-fit,
 * so a level outside [lo, hi] renders NOTHING — no line, no chip — rather than
 * being clamped to a pane edge. It re-enters the pane when price approaches.
 */

import type { DrawContext } from './types';

/**
 * Pre-price layer: kl/gex/zg hlines, COB blocks, stack/pull markers, and the
 * gutter-chip pushes (mockup `draw()` lines up to the price render). Every
 * price-anchored element is gated by `inRange` (off-range levels are culled).
 */
export function drawLevelLines(dc: DrawContext): void {
  const { ctx: x, W, H, gut, padB, FS, hi, lo, px2y, i2x, vb, colors: C, mix, ov, levels, pushGutter } = dc;
  if (!levels) return;
  const inRange = (v: number) => v >= lo && v <= hi;

  // Measurement-anchored start x (operator 2026-07-19 line-extent): the x of the
  // visible bar bucket CONTAINING `fromTime`. Anchor left of the window → 0 (clamp,
  // the span continues off-screen); anchor right of the newest visible bar → null
  // (the measured span is not in view — no line; the gutter chip still renders).
  const vn = vb.length;
  const startX = (fromTime: number | undefined): number | null => {
    if (fromTime === undefined || vn === 0 || fromTime <= vb[0].time) return 0;
    if (fromTime > vb[vn - 1].time) return null;
    // rightmost visible index with time <= fromTime (binary search).
    let a = 0;
    let b = vn - 1;
    while (a < b) {
      const m = (a + b + 1) >> 1;
      if (vb[m].time <= fromTime) a = m;
      else b = m - 1;
    }
    return i2x(a);
  };

  // Measurement END x for bounded history segments: absent -> the price axis;
  // entirely left of the window -> null (skip); right of the newest -> clamp.
  const endX = (toTime: number | undefined): number | null => {
    if (toTime === undefined) return W - gut;
    if (vn === 0 || toTime < vb[0].time) return null;
    if (toTime > vb[vn - 1].time) return W - gut;
    let a = 0;
    let b = vn - 1;
    while (a < b) {
      const m = (a + b + 1) >> 1;
      if (vb[m].time <= toTime) a = m;
      else b = m - 1;
    }
    return i2x(a);
  };

  const hline = (v: number, color: string, dash: number[], alpha: number, x0 = 0, x1 = W - gut, w = 1) => {
    const y = px2y(v);
    x.save();
    x.strokeStyle = mix(color, alpha);
    x.setLineDash(dash);
    x.lineWidth = w;
    x.beginPath();
    x.moveTo(x0, y);
    x.lineTo(x1, y);
    x.stroke();
    x.restore();
  };

  if (ov.kl)
    levels.kl.forEach((l) => {
      if (!inRange(l.px)) return;
      const x0 = startX(l.fromTime);
      if (x0 === null) return;
      const color = l.cls === 'res' ? C.bear : C.bull;
      const lw = l.w ?? 1;
      if (l.heat && l.heat.length >= 2 && vn > 0) {
        // heatline: step segments -- each sample's alpha holds until the next
        // sample; the last holds to the axis. Samples sharing a bar are averaged.
        const clampX = (t: number) => (t <= vb[0].time ? 0 : t > vb[vn - 1].time ? W - gut : (startX(t) as number));
        const pts: { x: number; sum: number; n: number }[] = [];
        for (const h of l.heat) {
          const hx = Math.max(x0, clampX(h.t));
          const lastPt = pts[pts.length - 1];
          if (lastPt && lastPt.x === hx) {
            lastPt.sum += h.a;
            lastPt.n += 1;
          } else {
            pts.push({ x: hx, sum: h.a, n: 1 });
          }
        }
        if (pts[0].x > x0) pts.unshift({ x: x0, sum: pts[0].sum / pts[0].n, n: 1 });
        for (let i = 0; i < pts.length; i++) {
          const xa = pts[i].x;
          const xb = i + 1 < pts.length ? pts[i + 1].x : W - gut;
          if (xb > xa) hline(l.px, color, [], pts[i].sum / pts[i].n, xa, xb, lw);
        }
      } else {
        hline(l.px, color, [], l.alpha ?? 0.55, x0, W - gut, lw);
      }
    });
  if (ov.gex) {
    levels.gex.forEach((l) => {
      if (!inRange(l.px)) return;
      const x0 = startX(l.fromTime);
      if (x0 === null) return;
      hline(l.px, C.acc, [6, 4], l.alpha ?? 0.8, x0);
    });
    if (levels.zg && inRange(levels.zg.px)) {
      const x0 = startX(levels.zg.fromTime);
      if (x0 !== null) hline(levels.zg.px, C.mid, [2, 3], levels.zg.alpha ?? 0.8, x0);
    }
  }
  // ---- history-layer segments (bounded, dimmed, chip-less; mini-labels) ----
  if (ov.kl && levels.hist && levels.hist.length > 0) {
    levels.hist.forEach((l) => {
      if (!inRange(l.px)) return;
      const x0 = startX(l.fromTime);
      if (x0 === null) return;
      const x1 = endX(l.toTime);
      if (x1 === null || x1 <= x0) return;
      const color = l.cls === 'res' ? C.bear : l.cls === 'sup' ? C.bull : C.mid;
      hline(l.px, color, [], l.alpha ?? 0.3, x0, x1);
      // left-end mini-label only when the segment is wide enough to read.
      if (l.d && x1 - x0 >= 60) {
        const y = px2y(l.px);
        x.save();
        x.fillStyle = mix(color, 0.75);
        x.font = `${FS - 2}px Consolas,monospace`;
        x.textAlign = 'left';
        x.fillText(l.d, x0 + 3, y - 3);
        x.restore();
      }
    });
  }
  if (ov.cob) {
    levels.cob.forEach((l) => {
      if (!inRange(l.px)) return;
      const y = px2y(l.px);
      const w = Math.min(90, l.size / 8);
      x.fillStyle = mix(C.mid, 0.5);
      x.fillRect(W - gut - w, y - 2.5, w, 5);
    });
  }
  if (ov.lqm) {
    // Time-anchored (operator 2026-07-20 "appear where they happen"): each mark
    // draws centered on the bar containing its event ts and scrolls with the
    // chart. A ts inside the newest visible bucket pins to that bar; a ts before
    // the window or at/after the next bucket start is off-screen → culled.
    const lastBucketSec = vn >= 2 ? vb[vn - 1].time - vb[vn - 2].time : 60;
    const barX = (t: number): number => {
      let a = 0;
      let b = vn - 1;
      while (a < b) {
        const m2 = (a + b + 1) >> 1;
        if (vb[m2].time <= t) a = m2;
        else b = m2 - 1;
      }
      return i2x(a);
    };
    levels.lqm.forEach((m) => {
      if (!inRange(m.px)) return;
      let X = W - gut - 116; // legacy fixed-x (t-less P4a fixture marks)
      if (m.t !== undefined) {
        if (vn === 0 || m.t < vb[0].time || m.t >= vb[vn - 1].time + lastBucketSec) return;
        X = barX(m.t) - 5; // triangle spans X..X+10 → centered on the bar
      }
      const y = px2y(m.px);
      const up = m.side === 'stack';
      const col = up ? C.bull : C.bear;
      x.beginPath();
      if (up) {
        x.moveTo(X, y + 5);
        x.lineTo(X + 10, y + 5);
        x.lineTo(X + 5, y - 4);
      } else {
        x.moveTo(X, y - 5);
        x.lineTo(X + 10, y - 5);
        x.lineTo(X + 5, y + 4);
      }
      x.closePath();
      x.fillStyle = col;
      x.fill();
      x.lineWidth = 1.5;
      x.strokeStyle = C.bg;
      x.stroke();
      x.fillStyle = C.mid;
      x.font = `${FS - 1}px Consolas,monospace`;
      x.textAlign = 'right';
      x.fillText((up ? 'STACK ' : 'PULL ') + m.lab, X - 4, y + 3);
    });
  }
  void H;
  void padB;

  // Right-gutter chips (mockup `items` collection — kl, gex, zg, cob). Off-range
  // levels push NOTHING (no clamped/edge-pinned chips).
  if (ov.kl) levels.kl.forEach((l) => { if (inRange(l.px)) pushGutter({ px: l.px, cls: l.cls, d: l.d }); });
  if (ov.gex) {
    levels.gex.forEach((l) => { if (inRange(l.px)) pushGutter({ px: l.px, cls: l.cls, d: l.d }); });
    if (levels.zg && inRange(levels.zg.px)) pushGutter({ px: levels.zg.px, cls: levels.zg.cls, d: levels.zg.d });
  }
  if (ov.cob) levels.cob.forEach((l) => { if (inRange(l.px)) pushGutter({ px: l.px, cls: 'cob', d: l.d }); });
}

/** Post-price layer: large-trade bubbles (mockup `draw()` after the price render). */
export function drawLargeTrades(dc: DrawContext): void {
  const { ctx: x, px2y, i2x, vb, vo, colors: C, mix, ov, levels } = dc;
  if (!levels || !ov.lt) return;
  const vn = vb.length;
  levels.lts.forEach((t) => {
    const vi = t.i - vo;
    if (vi < 0 || vi >= vn) return;
    const X = i2x(vi);
    const Y = px2y(t.px);
    const r = Math.max(4, Math.sqrt(t.size) * 0.62);
    x.beginPath();
    x.arc(X, Y, r, 0, 7);
    x.fillStyle = mix(t.side === 'B' ? C.bull : C.bear, 0.78);
    x.fill();
    x.lineWidth = 2;
    x.strokeStyle = C.bg;
    x.stroke();
    if (t.size >= 150) {
      x.fillStyle = C.ink;
      x.font = '8px Consolas,monospace';
      x.textAlign = 'center';
      x.fillText(String(t.size), X, Y - r - 3);
    }
  });
}
