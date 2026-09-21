/**
 * Volume bars along the bottom of the price pane (operator 2026-09-21). An
 * overlay in the SAME pane as the candles, not a split pane: the engine has one
 * price pane and a horizontal band layout, and a second synced canvas is
 * forbidden (D22).
 *
 * The two colour modes are the feature. RETURN repeats what the candle body
 * already says, so it carries no sign risk. DELTA is `bidVolume - askVolume`,
 * and that sign is the one thing here that can be silently wrong: `bidVolume`
 * on this wire is the BUY aggressor, not the conventional at-the-bid sell
 * (D578, measured against `delta_metrics` over 1,258 five-minute windows). The
 * discriminating arm below uses a bar whose return and delta DISAGREE, because
 * a bar where they agree cannot tell the two modes apart at all.
 */

import { describe, expect, it } from 'vitest';
import { bands } from '../engine/bands';
import { defaultOverlayFlags, type DrawContext, type MinuteBar } from '../engine/types';
import { makeVolumeBarsOverlay } from './volumeBars';

const W = 800;
const H = 400;
const PAD_T = 18;
const PAD_B = 26;
/** Plot bottom — bars rise from here. */
const FLOOR = H - PAD_B;
const PLOT_H = H - PAD_T - PAD_B;

const BULL = '#00ff00';
const BEAR = '#ff0000';
const MID = '#999999';

function bar(
  time: number,
  open: number,
  close: number,
  volume: number,
  bidVolume: number,
  askVolume: number,
): MinuteBar {
  return { time, open, high: Math.max(open, close), low: Math.min(open, close), close, volume, bidVolume, askVolume };
}

interface Rect {
  x: number;
  y: number;
  w: number;
  h: number;
  fill: string;
}

/** Canvas-2d spy narrowed to what a run of filled rects touches. */
function spyCtx() {
  const rects: Rect[] = [];
  const ctx = {
    save() {},
    restore() {},
    fillRect(x: number, y: number, w: number, h: number) {
      rects.push({ x, y, w, h, fill: ctx.fillStyle });
    },
    fillStyle: '',
    globalAlpha: 1,
  };
  return { ctx: ctx as unknown as CanvasRenderingContext2D, rects };
}

/** `i2x` is `i * 10`, so the bar-slot pitch is 10 px and reads straight off. */
function dc(ctx: CanvasRenderingContext2D, vb: MinuteBar[], vol = true): DrawContext {
  return {
    ctx,
    W,
    H,
    gut: bands(W, false).chrome,
    bands: bands(W, false),
    padT: PAD_T,
    padB: PAD_B,
    FS: 9.5,
    hi: 3000,
    lo: 2000,
    px2y: (v) => v,
    i2x: (i) => i * 10,
    y2px: (y) => y,
    x2i: (px) => px / 10,
    vb,
    vo: 0,
    lastPx: 2500,
    lastTs: vb.length > 0 ? vb[vb.length - 1].time : 0,
    colors: {
      bg: '#000000',
      line: '#111111',
      ink: '#ffffff',
      mid: MID,
      low: '#555555',
      bull: BULL,
      bear: BEAR,
      acc: '#ffaa00',
      bg3: '#222222',
      warn: '#cc8800',
    },
    decimals: 1,
    tickSize: 0.1,
    levels: null,
    ov: { ...defaultOverlayFlags(), vol },
    mix: (hex, a) => `rgba(${hex},${a})`,
    fmt: (v) => String(v),
    pushGutter: () => {},
    pushHit: () => {},
  };
}

/** Which palette colour a rect was filled with, whatever alpha the mix applied. */
function hueOf(r: Rect): string {
  for (const [name, hex] of [['bull', BULL], ['bear', BEAR], ['mid', MID]] as const) {
    if (r.fill.includes(hex)) return name;
  }
  return r.fill;
}

const draw = (vb: MinuteBar[], mode: 'delta' | 'return', vol = true) => {
  const spy = spyCtx();
  makeVolumeBarsOverlay(() => ({ colorMode: mode })).draw(dc(spy.ctx, vb, vol));
  return spy.rects;
};

describe('volume bars — the master toggle', () => {
  it('draws nothing when the overlay is off', () => {
    expect(draw([bar(0, 10, 11, 100, 60, 40)], 'delta', false)).toEqual([]);
  });

  it('draws nothing with no visible bars', () => {
    expect(draw([], 'delta')).toEqual([]);
  });
});

