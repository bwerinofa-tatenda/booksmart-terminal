import { describe, expect, it } from 'vitest';
import { defaultOverlayFlags, type DrawContext, type MinuteBar, type OverlayFlags } from '../engine/types';
import { makeLargeTradesOverlay } from './largeTrades';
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
