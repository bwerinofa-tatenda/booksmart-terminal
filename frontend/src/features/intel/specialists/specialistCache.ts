/**
 * App-session cache for `useCycleWindow`, keyed `{product}|WINDOW`.
 *
 * Hoisting the hook's result out of the component makes a return to the intel
 * page stale-while-revalidate: the last good cycles render on the first frame
 * while a fresh read runs behind them, instead of an empty state over serial
 * history queries.
 *
 * NOT persisted. It is a cache of a live query, so it should not outlive the
 * session — a reload goes to the server rather than paint yesterday's panels.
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
