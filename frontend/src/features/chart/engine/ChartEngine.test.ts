import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { ChartEngine, PAD_B, PAD_T, TIME_CHIP_ROW } from './ChartEngine';
import { BAND_ROW } from '../overlays/pins';
import { isMajorRow } from './axes';
import { PROFILE_W, bands } from './bands';
import { defaultOverlayFlags } from './types';
import type {
  BandEntry,
  HitContext,
  HoverHit,
  LevelLine,
  LevelsData,
  MarkHit,
  MinuteBar,
  OverlayFlags,
  PointerClient,
} from './types';
import type { NewsGroup, NewsPinLive } from '../overlays/data';
import type { SessionSpec } from '../../../types/hello';
import type { RafLike } from './scheduler';
import golden from '../../../test/fixtures/mockup-golden.json';

const noopRaf: RafLike = { request: () => 1, cancel: () => undefined };

interface Harness {
  engine: ChartEngine;
  canvas: HTMLCanvasElement;
  wrap: HTMLElement;
  gutter: HTMLElement;
}

let live: ChartEngine | null = null;

function makeEngine(w = 800, h = 400, raf: RafLike = noopRaf): Harness {
  const canvas = document.createElement('canvas');
  const wrap = document.createElement('div');
  const gutter = document.createElement('div');
  Object.defineProperty(wrap, 'clientWidth', { value: w, configurable: true });
  Object.defineProperty(wrap, 'clientHeight', { value: h, configurable: true });
  document.body.append(wrap, canvas, gutter);
  const engine = new ChartEngine({ canvas, wrap, gutter, raf });
  engine.setSeeded(true); // hand back a seeded engine (post-history-load state)
  live = engine;
  return { engine, canvas, wrap, gutter };
}

afterEach(() => {
  live?.destroy();
  live = null;
  document.body.innerHTML = '';
});

const bar = (time: number): MinuteBar => ({ time, open: 1, high: 1, low: 1, close: 1, volume: 0, bidVolume: 0, askVolume: 0 });

/** Bar-slots a horizontal drag of `dx` px covers, at `slots` visible slots in an 800 px
 *  pane. The plot width comes from `bands()` (G4) rather than from a written-down
 *  constant, so widening the chrome moves these expectations instead of breaking them. */
const dragSlots = (dx: number, slots: number): number =>
  Math.round(dx / (bands(800, false).plotW / slots));

/** Give the (jsdom) canvas a real bounding box so pointer math has a plot width. */
function stubRect(canvas: HTMLCanvasElement, w: number, h: number, left = 0, top = 0): void {
  // The origin defaults to (0, 0), where `clientX - r.left` and `clientX` are the same
  // number and no arm using it can tell a canvas-relative pointer from a viewport one.
  // Pass a real origin to pin the subtraction; see the crosshair-chip arm below.
  canvas.getBoundingClientRect = () =>
    ({ x: left, y: top, left, top, right: left + w, bottom: top + h,
       width: w, height: h, toJSON() {} }) as DOMRect;
}

/** A pointer-ish event jsdom reliably carries clientX/clientY/button through
 *  (MouseEvent init is honored; PointerEvent's is not across jsdom versions). */
function ptr(
  type: string, clientX: number, clientY: number,
  pointerType = 'mouse', pointerId = 1, button = 0,
): PointerEvent {
  const e = new MouseEvent(type, { clientX, clientY, button, bubbles: true, cancelable: true });
  Object.defineProperty(e, 'pointerId', { value: pointerId, configurable: true });
  Object.defineProperty(e, 'pointerType', { value: pointerType, configurable: true });
  return e as unknown as PointerEvent;
}

/** An engine whose canvas 2D context records `fillRect` calls (candle bodies) so a
 *  test can read back the newest candle's x-position (the FIX 3 right-edge gap).
 *
 *  `gradients` counts `createLinearGradient`, which the draw pass calls in exactly one
 *  place: the line chart's fill under the price. It is the line branch's `plotFills`. */
function recordingEngine(w: number, h: number, raf: RafLike = noopRaf): {
  engine: ChartEngine;
  fills: Array<{ x: number; wid: number }>;
  gradients: () => number;
} {
  const canvas = document.createElement('canvas');
  const wrap = document.createElement('div');
  const gutter = document.createElement('div');
  Object.defineProperty(wrap, 'clientWidth', { value: w, configurable: true });
  Object.defineProperty(wrap, 'clientHeight', { value: h, configurable: true });
  document.body.append(wrap, canvas, gutter);
  const fills: Array<{ x: number; wid: number }> = [];
  let gradients = 0;
  const grad = { addColorStop: () => undefined };
  const ctx = {
    setTransform: () => undefined, clearRect: () => undefined, beginPath: () => undefined,
    closePath: () => undefined, moveTo: () => undefined, lineTo: () => undefined, arc: () => undefined,
    rect: () => undefined, roundRect: () => undefined, fill: () => undefined, stroke: () => undefined,
    fillRect: (x: number, _y: number, wid: number) => { fills.push({ x, wid }); },
    strokeRect: () => undefined, fillText: () => undefined, setLineDash: () => undefined,
    save: () => undefined, restore: () => undefined, translate: () => undefined, scale: () => undefined,
    measureText: () => ({ width: 10 }),
    createLinearGradient: () => { gradients += 1; return grad; },
  };
  canvas.getContext = (() => ctx) as unknown as typeof canvas.getContext;
  const engine = new ChartEngine({ canvas, wrap, gutter, raf });
  engine.setSeeded(true); // hand back a seeded engine (post-history-load state)
  live = engine;
  return { engine, fills, gradients: () => gradients };
}

/** The fills that land in the PLOT, which for these callers means the candle bodies.
 *  Since G5b the draw pass also fills a last-price chip in the price-axis band; it starts
 *  at `axisX0`, which on the narrow arm IS the plot's right edge, so an unfiltered
 *  `max(x + wid)` reads it as the newest candle and reports a right edge past the pane.
 *  The partition is exact rather than approximate: no candle body starts at `plotW`. */
function plotFills<T extends { x: number }>(fills: readonly T[], w: number): T[] {
  return fills.filter((f) => f.x < bands(w, false).plotW);
}

/** An engine whose canvas 2D context records `fillText` strings, so a test can assert
 *  the MARKET CLOSED watermark (FIX 6) is / is not painted.
 *
 *  `calls` is the same stream with the x, the y, the fill and the font in force at the
 *  moment of the call, which is what lets a test pick the price-axis labels out of every
 *  other string on the canvas (by their x), read their major/minor emphasis (by their
 *  fill), and separate them from the bold last-price chip that shares the band (by their
 *  font). `texts` stays a bare string list because most callers only ask whether one
 *  word was painted. */
function textRecordingEngine(w = 800, h = 400): {
  engine: ChartEngine;
  canvas: HTMLCanvasElement;
  texts: string[];
  calls: Array<{ t: string; x: number; y: number; fill: string; font: string; align: string }>;
} {
  const canvas = document.createElement('canvas');
  const wrap = document.createElement('div');
  const gutter = document.createElement('div');
  Object.defineProperty(wrap, 'clientWidth', { value: w, configurable: true });
  Object.defineProperty(wrap, 'clientHeight', { value: h, configurable: true });
  document.body.append(wrap, canvas, gutter);
  const texts: string[] = [];
  const calls: Array<{ t: string; x: number; y: number; fill: string; font: string; align: string }> = [];
  const grad = { addColorStop: () => undefined };
  const ctx = {
    setTransform: () => undefined, clearRect: () => undefined, beginPath: () => undefined,
    closePath: () => undefined, moveTo: () => undefined, lineTo: () => undefined, arc: () => undefined,
    rect: () => undefined, roundRect: () => undefined, fill: () => undefined, stroke: () => undefined,
    fillRect: () => undefined, strokeRect: () => undefined,
    fillText: (t: string, x: number, y: number) => {
      texts.push(t);
      // `align` is recorded because an x alone does not locate text: the same x is a left
      // edge or a right edge depending on it, so a draw pass that kept the anchor and lost
      // the alignment would paint the number across its own bar with every x assertion
      // still green.
      calls.push({ t, x, y, fill: String(ctx.fillStyle), font: ctx.font, align: ctx.textAlign });
    },
    setLineDash: () => undefined,
    save: () => undefined, restore: () => undefined, translate: () => undefined, scale: () => undefined,
    measureText: () => ({ width: 10 }), createLinearGradient: () => grad,
    fillStyle: '' as string | CanvasGradient,
    font: '',
    textAlign: '',
  };
  canvas.getContext = (() => ctx) as unknown as typeof canvas.getContext;
  const engine = new ChartEngine({ canvas, wrap, gutter, raf: noopRaf });
  engine.setSeeded(true); // hand back a seeded engine (post-history-load state)
  live = engine;
  return { engine, canvas, texts, calls };
}

/** An engine whose canvas 2D context records every stroked segment as the `moveTo` that
 *  opened it and the `lineTo` that closed it. Only segments that reach `stroke()` are
 *  kept, so a path that is built and abandoned never scores.
 *
 *  `ops` is the same draw pass read as an ORDERED log rather than as a set, which is what
 *  a z-order question needs: two calls can both happen and still be wrong. */
function lineRecordingEngine(w = 800, h = 400): {
  engine: ChartEngine;
  canvas: HTMLCanvasElement;
  lines: Array<{ x0: number; y0: number; x1: number; y1: number; w: number }>;
  ops: string[];
} {
  const canvas = document.createElement('canvas');
  const wrap = document.createElement('div');
  const gutter = document.createElement('div');
  Object.defineProperty(wrap, 'clientWidth', { value: w, configurable: true });
  Object.defineProperty(wrap, 'clientHeight', { value: h, configurable: true });
  document.body.append(wrap, canvas, gutter);
  const lines: Array<{ x0: number; y0: number; x1: number; y1: number; w: number }> = [];
  const ops: string[] = [];
  let pending: Array<{ x0: number; y0: number; x1: number; y1: number; w: number }> = [];
  let at = { x: 0, y: 0 };
  const grad = { addColorStop: () => undefined };
  // The browser's own default, so a segment whose stroke sets no width records the width
  // the canvas would really have used rather than `undefined`.
  const ctx: { lineWidth: number } & Record<string, unknown> = {
    lineWidth: 1,
    setTransform: () => undefined, clearRect: () => undefined,
    beginPath: () => { pending = []; },
    closePath: () => undefined,
    moveTo: (x: number, y: number) => { at = { x, y }; },
    lineTo: (x: number, y: number) => { pending.push({ x0: at.x, y0: at.y, x1: x, y1: y, w: 0 }); at = { x, y }; },
    arc: () => undefined,
    rect: () => undefined, roundRect: () => undefined, fill: () => undefined,
    stroke: () => {
      // The op carries the end-x of every segment this stroke commits, which is what makes
      // the log answer a z-order question: a frame strokes candles and chrome as well, so
      // "after the last stroke" is far too strong an anchor and "after some stroke" is far
      // too weak. The end-x identifies WHICH line.
      ops.push(`stroke:${pending.map((p) => p.x1).join(',')}`);
      for (const p of pending) lines.push({ ...p, w: ctx.lineWidth });
      pending = [];
    },
    fillRect: () => undefined, strokeRect: () => undefined,
    fillText: (t: string) => { ops.push(`text:${t}`); },
    setLineDash: () => undefined,
    save: () => undefined, restore: () => undefined, translate: () => undefined, scale: () => undefined,
    measureText: () => ({ width: 10 }), createLinearGradient: () => grad,
  };
  canvas.getContext = (() => ctx) as unknown as typeof canvas.getContext;
  const engine = new ChartEngine({ canvas, wrap, gutter, raf: noopRaf });
  engine.setSeeded(true); // hand back a seeded engine (post-history-load state)
  live = engine;
  return { engine, canvas, lines, ops };
}

/** A levels payload carrying a volume-profile band, which is the half of GD2 the engine
 *  supplies; the other half is the pane being at least `PROFILE_MIN_W` wide. One bin is
 *  enough: what is under test is the arm the layout takes, never what the profile draws. */
const profileLevels = (): LevelsData => ({
  kl: [],
  gex: [],
  zg: null,
  cob: [],
  lqm: [],
  lts: [],
  vpBand: {
    bins: [{ price: 1, volume: 1, delta: 0 }],
    binSize: 1,
    poc: 1,
    vah: 1,
    val: 1,
    tags: true,
  },
});

describe('ChartEngine — lifecycle', () => {
  it('create/destroy is idempotent-safe (no throw; draw is a no-op after destroy)', () => {
    const { engine } = makeEngine();
    const spy = vi.spyOn(engine, 'draw');
    engine.destroy();
    engine.invalidate(); // disposed scheduler never draws
    expect(spy).not.toHaveBeenCalled();
  });

  it('draws an empty buffer without error (clears gutter + OHLC)', () => {
    const { engine, gutter } = makeEngine();
    const sink = vi.fn();
    engine.setOhlcSink(sink);
    engine.draw();
    expect(gutter.querySelectorAll('.lvl')).toHaveLength(0);
    expect(sink).toHaveBeenCalledWith(null);
  });
});

describe('ChartEngine — golden-frame parity (deterministic, in jsdom)', () => {
  it('reproduces the mockup y-labels, candle count, session bands, bands and gutter stack', () => {
    const { engine, gutter } = makeEngine(golden.W, golden.H);
    engine.setDecimals(golden.decimals);
    engine.setTickSize(golden.tickSize);
    engine.setSessions(golden.sessions as readonly SessionSpec[]);
    engine.setOverlayFlags(golden.overlayFlags as OverlayFlags);
    engine.setLevels(golden.levels as unknown as LevelsData);
    engine.setBars(golden.bars as MinuteBar[]);
    engine.setView(golden.view);
    engine.draw();

    const dbg = engine.debugState();
    expect(dbg.candleCount).toBe(golden.expected.candleCount);
    expect(dbg.yLabels).toEqual(golden.expected.yLabels);
    expect(dbg.sessionBandCount).toBe(golden.expected.sessionBandCount);
    expect(dbg.sessionBandCount).toBeGreaterThanOrEqual(1);
    // G10 step 4. The fixture states the ruled band boundaries as constants rather than
    // recomputing them, so this compares the engine's `bands()` against the layout study's
    // table and not against itself. The golden frame composes no profile, so it is the
    // narrow arm's table at 1384 that has to come back.
    expect(dbg.rowStep).toBe(golden.expected.rowStep);
    expect(dbg.bands).toEqual(golden.expected.bands);

    // DOM gutter chips: stack order + labels + y positions (±2px, but math is exact).
    const chips = [...gutter.querySelectorAll<HTMLElement>('.lvl')].map((el) => ({
      cls: el.className.replace('lvl', '').trim(),
      d: el.querySelector('.d')?.textContent ?? '',
      top: parseFloat(el.style.top),
    }));
    expect(chips.map((c) => `${c.cls}:${c.d}`)).toEqual(
      golden.expected.gutter.map((c) => `${c.cls}:${c.d}`),
    );
    for (let i = 0; i < chips.length; i++) {
      expect(Math.abs(chips[i].top - golden.expected.gutter[i].top)).toBeLessThanOrEqual(2);
    }
    // The last price is not in this list and has no DOM node at all since G5b: it is a
    // canvas chip inside the price-axis band. Asserted here as well as in the G5b describe
    // because the golden route is the one that draws a full frame off real data, so a
    // regression that re-created the node would otherwise pass this gate silently.
    expect(gutter.querySelector('#lastpx')).toBeNull();
  });
});

// G4 of `docs/chart-gutter-redesign-plan.md`. The engine stops holding its own copy of the
// chrome and reads `bands()` instead, so what has to be pinned is that the two agree: the
// golden gate and every overlay read the boundaries off `debugState().bands`, and a band
// module that drifts from the engine would leave both looking right and drawing wrong.
describe('ChartEngine — the pane geometry comes from bands()', () => {
  it('reports the wide arm when a profile is composed and the pane is wide enough', () => {
    const { engine } = makeEngine(1384, 820);
    engine.setLevels(profileLevels());
    engine.setBars([bar(1_704_067_200), bar(1_704_067_500)]);
    expect(engine.debugState().bands).toEqual(bands(1384, true));
    expect(engine.debugState().bands.chrome).toBe(379);
  });

  it('collapses to the narrow arm when no profile is composed, at the same width', () => {
    const { engine } = makeEngine(1384, 820);
    engine.setBars([bar(1_704_067_200), bar(1_704_067_500)]);
    expect(engine.debugState().bands).toEqual(bands(1384, false));
    expect(engine.debugState().bands.chrome).toBe(274);
  });

  it('collapses below the breakpoint even with a profile composed', () => {
    const { engine } = makeEngine(1000, 820);
    engine.setLevels(profileLevels());
    engine.setBars([bar(1_704_067_200), bar(1_704_067_500)]);
    expect(engine.debugState().bands.profileInline).toBe(true);
    expect(engine.debugState().bands.chrome).toBe(274);
  });

  // The second half of F1. `vpBand` is composed off `keyLevelsGear.vpProfileBand`, which is
  // an independent boolean from the KEY LEVELS master; `drawProfileBand` answers to the
  // master and returns before drawing when it is off. So the arm was opening on one
  // condition and the drawing happening on another, and a trader who hides key levels lost
  // 105 px of chart to a column nothing could paint.
  it('collapses when the key-levels master is off, which is when nothing draws the profile', () => {
    const { engine } = makeEngine(1384, 820);
    engine.setLevels(profileLevels());
    engine.setBars([bar(1_704_067_200), bar(1_704_067_500)]);
    expect(engine.debugState().bands.chrome).toBe(379); // control: the arm does open
    engine.setOverlayFlags({ ...defaultOverlayFlags(), kl: false });
    expect(engine.debugState().bands.chrome).toBe(274);
    expect(engine.debugState().bands.profileInline).toBe(true);
  });
});

// F3 of `docs/chart-gutter-redesign-g1-g4-review.md`. G11 publishes the chrome as a CSS
// custom property so `#chartctl` can centre on the plot rather than on the wrap, and the
// only thing standing behind it was a regex over the engine's own source text in
// `chartLayout.contract.test.ts`. Three mutants lived under that: doubling the published
// value, publishing once and never updating, and writing to the document root instead of
// the wrap. The middle one is the real bug shape, since crossing the breakpoint on a
// resize or a profile arriving on a live `setLevels` both change the chrome and must
// republish, and under it the control row stays centred on the first chrome ever seen.
describe('ChartEngine — the chrome reaches CSS (G11)', () => {
  it('publishes the arm it drew, on the wrap, and republishes when the arm changes', () => {
    const { engine, wrap } = makeEngine(800, 400);
    engine.setBars([bar(1_704_067_200), bar(1_704_067_500)]);
    engine.draw();
    expect(wrap.style.getPropertyValue('--chart-chrome')).toBe('274px');
    expect(document.documentElement.style.getPropertyValue('--chart-chrome')).toBe('');

    Object.defineProperty(wrap, 'clientWidth', { value: 1384, configurable: true });
    engine.setLevels(profileLevels());
    engine.draw();
    expect(wrap.style.getPropertyValue('--chart-chrome')).toBe('379px');
  });
});

