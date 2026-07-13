import { describe, expect, it } from 'vitest';
import {
  clampView,
  followLive,
  isAtLive,
  MIN_VISIBLE,
  panView,
  shiftForPrepend,
  viewLive,
  zoomView,
} from './view';

describe('view math (mockup port)', () => {
  it('viewLive opens ~60% of the buffer at the live edge (plan pin max(30,…))', () => {
    expect(viewLive(150)).toEqual({ off: 60, cnt: 90 }); // round(150*0.6)=90
    expect(viewLive(0)).toEqual({ off: 0, cnt: 0 });
    // clamp floor: a tiny buffer still shows at least MIN_VISIBLE (bounded by n)
    const v = viewLive(20);
    expect(v.cnt).toBe(Math.min(MIN_VISIBLE, 20));
  });

  it('clampView bounds cnt≤n and off∈[0,n−cnt]; cnt=0 fits all', () => {
    expect(clampView({ off: 500, cnt: 90 }, 150)).toEqual({ off: 60, cnt: 90 });
    expect(clampView({ off: -5, cnt: 90 }, 150)).toEqual({ off: 0, cnt: 90 });
    expect(clampView({ off: 10, cnt: 0 }, 150)).toEqual({ off: 0, cnt: 150 });
  });

  it('isAtLive is true only when the newest bar is visible', () => {
    expect(isAtLive({ off: 60, cnt: 90 }, 150)).toBe(true);
    expect(isAtLive({ off: 40, cnt: 90 }, 150)).toBe(false);
  });

  it('zoomView is cursor-anchored, factor 1.18, min 30 bars', () => {
    const zoomedOut = zoomView({ off: 60, cnt: 90 }, 150, 0.5, true);
    expect(zoomedOut.cnt).toBe(Math.round(Math.min(150, 90 * 1.18)));
    const zoomedInFar = zoomView({ off: 0, cnt: 40 }, 150, 0.5, false);
    expect(zoomedInFar.cnt).toBeGreaterThanOrEqual(MIN_VISIBLE);
  });

  it('panView shifts 8% of the window per step and clamps', () => {
    const panned = panView({ off: 60, cnt: 90 }, 150, 1);
    expect(panned.off).toBe(60); // already at live edge → clamps to n−cnt
    const back = panView({ off: 60, cnt: 90 }, 150, -1);
    expect(back.off).toBe(60 - Math.max(1, Math.round(90 * 0.08)));
  });

  it('shiftForPrepend preserves the visible range by construction', () => {
    expect(shiftForPrepend({ off: 60, cnt: 90 }, 25)).toEqual({ off: 85, cnt: 90 });
  });

  it('followLive slides to the edge only when previously at live', () => {
    expect(followLive({ off: 60, cnt: 90 }, 150, 151)).toEqual({ off: 61, cnt: 90 });
    // scrolled back → left untouched (just clamped)
    expect(followLive({ off: 20, cnt: 90 }, 150, 151)).toEqual({ off: 20, cnt: 90 });
  });
});
