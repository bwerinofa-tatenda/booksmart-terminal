/**
 * Shared signal store (§5 P9). The SINGLE source of truth for live/loaded signals,
 * consumed by BOTH the Intel SignalBoard (via the `useSignalStore` hook) AND the
 * chart's pins overlay (P4b — `useOverlayData` reads it imperatively via
 * `.subscribe`/`.getState` to derive `SignalPinLive`s; SIGNAL_CREATED carries no
 * price, so the pin's price comes from this store's `entryPrice`).
 *
 * P9 POPULATES it: `useSignalFeed` runs the `sessions → signals` initial load
 * (`loadInitial`) plus the live SIGNAL_CREATED (`upsertCreated`) / SIGNAL_UPDATED
 * (`applyUpdated`) reducer. Keyed by product so a switch reads a fresh slice.
 */

import { create } from 'zustand';
import type { ProductId } from '../products/registry';

/** Board lifecycle status. `HIT` is P9-only (every target hit); the wire status
 *  defaults to `ACTIVE` (serializers.normalize_signal_full). */
export type SignalStatus = 'ACTIVE' | 'WAITING' | 'HIT' | 'INVALIDATED' | string;

export interface SignalTarget {
  label: string;
  price: number | null;
  hit: boolean;
}

/** The exhaustive `normalize_signal_full` card shape (serializers.py:474-491). */
export interface SignalCard {
  signalId: string;
  instrument: string;
  signalType: string; // LONG / SHORT (raw wire value)
  confidence: string | number | null; // "conviction"
  timestamp: number | null; // epoch seconds
  entryPrice: number | null;
  targets: SignalTarget[];
  stopLoss: number | null;
  status: SignalStatus;
  biasReasoning: string;
  aiProvider: string;
  aiModel: string;
  // P13: the Plan-1 emission telemetry, passed through by `normalize_signal_full` ONLY
  // when present. `hasEmissionDecision` gates the card's "▸ Decision" section (absent →
  // no section → byte-identical). The decision value is kept RAW (parsed at render behind
  // `parseEmissionDecision` guards) so the store stays feature-agnostic.
  hasEmissionDecision: boolean;
  emissionDecision: unknown;
  declaredConfidence: string | null;
  // P15: the Plan-4 placement/MFE-MAE telemetry (`placement_path`), same passthrough. Kept
  // RAW (parsed at render behind `parsePlacementPath` guards → the "Placement" section);
  // absent → no section → byte-identical. MUTABLE (PENDING→ACTIVE→TERMINAL; MFE/MAE grow) so
  // the store's newest-wins-by-signalId reducers (below) carry a refetched/re-created grown
  // snapshot over a stale one — never JSON-equality dedup.
  placementPath: unknown;
  // P7: the episode emission. `episodeEmission` is the routing key for every bias surface,
  // and it is the KEY rather than the status: a status rename must not silently turn a bias
  // mark back into a tradeable signal. The rest is an emission's whole geometry - it has no
  // entry, no targets and no stop, and never grows any.
  episodeEmission: boolean;
  episodeType: string | null;
  confirmingAt: number | null; // epoch seconds; the join key into pattern_episodes
  levelPrice: number | null;
  conviction: number | null;
  convictionThreshold: number | null;
}

/** A live SIGNAL_UPDATED frame / signal_events row, parsed. */
export interface SignalUpdate {
  signalId: string;
  updateType: string;
  targetIndex: number | null;
}

const LIST_CAP = 200; // bound the per-product list (a long session can't leak).

/**
 * Lifecycle reducer (pinned §5 P9). Pure + immutable:
 *   CONFIRMATION                     → status ACTIVE (only from WAITING; a duplicate /
 *                                      reordered frame must not resurrect a terminal card)
 *   INVALIDATION | STOP_HIT | REVERSED → status INVALIDATED (terminal). REVERSED is a real
 *                                      backend update_type: on an opposing emit the
 *                                      orchestrator sets the prior signal status=INVALIDATED
 *                                      and surfaces REVERSED (ai/orchestrator.py
 *                                      _invalidate_opposite_active, Decision 5), so it is
 *                                      terminal for the original direction — mirror that.
 *   TARGET_HIT(index)                → targets[index].hit = true; status = every target hit ? HIT : unchanged
 *   unknown update_type              → ignore + console.warn (returns the signal unchanged)
 */
