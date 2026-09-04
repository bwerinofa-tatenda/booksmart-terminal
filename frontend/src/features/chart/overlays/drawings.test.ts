import { describe, expect, it } from 'vitest';
import { paneMaps } from '../engine/axes';
import { bands } from '../engine/bands';
import { defaultOverlayFlags, type DrawContext, type MinuteBar } from '../engine/types';
import type { Drawing } from '../../../store/drawings';
import { makeDrawingsOverlay, type DrawingsPaintState } from './drawings';

const W = 1000;
const H = 500;
const GUT = bands(0, false).chrome; // narrow-arm chrome; width-independent
const PAD_T = 10;
const PAD_B = 22;
/** Right-edge slot pad (the engine's live-following gap) — any constant works here,
 *  it just has to be the same one the expectations use. */
const SLOT_PAD = 6;

const PLOT_W = W - GUT;
const PLOT_H = H - PAD_B;

const HI = 100;
const LO = 0;

function bars(t0: number, step: number, n: number): MinuteBar[] {
  return Array.from({ length: n }, (_, i) => ({
    time: t0 + i * step,
    open: 50,
    high: 60,
    low: 40,
    close: 50,
    volume: 0,
    bidVolume: 0,
    askVolume: 0,
  }));
}

/** Canvas-2d spy recording the geometry the layer actually strokes. */
function spyCtx() {
  const segments: { x1: number; y1: number; x2: number; y2: number }[] = [];
  const clips: { w: number; h: number }[] = [];
  const arcs: { x: number; y: number; r: number }[] = [];
  const widths: number[] = [];
  const dashes: number[][] = [];
  let pendingRect: { w: number; h: number } | null = null;
  let cur: { x: number; y: number } | null = null;
  const ctx = {
    beginPath() {},
    save() {},
    restore() {},
    rect(_x: number, _y: number, w: number, h: number) {
      pendingRect = { w, h };
    },
    clip() {
      if (pendingRect) clips.push(pendingRect);
      pendingRect = null;
    },
    moveTo(x: number, y: number) {
      cur = { x, y };
    },
    lineTo(x: number, y: number) {
      if (cur) segments.push({ x1: cur.x, y1: cur.y, x2: x, y2: y });
      cur = null;
    },
    arc(x: number, y: number, r: number) {
      arcs.push({ x, y, r });
    },
    closePath() {},
    fill() {},
    stroke() {
      widths.push(ctx.lineWidth);
    },
    setLineDash(d: number[]) {
      dashes.push(d);
    },
    fillStyle: '',
    strokeStyle: '',
    lineWidth: 0,
  };
  return { ctx: ctx as unknown as CanvasRenderingContext2D, segments, clips, arcs, widths, dashes };
}

function makeDc(vb: MinuteBar[], ctx: CanvasRenderingContext2D): DrawContext {
  const slots = vb.length + SLOT_PAD;
  const maps = paneMaps({ hi: HI, lo: LO, padT: PAD_T, padB: PAD_B, H, plotW: PLOT_W, slots });
  return {
    ctx,
    W,
    H,
    gut: GUT,
    bands: bands(W, false),
    padT: PAD_T,
    padB: PAD_B,
    FS: 9.5,
    hi: HI,
    lo: LO,
    ...maps,
    vb,
    vo: 0,
    lastPx: vb.length > 0 ? vb[vb.length - 1].close : 0,
    lastTs: vb.length > 0 ? vb[vb.length - 1].time : 0,
    colors: {
      bg: '#000',
      line: '#111',
      ink: '#eee',
      mid: '#888',
      low: '#444',
      bull: '#0f0',
      bear: '#f00',
      acc: '#0ff',
      bg3: '#222',
      warn: '#ff0',
    },
    decimals: 2,
    tickSize: 0.01,
    levels: null,
    ov: defaultOverlayFlags(),
    mix: (hex) => hex,
    fmt: (v) => String(v),
    pushGutter: () => {},
    pushHit: () => {},
  };
}

const T0 = 1_700_000_000;

function state(over: Partial<DrawingsPaintState> = {}): DrawingsPaintState {
  return { drawings: [], selectedId: null, preview: null, ...over };
}

/** i2x for a given slot count — the expectation side of the arithmetic. */
function i2xFor(slots: number, i: number): number {
  return ((i + 0.5) / slots) * PLOT_W;
}

