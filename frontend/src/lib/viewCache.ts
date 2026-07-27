/**
 * App-session cache for a hook's rendered result, keyed by whatever makes that result
 * distinct (product, window, …).
 *
 * The rail navigates with `<Link>`, so leaving a page unmounts it and every return
 * paid for a full cold reload behind an empty state (operator 2026-07-27: "events and
 * struct load afresh every time they are clicked on"). Hoisting the result out of the
 * component makes a remount stale-while-revalidate — the last good rows render on the
 * first frame and the refresh happens behind them. The hydrate still runs on every
 * mount and every reconnect; nothing was made lazier.
 *
 * This is `specialistCache` (U12, 2026-07-26) generalised after the same defect turned
 * up on two more pages. That store is left as it is — it is working and its key shape
 * is its own.
 *
 * NOT persisted. It caches a live query, so a browser reload must go to the server
 * rather than paint yesterday's rows.
 */

import { create } from 'zustand';

export interface ViewCacheState<T> {
  entries: Record<string, T>;
  put: (key: string, value: T) => void;
  /** Drop everything — tests only; nothing in the app invalidates a cache. */
  clear: () => void;
}

/**
 * Every reset a test needs to get back to a cold app. Each cache registers its own
 * `clear` here so `src/test/setup.ts` can wipe them all after each test without
 * importing a single feature module.
 *
 * This exists because U12 shipped the same cache by hand and left a trap behind: a
 * warm entry from the previous test suppressed the very loading state the next one
 * asserted, so three unrelated suites failed and each needed its own `beforeEach`.
 * With four caches and counting, the per-file clear is the wrong shape — the next
 * person to add a cache would silently break a suite they have never read.
 */
const resets: (() => void)[] = [];

/**
 * Register a reset for state that is cached per app session but is NOT a view cache —
 * the accumulating buffers behind one, say. Same reason as above: it has to be cleared
 * with the caches or a test inherits the previous test's half-filled buffer.
 */
export function registerViewCacheReset(reset: () => void): void {
  resets.push(reset);
}

/** Tests only (`src/test/setup.ts`). Nothing in the app invalidates a cache. */
export function resetAllViewCaches(): void {
  for (const reset of resets) reset();
}

export function createViewCache<T>() {
  const store = create<ViewCacheState<T>>((set) => ({
    entries: {},
    put: (key, value) => set((s) => ({ entries: { ...s.entries, [key]: value } })),
    clear: () => set({ entries: {} }),
  }));
  registerViewCacheReset(() => store.getState().clear());
  return store;
}
