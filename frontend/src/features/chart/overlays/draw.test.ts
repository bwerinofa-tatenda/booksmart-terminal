import { describe, expect, it } from 'vitest';
import { defaultOverlayFlags, type DrawContext, type MinuteBar, type OverlayFlags } from '../engine/types';
import { makeLargeTradesOverlay } from './largeTrades';
import { drawLevelLines } from '../engine/levelsOverlay';
import type { LevelLine, LevelsData } from '../engine/types';
import { makePinsOverlay } from './pins';
import type { LargeTradesGear, PinsGear } from '../../../store/overlaySettings';

const bar = (time: number): MinuteBar => ({
  time,
  open: 1,
  high: 1,
  low: 1,
  close: 1,
  volume: 0,
  bidVolume: 0,
  askVolume: 0,
});

/** Minimal canvas-2d spy capturing the calls the overlays make. */
function spyCtx() {
  const arcs: number[] = [];
  const texts: string[] = [];
  const moves: { x: number; y: number }[] = [];
  let rects = 0;
  const ctx = {
    beginPath() {},
    arc(_x: number, _y: number, r: number) {
      arcs.push(r);
    },
    rect() {
      rects += 1;
    },
    moveTo(x: number, y: number) {
      moves.push({ x, y });
    },
    lineTo() {},
    closePath() {},
    fill() {},
    stroke() {},
    fillText(t: string) {
      texts.push(t);
    },
    fillStyle: '',
    strokeStyle: '',
    lineWidth: 0,
    font: '',
    textAlign: '',
  };
  return {
    ctx: ctx as unknown as CanvasRenderingContext2D,
    arcs,
    texts,
    moves,
    get rects() {
      return rects;
    },
  };
}

function dc(ctx: CanvasRenderingContext2D, ov: Partial<OverlayFlags>): DrawContext {
  return {
    ctx,
    W: 800,
    H: 400,
    gut: 136,
    padT: 18,
    padB: 26,
    FS: 9.5,
    hi: 3000,
    lo: 2000,
    px2y: (v) => v,
    i2x: (i) => i * 10,
    vb: [bar(100), bar(200), bar(300)],
    vo: 0,
    colors: {
      bg: '#000000',
      line: '#111111',
      ink: '#ffffff',
      mid: '#999999',
      low: '#555555',
      bull: '#00ff00',
      bear: '#ff0000',
      acc: '#ffaa00',
      bg3: '#222222',
      warn: '#cc8800',
    },
    decimals: 1,
    levels: null,
    ov: { ...defaultOverlayFlags(), ...ov },
    mix: (hex, a) => `rgba(${hex},${a})`,
    fmt: (v) => String(v),
    pushGutter: () => {},
  };
}

const ltGear = (over: Partial<LargeTradesGear> = {}): LargeTradesGear => ({
  minPrintSize: 0,
  sizeMode: 'relative',
  staticPx: 8,
  ftBadges: true,
  ...over,
});

describe('largeTrades overlay (D10)', () => {
  it('respects the master toggle (ov.lt=false → no draw)', () => {
    const s = spyCtx();
    makeLargeTradesOverlay(() => ({
      marks: [{ ts: 150, tradeId: 'a', price: 2650, volume: 100, side: 'B', threshold: 10 }],
      ftIds: new Set(),
      gear: ltGear(),
    })).draw(dc(s.ctx, { lt: false }));
    expect(s.arcs).toHaveLength(0);
  });

  it('sizes bubbles relative-in-view (maxSameKindInView) + labels ≥3×threshold', () => {
    const s = spyCtx();
    makeLargeTradesOverlay(() => ({
      marks: [
        { ts: 150, tradeId: 'a', price: 2650, volume: 100, side: 'B', threshold: 10 },
        { ts: 250, tradeId: 'b', price: 2651, volume: 25, side: 'S', threshold: 10 },
      ],
      ftIds: new Set(),
      gear: ltGear(),
    })).draw(dc(s.ctx, { lt: true }));
    const radii = [...s.arcs].sort((x, y) => x - y);
    expect(radii[0]).toBeCloseTo(11, 5); // 22·sqrt(25/100)
    expect(radii[1]).toBe(22); // 22·sqrt(100/100)
    expect(s.texts).toContain('100'); // volume 100 ≥ 3×10 → size label
  });

  it('static mode uses the gear px', () => {
    const s = spyCtx();
    makeLargeTradesOverlay(() => ({
      marks: [{ ts: 150, tradeId: 'a', price: 2650, volume: 100, side: 'B', threshold: 10 }],
      ftIds: new Set(),
      gear: ltGear({ sizeMode: 'static', staticPx: 9 }),
    })).draw(dc(s.ctx, { lt: true }));
    expect(s.arcs[0]).toBe(9);
  });
});

