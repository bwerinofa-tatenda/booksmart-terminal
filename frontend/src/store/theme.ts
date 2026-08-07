import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export type ThemePref = 'system' | 'dark' | 'light';
export type Accent = 'gold' | 'ice' | 'violet' | 'slate' | 'green';
/**
 * Up/down palette. `classic` is green/red, `cb` is the colour-blind-safe
 * blue/orange, `bluered` is blue/red (operator 2026-08-07). Blue is UP in both
 * `cb` and `bluered` and red is DOWN in both `classic` and `bluered`, so no
 * colour changes meaning across palettes.
 */
export type UpDown = 'classic' | 'cb' | 'bluered';
export type ChText = 'xs' | 's' | 'm' | 'l' | 'xl';
/**
 * Colour SCHEME — an axis ORTHOGONAL to `theme`, not a third theme (operator
 * 2026-07-28). `custom` is the operator's MetaTrader-derived palette and has its
 * own dark AND light variant, so `theme` still chooses which variant applies and
 * `system` still follows prefers-color-scheme. Four combinations, not four themes.
 */
export type Scheme = 'house' | 'custom';

export interface ThemeState {
  theme: ThemePref;
  scheme: Scheme;
  accent: Accent;
  updown: UpDown;
  chtext: ChText;
  /** Product tint (D25): when on, the accent follows the active product (gc→gold,
   *  es→ice, nq→violet), overriding the manual `accent`. Default off. */
  tint: boolean;
  setTheme: (theme: ThemePref) => void;
  setScheme: (scheme: Scheme) => void;
  setAccent: (accent: Accent) => void;
  setUpdown: (updown: UpDown) => void;
  setChtext: (chtext: ChText) => void;
  setTint: (tint: boolean) => void;
}

export const useThemeStore = create<ThemeState>()(
  persist(
    (set) => ({
      theme: 'system',
      scheme: 'house',
      accent: 'gold',
      updown: 'classic',
      chtext: 'm',
      tint: false,
      setTheme: (theme) => set({ theme }),
      setScheme: (scheme) => set({ scheme }),
      setAccent: (accent) => set({ accent }),
      setUpdown: (updown) => set({ updown }),
      setChtext: (chtext) => set({ chtext }),
      setTint: (tint) => set({ tint }),
    }),
    { name: 'booksmart.theme' },
  ),
);
