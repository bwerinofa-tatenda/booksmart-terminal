import { describe, expect, it } from 'vitest';
import { mergeRingNewest, pushRingUnique, putKeyLevel, type KeyLevelLive, type LiqSample } from './data';

interface Mark {
  ts: number;
  price: number;
  side: 'B' | 'S';
}
const sameMark = (a: Mark, b: Mark) => a.ts === b.ts && a.price === b.price && a.side === b.side;
const tsOf = (m: Mark) => m.ts;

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

describe('mergeRingNewest (overlay hydrate — D-H5 bulk seed)', () => {
  it('merges a batch ascending and keeps newest-last', () => {
    const ring: Mark[] = [{ ts: 5, price: 10, side: 'B' }];
    mergeRingNewest(ring, [{ ts: 2, price: 10, side: 'B' }, { ts: 8, price: 10, side: 'B' }], 50, sameMark, tsOf);
    expect(ring.map((m) => m.ts)).toEqual([2, 5, 8]);
  });

  it('drops an incoming row whose identity already exists (hydrate ∩ live/replay)', () => {
    const ring: Mark[] = [{ ts: 5, price: 10, side: 'B' }];
    mergeRingNewest(ring, [{ ts: 5, price: 10, side: 'B' }, { ts: 6, price: 11, side: 'S' }], 50, sameMark, tsOf);
    expect(ring).toHaveLength(2); // the ts:5 twin was dropped
    expect(ring.map((m) => m.ts)).toEqual([5, 6]);
  });

  it('keeps the NEWEST cap when a >cap window is merged (caps never grow)', () => {
    const ring: Mark[] = [];
    const batch: Mark[] = Array.from({ length: 10 }, (_, i) => ({ ts: i, price: 10, side: 'B' }));
    mergeRingNewest(ring, batch, 3, sameMark, tsOf);
    expect(ring.map((m) => m.ts)).toEqual([7, 8, 9]); // newest 3 survive
  });
});

describe('putKeyLevel \u2014 first-seen tracking (line-extent 2026-07-19)', () => {
  const zone = (price: number): KeyLevelLive => ({ price, role: 'support', persistencePct: 0.5 });

  it('records the earliest ts per key (min-wins) and follows evictions', () => {
    const map = new Map<number, KeyLevelLive>();
    const firstSeen = new Map<number, number>();
    putKeyLevel(map, 2650, zone(2650), firstSeen, 500);
    putKeyLevel(map, 2650, zone(2650), firstSeen, 900); // later re-appearance -> keeps 500
    expect(firstSeen.get(2650)).toBe(500);
    putKeyLevel(map, 2650, zone(2650), firstSeen, 100); // hydrated OLDER row -> min-wins
    expect(firstSeen.get(2650)).toBe(100);
    putKeyLevel(map, 2651, zone(2651), firstSeen, null); // no ts -> no entry
    expect(firstSeen.has(2651)).toBe(false);

    // cap eviction keeps the two maps in lockstep (KEY_LEVEL_CAP = 48).
    for (let i = 0; i < 48; i++) putKeyLevel(map, 3000 + i, zone(3000 + i), firstSeen, 1000 + i);
    expect(map.has(2650)).toBe(false); // evicted (oldest insertion)
    expect(firstSeen.has(2650)).toBe(false); // evicted together
    expect(map.size).toBe(48);
  });
});

describe('putKeyLevel \u2014 sample rings (heatline source, 2026-07-19)', () => {
  const z = (price: number, vol: number | null): KeyLevelLive => ({ price, role: 'support', persistencePct: 0.5, avgVolume: vol });

  it('appends ascending, sorts out-of-order inserts, dedupes per ts, skips vol-less puts', () => {
    const map = new Map<number, KeyLevelLive>();
    const fs = new Map<number, number>();
    const smp = new Map<number, LiqSample[]>();
    putKeyLevel(map, 10, z(10, 5), fs, 100, smp);
    putKeyLevel(map, 10, z(10, 7), fs, 200, smp);
    putKeyLevel(map, 10, z(10, 6), fs, 150, smp); // hydrated older row lands mid-ring
    putKeyLevel(map, 10, z(10, 9), fs, 200, smp); // duplicate ts (hydrate/live twin) ignored
    expect(smp.get(10)?.map((s) => s.ts)).toEqual([100, 150, 200]);
    expect(smp.get(10)?.map((s) => s.vol)).toEqual([5, 6, 7]);
    putKeyLevel(map, 11, z(11, null), fs, 300, smp); // no size -> no sample
    expect(smp.has(11)).toBe(false);
  });

  it('caps each ring at 200 (oldest dropped) and evicts in lockstep with the zone map', () => {
    const map = new Map<number, KeyLevelLive>();
    const fs = new Map<number, number>();
    const smp = new Map<number, LiqSample[]>();
    for (let i = 0; i < 250; i++) putKeyLevel(map, 10, z(10, i), fs, 1000 + i, smp);
    expect(smp.get(10)?.length).toBe(200);
    expect(smp.get(10)?.[0].ts).toBe(1050); // oldest 50 dropped
    for (let i = 0; i < 48; i++) putKeyLevel(map, 5000 + i, z(5000 + i, 1), fs, 9000 + i, smp);
    expect(map.has(10)).toBe(false);
    expect(smp.has(10)).toBe(false); // evicted together
  });
});