describe('drawings overlay — projection (spec §3)', () => {
  it('an hline spans the full plot width at its price', () => {
    const vb = bars(T0, 60, 40);
    const spy = spyCtx();
    const d: Drawing = { id: 'h', kind: 'hline', a: { ts: T0, px: 75 } };
    makeDrawingsOverlay(() => state({ drawings: [d] })).draw(makeDc(vb, spy.ctx));

    expect(spy.segments).toHaveLength(1);
    const s = spy.segments[0];
    expect(s.x1).toBe(0);
    expect(s.x2).toBe(PLOT_W);
    // px2y(75) with hi=100 lo=0 over the padded plot height.
    const plotH = H - PAD_T - PAD_B;
    expect(s.y1).toBeCloseTo(PAD_T + (25 / 100) * plotH, 6);
    expect(s.y2).toBe(s.y1);
  });

  it('a vline spans the full plot height at its time', () => {
    const vb = bars(T0, 60, 40);
    const spy = spyCtx();
    const d: Drawing = { id: 'v', kind: 'vline', a: { ts: T0 + 10 * 60, px: 0 } };
    makeDrawingsOverlay(() => state({ drawings: [d] })).draw(makeDc(vb, spy.ctx));

    expect(spy.segments).toHaveLength(1);
    const s = spy.segments[0];
    expect(s.y1).toBe(0);
    expect(s.y2).toBe(PLOT_H);
    expect(s.x1).toBeCloseTo(i2xFor(40 + SLOT_PAD, 10), 6);
    expect(s.x2).toBe(s.x1);
  });

  it('a ts BETWEEN two bar opens interpolates instead of snapping to a centre', () => {
    // The §3 ruling. 5M bars; the anchor sits exactly halfway between bar 6 and bar 7,
    // so its x must sit strictly between the two bar centres — a snap would put it on
    // one of them, a ±half-slot error at every timeframe.
    const vb = bars(T0, 300, 20);
    const spy = spyCtx();
    const d: Drawing = { id: 'v', kind: 'vline', a: { ts: T0 + 6 * 300 + 150, px: 0 } };
    makeDrawingsOverlay(() => state({ drawings: [d] })).draw(makeDc(vb, spy.ctx));

    const slots = 20 + SLOT_PAD;
    const x = spy.segments[0].x1;
    expect(x).toBeGreaterThan(i2xFor(slots, 6));
    expect(x).toBeLessThan(i2xFor(slots, 7));
    expect(x).toBeCloseTo(i2xFor(slots, 6.5), 6);
  });
});

describe('drawings overlay — a timeframe change keeps a line on its price/time (§3)', () => {
  // The SAME wall-clock window, bucketed two ways: 60 × 1M bars and 12 × 5M bars.
  // The anchor is a fixed (ts, price); an index anchor would land on a different
  // instant after the re-bucket (index 30 on 1M is not index 30 on 5M).
  const TS = T0 + 30 * 60; // exactly on 1M bar 30, and on 5M bar 6
  const PX = 75;
  const d: Drawing = { id: 't', kind: 'trend', a: { ts: TS, px: PX }, b: { ts: TS + 600, px: PX } };

  function drawOn(step: number, n: number) {
    const spy = spyCtx();
    makeDrawingsOverlay(() => state({ drawings: [d] })).draw(makeDc(bars(T0, step, n), spy.ctx));
    return { seg: spy.segments[0], slots: n + SLOT_PAD };
  }

  it('the price is pixel-identical across the re-bucket', () => {
    const fine = drawOn(60, 60);
    const coarse = drawOn(300, 12);
    expect(coarse.seg.y1).toBe(fine.seg.y1);
    expect(coarse.seg.y2).toBe(fine.seg.y2);
  });

  it('each end still lands on the bar that CONTAINS its timestamp, on both', () => {
    const fine = drawOn(60, 60);
    const coarse = drawOn(300, 12);
    // 1M: TS is bar 30, TS+600 is bar 40. 5M: bar 6 and bar 8.
    expect(fine.seg.x1).toBeCloseTo(i2xFor(fine.slots, 30), 6);
    expect(fine.seg.x2).toBeCloseTo(i2xFor(fine.slots, 40), 6);
    expect(coarse.seg.x1).toBeCloseTo(i2xFor(coarse.slots, 6), 6);
    expect(coarse.seg.x2).toBeCloseTo(i2xFor(coarse.slots, 8), 6);
  });
});

