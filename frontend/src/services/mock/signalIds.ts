/**
 * Deterministic per-product signal identity, shared by the mock `list_signal_sessions`
 * / `list_signals` / `get_signal` handlers AND the `signal_events` history domain — so
 * a loaded signal's per-signal timeline actually MATCHES (the real backend keys both on
 * the same persisted signal_id; the mock generators would otherwise never intersect).
 */

import type { ProductId } from '../../products/registry';

/** The deterministic "current" session group per product (newest in list_signal_sessions). */
export function mockSessionKey(product: ProductId): string {
  return `${product.toUpperCase()}0001NY`;
}

/** signal_code / signal_id for the i-th signal of the current session (0-based). */
export function mockSignalCode(product: ProductId, i: number): string {
  return `${mockSessionKey(product)}${i + 1}`;
}

/** Signals in the current session (bounds the get_signal fan-out + the events pool). */
export const MOCK_SIGNAL_COUNT = 8;
