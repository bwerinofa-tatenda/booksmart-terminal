import { afterEach, describe, expect, it, vi } from 'vitest';
import { ChartEngine } from './ChartEngine';
import type { LevelsData, MinuteBar, OverlayFlags } from './types';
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

function makeEngine(w = 800, h = 400): Harness {
  const canvas = document.createElement('canvas');
  const wrap = document.createElement('div');
  const gutter = document.createElement('div');
  Object.defineProperty(wrap, 'clientWidth', { value: w, configurable: true });
  Object.defineProperty(wrap, 'clientHeight', { value: h, configurable: true });
  document.body.append(wrap, canvas, gutter);
  const engine = new ChartEngine({ canvas, wrap, gutter, raf: noopRaf });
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

/** Give the (jsdom) canvas a real bounding box so pointer math has a plot width. */
function stubRect(canvas: HTMLCanvasElement, w: number, h: number): void {
  canvas.getBoundingClientRect = () =>
    ({ x: 0, y: 0, left: 0, top: 0, right: w, bottom: h, width: w, height: h, toJSON() {} }) as DOMRect;
}

/** A pointer-ish event jsdom reliably carries clientX/clientY/button through
 *  (MouseEvent init is honored; PointerEvent's is not across jsdom versions). */
function ptr(type: string, clientX: number, clientY: number, pointerType = 'mouse', pointerId = 1): PointerEvent {
  const e = new MouseEvent(type, { clientX, clientY, button: 0, bubbles: true, cancelable: true });
  Object.defineProperty(e, 'pointerId', { value: pointerId, configurable: true });
  Object.defineProperty(e, 'pointerType', { value: pointerType, configurable: true });
  return e as unknown as PointerEvent;
}

/** An engine whose canvas 2D context records `fillRect` calls (candle bodies) so a
 *  test can read back the newest candle's x-position (the FIX 3 right-edge gap). */
function recordingEngine(w: number, h: number): { engine: ChartEngine; fills: Array<{ x: number; wid: number }> } {
  const canvas = document.createElement('canvas');
  const wrap = document.createElement('div');
  const gutter = document.createElement('div');
  Object.defineProperty(wrap, 'clientWidth', { value: w, configurable: true });
  Object.defineProperty(wrap, 'clientHeight', { value: h, configurable: true });
  document.body.append(wrap, canvas, gutter);
  const fills: Array<{ x: number; wid: number }> = [];
  const grad = { addColorStop: () => undefined };
  const ctx = {
    setTransform: () => undefined, clearRect: () => undefined, beginPath: () => undefined,
    closePath: () => undefined, moveTo: () => undefined, lineTo: () => undefined, arc: () => undefined,
    rect: () => undefined, roundRect: () => undefined, fill: () => undefined, stroke: () => undefined,
    fillRect: (x: number, _y: number, wid: number) => { fills.push({ x, wid }); },
    strokeRect: () => undefined, fillText: () => undefined, setLineDash: () => undefined,
    save: () => undefined, restore: () => undefined, translate: () => undefined, scale: () => undefined,
    measureText: () => ({ width: 10 }), createLinearGradient: () => grad,
  };
  canvas.getContext = (() => ctx) as unknown as typeof canvas.getContext;
  const engine = new ChartEngine({ canvas, wrap, gutter, raf: noopRaf });
  engine.setSeeded(true); // hand back a seeded engine (post-history-load state)
  live = engine;
  return { engine, fills };
}

/** An engine whose canvas 2D context records `fillText` strings, so a test can assert
 *  the MARKET CLOSED watermark (FIX 6) is / is not painted. */
function textRecordingEngine(w = 800, h = 400): { engine: ChartEngine; texts: string[] } {
  const canvas = document.createElement('canvas');
  const wrap = document.createElement('div');
  const gutter = document.createElement('div');
  Object.defineProperty(wrap, 'clientWidth', { value: w, configurable: true });
  Object.defineProperty(wrap, 'clientHeight', { value: h, configurable: true });
  document.body.append(wrap, canvas, gutter);
  const texts: string[] = [];
  const grad = { addColorStop: () => undefined };
  const ctx = {
    setTransform: () => undefined, clearRect: () => undefined, beginPath: () => undefined,
    closePath: () => undefined, moveTo: () => undefined, lineTo: () => undefined, arc: () => undefined,
    rect: () => undefined, roundRect: () => undefined, fill: () => undefined, stroke: () => undefined,
    fillRect: () => undefined, strokeRect: () => undefined,
    fillText: (t: string) => { texts.push(t); }, setLineDash: () => undefined,
    save: () => undefined, restore: () => undefined, translate: () => undefined, scale: () => undefined,
    measureText: () => ({ width: 10 }), createLinearGradient: () => grad,
  };
  canvas.getContext = (() => ctx) as unknown as typeof canvas.getContext;
  const engine = new ChartEngine({ canvas, wrap, gutter, raf: noopRaf });
  engine.setSeeded(true); // hand back a seeded engine (post-history-load state)
  live = engine;
  return { engine, texts };
}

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
  it('reproduces the mockup y-labels, candle count, session bands, gutter stack + last-price chip', () => {
    const { engine, gutter } = makeEngine(golden.W, golden.H);
    engine.setDecimals(golden.decimals);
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
    const lastPx = gutter.querySelector<HTMLElement>('#lastpx');
    if (!lastPx) throw new Error('missing #lastpx chip');
    expect(Math.abs(parseFloat(lastPx.style.top) - golden.expected.lastPxTop)).toBeLessThanOrEqual(2);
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

  it('chips inside the 22px price-chip band are moved out or culled', () => {
    const { engine, gutter } = makeEngine(800, 400);
    engine.setBars(flatBars());
    engine.setView({ off: 0, cnt: 10 });
    engine.setOverlayFlags(flags());
    // a level 0.2 below the last close → its natural y is within 22px of the price chip.
    engine.setLevels(emptyLevels([{ px: 99.8, cls: 'sup', d: 'NEAR PRICE' }]));
    engine.draw();
    const chip = gutter.querySelector<HTMLElement>('.lvl');
    const lastpx = gutter.querySelector<HTMLElement>('#lastpx');
    if (!chip || !lastpx) throw new Error('missing chip/lastpx');
    const gap = Math.abs(parseFloat(chip.style.top) - parseFloat(lastpx.style.top));
    expect(gap).toBeGreaterThanOrEqual(22 - 1e-6); // moved clear of the price chip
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
});

describe('ChartEngine — right-edge gap (FIX 3)', () => {
  it('pulls the newest bar ~RIGHT_EDGE_SLOTS in from the price gutter when live; no gap when scrolled back', () => {
    const W = 800;
    const plotW = W - 136; // GUT
    const bars = Array.from({ length: 100 }, (_, i) => bar(1_704_067_200 + i * 300));

    // At the live edge: off+cnt=100=n → slots = 40 + 4 = 44.
    const liveH = recordingEngine(W, 400);
    liveH.engine.setBars(bars);
    liveH.engine.setView({ off: 60, cnt: 40 });
    liveH.engine.draw();
    const newestLive = Math.max(...liveH.fills.map((f) => f.x + f.wid / 2));
    liveH.engine.destroy();
    expect(Math.abs(newestLive - (39.5 / 44) * plotW)).toBeLessThan(0.5); // 4-slot gap
    expect(plotW - newestLive).toBeGreaterThan(50); // a real gap before the axis

    // Scrolled back: off+cnt=60<100 → no gap, slots = 40.
    const backH = recordingEngine(W, 400);
    backH.engine.setBars(bars);
    backH.engine.setView({ off: 20, cnt: 40 });
    backH.engine.draw();
    const newestBack = Math.max(...backH.fills.map((f) => f.x + f.wid / 2));
    backH.engine.destroy();
    expect(Math.abs(newestBack - (39.5 / 40) * plotW)).toBeLessThan(0.5); // flush (no gap)
    expect(plotW - newestBack).toBeLessThan(plotW - newestLive); // strictly less gap
  });
});

describe('ChartEngine — drag-to-pan (FIX 2)', () => {
  const bars100 = () => Array.from({ length: 100 }, (_, i) => bar(1_704_067_200 + i * 300));

  it('left-button drag pans the time window by the matching bar-slots; vertical component ignored', () => {
    const { engine, canvas } = makeEngine(800, 400);
    engine.setBars(bars100());
    engine.setView({ off: 20, cnt: 40 }); // scrolled back → slots = 40 (no right gap)
    stubRect(canvas, 800, 400);
    const slotPx = (800 - 136) / 40; // 16.6
    canvas.dispatchEvent(ptr('pointerdown', 400, 200));
    canvas.dispatchEvent(ptr('pointermove', 483, 320)); // Δx=+83 (→−5 slots), Δy ignored
    const v = engine.getView();
    expect(v.off).toBe(20 - Math.round(83 / slotPx)); // 20 − 5 = 15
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
    expect(engine.getView().off).toBe(15); // 20 − round(83 / 16.6)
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
    expect(engine.getView().off).toBe(48); // 60 (re-based anchor) − round(201/16.6)=12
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
    expect(engine.getView().off).toBe(15); // 20 − round(83/16.6); would stay 20 if finger 2 stole it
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
    const paneW = 800 - 136;
    const rightmost = Math.max(...fills.map((f) => f.x + f.wid));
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
      fillRect: () => { fills += 1; }, strokeRect: () => undefined, fillText: () => undefined,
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
 * The DrawContext inverses (drawing-tools spec §5). The drawing layer cannot
 * compute them itself — `hi`/`lo`/`padT`/`padB`/`slots` are draw-locals.
 */
describe('ChartEngine — DrawContext inverses', () => {
  function captureDc() {
    const { engine } = makeEngine(800, 400);
    let seen: import('./types').DrawContext | null = null;
    engine.registerOverlay({ draw: (dc) => { seen = dc; } });
    engine.setBars(
      Array.from({ length: 10 }, (_, i) => ({
        time: 1_704_067_200 + i * 300,
        open: 100, high: 110, low: 90, close: 100, volume: 1, bidVolume: 0, askVolume: 0,
      })),
    );
    engine.setView({ off: 0, cnt: 10 });
    engine.draw();
    if (!seen) throw new Error('overlay never drew');
    return seen as import('./types').DrawContext;
  }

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
    expect(engine.getView().off).toBe(15); // identical to the no-client drag test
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
    expect(hc.vb).toHaveLength(40); // the visible slice, for ts ⇄ index
  });

  it('hover is offered in POINTER mode too, and never claims the pointer', () => {
    const { engine, canvas, calls } = armed(false);
    engine.setCursorMode('pointer'); // crosshair off — a drawing must still be grabbable
    canvas.dispatchEvent(new MouseEvent('mousemove', { clientX: 300, clientY: 200 }));
    expect(calls).toEqual(['hover']);
    canvas.dispatchEvent(ptr('pointerdown', 400, 200));
    canvas.dispatchEvent(ptr('pointermove', 483, 200));
    expect(engine.getView().off).toBe(15); // hover changed nothing about the pan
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
  const GUT = 136;
  const BAND_W = 105;
  /** In-plot form (VD6): the last 105 px of the plot, so the volume bars anchor here. */
  const BAND_RIGHT = W - GUT;

  type Op = { op: 'fillRect'; x: number; w: number; fill: string } | { op: 'dash' };

  /** An engine whose context records fillRect (with its fill) and setLineDash IN ORDER. */
  function orderedEngine(): { engine: ChartEngine; ops: Op[] } {
    const canvas = document.createElement('canvas');
    const wrap = document.createElement('div');
    const gutter = document.createElement('div');
    Object.defineProperty(wrap, 'clientWidth', { value: W, configurable: true });
    Object.defineProperty(wrap, 'clientHeight', { value: 400, configurable: true });
    document.body.append(wrap, canvas, gutter);
    const ops: Op[] = [];
    const grad = { addColorStop: () => undefined };
    const ctx = {
      fillStyle: '',
      setTransform: () => undefined, clearRect: () => undefined, beginPath: () => undefined,
      closePath: () => undefined, moveTo: () => undefined, lineTo: () => undefined, arc: () => undefined,
      rect: () => undefined, roundRect: () => undefined, fill: () => undefined, stroke: () => undefined,
      fillRect: (x: number, _y: number, w: number) => {
        ops.push({ op: 'fillRect', x, w, fill: String(ctx.fillStyle) });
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
    grey: false,
    deltaGrey: false,
  };

  function drawWith(vpBand: LevelsData['vpBand']): Op[] {
    const { engine, ops } = orderedEngine();
    engine.setBars(flatBars());
    engine.setView({ off: 0, cnt: 10 });
    engine.setLevels(levels(vpBand));
    engine.draw();
    return ops;
  }

  const isVolBar = (o: Op) => o.op === 'fillRect' && Math.abs(o.x + o.w - BAND_RIGHT) < 1e-9;
  /** A volume bar is the only rect that ENDS exactly at the band right edge. */
  const volBars = (ops: Op[]) => ops.filter((o): o is Extract<Op, { op: 'fillRect' }> => isVolBar(o));

  it('draws the band when the spec is present', () => {
    const bars = volBars(drawWith(BAND));
    expect(bars).toHaveLength(3);
    // One shared scale, 0.9 * 65 / 30, so the POC bar is the longest and well inside 65 px.
    expect(Math.max(...bars.map((b) => b.w))).toBeCloseTo(0.9 * 65, 9);
    expect(Math.max(...bars.map((b) => b.w))).toBeLessThan(BAND_W);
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

  /** `rgba(r,g,b,a)` → a. jsdom resolves no CSS variables, so every token reaches
   *  `mix` empty and comes back as its `rgba(136,136,136,α)` fallback — which leaves
   *  the ALPHA as the only channel carrying information here, and the alpha is exactly
   *  what the value-area distinction is drawn in. */
  const alphaOf = (fill: string) => Number(fill.slice(fill.lastIndexOf(',') + 1, -1));

  it('draws the value area at full alpha and everything outside it receding', () => {
    // val 100, vah 102, so the 98 row is outside on both its bars. Volume bars are
    // identified by length at the shared scale: 10, 30 and 20 contracts.
    const bars = volBars(drawWith(BAND));
    const byWidth = [...bars].sort((a, b) => a.w - b.w);
    const outside = alphaOf(byWidth[0].fill); // the 10-contract bin at price 98
    const inside = alphaOf(byWidth[2].fill); // the 30-contract POC bin at price 100
    expect(inside).toBeGreaterThan(outside);
    expect(inside).toBeCloseTo(0.6, 9); // 1.0 × the in-plot 0.6 (VD6/VD13)
    expect(outside).toBeCloseTo(0.34 * 0.6, 9);
  });

  it('draws the 1 px zero rule at the delta sub-band centre', () => {
    const ops = drawWith(BAND);
    // 105 px band: volume takes the right 65, so the delta half spans [559, 599] and
    // its centre is 579. Without the rule a delta bar has nothing to grow away from.
    const rule = ops.filter((o) => o.op === 'fillRect' && o.w === 1 && o.x === BAND_RIGHT - 65 - 20);
    expect(rule).toHaveLength(1);
  });

  // VD12. This is the assertion the plan's named mutation flips.
  it('draws the band BEFORE the level lines, so the dashed levels stay visible', () => {
    const ops = drawWith(BAND);
    const firstBar = ops.findIndex(isVolBar);
    const firstDash = ops.findIndex((o) => o.op === 'dash');
    expect(firstBar).toBeGreaterThanOrEqual(0);
    expect(firstDash).toBeGreaterThanOrEqual(0); // premise: the level lines did draw
    expect(firstBar).toBeLessThan(firstDash);
  });
});