const pinsGear = (over: Partial<PinsGear> = {}): PinsGear => ({
  absorption: true,
  sweeps: true,
  reactions: true,
  signals: true,
  sizeMode: 'static',
  ...over,
});

describe('pins overlay (glyph map)', () => {
  it('ov.pins=false → nothing drawn', () => {
    const s = spyCtx();
    makePinsOverlay(() => ({
      absorption: [{ ts: 150, price: 2650, side: 'B', volume: 100 }],
      sweeps: [],
      reactions: [],
      signals: [],
      gear: pinsGear(),
    })).draw(dc(s.ctx, { pins: false }));
    expect(s.rects).toBe(0);
    expect(s.arcs).toHaveLength(0);
  });

  it('absorption → square (rect), signal → arrow (triangle, no arc); per-type gating', () => {
    const s = spyCtx();
    makePinsOverlay(() => ({
      absorption: [{ ts: 150, price: 2650, side: 'B', volume: 100 }],
      sweeps: [],
      reactions: [],
      signals: [{ ts: 250, price: 2651, dir: 'B' }],
      gear: pinsGear({ sweeps: false, reactions: false }),
    })).draw(dc(s.ctx, { pins: true }));
    expect(s.rects).toBe(1); // one absorption square
    expect(s.arcs).toHaveLength(0); // signals are arrows, not circles
    expect(s.moves).toHaveLength(1); // one signal-arrow triangle
  });

  it('signal glyph: BUY → up-arrow (apex above), SELL → down-arrow (apex below)', () => {
    // px2y = identity, so the apex y is price ± STATIC_PX(8).
    const buy = spyCtx();
    makePinsOverlay(() => ({
      absorption: [],
      sweeps: [],
      reactions: [],
      signals: [{ ts: 250, price: 2651, dir: 'B' }],
      gear: pinsGear(),
    })).draw(dc(buy.ctx, { pins: true }));
    expect(buy.moves[0].y).toBe(2651 - 8); // up-arrow apex ABOVE the price

    const sell = spyCtx();
    makePinsOverlay(() => ({
      absorption: [],
      sweeps: [],
      reactions: [],
      signals: [{ ts: 250, price: 2651, dir: 'S' }],
      gear: pinsGear(),
    })).draw(dc(sell.ctx, { pins: true }));
    expect(sell.moves[0].y).toBe(2651 + 8); // down-arrow apex BELOW the price
  });
});

