import { describe, expect, it } from 'vitest';
import { pushRingUnique } from './data';

interface Mark {
  ts: number;
  price: number;
  side: 'B' | 'S';
}
const sameMark = (a: Mark, b: Mark) => a.ts === b.ts && a.price === b.price && a.side === b.side;

describe('pushRingUnique (§0 dedup — reconnect replay idempotency)', () => {
  it('inserts a new item and returns true', () => {
    const ring: Mark[] = [];
    expect(pushRingUnique(ring, { ts: 1, price: 10, side: 'B' }, 50, sameMark)).toBe(true);
    expect(ring).toHaveLength(1);
  });

  it('skips a duplicate already present (returns false, no double insert)', () => {
    const ring: Mark[] = [{ ts: 1, price: 10, side: 'B' }];
    // simulate a reconnect ring-buffer replay of the SAME event
    expect(pushRingUnique(ring, { ts: 1, price: 10, side: 'B' }, 50, sameMark)).toBe(false);
    expect(ring).toHaveLength(1);
  });

  it('distinguishes by the composite identity (ts+price+side)', () => {
    const ring: Mark[] = [{ ts: 1, price: 10, side: 'B' }];
    expect(pushRingUnique(ring, { ts: 1, price: 10, side: 'S' }, 50, sameMark)).toBe(true); // diff side
    expect(pushRingUnique(ring, { ts: 2, price: 10, side: 'B' }, 50, sameMark)).toBe(true); // diff ts
    expect(ring).toHaveLength(3);
  });

  it('evicts oldest when the cap is exceeded', () => {
    const ring: Mark[] = [];
    for (let i = 0; i < 5; i++) pushRingUnique(ring, { ts: i, price: 10, side: 'B' }, 3, sameMark);
    expect(ring.map((m) => m.ts)).toEqual([2, 3, 4]); // newest-last, cap 3
  });
});
