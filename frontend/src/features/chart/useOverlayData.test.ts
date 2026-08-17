import { describe, expect, it } from 'vitest';
import { resolveVp } from './useOverlayData';
import { createOverlayData } from './overlays/data';
import type { ChartController } from './ChartController';
import type { MinuteBar, VisibleRange } from './engine/types';

const SESSION_VP = { poc: 100, vah: 101, val: 99, sessionHigh: 102, sessionLow: 98, priorDay: null, bins: [] };

function bar(time: number, price = 100): MinuteBar {
  return { time, open: price, high: price + 1, low: price - 1, close: price, volume: 10, bidVolume: 6, askVolume: 4 };
}

/** Minimal controller stub — resolveVp only reads getRawBars + getVisibleRange. */
function stub(bars: MinuteBar[], range?: VisibleRange): ChartController {
  return {
    getRawBars: () => bars,
    getVisibleRange: () =>
      range ?? { off: 0, cnt: bars.length, total: bars.length, fromTs: null, toTs: null, atLive: true },
  } as unknown as ChartController;
}

describe('resolveVp — non-SESSION lookback honesty (round-3 review #5)', () => {
  it('SESSION returns the backend profile unmarked', () => {
    const data = createOverlayData();
    data.vp = { ...SESSION_VP };
    expect(resolveVp(stub([]), data, 'SESSION')).toEqual({ vp: data.vp, marker: null, windowStart: null });
  });

  it('marks SESSION when there are NO loaded bars to derive from (#5a)', () => {
    const data = createOverlayData();
    data.vp = { ...SESSION_VP };
    data.vpBinWidth = 1;
    // With the newest-bar anchor a fixed window is empty ONLY when the buffer is empty.
    expect(resolveVp(stub([]), data, '4H')).toEqual({ vp: data.vp, marker: 'SESSION', windowStart: null });
  });

  it('empty window with no session profile → no vp, no marker (no mislabeled lines)', () => {
    const data = createOverlayData(); // vp stays null
    data.vpBinWidth = 1;
    expect(resolveVp(stub([]), data, '4H')).toEqual({ vp: null, marker: null, windowStart: null });
  });

  it('re-derives from loaded bars with the market CLOSED — window anchors to the newest bar, not now (round-4 FIX 5)', () => {
    const data = createOverlayData();
    data.vp = { ...SESSION_VP };
    data.vpBinWidth = 1;
    // Every bar is 2 days old (market closed since). A now-anchored 4H window would be
    // empty → silent SESSION fallback (the old bug). The newest-bar anchor derives a
    // real client profile from the loaded bars instead.
    const closedAt = Math.floor(Date.now() / 1000) - 2 * 24 * 3600;
    const controller = stub([bar(closedAt - 5 * 3600, 101), bar(closedAt - 60, 100), bar(closedAt, 99)]);
    const res = resolveVp(controller, data, '4H');
    expect(res.vp).not.toBeNull();
    expect(res.vp).not.toBe(data.vp); // client-computed, NOT the stale SESSION object
    expect(res.marker).toBe('APPROX');
  });

  it('30M and 1H windows compute a client profile (round-4 FIX 5)', () => {
    const data = createOverlayData();
    data.vp = { ...SESSION_VP };
    data.vpBinWidth = 1;
    const now = Math.floor(Date.now() / 1000);
    const controller = stub([bar(now - 40 * 60, 101), bar(now - 20 * 60, 100), bar(now - 60, 99)]);
    for (const lb of ['30M', '1H'] as const) {
      const res = resolveVp(controller, data, lb);
      expect(res.vp).not.toBeNull();
      expect(res.vp).not.toBe(data.vp);
      expect(res.marker === 'APPROX' || res.marker === 'PARTIAL').toBe(true);
    }
  });

  it('SESSION restore returns the backend tracker snapshot after a non-SESSION lookback', () => {
    const data = createOverlayData();
    data.vp = { ...SESSION_VP };
    data.vpBinWidth = 1;
    const now = Math.floor(Date.now() / 1000);
    const controller = stub([bar(now - 120), bar(now - 60)]);
    expect(resolveVp(controller, data, '1H').vp).not.toBe(data.vp); // client-computed
    expect(resolveVp(controller, data, 'SESSION')).toEqual({ vp: data.vp, marker: null, windowStart: null }); // restored
  });

  it('recomputes a client profile (non-stale marker) when the window has bars', () => {
    const data = createOverlayData();
    data.vp = { ...SESSION_VP };
    data.vpBinWidth = 1;
    const now = Math.floor(Date.now() / 1000);
    // Buffer reaches before the 4H window (older bar present) → APPROX, not PARTIAL/SESSION.
    const controller = stub([bar(now - 5 * 3600), bar(now - 120), bar(now - 60)]);
    const res = resolveVp(controller, data, '4H');
    expect(res.vp).not.toBeNull();
    expect(res.vp).not.toBe(data.vp); // client-computed, not the session object
    expect(res.marker).toBe('APPROX');
  });

  it('VISIBLE computes over the visible span', () => {
    const data = createOverlayData();
    data.vp = { ...SESSION_VP };
    data.vpBinWidth = 1;
    const range: VisibleRange = { off: 0, cnt: 3, total: 3, fromTs: 1000, toTs: 1120, atLive: true };
    const res = resolveVp(stub([bar(1000), bar(1060), bar(1120)], range), data, 'VISIBLE');
    expect(res.vp).not.toBeNull();
    expect(res.marker).toBe('APPROX');
    expect(res.windowStart).toBe(1000); // line-extent anchor = the visible span start
  });

  it('fixed lookbacks report windowStart = newest bar - lookback (line-extent anchor)', () => {
    const data = createOverlayData();
    data.vp = { ...SESSION_VP };
    data.vpBinWidth = 1;
    const now = Math.floor(Date.now() / 1000);
    const controller = stub([bar(now - 5 * 3600), bar(now - 120), bar(now - 60)]);
    const res = resolveVp(controller, data, '4H');
    expect(res.windowStart).toBe(now - 60 - 4 * 3600);
  });
});