describe('drawLevelLines \u2014 measurement-anchored start x + per-line alpha (2026-07-19)', () => {
  const mkCtx = () => {
    const moves: { x: number; y: number }[] = [];
    const strokes: string[] = [];
    const ctx = {
      beginPath() {},
      moveTo(x: number, y: number) {
        moves.push({ x, y });
      },
      lineTo() {},
      stroke() {
        strokes.push(String((this as { strokeStyle?: unknown }).strokeStyle ?? ''));
      },
      save() {},
      restore() {},
      setLineDash() {},
      strokeStyle: '',
      lineWidth: 0,
    };
    return { ctx: ctx as unknown as CanvasRenderingContext2D, moves, strokes };
  };
  const lv = (kl: LevelLine[], gex: LevelLine[] = [], zg: LevelLine | null = null): LevelsData => ({
    kl,
    gex,
    zg,
    cob: [],
    lqm: [],
    lts: [],
  });

  // dc(): vb = [bar(100), bar(200), bar(300)], i2x = i * 10.
  it('anchors at the bucket containing fromTime; clamps left; skips right-of-window', () => {
    const s = mkCtx();
    const d = dc(s.ctx, { kl: true });
    d.levels = lv([
      { px: 2650, cls: 'res', d: 'A', fromTime: 200 }, // exact bar 1 -> x = 10
      { px: 2651, cls: 'res', d: 'B', fromTime: 250 }, // inside bucket 1 -> x = 10
      { px: 2652, cls: 'res', d: 'C', fromTime: 50 }, // before window -> clamp x = 0
      { px: 2653, cls: 'res', d: 'D' }, // no anchor -> full width x = 0
      { px: 2654, cls: 'res', d: 'E', fromTime: 999 }, // right of newest visible -> skipped
    ]);
    drawLevelLines(d);
    expect(s.moves.map((m) => m.x)).toEqual([10, 10, 0, 0]);
  });

  it('per-line alpha (liquidity brightness) reaches the stroke; default 0.55 otherwise', () => {
    const s = mkCtx();
    const d = dc(s.ctx, { kl: true });
    d.levels = lv([
      { px: 2650, cls: 'res', d: 'BRIGHT', alpha: 0.85 },
      { px: 2651, cls: 'res', d: 'DIM', alpha: 0.35 },
      { px: 2652, cls: 'res', d: 'DEFAULT' },
    ]);
    drawLevelLines(d);
    expect(s.strokes).toEqual(['rgba(#ff0000,0.85)', 'rgba(#ff0000,0.35)', 'rgba(#ff0000,0.55)']);
  });

  it('GEX walls + zero-\u03b3 honor fromTime (session-anchored options field)', () => {
    const s = mkCtx();
    const d = dc(s.ctx, { kl: false, gex: true });
    d.levels = lv(
      [],
      [{ px: 2670, cls: 'gex', d: 'CALL WALL', fromTime: 200 }],
      { px: 2652, cls: 'zg', d: 'ZG', fromTime: 250 },
    );
    drawLevelLines(d);
    expect(s.moves.map((m) => m.x)).toEqual([10, 10]);
  });
});