describe('volume bars — geometry', () => {
  const vb = [
    bar(0, 10, 11, 50, 30, 20),
    bar(60, 11, 12, 200, 120, 80), // the visible max
    bar(120, 12, 11, 100, 40, 60),
  ];

  it('rises from the plot floor, one bar per visible candle', () => {
    const rects = draw(vb, 'delta');
    expect(rects).toHaveLength(3);
    for (const r of rects) expect(r.y + r.h).toBeCloseTo(FLOOR, 6);
  });

  it('scales the tallest bar to a fraction of the plot, never the whole pane', () => {
    const rects = draw(vb, 'delta');
    const tallest = Math.max(...rects.map((r) => r.h));
    // The candles have to stay readable through it, so the band is a slice of the
    // plot rather than a pane of its own. A quarter is already generous.
    expect(tallest).toBeGreaterThan(0);
    expect(tallest).toBeLessThan(PLOT_H * 0.25);
  });

  it('scales every bar against the visible MAX, so heights are proportional to volume', () => {
    const rects = draw(vb, 'delta');
    // 50 / 200 / 100 → the tallest is the 200 bar and the others are its quarter
    // and its half. A per-bar scale would make all three the same height.
    const [a, b, c] = rects.map((r) => r.h);
    expect(b).toBeGreaterThan(a);
    expect(a / b).toBeCloseTo(0.25, 6);
    expect(c / b).toBeCloseTo(0.5, 6);
  });

  it('centres each bar on its candle slot and keeps it inside the pitch', () => {
    const rects = draw(vb, 'delta');
    // `i2x` is the slot CENTRE, so a bar drawn from `i2x(i)` rather than from
    // `i2x(i) - w/2` sits a half-body right of the candle it belongs to.
    rects.forEach((r, i) => expect(r.x + r.w / 2).toBeCloseTo(i * 10, 6));
    // Narrower than the 10 px pitch, or neighbours merge into one solid band.
    for (const r of rects) expect(r.w).toBeLessThan(10);
  });

  it('draws nothing for a zero-volume bar rather than a zero-height rect', () => {
    const rects = draw([bar(0, 10, 11, 0, 0, 0), bar(60, 11, 12, 100, 60, 40)], 'delta');
    expect(rects).toHaveLength(1);
  });

  it('survives a window with no volume at all', () => {
    // A history window that never traded divides by a zero max.
    expect(draw([bar(0, 10, 11, 0, 0, 0)], 'delta')).toEqual([]);
  });

  it('lets the candles show through', () => {
    const rects = draw(vb, 'delta');
    // Opaque bars would hide the lower third of every candle they sit under,
    // which is the price action the overlay exists to sit beside.
    const alpha = Number(/,([\d.]+)\)$/.exec(rects[0].fill)?.[1]);
    expect(alpha).toBeGreaterThan(0);
    expect(alpha).toBeLessThan(1);
  });
});

describe('volume bars — colour mode', () => {
  // The whole discriminator: this bar CLOSED UP and sold. Return says green,
  // delta says red, so an implementation that ignores the mode fails one of the
  // two arms below whichever colour it happens to pick.
  const upBarSelling = bar(0, 10, 11, 100, 30, 70);
  const downBarBuying = bar(60, 12, 11, 100, 80, 20);

  it('DELTA colours by buy minus sell, not by the candle', () => {
    expect(draw([upBarSelling], 'delta').map(hueOf)).toEqual(['bear']);
    expect(draw([downBarBuying], 'delta').map(hueOf)).toEqual(['bull']);
  });

  it('RETURN colours by the candle, not by the flow', () => {
    expect(draw([upBarSelling], 'return').map(hueOf)).toEqual(['bull']);
    expect(draw([downBarBuying], 'return').map(hueOf)).toEqual(['bear']);
  });

  it('RETURN treats an unchanged close as up, exactly as the candle does', () => {
    // `close >= open` is the engine's own test (`writeOhlc`, ChartEngine's body
    // fill). A doji painted red here and green above is a disagreement on screen.
    expect(draw([bar(0, 10, 10, 100, 50, 50)], 'return').map(hueOf)).toEqual(['bull']);
  });

  it('DELTA reads bidVolume as the BUY aggressor (D578)', () => {
    // The sign that was wrong in `useStructureLive` for as long as that seed
    // existed. `bidVolume` here is buy-side volume, so bid-heavy is GREEN; the
    // conventional at-the-bid reading would paint this bar red.
    expect(draw([bar(0, 10, 10, 100, 90, 10)], 'delta').map(hueOf)).toEqual(['bull']);
  });

  it('DELTA paints a bar with no split neutral rather than guessing', () => {
    // Daily rows carry `bid_volume`/`ask_volume` as 0 when the split was never
    // stored (`normalize_daily_bar_history`). Zero minus zero is balanced, not
    // selling, and a window of them rendered red reads as heavy distribution
    // that never happened.
    expect(draw([bar(0, 10, 11, 100, 0, 0)], 'delta').map(hueOf)).toEqual(['mid']);
  });

  it('reads the gear on every draw rather than capturing it', () => {
    // The overlay is registered once per controller; a captured mode would apply
    // the trader's switch only after a remount.
    const spy = spyCtx();
    let mode: 'delta' | 'return' = 'delta';
    const overlay = makeVolumeBarsOverlay(() => ({ colorMode: mode }));
    overlay.draw(dc(spy.ctx, [upBarSelling]));
    mode = 'return';
    overlay.draw(dc(spy.ctx, [upBarSelling]));
    expect(spy.rects.map(hueOf)).toEqual(['bear', 'bull']);
  });
});
