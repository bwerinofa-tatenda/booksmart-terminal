import { afterEach, describe, expect, it, vi } from 'vitest';
import { ChartController, type ChartControllerOptions } from './ChartController';
import type { MinuteBar } from './engine/types';
import type { RafLike } from './engine/scheduler';
import { bands } from './engine/bands';
import { MIN_VISIBLE } from './engine/view';

/** rAF that never auto-fires (draw scheduling is irrelevant to buffer logic). */
const noopRaf: RafLike = { request: () => 1, cancel: () => undefined };

interface Harness {
  controller: ChartController;
  fireWatchdog: () => void;
}

let live: ChartController | null = null;

function makeController(over: Partial<ChartControllerOptions> = {}): Harness {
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
    ...over,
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

  it('scrollToTs accepts a ts inside the developing bucket, rejects one past it', () => {
    const { controller } = makeController(); // default 5M → 300s buckets
    controller.replaceMinuteHistory(minuteBars(T0, 300, 100));
    const lastBucket = controller.getVisibleRange().toTs; // developing 5M bucket START
    if (lastBucket === null) throw new Error('no visible range');
    // 250s into the 300s developing bucket → in-window (pre-fix used last.time+1).
    expect(controller.scrollToTs(lastBucket + 250)).toBe(true);
    // at the next (not-yet-loaded) bucket start → outside the buffer.
    expect(controller.scrollToTs(lastBucket + 300)).toBe(false);
    // older than the first loaded bar → outside the buffer.
    expect(controller.scrollToTs(T0 - 1000)).toBe(false);
  });
});

describe('ChartController — 1M timeframe (identity aggregation + switch round-trip)', () => {
  it('1M renders one bar per raw minute (no aggregation)', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 600)); // default 5M → 120 bars
    expect(controller.getVisibleRange().total).toBe(120);
    controller.setTimeframe('1M');
    // identity: 600 raw minute bars → 600 1M bars.
    expect(controller.getTimeframe()).toBe('1M');
    expect(controller.getVisibleRange().total).toBe(600);
    expect(lastBar(controller).time).toBe(rawLast(600));
  });

  it('TF switch round-trips 5M → 1M → 5M', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 600));
    controller.setTimeframe('1M');
    expect(controller.getVisibleRange().total).toBe(600);
    controller.setTimeframe('5M');
    expect(controller.getTimeframe()).toBe('5M');
    expect(controller.getVisibleRange().total).toBe(120); // back to 5M buckets
  });
});

