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

const BUDGET = 1_000;
const COV: Coverage = {
  fromMs: 0,
  toMs: 1_000_000,
  periodMs: 1_000,
  spanMs: 1_000_000,
  maxColumns: BUDGET,
};

describe('needsRefetch', () => {
  it('fetches when nothing is loaded', () => {
    expect(needsRefetch(null, { fromMs: 0, toMs: 1_000_000, maxColumns: BUDGET })).toBe(true);
  });

  it('fetches when the left edge is past one period outside coverage', () => {
    expect(needsRefetch(COV, { fromMs: -1_001, toMs: 1_000_000, maxColumns: BUDGET })).toBe(true);
  });

  it('holds when the left edge is within one period', () => {
    expect(needsRefetch(COV, { fromMs: -1_000, toMs: 1_000_000, maxColumns: BUDGET })).toBe(false);
  });

  it('fetches when the right edge is past one period outside coverage', () => {
    expect(needsRefetch(COV, { fromMs: 0, toMs: 1_001_001, maxColumns: BUDGET })).toBe(true);
  });

  it('holds when the right edge is within one period', () => {
    expect(needsRefetch(COV, { fromMs: 0, toMs: 1_001_000, maxColumns: BUDGET })).toBe(false);
  });

  // The zoom fixtures sit inside a 2,000,000 ms coverage so only the span clause can fire.
  const WIDE: Coverage = {
    fromMs: 0,
    toMs: 2_000_000,
    periodMs: 1_000,
    spanMs: 2_000_000,
    maxColumns: BUDGET,
  };

  it('fetches when the span changed by more than a quarter', () => {
    expect(needsRefetch(WIDE, { fromMs: 500_000, toMs: 1_499_999, maxColumns: BUDGET })).toBe(true);
  });

  it('holds at exactly a quarter of the span', () => {
    expect(needsRefetch(WIDE, { fromMs: 250_000, toMs: 1_750_000, maxColumns: BUDGET })).toBe(false);
  });

  // Set E item E1. The same window on a plot four times wider is the same
  // coverage and the same span, so every clause above holds and the pane keeps
  // a grid it now has the pixels to beat. The budget is the client's only
  // lever on the tier, so growth in it is its own reason to ask again.
  it('fetches when the budget grew by more than half', () => {
    const covered = { fromMs: 0, toMs: 1_000_000 };
    expect(needsRefetch(COV, { ...covered, maxColumns: BUDGET * 1.5 + 1 })).toBe(true);
  });

  it('holds at exactly half again the budget', () => {
    const covered = { fromMs: 0, toMs: 1_000_000 };
    expect(needsRefetch(COV, { ...covered, maxColumns: BUDGET * 1.5 })).toBe(false);
  });

  it('holds on a budget that shrank', () => {
    // The one-sided half, and the arm that stops a resize the other way
    // costing a request: a narrower plot is already being served a finer grid
    // than it can draw.
    const covered = { fromMs: 0, toMs: 1_000_000 };
    expect(needsRefetch(COV, { ...covered, maxColumns: BUDGET / 4 })).toBe(false);
  });

  it('holds on the window it just fetched, however deep', () => {
    // There is no ring-headroom clause any more, and this arm is what stops one
    // coming back. It read a request in absolute time against the ring at the
    // current period, so a deep window stayed true for a request already served,
    // which the reply could not move: the frame clock asked again, forever.
    // What the ring can no longer hold now reaches the left-edge clause instead,
    // because coverage is derived from the ring after every ingest.
    const served: Coverage = {
      fromMs: 0,
      toMs: 2_300_000,
      periodMs: 1_000,
      spanMs: 2_300_000,
      maxColumns: BUDGET,
    };
    expect(needsRefetch(served, { fromMs: 0, toMs: 2_300_000, maxColumns: BUDGET })).toBe(false);
  });
});
