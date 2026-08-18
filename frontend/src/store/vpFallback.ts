import { create } from 'zustand';
import type { ProductId } from '../products/registry';

/**
 * D265 — whether the volume profile on screen is the lookback window the trader asked
 * for, or the session profile substituted for it.
 *
 * `resolveVp` recomputes the profile client-side over the requested window, and when that
 * window holds no loaded bars there is nothing to compute from, so the session profile is
 * shown instead. The prices are then real prices measured over a different window, which
 * is exactly the state a trader cannot see from the pane: POC, VAH and VAL look the same
 * whichever window produced them.
 *
 * It used to be said on the levels, as a ` · SESSION` suffix on their labels (round-3
 * FIX 4). Operator ruling 4 of 2026-08-18 withdrew that, and the fact belongs at the
 * lookback control anyway: the control is what was asked for and what the trader can act
 * on, while the three prices are the same three prices either way.
 *
 * Runtime-only — NOT persisted, on the same reasoning as `overlayFloors`. This is a fact
 * about the bars loaded right now: an empty 4H window at 03:00 has bars by 09:30, and a
 * persisted notice would outlive the fact it reports and be worse than no notice at all.
 */

export interface VpFallbackState {
  byProduct: Partial<Record<ProductId, boolean>>;
  observe: (product: ProductId, fellBack: boolean) => void;
  reset: () => void;
}

export const useVpFallbackStore = create<VpFallbackState>((set) => ({
  byProduct: {},
  // Called wherever `resolveVp` runs, which is every composition, so the no-change branch
  // returns the IDENTICAL state object; zustand compares with `Object.is` before merging,
  // so a steady stream fires no listener and no re-render. Never allocate here except on a
  // genuine change (`overlayFloors.ts` and `staleness.ts` set the pattern).
  observe: (product, fellBack) =>
    set((s) => {
      if (s.byProduct[product] === fellBack) return s;
      return { byProduct: { ...s.byProduct, [product]: fellBack } };
    }),
  reset: () => set({ byProduct: {} }),
}));

/** Whether this product's profile is a substituted session profile. False before any
 *  composition has run, which is the same answer the pane is giving at that point. */
export function useVpFellBack(product: ProductId): boolean {
  return useVpFallbackStore((s) => s.byProduct[product] ?? false);
}
