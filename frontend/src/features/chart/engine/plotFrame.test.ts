/**
 * The `getPlotFrame` seam (step 1.5.1). It exists so the heatmap can draw behind the
 * candles on the DRAW pass's own numbers rather than on a second derivation of them, so
 * every arm here asks whether the frame agrees with what the chart itself drew.
 *
 * A new file rather than an arm in `ChartEngine.test.ts`, which a peer session owns.
 */

import { afterEach, describe, expect, it } from 'vitest';
import { ChartEngine, PAD_B, PAD_T } from './ChartEngine';
import { ChartController } from '../ChartController';
import { computeYRange } from './axes';
import { bands } from './bands';
import type { MinuteBar } from './types';
import type { RafLike } from './scheduler';

const noopRaf: RafLike = { request: () => 1, cancel: () => undefined };

const W = 800;
const H = 400;
/** The narrow-arm chrome, read from `bands()` so widening it moves the expectation. */
const PLOT_W = bands(W, false).plotW;
const TF = 60;
const T0 = 1_704_067_200;

let live: ChartEngine | null = null;
let liveController: ChartController | null = null;

function hosts(w = W, h = H): { canvas: HTMLCanvasElement; wrap: HTMLElement; gutter: HTMLElement } {
  const canvas = document.createElement('canvas');
  const wrap = document.createElement('div');
  const gutter = document.createElement('div');
  Object.defineProperty(wrap, 'clientWidth', { value: w, configurable: true });
  Object.defineProperty(wrap, 'clientHeight', { value: h, configurable: true });
  document.body.append(wrap, canvas, gutter);
  return { canvas, wrap, gutter };
}

function makeEngine(w = W, h = H): ChartEngine {
  const engine = new ChartEngine({ ...hosts(w, h), raf: noopRaf });
  engine.setSeeded(true);
  live = engine;
  return engine;
}

const bar = (time: number, high = 2, low = 1): MinuteBar => ({
  time,
  open: 1,
  high,
  low,
  close: 1,
  volume: 0,
  bidVolume: 0,
  askVolume: 0,
});

/** 100 minute bars. Bar 0 alone carries the series extremes, so an arm reading the
 *  WHOLE buffer instead of the visible slice answers with its range and not the view's. */
function bars(): MinuteBar[] {
  return Array.from({ length: 100 }, (_, i) =>
    i === 0 ? bar(T0, 9_000, 10) : bar(T0 + i * TF),
  );
}

afterEach(() => {
  liveController?.destroy();
  liveController = null;
  live?.destroy();
  live = null;
  document.body.innerHTML = '';
});

describe('getPlotFrame', () => {
  it('carries the visible bars only', () => {
    const engine = makeEngine();
    const all = bars();
    engine.setBars(all);
    engine.setView({ off: 40, cnt: 10 });
    const f = engine.getPlotFrame();
    expect(f).not.toBeNull();
    expect(f?.opens).toEqual(all.slice(40, 50).map((b) => b.time));
  });

  it('takes hi and lo from the visible slice', () => {
    const engine = makeEngine();
    const all = bars();
    engine.setBars(all);
    engine.setView({ off: 40, cnt: 10 });
    const f = engine.getPlotFrame();
    // Equality with `computeYRange` over the SAME slice pins which bars are measured,
    // and leaves the 4% padding to the function that owns it.
    expect({ hi: f?.hi, lo: f?.lo }).toEqual(computeYRange(all.slice(40, 50)));
  });

  it('carries the right-edge pad at live', () => {
    const engine = makeEngine();
    engine.setBars(bars());
    engine.setView({ off: 90, cnt: 10 });
    // 10 slots over a 526 px plot need 1 slot to clear the 28 px floor, so the 4-slot
    // minimum is what binds and `slots` is 14 against 10 visible bars.
    expect(engine.getPlotFrame()?.slots).toBe(14);
  });

  it('carries no pad away from live', () => {
    const engine = makeEngine();
    engine.setBars(bars());
    engine.setView({ off: 40, cnt: 10 });
    expect(engine.getPlotFrame()?.slots).toBe(10);
  });

  describe('with the chart shift (D629)', () => {
    /** `n` bars in view at the live edge of the 100-bar series. */
    function atLive(n: number, shift: boolean): number | undefined {
      const engine = makeEngine();
      engine.setBars(bars());
      engine.setChartShift(shift);
      engine.setView({ off: 100 - n, cnt: n });
      return engine.getPlotFrame()?.slots;
    }

    it('leaves the 4-slot-or-28-px gap alone while the shift is off', () => {
      // 28 * 90 / (526 - 28) is 5.06, so the pixel floor binds at 6 slots: 90 + 6.
      expect(atLive(90, false)).toBe(96);
    });

    it('adds a tenth of the plot, in whole slots, at the live edge', () => {
      // ceil(90 / 9) is 10, and the 6-slot gap above is smaller: 90 + 10.
      expect(atLive(90, true)).toBe(100);
    });

    it('gives exactly nine slots at 81 bars and ten at 82, where a float would err', () => {
      // 81 / 9 is 9, so 9 slots is exactly 10% of 90. 82 / 9 is 9.1, so 10 slots.
      expect(atLive(81, true)).toBe(90);
      expect(atLive(82, true)).toBe(92);
    });

    it('carries no pad when scrolled back from the live edge', () => {
      const engine = makeEngine();
      engine.setBars(bars());
      engine.setChartShift(true);
      engine.setView({ off: 5, cnt: 90 });
      expect(engine.getPlotFrame()?.slots).toBe(90);
    });

    it('changes nothing where today\'s gap is already over a tenth', () => {
      // 20 bars: the 4-slot minimum binds, and ceil(20 / 9) is 3.
      expect(atLive(20, true)).toBe(24);
      expect(atLive(20, false)).toBe(24);
    });
  });

  it('excludes the chrome from plotW and both pads from plotH', () => {
    const engine = makeEngine();
    engine.setBars(bars());
    engine.setView({ off: 40, cnt: 10 });
    const f = engine.getPlotFrame();
    expect(f?.plotW).toBe(PLOT_W);
    expect(f?.plotH).toBe(H - PAD_T - PAD_B);
    expect(f?.padT).toBe(PAD_T);
    expect(f?.padB).toBe(PAD_B);
  });

  it('is null with no bars', () => {
    expect(makeEngine().getPlotFrame()).toBeNull();
  });

  it('is null before the first layout', () => {
    const engine = makeEngine(0, H);
    engine.setBars(bars());
    expect(engine.getPlotFrame()).toBeNull();
  });
});

describe('ChartController.getPlotFrame', () => {
  it('forwards the engine frame', () => {
    const controller = new ChartController({ ...hosts(), raf: noopRaf, decimals: 1 });
    liveController = controller;
    controller.replaceMinuteHistory(bars());
    const f = controller.getPlotFrame();
    expect(f).not.toBeNull();
    expect(f?.plotW).toBe(PLOT_W);
    expect(f?.opens.length).toBeGreaterThan(0);
  });
});