describe('drawings overlay — clip, do not cull (§3)', () => {
  it('a trend line with BOTH anchors off-window still strokes, clipped to the plot', () => {
    const vb = bars(T0, 60, 40);
    const spy = spyCtx();
    // one end a day before the window, the other an hour after it
    const d: Drawing = {
      id: 't',
      kind: 'trend',
      a: { ts: T0 - 86_400, px: 20 },
      b: { ts: T0 + 40 * 60 + 3600, px: 80 },
    };
    makeDrawingsOverlay(() => state({ drawings: [d] })).draw(makeDc(vb, spy.ctx));

    expect(spy.segments).toHaveLength(1); // NOT culled the way a pin would be
    expect(spy.segments[0].x1).toBeLessThan(0); // extrapolated left, off-pane
    expect(spy.segments[0].x2).toBeGreaterThan(PLOT_W); // extrapolated right, off-pane
    // and the clip is what keeps it off the price gutter + time axis
    expect(spy.clips).toEqual([{ w: PLOT_W, h: PLOT_H }]);
  });

  it('an hline whose price is outside the visible y range still strokes', () => {
    const vb = bars(T0, 60, 40);
    const spy = spyCtx();
    const d: Drawing = { id: 'h', kind: 'hline', a: { ts: T0, px: 5000 } };
    makeDrawingsOverlay(() => state({ drawings: [d] })).draw(makeDc(vb, spy.ctx));

    expect(spy.segments).toHaveLength(1);
    expect(spy.segments[0].y1).toBeLessThan(0);
  });

  it('nothing to paint touches the context at all', () => {
    const spy = spyCtx();
    makeDrawingsOverlay(() => state()).draw(makeDc(bars(T0, 60, 40), spy.ctx));
    expect(spy.segments).toHaveLength(0);
    expect(spy.clips).toHaveLength(0);
  });
});

describe('drawings overlay — selection affordances (§2)', () => {
  const vb = bars(T0, 60, 40);
  const trend: Drawing = {
    id: 't',
    kind: 'trend',
    a: { ts: T0 + 5 * 60, px: 40 },
    b: { ts: T0 + 25 * 60, px: 60 },
  };
  const hline: Drawing = { id: 'h', kind: 'hline', a: { ts: T0, px: 50 } };

  it('unselected draws no handles', () => {
    const spy = spyCtx();
    makeDrawingsOverlay(() => state({ drawings: [trend] })).draw(makeDc(vb, spy.ctx));
    expect(spy.arcs).toHaveLength(0);
  });

  it('a selected trend draws exactly two endpoint handles, on its ends', () => {
    const spy = spyCtx();
    makeDrawingsOverlay(() => state({ drawings: [trend], selectedId: 't' })).draw(makeDc(vb, spy.ctx));
    expect(spy.arcs).toHaveLength(2);
    const seg = spy.segments[0];
    expect(spy.arcs[0].x).toBeCloseTo(seg.x1, 6);
    expect(spy.arcs[0].y).toBeCloseTo(seg.y1, 6);
    expect(spy.arcs[1].x).toBeCloseTo(seg.x2, 6);
    expect(spy.arcs[1].y).toBeCloseTo(seg.y2, 6);
  });

  it('a selected hline gets NO handles — the whole line is the handle', () => {
    const spy = spyCtx();
    makeDrawingsOverlay(() => state({ drawings: [hline], selectedId: 'h' })).draw(makeDc(vb, spy.ctx));
    expect(spy.arcs).toHaveLength(0);
  });

  it('the selected line strokes thicker than the rest', () => {
    const spy = spyCtx();
    makeDrawingsOverlay(() => state({ drawings: [hline, trend], selectedId: 't' })).draw(
      makeDc(vb, spy.ctx),
    );
    expect(spy.widths.slice(0, 2)).toEqual([1.5, 2]);
  });

  it('the preview strokes dashed and is NOT hit-testable', () => {
    const spy = spyCtx();
    const layer = makeDrawingsOverlay(() => state({ preview: hline }));
    layer.draw(makeDc(vb, spy.ctx));
    expect(spy.segments).toHaveLength(1);
    expect(spy.dashes).toEqual([[4, 3], []]); // set, then cleared for the next overlay
    // Ink must reach a preview-ONLY draw too: the assignment sits before the
    // committed-stroke loop, and moving it inside would leave this path unset.
    expect(spy.ctx.strokeStyle).toBe('#eee');
    expect(layer.hitTest(300, spy.segments[0].y1)).toBeNull();
  });
});

