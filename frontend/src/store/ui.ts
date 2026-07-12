import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { UiScalePct } from '../types/settings';

/**
 * App-wide UI text scale (D11) — separate from chart text size (theme store's
 * `chtext`). 100% == the exact P0 pixel sizes; P3 implements the scale by
 * converting P0 chrome `font-size` px → rem against an explicit root. Persisted
 * via `persist` middleware (`booksmart.ui`); synced into the `ui.v1` server blob.
 */
export interface UiState {
  uiScalePct: UiScalePct;
  setUiScale: (pct: UiScalePct) => void;
}

export const useUiStore = create<UiState>()(
  persist(
    (set) => ({
      uiScalePct: 100,
      setUiScale: (uiScalePct) => set({ uiScalePct }),
    }),
    { name: 'booksmart.ui' },
  ),
);
