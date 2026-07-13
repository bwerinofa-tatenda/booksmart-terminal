import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { useCollapseStore } from '../store/collapse';
import { usePeekStore } from '../store/peek';
import { useThemeStore } from '../store/theme';
import { useUiStore } from '../store/ui';
import type { ProductId } from '../products/registry';
import type { ContractEventType } from '../types/events';
import type { UiSettingsV1 } from '../types/settings';
import { type ConnectionSnapshot, idleSnapshot, type DataSource } from './datasource/DataSource';
import { applyBlob, collectBlob, parseUiSettings, SettingsSync } from './settingsSync';

function resetStores(): void {
  useThemeStore.setState({ theme: 'system', accent: 'gold', updown: 'classic', chtext: 'm', tint: false });
  useUiStore.setState({ uiScalePct: 100 });
  usePeekStore.setState({ show: true, position: 'bottom' });
  useCollapseStore.setState({ collapsed: {} });
}

class FakeDataSource implements DataSource {
  requests: { action: string; params?: Record<string, unknown> }[] = [];
  reply: unknown = { entries: {} };
  fail = false;
  subscribe() {
    return () => undefined;
  }
  async request<T = unknown>(_p: ProductId, action: string, params?: Record<string, unknown>): Promise<T> {
    this.requests.push({ action, params });
    if (this.fail) throw new Error('offline');
    return this.reply as T;
  }
  replaceTopics(_p: ProductId, topics: readonly ContractEventType[]): Promise<readonly ContractEventType[]> {
    return Promise.resolve(topics);
  }
  connectionState(): ConnectionSnapshot {
    return idleSnapshot();
  }
  destroy(): void {}
}

beforeEach(() => resetStores());

describe('parseUiSettings', () => {
  it('accepts a version-1 object', () => {
    expect(parseUiSettings({ version: 1, ui: { uiScalePct: 110 } })).not.toBeNull();
  });
  it('rejects a wrong/absent version or non-object', () => {
    expect(parseUiSettings({ version: 2 })).toBeNull();
    expect(parseUiSettings({})).toBeNull();
    expect(parseUiSettings(null)).toBeNull();
    expect(parseUiSettings('x')).toBeNull();
  });
});

describe('collectBlob / applyBlob', () => {
  it('collects the current per-store slices', () => {
    useThemeStore.setState({ theme: 'dark', accent: 'ice', updown: 'cb', chtext: 'l', tint: true });
    useUiStore.setState({ uiScalePct: 90 });
    usePeekStore.setState({ show: false, position: 'top' });
    useCollapseStore.setState({ collapsed: { 'gc.flow.delta': true } });
    const blob = collectBlob();
    expect(blob.version).toBe(1);
    expect(blob.theme).toEqual({ theme: 'dark', accent: 'ice', updown: 'cb', chtext: 'l', tint: true });
    expect(blob.ui).toEqual({ uiScalePct: 90 });
    expect(blob.peek).toEqual({ show: false, position: 'top' });
    expect(blob.collapse).toEqual({ 'gc.flow.delta': true });
  });

  it('applies a server blob to the stores (server wins)', () => {
    const blob: UiSettingsV1 = {
      version: 1,
      theme: { theme: 'light', accent: 'violet', updown: 'cb', chtext: 'xs', tint: true },
      ui: { uiScalePct: 110 },
      peek: { show: false, position: 'top' },
      collapse: { 'gc.chart.x': true },
    };
    applyBlob(blob);
    expect(useThemeStore.getState().accent).toBe('violet');
    expect(useThemeStore.getState().theme).toBe('light');
    expect(useThemeStore.getState().tint).toBe(true);
    expect(useUiStore.getState().uiScalePct).toBe(110);
    expect(usePeekStore.getState()).toMatchObject({ show: false, position: 'top' });
    expect(useCollapseStore.getState().collapsed).toEqual({ 'gc.chart.x': true });
  });

  it('skips invalid fields without throwing', () => {
    applyBlob({ version: 1, theme: { accent: 'not-real' } } as unknown as UiSettingsV1);
    expect(useThemeStore.getState().accent).toBe('gold'); // unchanged
  });
});

describe('SettingsSync — mock mode is localStorage-only (no RPC)', () => {
  it('never calls request in mock', async () => {
    const ds = new FakeDataSource();
    const sync = new SettingsSync(ds, 'gc', { mock: true, toast: () => undefined });
    await sync.hydrate();
    sync.start();
    useThemeStore.setState({ accent: 'ice' });
    expect(ds.requests).toHaveLength(0);
    sync.stop();
  });
});

describe('SettingsSync — live mode', () => {
  it('hydrate lets a valid server blob replace local state', async () => {
    const ds = new FakeDataSource();
    ds.reply = {
      entries: {
        'ui.v1': { version: 1, theme: { theme: 'dark', accent: 'slate', updown: 'classic', chtext: 'm' } },
      },
    };
    const sync = new SettingsSync(ds, 'gc', { mock: false, toast: () => undefined });
    await sync.hydrate();
    expect(ds.requests[0].action).toBe('get_settings');
    expect(useThemeStore.getState().accent).toBe('slate');
    sync.stop();
  });

  it('toasts on a malformed blob and keeps defaults', async () => {
    const ds = new FakeDataSource();
    ds.reply = { entries: { 'ui.v1': { version: 9 } } };
    const toast = vi.fn();
    const sync = new SettingsSync(ds, 'gc', { mock: false, toast });
    await sync.hydrate();
    expect(toast).toHaveBeenCalledWith('Settings were incompatible; defaults loaded');
    expect(useThemeStore.getState().accent).toBe('gold');
    sync.stop();
  });

  it('toasts on a request failure', async () => {
    const ds = new FakeDataSource();
    ds.fail = true;
    const toast = vi.fn();
    const sync = new SettingsSync(ds, 'gc', { mock: false, toast });
    await sync.hydrate();
    expect(toast).toHaveBeenCalledWith('Settings unavailable; defaults loaded');
    sync.stop();
  });

  it('debounces store changes into one set_settings after 1s', async () => {
    vi.useFakeTimers();
    const ds = new FakeDataSource();
    const sync = new SettingsSync(ds, 'gc', { mock: false, toast: () => undefined });
    sync.start();
    useThemeStore.setState({ accent: 'ice' });
    useThemeStore.setState({ accent: 'violet' });
    expect(ds.requests.filter((r) => r.action === 'set_settings')).toHaveLength(0);
    await vi.advanceTimersByTimeAsync(1000);
    const sets = ds.requests.filter((r) => r.action === 'set_settings');
    expect(sets).toHaveLength(1);
    const entries = sets[0].params?.entries as Record<string, UiSettingsV1>;
    expect(entries['ui.v1'].theme?.accent).toBe('violet'); // last-writer wins
    sync.stop();
    vi.useRealTimers();
  });
});

afterEach(() => resetStores());