// G5 of `docs/chart-gutter-redesign-plan.md`. The axis stops being seven labels at fixed
// sixths of the visible range and becomes one label per tick-legal row, inside the ruled
// 74px band, with every fourth row emphasised (GD13) and the grid drawn on those rows only
// (GD14). `debugState().yLabels` has been on the ladder since G4 while the draw loop stayed
// on the sixths, so the two currently disagree; that disagreement is what this closes.
describe('ChartEngine — the price axis draws one row per ladder step', () => {
  // The engine reads its two axis colours from CSS custom properties, and jsdom resolves
  // an unset property to the empty string, which would make the major and minor fills
  // equal and the emphasis test vacuous. Give them distinct values for this block only.
  beforeEach(() => {
    document.documentElement.style.setProperty('--ink-mid', '#aaaaaa');
    document.documentElement.style.setProperty('--ink-low', '#555555');
  });
  afterEach(() => {
    document.documentElement.style.removeProperty('--ink-mid');
    document.documentElement.style.removeProperty('--ink-low');
  });

  /** 20 points of candle range on a GC-like 0.1 tick, at the golden pane height. Padded
   *  4% per side that is 21.6 over a 776px plot, so the 16px floor needs 0.445 and the
   *  ladder answers 0.5: 43 rows, 11 of them majors. Both classes present, and the row
   *  count is nowhere near the seven the old loop drew.
   *
   *  The last close is 3279.87 and not the round 3280 for one reason: the draw also rules
   *  a translucent accent line at the last price across the same width as a grid line, so
   *  a last close sitting on a ladder row would put two coincident lines in the recording
   *  and the grid test could not tell them apart. 3279.87 is not a multiple of 0.5. */
  const axisBars = (): MinuteBar[] =>
    Array.from({ length: 4 }, (_, i) => ({
      time: 1_704_067_200 + i * 300,
      open: 3260,
      high: 3280,
      low: 3260,
      close: 3279.87,
      volume: 0,
      bidVolume: 0,
      askVolume: 0,
    }));

  /** The ROW labels drawn inside the ruled axis band, in draw order. Selecting by the
   *  band rather than by an exact x is deliberate: it is the property GD1 states, and it
   *  keeps the test from re-encoding whatever inset the label happens to use.
   *
   *  The band holds one other string since G5b, the last-price chip, and it sits at the
   *  same inset as the rows so no x can separate the two. Its weight can: the chip is the
   *  only bold text on the canvas, which is also the thing that makes it read as the
   *  current price rather than as one more row. */
  const axisText = (
    calls: Array<{ t: string; x: number; y: number; fill: string; font: string }>,
    b: { axisX0: number; axisX1: number },
  ) => calls.filter((c) => c.x >= b.axisX0 && c.x < b.axisX1 && !c.font.startsWith('700 '));

  const drawAxis = () => {
    const { engine, calls } = textRecordingEngine(1384, 820);
    engine.setDecimals(1);
    engine.setTickSize(0.1);
    engine.setBars(axisBars());
    engine.draw();
    const dbg = engine.debugState();
    return { dbg, labels: axisText(calls, dbg.bands) };
  };

  it('draws every ladder row and nothing else', () => {
    const { dbg, labels } = drawAxis();
    expect(dbg.rowStep).toBe(0.5);
    expect(dbg.yLabels).toHaveLength(43);
    // The engine's debug channel and the pixels it actually painted are the same set.
    // Before G5 this is 7 against 43, which is the defect.
    expect(labels.map((c) => c.t)).toEqual(dbg.yLabels);
  });

  it('emphasises every fourth row and recedes the rest (GD13)', () => {
    const { dbg, labels } = drawAxis();
    const major = labels.filter((c) => isMajorRow(Number(c.t), dbg.rowStep));
    const minor = labels.filter((c) => !isMajorRow(Number(c.t), dbg.rowStep));
    expect(major).toHaveLength(11);
    expect(minor).toHaveLength(32);
    expect(new Set(major.map((c) => c.fill)).size).toBe(1);
    expect(new Set(minor.map((c) => c.fill)).size).toBe(1);
    // Which token is used is a look, and naming one here would break on a re-theme
    // without catching a wiring error. What GD13 actually decides is a DIRECTION, so
    // assert that: the major's grey is the lighter of the two. The two are set to
    // #aaaaaa and #555555 above, so summing the channels ranks them.
    const lum = (hex: string) =>
      [1, 3, 5].reduce((s, i) => s + parseInt(hex.slice(i, i + 2), 16), 0);
    expect(lum(major[0].fill)).toBeGreaterThan(lum(minor[0].fill));
  });

  it('fills the last-price chip across the axis band, on the wide arm', () => {
    // A profile is composed for the same reason the crosshair test below composes one:
    // with it collapsed the axis starts exactly at the plot's right edge, so "in the
    // band" and "hung off the plot edge" are the same pixel and the test cannot tell a
    // correct chip from one that never moved. At 1384 with a profile they are 105 apart.
    const { engine, fills } = recordingEngine(1384, 820);
    engine.setDecimals(1);
    engine.setTickSize(0.1);
    engine.setLevels(profileLevels());
    engine.setBars(axisBars());
    engine.draw();
    const b = engine.debugState().bands;
    expect(b.profileInline).toBe(false);
    expect(b.axisX0).toBe(b.plotW + 105);
    // Candle bodies fill inside the plot and the profile's bars end at `profileX1` rather
    // than starting there, so a fill that starts exactly at the axis band's left edge is
    // the chip and nothing else.
    const chip = fills.filter((f) => f.x === b.axisX0);
    expect(chip).toHaveLength(1);
    expect(chip[0].wid).toBe(b.axisX1 - b.axisX0);
  });

  it('prints the last close on that chip, in the only bold text on the canvas', () => {
    // The rect above is the half a reader sees first and the half that says nothing. A
    // chip carrying no number, or carrying a stale one, is the failure worth pinning.
    const { engine, calls } = textRecordingEngine(1384, 820);
    engine.setDecimals(1);
    engine.setTickSize(0.1);
    engine.setBars(axisBars());
    engine.draw();
    const b = engine.debugState().bands;
    const bold = calls.filter((c) => c.font.startsWith('700 '));
    expect(bold.map((c) => c.t)).toEqual(['3279.9']);
    expect(bold[0].x).toBeGreaterThanOrEqual(b.axisX0);
    expect(bold[0].x).toBeLessThan(b.axisX1);
  });

  it('puts the crosshair price chip in the axis band on the wide arm too', () => {
    // The narrow arm cannot see this: with the profile collapsed the axis starts exactly
    // at the plot's right edge, so hanging the chip off that edge and placing it in the
    // band are the same pixel. Compose a profile at 1384 and the two are 105px apart,
    // and the old placement puts the chip on top of the volume profile.
    const { engine, canvas, calls } = textRecordingEngine(1384, 820);
    engine.setDecimals(1);
    engine.setTickSize(0.1);
    engine.setLevels(profileLevels());
    engine.setBars(axisBars());
    engine.setCursorMode('cross');
    stubRect(canvas, 1384, 820);
    canvas.dispatchEvent(new MouseEvent('mousemove', { clientX: 400, clientY: 300 }));
    engine.draw();
    const b = engine.debugState().bands;
    expect(b.profileInline).toBe(false); // the arm that separates the two placements
    // Nothing the canvas writes belongs in the profile or the resting band: the profile
    // draws bars and the resting band is G6's, and neither writes text today.
    const strays = calls.filter((c) => c.x >= b.profileX0 && c.x < b.restX1 && !(c.x >= b.axisX0 && c.x < b.axisX1));
    expect(strays).toEqual([]);
    // and the chip is really there, at the hovered row rather than merely absent.
    expect(calls.some((c) => c.y === 304 && c.x >= b.axisX0 && c.x < b.axisX1)).toBe(true);
  });

  it('prints the crosshair time chip on the row TIME_CHIP_ROW names', () => {
    // O3. Without this the constant is decorative: the collision arm is arithmetic over
    // two exported rows, so putting the old literal back at the draw site left every arm
    // green while the chip drew over the tablet again. Measured as a surviving mutant.
    const { engine, canvas, calls } = textRecordingEngine(1384, 820);
    engine.setDecimals(1);
    engine.setTickSize(0.1);
    engine.setBars(axisBars());
    engine.setCursorMode('cross');
    stubRect(canvas, 1384, 820);
    canvas.dispatchEvent(new MouseEvent('mousemove', { clientX: 400, clientY: 300 }));
    engine.draw();
    // The axis stamp behind it is centred in the band too, so `align` alone does not
    // isolate the chip. The chip is bare HH:MM and the stamp carries the date, which is
    // the distinction the draw site itself states.
    const inBand = calls.filter((c) => c.y > 820 - PAD_B && /^\d{2}:\d{2}$/.test(c.t));
    expect(inBand).toHaveLength(1);
    expect(inBand[0].align).toBe('center');
    expect(inBand[0].y).toBe(820 - PAD_B + TIME_CHIP_ROW.offset + 11);
  });

  it('measures the crosshair row from the canvas top, not from the viewport', () => {
    // The arm above hovers on a canvas pinned at (0, 0), where the client y and the
    // canvas-relative y are the same number, so it reads identically against an engine
    // that never subtracts the origin at all. Any real page puts chrome above the
    // canvas, and there the two differ by exactly that much: the crosshair, its price
    // chip and the price it prints would all sit one header below the cursor.
    const { engine, canvas, calls } = textRecordingEngine(1384, 820);
    engine.setDecimals(1);
    engine.setTickSize(0.1);
    engine.setLevels(profileLevels());
    engine.setBars(axisBars());
    engine.setCursorMode('cross');
    stubRect(canvas, 1384, 820, 40, 60);
    // 60 lower in the viewport than the arm above, which is the same row on the canvas.
    canvas.dispatchEvent(new MouseEvent('mousemove', { clientX: 440, clientY: 360 }));
    engine.draw();
    const b = engine.debugState().bands;
    const chip = calls.filter((c) => c.x >= b.axisX0 && c.x < b.axisX1 && c.y === 304);
    expect(chip).toHaveLength(1);
    // and nothing is drawn at the viewport row, which is where the defect puts it.
    expect(calls.filter((c) => c.y === 364)).toEqual([]);
  });

  it('strokes the crosshair at its own width, not at the one an overlay left', () => {
    // Council minor 7. The crosshair block sets a colour and a dash and no width, so it
    // renders at whatever the pass before it last assigned. Registered overlays draw in
    // the same frame and earlier, and `pins.ts` leaves 1 or 1.5 behind unrestored, so the
    // hairline thickens on exactly the frames a mark happens to be on screen.
    const { engine, canvas, lines } = lineRecordingEngine(1384, 820);
    engine.setDecimals(1);
    engine.setTickSize(0.1);
    engine.setBars(axisBars());
    engine.registerOverlay({ draw: (dc) => { dc.ctx.lineWidth = 1.5; } });
    engine.setCursorMode('cross');
    stubRect(canvas, 1384, 820);
    canvas.dispatchEvent(new MouseEvent('mousemove', { clientX: 400, clientY: 300 }));
    engine.draw();
    // The one segment that starts at the canvas top: the crosshair runs from y 0 while
    // every other vertical in the pass starts at a padded row or at a candle's high.
    const vertical = lines.filter((l) => l.x0 === l.x1 && l.y0 === 0);
    expect(vertical).toHaveLength(1);
    expect(vertical[0].w).toBe(1);
  });

  it('rules a grid line on the majors and on no other row (GD14)', () => {
    const { engine, lines } = lineRecordingEngine(1384, 820);
    engine.setDecimals(1);
    engine.setTickSize(0.1);
    engine.setBars(axisBars());
    engine.draw();
    const dbg = engine.debugState();
    // Every full-plot-width horizontal stroke. Two of these are not grid: the time-axis
    // rule and the last-price line. Rather than name their y's, compare against the rows
    // themselves and ignore anything at neither, which is what makes the assertion a
    // statement about the grid and not about the rest of the draw pass.
    const ruled = new Set(
      lines.filter((l) => l.y0 === l.y1 && l.x0 === 0 && l.x1 === dbg.bands.plotW).map((l) => l.y0),
    );
    // The label baseline is the row's y plus 3, set in the same loop, so it is how a row's
    // y is recovered without exporting the engine's price-to-pixel map.
    const { labels } = drawAxis();
    const rowY = (t: string) => (labels.find((c) => c.t === t)?.y ?? NaN) - 3;
    const majors = dbg.yLabels.filter((t) => isMajorRow(Number(t), dbg.rowStep));
    const minors = dbg.yLabels.filter((t) => !isMajorRow(Number(t), dbg.rowStep));
    expect(majors).toHaveLength(11);
    expect(majors.filter((t) => ruled.has(rowY(t)))).toEqual(majors);
    expect(minors.filter((t) => ruled.has(rowY(t)))).toEqual([]);
  });
});

// G3 of `docs/chart-gutter-redesign-plan.md`. The tick reaches the ladder or it does not,
// and a setter that never arrives is a silent failure: the axis would simply keep drawing
// NQ's ladder on GC and name prices that cannot trade.
describe('ChartEngine — the tick size reaches the row ladder', () => {
  // A 4-point candle range, padded 4% per side to 4.32. The pane is 400 high less the two
  // pads, so the threshold is 16 * 4.32 / 356 = 0.194 -- which lands between 0.1 and 0.25,
  // the one window where the two products' ladders disagree. Anywhere else and this test
  // would pass with the tick thrown away.
  const spanBars = (span: number): MinuteBar[] =>
    Array.from({ length: 4 }, (_, i) => ({
      time: 1_704_067_200 + i * 300,
      open: 4185,
      high: 4185 + span,
      low: 4185,
      close: 4185 + span,
      volume: 1,
      bidVolume: 0,
      askVolume: 0,
    }));

  const stepFor = (tick: number | null, span = 4): number => {
    const { engine } = makeEngine(800, 400);
    if (tick !== null) engine.setTickSize(tick);
    engine.setDecimals(1);
    engine.setBars(spanBars(span));
    return engine.debugState().rowStep;
  };

  afterEach(() => {
    delete document.documentElement.dataset.chtext;
  });

  it('never names a price that cannot trade on a tenth-tick product', () => {
    // GC. 0.25 is 2.5 ticks, so the ladder must skip it and take 0.5.
    expect(stepFor(0.1)).toBe(0.5);
  });

  it('takes the quarter step on a quarter-tick product at the same range', () => {
    // ES and NQ. Same bars, same pane, same threshold: only the tick differs, so this is
    // what proves the setter arrives rather than the range doing the work.
    expect(stepFor(0.25)).toBe(0.25);
  });

  it('falls back to the ruled ladder before the hello payload arrives', () => {
    // Tick unknown is 0, which means the unfiltered ladder, which behaves like NQ -- the
    // artifact's own reference product.
    expect(stepFor(null)).toBe(0.25);
  });

  it('measures the rows against the plot, not against the whole pane', () => {
    // A 5.5-point candle range pads to 5.94, and 5.94 is inside the window where the two
    // heights disagree: 16 * 5.94 / 356 is 0.267 and takes the half step, while the same
    // range measured against the undivided 400 px pane is 0.238 and takes the quarter.
    // The pads are 44 px of the 400 and they hold no rows.
    expect(stepFor(0.25, 5.5)).toBe(0.5);
  });

  it('grows the row floor with the text step (GD12)', () => {
    // A 5-point range pads to 5.4. At the default text the threshold is 0.243 and the
    // quarter step clears it; at `xl` the floor is 18.5 rather than 16, the threshold is
    // 0.281, and the quarter step no longer does. Without the scaling a 12.5 px glyph
    // ends up filling its own row.
    expect(stepFor(0.25, 5)).toBe(0.25);
    document.documentElement.dataset.chtext = 'xl';
    expect(stepFor(0.25, 5)).toBe(0.5);
  });

  it('holds the 16 px floor under the smallest text step (GD12)', () => {
    // `xs` is a 7.5 px glyph, so the scaling clause alone would allow a 13.5 px row. The
    // floor is a touch target and a legibility bound, not a glyph bound, so it binds
    // first: a 5.6-point range pads to 6.048, and 16 px of it is 0.272 where 13.5 px is
    // 0.229 -- the half step and the quarter step respectively.
    document.documentElement.dataset.chtext = 'xs';
    expect(stepFor(0.25, 5.6)).toBe(0.5);
  });
});

describe('ChartEngine — gutter culling + candles-fit', () => {
  const FLAT_HI = 110;
  const FLAT_LO = 90;
  const CLOSE = 100;
  const flatBars = (): MinuteBar[] =>
    Array.from({ length: 10 }, (_, i) => ({
      time: 1_704_067_200 + i * 300,
      open: CLOSE,
      high: FLAT_HI,
      low: FLAT_LO,
      close: CLOSE,
      volume: 1,
      bidVolume: 0,
      askVolume: 0,
    }));
  const flags = (over: Partial<OverlayFlags> = {}): OverlayFlags => ({
    kl: true,
    cob: false,
    lt: false,
    gex: false,
    sess: false,
    pins: false,
    lqm: false,
    vol: false,
    news: false,
    ...over,
  });
  const emptyLevels = (kl: LevelsData['kl']): LevelsData => ({ kl, gex: [], zg: null, cob: [], lqm: [], lts: [] });

  it('enabled GEX walls/zero-γ outside the candle range never stretch hi/lo (debugState)', () => {
    const { engine } = makeEngine(800, 400);
    engine.setBars(flatBars());
    engine.setView({ off: 0, cnt: 10 });
    engine.setOverlayFlags(flags({ gex: true }));
    engine.setLevels({
      kl: [],
      gex: [
        { px: 500, cls: 'gex', d: 'CALL WALL' },
        { px: 10, cls: 'gex', d: 'PUT WALL' },
      ],
      zg: { px: 400, cls: 'zg', d: 'ZERO-Γ' },
      cob: [],
      lqm: [],
      lts: [],
    });
    engine.draw();
    const dbg = engine.debugState();
    // candles-fit: hi=110, lo=90, range=20, pad=0.8 → walls (500/10/400) ignored.
    expect(dbg.hi).toBeCloseTo(110.8, 6);
    expect(dbg.lo).toBeCloseTo(89.2, 6);
  });

  it('off-range level lines and chips are culled — no edge-pinned labels', () => {
    const { engine, gutter } = makeEngine(800, 400);
    engine.setBars(flatBars());
    engine.setView({ off: 0, cnt: 10 });
    engine.setOverlayFlags(flags());
    engine.setLevels(
      emptyLevels([
        { px: 105, cls: 'sup', d: 'IN RANGE' },
        { px: 500, cls: 'res', d: 'OFF RANGE' },
      ]),
    );
    engine.draw();
    const descs = [...gutter.querySelectorAll('.lvl .d')].map((e) => e.textContent);
    expect(descs).toContain('IN RANGE');
    expect(descs).not.toContain('OFF RANGE');
    expect(gutter.querySelectorAll('.lvl')).toHaveLength(1); // off-range chip absent, not clamped
  });

  it('leaves a chip at its own price: there is no last-price exclusion band', () => {
    // This case used to assert the opposite, a 22px band the gutter held clear around the
    // DOM `#lastpx` chip. That chip is on the canvas now, in the axis band, 164px left of
    // the label band, so there is nothing left for a gutter chip to collide with and a
    // displacement here would move a level away from the price it marks for no reason.
    const { engine, gutter } = makeEngine(800, 400);
    engine.setBars(flatBars());
    engine.setView({ off: 0, cnt: 10 });
    engine.setOverlayFlags(flags());
    // 0.2 below the last close, which is inside the band the old code held clear.
    engine.setLevels(emptyLevels([{ px: 99.8, cls: 'sup', d: 'NEAR PRICE' }]));
    engine.draw();
    const chip = gutter.querySelector<HTMLElement>('.lvl');
    if (!chip) throw new Error('missing chip');
    // The arithmetic is the same `padT + (hi - px) / (hi - lo) * plotH` the engine's own
    // price-to-pixel map runs. The pads were written out here while they were
    // module-private; O3 exports them, so this reads them instead and a pad moving no
    // longer moves this expectation out from under itself.
    const { hi, lo } = engine.debugState();
    const natural = PAD_T + ((hi - 99.8) / (hi - lo)) * (400 - PAD_T - PAD_B);
    expect(parseFloat(chip.style.top)).toBeCloseTo(natural, 6);
    expect(gutter.querySelector('#lastpx')).toBeNull();
  });

  it('top-edge overflow culls chips instead of stacking at y=16', () => {
    const { engine, gutter } = makeEngine(800, 400);
    engine.setBars(flatBars());
    engine.setView({ off: 0, cnt: 10 });
    engine.setOverlayFlags(flags());
    // five levels packed just under hi — 24px separation can't fit them near the top.
    engine.setLevels(
      emptyLevels(
        [110.6, 110.5, 110.4, 110.3, 110.2].map((px, i) => ({ px, cls: 'res' as const, d: `L${i}` })),
      ),
    );
    engine.draw();
    const chips = [...gutter.querySelectorAll<HTMLElement>('.lvl')];
    expect(chips.length).toBeLessThan(5); // overflowing chips culled
    expect(chips.every((c) => parseFloat(c.style.top) >= 16)).toBe(true);
    // no pile-up: at most one chip can sit at the top clamp.
    expect(chips.filter((c) => parseFloat(c.style.top) === 16).length).toBeLessThanOrEqual(1);
  });

  /**
   * G8 / GD8. The chip's markup is layout, which the plan exempts from red-first, but it
   * is not covered by anything else: the golden fixture records `cls`, `d` and `top` per
   * chip and says nothing about what is inside one, so the golden gate would pass on a
   * chip that had lost its dash or its price. Both are ruled, so both are asserted.
   *
   * The dash carries no text and no colour of its own; what makes it the class colour is
   * `currentColor` against the `color` GD7 moved onto `.lvl`, and jsdom applies no
   * stylesheet, so its presence and its class are what can be pinned here. The colour
   * itself is the headless check's.
   */
  it('builds the chip as dash + price + descriptor, with the class on the chip', () => {
    const { engine, gutter } = makeEngine(800, 400);
    engine.setBars(flatBars());
    engine.setView({ off: 0, cnt: 10 });
    engine.setOverlayFlags(flags());
    engine.setLevels(emptyLevels([{ px: 105, cls: 'sup', d: 'VAH · APPROX' }]));
    engine.draw();
    const chip = gutter.querySelector<HTMLElement>('.lvl');
    if (!chip) throw new Error('missing chip');
    expect(chip.className).toBe('lvl sup');
    expect(chip.querySelector('.ldash')).not.toBeNull();
    expect(chip.querySelector('.t .p')?.textContent).toBe('105.00'); // the default 2 decimals
    expect(chip.querySelector('.t .d')?.textContent).toBe('VAH · APPROX');
    // The dash comes first, so the chip reads left to right from the band's own edge.
    expect(chip.firstElementChild?.className).toBe('ldash');
  });
});

describe('ChartEngine — flash animation lifecycle (tracked rAF)', () => {
  it('supersedes a prior flash chain and cancels the pending flash rAF on destroy', () => {
    const requested: number[] = [];
    const cancelled: number[] = [];
    let nextId = 100;
    // rAF that hands out unique ids and never invokes the callback (so the flash
    // chain does not advance synchronously) — lets us observe request/cancel.
    const raf: RafLike = {
      request: () => {
        const id = nextId++;
        requested.push(id);
        return id;
      },
      cancel: (h) => {
        cancelled.push(h);
      },
    };
    const canvas = document.createElement('canvas');
    const wrap = document.createElement('div');
    const gutter = document.createElement('div');
    Object.defineProperty(wrap, 'clientWidth', { value: 800, configurable: true });
    Object.defineProperty(wrap, 'clientHeight', { value: 400, configurable: true });
    document.body.append(wrap, canvas, gutter);
    const engine = new ChartEngine({ canvas, wrap, gutter, raf });
    const bar = (time: number): MinuteBar => ({ time, open: 1, high: 1, low: 1, close: 1, volume: 0, bidVolume: 0, askVolume: 0 });
    engine.setBars([bar(1_704_067_200), bar(1_704_067_500)]);
    engine.setView({ off: 0, cnt: 2 });

    engine.flashAt(1_704_067_200); // starts a chain → one flash rAF request
    const firstFlash = requested.at(-1);
    engine.flashAt(1_704_067_500); // supersede → cancels the prior flash rAF
    expect(cancelled).toContain(firstFlash);
    const pendingFlash = requested.at(-1);
    engine.destroy(); // cancels the still-pending flash rAF
    expect(cancelled).toContain(pendingFlash);
  });
});

