import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export type ThemePref = 'system' | 'dark' | 'light';
export type Accent = 'gold' | 'ice' | 'violet' | 'slate';
export type UpDown = 'classic' | 'cb';
export type ChText = 'xs' | 's' | 'm' | 'l' | 'xl';

export interface ThemeState {
  theme: ThemePref;
  accent: Accent;
  updown: UpDown;
  chtext: ChText;
  setTheme: (theme: ThemePref) => void;
  setAccent: (accent: Accent) => void;
  setUpdown: (updown: UpDown) => void;
  setChtext: (chtext: ChText) => void;
}

export const useThemeStore = create<ThemeState>()(
  persist(
    (set) => ({
      theme: 'system',
      accent: 'gold',
      updown: 'classic',
      chtext: 'm',
      setTheme: (theme) => set({ theme }),
      setAccent: (accent) => set({ accent }),
      setUpdown: (updown) => set({ updown }),
      setChtext: (chtext) => set({ chtext }),
    }),
    { name: 'booksmart.theme' },
  ),
);
