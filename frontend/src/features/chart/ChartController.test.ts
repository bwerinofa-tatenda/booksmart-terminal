import { afterEach, describe, expect, it } from 'vitest';
import { ChartController, type ChartControllerOptions } from './ChartController';
import type { MinuteBar } from './engine/types';
import type { RafLike } from './engine/scheduler';

/** rAF that never auto-fires (draw scheduling is irrelevant to buffer logic). */
const noopRaf: RafLike = { request: () => 1, cancel: () => undefined };

interface Harness {
  controller: ChartController;
  fireWatchdog: () => void;
}

let live: ChartController | null = null;

function makeController(): Harness {
  const canvas = document.createElement('canvas');
  const wrap = document.createElement('div');
  const gutter = document.createElement('div');
  Object.defineProperty(wrap, 'clientWidth', { value: 800, configurable: true });
  Object.defineProperty(wrap, 'clientHeight', { value: 400, configurable: true });
  document.body.append(wrap, canvas, gutter);

  let watchdogCb: (() => void) | null = null;
  const opts: ChartControllerOptions = {
    canvas,
    wrap,
    gutter,
    raf: noopRaf,
    decimals: 1,
    setTimeoutFn: (cb) => {
      watchdogCb = cb;
      return 1 as unknown as ReturnType<typeof setTimeout>;
    },
    clearTimeoutFn: () => {
      watchdogCb = null;
    },
  };
  const controller = new ChartController(opts);
  live = controller;
  return {
    controller,
    fireWatchdog: () => {
      watchdogCb?.();
    },
  };
}

/** Newest bar of the shared buffer (throws if empty — avoids non-null asserts). */
function lastBar(c: ChartController): MinuteBar {
  const b = c.getEngine().getBars().at(-1);
  if (!b) throw new Error('empty buffer');
  return b;
}

function minuteBars(startTs: number, count: number, price = 100): MinuteBar[] {
  return Array.from({ length: count }, (_, i) => ({
    time: startTs + i * 60,
    open: price,
    high: price + 1,
    low: price - 1,
    close: price,
    volume: 10,
    bidVolume: 5,
    askVolume: 5,
  }));
}

afterEach(() => {
  live?.destroy();
  live = null;
  document.body.innerHTML = '';
});

const T0 = 1_704_067_200; // 2024-01-01 00:00:00 UTC (60- and 300-aligned)
/** Newest raw 1-min epoch of a `minuteBars(T0, n)` buffer. */
const rawLast = (n: number) => T0 + (n - 1) * 60;

describe('ChartController — history seeding', () => {
  it('replaceMinuteHistory opens at the live edge (~60% visible)', () => {
    const { controller } = makeController();
    // 600 1-min bars aggregate to 120 5M bars.
    controller.replaceMinuteHistory(minuteBars(T0, 600));
    const r = controller.getVisibleRange();
    expect(r.total).toBe(120);
    expect(r.atLive).toBe(true);
    expect(r.cnt).toBe(Math.round(120 * 0.6));
  });

  it('prependMinuteHistory preserves the visible range (view.off shift)', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 600)); // → 120 5M bars
    const before = controller.getVisibleRange();
    // prepend 300 older 1-min bars (strictly before the oldest) → +60 5M bars
    controller.prependMinuteHistory(minuteBars(T0 - 300 * 60, 300));
    const after = controller.getVisibleRange();
    expect(after.total).toBe(180);
    // same newest bar remains the visible right edge
    expect(after.toTs).toBe(before.toTs);
    expect(after.off).toBe(before.off + 60);
  });
});

describe('ChartController — live tick apply', () => {
  it('applyTrade adds volume + drives price when BBO is silent', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 300, 100));
    const volBefore = lastBar(controller).volume;
    // a trade in the newest raw minute, higher price
    controller.applyTrade({ trade_id: 'a', price: 105, volume: 7, side: 'BUY', exchange_timestamp: rawLast(300) + 10 });
    const last = lastBar(controller);
    expect(last.close).toBe(105);
    expect(last.high).toBeGreaterThanOrEqual(105);
    expect(last.volume).toBe(volBefore + 7);
  });

  it('dedups by trade_id (volume added once)', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 10, 100));
    const t = rawLast(10) + 5;
    const volBefore = lastBar(controller).volume;
    controller.applyTrade({ trade_id: 'dup', price: 100, volume: 4, side: 'BUY', exchange_timestamp: t });
    controller.applyTrade({ trade_id: 'dup', price: 100, volume: 4, side: 'BUY', exchange_timestamp: t + 1 });
    expect(lastBar(controller).volume).toBe(volBefore + 4);
  });

  it('skips trades older than the last applied (non-decreasing ts guard)', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 10, 100));
    const base = rawLast(10) + 30;
    const volBefore = lastBar(controller).volume;
    controller.applyTrade({ trade_id: 'a', price: 100, volume: 5, side: 'BUY', exchange_timestamp: base });
    controller.applyTrade({ trade_id: 'b', price: 100, volume: 5, side: 'BUY', exchange_timestamp: base - 10 });
    expect(lastBar(controller).volume).toBe(volBefore + 5); // second skipped
  });

  it('PRICE_TICK is primary price for 5s; TRADE adds volume but not price', () => {
    const { controller, fireWatchdog } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 10, 100));
    const t = rawLast(10) + 20;
    controller.applyPriceTick({ price: 101, timestamp: t });
    expect(lastBar(controller).close).toBe(101);
    // during BBO window a trade must NOT move price, but must add volume
    const volBefore = lastBar(controller).volume;
    controller.applyTrade({ trade_id: 'x', price: 130, volume: 6, side: 'BUY', exchange_timestamp: t + 1 });
    const afterTrade = lastBar(controller);
    expect(afterTrade.close).toBe(101); // unchanged — BBO primary
    expect(afterTrade.volume).toBe(volBefore + 6);
    // after 5s tick silence, TRADE drives price again
    fireWatchdog();
    controller.applyTrade({ trade_id: 'y', price: 140, volume: 3, side: 'BUY', exchange_timestamp: t + 2 });
    expect(lastBar(controller).close).toBe(140);
  });
});

describe('ChartController — product generation token', () => {
  it('resetForProduct clears buffers + dedup + bumps the generation', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 50));
    const g0 = controller.currentGeneration();
    const g1 = controller.resetForProduct();
    expect(g1).toBe(g0 + 1);
    expect(controller.getEngine().getBars()).toHaveLength(0);
    expect(controller.oldestRawEpoch()).toBeNull();
    // a trade_id seen before the reset is no longer deduped
    controller.replaceMinuteHistory(minuteBars(T0, 5));
    const t = rawLast(5) + 5;
    const volBefore = lastBar(controller).volume;
    controller.applyTrade({ trade_id: 'dup', price: 100, volume: 2, side: 'BUY', exchange_timestamp: t });
    expect(lastBar(controller).volume).toBe(volBefore + 2);
  });
});