describe('ChartController — reconnect re-hydrate (viewport + collision policy)', () => {
  it('preserves a scrolled-back viewport (no snap to live)', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 600)); // 120 5M bars, at live
    controller.getEngine().setView({ off: 10, cnt: 30 }); // scroll back
    const before = controller.getVisibleRange();
    expect(before.atLive).toBe(false);
    // reconnect: same window + 100 newer 1-min bars (live edge advanced during the outage)
    controller.rehydrateMinuteHistory(minuteBars(T0, 700));
    const after = controller.getVisibleRange();
    expect(after.total).toBe(140);
    expect(after.atLive).toBe(false); // did NOT snap to live
    expect(after.fromTs).toBe(before.fromTs); // same first-visible bar timestamp
    expect(after.cnt).toBe(before.cnt); // same visible count
  });

  it('keeps an at-live custom zoom pinned to the new live edge with the same count', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 600)); // 120 5M bars
    controller.getEngine().setView({ off: 100, cnt: 20 }); // at live, custom (non-60%) zoom
    const before = controller.getVisibleRange();
    expect(before.atLive).toBe(true);
    expect(before.cnt).toBe(20);
    controller.rehydrateMinuteHistory(minuteBars(T0, 700)); // → 140 5M bars
    const after = controller.getVisibleRange();
    expect(after.atLive).toBe(true); // still pinned to live
    expect(after.cnt).toBe(20); // preserved the user's count (NOT recomputed to 60%)
    expect(after.off).toBe(140 - 20); // pinned to the advanced live edge
  });

  it('collision policy: initial hydration keeps the client bar; reconnect lets the server bar win', () => {
    const serverBar = { time: T0, open: 200, high: 200, low: 200, close: 200, volume: 50, bidVolume: 25, askVolume: 25 };

    // -- initial hydration: a client developing bar wins the same-minute collision --
    const h1 = makeController();
    h1.controller.applyTrade({ trade_id: 'c', price: 111, volume: 9, side: 'BUY', exchange_timestamp: T0 + 10 });
    h1.controller.replaceMinuteHistory([{ ...serverBar }]);
    expect(h1.controller.lastPrice()).toBe(111); // client close won
    expect(lastBar(h1.controller).volume).toBe(9); // client volume won
    h1.controller.destroy();

    // -- reconnect re-hydration: the complete server bar wins the same-minute collision --
    const h2 = makeController();
    h2.controller.applyTrade({ trade_id: 'c', price: 111, volume: 9, side: 'BUY', exchange_timestamp: T0 + 10 });
    h2.controller.rehydrateMinuteHistory([{ ...serverBar }]);
    expect(h2.controller.lastPrice()).toBe(200); // server close won
    expect(lastBar(h2.controller).volume).toBe(50); // server volume won (complete bar)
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

  it('drops a malformed trade (NaN price/volume) without poisoning the bar', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 10, 100));
    const before = lastBar(controller);
    // BBO silent → this trade would otherwise drive price + volume.
    controller.applyTrade({ trade_id: 'bad-v', price: 105, volume: NaN, side: 'BUY', exchange_timestamp: rawLast(10) + 5 });
    controller.applyTrade({ trade_id: 'bad-p', price: NaN, volume: 7, side: 'BUY', exchange_timestamp: rawLast(10) + 6 });
    const after = lastBar(controller);
    expect(after.volume).toBe(before.volume); // neither malformed trade added volume
    expect(Number.isFinite(after.close)).toBe(true);
    expect(after.close).toBe(before.close); // price not poisoned
    // a subsequent VALID trade with a fresh id still applies (dedup ring not consumed)
    controller.applyTrade({ trade_id: 'good', price: 106, volume: 4, side: 'BUY', exchange_timestamp: rawLast(10) + 7 });
    expect(lastBar(controller).volume).toBe(before.volume + 4);
  });

  it('preserves ticks accrued before the initial hydrate (replaceMinuteHistory merges)', () => {
    const { controller } = makeController();
    // A trade arrives BEFORE any history load → creates a developing bar.
    controller.applyTrade({ trade_id: 'pre', price: 111, volume: 9, side: 'BUY', exchange_timestamp: T0 + 600 });
    expect(controller.newestRawEpoch()).toBe(T0 + 600);
    // Initial hydrate returns only OLDER history — the accrued bar must survive.
    controller.replaceMinuteHistory(minuteBars(T0, 5, 100));
    expect(controller.newestRawEpoch()).toBe(T0 + 600); // not clobbered to T0+240
    expect(controller.lastPrice()).toBe(111);
  });

  it('trims the 1-min buffer to the 168h ceiling on live append (no unbounded growth)', () => {
    const { controller } = makeController();
    // Three live trades: T0, one exactly 168h later (in-window), one just past.
    // As `newest` advances, the T0 bar falls outside the 168h window and is
    // front-dropped, so a live-only session never grows the buffer unbounded.
    const mid = T0 + 168 * 3600; // exactly 168h after T0
    const far = mid + 120; // 2 min later → pushes T0 outside the window
    controller.applyTrade({ trade_id: 'old', price: 100, volume: 5, side: 'BUY', exchange_timestamp: T0 });
    controller.applyTrade({ trade_id: 'mid', price: 105, volume: 5, side: 'BUY', exchange_timestamp: mid });
    expect(controller.oldestRawEpoch()).toBe(T0); // still within 168h of `mid`

    controller.applyTrade({ trade_id: 'new', price: 110, volume: 5, side: 'BUY', exchange_timestamp: far });

    const newest = controller.newestRawEpoch() as number;
    const oldest = controller.oldestRawEpoch() as number;
    expect(newest).toBe(far); // far is 60-aligned
    expect(oldest).toBe(mid); // T0 dropped, the in-window bar kept
    expect(newest - oldest).toBeLessThanOrEqual(168 * 3600);
  });

  it('rejects a non-positive price trade (no state mutation; positive retransmit still accepted)', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 10, 100));
    const before = lastBar(controller);
    // BBO silent → these would otherwise drive price + add volume; a ≤0 price is invalid.
    controller.applyTrade({ trade_id: 'neg', price: -5, volume: 7, side: 'BUY', exchange_timestamp: rawLast(10) + 5 });
    controller.applyTrade({ trade_id: 'zero', price: 0, volume: 7, side: 'BUY', exchange_timestamp: rawLast(10) + 6 });
    const after = lastBar(controller);
    expect(after.volume).toBe(before.volume); // neither added volume
    expect(after.close).toBe(before.close); // price/low not corrupted
    // the same ids retransmitted with a positive price remain eligible (dedup ring untouched)
    controller.applyTrade({ trade_id: 'neg', price: 106, volume: 4, side: 'BUY', exchange_timestamp: rawLast(10) + 7 });
    expect(lastBar(controller).volume).toBe(before.volume + 4);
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

  /*
   * F7. Every buffer is cleared here and the next draw empties the hit index, but
   * neither takes the marker CARD down, so it survives the switch naming a mark from
   * the product the trader just left.
   *
   * This arm pins the WIRE and the engine's own arms pin the EFFECT, which is the
   * split F4 exists to enforce rather than a weaker test chosen for convenience: the
   * harness rAF here never fires, so no hover can be driven to completion and the
   * effect is not reachable from this file at all.
   */
  it('resetForProduct takes down a card describing the product just left', () => {
    const { controller } = makeController();
    const clear = vi.spyOn(controller.getEngine(), 'clearMarkerCard');
    controller.resetForProduct();
    expect(clear).toHaveBeenCalled();
  });
});

