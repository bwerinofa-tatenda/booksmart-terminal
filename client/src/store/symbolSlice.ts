import type { StateCreator } from "zustand";

// ---------------------------------------------------------------------------
// Symbol slice — Phase 5b GC-only scaffold.
//
// The symbol-switcher UI (`SymbolSearch`) is built but resolves only to the
// front-month GC instrument for now. `activeSymbol` is stored so later phases
// (drawings / volume profile) can key their per-symbol state off it. The
// multi-result resolver + multi-symbol streaming are a later sprint.
// ---------------------------------------------------------------------------

/** A tradable instrument the chart can key state off. */
export interface SymbolDescriptor {
  /** Canonical symbol id used everywhere (drawings/VP keys, store, logs). */
  id: string;
  /** Short ticker root (e.g. "GC"). */
  root: string;
  /** Human-readable label shown in the switcher. */
  label: string;
  /** Exchange / venue. */
  exchange: string;
}

/**
 * The single front-month GC instrument the v1 scaffold resolves to. Kept as a
 * frozen constant so every consumer shares one stable reference.
 */
export const GC_FRONT_MONTH: SymbolDescriptor = Object.freeze({
  id: "GC",
  root: "GC",
  label: "Gold Futures (GC)",
  exchange: "COMEX",
});

/** The list the switcher offers — GC-only for now. */
export const AVAILABLE_SYMBOLS: readonly SymbolDescriptor[] = [GC_FRONT_MONTH];

export interface SymbolSlice {
  activeSymbol: SymbolDescriptor;
  setActiveSymbol: (symbol: SymbolDescriptor) => void;
  /**
   * The exact front-month contract id (e.g. "GCQ6") the chart-history backfill
   * resolved `activeSymbol.root` to. Read by the large-trade history hydrate so
   * its `get_large_trades` query targets the same contract the bars came from.
   * Empty until the first `get_bars` reply resolves.
   */
  resolvedInstrument: string;
  setResolvedInstrument: (instrument: string) => void;
}

export const createSymbolSlice: StateCreator<SymbolSlice, [], [], SymbolSlice> = (
  set,
) => ({
  activeSymbol: GC_FRONT_MONTH,
  setActiveSymbol: (symbol) => set({ activeSymbol: symbol }),
  resolvedInstrument: "",
  setResolvedInstrument: (instrument) => set({ resolvedInstrument: instrument }),
});
