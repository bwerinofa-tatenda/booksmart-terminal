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

import type { DrawContext, LevelLine, LqmCluster } from './types';
import { compactSigned, visibleIndexForTs } from '../overlays/format';
import { circumradius } from '../overlays/hitIndex';

/**
 * Pre-price layer: kl/gex/zg hlines, COB blocks, stack/pull markers, and the
 * gutter-chip pushes (mockup `draw()` lines up to the price render). Every
 * price-anchored element is gated by `inRange` (off-range levels are culled).
 */
export function drawLevelLines(dc: DrawContext): void {
  const { ctx: x, W, H, gut, padB, FS, hi, lo, px2y, i2x, vb, colors: C, mix, ov, levels, pushGutter } = dc;
  const { pushHit, pushBand } = dc;
  // Named `bnd` and not `b`: the two binary searches below both use `b` as a bound.
  const bnd = dc.bands;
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

  // MH7d. One entry per DRAWN line, over the extent it drew: `x1` is the caller's,
  // because the value-area trio stops at the profile band and everything else runs to
  // the price axis. Thin in y, so `pickBand` grows only that axis and a 1px line stays
  // catchable without the whole plot width becoming a hover target.
  const pushLine = (l: LevelLine, x0: number, x1: number) => {
    const y = px2y(l.px);
    pushBand?.({ x0, x1, y0: y, y1: y, axis: 'h', kind: 'level', mark: l });
  };

  if (ov.kl)
    levels.kl.forEach((l) => {
      if (!inRange(l.px)) return;
      const x0 = startX(l.fromTime);
      if (x0 === null) return;
      // The value-area trio takes the study's own two colours (ruling 3 of 2026-08-18):
      // the accent for POC and the plot ink for its two edges, which is what the band's
      // name tags take as well, so a tag reads as its line's name. Everything else keeps
      // support-against-resistance. VD13 used to colour the trio that way too, and the
      // withdrawal is deliberate: the three prices are one object with a centre, not two
      // levels leaning opposite ways, and `cls` on them is only which side of the anchor
      // they happened to fall.
      const color = l.va ? (l.va === 'poc' ? C.acc : C.ink) : l.cls === 'res' ? C.bear : C.bull;
      const lw = l.w ?? 1;
      // GD: this session's POC, VAH and VAL draw dashed (plan section 7.3), distinct from
      // GEX at [6, 4] below and zero-gamma at [2, 3]. Read off the level's own `va` field
      // rather than off `vpBand`, and unconditionally: 7.3 rules the dash independent of
      // whether the profile band is drawn, and `vpBand` is null whenever it is not.
      const dash = l.va ? [4, 4] : [];
      // V8 of `docs/vp-dp-sprint-plan.md`: the trio runs across the profile band, so a
      // trader reads the bars against the prices they were built from rather than as a
      // panel beside the chart. Read off `bands()` and not off a constant, because the
      // two edges are the same pixel on the narrow arm, where the profile is an overlay
      // inside the plot and crossing anything would paint over the candles.
      const x1 = l.va ? bnd.profileX1 : W - gut;
      // Once, ahead of the two draw branches: the heatline below strokes a segment per
      // sample and the level is still one thing on screen, so one band spans them all.
      pushLine(l, x0, x1);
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
          const xb = i + 1 < pts.length ? pts[i + 1].x : x1;
          if (xb > xa) hline(l.px, color, dash, pts[i].sum / pts[i].n, xa, xb, lw);
        }
      } else {
        // Section 7.3 again: POC strokes at 0.95 against 0.55 for the two value-area
        // edges, which is what the artifact's own heat pass uses. Only the default moves;
        // a liquidity line carrying its own resting-size alpha still wins.
        hline(l.px, color, dash, l.alpha ?? (l.va === 'poc' ? 0.95 : 0.55), x0, x1, lw);
      }
    });
  if (ov.gex) {
    levels.gex.forEach((l) => {
      if (!inRange(l.px)) return;
      const x0 = startX(l.fromTime);
      if (x0 === null) return;
      hline(l.px, C.acc, [6, 4], l.alpha ?? 0.8, x0);
      pushLine(l, x0, W - gut);
    });
    if (levels.zg && inRange(levels.zg.px)) {
      const x0 = startX(levels.zg.fromTime);
      if (x0 !== null) {
        hline(levels.zg.px, C.mid, [2, 3], levels.zg.alpha ?? 0.8, x0);
        pushLine(levels.zg, x0, W - gut);
      }
    }
  }
  // ---- history-layer segments (bounded, dimmed, chip-less; mini-labels) ----
  // No `pushLine` here, deliberately: MH7d enumerates four surfaces and this dimmed
  // layer is not one of them, and carding it would put a target over every live level
  // an old segment happens to cross.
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
  // The resting-order blocks used to be drawn here, right-anchored at the plot's edge on
  // an absolute `min(90, size / 8)` scale, and chipped into the label gutter as
  // `RESTING {size}` below. GD1 gives them a ruled column of their own and
  // `restingBand.ts` owns both halves now (G6, G7). Nothing about COB is in this file.
  if (ov.lqm && vn > 0) {
    // Screen-space clustering (operator design 2026-07-20): events within ~a bar
    // width (x) and ~a label height (y) of a cluster merge into ONE marker whose
    // side + label are the group NET, rendered IDENTICALLY to a single event
    // (`STACK +40`) — zooming in spreads the bars and dissolves clusters back
    // into singles, so nothing is hidden, only compacted. Net-zero → the newest
    // event's side; x anchors at the newest event's bar, y at the |dv|-weighted
    // mean price. Off-window events cull (same rule as large-trade bubbles).
    const GROUP_X = 10;
    const GROUP_Y = 14;
    const clusters: LqmCluster[] = [];
    for (const m of levels.lqm) {
      if (!inRange(m.px)) continue;
      const bi = visibleIndexForTs(vb, m.t);
      if (bi < 0) continue;
      const mx = i2x(bi);
      const my = px2y(m.px);
      const w = Math.max(1, Math.abs(m.dv));
      // MH4 splits on the SIGN rather than on `m.side`, which keeps the card's three
      // numbers adding up whatever the producer sent. `dynamics.py:443` couples the two
      // anyway, so on real data the two readings never differ.
      const stack = m.dv < 0 ? 0 : m.dv;
      const pull = m.dv < 0 ? m.dv : 0;
      let hit: LqmCluster | null = null;
      for (const c of clusters) {
        if (Math.abs(c.x - mx) <= GROUP_X && Math.abs(c.ySum / c.wSum - my) <= GROUP_Y) {
          hit = c;
          break;
        }
      }
      if (hit) {
        hit.ySum += my * w;
        hit.wSum += w;
        hit.net += m.dv;
        hit.stackSum += stack;
        hit.pullSum += pull;
        hit.count += 1;
        // `composeStackPull` walks its source backwards, so the earliest event in a
        // cluster is not the first one to reach it.
        hit.firstT = Math.min(hit.firstT, m.t);
        if (m.t >= hit.lastT) {
          hit.lastT = m.t;
          hit.lastSide = m.side;
          hit.x = mx;
        }
      } else {
        clusters.push({
          x: mx,
          ySum: my * w,
          wSum: w,
          net: m.dv,
          lastSide: m.side,
          lastT: m.t,
          stackSum: stack,
          pullSum: pull,
          count: 1,
          firstT: m.t,
        });
      }
    }
    // MIN SIZE gates the displayed cluster NET (operator 2026-07-21) — a cluster of
    // large offsetting events (e.g. +50/−50 → net 0) is dropped, unlike the retired
    // per-event filter that would have kept both and drawn a "0". The maxMarks cap is
    // then applied to the surviving clusters, newest-first — so tiny events can never
    // starve out the large marks (both are draw-side now, counting the SAME thing).
    const minNet = levels.lqmMinSize ?? 0;
    const maxMarks = levels.lqmMaxMarks ?? Infinity;
    const passesNet = clusters.filter((c) => Math.abs(c.net) >= minNet);
    // over the cap → keep the newest `maxMarks` by lastT, but DRAW in creation order
    // below (stable z-order; far-apart singles keep their original order).
    const keep =
      passesNet.length > maxMarks
        ? new Set([...passesNet].sort((a, b) => b.lastT - a.lastT).slice(0, maxMarks))
        : null;
    for (const c of clusters) {
      if (Math.abs(c.net) < minNet) continue;
      if (keep && !keep.has(c)) continue;
      const y = c.ySum / c.wSum;
      // Placed after BOTH gates, so a cluster the MIN SIZE or the maxMarks cap dropped
      // is hittable by nothing. The cluster goes by reference because it is the only
      // record of what was merged: the clustering is screen-space and lives here.
      // The triangle below spans X..X+10 around this anchor with its base at y +/- 5, so
      // its base corners are at 5 * SQRT2 and the drawn r of 5 under-states them (D468).
      pushHit?.({ x: c.x, y, r: 5, hitR: circumradius('triangle', 5), kind: 'lqm', mark: c });
      const up = c.net > 0 || (c.net === 0 && c.lastSide === 'stack');
      const col = up ? C.bull : C.bear;
      const X = c.x - 5; // triangle spans X..X+10 → centered on the anchor bar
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
      // number only (operator 2026-07-20) — the triangle already encodes stack/pull.
      x.fillText(compactSigned(c.net), X - 4, y + 3);
    }
  }
  void H;
  void padB;

  // Right-gutter chips (mockup `items` collection — kl, gex, zg). Off-range levels push
  // NOTHING (no clamped/edge-pinned chips). COB used to chip here too and no longer does
  // (G7): its size is printed in the ruled band, and the label column is the scarcest
  // space on the pane, so the same number twice is the one thing it cannot afford.
  // V9 takes the value-area trio out of this column for the same reason G7 took the
  // resting sizes: `drawProfileTags` names them at the same y, inside the band.
  //
  // UNCONDITIONALLY, by operator ruling 6 of 2026-08-18. It used to hold two conditions,
  // that the band was composed and that the profile carried no provenance marker, both so
  // the names could never disappear from the pane entirely. The marker is gone with ruling
  // 4, and the ruling took the other condition with it: the state where the trio is drawn
  // and named nowhere is reachable, accepted, and takes two deliberate settings to reach
  // (`docs/chart-gutter-redesign-plan.md:413` at `0de3030`; it was `:407` and exact at
  // `6e0f4be`, and the plan has grown since). The alternative is worse than the state it
  // guards against, because the column silently refills behind the operator's own choice.
  //
  // DE-42: `chip === false` is the per-category label toggle, decided at compose time
  // where the gear already is. It skips the chip and NOT the line, which is what makes
  // it a different control from the master overlay flag above it.
  if (ov.kl)
    levels.kl.forEach((l) => {
      if (l.va || l.chip === false) return;
      if (inRange(l.px)) pushGutter({ px: l.px, cls: l.cls, d: l.d });
    });
  if (ov.gex) {
    levels.gex.forEach((l) => { if (l.chip !== false && inRange(l.px)) pushGutter({ px: l.px, cls: l.cls, d: l.d }); });
    if (levels.zg && levels.zg.chip !== false && inRange(levels.zg.px))
      pushGutter({ px: levels.zg.px, cls: levels.zg.cls, d: levels.zg.d });
  }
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