describe('drawLevelLines \u2014 heatline + history segments (2026-07-19)', () => {
  const mk = () => {
    const moves: { x: number; y: number }[] = [];
    const linesTo: { x: number; y: number }[] = [];
    const strokes: string[] = [];
    const texts: string[] = [];
    const ctx = {
      beginPath() {},
      moveTo(x: number, y: number) {
        moves.push({ x, y });
      },
      lineTo(x: number, y: number) {
        linesTo.push({ x, y });
      },
      stroke() {
        strokes.push(String((this as { strokeStyle?: unknown }).strokeStyle ?? ''));
      },
      fillText(t: string) {
        texts.push(t);
      },
      save() {},
      restore() {},
      setLineDash() {},
      strokeStyle: '',
      fillStyle: '',
      font: '',
      textAlign: '',
      lineWidth: 0,
    };
    return { ctx: ctx as unknown as CanvasRenderingContext2D, moves, linesTo, strokes, texts };
  };
  const lv = (kl: LevelLine[], hist: LevelLine[] = []): LevelsData => ({
    kl,
    hist,
    gex: [],
    zg: null,
    cob: [],
    lqm: [],
    lts: [],
  });

  it('heatline draws step segments with per-sample alphas (last holds to the axis)', () => {
    const s = mk();
    const d = dc(s.ctx, { kl: true });
    d.levels = lv([
      {
        px: 2650,
        cls: 'res',
        d: 'HEAT',
        fromTime: 100,
        alpha: 0.5,
        heat: [
          { t: 100, a: 0.4 },
          { t: 200, a: 0.6 },
          { t: 300, a: 0.8 },
        ],
      },
    ]);
    drawLevelLines(d);
    // vb = bars at 100/200/300, i2x = i*10 -> segment starts at x 0/10/20.
    expect(s.moves.map((m) => m.x)).toEqual([0, 10, 20]);
    expect(s.linesTo.map((m) => m.x)).toEqual([10, 20, 800 - 136]); // last runs to the axis
    expect(s.strokes).toEqual(['rgba(#ff0000,0.4)', 'rgba(#ff0000,0.6)', 'rgba(#ff0000,0.8)']);
  });

  it('history segments draw bounded [fromTime, toTime]; narrow segments skip the mini-label', () => {
    const s = mk();
    const d = dc(s.ctx, { kl: true });
    d.levels = lv([], [{ px: 2650, cls: 'sup', d: 'POC', alpha: 0.3, fromTime: 200, toTime: 300 }]);
    drawLevelLines(d);
    expect(s.moves.map((m) => m.x)).toEqual([10]);
    expect(s.linesTo.map((m) => m.x)).toEqual([20]); // bounded, NOT the axis
    expect(s.strokes).toEqual(['rgba(#00ff00,0.3)']);
    expect(s.texts).toHaveLength(0); // 10px wide < 60 -> no label
  });

  it('wide history segments render the left-end mini-label; hist pushes NO gutter chips', () => {
    const s = mk();
    const chips: unknown[] = [];
    const base = dc(s.ctx, { kl: true });
    const d = { ...base, i2x: (i: number) => i * 40, pushGutter: (g: unknown) => chips.push(g) };
    d.levels = lv([], [{ px: 2650, cls: 'res', d: 'S-HIGH', alpha: 0.3, fromTime: 100, toTime: 300 }]);
    drawLevelLines(d);
    expect(s.texts).toEqual(['S-HIGH']); // 0 -> 80px wide >= 60 -> labeled
    expect(chips).toHaveLength(0); // history segments never chip the axis
  });

  it('a history segment entirely left of the visible window is skipped', () => {
    const s = mk();
    const d = dc(s.ctx, { kl: true });
    d.levels = lv([], [{ px: 2650, cls: 'sup', d: 'POC', alpha: 0.3, fromTime: 10, toTime: 50 }]);
    drawLevelLines(d);
    expect(s.moves).toHaveLength(0);
  });
});