describe('ChartEngine — canvas backing-store allocation (floors both sides of the guard)', () => {
  it('allocates floored dims once for a fractional DPR size, reallocating only on a real resize', () => {
    const canvas = document.createElement('canvas');
    const wrap = document.createElement('div');
    const gutter = document.createElement('div');
    Object.defineProperty(wrap, 'clientWidth', { value: 801, configurable: true });
    Object.defineProperty(wrap, 'clientHeight', { value: 401, configurable: true });
    document.body.append(wrap, canvas, gutter);
    // Model WebIDL `unsigned long` truncation (fractional store → int) + record every
    // assignment, so we can prove the guard no longer reallocates every frame.
    const wSets: number[] = [];
    const hSets: number[] = [];
    let wv = 0;
    let hv = 0;
    Object.defineProperty(canvas, 'width', { configurable: true, get: () => wv, set: (v: number) => { wSets.push(v); wv = Math.trunc(v); } });
    Object.defineProperty(canvas, 'height', { configurable: true, get: () => hv, set: (v: number) => { hSets.push(v); hv = Math.trunc(v); } });
    const prevDpr = Object.getOwnPropertyDescriptor(window, 'devicePixelRatio');
    Object.defineProperty(window, 'devicePixelRatio', { configurable: true, value: 1.25 });

    const engine = new ChartEngine({ canvas, wrap, gutter, raf: noopRaf });
    engine.draw();
    engine.draw(); // second draw at the SAME fractional size must NOT reassign
    expect(wSets).toEqual([Math.floor(801 * 1.25)]); // 1001, once
    expect(hSets).toEqual([Math.floor(401 * 1.25)]); // 501, once

    // a genuine resize allocates exactly once more
    Object.defineProperty(wrap, 'clientWidth', { value: 900, configurable: true });
    engine.draw();
    expect(wSets).toEqual([Math.floor(801 * 1.25), Math.floor(900 * 1.25)]); // 1001, 1125

    engine.destroy();
    if (prevDpr) Object.defineProperty(window, 'devicePixelRatio', prevDpr);
    else delete (window as { devicePixelRatio?: number }).devicePixelRatio;
  });
});

describe('ChartEngine — scrollToTs containment (never a nearest candle across a gap)', () => {
  it('locates only inside a bar bucket; a timestamp in a session gap fails', () => {
    const { engine } = makeEngine();
    const bar = (t: number): MinuteBar => ({ time: t, open: 1, high: 1, low: 1, close: 1, volume: 0, bidVolume: 0, askVolume: 0 });
    engine.setBars([bar(0), bar(60), bar(180)]); // a missing [120,180) bucket = session gap
    engine.setView({ off: 0, cnt: 3 });
    expect(engine.scrollToTs(30, 60)).toBe(true); // inside [0,60)
    expect(engine.scrollToTs(90, 60)).toBe(true); // inside [60,120)
    expect(engine.scrollToTs(200, 60)).toBe(true); // inside the developing [180,240)
    expect(engine.scrollToTs(60, 60)).toBe(true); // exact bucket start
    expect(engine.scrollToTs(150, 60)).toBe(false); // in the gap [120,180) — no containing bar
    expect(engine.scrollToTs(-10, 60)).toBe(false); // older than the first bar
    expect(engine.scrollToTs(240, 60)).toBe(false); // at the next (not-yet-loaded) bucket
  });
});

describe('ChartEngine — older-history intent (explicit wheel past the left edge only)', () => {
  it('emits on a saturated zoom-out / pan-left at off 0, but never from draws, setView, or a normal wheel', () => {
    const { engine, canvas } = makeEngine();
    const bar = (t: number): MinuteBar => ({ time: t, open: 1, high: 1, low: 1, close: 1, volume: 0, bidVolume: 0, askVolume: 0 });
    engine.setBars(Array.from({ length: 6 }, (_, i) => bar(i * 60))); // whole buffer fits → always atLive
    engine.setView({ off: 0, cnt: 6 });
    let intents = 0;
    engine.onOlderHistoryIntent(() => { intents += 1; });

    // draws / setView / applyLiveView must NOT emit (no auto-paging)
    engine.draw();
    engine.setView({ off: 0, cnt: 6 });
    engine.applyLiveView();
    expect(intents).toBe(0);

    // zoom mode: zoom-OUT (deltaY>0) while the whole buffer is already visible → intent
    engine.setWheelMode('zoom');
    canvas.dispatchEvent(new WheelEvent('wheel', { deltaY: 50, clientX: 100, cancelable: true }));
    expect(intents).toBe(1);
    // zoom-IN (deltaY<0) is not an older-history request
    canvas.dispatchEvent(new WheelEvent('wheel', { deltaY: -50, clientX: 100, cancelable: true }));
    expect(intents).toBe(1);

    // pan mode: pan-LEFT (deltaY<0) at off 0 → intent; pan-RIGHT does not
    engine.setWheelMode('pan');
    canvas.dispatchEvent(new WheelEvent('wheel', { deltaY: -50, clientX: 100, cancelable: true }));
    expect(intents).toBe(2);
    canvas.dispatchEvent(new WheelEvent('wheel', { deltaY: 50, clientX: 100, cancelable: true }));
    expect(intents).toBe(2);
  });
});

describe('ChartEngine — visible range + OHLC sink', () => {
  it('reports the visible range and feeds the hovered-else-last bar to the OHLC sink', () => {
    const { engine } = makeEngine();
    const bars: MinuteBar[] = Array.from({ length: 100 }, (_, i) => ({
      time: 1_704_067_200 + i * 300,
      open: 10,
      high: 11,
      low: 9,
      close: 10 + (i % 3),
      volume: 5,
      bidVolume: 3,
      askVolume: 2,
    }));
    const sink = vi.fn();
    engine.setOhlcSink(sink);
    engine.setBars(bars);
    engine.setView({ off: 40, cnt: 60 });
    engine.draw();
    const r = engine.getVisibleRange();
    expect(r.total).toBe(100);
    expect(r.off).toBe(40);
    expect(r.cnt).toBe(60);
    // last visible bar fed to OHLC when nothing is hovered
    expect(sink).toHaveBeenCalledWith(bars[bars.length - 1]);
  });

  it('picks the hovered bar off the PLOT width, not off the whole pane (G4)', () => {
    // The crosshair divides the pointer's x by the plot, and the plot is the pane minus
    // the chrome. Dividing by the pane instead lands 34% short at 800 px, which reads as
    // a crosshair that drifts further from the candle the further right it goes -- and no
    // round-trip assertion catches it, because the wrong width is self-consistent.
    const { engine, canvas } = makeEngine(800, 400);
    const bars: MinuteBar[] = Array.from({ length: 100 }, (_, i) => bar(1_704_067_200 + i * 300));
    const sink = vi.fn();
    engine.setOhlcSink(sink);
    engine.setBars(bars);
    engine.setView({ off: 0, cnt: 40 }); // scrolled back, so slots === 40 with no live gap
    stubRect(canvas, 800, 400);

    const CLIENT_X = 200;
    canvas.dispatchEvent(new MouseEvent('mousemove', { clientX: CLIENT_X, clientY: 200 }));
    engine.draw();

    const i = Math.floor((CLIENT_X / bands(800, false).plotW) * 40);
    expect(i).toBe(15); // 800/40 would say 10, and that is the mutation this kills
    expect(sink).toHaveBeenLastCalledWith(bars[i]);
  });
});

// F4 of `docs/chart-gutter-redesign-g1-g4-review.md`. The wheel's zoom anchor divides by
// `r.width - chrome` so the cursor fraction is a fraction of the PLOT, and the whole-pane
// mutant survived the entire chart suite: the existing wheel tests assert direction and
// older-history intent and never the anchor point. G4 widened the chrome from 136 to 274,
// so the drift the mutant produces doubled with nothing failing.
//
// What the divisor exists to hold is one invariant, and it is the one asserted here: the
// bar under the cursor is still under the cursor after the zoom. Read through the hover
// path, which maps with the CORRECT plot width, so a wrong divisor in the wheel shows up
// as the two disagreeing rather than as both being wrong together.
describe('ChartEngine — the wheel zoom is anchored on the cursor', () => {
  it('leaves the bar under the cursor under the cursor', () => {
    const { engine, canvas } = makeEngine(800, 400);
    const bars = Array.from({ length: 200 }, (_, i) => bar(1_704_067_200 + i * 300));
    const sink = vi.fn();
    engine.setOhlcSink(sink);
    engine.setBars(bars);
    engine.setView({ off: 0, cnt: 100 }); // scrolled back, so slots === cnt with no live gap
    engine.setWheelMode('zoom');
    stubRect(canvas, 800, 400);

    const X = 300; // well off centre, where a wrong divisor shows most
    // The draw is what reports the hovered bar to the sink; the pointer handler only
    // records the position and schedules a frame, and `noopRaf` never runs one.
    const hovered = (): number => {
      canvas.dispatchEvent(new MouseEvent('mousemove', { clientX: X, clientY: 200 }));
      engine.draw();
      return (sink.mock.calls.at(-1)?.[0] as MinuteBar).time;
    };
    const before = hovered();
    canvas.dispatchEvent(new WheelEvent('wheel', { deltaY: -50, clientX: X, cancelable: true }));
    const after = hovered();
    // 300s bars, so this is a distance in bars. One bar of slack for the rounding the
    // zoom does; the whole-pane mutant moves it by three.
    expect(Math.abs(after - before) / 300).toBeLessThanOrEqual(1);
  });
});

// F6 of `docs/chart-gutter-redesign-g1-g4-review.md`. `bands()` declines to clamp a
// negative `plotW` on the stated grounds that the engine's own guard bails rather than
// drawing. That was true of `hitContext` and not of `draw()`, and G4 grew the window in
// which it matters from `W <= 136` to `W <= 274`. `#chartwrap` carries no `min-width`, so
// a narrow viewport or a collapsed split reaches it.
describe('ChartEngine — a pane the chrome consumes entirely', () => {
  const hundred = () => Array.from({ length: 100 }, (_, i) => bar(1_704_067_200 + i * 300));

  it('draws nothing rather than drawing into a negative plot', () => {
    const { engine, fills } = recordingEngine(200, 400);
    engine.setBars(hundred());
    engine.setView({ off: 20, cnt: 40 });
    fills.length = 0;
    engine.draw();
    expect(fills).toHaveLength(0);
  });

  it('starts no drag, because there is no plot to map the drag through', () => {
    const { engine, canvas } = makeEngine(200, 400);
    engine.setBars(hundred());
    engine.setView({ off: 20, cnt: 40 });
    stubRect(canvas, 200, 400);
    canvas.dispatchEvent(ptr('pointerdown', 100, 200));
    canvas.dispatchEvent(ptr('pointermove', 20, 200));
    expect(engine.getView()).toEqual({ off: 20, cnt: 40 });
  });

  /**
   * M7 of the G1-G4 mutation campaign, which survived: weakening `hitContext`'s bail
   * from `plotW <= 0` to `W <= 0` changed nothing any test could see. The drag test
   * above does not reach it, because `handlePointerDown` refuses on its own `plotW`
   * check first. The hover path has no guard of its own, so `hitContext` is the whole
   * of it, and what a drawing layer would be handed here is a HitContext whose `i2x`
   * and `x2i` map through a negative width: every pixel resolves to a bar index off
   * the left of the pane, so a hit test reports the wrong drawing rather than none.
   */
  it('offers a drawing layer no hit context to hover against', () => {
    const hovers: number[] = [];
    const client = {
      onPointerDown: () => false,
      onPointerMove: () => {},
      onPointerUp: () => {},
      onHoverMove: (_e: PointerEvent, hc: import('./types').HitContext) => { hovers.push(hc.x); },
    };
    const tiny = makeEngine(200, 400);
    tiny.engine.setBars(hundred());
    tiny.engine.setView({ off: 20, cnt: 40 });
    tiny.engine.setCursorMode('pointer');
    tiny.engine.setPointerClient(client);
    stubRect(tiny.canvas, 200, 400);
    tiny.canvas.dispatchEvent(new MouseEvent('mousemove', { clientX: 100, clientY: 200 }));
    expect(hovers).toEqual([]);

    // Control: the same hover on a pane that HAS a plot does reach the client, so the
    // empty array above is the guard firing and not the wiring being broken.
    const wide = makeEngine(800, 400);
    wide.engine.setBars(hundred());
    wide.engine.setView({ off: 20, cnt: 40 });
    wide.engine.setCursorMode('pointer');
    wide.engine.setPointerClient(client);
    stubRect(wide.canvas, 800, 400);
    wide.canvas.dispatchEvent(new MouseEvent('mousemove', { clientX: 100, clientY: 200 }));
    expect(hovers).toEqual([100]);
  });
});

describe('ChartEngine — right-edge gap (FIX 3)', () => {
  it('pulls the newest bar ~RIGHT_EDGE_SLOTS in from the price gutter when live; no gap when scrolled back', () => {
    const W = 800;
    const plotW = bands(W, false).plotW;
    const bars = Array.from({ length: 100 }, (_, i) => bar(1_704_067_200 + i * 300));

    // At the live edge: off+cnt=100=n → slots = 40 + 4 = 44.
    const liveH = recordingEngine(W, 400);
    liveH.engine.setBars(bars);
    liveH.engine.setView({ off: 60, cnt: 40 });
    liveH.engine.draw();
    const newestLive = Math.max(...plotFills(liveH.fills, W).map((f) => f.x + f.wid / 2));
    liveH.engine.destroy();
    expect(Math.abs(newestLive - (39.5 / 44) * plotW)).toBeLessThan(0.5); // 4-slot gap
    expect(plotW - newestLive).toBeGreaterThan(50); // a real gap before the axis

    // Scrolled back: off+cnt=60<100 → no gap, slots = 40.
    const backH = recordingEngine(W, 400);
    backH.engine.setBars(bars);
    backH.engine.setView({ off: 20, cnt: 40 });
    backH.engine.draw();
    const newestBack = Math.max(...plotFills(backH.fills, W).map((f) => f.x + f.wid / 2));
    backH.engine.destroy();
    expect(Math.abs(newestBack - (39.5 / 40) * plotW)).toBeLessThan(0.5); // flush (no gap)
    expect(plotW - newestBack).toBeLessThan(plotW - newestLive); // strictly less gap
  });
});

describe('ChartEngine — chart shift (D629)', () => {
  const W = 800;
  const plotW = bands(W, false).plotW;
  const bars = Array.from({ length: 100 }, (_, i) => bar(1_704_067_200 + i * 300));
  const newestCentre = (fills: Array<{ x: number; wid: number }>): number =>
    Math.max(...plotFills(fills, W).map((f) => f.x + f.wid / 2));

  it('moves the newest candle in by a tenth of the plot at the live edge', () => {
    // 90 bars: today's gap is 6 slots (96 in all), the shift's is 10 (100 in all).
    const on = recordingEngine(W, 400);
    on.engine.setBars(bars);
    on.engine.setView({ off: 10, cnt: 90 });
    on.engine.setChartShift(true);
    on.engine.draw();
    const shifted = newestCentre(on.fills);
    on.engine.destroy();

    const off = recordingEngine(W, 400);
    off.engine.setBars(bars);
    off.engine.setView({ off: 10, cnt: 90 });
    off.engine.draw();
    const plain = newestCentre(off.fills);
    off.engine.destroy();

    expect(shifted, 'newest candle centre with the shift on').toBeCloseTo((89.5 / 100) * plotW, 0);
    expect(shifted, 'against the same view with the shift off').toBeLessThan(plain);
  });

  it('books its own frame, so the candles move without a hand-called draw', () => {
    const frames: FrameRequestCallback[] = [];
    const raf: RafLike = { request: (cb) => frames.push(cb), cancel: () => undefined };
    const run = (): void => {
      frames.splice(0).forEach((cb) => {
        cb(0);
      });
    };
    const { engine, fills } = recordingEngine(W, 400, raf);
    engine.setBars(bars);
    engine.setView({ off: 10, cnt: 90 });
    run();
    expect(newestCentre(fills), 'newest candle centre before the shift').toBeCloseTo((89.5 / 96) * plotW, 0);

    fills.length = 0;
    engine.setChartShift(true);
    run();

    expect(newestCentre(fills), 'newest candle centre after the booked frame').toBeCloseTo((89.5 / 100) * plotW, 0);
  });
});

describe('ChartEngine — drag-to-pan (FIX 2)', () => {
  const bars100 = () => Array.from({ length: 100 }, (_, i) => bar(1_704_067_200 + i * 300));

  it('left-button drag pans the time window by the matching bar-slots; vertical component ignored', () => {
    const { engine, canvas } = makeEngine(800, 400);
    engine.setBars(bars100());
    engine.setView({ off: 20, cnt: 40 }); // scrolled back → slots = 40 (no right gap)
    stubRect(canvas, 800, 400);
    canvas.dispatchEvent(ptr('pointerdown', 400, 200));
    canvas.dispatchEvent(ptr('pointermove', 483, 320)); // Δx=+83 (→−5 slots), Δy ignored
    const v = engine.getView();
    expect(v.off).toBe(20 - dragSlots(83, 40));
    expect(v.cnt).toBe(40); // vertical drag never rescales / changes count
    canvas.dispatchEvent(ptr('pointerup', 483, 320));
  });

  it('dragging toward the newest bar at the live edge clamps (cannot pan past newest)', () => {
    const { engine, canvas } = makeEngine(800, 400);
    engine.setBars(bars100());
    engine.setView({ off: 60, cnt: 40 }); // at the live edge (off+cnt=100)
    stubRect(canvas, 800, 400);
    canvas.dispatchEvent(ptr('pointerdown', 400, 200));
    canvas.dispatchEvent(ptr('pointermove', 250, 200)); // drag left (toward newest) → clamped
    expect(engine.getView().off).toBe(60);
    canvas.dispatchEvent(ptr('pointerup', 250, 200));
  });

  it('dragging past the loaded left edge emits an older-history intent, once per crossing', () => {
    const { engine, canvas } = makeEngine(800, 400);
    engine.setBars(Array.from({ length: 6 }, (_, i) => bar(i * 60)));
    engine.setView({ off: 0, cnt: 6 }); // whole buffer visible → at live AND at left edge
    stubRect(canvas, 800, 400);
    let intents = 0;
    engine.onOlderHistoryIntent(() => { intents += 1; });
    canvas.dispatchEvent(ptr('pointerdown', 300, 200));
    canvas.dispatchEvent(ptr('pointermove', 500, 200)); // Δx=+200 → wants off<0 while pinned at 0
    expect(intents).toBe(1);
    canvas.dispatchEvent(ptr('pointermove', 520, 200)); // still past the edge → no re-emit
    expect(intents).toBe(1);
    canvas.dispatchEvent(ptr('pointerup', 520, 200));
  });

  it('a pan drag disengages live-follow (LIVE chip on) and the chip re-engages live', () => {
    const { engine, canvas } = makeEngine(800, 400);
    engine.setBars(bars100());
    engine.setView({ off: 60, cnt: 40 }); // at the live edge
    stubRect(canvas, 800, 400);
    const jumpLiveEl = document.createElement('div');
    let jumped = 0;
    engine.attachAffordances({ jumpLiveEl, onJumpLive: () => { jumped += 1; engine.applyLiveView(); } });

    // `.on` is the paint hook and `aria-disabled` is the same state for anyone not
    // reading colour, so they are written in one call and asserted together at every
    // checkpoint. Splitting them is how they would drift.
    expect(jumpLiveEl.getAttribute('aria-disabled')).toBe('true'); // at live → does nothing

    canvas.dispatchEvent(ptr('pointerdown', 300, 200));
    canvas.dispatchEvent(ptr('pointermove', 600, 200)); // drag right into history → off decreases
    canvas.dispatchEvent(ptr('pointerup', 600, 200));
    expect(engine.getVisibleRange().atLive).toBe(false);
    engine.draw();
    expect(jumpLiveEl.classList.contains('on')).toBe(true); // scrolled-away chip shows
    expect(jumpLiveEl.getAttribute('aria-disabled')).toBe('false');

    jumpLiveEl.dispatchEvent(new MouseEvent('click'));
    expect(jumped).toBe(1);
    expect(engine.getVisibleRange().atLive).toBe(true); // re-engaged live
    engine.draw();
    expect(jumpLiveEl.classList.contains('on')).toBe(false);
    expect(jumpLiveEl.getAttribute('aria-disabled')).toBe('true');
  });

  it('crosshair hover is suppressed during a drag and resumes after release', () => {
    const { engine, canvas } = makeEngine(800, 400);
    const bars = bars100();
    engine.setBars(bars);
    engine.setView({ off: 20, cnt: 40 }); // scrolled back → newest bar (bars[99]) NOT visible
    engine.setCursorMode('cross');
    stubRect(canvas, 800, 400);
    let shown: MinuteBar | null = null;
    engine.setOhlcSink((b) => { shown = b; });

    // begin a drag → crosshair dropped; a mousemove mid-drag must be ignored.
    canvas.dispatchEvent(ptr('pointerdown', 300, 200));
    canvas.dispatchEvent(new MouseEvent('mousemove', { clientX: 500, clientY: 200 }));
    engine.draw();
    expect(shown).toBe(bars[bars.length - 1]); // no hover → last bar fed to OHLC
    canvas.dispatchEvent(ptr('pointerup', 300, 200)); // no pointermove → view unchanged (off 20)

    // after release, hovering resumes and feeds a visible (non-last) bar.
    canvas.dispatchEvent(new MouseEvent('mousemove', { clientX: 300, clientY: 200 }));
    engine.draw();
    expect(shown).not.toBe(bars[bars.length - 1]);
  });

  it('single-finger touch drag pans the time window', () => {
    const { engine, canvas } = makeEngine(800, 400);
    engine.setBars(bars100());
    engine.setView({ off: 20, cnt: 40 });
    stubRect(canvas, 800, 400);
    canvas.dispatchEvent(ptr('pointerdown', 400, 200, 'touch'));
    canvas.dispatchEvent(ptr('pointermove', 483, 200, 'touch'));
    expect(engine.getView().off).toBe(20 - dragSlots(83, 40));
    canvas.dispatchEvent(ptr('pointerup', 483, 200, 'touch'));
  });

  it('an older-history prepend mid-drag re-bases the drag anchor (no teleport to the oldest edge)', () => {
    const { engine, canvas } = makeEngine(800, 400);
    engine.setBars(bars100());
    engine.setView({ off: 10, cnt: 40 }); // scrolled back a little; left edge reachable
    stubRect(canvas, 800, 400);
    // Drag right past the loaded left edge → pins at off 0 and fires the older intent.
    canvas.dispatchEvent(ptr('pointerdown', 400, 200));
    canvas.dispatchEvent(ptr('pointermove', 600, 200)); // Δx=+200 → −12 slots → clamps to off 0
    expect(engine.getView().off).toBe(0);

    // The paging fetch resolves WHILE the button is still held: the controller
    // prepends 50 bars and re-bases the view via setView(shiftForPrepend(view, 50)).
    const older = Array.from({ length: 50 }, (_, i) => bar(1_704_067_200 - (50 - i) * 300));
    engine.setBars([...older, ...bars100()]); // 150 bars; the newest 100 shift +50
    engine.setView({ off: 50, cnt: 40 }); // shiftForPrepend({off:0}, 50)

    // The very next pointermove must NOT snap back to the oldest edge (off 0); the
    // anchor was re-based by +50 so the same held gesture stays put on the new page.
    canvas.dispatchEvent(ptr('pointermove', 601, 200));
    expect(engine.getView().off).toBe(60 - dragSlots(201, 40)); // 60 is the re-based anchor
    canvas.dispatchEvent(ptr('pointerup', 601, 200));
  });

  it('a second concurrent pointer does not steal the active drag', () => {
    const { engine, canvas } = makeEngine(800, 400);
    engine.setBars(bars100());
    engine.setView({ off: 20, cnt: 40 });
    stubRect(canvas, 800, 400);
    canvas.dispatchEvent(ptr('pointerdown', 400, 200, 'mouse', 1)); // finger 1 owns the drag
    canvas.dispatchEvent(ptr('pointerdown', 100, 200, 'touch', 2)); // finger 2 must not re-anchor
    canvas.dispatchEvent(ptr('pointermove', 483, 200, 'mouse', 1)); // finger 1 still drives the pan
    expect(engine.getView().off).toBe(20 - dragSlots(83, 40)); // would stay 20 if finger 2 stole it
    canvas.dispatchEvent(ptr('pointerup', 483, 200, 'mouse', 1));
  });
});