describe('ChartController — roll marker epoch (D13)', () => {
  it('holds the epoch and survives a product reset', () => {
    const { controller } = makeController();
    expect(controller.getRollEpoch()).toBeNull();

    controller.setRollEpoch(T0 + 60);
    expect(controller.getRollEpoch()).toBe(T0 + 60);

    // Not cleared here, deliberately. The epoch is a HELLO fact like the tick size
    // and the sessions, none of which `resetForProduct` touches: it clears the DATA
    // the old product left behind, and the next HELLO is what replaces the facts.
    // Clearing it would blank the marker on a roll, which is the one moment it is
    // the whole point of, since `useChartHistory` resets the controller there.
    controller.resetForProduct();
    expect(controller.getRollEpoch()).toBe(T0 + 60);

    controller.setRollEpoch(null);
    expect(controller.getRollEpoch()).toBeNull();
  });
});

describe('ChartController — onHistoryChange (overlay hydrate seam)', () => {
  it('fires on history loads (replace / rehydrate / prepend) but NOT on live ticks', () => {
    const { controller } = makeController();
    let fires = 0;
    const off = controller.onHistoryChange(() => (fires += 1));

    controller.replaceMinuteHistory(minuteBars(T0, 50));
    expect(fires).toBe(1);
    controller.prependMinuteHistory(minuteBars(T0 - 3000, 40));
    expect(fires).toBe(2);
    controller.rehydrateMinuteHistory(minuteBars(T0, 50));
    expect(fires).toBe(3);

    // a live tick must NOT fire the seam (overlay fan-out is history-driven only)
    controller.applyTrade({ trade_id: 'x', price: 100, volume: 1, side: 'BUY', exchange_timestamp: rawLast(50) + 60 });
    controller.applyPriceTick({ price: 101, timestamp: rawLast(50) + 61 });
    expect(fires).toBe(3);

    off();
    controller.replaceMinuteHistory(minuteBars(T0, 5));
    expect(fires).toBe(3); // unsubscribed
  });
});

describe('ChartController — TF switch preserves the visible time span (2026-07-20)', () => {
  it('re-expresses the span in the new TF bar count, pinned at the live edge', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 600)); // 120 5M bars
    controller.getEngine().setView({ off: 80, cnt: 40 }); // at live; 40×5M = 200 min
    controller.setTimeframe('1M');
    const r = controller.getVisibleRange();
    expect(r.total).toBe(600);
    expect(r.cnt).toBe(200); // 200 minutes → 200 1M bars, NOT 60% of 600 (=360)
    expect(r.off).toBe(400);
    expect(r.atLive).toBe(true);
  });

  it('scrolled back: keeps the same right-edge time in the new TF', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 600));
    controller.getEngine().setView({ off: 10, cnt: 30 }); // right edge = 5M bar 39
    const before = controller.getVisibleRange();
    expect(before.atLive).toBe(false);
    controller.setTimeframe('1M');
    const r = controller.getVisibleRange();
    expect(r.cnt).toBe(150); // 30 × 300s ÷ 60s
    expect(r.toTs).toBe(before.toTs); // same right-edge bucket time
    expect(r.atLive).toBe(false);
  });
});