describe('drawings overlay — hit-test reads the painted geometry (§1/§2)', () => {
  const vb = bars(T0, 60, 40);
  const hline: Drawing = { id: 'h', kind: 'hline', a: { ts: T0, px: 50 } };
  const trend: Drawing = {
    id: 't',
    kind: 'trend',
    a: { ts: T0 + 5 * 60, px: 40 },
    b: { ts: T0 + 25 * 60, px: 60 },
  };

  function layerWith(drawings: Drawing[]) {
    const spy = spyCtx();
    const layer = makeDrawingsOverlay(() => state({ drawings }));
    layer.draw(makeDc(vb, spy.ctx));
    return { layer, spy };
  }

  it('hits a body within 6 px and misses beyond it', () => {
    const { layer, spy } = layerWith([hline]);
    const y = spy.segments[0].y1;
    expect(layer.hitTest(400, y + 5)).toEqual({ id: 'h', part: 'body' });
    expect(layer.hitTest(400, y + 7)).toBeNull();
  });

  it('an endpoint beats the body it sits on', () => {
    const { layer, spy } = layerWith([trend]);
    const seg = spy.segments[0];
    // dead on the 'a' end — also within 6 px of the body, which must NOT win
    expect(layer.hitTest(seg.x1, seg.y1)).toEqual({ id: 't', part: 'a' });
    expect(layer.hitTest(seg.x2, seg.y2)).toEqual({ id: 't', part: 'b' });
    // the midpoint is body
    expect(layer.hitTest((seg.x1 + seg.x2) / 2, (seg.y1 + seg.y2) / 2)).toEqual({
      id: 't',
      part: 'body',
    });
  });

  it('the endpoint tolerance is wider than the body tolerance', () => {
    const { layer, spy } = layerWith([trend]);
    const seg = spy.segments[0];
    // 7 px straight up from the 'a' end: past the 6 px body tolerance, inside the 8 px handle
    expect(layer.hitTest(seg.x1, seg.y1 - 7)).toEqual({ id: 't', part: 'a' });
    expect(layer.hitTest(seg.x1, seg.y1 - 9)).toBeNull();
  });

  it('topmost wins when two drawings overlap', () => {
    const under: Drawing = { id: 'under', kind: 'hline', a: { ts: T0, px: 50 } };
    const over: Drawing = { id: 'over', kind: 'hline', a: { ts: T0, px: 50 } };
    const { layer, spy } = layerWith([under, over]);
    expect(layer.hitTest(400, spy.segments[0].y1)).toEqual({ id: 'over', part: 'body' });
  });

  it('a press past a trend line’s END is a miss, not a hit on its infinite line', () => {
    const { layer, spy } = layerWith([trend]);
    const seg = spy.segments[0];
    // on the line's continuation, well beyond the 'b' end
    const dx = seg.x2 - seg.x1;
    const dy = seg.y2 - seg.y1;
    expect(layer.hitTest(seg.x2 + dx * 0.3, seg.y2 + dy * 0.3)).toBeNull();
  });

  it('a press in the price gutter or on the time axis is never a hit', () => {
    const { layer, spy } = layerWith([hline]);
    const y = spy.segments[0].y1;
    expect(layer.hitTest(PLOT_W + 20, y)).toBeNull(); // in the gutter
    expect(layer.hitTest(400, PLOT_H + 5)).toBeNull(); // on the time axis
  });

  it('hit-testing before any draw is a miss, not a throw', () => {
    const layer = makeDrawingsOverlay(() => state({ drawings: [hline] }));
    expect(layer.hitTest(400, 250)).toBeNull();
  });

  it('the cache follows a pan — the same drawing, a new x', () => {
    const spy = spyCtx();
    const layer = makeDrawingsOverlay(() => state({ drawings: [trend] }));
    layer.draw(makeDc(vb, spy.ctx));
    const before = spy.segments[0].x1;
    // pan: the visible slice now starts 5 bars later, so the anchor moves left
    layer.draw(makeDc(bars(T0 + 5 * 60, 60, 40), spy.ctx));
    const after = spy.segments[1].x1;
    expect(after).toBeLessThan(before);
    expect(layer.hitTest(before, spy.segments[1].y1)).not.toEqual({ id: 't', part: 'a' });
    expect(layer.hitTest(after, spy.segments[1].y1)).toEqual({ id: 't', part: 'a' });
  });
});

describe('drawings overlay — stroke colour (operator 2026-08-22)', () => {
  const vb = bars(T0, 60, 40);

  it('lines stroke with ink, not the accent', () => {
    const spy = spyCtx();
    const d: Drawing = { id: 'h', kind: 'hline', a: { ts: T0, px: 50 } };
    makeDrawingsOverlay(() => state({ drawings: [d] })).draw(makeDc(vb, spy.ctx));
    expect(spy.ctx.strokeStyle).toBe('#eee'); // colors.ink; the accent fixture is '#0ff'
  });

  it('selected-trend handles fill with ink and outline in bg', () => {
    const spy = spyCtx();
    const trend: Drawing = {
      id: 't',
      kind: 'trend',
      a: { ts: T0 + 5 * 60, px: 40 },
      b: { ts: T0 + 25 * 60, px: 60 },
    };
    makeDrawingsOverlay(() => state({ drawings: [trend], selectedId: 't' })).draw(
      makeDc(vb, spy.ctx),
    );
    expect(spy.ctx.fillStyle).toBe('#eee'); // colors.ink
    expect(spy.ctx.strokeStyle).toBe('#000'); // colors.bg — the handle outline, set last
  });
});