describe('ChartEngine — MARKET CLOSED watermark (round-4 FIX 6)', () => {
  it('paints the watermark in the draw pass when marketClosed is set', () => {
    const { engine, texts } = textRecordingEngine();
    engine.setBars([bar(1_704_067_200), bar(1_704_067_260)]);
    engine.setMarketClosed(true);
    engine.draw();
    expect(texts).toContain('MARKET CLOSED');
  });

  it('omits the watermark when the market is open (default state)', () => {
    const { engine, texts } = textRecordingEngine();
    engine.setBars([bar(1_704_067_200), bar(1_704_067_260)]);
    engine.draw();
    expect(texts).not.toContain('MARKET CLOSED');
  });

  it('clears the watermark automatically when frames resume (closed → open)', () => {
    const { engine, texts } = textRecordingEngine();
    engine.setBars([bar(1_704_067_200)]);
    engine.setMarketClosed(true);
    engine.draw();
    expect(texts).toContain('MARKET CLOSED');
    texts.length = 0;
    engine.setMarketClosed(false);
    engine.draw();
    expect(texts).not.toContain('MARKET CLOSED');
  });
});

describe('ChartEngine — right-edge gap pixel floor + date axis + price line (2026-07-19)', () => {
  it('dense views (1M-like) keep the right-edge gap >= the pixel floor', () => {
    const { engine, fills } = recordingEngine(800, 400);
    const bars: MinuteBar[] = [];
    for (let i = 0; i < 900; i++) bars.push(bar(1_784_000_000 + i * 60));
    engine.setBars(bars);
    engine.applyLiveView(); // pinned at the newest bar → pad active
    fills.length = 0;
    engine.draw();
    const paneW = bands(800, false).plotW;
    const rightmost = Math.max(...plotFills(fills, 800).map((f) => f.x + f.wid));
    // ≥ ~28px reserved (allow 2px slack for centering math)
    expect(paneW - rightmost).toBeGreaterThanOrEqual(26);
  });

  it('every time-axis label is a full date+time stamp (MetaTrader, 2026-07-28)', () => {
    // Supersedes the 2026-07-19 day-boundary scheme this test used to pin: a bare
    // `HH:MM` on most ticks and an uppercase `18 JUL` on the one that crossed
    // midnight. Both of those old shapes are asserted ABSENT — a label must not
    // need its neighbours to say when it is.
    const { engine, texts } = textRecordingEngine();
    const bars: MinuteBar[] = [];
    // hourly bars spanning ~2 days, so the window contains a date change
    for (let i = 0; i < 40; i++) bars.push(bar(1_784_000_000 + i * 3600));
    engine.setBars(bars);
    engine.setView({ off: 0, cnt: bars.length });
    texts.length = 0;
    engine.draw();
    const stamps = texts.filter((t) => /^\d{1,2} [A-Za-z]{3,4} \d{2}:\d{2}$/.test(t));
    expect(stamps.length).toBeGreaterThanOrEqual(3);
    expect(texts.filter((t) => /^\d{2}:\d{2}$/.test(t))).toEqual([]);
    expect(texts.filter((t) => /^\d{1,2} [A-Z]{3}$/.test(t))).toEqual([]);
  });

  it('draws the solid current-price line only when the last close is in the y-range', () => {
    // The price line is the ONLY engine pass that touches globalAlpha (0.55), so
    // "a stroke() fired at alpha 0.55" uniquely detects it now that it is solid.
    const mk = (w = 800, h = 400) => {
      const canvas = document.createElement('canvas');
      const wrap = document.createElement('div');
      const gutter = document.createElement('div');
      Object.defineProperty(wrap, 'clientWidth', { value: w, configurable: true });
      Object.defineProperty(wrap, 'clientHeight', { value: h, configurable: true });
      document.body.append(wrap, canvas, gutter);
      const dashes: number[][] = [];
      const strokeAlphas: number[] = [];
      const grad = { addColorStop: () => undefined };
      const ctx = {
        setTransform: () => undefined, clearRect: () => undefined, beginPath: () => undefined,
        closePath: () => undefined, moveTo: () => undefined, lineTo: () => undefined,
        arc: () => undefined, rect: () => undefined, roundRect: () => undefined,
        fill: () => undefined, fillRect: () => undefined,
        stroke() { strokeAlphas.push((this as { globalAlpha?: number }).globalAlpha ?? 1); },
        strokeRect: () => undefined, fillText: () => undefined, measureText: () => ({ width: 10 }),
        save: () => undefined, restore: () => undefined, setLineDash: (d: number[]) => { dashes.push(d); },
        createLinearGradient: () => grad, canvas: { style: {} },
      } as unknown as CanvasRenderingContext2D;
      canvas.getContext = () => ctx as never;
      const engine = new ChartEngine({ canvas, wrap, gutter, raf: noopRaf });
      engine.setSeeded(true); // hand back a seeded engine (post-history-load state)
      live = engine;
      return { engine, dashes, strokeAlphas };
    };

    // in-range: the newest bar is visible → its close is inside candles-fit → solid line
    const a = mk();
    const rising: MinuteBar[] = [];
    for (let i = 0; i < 60; i++) {
      const px = 100 + i;
      rising.push({ time: 1_784_000_000 + i * 60, open: px, high: px + 0.5, low: px - 0.5, close: px, volume: 1, bidVolume: 0, askVolume: 0 });
    }
    a.engine.setBars(rising);
    a.engine.applyLiveView();
    a.dashes.length = 0;
    a.strokeAlphas.length = 0;
    a.engine.draw();
    expect(a.strokeAlphas.some((al) => al === 0.55)).toBe(true);
    expect(a.dashes.some((d) => d.length > 0)).toBe(false); // solid — no dash pattern anywhere
    a.engine.destroy();
    live = null;
    document.body.innerHTML = '';

    // out-of-range: scrolled back to old (lower) prices → last close above the fit → no line
    const b = mk();
    b.engine.setBars(rising);
    b.engine.setView({ off: 0, cnt: 10 }); // prices 100..109; last close 159 far above hi
    b.strokeAlphas.length = 0;
    b.engine.draw();
    expect(b.strokeAlphas.some((al) => al === 0.55)).toBe(false);
  });
});

describe('ChartEngine — seeded draw gate (P3 giant-candle suppression)', () => {
  /** A recording engine constructed WITHOUT seeding — models the just-after-reset
   *  state where live ticks accrue bars before the history seed lands. Records the
   *  candle-body `fillRect` count so the gate is observable. */
  function unseededRecording(): { engine: ChartEngine; fillCount: () => number } {
    const canvas = document.createElement('canvas');
    const wrap = document.createElement('div');
    const gutter = document.createElement('div');
    Object.defineProperty(wrap, 'clientWidth', { value: 800, configurable: true });
    Object.defineProperty(wrap, 'clientHeight', { value: 400, configurable: true });
    document.body.append(wrap, canvas, gutter);
    let fills = 0;
    const grad = { addColorStop: () => undefined };
    const ctx = {
      setTransform: () => undefined, clearRect: () => undefined, beginPath: () => undefined,
      closePath: () => undefined, moveTo: () => undefined, lineTo: () => undefined, arc: () => undefined,
      rect: () => undefined, roundRect: () => undefined, fill: () => undefined, stroke: () => undefined,
      // Plot-only, for the reason `plotFills` documents: the last-price chip is a fill
      // too, and counting it would make the seeded arm report one candle too many.
      fillRect: (x: number) => { if (x < bands(800, false).plotW) fills += 1; },
      strokeRect: () => undefined, fillText: () => undefined,
      setLineDash: () => undefined, save: () => undefined, restore: () => undefined,
      translate: () => undefined, scale: () => undefined, measureText: () => ({ width: 10 }),
      createLinearGradient: () => grad,
    };
    canvas.getContext = (() => ctx) as unknown as typeof canvas.getContext;
    const engine = new ChartEngine({ canvas, wrap, gutter, raf: noopRaf });
    live = engine;
    return { engine, fillCount: () => fills };
  }

  it('skips the candle draw while unseeded (even with bars), paints after a seed, re-closes on reset', () => {
    const { engine, fillCount } = unseededRecording();
    engine.setBars([bar(1_704_067_200), bar(1_704_067_260), bar(1_704_067_320)]);
    engine.setView({ off: 0, cnt: 3 });

    // Freshly constructed → unseeded: bars in the buffer, but the empty-pane path
    // renders (no candles) — the giant-candle window.
    engine.draw();
    expect(fillCount()).toBe(0);

    // First history seed → the merged buffer paints at once.
    engine.setSeeded(true);
    engine.draw();
    expect(fillCount()).toBe(3); // one body per visible candle

    // reset → unseeded round-trip: the gate re-closes, candles vanish again.
    engine.setSeeded(false);
    const before = fillCount();
    engine.draw();
    expect(fillCount()).toBe(before); // no further candle fills
  });
});

/**
 * Hide candles (D500). With the heatmap on, the price layer comes off so the map
 * underneath is read directly. ONLY that layer goes: the overlays, the axes and the
 * chrome are what the map is read against, and a blank pane is not the request.
 */
describe('ChartEngine — the price layer can be hidden', () => {
  const threeBars = [bar(1_704_067_200), bar(1_704_067_260), bar(1_704_067_320)];

  it('takes the candle bodies off while the overlays still draw', () => {
    const { engine, fills } = recordingEngine(800, 400);
    const drew = vi.fn();
    engine.registerOverlay({ draw: drew });
    engine.setBars(threeBars);
    engine.setView({ off: 0, cnt: 3 });
    engine.draw();
    expect(plotFills(fills, 800)).toHaveLength(3);

    engine.setPriceHidden(true);
    fills.length = 0;
    drew.mockClear();
    engine.draw();

    expect(plotFills(fills, 800)).toHaveLength(0);
    expect(drew).toHaveBeenCalledTimes(1);
  });

  it('brings them back when it is turned off again', () => {
    // The setting is a toggle in a popover, so the round trip is the ordinary path
    // and a one-way hide is a chart the trader cannot get back.
    const { engine, fills } = recordingEngine(800, 400);
    engine.setBars(threeBars);
    engine.setView({ off: 0, cnt: 3 });
    engine.setPriceHidden(true);
    engine.draw();
    expect(plotFills(fills, 800)).toHaveLength(0);

    engine.setPriceHidden(false);
    engine.draw();

    expect(plotFills(fills, 800)).toHaveLength(3);
  });

  it('hides the line chart and its fill, not only the candles', () => {
    // The price layer is two branches and the candles are one of them. A guard on
    // the candles alone leaves the line and its gradient painted over the map.
    const { engine, gradients } = recordingEngine(800, 400);
    engine.setChartType('line');
    engine.setBars(threeBars);
    engine.setView({ off: 0, cnt: 3 });
    engine.draw();
    expect(gradients()).toBe(1);

    engine.setPriceHidden(true);
    engine.draw();

    expect(gradients()).toBe(1);
  });

  it('repaints on its own, without waiting for the next tick', () => {
    // Every arm above calls `draw()` by hand, so none of them can see a setter that
    // books no frame. The trader sees that as a toggle that does nothing until the
    // tape moves, and on a closed market it never resolves at all.
    //
    // The act is the UNHIDE, so a setter that schedules nothing leaves the pane empty
    // and fails. Hiding would be indistinguishable from a frame that never ran.
    const frames: FrameRequestCallback[] = [];
    const raf: RafLike = { request: (cb) => frames.push(cb), cancel: () => undefined };
    const run = (): void => {
      const due = frames.splice(0);
      due.forEach((cb) => {
        cb(0);
      });
    };
    const { engine, fills } = recordingEngine(800, 400, raf);
    engine.setBars(threeBars);
    engine.setView({ off: 0, cnt: 3 });
    engine.setPriceHidden(true);
    // The arrange is flushed rather than dropped: the scheduler collapses invalidates
    // onto ONE booked frame, so an unrun frame swallows the one the act asks for.
    run();
    expect(plotFills(fills, 800)).toHaveLength(0);

    fills.length = 0;
    engine.setPriceHidden(false);
    run();

    expect(plotFills(fills, 800)).toHaveLength(3);
  });
});

/**
 * Session shading under the heatmap. While the map paints, the veil would grey the
 * map itself, so only the label stays. With the map off the veil draws as before.
 */
describe('ChartEngine — session shading under the heatmap', () => {
  // 08:00 UTC on 2024-01-01 is LONDON, index 2 of the golden sessions: a shaded band.
  const LONDON_0800 = 1_704_096_000;
  const londonBars = [bar(LONDON_0800), bar(LONDON_0800 + 60), bar(LONDON_0800 + 120)];
  const H = 400;

  /** Records the box of every `fillRect`, and every `fillText` string. */
  function sessionEngine(raf: RafLike = noopRaf): {
    engine: ChartEngine;
    rects: Array<{ x: number; y: number; w: number; h: number }>;
    texts: string[];
  } {
    const canvas = document.createElement('canvas');
    const wrap = document.createElement('div');
    const gutter = document.createElement('div');
    Object.defineProperty(wrap, 'clientWidth', { value: 800, configurable: true });
    Object.defineProperty(wrap, 'clientHeight', { value: H, configurable: true });
    document.body.append(wrap, canvas, gutter);
    const rects: Array<{ x: number; y: number; w: number; h: number }> = [];
    const texts: string[] = [];
    const grad = { addColorStop: () => undefined };
    const ctx = {
      setTransform: () => undefined, clearRect: () => undefined, beginPath: () => undefined,
      closePath: () => undefined, moveTo: () => undefined, lineTo: () => undefined, arc: () => undefined,
      rect: () => undefined, roundRect: () => undefined, fill: () => undefined, stroke: () => undefined,
      fillRect: (x: number, y: number, w: number, h: number) => { rects.push({ x, y, w, h }); },
      strokeRect: () => undefined,
      fillText: (t: string) => { texts.push(t); },
      setLineDash: () => undefined,
      save: () => undefined, restore: () => undefined, translate: () => undefined, scale: () => undefined,
      measureText: () => ({ width: 10 }), createLinearGradient: () => grad,
    };
    canvas.getContext = (() => ctx) as unknown as typeof canvas.getContext;
    const engine = new ChartEngine({ canvas, wrap, gutter, raf });
    engine.setSeeded(true);
    live = engine;
    engine.setSessions(golden.sessions as readonly SessionSpec[]);
    engine.setBars(londonBars);
    engine.setView({ off: 0, cnt: 3 });
    return { engine, rects, texts };
  }

  /** The veil is the one fill that runs from the canvas top down to the time axis. */
  const veils = <T extends { y: number; h: number }>(rects: ReadonlyArray<T>) =>
    rects.filter((r) => r.y === 0 && r.h === H - PAD_B);

  it('draws the veil and the label while the heatmap is not shown', () => {
    // The control: without it, the arm below passes on a fixture that shades nothing.
    const { engine, rects, texts } = sessionEngine();
    engine.draw();

    expect(veils(rects), 'session veil fills with the heatmap not shown').toHaveLength(1);
    expect(texts).toContain('LONDON');
  });

  it('drops the veil and keeps the label while the heatmap is shown', () => {
    const { engine, rects, texts } = sessionEngine();
    engine.setHeatmapShown(true);
    engine.draw();

    expect(veils(rects), 'session veil fills with the heatmap shown').toHaveLength(0);
    expect(texts).toContain('LONDON');
  });

  it('brings the veil back on its own when the heatmap stops painting', () => {
    // Through the booked frame, not a hand-called draw: a setter that schedules
    // nothing leaves the pane as it was until the tape moves.
    const frames: FrameRequestCallback[] = [];
    const raf: RafLike = { request: (cb) => frames.push(cb), cancel: () => undefined };
    const run = (): void => {
      const due = frames.splice(0);
      due.forEach((cb) => {
        cb(0);
      });
    };
    const { engine, rects } = sessionEngine(raf);
    engine.setHeatmapShown(true);
    run();
    expect(veils(rects), 'session veil fills with the heatmap shown').toHaveLength(0);

    rects.length = 0;
    engine.setHeatmapShown(false);
    run();

    expect(veils(rects), 'session veil fills after the heatmap stopped').toHaveLength(1);
  });

  describe('where the band that holds the newest bar ends (D629)', () => {
    const plotW = bands(800, false).plotW;

    it('runs to the plot edge at the live edge, over the gap', () => {
      // 3 bars and the 4-slot gap make 7 slots, so the fill used to stop at 3/7 of the plot.
      const { engine, rects } = sessionEngine();
      engine.draw();

      const [veil] = veils(rects);
      expect(veil.x + veil.w, 'right edge of the LONDON fill').toBeCloseTo(plotW, 5);
    });

    it('stops at its own last bar when a later session follows it', () => {
      // The control. 12:58 and 12:59 are LONDON, 13:00 and 13:01 are NEW_YORK: 4 bars
      // and the 4-slot gap make 8 slots, and LONDON holds 2 of them.
      const base = 1_704_067_200 + 12 * 3600 + 58 * 60;
      const { engine, rects } = sessionEngine();
      engine.setBars([bar(base), bar(base + 60), bar(base + 120), bar(base + 180)]);
      engine.setView({ off: 0, cnt: 4 });
      engine.draw();

      const [veil] = veils(rects);
      expect(veil.x + veil.w, 'right edge of the LONDON fill').toBeCloseTo((2 / 8) * plotW, 5);
    });
  });
});

/**
 * The DrawContext inverses (drawing-tools spec §5). The drawing layer cannot
 * compute them itself — `hi`/`lo`/`padT`/`padB`/`slots` are draw-locals.
 */
