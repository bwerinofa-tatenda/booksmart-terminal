import type { StateCreator } from "zustand";

// ---------------------------------------------------------------------------
// Theme slice — ported verbatim from the original UI slice in store/index.ts.
// The `document.documentElement.setAttribute('data-theme', theme)` effect that
// pairs with this lives in the app shell and is kept verbatim too.
// ---------------------------------------------------------------------------

const THEME_KEY = "booksmart:theme";

export type Theme = "dark" | "light";

export function loadTheme(): Theme {
  const stored = localStorage.getItem(THEME_KEY);
  return stored === "light" ? "light" : "dark";
}

export interface ThemeSlice {
  theme: Theme;
  setTheme: (theme: Theme) => void;
}

export const createThemeSlice: StateCreator<ThemeSlice, [], [], ThemeSlice> = (
  set,
) => ({
  theme: loadTheme(),
  setTheme: (theme) => {
    localStorage.setItem(THEME_KEY, theme);
    set({ theme });
  },
});
