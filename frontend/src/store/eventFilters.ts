/**
 * EVENTS tape filter, persisted (B10/B11). Type multi-select · side · MIN SIZE —
 * the state the sticky filter row edits, lifted out of `TapePage`'s `useState` so
 * it survives a reload and a navigate-away-and-back. Store name
 * `bs.eventFilters.v1`; mirrored into the server `ui.v1` blob by `settingsSync`,
 * so it follows the operator across machines like every other setting.
 *
 * PER PRODUCT, deliberately. MIN SIZE is a raw contract count and the products are
 * not comparable on it — one threshold shared across GC/ES/NQ would mean something
 * different on each. Both existing size gears (`largeTradesGear.minPrintSize`,
 * `cobGear.minBlockSize`) are per-product for the same reason.
 *
 * `kinds` persists as an ARRAY, not the `Set` the filter model uses: a `Set` JSON-
 * serialises to `{}`, so a persisted one rehydrates as an empty selection — which
 * matches NO events and would read as "the tape is broken" rather than as a lost
 * setting. `toTapeFilter` rebuilds the `Set` at the consumer.
 */

import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { isObject } from '../lib/guard';
import { TAPE_KINDS, TAPE_KIND_INTRODUCED_AT, type TapeKind } from '../features/orderflow/tapeEvent';
import type { SideFilter, TapeFilter } from '../features/orderflow/tapeFilter';
import { PRODUCTS, type ProductId } from '../products/registry';

const SIDES: readonly SideFilter[] = ['ALL', 'BUY', 'SELL'];

export interface ProductEventFilter {
  /** selected types; an empty array matches nothing (the filter model's rule). */
  kinds: readonly TapeKind[];
  side: SideFilter;
  /** minimum normalized size; `0` = no minimum. */
  minSize: number;
}

/** Every type on, side ALL, no size floor — matches `defaultTapeFilter()`. */
export const EVENT_FILTER_DEFAULTS: ProductEventFilter = {
  kinds: TAPE_KINDS,
  side: 'ALL',
  minSize: 0,
};

/**
 * Coerce a (possibly server-supplied, possibly malformed) partial into a valid
 * `ProductEventFilter`. Same contract as `withOverlayDefaults`: this runs on the
 * D17 server blob, so junk must not reach the tape.
 *
 * An empty `kinds` array is PRESERVED — it is a legitimate selection the operator
 * can make in the UI, and the chips render it visibly unselected. Only a `kinds`
 * that is not an array at all falls back to the default set.
 */
export function withEventFilterDefaults(partial?: Partial<ProductEventFilter>): ProductEventFilter {
  const d = EVENT_FILTER_DEFAULTS;
  if (!partial) return { ...d };
  const raw = partial.kinds;
  const kinds = Array.isArray(raw)
    ? TAPE_KINDS.filter((k) => raw.includes(k)) // allowlist + dedup + stable order
    : d.kinds;
  const minSize = partial.minSize;
  return {
    kinds,
    side: SIDES.includes(partial.side as SideFilter) ? (partial.side as SideFilter) : d.side,
    minSize: typeof minSize === 'number' && Number.isFinite(minSize) && minSize >= 0 ? minSize : d.minSize,
  };
}

/** Store shape → the `Set`-based model `applyTapeFilter` consumes. */
export function toTapeFilter(f: ProductEventFilter): TapeFilter {
  return { kinds: new Set(f.kinds), side: f.side, minSize: f.minSize };
}

export interface EventFiltersState {
  byProduct: Record<ProductId, ProductEventFilter>;
  get: (product: ProductId) => ProductEventFilter;
  set: (product: ProductId, patch: Partial<ProductEventFilter>) => void;
}

function freshByProduct(): Record<ProductId, ProductEventFilter> {
  const out = {} as Record<ProductId, ProductEventFilter>;
  for (const p of PRODUCTS) out[p.id] = { ...EVENT_FILTER_DEFAULTS };
  return out;
}

/** Current persist version. Bumped whenever a migration below needs to fire. */
export const EVENT_FILTERS_VERSION = 2;

/**
 * Map every persisted product through the coercion; a shapeless blob → defaults.
 *
 * `version` is the version the blob was WRITTEN at, and it is load-bearing rather
 * than bookkeeping. `withEventFilterDefaults` allowlists the stored array against
 * `TAPE_KINDS`, so a kind added after that blob was written cannot appear in it,
 * and an absent kind is otherwise indistinguishable from one the operator turned
 * off. Reading it as "off" ships the new kind dark for every existing operator,
 * with the feature looking deployed and the tape simply not showing it.
 *
 * An EMPTY selection is exempt and stays empty. That is the one case where absent
 * really does mean "show me nothing", it is a choice the chips render visibly, and
 * unioning a kind into it would resurrect a selection the operator had cleared.
 */
export function migrateEventFilters(
  persisted: unknown,
  version: number = EVENT_FILTERS_VERSION,
): Pick<EventFiltersState, 'byProduct'> {
  if (!isObject(persisted) || !isObject(persisted.byProduct)) return { byProduct: freshByProduct() };
  const bp = persisted.byProduct;
  const out = {} as Record<ProductId, ProductEventFilter>;
  for (const p of PRODUCTS) {
    out[p.id] = migrateProductEventFilter(bp[p.id] as Partial<ProductEventFilter>, version);
  }
  return { byProduct: out };
}

/**
 * The version-aware read of ONE product's stored filter, which is the whole of
 * what the migration above does per product.
 *
 * Exported because the persisted store is not the only copy of this slice: the
 * same selection travels in the `ui.v1` server blob, and `settingsSync.applyBlob`
 * runs AFTER hydrate with the server winning. A blob read through the plain
 * coercion therefore overwrites the migrated store with the unmigrated selection,
 * and the debounced push writes that back to localStorage at the current version,
 * so the migration is spent without ever having fired. Both readers must apply
 * the same rule, keyed on the version the copy in front of them was written at.
 */
export function migrateProductEventFilter(
  stored: Partial<ProductEventFilter> | undefined,
  version: number = EVENT_FILTERS_VERSION,
): ProductEventFilter {
  const filter = withEventFilterDefaults(stored);
  if (filter.kinds.length === 0) return filter;
  const chosen = new Set(filter.kinds);
  // Per kind, not per version boundary: a kind is unioned back in exactly when it
  // was introduced AFTER the blob in front of us was written. A kind absent from
  // the map predates the store, so `?? 1` never unions it. `TAPE_KINDS.filter`
  // keeps the canonical order, which the chips render in.
  return {
    ...filter,
    kinds: TAPE_KINDS.filter((k) => chosen.has(k) || (TAPE_KIND_INTRODUCED_AT[k] ?? 1) > version),
  };
}

export const useEventFiltersStore = create<EventFiltersState>()(
  persist(
    (set, get) => ({
      byProduct: freshByProduct(),
      get: (product) => get().byProduct[product] ?? EVENT_FILTER_DEFAULTS,
      set: (product, patch) =>
        set((s) => ({
          byProduct: {
            ...s.byProduct,
            [product]: { ...(s.byProduct[product] ?? EVENT_FILTER_DEFAULTS), ...patch },
          },
        })),
    }),
    {
      name: 'bs.eventFilters.v1',
      version: EVENT_FILTERS_VERSION,
      // The version argument is load-bearing and must be passed through: the v1
      // form dropped it, which is what made a kind added later indistinguishable
      // from one the operator had turned off.
      migrate: (persisted, version) => migrateEventFilters(persisted, version) as EventFiltersState,
    },
  ),
);
