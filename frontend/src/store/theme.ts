import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export type ThemePref = 'system' | 'dark' | 'light';
export type Accent = 'gold' | 'ice' | 'violet' | 'slate' | 'green';
export type UpDown = 'classic' | 'cb';
export type ChText = 'xs' | 's' | 'm' | 'l' | 'xl';

export interface ThemeState {
  theme: ThemePref;
  accent: Accent;
  updown: UpDown;
  chtext: ChText;
  /** Product tint (D25): when on, the accent follows the active product (gc→gold,
   *  es→ice, nq→violet), overriding the manual `accent`. Default off. */
  tint: boolean;
  setTheme: (theme: ThemePref) => void;
  setAccent: (accent: Accent) => void;
  setUpdown: (updown: UpDown) => void;
  setChtext: (chtext: ChText) => void;
  setTint: (tint: boolean) => void;
}

export const useThemeStore = create<ThemeState>()(
  persist(
    (set) => ({
      theme: 'system',
      accent: 'gold',
      updown: 'classic',
      chtext: 'm',
      tint: false,
      setTheme: (theme) => set({ theme }),
      setAccent: (accent) => set({ accent }),
      setUpdown: (updown) => set({ updown }),
      setChtext: (chtext) => set({ chtext }),
      setTint: (tint) => set({ tint }),
    }),
    { name: 'booksmart.theme' },
  ),
);