describe('ChartEngine — DrawContext inverses', () => {
  function captureDc(
    view: { off: number; cnt: number } = { off: 0, cnt: 10 },
    tickSize?: number,
  ) {
    const { engine } = makeEngine(800, 400);
    let seen: import('./types').DrawContext | null = null;
    engine.registerOverlay({ draw: (dc) => { seen = dc; } });
    if (tickSize !== undefined) engine.setTickSize(tickSize);
    engine.setBars(
      Array.from({ length: 10 }, (_, i) => ({
        time: 1_704_067_200 + i * 300,
        open: 100, high: 110, low: 90, close: 100, volume: 1, bidVolume: 0, askVolume: 0,
      })),
    );
    engine.setView(view);
    engine.draw();
    if (!seen) throw new Error('overlay never drew');
    return seen as import('./types').DrawContext;
  }

  it('carries the product tick, so an overlay can count in ticks', () => {
    // WP-B bins the resting bars and the profile rows in ticks, and `tickSize` is
    // engine state an overlay has no other way to reach.
    expect(captureDc({ off: 0, cnt: 10 }, 0.25).tickSize).toBe(0.25);
  });

  it('reports a zero tick before the HELLO facts land', () => {
    // The same value `rowStep` already reads as "no tick yet", so an overlay sees
    // the unknown rather than a plausible wrong one.
    expect(captureDc().tickSize).toBe(0);
  });

  it('publishes lastPx and lastTs off the WHOLE buffer, not the scrolled-back view', () => {
    const dc = captureDc({ off: 0, cnt: 4 });
    expect(dc.vb[dc.vb.length - 1].time).toBe(1_704_067_200 + 3 * 300);
    expect(dc.lastTs).toBe(1_704_067_200 + 9 * 300);
    expect(dc.lastPx).toBe(100);
  });

  it('y2px is the exact inverse of px2y', () => {
    const dc = captureDc();
    for (const y of [dc.padT, 150, 222.5, dc.H - dc.padB]) {
      expect(dc.px2y(dc.y2px(y))).toBeCloseTo(y, 6);
    }
    expect(dc.y2px(dc.padT)).toBeCloseTo(dc.hi, 6); // top of the plot = the high
  });

  it('x2i is the exact inverse of i2x — and stays FRACTIONAL between bars', () => {
    const dc = captureDc();
    for (const i of [0, 3, 7.5]) expect(dc.x2i(dc.i2x(i))).toBeCloseTo(i, 6);

    // Halfway between two bar centres must NOT resolve to a bar. Rounding here is
    // the ±half-slot snap ruling 2C removed; at 800px/136 gutter that is ~3.3px,
    // more than half the 6px hit tolerance.
    const mid = (dc.i2x(3) + dc.i2x(4)) / 2;
    expect(dc.x2i(mid)).toBeCloseTo(3.5, 6);
    expect(Number.isInteger(dc.x2i(mid))).toBe(false);
  });
});

/**
 * The pointer seam (spec §5). The engine owns pointerdown/move/up for drag-to-pan
 * and captures the pointer, so a drawing layer with its own listeners would race
 * it. First refusal instead — and the crucial property is that DECLINING leaves
 * panning byte-for-byte as it was.
 */
describe('ChartEngine — PointerClient first refusal', () => {
  const bars100 = () => Array.from({ length: 100 }, (_, i) => bar(1_704_067_200 + i * 300));

  function armed(claim: boolean) {
    const { engine, canvas } = makeEngine(800, 400);
    engine.setBars(bars100());
    engine.setView({ off: 20, cnt: 40 });
    stubRect(canvas, 800, 400);
    const calls: string[] = [];
    let downCtx: import('./types').HitContext | null = null;
    engine.setPointerClient({
      onPointerDown: (_e, hc) => { calls.push('down'); downCtx = hc; return claim; },
      onPointerMove: () => { calls.push('move'); },
      onPointerUp: () => { calls.push('up'); },
      onHoverMove: () => { calls.push('hover'); },
    });
    return { engine, canvas, calls, ctx: () => downCtx };
  }

  it('a DECLINING client leaves drag-to-pan exactly as it was', () => {
    const { engine, canvas, calls } = armed(false);
    canvas.dispatchEvent(ptr('pointerdown', 400, 200));
    canvas.dispatchEvent(ptr('pointermove', 483, 200));
    expect(engine.getView().off).toBe(20 - dragSlots(83, 40)); // identical to the no-client drag test
    canvas.dispatchEvent(ptr('pointerup', 483, 200));
    expect(calls).toEqual(['down']); // consulted once, then never routed to
  });

  it('a CLAIMING client suppresses the pan and receives move/up', () => {
    const { engine, canvas, calls } = armed(true);
    canvas.dispatchEvent(ptr('pointerdown', 400, 200));
    canvas.dispatchEvent(ptr('pointermove', 483, 200));
    canvas.dispatchEvent(ptr('pointerup', 483, 200));
    expect(engine.getView().off).toBe(20); // the view never moved
    expect(calls).toEqual(['down', 'move', 'up']);
  });

  it('hands the claiming client a usable HitContext (pointer px → data space)', () => {
    const { canvas, ctx } = armed(true);
    canvas.dispatchEvent(ptr('pointerdown', 400, 200));
    const hc = ctx();
    if (!hc) throw new Error('no hit context');
    expect(hc.x).toBe(400);
    expect(hc.y).toBe(200);
    expect(hc.px2y(hc.y2px(200))).toBeCloseTo(200, 6); // y ⇄ price round-trips
    expect(hc.i2x(hc.x2i(400))).toBeCloseTo(400, 6); // x ⇄ index round-trips
    // Absolute, not just self-consistent: the first slot's centre sits half a slot into
    // the PLOT. The round-trips above hold under any plot width, which is exactly how a
    // whole-pane mapping survived them (G4).
    expect(hc.i2x(0)).toBeCloseTo((0.5 / 40) * bands(800, false).plotW, 6);
    expect(hc.vb).toHaveLength(40); // the visible slice, for ts ⇄ index
  });

  it('hover is offered in POINTER mode too, and never claims the pointer', () => {
    const { engine, canvas, calls } = armed(false);
    engine.setCursorMode('pointer'); // crosshair off — a drawing must still be grabbable
    canvas.dispatchEvent(new MouseEvent('mousemove', { clientX: 300, clientY: 200 }));
    expect(calls).toEqual(['hover']);
    canvas.dispatchEvent(ptr('pointerdown', 400, 200));
    canvas.dispatchEvent(ptr('pointermove', 483, 200));
    expect(engine.getView().off).toBe(20 - dragSlots(83, 40)); // hover changed nothing about the pan
  });

  it('clearing the client mid-press drops its ownership instead of stranding the pan', () => {
    const { engine, canvas, calls } = armed(true);
    canvas.dispatchEvent(ptr('pointerdown', 400, 200));
    engine.setPointerClient(null);
    canvas.dispatchEvent(ptr('pointermove', 483, 200));
    canvas.dispatchEvent(ptr('pointerup', 483, 200));
    expect(calls).toEqual(['down']); // no further routing
    expect(engine.getView().off).toBe(20); // and no half-started pan either
  });
});

/**
 * V6 — the profile band draws in the pre-price layer (VD12). `drawProfileBand` runs
 * immediately BEFORE `drawLevelLines`, not at the `registerOverlay` seam, because F12b
 * revision 4 requires the VAH/POC/VAL dashed lines to stay visible across the band and a
 * registered overlay paints over them (it runs after the candles).
 *
 * The ordering assertion is the point of this block. Without it the call can be moved
 * after `drawLevelLines` and nothing fails, which leaves the revision-4 requirement
 * unpinned. `levelsOverlay.ts:67` is the FIRST `setLineDash` of the whole draw pass —
 * every other one is at `ChartEngine.ts:1001`+, after the candles — so its index marks
 * where the level lines begin.
 */
describe('ChartEngine — the VP/DP band (V6)', () => {
  const flatBars = (): MinuteBar[] =>
    Array.from({ length: 10 }, (_, i) => ({
      time: 1_704_067_200 + i * 300,
      open: 100,
      high: 110,
      low: 90,
      close: 100,
      volume: 1,
      bidVolume: 0,
      askVolume: 0,
    }));

  const W = 800;
  const BAND_W = 105;
  /** In-plot form (VD6): the last 105 px of the plot, so the volume bars anchor here.
   *  800 px is below `PROFILE_MIN_W`, so this is the narrow arm and the plot ends at the
   *  narrow chrome. Read from `bands()` rather than written down, so the arm moving moves
   *  the expectation with it (G4). */
  const BAND_RIGHT = bands(W, true).plotW;

  const H = 400;

  /**
   * Six DISTINCT hex values for the six tokens the band can reach, so `mix` returns a
   * different `rgb` triple per tone and the colour channel carries information. The
   * earlier V6 block asserted only alpha, on the premise that jsdom resolves no CSS
   * variables; that premise is false (`getComputedStyle` returns an inline custom
   * property set on `documentElement`), and believing it left every tone mutation alive.
   */
  const TOKEN: Record<string, string> = {
    '--accent': '#010203',
    '--ink': '#040506',
    '--ink-mid': '#070809',
    '--bull': '#0a0b0c',
    '--bear': '#0d0e0f',
    '--line-soft': '#101112',
    '--bg3': '#131415',
    // The pane's own ground, which is what the band paints since the operator asked for the
    // two to match. It has to be set here or `C.bg` resolves to the empty string in jsdom and
    // the ground draws with an unidentifiable fill.
    '--bg0': '#161718',
  };
  const RGB = {
    acc: '1,2,3',
    ink: '4,5,6',
    mid: '7,8,9',
    bull: '10,11,12',
    bear: '13,14,15',
    line: '16,17,18',
    bg3: '19,20,21',
  };

  beforeEach(() => {
    for (const [k, v] of Object.entries(TOKEN)) document.documentElement.style.setProperty(k, v);
  });
  afterEach(() => {
    for (const k of Object.keys(TOKEN)) document.documentElement.style.removeProperty(k);
  });

  type Op =
    | { op: 'fillRect'; x: number; y: number; w: number; h: number; fill: string }
    | { op: 'dash' };

  /** An engine whose context records fillRect (with its fill) and setLineDash IN ORDER.
   *  The width is a parameter because the band has two forms and 800 only reaches one:
   *  below `PROFILE_MIN_W` the profile is the in-plot overlay these tests describe, and
   *  the reserved-column form needs a pane wide enough to open the wide arm. */
  function orderedEngine(w = W): { engine: ChartEngine; ops: Op[] } {
    const canvas = document.createElement('canvas');
    const wrap = document.createElement('div');
    const gutter = document.createElement('div');
    Object.defineProperty(wrap, 'clientWidth', { value: w, configurable: true });
    Object.defineProperty(wrap, 'clientHeight', { value: 400, configurable: true });
    document.body.append(wrap, canvas, gutter);
    const ops: Op[] = [];
    const grad = { addColorStop: () => undefined };
    const ctx = {
      fillStyle: '',
      setTransform: () => undefined, clearRect: () => undefined, beginPath: () => undefined,
      closePath: () => undefined, moveTo: () => undefined, lineTo: () => undefined, arc: () => undefined,
      rect: () => undefined, roundRect: () => undefined, fill: () => undefined, stroke: () => undefined,
      fillRect: (x: number, y: number, w: number, h: number) => {
        ops.push({ op: 'fillRect', x, y, w, h, fill: String(ctx.fillStyle) });
      },
      strokeRect: () => undefined,
      fillText: () => undefined,
      setLineDash: () => {
        ops.push({ op: 'dash' });
      },
      save: () => undefined, restore: () => undefined, translate: () => undefined, scale: () => undefined,
      measureText: () => ({ width: 10 }), createLinearGradient: () => grad,
    };
    canvas.getContext = (() => ctx) as unknown as typeof canvas.getContext;
    const engine = new ChartEngine({ canvas, wrap, gutter, raf: noopRaf });
    engine.setSeeded(true);
    live = engine;
    return { engine, ops };
  }

  const levels = (vpBand: LevelsData['vpBand']): LevelsData => ({
    kl: [{ px: 100, cls: 'sup', d: 'A LEVEL' }],
    gex: [],
    zg: null,
    cob: [],
    lqm: [],
    lts: [],
    vpBand,
  });

  const BAND: NonNullable<LevelsData['vpBand']> = {
    bins: [
      { price: 98, volume: 10, delta: -6 },
      { price: 100, volume: 30, delta: 20 },
      { price: 102, volume: 20, delta: 0 },
    ],
    binSize: 2,
    poc: 100,
    vah: 102,
    val: 100,
    // Off through this whole block. The names are drawn by a SECOND pass that the engine
    // calls after the level lines, and every case here is about the bars: their tone, their
    // alpha, their anchor and the order the band draws in. A tag emits a backing `fillRect`
    // of its own, which the bar filters below would have to learn to exclude, and excluding
    // it would weaken exactly the filters that carry the assertions. `draw.test.ts` owns the
    // tags, including the R8 toggle in both of its states.
    tags: false,
  };

  function drawWith(vpBand: LevelsData['vpBand'], flags?: Partial<OverlayFlags>): Op[] {
    const { engine, ops } = orderedEngine();
    engine.setBars(flatBars());
    engine.setView({ off: 0, cnt: 10 });
    if (flags) engine.setOverlayFlags({ ...defaultOverlayFlags(), ...flags });
    engine.setLevels(levels(vpBand));
    engine.draw();
    return ops;
  }

  type Rect = Extract<Op, { op: 'fillRect' }>;
  /** The rgb triple out of `rgba(r,g,b,a)` — which tone the bar was drawn in. */
  const rgbOf = (fill: string) => fill.slice(fill.indexOf('(') + 1, fill.lastIndexOf(','));

  /**
   * Ruling 1 anchors BOTH the volume bar and its delta tip to the same right edge, so
   * "ends at the band's right edge" no longer separates them and the old helper that
   * split them on it would now return every bar as a volume bar. What does separate them
   * is the tone, which ruling 2 and ruling 8 between them made total: volume is `mid` or
   * `ink` and never anything else, delta is `bull` or `bear` and never anything else, and
   * there is no toggle left that can move either set. Reading the split off the tone is
   * therefore reading it off the thing the arrangement is now defined by.
   *
   * Every band rect ends at the right edge; the `endsAtRight` premise stays as an
   * assertion inside the cases rather than as the filter, so a bar that came unanchored
   * fails rather than quietly leaving the set.
   *
   * The tone alone is not enough of a filter, because it is read off the whole canvas op
   * log rather than off the band's own ops, and the session shading is painted as
   * `mix(C.mid, 0.045)` (`ChartEngine.ts:966-967`), which is the identical rgb triple to a
   * `mid` volume bar once `rgbOf` has discarded the alpha. No fixture here calls
   * `setSessions`, so no such rect exists today and the helper is correct by an accident of
   * setup that only some of these cases know about; the count assertions are what would
   * break, and they would break as a mysterious number rather than as a legible failure.
   * So the alpha is part of the filter. It cannot exclude a real band bar, since the four
   * values below are every alpha a band rect can take, and it excludes anything else
   * painted in a band tone. The x extent is deliberately NOT used for this: a bar drawn
   * outside the band must fail an assertion, not vanish from the set, which is the same
   * reason `atRight` is not the filter either.
   */
  const atRight = (o: Op, edge: number) =>
    o.op === 'fillRect' && Math.abs(o.x + o.w - edge) < 1e-9;
  /** `rgba(r,g,b,a)` to a. Both the filter below and the value-area cases read it. */
  const alphaOf = (fill: string) => Number(fill.slice(fill.lastIndexOf(',') + 1, -1));
  /** STRONG and WEAK (1 and 0.34), each times the arm's own alpha (1 reserved, 0.6 in-plot). */
  const BAND_ALPHAS = [1, 0.6, 0.34, 0.34 * 0.6];
  const toned = (ops: Op[], tones: readonly string[]) =>
    ops.filter(
      (o): o is Rect =>
        o.op === 'fillRect' &&
        tones.includes(rgbOf(o.fill)) &&
        BAND_ALPHAS.some((a) => Math.abs(a - alphaOf(o.fill)) < 1e-9),
    );
  const volBars = (ops: Op[]) => toned(ops, [RGB.mid, RGB.ink]);
  const deltaBars = (ops: Op[]) => toned(ops, [RGB.bull, RGB.bear]);
  /** Volume bars ordered by row, top of the pane first (so descending price). */
  const rows = (ops: Op[]) => [...volBars(ops)].sort((a, b) => a.y - b.y);

  it('draws the band when the spec is present', () => {
    const bars = volBars(drawWith(BAND));
    expect(bars).toHaveLength(3);
    // One shared scale over the whole 105, since ruling 1 collapsed the two sub-bands into
    // one bar: 0.9 * 105 / 30, so the POC bar is the longest and still inside the band.
    expect(Math.max(...bars.map((b) => b.w))).toBeCloseTo(0.9 * BAND_W, 9);
    expect(Math.max(...bars.map((b) => b.w))).toBeLessThan(BAND_W);
    for (const b of bars) expect(atRight(b, BAND_RIGHT)).toBe(true);
  });

  it('draws nothing when the spec is null', () => {
    expect(volBars(drawWith(null))).toHaveLength(0);
  });

  it('draws nothing when the spec is absent entirely (P4a fixtures)', () => {
    const { engine, ops } = orderedEngine();
    engine.setBars(flatBars());
    engine.setView({ off: 0, cnt: 10 });
    engine.setLevels({ kl: [], gex: [], zg: null, cob: [], lqm: [], lts: [] });
    engine.draw();
    expect(volBars(ops)).toHaveLength(0);
  });

  // The value-area distinction is drawn in the alpha alone; `alphaOf` is declared with the
  // band filters above, which need it for the same reason.

  it('draws the value area at full alpha and everything outside it receding', () => {
    // val 100, vah 102, so the 98 row is outside on both its bars. Rows are identified by
    // POSITION, not by length: picking the "inside" bar by width picks the POC bar, which
    // stays inside the value area under any collapse of [val, vah], so the arm asserting
    // full alpha would pass for a reason unrelated to the value area.
    const [top, mid, bottom] = rows(drawWith(BAND)); // price 102, 100, 98
    expect(alphaOf(top.fill)).toBeCloseTo(0.6, 9); // 102 = vah, inside
    expect(alphaOf(mid.fill)).toBeCloseTo(0.6, 9); // 100 = val = poc, inside
    expect(alphaOf(bottom.fill)).toBeCloseTo(0.34 * 0.6, 9); // 98, below val
  });

  // D274 / A7-X1 moved the two ordinary rows here from 0.74 to 0.66, and the number moving
  // IS the finding rather than a consequence of it. This pane is the IN-PLOT arm, which the
  // case above proves independently by reading `INLINE_ALPHA` off the fill; the study gives
  // that arm the base `.pbar { height: 66% }` and reserves 74 % for `.profile.gutter`, so
  // the old expectation had encoded the gutter value on the arm the study exempts. The POC
  // row does not move, because its rule outranks the gutter rule on specificity and applies
  // to both arms; that asymmetry is the half a careless per-arm split would break, and it is
  // asserted here at the engine seam as well as at the layout one.
  it('draws each bin on its own row, POC taller, at the ruled proportions', () => {
    const [top, mid, bottom] = rows(drawWith(BAND));
    // Every row is drawn centred on px2y(price), so the pixels-per-price is readable off
    // the drawn centres and the expected heights follow WITHOUT hardcoding the pane's
    // price padding. The 2-point bin extent is what `binSize` buys.
    const centre = (r: Rect) => r.y + r.h / 2;
    const perPrice = (centre(bottom) - centre(top)) / 4; // prices 98 and 102
    const extent = 2 * perPrice; // binSize
    expect(perPrice).toBeGreaterThan(0);
    expect(top.h).toBeCloseTo(extent * 0.66 - 1, 9);
    expect(bottom.h).toBeCloseTo(extent * 0.66 - 1, 9);
    expect(mid.h).toBeCloseTo(extent * 0.88 - 1, 9); // the POC row, price 100
    expect(mid.h).toBeGreaterThan(top.h);
  });

  /**
   * Ruling 1's arrangement, at the engine seam: one bar per row carrying the unsigned
   * total, with the delta tip drawn COINCIDENT inside it from the same right edge. The
   * previous arrangement put the two on opposite sides of a zero rule at a fixed x, and
   * the assertion that separated them was that x; the rule is gone with it (ruling 2), so
   * what separates them now is that the tip is shorter than, and contained by, the bar it
   * sits in.
   */
  it('draws the delta tip inside its own volume bar, off the same right edge', () => {
    const ops = drawWith(BAND);
    const deltas = deltaBars(ops);
    expect(deltas).toHaveLength(2); // the 0-delta bin at 102 draws nothing at all
    const byRow = new Map(volBars(ops).map((b) => [b.y, b]));
    for (const d of deltas) {
      const vol = byRow.get(d.y);
      if (!vol) throw new Error('a delta tip drew on a row with no volume bar'); // premise
      expect(atRight(d, BAND_RIGHT)).toBe(true); // same right edge, so it is a tip
      expect(d.w).toBeLessThanOrEqual(vol.w); // contained, which is what "inside" means
      expect(d.h).toBe(vol.h);
    }
    // The sign is carried by the colour and by nothing else, which is what makes ruling 8
    // load-bearing: with the greyscale option withdrawn there is no state in which the
    // colour is ABSENT. D274 cut the clause that followed, "so there is no state in which
    // the sign is unreadable", because it does not follow and four such states exist; the
    // module docstring lists them. A test comment asserting an absolute is the worse of the
    // two places to leave one, since it is what makes a later reader stop looking.
    const price = (y: number) => (y === rows(ops)[0].y ? 102 : y === rows(ops)[1].y ? 100 : 98);
    for (const d of deltas) {
      expect(rgbOf(d.fill)).toBe(price(d.y) === 100 ? RGB.bull : RGB.bear);
    }
  });

  it('paints each row volume first, so the tip is not buried under its own bar', () => {
    // The order is the whole mechanism of the overlay, and it was the one guard in the
    // redraw that nothing could tell from its reverse. Both rects are opaque on this arm,
    // so drawing the tip first does not blend, it hides: the delta profile disappears for
    // every row in the value area, which is the arm the operator reserved the column for
    // and the rows a trader actually reads. Asserted on the op log rather than on the
    // returned bars, because that catches a reordering at either end, the push in
    // `layoutProfileBand` or the draw loop that consumes it.
    const ops = drawWith(BAND);
    const vols = volBars(ops);
    const deltas = deltaBars(ops);
    expect(deltas.length).toBeGreaterThan(0); // premise: there is an order to check
    for (const d of deltas) {
      const vol = vols.find((v) => v.y === d.y);
      if (!vol) throw new Error('a delta tip drew on a row with no volume bar'); // premise
      expect(ops.indexOf(vol)).toBeLessThan(ops.indexOf(d));
    }
  });

  it('draws the whole band in grey, one step up on the POC row (ruling 2)', () => {
    // Ruling 2 made grey the ONLY appearance the volume bars have, so this is no longer a
    // toggle's other state: the C3 pair that used to select it is gone, and a spec cannot
    // ask for the accent any more. The POC row keeps its step up, which is the only
    // distinction left inside the volume set.
    const [top, mid, bottom] = rows(drawWith(BAND)); // prices 102, 100, 98
    expect(rgbOf(mid.fill)).toBe(RGB.ink); // POC row, the strongest grey
    expect(rgbOf(top.fill)).toBe(RGB.mid);
    expect(rgbOf(bottom.fill)).toBe(RGB.mid);
  });

  it('draws nothing when the KEY LEVELS master is off', () => {
    // The band is a `keyLevelsGear` sub-toggle, so it belongs to the same master every
    // other key-levels consumer honours (`levelsOverlay.ts:76`). Without this the profile
    // survives a gear the trader used to clear the chart.
    expect(volBars(drawWith(BAND, { kl: false }))).toHaveLength(0);
    expect(deltaBars(drawWith(BAND, { kl: false }))).toHaveLength(0);
    expect(volBars(drawWith(BAND, { kl: true }))).toHaveLength(3); // control
  });

  // VD12. This is the assertion the plan's named mutation flips.
  it('draws the band BEFORE the level lines, so the dashed levels stay visible', () => {
    const ops = drawWith(BAND);
    const first = volBars(ops)[0];
    const firstBar = ops.indexOf(first);
    const firstDash = ops.findIndex((o) => o.op === 'dash');
    expect(firstBar).toBeGreaterThanOrEqual(0);
    expect(firstDash).toBeGreaterThanOrEqual(0); // premise: the level lines did draw
    expect(firstBar).toBeLessThan(firstDash);
  });

  /**
   * F1 of `docs/chart-gutter-redesign-g1-g4-review.md`, the blocker. G4 reserved a 105 px
   * column for the profile on the wide arm while `drawProfileBand` went on computing its
   * rect from `gut`, which is the PLOT's right edge. So the reserved column stayed empty
   * and the profile went on painting over the candles: 105 px of chrome that no code can
   * fill, and the overlap it was reserved to end still there. GD2's own rationale is the
   * invariant that breaks, in as many words, "nothing worse than today ever ships".
   *
   * The narrow arm is unaffected and is the block above: with the profile collapsed
   * `profileX0` IS the plot's right edge, so the in-plot overlay is what GD1 rules and
   * what the existing tests already pin. Only the wide arm can tell the two apart.
   *
   * Session shading is off because it spans the plot and would end at `plotW` on its own,
   * which is the edge the second assertion needs to find empty.
   */
  it('draws into the reserved column on the wide arm, not over the candles', () => {
    const { engine, ops } = orderedEngine(1384);
    engine.setBars(flatBars());
    engine.setView({ off: 0, cnt: 10 });
    engine.setOverlayFlags({ ...defaultOverlayFlags(), sess: false });
    engine.setLevels(levels(BAND));
    engine.draw();
    const b = engine.debugState().bands;
    expect(b.profileInline).toBe(false); // premise: this is the arm under test
    const bars = [...volBars(ops), ...deltaBars(ops)];
    expect(bars).toHaveLength(5); // three volume bars, two delta tips
    for (const r of bars) {
      expect(atRight(r, b.profileX1)).toBe(true); // in the reserved column
      expect(r.x).toBeGreaterThanOrEqual(b.profileX0);
    }
    // And nothing left anchored to the plot's own right edge. The band's GROUND is
    // excluded by tone the same way the bars are selected by it: it paints in `bg`, and
    // on this arm it is the one rect that spans the whole column.
    expect(ops.filter((o) => atRight(o, b.plotW))).toHaveLength(0);
  });

  /**
   * V7 of `docs/vp-dp-sprint-plan.md`. The 0.6 the three cases above assert is VD6's "at
   * reduced alpha", and it is a property of the IN-PLOT form alone: there the bars are
   * painted across the candles and have to recede behind them. In the reserved column
   * there is nothing behind them to recede from, so the same factor only makes the band
   * faint. It costs more than brightness. The value-area distinction is drawn in the alpha
   * and in nothing else (VD13), so multiplying both arms of it by 0.6 compresses 1.0
   * against 0.34 into 0.6 against 0.204, which is the reading the band exists to give.
   *
   * The narrow arm keeps the 0.6, so those three cases are this one's control and must
   * stay green: a fix that lifted the alpha on both arms would pass here and fail there.
   */
  it('draws the reserved-column form at full alpha, not the in-plot 0.6', () => {
    const { engine, ops } = orderedEngine(1384);
    engine.setBars(flatBars());
    engine.setView({ off: 0, cnt: 10 });
    engine.setOverlayFlags({ ...defaultOverlayFlags(), sess: false });
    engine.setLevels(levels(BAND));
    engine.draw();
    const b = engine.debugState().bands;
    expect(b.profileInline).toBe(false); // premise: this is the arm under test
    const wide = volBars(ops).sort((p, q) => p.y - q.y);
    expect(wide).toHaveLength(3); // premise: the band drew, one volume bar per bin
    // Rows by POSITION, as above: prices 102, 100, 98 against val 100 and vah 102.
    expect(alphaOf(wide[0].fill)).toBeCloseTo(1, 9); // 102 = vah, inside
    expect(alphaOf(wide[1].fill)).toBeCloseTo(1, 9); // 100 = val = poc, inside
    expect(alphaOf(wide[2].fill)).toBeCloseTo(0.34, 9); // 98, below val, still receding
    // A tip takes its ROW's alpha, not a fixed one: the 98 row is below `val` and recedes,
    // so its tip recedes with it. Asserting equality with the bar the tip sits inside is
    // what the arrangement actually requires, and it is the assertion that catches a fix
    // that lifted only the volume set and left the tip at a different strength.
    const byRow = new Map(volBars(ops).map((v) => [v.y, v]));
    const tips = deltaBars(ops);
    expect(tips).toHaveLength(2); // premise: both tips drew on this arm too
    for (const d of tips) {
      const vol = byRow.get(d.y);
      if (!vol) throw new Error('a delta tip drew on a row with no volume bar'); // premise
      expect(alphaOf(d.fill)).toBeCloseTo(alphaOf(vol.fill), 9);
    }
    expect(new Set(tips.map((d) => alphaOf(d.fill))).size).toBe(2); // and they differ
    // The band's ground, which exists on THIS arm only. It was the study's `--plot-2` until
    // the operator asked for the column to match the chart, and it is the pane's own `--bg0`
    // now. Painted flat rather than through `mix`, so it carries no alpha to assert.
    const ground = ops.filter(
      (o): o is Rect =>
        o.op === 'fillRect' && o.w === b.profileX1 - b.profileX0 && o.fill === TOKEN['--bg0'],
    );
    expect(ground).toHaveLength(1);
    expect(ground[0].x).toBeCloseTo(b.profileX0, 9);
    // Down the WHOLE plot, which is what the zero rule used to assert before ruling 2
    // removed it. The column is reserved for the band's full height whether or not a bin
    // reaches that far, so a ground sized to the bars would leave the reservation visible.
    expect(ground[0].y).toBe(PAD_T);
    expect(ground[0].h).toBe(H - PAD_T - PAD_B); // the plot's height, not the canvas's
  });

  /**
   * The ground is painted BEFORE the empty-profile return, and this is the case that says
   * so. Written because the mutation that moved it after the return survived every other
   * case in this file and in `draw.test.ts`: with the profile empty the wide arm reserved
   * 105 px of chrome and then painted nothing into it, which is a hole in the frame rather
   * than an empty band, and no test could see it.
   *
   * The column is reserved by the LAYOUT, which knows nothing about whether a bin is in
   * range. The bins here are real and simply outside the visible price range, which is the
   * live shape of this: a vertical pan away from the profile empties it without emptying
   * the spec, and `profileBandLayout` culls rather than clamps (operator order A/D1).
   */
  it('paints the reserved column even when no bin is in range', () => {
    const { engine, ops } = orderedEngine(1384);
    engine.setBars(flatBars());
    engine.setView({ off: 0, cnt: 10 });
    engine.setOverlayFlags({ ...defaultOverlayFlags(), sess: false });
    engine.setLevels(levels({ ...BAND, bins: [{ price: 5000, volume: 10, delta: 4 }] }));
    engine.draw();
    const b = engine.debugState().bands;
    expect(b.profileInline).toBe(false); // premise: this is the arm under test
    expect(volBars(ops)).toHaveLength(0); // premise: nothing was in range, so nothing drew
    const ground = ops.filter(
      (o): o is Rect =>
        o.op === 'fillRect' && o.w === b.profileX1 - b.profileX0 && o.fill === TOKEN['--bg0'],
    );
    expect(ground).toHaveLength(1);
    expect(ground[0].h).toBe(H - PAD_T - PAD_B);
  });

  /**
   * The ground is the reserved column's own background (`.profile.gutter` in the study),
   * and the study's OVERLAY variant sets it transparent because there the band sits over
   * the candles and a ground would hide them. That difference is the whole of the arm
   * distinction at the paint level, so it gets its own case rather than riding on the
   * alpha one: a ground painted on the narrow arm blanks 105 px of chart.
   */
  it('paints no ground on the in-plot arm, where it would hide the candles', () => {
    // Identified by WIDTH as well as colour, and that is not belt-and-braces. While the
    // ground was `bg3` the colour alone was enough, because nothing else on the canvas took
    // it flat. Now that it is `bg`, the tag backings are `bg` fillRects too on both arms, so
    // a colour-only filter would count three of them here and this case would fail for a
    // reason that has nothing to do with a ground. The ground is the one rect that spans the
    // whole band; a three-letter name is 18 px.
    const ops = drawWith(BAND);
    const wide = ops.filter(
      (o) => o.op === 'fillRect' && o.fill === TOKEN['--bg0'] && o.w === PROFILE_W,
    );
    expect(wide).toHaveLength(0);
    expect(volBars(ops)).toHaveLength(3); // control: the band did draw on this arm
  });
});

