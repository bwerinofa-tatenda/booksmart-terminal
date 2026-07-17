import { create } from 'zustand';
import type { ConnectionSnapshot } from '../services/datasource/DataSource';
import { idleSnapshot } from '../services/datasource/DataSource';
import type { ProductId } from '../products/registry';

/**
 * React-facing mirror of per-product connection state (StatusDot / diagnostics,
 * P3). Runtime-only — NOT persisted (live socket state is meaningless to
 * restore); every mutation flows through the ConnectionManager.
 */
export interface ConnectionStoreState {
  byProduct: Partial<Record<ProductId, ConnectionSnapshot>>;
  setSnapshot: (product: ProductId, snapshot: ConnectionSnapshot) => void;
  reset: () => void;
}

export const useConnectionStore = create<ConnectionStoreState>((set) => ({
  byProduct: {},
  setSnapshot: (product, snapshot) =>
    set((s) => ({ byProduct: { ...s.byProduct, [product]: snapshot } })),
  reset: () => set({ byProduct: {} }),
}));

/** Non-hook read for imperative callers (DataSource.connectionState fallback).
 *  @public — forward-looking imperative-read API (not yet wired). */
export function snapshotOf(product: ProductId): ConnectionSnapshot {
  return useConnectionStore.getState().byProduct[product] ?? idleSnapshot();
}
