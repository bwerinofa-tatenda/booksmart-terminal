import { create } from 'zustand';
import type { ProductId } from '../products/registry';

/**
 * #144 — the backend floor under each numeric overlay filter, as OBSERVED on the wire.
 *
 * `largeTradesGear.minPrintSize` and `cobGear.minBlockSize` both filter a quantity the
 * backend has already floored: a large-trade mark only exists at
 * `volume >= large_trades.threshold_contracts` and a COB block only at
 * `size >= block_min_size` (`cob.py:108`). So every value below that floor is a silent
 * no-op, and the floor differs by up to 100x per product — GC 20 / ES 25 / NQ 15 for
 * prints (ES was 100 when this was written; D162 moved it to notional parity), GC 20 /
 * ES 2000 / NQ 50 for blocks. With nothing on screen saying so, a
 * plausible small number reads as "the filter is broken".
 *
 * OBSERVED, never hardcoded. The values above are live config and #145 may move them;
 * a frontend copy would go stale silently and re-create this defect pointing the other
 * way. Large-trade marks carry their own `threshold` on the wire (`serializers.py:641`,
 * `history_api.py:310`), so the floor is read off the data that the filter acts on.
 *
 * Runtime-only — NOT persisted. A floor is a fact about the CURRENT backend config, and
 * a persisted one would survive the deploy that changed it.
 */

/** Which filter a floor belongs to. */
export type FloorKey = 'largeTrades' | 'cobBlock';

export interface OverlayFloorsState {
  byProduct: Partial<Record<ProductId, Readonly<Partial<Record<FloorKey, number>>>>>;
  observe: (product: ProductId, key: FloorKey, floor: number) => void;
  reset: () => void;
}

export const useOverlayFloorsStore = create<OverlayFloorsState>((set) => ({
  byProduct: {},
  // Called from the overlay parse path — i.e. once per large-trade frame. The
  // no-change branch returns the IDENTICAL state object, which zustand compares with
  // `Object.is` before merging, so a steady stream fires no listener and no re-render.
  // Never allocate here except on a genuine change (`staleness.ts` sets the pattern).
  observe: (product, key, floor) =>
    set((s) => {
      if (!Number.isFinite(floor) || floor <= 0) return s;
      if (s.byProduct[product]?.[key] === floor) return s;
      return { byProduct: { ...s.byProduct, [product]: { ...s.byProduct[product], [key]: floor } } };
    }),
  reset: () => set({ byProduct: {} }),
}));

/** The observed floors for a product, or `undefined` before any frame has carried one. */
export function useOverlayFloors(
  product: ProductId,
): Readonly<Partial<Record<FloorKey, number>>> | undefined {
  return useOverlayFloorsStore((s) => s.byProduct[product]);
}

/**
 * Whether `value` is set but cannot exclude anything, because the backend already
 * floors the quantity at `floor`.
 *
 * `0` is the OFF sentinel for both gears and is never "inert" — reporting the default
 * as broken would be noise on every fresh profile. A value AT the floor is also not
 * inert: `>= floor` is exactly the backend's own boundary, so it is the first value
 * that expresses "everything the backend emits", which is a real (if total) selection.
 */
export function isInertFloor(value: number, floor: number | undefined): boolean {
  if (floor === undefined || !Number.isFinite(floor)) return false;
  return value > 0 && value < floor;
}