describe('ChartController — seeded draw gate round-trip (P3)', () => {
  it('resetForProduct closes the gate; live ticks accrue but do NOT paint until re-seeded', () => {
    const { controller } = makeController();
    // OHLC sink is fed the last visible bar on a painted draw, and `null` on the
    // empty-pane path — so it reads out whether the seeded gate is open.
    const sink = vi.fn();
    controller.setOhlcSink(sink);

    controller.replaceMinuteHistory(minuteBars(T0, 50)); // history seed → gate open
    controller.getEngine().draw();
    expect(sink).toHaveBeenLastCalledWith(expect.objectContaining({ time: expect.any(Number) }));

    // Product switch: gate closes and the buffer is cleared.
    controller.resetForProduct();
    // A live trade accrues a developing bar BEFORE the first history reply lands.
    controller.applyTrade({ trade_id: 'a', price: 100, volume: 1, side: 'BUY', exchange_timestamp: T0 + 3600 });
    expect(controller.getEngine().getBars().length).toBeGreaterThan(0); // bars exist…
    sink.mockClear();
    controller.getEngine().draw();
    expect(sink).toHaveBeenLastCalledWith(null); // …but the unseeded gate paints nothing

    // The first history reply re-seeds → the merged buffer paints.
    sink.mockClear();
    controller.replaceMinuteHistory(minuteBars(T0 + 3600, 5));
    controller.getEngine().draw();
    expect(sink).toHaveBeenLastCalledWith(expect.objectContaining({ time: expect.any(Number) }));
  });
});

describe('ChartController — return-to-live (LIVE chip)', () => {
  it('jumpToLive preserves the current zoom even over a paged-up buffer', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 600)); // 120 5M bars
    controller.getEngine().setView({ off: 5, cnt: 40 }); // scrolled back, custom zoom
    // page in 3000 older 1-min bars → +600 5M bars, total 720
    controller.prependMinuteHistory(minuteBars(T0 - 3000 * 60, 3000));
    expect(controller.getVisibleRange().atLive).toBe(false);
    controller.jumpToLive();
    const r = controller.getVisibleRange();
    expect(r.total).toBe(720);
    expect(r.cnt).toBe(40); // preserved — NOT recomputed to round(720*0.6)=432
    expect(r.off).toBe(720 - 40); // snapped to the live edge
    expect(r.atLive).toBe(true);
  });
});

describe('ChartController — toolbar zoom (P4)', () => {
  it('zoomBy(1) shrinks cnt by round(cnt/1.18), right-edge bar time unchanged', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 600)); // 120 5M bars
    controller.getEngine().setView({ off: 5, cnt: 60 }); // genuinely scrolled back (off+cnt=65 < 120)
    const before = controller.getVisibleRange();
    expect(before.atLive).toBe(false); // pin: NOT at the live edge
    controller.zoomBy(1);
    const after = controller.getVisibleRange();
    expect(after.cnt).toBe(Math.round(60 / 1.18)); // 51
    expect(after.toTs).toBe(before.toTs); // newest visible bar pinned (right edge)
    expect(after.off).toBe(before.off + before.cnt - after.cnt); // 5+60-51 = 14
    expect(after.atLive).toBe(false); // still scrolled back — NOT yanked to the live edge
  });

  it('zoomBy(-1) grows cnt and clamps at total', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 600)); // 120 5M bars
    controller.getEngine().setView({ off: 30, cnt: 90 });
    controller.zoomBy(-1);
    expect(controller.getVisibleRange().cnt).toBe(Math.round(90 * 1.18)); // 106, grew
    // repeated zoom-out saturates at the buffer size
    controller.zoomBy(-1);
    controller.zoomBy(-1);
    const r = controller.getVisibleRange();
    expect(r.cnt).toBe(r.total); // clamped at total
    expect(r.cnt).toBe(120);
  });

  it('zoomBy(-1) near the loaded left boundary pins the right edge (no slide toward live) + pages older', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 600)); // 120 5M bars
    controller.getEngine().setView({ off: 5, cnt: 90 }); // scrolled back near the left edge
    const before = controller.getVisibleRange();
    expect(before.atLive).toBe(false);
    let intents = 0;
    controller.onOlderHistoryIntent(() => (intents += 1));
    // desired 106 bars, but only end(95) are available left of the pinned right edge.
    controller.zoomBy(-1);
    const after = controller.getVisibleRange();
    expect(after.toTs).toBe(before.toTs); // newest visible bar time PRESERVED (not advanced toward live)
    expect(after.off).toBe(0); // grew leftward until the loaded boundary
    expect(after.cnt).toBe(before.off + before.cnt); // 5+90=95, truncated from the desired 106
    expect(after.atLive).toBe(false); // NOT yanked to the live edge
    expect(intents).toBe(1); // left clamp bound at off 0 → request older bars
  });

  it('respects the MIN_VISIBLE floor on repeated zoom-in', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 600)); // 120 5M bars
    controller.getEngine().setView({ off: 20, cnt: 100 });
    for (let i = 0; i < 12; i++) controller.zoomBy(1);
    expect(controller.getVisibleRange().cnt).toBe(MIN_VISIBLE); // floored at 30
  });

  it('zoomBy(-1) on a fully-visible buffer fires the older-history intent (toolbar page)', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 300)); // 60 5M bars
    controller.getEngine().setView({ off: 0, cnt: 60 }); // whole buffer fills the pane
    let intents = 0;
    controller.onOlderHistoryIntent(() => (intents += 1));
    controller.zoomBy(-1); // no room to grow (cnt clamped at total) → request older bars
    expect(intents).toBe(1);
    expect(controller.getVisibleRange().cnt).toBe(60); // view unchanged
    // zoom-IN has room to shrink → NOT an older-history request
    controller.zoomBy(1);
    expect(intents).toBe(1);
  });

  it('atLive stays true when zooming at the live edge', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 600)); // opens at live
    expect(controller.getVisibleRange().atLive).toBe(true);
    controller.zoomBy(1);
    expect(controller.getVisibleRange().atLive).toBe(true); // still pinned to live
    controller.zoomBy(-1);
    expect(controller.getVisibleRange().atLive).toBe(true);
  });
});

