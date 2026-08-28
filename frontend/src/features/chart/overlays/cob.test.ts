import { describe, expect, it } from 'vitest';
import type { CobGear } from '../../../store/overlaySettings';
import { composeCob } from './cob';

const gear = (over: Partial<CobGear> = {}): CobGear => ({ minBlockSize: 0, dedupEpsilonTicks: 3, ...over });

describe('composeCob', () => {
  it('filters blocks below min block size', () => {
    const out = composeCob({
      cobBlocks: [{ price: 2655, size: 100 }],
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
      tickSize: 0.1,
      gear: gear(),
    });
    expect(out).toHaveLength(1);
  });
});
