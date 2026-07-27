/**
 * Chart drawings, persisted (docs/chart-drawing-tools-spec.md, ruled 2026-07-27).
 * Store name `bs.drawings.v1`; mirrored to the server under its OWN settings key
 * `drawings.v1` — deliberately NOT folded into the `ui.v1` blob (§4). Drawings are
 * the only setting that grows without bound with use, and a shared blob would put
 * the thing that can overflow on the same byte budget as every preference the
 * operator has ever set.
 *
 * PER PRODUCT, NOT per timeframe (§4). A price level on GC is meaningless on NQ;
 * but a support line drawn on 15M is the same line on 1H — the operator drew a
 * level, not a 15M level, which is also why anchors are time-based (§3).
 *
 * Anchors are `(ts, price)` in DATA space, never pixels and never bar index: the
 * y range is recomputed every draw, the bar-index space is re-based by history
 * prepends, and a timeframe change re-buckets the buffer. Only a data-space anchor
 * survives all three.
 */

import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { isObject } from '../lib/guard';
import { PRODUCTS, type ProductId } from '../products/registry';

/** §0 scope: a full-width price line, a full-height time line, a two-point segment. */
export type DrawingKind = 'hline' | 'vline' | 'trend';

const KINDS: readonly DrawingKind[] = ['hline', 'vline', 'trend'];

/** A point in data space. `ts` is epoch SECONDS, matching the bar `t` unit. */
export interface Anchor {
  ts: number;
  px: number;
}

export interface Drawing {
  id: string;
  kind: DrawingKind;
  /** `hline` reads `px` only, `vline` reads `ts` only, `trend` reads both ends. */
  a: Anchor;
  /** `trend` only — a segment with one end is not drawable and is dropped. */
  b?: Anchor;
}

/**
 * §4 ruling 4B. The API rejects any single settings value over 65,536 bytes
 * (`_SETTINGS_VALUE_MAX_BYTES`), a drawing serialises to ~110 bytes, so 150 × 3
 * products ≈ 49.5 KB — the only occupant of that budget now that drawings have
 * their own key. Enforced HERE, client-side, because `SettingsSync.push()`
 * swallows rejections: an over-cap blob would otherwise stop syncing silently and
 * permanently while local drawings kept working.
 */
export const DRAWINGS_MAX_PER_PRODUCT = 150;

function coerceAnchor(raw: unknown): Anchor | null {
  if (!isObject(raw)) return null;
  const { ts, px } = raw as { ts?: unknown; px?: unknown };
  if (typeof ts !== 'number' || !Number.isFinite(ts)) return null;
  if (typeof px !== 'number' || !Number.isFinite(px)) return null;
  return { ts, px };
}

/** Coerce one (possibly server-supplied, possibly malformed) entry; `null` = drop it. */
export function coerceDrawing(raw: unknown): Drawing | null {
  if (!isObject(raw)) return null;
  const { id, kind } = raw as { id?: unknown; kind?: unknown };
  if (typeof id !== 'string' || id === '') return null;
  if (!KINDS.includes(kind as DrawingKind)) return null;
  const a = coerceAnchor(raw.a);
  if (!a) return null;
  const b = coerceAnchor(raw.b);
  if (kind === 'trend') return b ? { id, kind, a, b } : null;
  return { id, kind: kind as DrawingKind, a };
}

/**
 * Coerce one product's list. Same contract as `withEventFilterDefaults`: this runs
 * on the server blob, so junk must not reach the canvas. Malformed entries are
 * dropped individually rather than failing the list, duplicate ids are dropped
 * (they would make selection ambiguous), and an over-cap list truncates.
 */
export function coerceDrawings(raw: unknown): Drawing[] {
  if (!Array.isArray(raw)) return [];
  const out: Drawing[] = [];
  const seen = new Set<string>();
  for (const item of raw) {
    if (out.length >= DRAWINGS_MAX_PER_PRODUCT) break;
    const d = coerceDrawing(item);
    if (!d || seen.has(d.id)) continue;
    seen.add(d.id);
    out.push(d);
  }
  return out;
}

export interface DrawingsState {
  byProduct: Record<ProductId, Drawing[]>;
  get: (product: ProductId) => Drawing[];
  /** `false` = at the cap and nothing was added; the caller toasts. Never evicts. */
  add: (product: ProductId, draft: Omit<Drawing, 'id'>) => boolean;
  /** Drag. Moves one or both anchors; a stale id is a no-op. */
  move: (product: ProductId, id: string, patch: { a?: Anchor; b?: Anchor }) => void;
  remove: (product: ProductId, id: string) => void;
  clear: (product: ProductId) => void;
}

function freshByProduct(): Record<ProductId, Drawing[]> {
  const out = {} as Record<ProductId, Drawing[]>;
  for (const p of PRODUCTS) out[p.id] = [];
  return out;
}

function newId(): string {
  return Math.random().toString(36).slice(2, 10);
}

/** Map every persisted product through the coercion; a shapeless blob → empty. */
export function migrateDrawings(persisted: unknown): Pick<DrawingsState, 'byProduct'> {
  if (!isObject(persisted) || !isObject(persisted.byProduct)) return { byProduct: freshByProduct() };
  const bp = persisted.byProduct;
  const out = {} as Record<ProductId, Drawing[]>;
  for (const p of PRODUCTS) out[p.id] = coerceDrawings(bp[p.id]);
  return { byProduct: out };
}

export const useDrawingsStore = create<DrawingsState>()(
  persist(
    (set, get) => ({
      byProduct: freshByProduct(),
      get: (product) => get().byProduct[product] ?? [],
      add: (product, draft) => {
        const cur = get().byProduct[product] ?? [];
        if (cur.length >= DRAWINGS_MAX_PER_PRODUCT) return false;
        const next = { ...draft, id: newId() } as Drawing;
        set((s) => ({ byProduct: { ...s.byProduct, [product]: [...cur, next] } }));
        return true;
      },
      move: (product, id, patch) =>
        set((s) => {
          const cur = s.byProduct[product] ?? [];
          if (!cur.some((d) => d.id === id)) return s;
          return {
            byProduct: {
              ...s.byProduct,
              [product]: cur.map((d) => (d.id === id ? { ...d, ...patch } : d)),
            },
          };
        }),
      remove: (product, id) =>
        set((s) => ({
          byProduct: {
            ...s.byProduct,
            [product]: (s.byProduct[product] ?? []).filter((d) => d.id !== id),
          },
        })),
      clear: (product) => set((s) => ({ byProduct: { ...s.byProduct, [product]: [] } })),
    }),
    {
      name: 'bs.drawings.v1',
      version: 1,
      migrate: (persisted) => migrateDrawings(persisted) as DrawingsState,
    },
  ),
);
