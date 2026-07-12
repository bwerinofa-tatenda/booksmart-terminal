import { useSyncExternalStore } from 'react';
import {
  useThemeStore,
  type Accent,
  type ChText,
  type ThemePref,
  type UpDown,
} from '../store/theme';

/**
 * Theme runtime (D25): applies data-theme / data-accent / data-updown / data-chtext
 * attributes on <html>, keeps the effective theme in sync with prefers-color-scheme,
 * and watches for host-driven attribute toggles via MutationObserver.
 *
 * Components re-render on any theme change through useTheme() / useThemeVersion();
 * canvas renderers re-read tokens via getComputedStyle per draw.
 */

interface ThemeAttrs {
  theme: ThemePref;
  accent: Accent;
  updown: UpDown;
  chtext: ChText;
}

function applyThemeAttrs(s: ThemeAttrs): void {
  const root = document.documentElement;
  if (s.theme === 'system') delete root.dataset.theme;
  else root.dataset.theme = s.theme;
  if (s.accent === 'gold') delete root.dataset.accent;
  else root.dataset.accent = s.accent;
  if (s.updown === 'classic') delete root.dataset.updown;
  else root.dataset.updown = s.updown;
  root.dataset.chtext = s.chtext;
}

/** Apply the persisted theme synchronously (called before first render to avoid a flash). */
export function applyStoredTheme(): void {
  applyThemeAttrs(useThemeStore.getState());
}

export function effectiveTheme(): 'dark' | 'light' {
  const t = document.documentElement.dataset.theme;
  if (t === 'dark' || t === 'light') return t;
  return window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark';
}

/* -- change signal (external store) ------------------------------------- */

let themeVersion = 0;
const listeners = new Set<() => void>();

function bump(): void {
  themeVersion += 1;
  for (const cb of listeners) cb();
}

function subscribeTheme(cb: () => void): () => void {
  listeners.add(cb);
  return () => {
    listeners.delete(cb);
  };
}

function getThemeVersion(): number {
  return themeVersion;
}

/**
 * Boot the theme runtime. StrictMode-idempotent: returns a cleanup that fully
 * unhooks the store subscription, media-query listener and MutationObserver.
 */
export function initTheme(): () => void {
  applyThemeAttrs(useThemeStore.getState());

  const unsubStore = useThemeStore.subscribe((s) => {
    applyThemeAttrs(s);
  });

  const mq = window.matchMedia('(prefers-color-scheme: light)');
  const onMq = () => {
    bump();
  };
  mq.addEventListener('change', onMq);

  // Host toggles: an embedding host may stamp data-theme on <html> directly.
  // Reflect external changes back into the store (no loop: applying the store
  // writes the same attribute value, which no-ops the check below).
  const mo = new MutationObserver(() => {
    const attr = document.documentElement.dataset.theme;
    const pref = useThemeStore.getState().theme;
    const expected = pref === 'system' ? undefined : pref;
    if (attr !== expected && (attr === 'dark' || attr === 'light')) {
      useThemeStore.getState().setTheme(attr);
    }
    bump();
  });
  mo.observe(document.documentElement, {
    attributes: true,
    attributeFilter: ['data-theme', 'data-accent', 'data-updown', 'data-chtext'],
  });

  return () => {
    unsubStore();
    mq.removeEventListener('change', onMq);
    mo.disconnect();
  };
}

/** Re-render trigger for canvas components: bumps on any theme attribute change. */
export function useThemeVersion(): number {
  return useSyncExternalStore(subscribeTheme, getThemeVersion);
}

export interface UseTheme {
  theme: ThemePref;
  accent: Accent;
  updown: UpDown;
  chtext: ChText;
  effective: 'dark' | 'light';
  setTheme: (t: ThemePref) => void;
  setAccent: (a: Accent) => void;
  setUpdown: (u: UpDown) => void;
  setChtext: (c: ChText) => void;
}

export function useTheme(): UseTheme {
  const theme = useThemeStore((s) => s.theme);
  const accent = useThemeStore((s) => s.accent);
  const updown = useThemeStore((s) => s.updown);
  const chtext = useThemeStore((s) => s.chtext);
  const setTheme = useThemeStore((s) => s.setTheme);
  const setAccent = useThemeStore((s) => s.setAccent);
  const setUpdown = useThemeStore((s) => s.setUpdown);
  const setChtext = useThemeStore((s) => s.setChtext);
  useThemeVersion(); // stay fresh on host toggles / prefers-color-scheme flips
  return {
    theme,
    accent,
    updown,
    chtext,
    effective: effectiveTheme(),
    setTheme,
    setAccent,
    setUpdown,
    setChtext,
  };
}
