import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { PeekSettings } from '../types/settings';

/**
 * ES↔NQ peek dock state (D5): show/hide + top/bottom position. Persisted via the
 * `persist` middleware (`booksmart.peek`) and mirrored into the `ui.v1` server
 * blob by `settingsSync`. GC has no peer, so the dock only renders for ES/NQ.
 */
export interface PeekState extends PeekSettings {
  setShow: (show: boolean) => void;
  setPosition: (position: PeekSettings['position']) => void;
  toggle: () => void;
}

export const usePeekStore = create<PeekState>()(
  persist(
    (set) => ({
      show: true,
      position: 'bottom',
      setShow: (show) => set({ show }),
      setPosition: (position) => set({ position }),
      toggle: () => set((s) => ({ show: !s.show })),
    }),
    { name: 'booksmart.peek' },
  ),
);
