/**
 * App-session cache for `useSpecialistCycles`, keyed `{product}|{window}`.
 *
 * The hook held its result in a local `useState`, and `IntelTabs` navigates with
 * `<Link>` — so every tab switch unmounted the page, threw the cycles away and
 * re-ran four serial history queries behind a "loading specialist cycles…" empty
 * state (operator 2026-07-26, item 10). Hoisting the result out of the component
 * makes a remount stale-while-revalidate: the last good cycles render on the first
 * frame and the refresh happens behind them.
 *
 * NOT persisted. It is a cache of a live query, so it should not outlive the tab —
 * a reload must go to the server rather than paint yesterday's panels.
 *
 * Keyed on the window as well as the product because RANGE mode is a different
 * question: cached LIVE cycles must never satisfy a RANGE mount, or the picker
 * would appear to have been ignored.
 */

import { create } from 'zustand';
import type { SpecialistCycle } from './specialistCycle';

type Status = 'idle' | 'loading' | 'done' | 'error';

export interface SpecialistCyclesResult {
  cycles: readonly SpecialistCycle[];
  status: Status;
  truncated: boolean;
}

export interface SpecialistCacheState {
  entries: Record<string, SpecialistCyclesResult>;
  put: (key: string, value: SpecialistCyclesResult) => void;
  /** Drop everything — tests only; nothing in the app invalidates the cache. */
  clear: () => void;
}

export const useSpecialistCache = create<SpecialistCacheState>((set) => ({
  entries: {},
  put: (key, value) => set((s) => ({ entries: { ...s.entries, [key]: value } })),
  clear: () => set({ entries: {} }),
}));
