import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import { initTheme, effectiveTheme, useThemeVersion } from './theme';
import { useThemeStore } from '../store/theme';

const root = document.documentElement;

function resetStore() {
  localStorage.clear();
  useThemeStore.setState({
    theme: 'system',
    scheme: 'house',
    accent: 'gold',
    updown: 'classic',
    chtext: 'm',
  });
  delete root.dataset.theme;
  delete root.dataset.scheme;
  delete root.dataset.accent;
  delete root.dataset.updown;
  delete root.dataset.chtext;
}

describe('theme runtime', () => {
  let dispose: (() => void) | null = null;

  beforeEach(resetStore);
  afterEach(() => {
    dispose?.();
    dispose = null;
    resetStore();
  });

  it('applies persisted attributes on init (system → no data-theme, defaults unset)', () => {
    dispose = initTheme();
    expect(root.dataset.theme).toBeUndefined();
    expect(root.dataset.scheme).toBeUndefined();
    expect(root.dataset.accent).toBeUndefined();
    expect(root.dataset.updown).toBeUndefined();
    expect(root.dataset.chtext).toBe('m');
  });

  it('reflects store changes onto the root element', () => {
    dispose = initTheme();
    useThemeStore.getState().setTheme('light');
    useThemeStore.getState().setAccent('ice');
    useThemeStore.getState().setUpdown('cb');
    useThemeStore.getState().setChtext('xl');
    expect(root.dataset.theme).toBe('light');
    expect(root.dataset.accent).toBe('ice');
    expect(root.dataset.updown).toBe('cb');
    expect(root.dataset.chtext).toBe('xl');
    useThemeStore.getState().setTheme('system');
    expect(root.dataset.theme).toBeUndefined();
  });

  it('stamps data-scheme for custom and DELETES it for house (operator 2026-07-28)', () => {
    // Scheme is a second axis, not a third theme: it must compose with data-theme
    // rather than replace it, and `house` must leave NO attribute — the base tokens
    // are the default, so a stray data-scheme="house" would be a selector waiting
    // for someone to write a rule against it.
    dispose = initTheme();
    useThemeStore.getState().setTheme('light');
    useThemeStore.getState().setScheme('custom');
    expect(root.dataset.scheme).toBe('custom');
    expect(root.dataset.theme).toBe('light'); // theme survives the scheme flip
    useThemeStore.getState().setScheme('house');
    expect(root.dataset.scheme).toBeUndefined();
    expect(root.dataset.theme).toBe('light');
  });

  it('a host-written data-scheme bumps the theme version, so canvases repaint', async () => {
    // The observer's attributeFilter is an EXPLICIT list, and 'data-scheme' had to
    // be added to it. Written as a HOST toggle on purpose: a store-driven flip runs
    // applyThemeAttrs, which unconditionally re-stamps data-chtext and so fires the
    // observer whatever the filter says — that route would pass with 'data-scheme'
    // deleted from the list and prove nothing. This one does not: drop it and the
    // chart/sparkline canvases, which re-read tokens through useThemeVersion rather
    // than React state, keep the old palette until something else forces a draw.
    dispose = initTheme();
    const { result } = renderHook(() => useThemeVersion());
    const before = result.current;
    root.dataset.scheme = 'custom';
    await waitFor(() => {
      expect(result.current).toBeGreaterThan(before);
    });
  });

  it('accepts the green accent and stamps data-accent="green" (round-4 FIX 4)', () => {
    dispose = initTheme();
    useThemeStore.getState().setAccent('green');
    expect(root.dataset.accent).toBe('green');
  });

  it('computes the effective theme from the attribute, else the media query', () => {
    expect(effectiveTheme()).toBe('dark'); // mocked matchMedia: matches=false
    root.dataset.theme = 'light';
    expect(effectiveTheme()).toBe('light');
  });

  it('syncs host-driven data-theme toggles back into the store', async () => {
    dispose = initTheme();
    root.dataset.theme = 'light'; // host toggle, not via store
    await waitFor(() => {
      expect(useThemeStore.getState().theme).toBe('light');
    });
    expect(root.dataset.theme).toBe('light');
  });

  it('is StrictMode-idempotent: double init + cleanup leaves one working runtime', () => {
    const d1 = initTheme();
    const d2 = initTheme();
    d1(); // first mount's cleanup (StrictMode remount)
    useThemeStore.getState().setTheme('dark');
    expect(root.dataset.theme).toBe('dark');
    d2();
  });

  it('persists preferences through the persist middleware', () => {
    dispose = initTheme();
    useThemeStore.getState().setAccent('violet');
    const raw = localStorage.getItem('booksmart.theme');
    expect(raw).not.toBeNull();
    expect(raw).toContain('violet');
  });
});

describe('favicon follows the accent', () => {
  let dispose: (() => void) | null = null;
  let link: HTMLLinkElement;

  beforeEach(() => {
    localStorage.clear();
    useThemeStore.setState({
      theme: 'system',
      scheme: 'house',
      accent: 'gold',
      updown: 'classic',
      chtext: 'm',
    });
    link = document.createElement('link');
    link.rel = 'icon';
    link.href = '/favicon.svg';
    document.head.appendChild(link);
  });
  afterEach(() => {
    dispose?.();
    dispose = null;
    link.remove();
    root.style.removeProperty('--accent-d');
    delete root.dataset.theme;
    delete root.dataset.scheme;
    delete root.dataset.accent;
  });

  it('stamps a data-URI icon on init and re-stamps on accent change', () => {
    root.style.setProperty('--accent-d', '#123456');
    dispose = initTheme();
    expect(link.href.startsWith('data:image/svg+xml,')).toBe(true);
    const goldHref = link.href;
    // jsdom applies no [data-accent] rule → both stamps carry the same fill; the
    // assert is that the accent change RE-STAMPS the icon (href write observed),
    // not the resolved color (that's the browser's job via --accent-d/-l).
    link.href = 'about:blank';
    useThemeStore.getState().setAccent('ice');
    expect(link.href.startsWith('data:image/svg+xml,')).toBe(true);
    expect(goldHref.startsWith('data:image/svg+xml,')).toBe(true);
  });

  it('leaves the static icon in place while the accent token is unresolved', () => {
    // The var reads empty under jsdom or before tokens.css applies, and the static
    // file is the accent's own icon, so any stamp here would be a guessed colour.
    dispose = initTheme();
    expect(link.getAttribute('href')).toBe('/favicon.svg');
  });
});
