import { create } from 'zustand';
import type { ProductId } from '../products/registry';

/**
 * S43 restore-staleness mirror: which of a product's event types are currently
 * being served from the server's ON-DISK replay rings rather than from live data,
 * and how old that restore is.
 *
 * The server persists its replay rings and re-seeds them at boot, so after a
 * restart a client is handed a full screen of frames from the last session —
 * byte-identical to live ones apart from the `restored_from` marker the server
 * stamps on at restore time. This store is the only thing standing between that
 * and the operator reading a dead session as the live book.
 *
 * State is per event TYPE, not one global flag, because a restore clears
 * PIECEMEAL: DELTA may still be Friday's while TRADE has already gone live. A type
 * is marked when a frame arrives carrying `restored_from` and unmarked the moment a
 * live frame of that type replaces it (the server overwrites the ring string
 * wholesale, so a live frame simply has no marker).
 *
 * Runtime-only — NOT persisted; staleness is a fact about the CURRENT socket.
 */
export interface StalenessStoreState {
  /**
   * product → eventType → epoch SECONDS the held frame's DATA is as of.
   *
   * Per-frame data time, NOT the state file's save time — see `restoredDataEpoch`
   * (services/ws/protocol.ts). That distinction is what makes this map able to say
   * "DELTA is 11h old but PRICE_TICK is 5 days old"; keyed on the save stamp every
   * type restored in one boot would carry the SAME epoch and the map would be a
   * set with extra steps.
   */
  byProduct: Partial<Record<ProductId, Readonly<Record<string, number>>>>;
  observe: (product: ProductId, eventType: string, restoredFrom: number | null) => void;
  reset: () => void;
}

export const useStalenessStore = create<StalenessStoreState>((set) => ({
  byProduct: {},
  // Called once per DISPATCHED FRAME — i.e. on the TRADE/PRICE_TICK hot path. Both
  // no-change branches return the identical state object, and zustand's `setState`
  // compares with `Object.is` before merging, so a steady live stream costs one
  // property lookup and fires NO listener and NO re-render. Never allocate here
  // except on a genuine transition.
  observe: (product, eventType, restoredFrom) =>
    set((s) => {
      const cur = s.byProduct[product];
      if (restoredFrom === null) {
        if (cur === undefined || !(eventType in cur)) return s; // live → still live
        const next = Object.fromEntries(Object.entries(cur).filter(([k]) => k !== eventType));
        return { byProduct: { ...s.byProduct, [product]: next } };
      }
      if (cur?.[eventType] === restoredFrom) return s; // same restored frame re-served
      return { byProduct: { ...s.byProduct, [product]: { ...cur, [eventType]: restoredFrom } } };
    }),
  reset: () => set({ byProduct: {} }),
}));

/**
 * The OLDEST restore epoch still on a product's screen, or `null` when every type
 * it has seen is live. Oldest — not newest — because the badge answers "how stale
 * is the most out-of-date thing I am looking at?", and a partially-recovered screen
 * must not advertise the age of its freshest survivor.
 */
export function restoredAsOf(
  byProduct: StalenessStoreState['byProduct'],
  product: ProductId,
): number | null {
  const held = byProduct[product];
  if (held === undefined) return null;
  let oldest: number | null = null;
  for (const epoch of Object.values(held)) {
    if (oldest === null || epoch < oldest) oldest = epoch;
  }
  return oldest;
}

export function useRestoredAsOf(product: ProductId): number | null {
  return useStalenessStore((s) => restoredAsOf(s.byProduct, product));
}

/**
 * The full eventType → data-epoch map for a product, or `undefined` when nothing it
 * has seen is restored.
 *
 * The badge needs the breakdown, not just the extreme: with the publish side of S43
 * still unfixed, three types on every route (`PRICE_TICK`, `OPTIONS_LADDER`,
 * `KILLZONE_UPDATE`) have no producer at all, so they restore and are never
 * overwritten — the badge is standing, not transient. A standing warning that names
 * WHICH feeds are dead stays diagnostic; one that just says "stale" becomes chrome
 * the operator learns to look past.
 *
 * Identity is stable across no-op frames (`observe` returns the same state object),
 * so subscribing to it does not re-render on the live hot path.
 */
export function useRestoredTypes(
  product: ProductId,
): Readonly<Record<string, number>> | undefined {
  return useStalenessStore((s) => s.byProduct[product]);
}