export function applySignalUpdate(signal: SignalCard, update: SignalUpdate): SignalCard {
  switch (update.updateType) {
    case 'CONFIRMATION':
      return signal.status === 'WAITING' ? { ...signal, status: 'ACTIVE' } : signal;
    case 'INVALIDATION':
    case 'STOP_HIT':
    case 'REVERSED':
      return { ...signal, status: 'INVALIDATED' };
    case 'TARGET_HIT': {
      const idx = update.targetIndex;
      if (idx === null || idx < 0 || idx >= signal.targets.length) return signal;
      const targets = signal.targets.map((t, i) => (i === idx ? { ...t, hit: true } : t));
      const status = targets.length > 0 && targets.every((t) => t.hit) ? 'HIT' : signal.status;
      return { ...signal, targets, status };
    }
    default:
      console.warn(`[signals] unknown update_type "${update.updateType}" — ignored`);
      return signal;
  }
}

/** Every target hit (and there is ≥1) — the operator's "all TPs hit" HIT trigger. */
function allTargetsHit(signal: SignalCard): boolean {
  return signal.targets.length > 0 && signal.targets.every((t) => t.hit);
}

/** The lifecycle status DERIVED for display/bucketing — never mutates the stored wire status
 *  (so a later wire flip stays consistent). INVALIDATED wins; else HIT when the wire says HIT
 *  OR every target is hit (the backend can persist status=ACTIVE after marking all targets
 *  hit); else the wire status is kept. SHARED by the Intel SignalBoard buckets/chips AND the
 *  IntelPage summary (ACTIVE count / LAST OUTCOME) so the board and the strip never disagree. */
export function derivedStatus(signal: SignalCard): SignalStatus {
  if (signal.status === 'INVALIDATED') return 'INVALIDATED';
  if (signal.status === 'HIT' || allTargetsHit(signal)) return 'HIT';
  return signal.status;
}

/** Merge an AUTHORITATIVE reload into `existing` by signalId, newest-first by timestamp.
 *  `loadInitial` is a fresh `get_signal` re-fetch (e.g. after a product-switch-back), so
 *  on an id collision the INCOMING card WINS — the persisted snapshot is authoritative and
 *  must replace a stale in-store card (wrong column / stale live pin otherwise). Existing
 *  cards absent from the reload are kept (union); live `upsertCreated`/`applyUpdated` then
 *  layer their incremental changes on top. */
function mergeById(existing: readonly SignalCard[], incoming: readonly SignalCard[]): SignalCard[] {
  const byId = new Map<string, SignalCard>();
  for (const s of existing) byId.set(s.signalId, s);
  for (const s of incoming) byId.set(s.signalId, s); // incoming (authoritative reload) wins
  return [...byId.values()].sort((a, b) => (b.timestamp ?? 0) - (a.timestamp ?? 0)).slice(0, LIST_CAP);
}

export interface SignalStoreState {
  byProduct: Partial<Record<ProductId, SignalCard[]>>;
  /** Seed a product's list from the `sessions → signals` load (authoritative reload — the
   *  incoming card wins an id collision; see `mergeById`). */
  loadInitial: (product: ProductId, signals: readonly SignalCard[]) => void;
  /** Upsert a live SIGNAL_CREATED (replace-or-prepend by signalId). */
  upsertCreated: (product: ProductId, signal: SignalCard) => void;
  /** Apply a live SIGNAL_UPDATED to the matching stored signal (no-op if absent). */
  applyUpdated: (product: ProductId, update: SignalUpdate) => void;
}

const EMPTY: SignalCard[] = [];

export const useSignalStore = create<SignalStoreState>((set) => ({
  byProduct: {},
  loadInitial: (product, signals) =>
    set((s) => ({
      byProduct: { ...s.byProduct, [product]: mergeById(s.byProduct[product] ?? EMPTY, signals) },
    })),
  upsertCreated: (product, signal) =>
    set((s) => {
      const cur = s.byProduct[product] ?? EMPTY;
      const rest = cur.filter((x) => x.signalId !== signal.signalId);
      const next = [signal, ...rest]
        .sort((a, b) => (b.timestamp ?? 0) - (a.timestamp ?? 0))
        .slice(0, LIST_CAP);
      return { byProduct: { ...s.byProduct, [product]: next } };
    }),
  applyUpdated: (product, update) =>
    set((s) => {
      const cur = s.byProduct[product];
      if (!cur || !cur.some((x) => x.signalId === update.signalId)) return s;
      const next = cur.map((x) => (x.signalId === update.signalId ? applySignalUpdate(x, update) : x));
      return { byProduct: { ...s.byProduct, [product]: next } };
    }),
}));

/** Current signals for a product (read outside React, e.g. the chart overlay). */
export function getSignalsFor(product: ProductId): readonly SignalCard[] {
  return useSignalStore.getState().byProduct[product] ?? EMPTY;
}
