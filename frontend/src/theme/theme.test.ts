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
