import { describe, expect, it } from 'vitest';

import type { Coverage } from './fetchPolicy';
import { needsRefetch } from './fetchPolicy';

/**
 * Staged red: the module ships answering only "nothing is loaded yet", so every arm
 * that expects a refetch fails on the answer rather than on an import.
 *
 * Each fixture is chosen so that exactly ONE clause can fire, and each has a control a
 * period, a pixel or a millisecond the other side of the boundary. A wider request
 * would trip the right-edge clause and prove nothing about the one under test.
 */

const COV: Coverage = { fromMs: 0, toMs: 1_000_000, periodMs: 1_000, spanMs: 1_000_000 };

describe('needsRefetch', () => {
  it('fetches when nothing is loaded', () => {
    expect(needsRefetch(null, { fromMs: 0, toMs: 1_000_000 })).toBe(true);
  });

  it('fetches when the left edge is past one period outside coverage', () => {
    expect(needsRefetch(COV, { fromMs: -1_001, toMs: 1_000_000 })).toBe(true);
  });

  it('holds when the left edge is within one period', () => {
    expect(needsRefetch(COV, { fromMs: -1_000, toMs: 1_000_000 })).toBe(false);
  });

  it('fetches when the right edge is past one period outside coverage', () => {
    expect(needsRefetch(COV, { fromMs: 0, toMs: 1_001_001 })).toBe(true);
  });

  it('holds when the right edge is within one period', () => {
    expect(needsRefetch(COV, { fromMs: 0, toMs: 1_001_000 })).toBe(false);
  });

  // The zoom fixtures sit inside a 2,000,000 ms coverage so only the span clause can fire.
  const WIDE: Coverage = { fromMs: 0, toMs: 2_000_000, periodMs: 1_000, spanMs: 2_000_000 };

  it('fetches when the span changed by more than a quarter', () => {
    expect(needsRefetch(WIDE, { fromMs: 500_000, toMs: 1_499_999 })).toBe(true);
  });

  it('holds at exactly a quarter of the span', () => {
    expect(needsRefetch(WIDE, { fromMs: 250_000, toMs: 1_750_000 })).toBe(false);
  });

  // 0.9 * RING_CAPACITY(2400) * 1,000 ms = 2,160,000 ms of ring headroom.
  const DEEP: Coverage = { fromMs: 0, toMs: 2_200_000, periodMs: 1_000, spanMs: 2_200_000 };

  it('fetches when the window would outrun the ring', () => {
    expect(needsRefetch(DEEP, { fromMs: 0, toMs: 2_160_001 })).toBe(true);
  });

  it('holds at exactly the ring headroom', () => {
    expect(needsRefetch(DEEP, { fromMs: 0, toMs: 2_160_000 })).toBe(false);
  });

  it('holds on the window it just fetched, however deep', () => {
    // The headroom clause reads a request in absolute time against the ring at
    // the CURRENT period, so a deep window answers true for a request that has
    // already been served: the reply cannot move it, and the frame clock asks
    // again 250 ms later, forever.
    const served: Coverage = { fromMs: 0, toMs: 2_300_000, periodMs: 1_000, spanMs: 2_300_000 };
    expect(needsRefetch(served, { fromMs: 0, toMs: 2_300_000 })).toBe(false);
  });
});
