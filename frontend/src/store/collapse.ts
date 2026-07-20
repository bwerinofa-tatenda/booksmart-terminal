import { create } from 'zustand';
import { persist } from 'zustand/middleware';

/** Per-module collapse state, keyed `{product}.{section}.{module}` (D2). */
export interface CollapseState {
  collapsed: Record<string, boolean>;
  toggle: (key: string) => void;
}

/** One-time reset rev (2026-07-20 operator "make the expanded view the default"):
 *  pre-rev persisted/server-synced collapse maps are DROPPED so every card on
 *  every product starts EXPANDED — a stuck collapsed GEX-ladder card rendered as
 *  a blank panel. Collapses made after the reset persist normally under this rev. */
export const COLLAPSE_REV = 1;

export const useCollapseStore = create<CollapseState>()(
  persist(
    (set) => ({
      collapsed: {},
      toggle: (key) =>
        set((s) => ({ collapsed: { ...s.collapsed, [key]: !s.collapsed[key] } })),
    }),
    {
      name: 'booksmart.collapse',
      version: COLLAPSE_REV,
      // any pre-rev localStorage state → wiped (the one-time expanded reset).
      migrate: () => ({ collapsed: {} }) as CollapseState,
    },
  ),
);
