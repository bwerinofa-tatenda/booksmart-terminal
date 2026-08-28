/**
 * useSignalFeed: the initial load and the product scope it writes through.
 *
 * F-B4 of tasks/bias-surface-plan-2026-08-28.md. Measured in production on
 * 2026-08-28: an episode emission is stored under the BARE contract (`GCZ6`) and an
 * AI signal under the exchange-qualified one (`GCZ6:COMEX`), with no overlap. Both
 * reach one board only because this scope keys on the ROOT, and nothing tested that.
 * The Python half of the same dependency is in tests/test_signals_product_scope.py.
 */

import { describe, expect, it } from 'vitest';
import { belongsToProduct } from './useSignalFeed';

describe('the product scope spans both stored instrument forms', () => {
  it('keeps an emission stored under the bare contract', () => {
    expect(belongsToProduct('GCZ6', 'GC')).toBe(true);
  });

  it('keeps an AI signal stored under the exchange-qualified contract', () => {
    expect(belongsToProduct('GCZ6:COMEX', 'GC')).toBe(true);
  });

  it('still excludes a sibling product, so the scope is not vacuous', () => {
    // Without this arm every mutation below passes by admitting everything.
    expect(belongsToProduct('NQU6', 'GC')).toBe(false);
    expect(belongsToProduct('NQU6:CME', 'GC')).toBe(false);
  });

  it('keeps what it cannot scope: a blank instrument, or a load before HELLO', () => {
    expect(belongsToProduct('', 'GC')).toBe(true);
    expect(belongsToProduct('GCZ6', null)).toBe(true);
    // '' rather than null is what App.tsx yields for a product with no root fact.
    expect(belongsToProduct('GCZ6', '')).toBe(true);
  });
});