/**
 * V8 of `docs/vp-dp-sprint-plan.md`: the three value-area lines run across the band, and
 * every other line still stops at the plot's right edge (F12b revision 4). A trader reads
 * the profile against the prices it was built from, and a line that stops short of the
 * bars makes them two panels side by side instead of one reading.
 *
 * Identity comes from `LevelLine.va`, which is the same field G13 dashes the trio off, and
 * NOT from `levels.vpBand`'s copy of the same three prices. `types.ts:105-108` records why:
 * the spec is null whenever the band is off or collapsed, so sourcing from it would make
 * the extension depend on a second thing.
 *
 * Both arms are asserted because only one of them can be got wrong. On the narrow arm
 * `profileX1` IS the plot's right edge, so extending to it is the same pixel and nothing
 * moves; that is the correct behaviour, not a miss, since there is no column to extend
 * into. Writing the extension against a constant 105 instead of against `bands()` is what
 * the narrow-arm case catches.
 */
describe('ChartEngine: the value-area lines cross the band (V8)', () => {
  const bars = (): MinuteBar[] =>
    Array.from({ length: 10 }, (_, i) => ({
      time: 1_704_067_200 + i * 300,
      open: 100,
      high: 110,
      low: 90,
      close: 100,
      volume: 1,
      bidVolume: 0,
      askVolume: 0,
    }));

  /** Four key levels and a GEX line, of which three carry `va`. `withVa` false is the
   *  control: the SAME five lines at the same prices, so anything that changes between the
   *  two runs changed because of `va` and not because of a price, a class or a count. */
  const vaLevels = (withVa: boolean): LevelsData => ({
    kl: [
      { px: 102, cls: 'res', d: 'VAH', ...(withVa ? { va: 'vah' as const } : {}) },
      { px: 100, cls: 'sup', d: 'POC', ...(withVa ? { va: 'poc' as const } : {}) },
      { px: 98, cls: 'sup', d: 'VAL', ...(withVa ? { va: 'val' as const } : {}) },
      { px: 105, cls: 'res', d: 'A LEVEL' },
    ],
    gex: [{ px: 106, cls: 'gex', d: 'GEX HI' }],
    zg: null,
    cob: [],
    lqm: [],
    lts: [],
    vpBand: {
      bins: [{ price: 100, volume: 10, delta: 0 }],
      binSize: 2,
      poc: 100,
      vah: 102,
      val: 98,
      tags: true,
    },
  });

  /** The same payload with the band kept and every level dropped. It is the premise run
   *  for the narrow arm, whose own assertion is a negative and would be satisfied by a
   *  draw pass that emitted no level line at all. */
  const noLevels = (): LevelsData => ({ ...vaLevels(true), kl: [], gex: [] });

  function drawn(w: number, levels: LevelsData) {
    const { engine, lines, ops } = lineRecordingEngine(w, 400);
    engine.setBars(bars());
    engine.setView({ off: 0, cnt: 10 });
    engine.setLevels(levels);
    engine.draw();
    return { engine, lines, ops, b: engine.debugState().bands };
  }

  /** Horizontal strokes that begin at the pane's left edge, which is where a level line
   *  with no measured start begins. The grid rules and the last-price line share that
   *  shape, which is exactly why the control run below is what makes the count mean
   *  something: they are in both runs and never move. */
  const spans = (lines: Array<{ x0: number; y0: number; x1: number; y1: number }>) =>
    lines.filter((l) => l.y0 === l.y1 && l.x0 === 0);

  it('runs the three across the reserved column, and nothing else with them', () => {
    const { lines, b } = drawn(1384, vaLevels(true));
    expect(b.profileInline).toBe(false); // premise: this is the arm under test
    expect(b.profileX1).toBeGreaterThan(b.plotW); // premise: there is a column to cross
    expect(spans(lines).filter((l) => l.x1 === b.profileX1)).toHaveLength(3);
  });

  it('leaves every other line at the plot edge, including the GEX line', () => {
    // The control, and it is DIFFERENTIAL on purpose. Same five levels at the same prices
    // with `va` dropped, so the three that crossed no longer do. The plot-edge count is
    // asserted against the other run's rather than against a floor, because a floor is
    // met by the grid rules, the time axis and the last-price line on their own: forcing
    // `inRange` false culls every level line and an absolute `>= 5` still passes, which
    // makes the arm that is supposed to prove good input renders the one arm no mutation
    // touches. The relation holds by construction: the two runs differ in nothing but
    // `va`, so exactly three spans move off `plotW` and onto `profileX1`.
    const va = drawn(1384, vaLevels(true));
    va.engine.destroy(); // two engines in one case; the afterEach only holds the second
    const ctrl = drawn(1384, vaLevels(false));
    expect(ctrl.b.profileInline).toBe(false); // premise unchanged: the band is composed
    expect(spans(ctrl.lines).filter((l) => l.x1 === ctrl.b.profileX1)).toHaveLength(0);
    expect(spans(ctrl.lines).filter((l) => l.x1 === ctrl.b.plotW)).toHaveLength(
      spans(va.lines).filter((l) => l.x1 === va.b.plotW).length + 3,
    );
  });

  it('extends nothing on the narrow arm, where there is no column to extend into', () => {
    const bare = drawn(800, noLevels());
    bare.engine.destroy(); // as above: only the second engine reaches the afterEach
    const { lines, b } = drawn(800, vaLevels(true));
    expect(b.profileInline).toBe(true); // premise: the profile collapsed into the plot
    expect(b.profileX1).toBe(b.plotW); // and so the two edges are one pixel
    // Premise, against the no-levels run: the five level lines drew. The assertion below
    // is a negative, and a draw pass that culled every level would satisfy it as well.
    expect(spans(lines).filter((l) => l.x1 === b.plotW)).toHaveLength(
      spans(bare.lines).filter((l) => l.x1 === b.plotW).length + 5,
    );
    expect(spans(lines).filter((l) => l.x1 > b.plotW)).toEqual([]);
  });

  /**
   * V9's z-order, pinned at the CALL SITE rather than at the contract.
   *
   * `draw.test.ts` already asserts that `drawProfileTags` paints after `drawLevelLines`,
   * but it calls the two itself, so it pins the pair and not the engine. The defect the
   * V9 review found was in `ChartEngine.draw` alone: the tags were inside the band pass,
   * which VD12 puts BEFORE the lines, so the trio's own dashed line was stroked straight
   * through each name. Moving them back would leave that file green.
   */
  it('paints the value-area names after every stroke, not inside the band pass (V9)', () => {
    const { ops, b } = drawn(1384, vaLevels(true));
    const names = ['text:VAH', 'text:POC', 'text:VAL'];
    // Premise: the pane draws plenty of other text (price rows, the time axis), so the
    // three names are picked out by name rather than by being the only text there is.
    expect(ops.filter((o) => names.includes(o))).toEqual(names);
    // The trio's line is the only thing on the pane that ends at `profileX1` (V8), so the
    // last stroke reaching that edge is the last of the three lines to be laid down.
    const lastTrioStroke = ops.reduce(
      (acc, o, i) => (o.startsWith('stroke:') && o.slice(7).split(',').includes(String(b.profileX1)) ? i : acc),
      -1,
    );
    expect(lastTrioStroke).toBeGreaterThan(-1); // premise: the trio drew at all
    expect(ops.indexOf('text:VAH')).toBeGreaterThan(lastTrioStroke);
  });
});

/**
 * G6 of `docs/chart-gutter-redesign-plan.md` (`:698-732` at `0de3030`) — the resting-size
 * band leaves the plot for its own ruled column.
 *
 * The range was `:658-684` and was exact at `a2e6d53`; the plan has grown since, so it is
 * repointed and pinned. Pin the revision on a line range and it stops rotting: `git show
 * 0de3030:docs/chart-gutter-redesign-plan.md` resolves it whatever the file does next, and
 * `grep -n '^### G6\.'` finds it if the pin is ever dropped.
 *
 * `restingBand.test.ts` owns the geometry, the scale and the colour split. What is left
 * here is the wiring, which is the part that changes behaviour: the blocks used to be
 * drawn by `drawLevelLines` right-anchored at the plot's edge, over the candles, on an
 * absolute `min(90, size / 8)` scale. They now come from `restingBand.ts` and land
 * between `restX0` and `restX1`, and nothing is left painting into the plot.
 */
