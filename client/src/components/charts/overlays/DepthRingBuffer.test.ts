/**
 * Phase 3 — unit tests for the Float32Array-backed depth ring buffer.
 *
 * These tests define the contract the heatmap's draw loop relies on:
 *   - Chronological insertion order is preserved across wrap-around.
 *   - Oldest slots are evicted in place once capacity is reached.
 *   - `readLevel` returns exactly what was pushed (bit-for-bit after the
 *      Float32 round-trip tolerance).
 *   - NaN round-trips so a "null mid" can be distinguished in the draw path
 *      via `Number.isNaN(mid)`.
 *   - Truncation past `maxLevels` logs once and does not crash.
 */

import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import {
  DepthRingBuffer,
  MAX_SNAPSHOTS,
  MAX_LEVELS,
  STRIDE,
} from './DepthRingBuffer';
import type { DepthLevel } from '@/types/events';

function makeLevels(n: number): DepthLevel[] {
  const levels: DepthLevel[] = [];
  for (let i = 0; i < n; i++) {
    levels.push({ p: 4800 + i * 0.1, bs: 10 + i, as: 20 + i });
  }
  return levels;
}

describe('DepthRingBuffer constants', () => {
  it('exposes the layout constants the draw loop expects', () => {
    // Sized for ~30 min of 250 ms depth snapshots so the heatmap stays
    // persistent across the default 30 m / 1 h chart views.
    expect(MAX_SNAPSHOTS).toBe(7200);
    expect(MAX_LEVELS).toBe(64);
    expect(STRIDE).toBe(2 + 64 * 3);
  });
});

describe('DepthRingBuffer basic push/read', () => {
  it('starts empty', () => {
    const ring = new DepthRingBuffer();
    expect(ring.size()).toBe(0);
  });

  it('stores one snapshot and reports size=1', () => {
    const ring = new DepthRingBuffer();
    ring.push(1000, 4825, makeLevels(3));
    expect(ring.size()).toBe(1);
  });

  it('readLevel round-trips what was pushed', () => {
    const ring = new DepthRingBuffer();
    const levels = makeLevels(3);
    ring.push(1000, 4825, levels);

    let base = -1;
    let count = -1;
    ring.forEachVisible((_t, _mid, b, c) => {
      base = b;
      count = c;
    });
    expect(count).toBe(3);

    for (let i = 0; i < count; i++) {
      const lvl = ring.readLevel(base, i);
      expect(lvl.p).toBeCloseTo(levels[i].p, 3);
      expect(lvl.bs).toBe(levels[i].bs);
      expect(lvl.as).toBe(levels[i].as);
    }
  });

  it('preserves the float timestamp', () => {
    const ring = new DepthRingBuffer();
    ring.push(1744780800.125, 4825, makeLevels(1));
    let seen = 0;
    ring.forEachVisible((t) => {
      seen = t;
    });
    // Float32 loses some precision for large whole-seconds values — check
    // that the ring preserves it within the Float32 error budget.
    expect(seen).toBeCloseTo(1744780800.125, -1);
  });
});

describe('DepthRingBuffer NaN handling', () => {
  it('NaN mid round-trips and is detectable with Number.isNaN', () => {
    const ring = new DepthRingBuffer();
    ring.push(1000, null, makeLevels(1));
    ring.forEachVisible((_t, mid) => {
      expect(Number.isNaN(mid)).toBe(true);
    });
  });

  it('explicit NaN mid is preserved', () => {
    const ring = new DepthRingBuffer();
    ring.push(1000, Number.NaN, makeLevels(1));
    ring.forEachVisible((_t, mid) => {
      expect(Number.isNaN(mid)).toBe(true);
    });
  });

  it('non-null mid is stored as a finite number', () => {
    const ring = new DepthRingBuffer();
    ring.push(1000, 4825.5, makeLevels(1));
    ring.forEachVisible((_t, mid) => {
      expect(Number.isFinite(mid)).toBe(true);
      expect(mid).toBeCloseTo(4825.5, 2);
    });
  });
});