describe('drawLevelLines — time-anchored stack/pull marks + stroke width (2026-07-20)', () => {
  const mk = () => {
    const moves: { x: number; y: number }[] = [];
    const texts: string[] = [];
    const widths: number[] = [];
    const ctx = {
      beginPath() {},
      moveTo(x: number, y: number) {
        moves.push({ x, y });
      },
      lineTo() {},
      closePath() {},
      fill() {},
      stroke() {
        widths.push((this as { lineWidth?: number }).lineWidth ?? 0);
      },
      fillText(t: string) {
        texts.push(t);
      },
      save() {},
      restore() {},
      setLineDash() {},
      strokeStyle: '',
      fillStyle: '',
      font: '',
      textAlign: '',
      lineWidth: 0,
    };
    return { ctx: ctx as unknown as CanvasRenderingContext2D, moves, texts, widths };
  };
  const lvx = (over: Partial<LevelsData>): LevelsData => ({
    kl: [],
    gex: [],
    zg: null,
    cob: [],
    lqm: [],
    lts: [],
    ...over,
  });

  it('far-apart events render individually at their bars; off-window events cull', () => {
    const s = mk();
    const d = dc(s.ctx, { lqm: true });
    d.levels = lvx({
      lqm: [
        { px: 2650, side: 'stack', dv: 12, t: 200 }, // bar 1 (x 10) -> triangle from 5
        { px: 2900, side: 'pull', dv: -9, t: 350 }, // developing bucket -> bar 2, from 15
        { px: 2670, side: 'stack', dv: 5, t: 400 }, // at the next bucket start -> culled
        { px: 2680, side: 'pull', dv: -3, t: 50 }, // before the window -> culled
      ],
    });
    drawLevelLines(d);
    expect(s.moves.map((m) => m.x)).toEqual([5, 15]);
    expect(s.texts).toEqual(['+12', '−9']); // number only — the triangle encodes the side
  });

  it('a same-bar close-price burst clusters into ONE marker with the NET (weighted y)', () => {
    const s = mk();
    const d = dc(s.ctx, { lqm: true });
    d.levels = lvx({
      lqm: [
        { px: 2650, side: 'stack', dv: 30, t: 210 },
        { px: 2652, side: 'pull', dv: -10, t: 220 },
        { px: 2654, side: 'stack', dv: 20, t: 230 },
      ],
    });
    drawLevelLines(d);
    expect(s.moves).toHaveLength(1); // one triangle, not three
    expect(s.moves[0].x).toBe(5); // all in bar 1 -> anchored there
    // |dv|-weighted mean price = (2650*30 + 2652*10 + 2654*20) / 60 ≈ 2651.667; stack tri moveTo y+5.
    expect(s.moves[0].y).toBeCloseTo(2651.667 + 5, 2);
    expect(s.texts).toEqual(['+40']); // the net — same format as a single event
  });

  it('a net-negative mixed cluster renders as PULL with the net', () => {
    const s = mk();
    const d = dc(s.ctx, { lqm: true });
    d.levels = lvx({
      lqm: [
        { px: 2650, side: 'stack', dv: 10, t: 210 },
        { px: 2651, side: 'pull', dv: -25, t: 220 },
      ],
    });
    drawLevelLines(d);
    expect(s.texts).toEqual(['−15']);
    expect(s.moves).toHaveLength(1);
  });

  it('lqmMinSize drops clusters whose NET is below threshold (big offsetting pairs vanish)', () => {
    // operator 2026-07-21 "(net) min size": the threshold gates the displayed NET,
    // not raw events — a +50/−50 pair (each large) nets 0 and is dropped, while a
    // separate +40 cluster survives. Same-bar, far-apart prices → distinct clusters.
    const s = mk();
    const d = dc(s.ctx, { lqm: true });
    d.levels = lvx({
      lqmMinSize: 10,
      lqm: [
        { px: 2650, side: 'stack', dv: 50, t: 210 }, // ┐ same price/bar → one cluster,
        { px: 2650, side: 'pull', dv: -50, t: 220 }, // ┘ net 0 → below 10 → dropped
        { px: 2900, side: 'stack', dv: 40, t: 215 }, // far in price → own cluster, net 40 → kept
      ],
    });
    drawLevelLines(d);
    expect(s.texts).toEqual(['+40']); // only the above-threshold net renders
    expect(s.moves).toHaveLength(1);
  });

  it('lqmMaxMarks caps the DRAWN clusters to the newest N (tiny events cannot starve large marks)', () => {
    // cap is draw-side (post-cluster, post-net) so it counts what is displayed; the
    // oldest surviving cluster is dropped, the rest draw in creation order.
    const s = mk();
    const d = dc(s.ctx, { lqm: true });
    d.levels = lvx({
      lqmMaxMarks: 2,
      lqm: [
        { px: 2650, side: 'stack', dv: 30, t: 210 }, // oldest cluster → dropped by the cap
        { px: 2750, side: 'stack', dv: 40, t: 220 }, // kept
        { px: 2850, side: 'pull', dv: -50, t: 230 }, // newest → kept
      ],
    });
    drawLevelLines(d);
    expect(s.moves).toHaveLength(2); // only 2 of 3 clusters drawn
    expect(s.texts).toEqual(['+40', '−50']); // creation order among the kept; oldest (+30) dropped
  });

  it('LevelLine.w flows to the stroke width (thick high-liquidity lines)', () => {
    const s = mk();
    const d = dc(s.ctx, { kl: true });
    d.levels = lvx({
      kl: [
        { px: 2650, cls: 'res', d: 'A', w: 2 },
        { px: 2660, cls: 'sup', d: 'B' },
      ],
    });
    drawLevelLines(d);
    expect(s.widths).toEqual([2, 1]);
  });
});
