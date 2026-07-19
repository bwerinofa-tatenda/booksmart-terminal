import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { waitFor } from '@testing-library/react';
import { initTheme, effectiveTheme } from './theme';
import { useThemeStore } from '../store/theme';

const root = document.documentElement;

function resetStore() {
  localStorage.clear();
  useThemeStore.setState({ theme: 'system', accent: 'gold', updown: 'classic', chtext: 'm' });
  delete root.dataset.theme;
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
    useThemeStore.setState({ theme: 'system', accent: 'gold', updown: 'classic', chtext: 'm' });
    link = document.createElement('link');
    link.rel = 'icon';
    link.href = '/favicon.svg';
    document.head.appendChild(link);
  });
  afterEach(() => {
    dispose?.();
    dispose = null;
    link.remove();
    delete root.dataset.theme;
    delete root.dataset.accent;
  });

  it('stamps a data-URI icon on init and re-stamps on accent change', () => {
    dispose = initTheme();
    expect(link.href.startsWith('data:image/svg+xml,')).toBe(true);
    const goldHref = link.href;
    // jsdom resolves no CSS vars → both stamps use the fallback fill; the assert
    // is that the accent change RE-STAMPS the icon (href write observed), not the
    // resolved color (that's the browser's job via --accent-d/-l).
    link.href = 'about:blank';
    useThemeStore.getState().setAccent('ice');
    expect(link.href.startsWith('data:image/svg+xml,')).toBe(true);
    expect(goldHref.startsWith('data:image/svg+xml,')).toBe(true);
  });
});