describe('DepthRingBuffer capacity + eviction', () => {
  it('caps size() at capacity', () => {
    const ring = new DepthRingBuffer(5, 4);
    for (let i = 0; i < 20; i++) {
      ring.push(i, 4800 + i, makeLevels(2));
    }
    expect(ring.size()).toBe(5);
  });

  it('iterates in chronological insertion order after wrap-around', () => {
    const ring = new DepthRingBuffer(4, 4);
    // Insert 7 snapshots → the ring keeps the last 4, in insertion order.
    for (let i = 0; i < 7; i++) {
      ring.push(i, 4800 + i, makeLevels(1));
    }
    const seen: number[] = [];
    ring.forEachVisible((t) => {
      seen.push(t);
    });
    expect(seen).toEqual([3, 4, 5, 6]);
  });

  it('returning false from the callback stops iteration', () => {
    const ring = new DepthRingBuffer(8, 4);
    for (let i = 0; i < 5; i++) {
      ring.push(i, 4800, makeLevels(1));
    }
    const seen: number[] = [];
    ring.forEachVisible((t) => {
      seen.push(t);
      return seen.length < 3 ? undefined : false;
    });
    expect(seen).toEqual([0, 1, 2]);
  });

  it('iterates in order when not yet wrapped', () => {
    const ring = new DepthRingBuffer(8, 4);
    for (let i = 0; i < 3; i++) {
      ring.push(i, 4800, makeLevels(1));
    }
    const seen: number[] = [];
    ring.forEachVisible((t) => {
      seen.push(t);
    });
    expect(seen).toEqual([0, 1, 2]);
  });
});

describe('DepthRingBuffer truncation past maxLevels', () => {
  let warnSpy: ReturnType<typeof vi.spyOn>;
  beforeEach(() => {
    warnSpy = vi.spyOn(console, 'warn').mockImplementation(() => {});
  });
  afterEach(() => {
    warnSpy.mockRestore();
  });

  it('truncates to maxLevels and logs once', () => {
    const ring = new DepthRingBuffer(4, 4);
    ring.push(1000, 4800, makeLevels(10));
    ring.forEachVisible((_t, _mid, _base, count) => {
      expect(count).toBe(4);
    });
    expect(warnSpy).toHaveBeenCalledTimes(1);
  });

  it('does not re-log on subsequent truncations', () => {
    const ring = new DepthRingBuffer(4, 4);
    ring.push(1000, 4800, makeLevels(10));
    ring.push(1001, 4800, makeLevels(20));
    ring.push(1002, 4800, makeLevels(5));
    expect(warnSpy).toHaveBeenCalledTimes(1);
  });

  it('does not crash with empty levels', () => {
    const ring = new DepthRingBuffer(4, 4);
    expect(() => ring.push(1000, 4800, [])).not.toThrow();
    ring.forEachVisible((_t, _mid, _base, count) => {
      expect(count).toBe(0);
    });
  });
});

describe('DepthRingBuffer underlying buffer', () => {
  it('exposes a Float32Array sized capacity × stride', () => {
    const ring = new DepthRingBuffer(10, 8);
    expect(ring.data).toBeInstanceOf(Float32Array);
    expect(ring.data.length).toBe(10 * ring.stride);
  });

  it('exposes lengths as a Uint8Array sized capacity', () => {
    const ring = new DepthRingBuffer(10, 8);
    expect(ring.lengths).toBeInstanceOf(Uint8Array);
    expect(ring.lengths.length).toBe(10);
  });

  it('does not allocate new arrays on push', () => {
    const ring = new DepthRingBuffer(100, 8);
    const bufBefore = ring.data.buffer;
    for (let i = 0; i < 50; i++) ring.push(i, 4800, makeLevels(4));
    expect(ring.data.buffer).toBe(bufBefore);
  });
});