describe('ChartController: control-bar pan (U1)', () => {
  it('panBy(-1) walks the window older by the wheel step, without zooming', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 600)); // 120 5M bars
    controller.getEngine().setView({ off: 60, cnt: 50 });
    const before = controller.getVisibleRange();
    controller.panBy(-1);
    const after = controller.getVisibleRange();
    expect(after.cnt).toBe(before.cnt); // a pan is not a zoom
    expect(after.off).toBe(before.off - 4); // round(50 × 0.08) = 4, the wheel's own step
    expect(before.toTs).not.toBeNull(); // a populated window always has a right edge
    expect(after.toTs).toBeLessThan(before.toTs as number); // moved into older bars
  });

  it('panBy(1) walks newer and clamps at the live edge', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 600)); // 120 5M bars
    controller.getEngine().setView({ off: 68, cnt: 50 });
    expect(controller.getVisibleRange().atLive).toBe(false);
    controller.panBy(1);
    const after = controller.getVisibleRange();
    expect(after.off).toBe(70); // wanted 72, clamped at n − cnt
    expect(after.atLive).toBe(true);
    controller.panBy(1); // already at live: stays put, no overrun
    expect(controller.getVisibleRange().off).toBe(70);
  });

  it('panBy(-1) at the loaded left boundary requests older bars, and keeps asking while held', () => {
    const { controller } = makeController();
    controller.replaceMinuteHistory(minuteBars(T0, 600)); // 120 5M bars
    controller.getEngine().setView({ off: 2, cnt: 50 }); // 2 bars short of the loaded edge
    let intents = 0;
    controller.onOlderHistoryIntent(() => (intents += 1));

    controller.panBy(-1); // wants off −2 → clamps at 0, so the press crossed the edge
    expect(controller.getVisibleRange().off).toBe(0);
    expect(intents).toBe(1);

    // Held past the boundary. Each further press must ask again, or a button held
    // down at the edge would fetch one page and then go silent.
    controller.panBy(-1);
    expect(intents).toBe(2);

    // Toward live is never an older-history request.
    controller.panBy(1);
    expect(intents).toBe(2);
  });

  it('panBy is inert before any bars have loaded', () => {
    // Reachable: R2 keeps the control bar visible from mount, so the buttons exist
    // while the buffer is still empty.
    const { controller } = makeController();
    let intents = 0;
    controller.onOlderHistoryIntent(() => (intents += 1));
    controller.panBy(-1);
    expect(intents).toBe(0);
    expect(controller.getVisibleRange().total).toBe(0);
  });
});