describe('ChartEngine — the resting-size band draws in its own column (G6)', () => {
  const bars = (): MinuteBar[] =>
    Array.from({ length: 10 }, (_, i) => ({
      time: 1_704_067_200 + i * 300,
      open: 100,
      high: 110,
      low: 90,
      close: 100,
      volume: 1,
      bidVolume: 0,
      askVolume: 0,
    }));

  const cobLevels = (): LevelsData => ({
    kl: [],
    gex: [],
    zg: null,
    cob: [
      { px: 105, size: 400 },
      { px: 100, size: 100 },
      { px: 95, size: 200 },
    ],
    lqm: [],
    lts: [],
  });

  function drawn(w = 800) {
    const { engine, fills } = recordingEngine(w, 400);
    engine.setBars(bars());
    engine.setView({ off: 0, cnt: 10 });
    engine.setOverlayFlags({ ...defaultOverlayFlags(), cob: true, sess: false, lt: false });
    engine.setLevels(cobLevels());
    engine.draw();
    return { engine, fills, b: engine.debugState().bands };
  }

  it('right-anchors every resting bar inside the ruled column, off the plot', () => {
    const { fills, b } = drawn();
    const inBand = fills.filter((f) => f.x >= b.restX0);
    expect(inBand).toHaveLength(3);
    // The 4px right inset, and the longest bar is the ruled 58.
    for (const f of inBand) expect(f.x + f.wid).toBeCloseTo(b.restX1 - 4, 9);
    expect(Math.max(...inBand.map((f) => f.wid))).toBeCloseTo(58, 9);
  });

  it('leaves nothing anchored to the plot edge, which is where they used to sit', () => {
    const { fills, b } = drawn();
    const atPlotEdge = fills.filter((f) => Math.abs(f.x + f.wid - b.plotW) < 1e-9);
    expect(atPlotEdge).toHaveLength(0);
  });

  it('draws no band at all with the COB gear off', () => {
    const { engine, fills } = recordingEngine(800, 400);
    engine.setBars(bars());
    engine.setView({ off: 0, cnt: 10 });
    engine.setOverlayFlags({ ...defaultOverlayFlags(), cob: false, sess: false, lt: false });
    engine.setLevels(cobLevels());
    engine.draw();
    const b = engine.debugState().bands;
    expect(fills.filter((f) => f.x >= b.restX0)).toHaveLength(0);
  });

  it('prints the absolute size beside each bar, which the relative length no longer carries', () => {
    const { engine, texts, calls } = textRecordingEngine(800, 400);
    engine.setBars(bars());
    engine.setView({ off: 0, cnt: 10 });
    engine.setOverlayFlags({ ...defaultOverlayFlags(), cob: true, sess: false, lt: false });
    engine.setLevels(cobLevels());
    engine.draw();
    for (const size of ['400', '100', '200']) expect(texts).toContain(size);
    // And beside means BESIDE ITS OWN BAR (section 1, operator ruling 2026-08-17): each
    // number right-aligns 4px left of its bar's left edge, so a short bar's number sits
    // further right than a long one's. `restingBand.test.ts` pins the layout; this is
    // the paint reading the layout's anchor rather than deciding its own, which a
    // string-only assertion cannot see.
    const b = engine.debugState().bands;
    const call = (t: string) => calls.find((c) => c.t === t);
    const at = (t: string) => call(t)?.x ?? Number.NaN;
    expect(at('400')).toBeCloseTo(b.restX1 - 4 - 58 - 4, 9); // the full-length bar
    expect(at('200')).toBeCloseTo(b.restX1 - 4 - 29 - 4, 9); // 200 of 400 is half of 58
    expect(at('100')).toBeGreaterThan(at('200'));
    // And `textX` is a RIGHT edge, which is only true while the draw pass says so. Flip the
    // alignment and every x above still passes while each number runs rightwards across its
    // own bar, which is a worse render than the one this case exists to pin.
    expect(call('400')?.align).toBe('right');
    expect(call('100')?.align).toBe('right');
  });

  /**
   * The colour split is against the NEWEST close in the buffer, not the last VISIBLE
   * bar's. Scrolled back, those are different prices, and the trader's question is where
   * the resting size sits relative to where the market is now, not relative to where it
   * was at the right-hand edge of a pane they have panned away from.
   *
   * Every other case here happens to sit at the live edge, where the two are the same
   * price and nothing can tell them apart; this one has to construct the difference.
   * Bars 0 to 4 close at 100 and are the visible window; bars 5 to 9 close at 106 and are
   * off to the right. A level at 103 is BELOW the newest close and ABOVE the last visible
   * one, so its colour is the whole of the answer.
   */
  it('splits the colours on the newest close, not the last visible one', () => {
    const canvas = document.createElement('canvas');
    const wrap = document.createElement('div');
    const gutter = document.createElement('div');
    Object.defineProperty(wrap, 'clientWidth', { value: 800, configurable: true });
    Object.defineProperty(wrap, 'clientHeight', { value: 400, configurable: true });
    document.body.append(wrap, canvas, gutter);
    document.documentElement.style.setProperty('--bull', '#0a0b0c');
    document.documentElement.style.setProperty('--bear', '#0d0e0f');
    const rects: Array<{ x: number; fill: string }> = [];
    const grad = { addColorStop: () => undefined };
    const ctx = {
      fillStyle: '',
      setTransform: () => undefined, clearRect: () => undefined, beginPath: () => undefined,
      closePath: () => undefined, moveTo: () => undefined, lineTo: () => undefined, arc: () => undefined,
      rect: () => undefined, roundRect: () => undefined, fill: () => undefined, stroke: () => undefined,
      fillRect: (x: number) => { rects.push({ x, fill: String(ctx.fillStyle) }); },
      strokeRect: () => undefined, fillText: () => undefined, setLineDash: () => undefined,
      save: () => undefined, restore: () => undefined, translate: () => undefined, scale: () => undefined,
      measureText: () => ({ width: 10 }), createLinearGradient: () => grad,
    };
    canvas.getContext = (() => ctx) as unknown as typeof canvas.getContext;
    const engine = new ChartEngine({ canvas, wrap, gutter, raf: noopRaf });
    engine.setSeeded(true);
    live = engine;

    engine.setBars(
      Array.from({ length: 10 }, (_, i) => ({
        time: 1_704_067_200 + i * 300,
        open: 100,
        high: 110,
        low: 90,
        close: i < 5 ? 100 : 106,
        volume: 1,
        bidVolume: 0,
        askVolume: 0,
      })),
    );
    engine.setView({ off: 0, cnt: 5 }); // scrolled back: the visible window ends at 100
    engine.setOverlayFlags({ ...defaultOverlayFlags(), cob: true, sess: false, lt: false });
    engine.setLevels({
      kl: [], gex: [], zg: null, lqm: [], lts: [],
      cob: [{ px: 103, size: 100 }],
    });
    engine.draw();

    const b = engine.debugState().bands;
    const inBand = rects.filter((r) => r.x >= b.restX0);
    expect(inBand).toHaveLength(1); // premise: the band drew, and drew once
    expect(inBand[0].fill).toBe('rgba(10,11,12,0.55)'); // --bull, i.e. below 106
    document.documentElement.style.removeProperty('--bull');
    document.documentElement.style.removeProperty('--bear');
  });
});

/**
 * The per-frame hit index (MH1b, D453). The draw pass writes it and `hitMark` reads it;
 * nothing outside the pass re-projects geometry, because D10 relative sizing and the
 * stack/pull screen-space clustering are both in-pass facts.
 */
describe('ChartEngine — per-frame hit index', () => {
  const ltMark = { ts: 100, tradeId: 'a', price: 2650, volume: 50, side: 'B' as const, threshold: 10 };
  const hit = (x: number, y: number, r = 8): MarkHit => ({ x, y, r, kind: 'largeTrade', mark: ltMark });

  /** An engine drawing 10 bars, plus a handle on what its one overlay pushes. */
  function hitEngine() {
    const { engine } = makeEngine(800, 400);
    let pushes: MarkHit[] = [];
    let offered: unknown = 'the overlay never drew';
    engine.registerOverlay({
      draw: (dc) => {
        offered = dc.pushHit;
        for (const h of pushes) dc.pushHit?.(h);
      },
    });
    engine.setBars(
      Array.from({ length: 10 }, (_, i) => ({
        time: 1_704_067_200 + i * 300,
        open: 100, high: 110, low: 90, close: 100, volume: 1, bidVolume: 0, askVolume: 0,
      })),
    );
    engine.setView({ off: 0, cnt: 10 });
    return {
      engine,
      push: (next: MarkHit[]) => { pushes = next; },
      offered: () => offered,
    };
  }

  it('has nothing to hit before the first draw', () => {
    const { engine, push } = hitEngine();
    push([hit(200, 150)]);
    expect(engine.hitMark(200, 150)).toBeNull();
  });

  it('returns the mark an overlay pushed, in canvas CSS px', () => {
    const { engine, push } = hitEngine();
    push([hit(200, 150)]);
    engine.draw();
    expect(engine.hitMark(200, 150)?.mark).toBe(ltMark);
    expect(engine.hitMark(208, 150)?.mark).toBe(ltMark); // 8 away, inside 8+3
    expect(engine.hitMark(212, 150)).toBeNull(); // 12 away, outside it
  });

  it('picks the nearest centre when two pushed marks overlap', () => {
    const { engine, push } = hitEngine();
    const far = hit(200, 150, 20);
    const near = hit(215, 150, 20);
    push([far, near]);
    engine.draw();
    expect(engine.hitMark(214, 150)).toBe(near);
    expect(engine.hitMark(201, 150)).toBe(far);
  });

  it('REBUILDS the index every frame — a mark that stops drawing stops being hittable', () => {
    const { engine, push } = hitEngine();
    push([hit(200, 150)]);
    engine.draw();
    expect(engine.hitMark(200, 150)).not.toBeNull(); // premise: it was indexed
    push([]);
    engine.draw();
    expect(engine.hitMark(200, 150)).toBeNull();
  });

  it('clears the index when the pane empties (product switch)', () => {
    const { engine, push } = hitEngine();
    push([hit(200, 150)]);
    engine.draw();
    engine.setBars([]);
    engine.draw(); // empty-pane path: returns before the overlay pass
    expect(engine.hitMark(200, 150)).toBeNull();
  });

  /** MH6's suppression half. The index is not BUILT when the toggle is off, rather than
   *  built every frame and then not read: the cheap wrong implementation passes a
   *  `hitMark` assertion while still paying for the index on every draw. */
  describe('the marker info gate', () => {
    it('offers overlays a way to push while the toggle is on, which is the default', () => {
      const { engine, offered } = hitEngine();
      engine.draw();
      expect(typeof offered()).toBe('function');
    });

    it('offers NO way to push when the toggle is off', () => {
      const { engine, offered } = hitEngine();
      engine.setMarkerInfo(false);
      engine.draw();
      expect(offered()).toBeUndefined();
    });

    it('drops the index the last frame built when the toggle goes off', () => {
      const { engine, push } = hitEngine();
      push([hit(200, 150)]);
      engine.draw();
      expect(engine.hitMark(200, 150)).not.toBeNull(); // premise: it was indexed
      engine.setMarkerInfo(false);
      engine.draw();
      expect(engine.hitMark(200, 150)).toBeNull();
    });

    it('indexes again when the toggle comes back on', () => {
      const { engine, push } = hitEngine();
      push([hit(200, 150)]);
      engine.setMarkerInfo(false);
      engine.draw();
      engine.setMarkerInfo(true);
      engine.draw();
      expect(engine.hitMark(200, 150)?.mark).toBe(ltMark);
    });
  });
});

/**
 * The hover sink that feeds the marker info card (MH6b, D453). The engine resolves
 * WHICH mark is under the pointer and hands it over; what the card says, and the two
 * suppressions that need store knowledge (an armed drawing tool, Escape), belong to
 * the hook that installs the sink.
 *
 * Every suppression arm here is paired with a control that lifts it. A stub that
 * simply never calls the sink passes all of them, so an arm asserting silence proves
 * nothing on its own.
 */
describe('ChartEngine — the marker info hover sink', () => {
  const ltMark = { ts: 100, tradeId: 'a', price: 2650, volume: 50, side: 'B' as const, threshold: 10 };
  const hit = (x: number, y: number, r = 8): MarkHit => ({ x, y, r, kind: 'largeTrade', mark: ltMark });
  /** Far from any pushed mark, and inside the plot rather than out in the chrome. */
  const EMPTY: [number, number] = [420, 300];

  function hoverEngine() {
    // `cancel` really cancels, and that is load-bearing rather than tidiness: it used
    // to be `() => undefined`, so no arm in this file could observe a cancellation and
    // a whole class of defect was invisible to all 19 mutants (F2, MH phase review).
    // Keyed by handle rather than by index so a stale handle from an earlier batch
    // deletes nothing instead of silently killing an unrelated booking.
    const frames = new Map<number, FrameRequestCallback>();
    let nextHandle = 1;
    const raf: RafLike = {
      request: (cb) => {
        const handle = nextHandle++;
        frames.set(handle, cb);
        return handle;
      },
      cancel: (handle) => {
        frames.delete(handle);
      },
    };
    const { engine, canvas } = makeEngine(800, 400, raf);
    stubRect(canvas, 800, 400);
    let pushes: MarkHit[] = [hit(200, 150)];
    engine.registerOverlay({
      draw: (dc) => {
        for (const h of pushes) dc.pushHit?.(h);
      },
    });
    engine.setBars(
      Array.from({ length: 10 }, (_, i) => ({
        time: 1_704_067_200 + i * 300,
        open: 100, high: 110, low: 90, close: 100, volume: 1, bidVolume: 0, askVolume: 0,
      })),
    );
    engine.setView({ off: 0, cnt: 10 });
    const seen: (HoverHit | null)[] = [];
    engine.setMarkerInfoSink((h) => seen.push(h));
    engine.draw(); // build the index the hover resolves against
    return {
      engine,
      canvas,
      seen,
      last: () => seen[seen.length - 1],
      push: (next: MarkHit[]) => { pushes = next; },
      move: (x: number, y: number) => canvas.dispatchEvent(ptr('mousemove', x, y)),
      /** Run every frame the engine has asked for, draws included. Drained before the
       *  batch runs, so a callback that re-books lands in the NEXT frame and not this
       *  one. */
      frame: () => {
        const batch = [...frames.values()];
        frames.clear();
        for (const cb of batch) cb(0);
      },
      pending: () => frames.size,
    };
  }

  it('hands the sink the mark under the pointer, on the NEXT frame', () => {
    const h = hoverEngine();
    h.move(200, 150);
    expect(h.seen).toEqual([]); // premise: nothing is resolved inside the event
    h.frame();
    expect(h.seen).toHaveLength(1);
    expect(h.last()?.mark).toBe(ltMark);
  });

  it('hands the sink null when the pointer is over nothing', () => {
    const h = hoverEngine();
    h.move(...EMPTY);
    h.frame();
    expect(h.seen).toEqual([null]);
  });

  it('resolves ONCE per frame however many moves arrive, and the last one wins', () => {
    const h = hoverEngine();
    for (let i = 0; i < 19; i++) h.move(...EMPTY);
    h.move(200, 150);
    h.frame();
    // Not 20 calls, and not the first position: one hit-test per frame against the
    // newest pointer position is the whole budget this path is allowed.
    expect(h.seen).toHaveLength(1);
    expect(h.last()?.mark).toBe(ltMark);
  });

  // Every arm around this one runs a single move-then-frame cycle, which cannot see a
  // booking flag that is set and never cleared: the hover works once and is dead for the
  // life of the chart. Found by mutation, and it is the worst failure in this file
  // because the first hover a trader tries is the one that works.
  it('resolves again on the next frame, not only on the first', () => {
    const h = hoverEngine();
    h.move(200, 150);
    h.frame();
    h.move(...EMPTY);
    h.frame();
    expect(h.seen).toHaveLength(2);
    expect(h.last()).toBeNull();
  });

  it('holds the card still while a producer rebuilds the group around it', () => {
    // Council minor 8. The band mark pushes `mark: group`, and the group function builds
    // a fresh array every draw around members the store replaces only on a real change.
    // Compared by reference, that is a new answer on every frame the pointer rests on a
    // tablet, so the sink rewrites the card's DOM for as long as the trader reads it.
    // budget: the defect is three facts apart and none of them is at this line.
    const member: NewsPinLive = { ts: 100, key: 'k-cpi', kind: 'econ', name: 'Core CPI m/m',
      country: 'USD', actual: '0.2%', forecast: '0.1%', previous: '0.1%' };
    const group = (): MarkHit => ({ x: 200, y: 150, r: 8, kind: 'news', mark: [member] });
    const h = hoverEngine();
    h.push([group()]);
    h.engine.draw();
    h.move(200, 150);
    h.frame();
    expect(h.seen).toHaveLength(1); // premise: the card went up
    h.push([group()]); // the next draw's array, same release inside it
    h.engine.draw();
    expect(h.seen).toHaveLength(1);
  });

  it('still republishes when the group changes, at the same length or a longer one', () => {
    // The control for the arm above: the fix is "the same rows are the same answer", not
    // "an array is always the same answer". The same-LENGTH leg is the load-bearing half,
    // because a burst that stays one release long while that release's actual figure is
    // restated is the ordinary case, and a length check alone reads it as unchanged.
    const a: NewsPinLive = { ts: 100, key: 'k-cpi', kind: 'econ', name: 'Core CPI m/m',
      country: 'USD', actual: null, forecast: '0.1%', previous: '0.1%' };
    const restated: NewsPinLive = { ...a, actual: '0.2%' };
    const later: NewsPinLive = { ...a, ts: 160, key: 'k-claims' };
    const at = (mark: readonly NewsPinLive[]): MarkHit =>
      ({ x: 200, y: 150, r: 8, kind: 'news', mark: mark as unknown as NewsGroup });
    const h = hoverEngine();
    h.push([at([a])]);
    h.engine.draw();
    h.move(200, 150);
    h.frame();
    h.push([at([restated])]); // one release still, carrying a new reading
    h.engine.draw();
    expect(h.seen).toHaveLength(2);
    h.push([at([later, restated])]); // and a second release joins it
    h.engine.draw();
    expect(h.seen).toHaveLength(3);
    expect(h.last()?.mark).toEqual([later, restated]);
    // Appended at the END, which is what a hydrate delivering a release OLDER than the
    // ones already shown produces against a newest-first group. Its own leg because the
    // published rows are then a prefix of the new ones, and every member-wise comparison
    // reads that as unchanged unless the lengths are compared too.
    const older: NewsPinLive = { ...a, ts: 40, key: 'k-older' };
    h.push([at([later, restated, older])]);
    h.engine.draw();
    expect(h.seen).toHaveLength(4);
  });

  it('republishes a single-row mark that is replaced under a still pointer', () => {
    // The other half of the control. The band group is the only payload that is an
    // array, so a comparison that gives up on anything else and calls it unchanged holds
    // a stale card on every other mark, and a trade printing at the same pixel as the one
    // before it is the ordinary way that happens.
    const other = { ...ltMark, tradeId: 'b', volume: 90 };
    const h = hoverEngine();
    h.move(200, 150);
    h.frame();
    expect(h.last()?.mark).toBe(ltMark); // premise: the first row is the one on the card
    h.push([{ x: 200, y: 150, r: 8, kind: 'largeTrade', mark: other }]);
    h.engine.draw();
    expect(h.seen).toHaveLength(2);
    expect(h.last()?.mark).toBe(other);
  });

  // The booking and the frame are different moments. Between them the toggle can go off,
  // and the queued resolve has to notice - which is only true if the gate is read at the
  // frame as well as at the booking.
  it('cancels a queued resolve when the toggle goes off before the frame', () => {
    const h = hoverEngine();
    h.move(200, 150);
    h.engine.setMarkerInfo(false);
    h.frame();
    expect(h.seen).toEqual([]);
  });

  it('does not clear a card it never put up', () => {
    const h = hoverEngine();
    h.move(...EMPTY);
    h.frame();
    expect(h.seen).toEqual([null]); // resolved, to nothing
    h.canvas.dispatchEvent(new MouseEvent('mouseleave'));
    h.canvas.dispatchEvent(new WheelEvent('wheel', { deltaY: 100, cancelable: true }));
    expect(h.seen).toEqual([null]); // and no second null behind it
  });

  /*
   * F2 (MH phase review). Five sites clear the card, and three of them work by
   * accident of what they ALSO do: a drawing claim sets `clientOwnsPointer`, a pan
   * start sets `dragging`, the toggle clears `markerInfo`. Each turns a condition of
   * `markerHoverLive` false, so a booking already in flight short-circuits when the
   * frame reads that gate a second time.
   *
   * `mouseleave` and `wheel` change nothing the frame reads. So `move -> leave ->
   * frame` put a card up with the pointer off the plot, and nothing was left that
   * could take it down: the clear had already run and returned early on
   * `!markerShown`, because at that moment no card was up yet.
   */
  it('cancels a queued resolve when the pointer leaves before the frame', () => {
    const h = hoverEngine();
    h.move(200, 150);
    h.canvas.dispatchEvent(new MouseEvent('mouseleave'));
    h.frame();
    expect(h.seen).toEqual([]);
  });

  it('cancels a queued resolve when the wheel turns before the frame', () => {
    const h = hoverEngine();
    h.move(200, 150);
    h.canvas.dispatchEvent(new WheelEvent('wheel', { deltaY: 100, cancelable: true }));
    h.frame();
    expect(h.seen).toEqual([]);
  });

  /*
   * F7. A product switch is the sixth moment the card stops describing the screen,
   * and the only one the engine cannot see for itself. `resetForProduct` empties the
   * buffers and the next draw empties the hit index, but neither takes the CARD down,
   * so it sits there naming a mark from the product the trader just left.
   */
  it('takes a shown card down on demand, for a product switch', () => {
    const h = hoverEngine();
    h.move(200, 150);
    h.frame();
    expect(h.seen).toHaveLength(1);
    h.engine.clearMarkerCard();
    expect(h.last()).toBeNull();
    expect(h.seen).toHaveLength(2);
  });

  it('stays silent when asked to clear with no card up', () => {
    const h = hoverEngine();
    h.engine.clearMarkerCard();
    expect(h.seen).toEqual([]);
  });

  /*
   * MH9 C3. The pointer is the only thing that used to re-resolve a card, so a redraw
   * that moves the marks under a STATIONARY pointer left the card describing the frame
   * before it. A live bar, a pan, a zoom and a resize all do that, and `handleWheel`
   * already states the reason at one of them: "the marks move under the pointer; the
   * card would lie".
   *
   * Resolved at the end of the draw rather than at each setter, which is where the
   * hit index has just been rebuilt and where the OHLC readout already publishes. So
   * the card follows the mark when it is still under the pointer and takes itself down
   * when it is not; the two arms below are that pair, and neither passes alone.
   */
  it('takes the card down when a new buffer moves the mark off the pointer', () => {
    const h = hoverEngine();
    h.move(200, 150);
    h.frame();
    expect(h.last()?.mark).toBe(ltMark); // premise: a card is up

    h.push([hit(200, 260)]); // same mark, 110px lower after the re-aggregation
    h.engine.setBars(h.engine.getBars());
    h.frame();

    expect(h.last()).toBeNull();
  });

  it('follows the mark when a view change keeps it under the pointer', () => {
    const h = hoverEngine();
    h.move(200, 150);
    h.frame();
    const before = h.seen.length;

    h.push([hit(206, 154)]); // panned a little; still inside the disc
    h.engine.setView({ off: 2, cnt: 8 });
    h.frame();

    expect(h.seen.length).toBeGreaterThan(before);
    expect(h.last()?.mark).toBe(ltMark);
    expect(h.last()?.y).toBe(154);
  });

  // The F2 shape at the new site, and free because the clear already cancels: a switch
  // landing between a move and its frame must not let the queued resolve through.
  it('cancels a queued resolve when the switch lands mid-hover', () => {
    const h = hoverEngine();
    h.move(200, 150);
    h.engine.clearMarkerCard();
    h.frame();
    expect(h.seen).toEqual([]);
  });

  // The control that lifts both suppressions, and it is not optional: a "fix" that
  // simply left the booking flag set would pass the two arms above and kill hover for
  // the life of the chart, which is the same defect the arm at the top of this block
  // already exists to catch.
  it('hovers again after a leave, so the cancel is not a one-way latch', () => {
    const h = hoverEngine();
    h.move(200, 150);
    h.canvas.dispatchEvent(new MouseEvent('mouseleave'));
    h.frame();
    h.move(200, 150);
    h.frame();
    expect(h.seen).toHaveLength(1);
    expect(h.last()?.mark).toBe(ltMark);
  });

  it('says nothing at all while the pointer never moves', () => {
    const h = hoverEngine();
    h.engine.draw();
    h.frame();
    expect(h.seen).toEqual([]);
  });

  it('is suppressed by a pan drag, and resumes when the drag ends', () => {
    const h = hoverEngine();
    h.canvas.dispatchEvent(ptr('pointerdown', 300, 200));
    h.move(200, 150);
    h.frame();
    expect(h.seen).toEqual([]);
    h.canvas.dispatchEvent(ptr('pointerup', 300, 200));
    h.move(200, 150);
    h.frame();
    expect(h.last()?.mark).toBe(ltMark); // control: the suppression LIFTS
  });

  // MH9 C6. The button guard returns BEFORE either clear site, so a right-click leaves
  // the card up over a context menu. The left-button arm above is the control: it is the
  // same press on the same pixel, and it clears, so this pins the BUTTON and not the press.
  it('takes the card down on a right-click, which starts no pan at all', () => {
    const h = hoverEngine();
    h.move(200, 150);
    h.frame();
    expect(h.last()?.mark).toBe(ltMark); // premise: a card really is up

    h.canvas.dispatchEvent(ptr('pointerdown', 200, 150, 'mouse', 1, 2));

    // Synchronously, not on the next frame: `clearMarkerInfo` publishes through the sink
    // itself, so nothing has to be drained for the card to come down.
    expect(h.last()).toBeNull();
  });

  // MH9 C3, and earned by a surviving mutant. Dropping the draw-end cancel changes no
  // STATE at all: the booked resolve fires against the same pointer and the same index,
  // and `samePublished` then eats the duplicate, so the sink cannot see it. What it
  // costs is a second hit-test on every frame a card is up, which is the one thing the
  // draw-end comment claims. `engine.draw()` is synchronous, so the booking outliving
  // the draw is the only seam that can read it.
  it('cancels a booked hover resolve when the draw re-resolves the card itself', () => {
    const h = hoverEngine();
    h.move(200, 150);
    h.frame();
    expect(h.last()?.mark).toBe(ltMark); // premise: a card is up, so the draw re-resolves

    h.move(200, 150);
    // A move books the hover resolve AND a redraw, so this reads 2 and the absolute
    // number is not the assertion: the delta is. Measured rather than assumed, after an
    // absolute `toBe(1)` failed here on the real code.
    const booked = h.pending();
    expect(booked).toBeGreaterThan(1); // premise: a resolve really is in flight

    h.engine.draw();

    // Exactly one fewer. The hover resolve is dropped and the redraw is left alone.
    expect(h.pending()).toBe(booked - 1);
  });

  // MH9 C8. `destroy()` nulls the sink, so an arm asserting that nothing is PUBLISHED
  // after teardown passes with the leak intact. The booking itself is the only
  // observable, which is why `hoverEngine`'s raf cancels for real.
  it('cancels the pending hover resolve on destroy', () => {
    const h = hoverEngine();
    h.move(200, 150);
    const booked = h.pending();
    expect(booked).toBeGreaterThan(0); // premise: a resolve is genuinely in flight

    h.engine.destroy();

    expect(h.pending()).toBe(0);
  });

  it('is suppressed while the drawing layer owns the pointer', () => {
    const h = hoverEngine();
    const client: PointerClient = {
      onPointerDown: () => true, // a tool is armed: the press is claimed
      onPointerMove: () => undefined,
      onPointerUp: () => undefined,
    };
    h.engine.setPointerClient(client);
    h.canvas.dispatchEvent(ptr('pointerdown', 300, 200));
    h.move(200, 150);
    h.frame();
    expect(h.seen).toEqual([]);
    h.canvas.dispatchEvent(ptr('pointerup', 300, 200));
    h.move(200, 150);
    h.frame();
    expect(h.last()?.mark).toBe(ltMark); // control
  });

  it('is suppressed while the marker info toggle is off', () => {
    const h = hoverEngine();
    h.engine.setMarkerInfo(false);
    h.engine.draw();
    h.move(200, 150);
    h.frame();
    expect(h.seen).toEqual([]);
    h.engine.setMarkerInfo(true);
    h.engine.draw();
    h.move(200, 150);
    h.frame();
    expect(h.last()?.mark).toBe(ltMark); // control
  });

  // The two suppression arms above start with nothing showing, so they pin only that no
  // NEW card appears. A card already on screen when the press lands is the other half:
  // the pointer is about to move a long way with the index frozen under it, so a card
  // left behind describes a mark that is no longer where it is drawn.
  it('clears a showing card when a pan drag starts', () => {
    const h = hoverEngine();
    h.move(200, 150);
    h.frame();
    expect(h.last()?.mark).toBe(ltMark); // premise: a card is showing
    h.canvas.dispatchEvent(ptr('pointerdown', 300, 200));
    expect(h.seen).toHaveLength(2);
    expect(h.last()).toBeNull();
  });

  it('clears a showing card when the drawing layer claims the pointer', () => {
    const h = hoverEngine();
    h.engine.setPointerClient({
      onPointerDown: () => true,
      onPointerMove: () => undefined,
      onPointerUp: () => undefined,
    });
    h.move(200, 150);
    h.frame();
    expect(h.last()?.mark).toBe(ltMark); // premise
    h.canvas.dispatchEvent(ptr('pointerdown', 300, 200));
    expect(h.seen).toHaveLength(2);
    expect(h.last()).toBeNull();
  });

  it('clears the card on mouseleave, without waiting for a frame', () => {
    const h = hoverEngine();
    h.move(200, 150);
    h.frame();
    expect(h.last()?.mark).toBe(ltMark); // premise: a card is showing
    h.canvas.dispatchEvent(new MouseEvent('mouseleave'));
    // Synchronous on purpose: the pointer has already gone, and a card that
    // outlives it by a frame is the one the trader sees stuck to the edge.
    expect(h.seen).toHaveLength(2);
    expect(h.last()).toBeNull();
  });

  it('clears the card on a wheel', () => {
    const h = hoverEngine();
    h.move(200, 150);
    h.frame();
    h.canvas.dispatchEvent(new WheelEvent('wheel', { deltaY: 100, cancelable: true }));
    expect(h.last()).toBeNull();
  });

  it('clears the card when the toggle goes off under a live hover', () => {
    const h = hoverEngine();
    h.move(200, 150);
    h.frame();
    h.engine.setMarkerInfo(false);
    expect(h.last()).toBeNull();
  });

  // Not merely silent while no sink is installed: it must not ADVANCE either. A hover
  // resolved into the void still records that a card is up, and the next clear after a
  // sink arrives then tears down something the trader never saw.
  it('keeps no hover state while no sink is installed', () => {
    const h = hoverEngine();
    h.engine.setMarkerInfoSink(null);
    h.move(200, 150);
    h.frame();
    const late: (HoverHit | null)[] = [];
    h.engine.setMarkerInfoSink((x) => late.push(x));
    h.canvas.dispatchEvent(new MouseEvent('mouseleave'));
    expect(late).toEqual([]);
  });

  it('stops calling a sink that has been removed', () => {
    const h = hoverEngine();
    h.engine.setMarkerInfoSink(null);
    h.move(200, 150);
    h.frame();
    expect(h.seen).toEqual([]);
    expect(h.engine.debugState().markerInfoSink).toBe(false);
  });
});

