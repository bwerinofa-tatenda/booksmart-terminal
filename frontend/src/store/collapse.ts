import { create } from 'zustand';
import { persist } from 'zustand/middleware';

/** Per-module collapse state, keyed `{product}.{section}.{module}` (D2). */
export interface CollapseState {
  collapsed: Record<string, boolean>;
  toggle: (key: string) => void;
}

export const useCollapseStore = create<CollapseState>()(
  persist(
    (set) => ({
      collapsed: {},
      toggle: (key) =>
        set((s) => ({ collapsed: { ...s.collapsed, [key]: !s.collapsed[key] } })),
    }),
    { name: 'booksmart.collapse' },
  ),
);