// G3 of `docs/chart-gutter-redesign-plan.md`. Asserted through the engine's own ladder
// rather than through a spy on the call, because a dropped forward is invisible from
// outside: the axis keeps drawing, just on the wrong product's ladder.
describe('ChartController — the tick size reaches the engine', () => {
  // A 4-point range in a 400 px pane: the threshold lands at 0.194, between 0.1 and 0.25,
  // which is the one window where the two ladders disagree. See the matching engine test.
  const spanBars = (): MinuteBar[] =>
    Array.from({ length: 4 }, (_, i) => ({
      time: 1_704_067_200 + i * 300,
      open: 4185,
      high: 4189,
      low: 4185,
      close: 4189,
      volume: 1,
      bidVolume: 0,
      askVolume: 0,
    }));

  it('forwards the constructor option', () => {
    const { controller } = makeController({ tickSize: 0.1 });
    controller.replaceMinuteHistory(spanBars());
    expect(controller.getEngine().debugState().rowStep).toBe(0.5);
  });

  it('forwards a later tick change', () => {
    const { controller } = makeController({ tickSize: 0.1 });
    controller.replaceMinuteHistory(spanBars());
    controller.setTickSize(0.25);
    expect(controller.getEngine().debugState().rowStep).toBe(0.25);
  });

  it('leaves the engine on the unfiltered ladder when no tick is given', () => {
    // `undefined` must not reach a setter typed `number`; the engine's own 0 default is
    // what means "not known yet", and 0 means the ruled ladder.
    const { controller } = makeController();
    controller.replaceMinuteHistory(spanBars());
    expect(controller.getEngine().debugState().tickSize).toBe(0);
    expect(controller.getEngine().debugState().rowStep).toBe(0.25);
  });
});

// The hide-candles wire (D500), read the same way as the tick size above: through what
// the engine DRAWS, because a forward that is dropped or inverted leaves every other
// observable exactly as it was.
describe('ChartController — hiding the price layer reaches the engine', () => {
  /** Records the x of every `fillRect`; the candle bodies are the ones in the plot. */
  function recordingCanvas(): { canvas: HTMLCanvasElement; fills: number[] } {
    const canvas = document.createElement('canvas');
    const fills: number[] = [];
    const grad = { addColorStop: () => undefined };
    const ctx = {
      setTransform: () => undefined, clearRect: () => undefined, beginPath: () => undefined,
      closePath: () => undefined, moveTo: () => undefined, lineTo: () => undefined,
      arc: () => undefined, rect: () => undefined, roundRect: () => undefined,
      fill: () => undefined, stroke: () => undefined,
      fillRect: (x: number) => { fills.push(x); },
      strokeRect: () => undefined, fillText: () => undefined, setLineDash: () => undefined,
      save: () => undefined, restore: () => undefined, translate: () => undefined,
      scale: () => undefined, measureText: () => ({ width: 10 }),
      createLinearGradient: () => grad,
    };
    canvas.getContext = (() => ctx) as unknown as typeof canvas.getContext;
    return { canvas, fills };
  }

  const candles = (fills: readonly number[]): number[] =>
    fills.filter((x) => x < bands(800, false).plotW);

  it('takes the candles off the pane, and puts them back', () => {
    // 15 minute bars, because the controller hands the engine the AGGREGATED buffer
    // and the default tier is 5 minutes, so this is three candle bodies.
    const { canvas, fills } = recordingCanvas();
    const { controller } = makeController({ canvas });
    controller.replaceMinuteHistory(minuteBars(T0, 15));
    controller.getEngine().draw();
    expect(candles(fills)).toHaveLength(3);

    controller.setPriceHidden(true);
    fills.length = 0;
    controller.getEngine().draw();
    expect(candles(fills)).toHaveLength(0);

    controller.setPriceHidden(false);
    fills.length = 0;
    controller.getEngine().draw();

    expect(candles(fills)).toHaveLength(3);
  });
});

describe('ChartController — the heatmap-shown wire reaches the engine', () => {
  it('forwards the value it was given', () => {
    const { controller } = makeController();
    const forwarded = vi.spyOn(controller.getEngine(), 'setHeatmapShown');

    controller.setHeatmapShown(true);
    expect(forwarded).toHaveBeenLastCalledWith(true);

    controller.setHeatmapShown(false);
    expect(forwarded).toHaveBeenLastCalledWith(false);
  });
});

describe('ChartController — the chart shift wire reaches the engine', () => {
  it('forwards the value it was given', () => {
    const { controller } = makeController();
    const forwarded = vi.spyOn(controller.getEngine(), 'setChartShift');

    controller.setChartShift(true);
    expect(forwarded).toHaveBeenLastCalledWith(true);
  });
});
