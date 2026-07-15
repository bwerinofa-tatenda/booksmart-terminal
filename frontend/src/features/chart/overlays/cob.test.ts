import { describe, expect, it } from 'vitest';
import type { CobGear } from '../../../store/overlaySettings';
import { composeCob } from './cob';

const gear = (over: Partial<CobGear> = {}): CobGear => ({ minBlockSize: 0, dedupEpsilonTicks: 3, ...over });

describe('composeCob', () => {
  it('skips blocks that merged into a key level (D9), renders the rest', () => {
    const out = composeCob({
      cobBlocks: [
        { price: 2650, size: 640 },
        { price: 2655, size: 100 },
      ],
      mergedCobPrices: new Set([2650]),
      tickSize: 0.1,
      gear: gear(),
    });
    expect(out).toHaveLength(1);
    expect(out[0]).toEqual({ px: 2655, size: 100, d: 'RESTING 100' });
  });

  it('filters blocks below min block size', () => {
    const out = composeCob({
      cobBlocks: [{ price: 2655, size: 100 }],
      mergedCobPrices: new Set(),
      tickSize: 0.1,
      gear: gear({ minBlockSize: 200 }),
    });
    expect(out).toHaveLength(0);
  });

  it('one block per tick price (dedup)', () => {
    const out = composeCob({
      cobBlocks: [
        { price: 2655.0, size: 100 },
        { price: 2655.03, size: 90 },
      ],
      mergedCobPrices: new Set(),
      tickSize: 0.1,
      gear: gear(),
    });
    expect(out).toHaveLength(1);
  });
});
