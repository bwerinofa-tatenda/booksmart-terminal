import type { StateCreator } from "zustand";
import type {
  MarketBrief,
  SignalModel,
  SignalUpdated,
} from "@/types/events";

// ---------------------------------------------------------------------------
// History slice — canonical store for Briefs + Signals across the Labs.
//
// Both Labs hydrate from the WS history actions (list_briefs / list_signals →
// get_signal) AND subscribe to live frames (MARKET_BRIEF / SIGNAL_CREATED /
// SIGNAL_UPDATED). This slice merges the two into one newest-first list per
// entity, de-duplicated on a stable key (briefId / signal_id), and applies the
// SIGNAL_UPDATED lifecycle to the canonical signal model.
// ---------------------------------------------------------------------------

// ── Generic merge helpers ────────────────────────────────────────────────────

/** Epoch ms for a timestamp string, or 0 when unparseable (sorts oldest). */
function tsMillis(timestamp: string | null | undefined): number {
  if (!timestamp) return 0;
  const ms = Date.parse(timestamp);
  return Number.isNaN(ms) ? 0 : ms;
}

/**
 * Merge two lists of items, de-duplicating on `keyOf` (incoming wins so a live
 * frame can refresh an existing history row) and sorting newest-first by
 * `timeOf`. Items with no key are kept as-is (can't dedupe them).
 */
function mergeNewestFirst<T>(
  existing: readonly T[],
  incoming: readonly T[],
  keyOf: (item: T) => string | number | null | undefined,
  timeOf: (item: T) => number,
): T[] {
  const byKey = new Map<string | number, T>();
  const unkeyed: T[] = [];

  for (const item of [...existing, ...incoming]) {
    const key = keyOf(item);
    if (key == null) {
      unkeyed.push(item);
    } else {
      // Later writes win — incoming is appended after existing above.
      byKey.set(key, item);
    }
  }

  return [...byKey.values(), ...unkeyed].sort((a, b) => timeOf(b) - timeOf(a));
}

// ── Signal reducer ───────────────────────────────────────────────────────────

/**
 * Apply a SIGNAL_UPDATED frame to the canonical signal model:
 *   - STOP_HIT             → status "INVALIDATED"
 *   - TARGET_HIT(index)    → targets[index].hit = true
 *   - INVALIDATION         → status "INVALIDATED"
 *   - CONFIRMATION         → status "ACTIVE"
 * Returns a NEW signal object (immutable update); unknown ids are left to the
 * caller (this only operates on a single matched signal).
 */
export function applySignalUpdate(
  signal: SignalModel,
  update: SignalUpdated,
): SignalModel {
  switch (update.update_type) {
    case "STOP_HIT":
    case "INVALIDATION":
      return { ...signal, status: "INVALIDATED" };
    case "CONFIRMATION":
      return { ...signal, status: "ACTIVE" };
    case "TARGET_HIT": {
      if (update.target_index == null) return signal;
      const idx = update.target_index;
      if (idx < 0 || idx >= signal.targets.length) return signal;
      const targets = signal.targets.map((t, i) =>
        i === idx ? { ...t, hit: true } : t,
      );
      return { ...signal, targets };
    }
    default:
      return signal;
  }
}

// ── Slice ────────────────────────────────────────────────────────────────────

export interface HistorySlice {
  briefs: MarketBrief[];
  signals: SignalModel[];

  /** Merge a batch of history briefs (dedupe on briefId, newest-first). */
  mergeBriefs: (incoming: MarketBrief[]) => void;
  /** Merge a single live brief frame. */
  addBrief: (brief: MarketBrief) => void;

  /** Merge a batch of history/full signals (dedupe on signal_id). */
  mergeSignals: (incoming: SignalModel[]) => void;
  /** Merge a single live SIGNAL_CREATED frame. */
  addSignal: (signal: SignalModel) => void;
  /** Apply a SIGNAL_UPDATED lifecycle event to the matching signal. */
  applySignalUpdated: (update: SignalUpdated) => void;
}

const briefTime = (b: MarketBrief) => tsMillis(b.timestamp);
const briefKey = (b: MarketBrief) => b.briefId ?? null;
const signalTime = (s: SignalModel) => tsMillis(s.timestamp);
const signalKey = (s: SignalModel) => s.signal_id ?? null;

export const createHistorySlice: StateCreator<
  HistorySlice,
  [],
  [],
  HistorySlice
> = (set) => ({
  briefs: [],
  signals: [],

  mergeBriefs: (incoming) =>
    set((state) => ({
      briefs: mergeNewestFirst(state.briefs, incoming, briefKey, briefTime),
    })),

  addBrief: (brief) =>
    set((state) => ({
      briefs: mergeNewestFirst(state.briefs, [brief], briefKey, briefTime),
    })),

  mergeSignals: (incoming) =>
    set((state) => ({
      signals: mergeNewestFirst(state.signals, incoming, signalKey, signalTime),
    })),

  addSignal: (signal) =>
    set((state) => ({
      signals: mergeNewestFirst(state.signals, [signal], signalKey, signalTime),
    })),

  applySignalUpdated: (update) =>
    set((state) => {
      let changed = false;
      const signals = state.signals.map((s) => {
        if (s.signal_id !== update.signal_id) return s;
        changed = true;
        return applySignalUpdate(s, update);
      });
      return changed ? { signals } : state;
    }),
});
