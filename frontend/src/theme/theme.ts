import { useSyncExternalStore } from 'react';
import type { ProductId } from '../products/registry';
import {
  useThemeStore,
  type Accent,
  type ChText,
  type Scheme,
  type ThemePref,
  type UpDown,
} from '../store/theme';

/** Product → accent mapping used when product tint is on (D25). */
const PRODUCT_ACCENT: Record<ProductId, Accent> = { gc: 'gold', es: 'ice', nq: 'violet' };

/**
 * The colour an accent SWATCH must paint to be honest about what picking it does.
 * Reads the accent's own token pair rather than a literal hex, on two counts:
 * `light-dark()` picks the -l/-d variant off the `color-scheme` base.css keeps in
 * step with the theme, and it follows the CUSTOM scheme's re-pointed `--green-*`
 * (tokens.css) — a literal left the Green swatch showing house green while every
 * other surface painted the operator's MetaTrader green. Accent ids ARE the token
 * stems (`--gold-d` … `--green-l`), by construction.
 */
export function accentSwatch(accent: Accent): string {
  return `light-dark(var(--${accent}-l), var(--${accent}-d))`;
}

/** The active product, for tint resolution. Set by ProductProvider on route change. */
let tintProduct: ProductId | null = null;

/**
 * Theme runtime (D25): applies data-theme / data-scheme / data-accent / data-updown
 * / data-chtext attributes on <html>, keeps the effective theme in sync with
 * prefers-color-scheme, and watches for host-driven attribute toggles via
 * MutationObserver.
 *
 * Components re-render on any theme change through useTheme() / useThemeVersion();
 * canvas renderers re-read tokens via getComputedStyle per draw.
 */

interface ThemeAttrs {
  theme: ThemePref;
  scheme: Scheme;
  accent: Accent;
  updown: UpDown;
  chtext: ChText;
  tint: boolean;
}

function applyThemeAttrs(s: ThemeAttrs): void {
  const root = document.documentElement;
  if (s.theme === 'system') delete root.dataset.theme;
  else root.dataset.theme = s.theme;
  // Scheme is orthogonal to theme: `custom` carries its OWN dark and light
  // variants, so this attribute selects the palette while data-theme (or
  // prefers-color-scheme) still selects the variant. `house` is the default →
  // no attribute, so the base tokens apply untouched.
  if (s.scheme === 'house') delete root.dataset.scheme;
  else root.dataset.scheme = s.scheme;
  // Product tint (D25) resolves the accent through the active product; otherwise
  // the manual accent applies. `gold` is the default → no attribute (tokens fall
  // through to `--accent-d/-l`).
  const accent = s.tint && tintProduct ? PRODUCT_ACCENT[tintProduct] : s.accent;
  if (accent === 'gold') delete root.dataset.accent;
  else root.dataset.accent = accent;
  if (s.updown === 'classic') delete root.dataset.updown;
  else root.dataset.updown = s.updown;
  root.dataset.chtext = s.chtext;
  updateFavicon();
}

/**
 * The browser-tab icon mirrors the EFFECTIVE accent (incl. product tint), in the
 * effective theme's variant. Same 24×24 rounded square as public/favicon.svg,
 * recolored via a data URI; the static file stays the pre-boot fallback. The
 * resolved CSS var is empty under jsdom / before tokens.css loads → keep the
 * static gold (#B9892F) rather than stamping a blank fill.
 */
function updateFavicon(): void {
  const link = document.querySelector<HTMLLinkElement>('link[rel="icon"]');
  if (!link) return;
  const varName = effectiveTheme() === 'light' ? '--accent-l' : '--accent-d';
  const color =
    getComputedStyle(document.documentElement).getPropertyValue(varName).trim() || '#B9892F';
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="3" fill="${color}"/></svg>`;
  link.href = `data:image/svg+xml,${encodeURIComponent(svg)}`;
}

/**
 * Record the active product for tint resolution and re-apply. Called by
 * ProductProvider on route change; a no-op re-apply when the product is unchanged.
 */
export function setActiveProductForTint(product: ProductId): void {
  if (tintProduct === product) return;
  tintProduct = product;
  applyThemeAttrs(useThemeStore.getState());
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
  // Covers effective-theme flips that change no attribute (prefers-color-scheme),
  // where the accent VARIANT (-d/-l) still changes.
  updateFavicon();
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
    attributeFilter: ['data-theme', 'data-scheme', 'data-accent', 'data-updown', 'data-chtext'],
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
  scheme: Scheme;
  accent: Accent;
  updown: UpDown;
  chtext: ChText;
  tint: boolean;
  effective: 'dark' | 'light';
  setTheme: (t: ThemePref) => void;
  setScheme: (s: Scheme) => void;
  setAccent: (a: Accent) => void;
  setUpdown: (u: UpDown) => void;
  setChtext: (c: ChText) => void;
  setTint: (t: boolean) => void;
}

export function useTheme(): UseTheme {
  const theme = useThemeStore((s) => s.theme);
  const scheme = useThemeStore((s) => s.scheme);
  const accent = useThemeStore((s) => s.accent);
  const updown = useThemeStore((s) => s.updown);
  const chtext = useThemeStore((s) => s.chtext);
  const tint = useThemeStore((s) => s.tint);
  const setTheme = useThemeStore((s) => s.setTheme);
  const setScheme = useThemeStore((s) => s.setScheme);
  const setAccent = useThemeStore((s) => s.setAccent);
  const setUpdown = useThemeStore((s) => s.setUpdown);
  const setChtext = useThemeStore((s) => s.setChtext);
  const setTint = useThemeStore((s) => s.setTint);
  useThemeVersion(); // stay fresh on host toggles / prefers-color-scheme flips
  return {
    theme,
    scheme,
    accent,
    updown,
    chtext,
    tint,
    effective: effectiveTheme(),
    setTheme,
    setScheme,
    setAccent,
    setUpdown,
    setChtext,
    setTint,
  };
}