/**
 * F6 (MH phase review). `handleMouseMove` served three consumers and each read the
 * canvas rect for itself: the pointer client's hover through `hitContext`, the
 * marker-hover booking, and the crosshair.
 *
 * `getBoundingClientRect` forces layout, and this is the one path where that is paid
 * PER EVENT rather than per frame: a mouse sweep delivers moves far faster than the
 * compositor delivers frames, which is the same asymmetry the marker booking already
 * coalesces against one line below it.
 */
describe('ChartEngine — the move handler reads the canvas rect once', () => {
  const ltMark = { ts: 100, tradeId: 'a', price: 2650, volume: 50, side: 'B' as const, threshold: 10 };

  function countingEngine(origin: { left: number; top: number } = { left: 0, top: 0 }) {
    const frames = new Map<number, FrameRequestCallback>();
    let nextHandle = 1;
    const raf: RafLike = {
      request: (cb) => {
        const handle = nextHandle++;
        frames.set(handle, cb);
        return handle;
      },
      cancel: (handle) => {
        frames.delete(handle);
      },
    };
    const { engine, canvas } = makeEngine(800, 400, raf);
    // A counting stub rather than `stubRect`, and it takes an ORIGIN because that
    // helper pins the canvas at (0, 0) where `clientX - r.left` and `clientX` are the
    // same number. See the last arm below, which is what that hides.
    let reads = 0;
    canvas.getBoundingClientRect = () => {
      reads += 1;
      return {
        x: origin.left, y: origin.top, left: origin.left, top: origin.top,
        right: origin.left + 800, bottom: origin.top + 400,
        width: 800, height: 400, toJSON() {},
      } as DOMRect;
    };

    const hovers: number[] = [];
    const seen: (HoverHit | null)[] = [];
    engine.registerOverlay({
      draw: (dc) => dc.pushHit?.({ x: 200, y: 150, r: 8, kind: 'largeTrade', mark: ltMark }),
    });
    engine.setBars(Array.from({ length: 10 }, (_, i) => bar(1_704_067_200 + i * 300)));
    engine.setView({ off: 0, cnt: 10 });
    engine.setMarkerInfoSink((h) => seen.push(h));
    engine.setPointerClient({
      onPointerDown: () => false,
      onPointerMove: () => {},
      onPointerUp: () => {},
      onHoverMove: (_e: PointerEvent, hc: HitContext) => { hovers.push(hc.x); },
    });
    engine.draw();
    // Drain the setup's bookings by RUNNING them, never by emptying the map. The
    // engine holds its own already-booked flag, so clearing the map behind it leaves
    // that flag set, the next `invalidate` books nothing, and the control below then
    // reads one pending frame where two are due.
    for (let i = 0; i < 5 && frames.size > 0; i++) {
      const batch = [...frames.values()];
      frames.clear();
      for (const cb of batch) cb(0);
    }
    reads = 0; // baseline: measure the MOVE, not the setup

    return {
      engine,
      hovers,
      seen,
      reads: () => reads,
      pending: () => frames.size,
      move: (x: number, y: number) => canvas.dispatchEvent(ptr('mousemove', x, y)),
      frame: () => {
        const batch = [...frames.values()];
        frames.clear();
        for (const cb of batch) cb(0);
      },
    };
  }

  it('reads it once for a move that feeds all three consumers', () => {
    const h = countingEngine();
    h.move(200, 150);
    const readsForTheMove = h.reads();

    // Positive control, and the arm is worthless without it. Every consumer here is
    // conditional, so a rect count of one is also what a move that reached only ONE
    // of them returns, and the assertion below would then be measuring a chart with
    // the hover and the crosshair switched off.
    expect(h.hovers).toEqual([200]); // the pointer client got its hit context
    expect(h.pending()).toBe(2); // the marker resolve, and the crosshair's redraw
    h.frame();
    expect(h.seen).toHaveLength(1); // and the marker resolve reached the sink

    expect(readsForTheMove).toBe(1);
  });

  it('reads it no times when the move reaches no consumer', () => {
    // The other half of the fix, and the half a shared-but-EAGER rect would lose. A
    // chart in pointer mode with the card off has nothing to position, so it must not
    // force layout on every move to discover that.
    const h = countingEngine();
    h.engine.setPointerClient(null);
    h.engine.setMarkerInfo(false);
    h.engine.setCursorMode('pointer');
    h.move(200, 150);
    expect(h.reads()).toBe(0);
  });

  it('measures the pointer from the canvas origin, not from the viewport', () => {
    // Found by mutation, and it is a hole in the HARNESS rather than in this fix.
    // `stubRect` puts the canvas at (0, 0), so `clientX - r.left` and `clientX` are
    // the same number in every other pointer arm in this file. Deleting both
    // subtractions in `hitContext` survived all 114 of them.
    //
    // A real chart never sits at the viewport origin: it is below the header and
    // right of the rail, so a lost origin puts every hit-test and every hover card
    // at an offset that grows with the chrome.
    const h = countingEngine({ left: 40, top: 60 });
    h.move(240, 210); // the same plot point as (200, 150) above

    expect(h.hovers).toEqual([200]);
    h.frame();
    expect(h.seen[0]?.mark).toBe(ltMark);
  });
});

/**
 * O3 - the bottom axis band is shared, and the two things inside it come from different
 * files.
 *
 * `ChartEngine` draws the crosshair time chip into the band; `overlays/pins.ts` draws the
 * news tablet into the same strip and can see neither the chip nor `PAD_B`. Held as
 * arithmetic rather than as a rendering because a render only exposes the overlap at the
 * one hover column that collides, which is the column a reviewer is least likely to pick.
 */
describe('ChartEngine - the bottom band holds both rows (O3)', () => {
  const rows = (r: { offset: number; height: number }) =>
    Array.from({ length: r.height }, (_, i) => r.offset + i);

  it('gives the news tablet and the time chip disjoint rows inside the band', () => {
    const tablet = rows(BAND_ROW);
    const chip = new Set(rows(TIME_CHIP_ROW));
    expect(tablet.filter((y) => chip.has(y))).toEqual([]);
    for (const y of [...tablet, ...chip]) {
      expect(y).toBeGreaterThanOrEqual(0);
      expect(y).toBeLessThan(PAD_B);
    }
  });
});

/**
 * MH6b, D453 - the plot rect a hover card is placed inside.
 *
 * `placeCard` clamps into this rect, so it is the only thing between a card and the
 * price gutter or the time axis. The engine owns it because the two pads and the
 * chrome are its own layout, and nothing outside it can see either.
 */
describe('ChartEngine - the plot rect', () => {
  it('excludes the right-hand chrome and both pads', () => {
    const { engine } = makeEngine(800, 400);

    expect(engine.plotRect()).toEqual({
      x: 0,
      y: PAD_T,
      w: bands(800, false).plotW,
      h: 400 - PAD_T - PAD_B,
    });
  });

  it('narrows to the wide arm while the volume profile band has its own column', () => {
    // The column is chrome, not plot, so a rect taken on the narrow arm would let the
    // clamp put a card on top of the profile. Same two inputs the draw pass reads: the
    // `kl` gear, on by default, and a non-null band.
    const { engine } = makeEngine(1400, 400);
    engine.setLevels({
      kl: [],
      gex: [],
      zg: null,
      cob: [],
      lqm: [],
      lts: [],
      vpBand: {
        bins: [{ price: 100, volume: 1, delta: 0 }],
        binSize: 1,
        poc: 100,
        vah: 100,
        val: 100,
        tags: false,
      },
    });

    // Asserted rather than assumed: at a width below `PROFILE_MIN_W` the two arms are
    // the same number and the expectation below would hold whichever one was read.
    expect(bands(1400, true).plotW).toBe(bands(1400, false).plotW - PROFILE_W);
    expect(engine.plotRect().w).toBe(bands(1400, true).plotW);
  });

  it('reports zero rather than a negative size on a collapsed pane', () => {
    // A pane shorter than the two pads is reachable through a layout transition, and a
    // negative height inverts `placeCard`'s clamp: the low edge would win and put the
    // card above the plot instead of inside it.
    const { engine } = makeEngine(800, 20);

    expect(engine.plotRect().h).toBe(0);
  });
});

/**
 * The band tier (MH7b, D453). Key levels, GEX walls, zero gamma, COB blocks and the
 * roll marker are lines and rects rather than discs, so they get their own index and
 * their own pick. `hitMark` tries the discs FIRST and reaches this only on a miss.
 */
describe('ChartEngine - the band tier', () => {
  const level: LevelLine = { px: 2650, cls: 'sup', d: '86% - 234' };
  const ltMark = { ts: 100, tradeId: 'a', price: 2650, volume: 50, side: 'B' as const, threshold: 10 };
  const disc = (x: number, y: number, r = 8): MarkHit => ({ x, y, r, kind: 'largeTrade', mark: ltMark });
  const hline = (over: Partial<BandEntry> = {}): BandEntry =>
    ({ x0: 0, x1: 700, y0: 150, y1: 150, axis: 'h', kind: 'level', mark: level, ...over }) as BandEntry;

  /** An engine drawing 10 bars, plus a handle on both of what its one overlay pushes. */
  function bandEngine() {
    const { engine } = makeEngine(800, 400);
    let discs: MarkHit[] = [];
    let lines: BandEntry[] = [];
    let offered: unknown = 'the overlay never drew';
    engine.registerOverlay({
      draw: (dc) => {
        offered = dc.pushBand;
        for (const h of discs) dc.pushHit?.(h);
        for (const b of lines) dc.pushBand?.(b);
      },
    });
    engine.setBars(
      Array.from({ length: 10 }, (_, i) => ({
        time: 1_704_067_200 + i * 300,
        open: 100, high: 110, low: 90, close: 100, volume: 1, bidVolume: 0, askVolume: 0,
      })),
    );
    engine.setView({ off: 0, cnt: 10 });
    return {
      engine,
      push: (next: { discs?: MarkHit[]; lines?: BandEntry[] }) => {
        discs = next.discs ?? [];
        lines = next.lines ?? [];
      },
      offered: () => offered,
    };
  }

  it('returns the band an overlay pushed', () => {
    const { engine, push } = bandEngine();
    push({ lines: [hline()] });
    engine.draw();

    expect(engine.hitMark(400, 150)?.mark).toBe(level);
  });

  it('has nothing to hit before the first draw', () => {
    const { engine, push } = bandEngine();
    push({ lines: [hline()] });

    expect(engine.hitMark(400, 150)).toBeNull();
  });

  it('gives a point both cover to the DISC', () => {
    // The tier order IS the rule. One flat index cannot express it: a band measured
    // from its midpoint loses to every disc by accident, and measured on its thin axis
    // it beats a disc whose centre is plainly the thing being reached for.
    const { engine, push } = bandEngine();
    push({ discs: [disc(400, 150)], lines: [hline()] });
    engine.draw();

    expect(engine.hitMark(400, 150)?.mark).toBe(ltMark);
  });

  it('falls through to the band where no disc covers', () => {
    const { engine, push } = bandEngine();
    push({ discs: [disc(400, 150)], lines: [hline()] });
    engine.draw();

    expect(engine.hitMark(600, 150)?.mark).toBe(level);
  });

  it('REBUILDS the band index every frame', () => {
    const { engine, push } = bandEngine();
    push({ lines: [hline()] });
    engine.draw();
    expect(engine.hitMark(400, 150)).not.toBeNull(); // premise: it was indexed

    push({ lines: [] });
    engine.draw();

    expect(engine.hitMark(400, 150)).toBeNull();
  });

  it('clears the band index when the pane empties', () => {
    const { engine, push } = bandEngine();
    push({ lines: [hline()] });
    engine.draw();
    engine.setBars([]);
    engine.draw(); // empty-pane path: returns before the overlay pass

    expect(engine.hitMark(400, 150)).toBeNull();
  });

  it('offers a way to push a band while the toggle is on, which is the default', () => {
    const { engine, offered } = bandEngine();
    engine.draw();

    expect(typeof offered()).toBe('function');
  });

  it('offers NO way to push a band when the toggle is off', () => {
    // MH6's suppression half, and the same shape as `pushHit`: not built rather than
    // built and unread, so the feature costs nothing when it is unused.
    const { engine, offered } = bandEngine();
    engine.setMarkerInfo(false);
    engine.draw();

    expect(offered()).toBeUndefined();
  });

  it('anchors a horizontal band at the POINTER x and the line', () => {
    // The card belongs where the trader is looking. A level runs the width of the
    // plot, so anchoring it at the band's own midpoint would put the card in the
    // middle of the chart however far right the pointer is.
    const { engine, push } = bandEngine();
    push({ lines: [hline()] });
    engine.draw();

    expect(engine.hitMark(600, 152)).toMatchObject({ x: 600, y: 150 });
  });

  it('anchors a vertical band at the line and the POINTER y', () => {
    const { engine, push } = bandEngine();
    push({ lines: [hline({ x0: 300, x1: 300, y0: 18, y1: 374, axis: 'v' })] });
    engine.draw();

    expect(engine.hitMark(302, 250)).toMatchObject({ x: 300, y: 250 });
  });

  it('anchors a thick band at its centre, not at its edge', () => {
    const { engine, push } = bandEngine();
    push({ lines: [hline({ y0: 140, y1: 160 })] });
    engine.draw();

    expect(engine.hitMark(400, 145)).toMatchObject({ x: 400, y: 150 });
  });
});
