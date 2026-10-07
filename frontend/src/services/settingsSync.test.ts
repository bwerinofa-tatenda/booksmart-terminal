import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { CHART_DEFAULTS, useChartSettingsStore } from '../store/chartSettings';
import { useCollapseStore } from '../store/collapse';
import { migrateDrawings, useDrawingsStore } from '../store/drawings';
import { EVENT_FILTERS_VERSION, migrateEventFilters, useEventFiltersStore } from '../store/eventFilters';
import { TAPE_KINDS } from '../features/orderflow/tapeEvent';
import { NOTIFICATION_DEFAULTS, useNotificationsStore, withNotificationDefaults } from '../store/notifications';
import { useOverlaySettingsStore, withOverlayDefaults } from '../store/overlaySettings';
import { usePeekStore } from '../store/peek';
import { useThemeStore } from '../store/theme';
import { useUiStore } from '../store/ui';
import type { ProductId } from '../products/registry';
import type { ContractEventType } from '../types/events';
import type { DrawingsSettingsV1, UiSettingsV1 } from '../types/settings';
import { type ConnectionSnapshot, idleSnapshot, type DataSource } from './datasource/DataSource';
import {
  applyBlob,
  applyDrawings,
  collectBlob,
  collectDrawings,
  parseDrawings,
  parseUiSettings,
  SettingsSync,
} from './settingsSync';

function resetStores(): void {
  useThemeStore.setState({ theme: 'system', scheme: 'house', accent: 'gold', updown: 'classic', chtext: 'm', tint: false });
  useUiStore.setState({ uiScalePct: 100 });
  usePeekStore.setState({ show: true, position: 'bottom' });
  useCollapseStore.setState({ collapsed: {} });
  useChartSettingsStore.setState({
    byProduct: { gc: { ...CHART_DEFAULTS }, es: { ...CHART_DEFAULTS }, nq: { ...CHART_DEFAULTS } },
  });
  useOverlaySettingsStore.setState({
    byProduct: { gc: withOverlayDefaults({}), es: withOverlayDefaults({}), nq: withOverlayDefaults({}) },
  });
  useEventFiltersStore.setState(migrateEventFilters(undefined) as never);
  useNotificationsStore.setState({ settings: withNotificationDefaults(undefined) });
  useDrawingsStore.setState(migrateDrawings(undefined) as never);
}

class FakeDataSource implements DataSource {
  requests: { action: string; params?: Record<string, unknown> }[] = [];
  reply: unknown = { entries: {} };
  fail = false;
  /** Reject a `set_settings` carrying this key — the server's `value_too_large`. */
  rejectKey: string | undefined;
  subscribe() {
    return () => undefined;
  }
  async request<T = unknown>(_p: ProductId, action: string, params?: Record<string, unknown>): Promise<T> {
    this.requests.push({ action, params });
    if (this.fail) throw new Error('offline');
    const entries = params?.entries as Record<string, unknown> | undefined;
    if (this.rejectKey && entries && this.rejectKey in entries) throw new Error('value_too_large');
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
  it('collects the current per-store slices (incl. chart + overlay settings)', () => {
    useThemeStore.setState({ theme: 'dark', scheme: 'custom', accent: 'ice', updown: 'cb', chtext: 'l', tint: true });
    useUiStore.setState({ uiScalePct: 90 });
    usePeekStore.setState({ show: false, position: 'top' });
    useCollapseStore.setState({ collapsed: { 'gc.flow.delta': true } });
    useChartSettingsStore.getState().set('gc', { timeframe: '1H', wheel: 'pan' });
    useOverlaySettingsStore.getState().set('gc', { pins: true });
    const blob = collectBlob();
    expect(blob.version).toBe(1);
    expect(blob.theme).toEqual({
      theme: 'dark',
      scheme: 'custom',
      accent: 'ice',
      updown: 'cb',
      chtext: 'l',
      tint: true,
    });
    expect(blob.ui).toEqual({ uiScalePct: 90 });
    expect(blob.peek).toEqual({ show: false, position: 'top' });
    expect(blob.collapse).toEqual({ 'gc.flow.delta': true });
    expect(blob.collapseRev).toBe(1); // pushed blobs carry the collapse schema rev
    expect(blob.chartSettings?.gc).toMatchObject({ timeframe: '1H', wheel: 'pan' });
    expect(blob.overlaySettings?.gc?.pins).toBe(true);
  });

  // B10/B11 — the EVENTS filters follow the operator across machines like the rest.
  it('round-trips the EVENTS filter slice through the server blob', () => {
    useEventFiltersStore.getState().set('gc', { kinds: ['SWEEP'], minSize: 25, side: 'BUY' });
    const blob = collectBlob();
    expect(blob.eventFilters?.gc).toEqual({ kinds: ['SWEEP'], side: 'BUY', minSize: 25 });

    // A server blob replaces local, and is coerced on the way in. Stamped at the
    // current rev so this arm stays about COERCION alone — an unstamped blob is
    // v1-era and unions the post-v1 kinds back in, which the F1 block below owns.
    applyBlob({
      version: 1,
      eventFiltersRev: EVENT_FILTERS_VERSION,
      eventFilters: { gc: { kinds: ['ABSORPTION', 'junk'], side: 'nope', minSize: -1 } },
    } as unknown as UiSettingsV1);
    expect(useEventFiltersStore.getState().get('gc')).toEqual({
      kinds: ['ABSORPTION'],
      side: 'ALL',
      minSize: 0,
    });
  });

  /**
   * P6 review F1. The persisted store migrates v1 to v2 and unions in the kinds
   * added since, and that guard is mutation-gated — but the SAME selection also
   * lives in the server blob, and `applyBlob` runs after hydrate with server
   * winning. Applying an unversioned blob through the plain coercion drops the
   * new kind, the store subscription then pushes the short set back and persists
   * it AT VERSION 2, and the migration can never fire again for that operator on
   * any machine. The feature reads as deployed and the tape is simply empty.
   *
   * The sibling `collapse` slice already version-guards its half of the blob
   * (`applyBlob`, `blob.collapseRev === COLLAPSE_REV`), which is what makes this
   * a gap rather than a decision.
   */
  describe('applyBlob — the server blob must not undo the filter migration', () => {
    const V1_KINDS = ['ABSORPTION', 'SWEEP', 'LARGE_TRADE', 'LARGE_TRADE_FT', 'LIQUIDITY_MARKER', 'LEVEL_REACTION'];

    it('a blob with no rev is v1-era, so the kinds added since are unioned back in', () => {
      applyBlob({ version: 1, eventFilters: { gc: { kinds: V1_KINDS } } } as unknown as UiSettingsV1);
      expect(useEventFiltersStore.getState().get('gc').kinds).toEqual(TAPE_KINDS);
    });

    it('an empty v1-era selection stays empty — absent really does mean show nothing', () => {
      applyBlob({ version: 1, eventFilters: { gc: { kinds: [] } } } as unknown as UiSettingsV1);
      expect(useEventFiltersStore.getState().get('gc').kinds).toEqual([]);
    });

    it('a current-rev blob is taken at face value, so a deselected kind stays off', () => {
      applyBlob({
        version: 1,
        eventFiltersRev: EVENT_FILTERS_VERSION,
        eventFilters: { gc: { kinds: V1_KINDS } },
      } as unknown as UiSettingsV1);
      expect(useEventFiltersStore.getState().get('gc').kinds).toEqual(V1_KINDS);
    });

    it('a product absent from the blob keeps its local value rather than resetting', () => {
      useEventFiltersStore.getState().set('es', { minSize: 42 });
      applyBlob({ version: 1, eventFilters: { gc: { kinds: V1_KINDS } } } as unknown as UiSettingsV1);
      expect(useEventFiltersStore.getState().get('es').minSize).toBe(42);
    });

    it('a pushed blob carries the rev, so the next reader knows what it was written at', () => {
      expect(collectBlob().eventFiltersRev).toBe(EVENT_FILTERS_VERSION);
    });
  });

  describe('the notification settings slice', () => {
    it('travels in the blob without the master switch, which belongs to the device', () => {
      useNotificationsStore.getState().set({ enabled: true, gapS: 60, largeTradeMin: { gc: 80, es: 0, nq: 0 } });
      const { enabled, ...shared } = useNotificationsStore.getState().settings;
      expect(enabled).toBe(true);
      expect(collectBlob().notifications).toEqual(shared);
      expect(collectBlob().notifications).toMatchObject({ gapS: 60, largeTradeMin: { gc: 80 } });
    });

    it('is coerced on the way in, so junk from the server never reaches the notifier', () => {
      applyBlob({
        version: 1,
        notifications: { gapS: 16, kinds: { sweep: true, bias: 'yes' }, newsImpact: 'low' },
      } as unknown as UiSettingsV1);
      expect(useNotificationsStore.getState().settings).toEqual({
        ...NOTIFICATION_DEFAULTS,
        kinds: { ...NOTIFICATION_DEFAULTS.kinds, sweep: true },
      });
    });

    it.each([true, false])("keeps this device's switch (%s) whatever an arriving blob carries", (mine) => {
      useNotificationsStore.getState().set({ enabled: mine });
      applyBlob({ version: 1, notifications: { enabled: !mine, gapS: 60 } } as unknown as UiSettingsV1);
      expect(useNotificationsStore.getState().settings).toMatchObject({ enabled: mine, gapS: 60 });
    });

    it('keeps the local value for a blob written before the slice existed', () => {
      useNotificationsStore.getState().set({ enabled: true });
      applyBlob({ version: 1, theme: { accent: 'ice' } } as unknown as UiSettingsV1);
      expect(useNotificationsStore.getState().settings.enabled).toBe(true);
    });
  });

  it('applies a server blob to the stores (server wins)', () => {
    const blob: UiSettingsV1 = {
      version: 1,
      theme: { theme: 'light', scheme: 'custom', accent: 'violet', updown: 'cb', chtext: 'xs', tint: true },
      ui: { uiScalePct: 110 },
      chartSettings: { gc: { ...CHART_DEFAULTS, timeframe: '4H' } },
      overlaySettings: { gc: withOverlayDefaults({ gex: false }) },
      peek: { show: false, position: 'top' },
      collapse: { 'gc.chart.x': true },
      collapseRev: 1,
    };
    applyBlob(blob);
    expect(useThemeStore.getState().accent).toBe('violet');
    expect(useThemeStore.getState().theme).toBe('light');
    expect(useThemeStore.getState().scheme).toBe('custom');
    expect(useThemeStore.getState().tint).toBe(true);
    expect(useUiStore.getState().uiScalePct).toBe(110);
    expect(useChartSettingsStore.getState().get('gc').timeframe).toBe('4H');
    expect(useOverlaySettingsStore.getState().get('gc').gex).toBe(false);
    expect(usePeekStore.getState()).toMatchObject({ show: false, position: 'top' });
    expect(useCollapseStore.getState().collapsed).toEqual({ 'gc.chart.x': true });
  });

  it('skips invalid fields without throwing', () => {
    applyBlob({ version: 1, theme: { accent: 'not-real' } } as unknown as UiSettingsV1);
    expect(useThemeStore.getState().accent).toBe('gold'); // unchanged
  });

  it('ignores collapse from a pre-rev blob (one-time expanded reset, 2026-07-20)', () => {
    applyBlob({ version: 1, collapse: { 'gc.options.gex': true } } as unknown as UiSettingsV1);
    expect(useCollapseStore.getState().collapsed).toEqual({}); // stuck blank-panel state dropped
  });

  it('accepts the green accent from a server blob (round-4 FIX 4)', () => {
    applyBlob({ version: 1, theme: { accent: 'green' } } as unknown as UiSettingsV1);
    expect(useThemeStore.getState().accent).toBe('green');
  });

  it('accepts the blue/red up-down palette from a server blob (2026-08-07)', () => {
    // The blob is server-wins and the applier gates every field on a whitelist, so
    // a new `updown` value is a BEHAVIOUR change, not a colour one: forget the
    // whitelist and the palette applies on the machine that picked it and silently
    // reverts to `classic` on every other machine that syncs.
    applyBlob({ version: 1, theme: { updown: 'bluered' } } as unknown as UiSettingsV1);
    expect(useThemeStore.getState().updown).toBe('bluered');
  });

  it('leaves the scheme alone for a blob written before the axis existed', () => {
    // Every machine's stored ui.v1 predates the scheme (2026-07-28). The blob is
    // server-wins, so an absent key must NOT be read as `house` and stomp a Custom
    // the operator just selected on this machine — `scheme` is optional on the type
    // for exactly this reason, and the applier must gate on presence, not truthiness.
    useThemeStore.setState({ scheme: 'custom' });
    applyBlob({ version: 1, theme: { accent: 'ice' } } as unknown as UiSettingsV1);
    expect(useThemeStore.getState().scheme).toBe('custom');
    // ...and a junk value is skipped like every other invalid field.
    applyBlob({ version: 1, theme: { scheme: 'metatrader' } } as unknown as UiSettingsV1);
    expect(useThemeStore.getState().scheme).toBe('custom');
  });

  it('sanitizes a malformed chartSettings blob to defaults (no NaN timeframe)', () => {
    applyBlob({
      version: 1,
      chartSettings: { gc: { timeframe: 'HACK', type: 'bogus', cursor: 'x', wheel: 'y' } },
    } as unknown as UiSettingsV1);
    expect(useChartSettingsStore.getState().get('gc')).toEqual(CHART_DEFAULTS);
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

  it('start() subscribes the chart + overlay stores too', async () => {
    vi.useFakeTimers();
    const ds = new FakeDataSource();
    const sync = new SettingsSync(ds, 'gc', { mock: false, toast: () => undefined });
    sync.start();
    useOverlaySettingsStore.getState().set('gc', { pins: true });
    await vi.advanceTimersByTimeAsync(1000);
    const sets = ds.requests.filter((r) => r.action === 'set_settings');
    expect(sets).toHaveLength(1);
    const entries = sets[0].params?.entries as Record<string, UiSettingsV1>;
    expect(entries['ui.v1'].overlaySettings?.gc?.pins).toBe(true);
    sync.stop();
    vi.useRealTimers();
  });

  it('start() subscribes the notification settings too', async () => {
    vi.useFakeTimers();
    const ds = new FakeDataSource();
    const sync = new SettingsSync(ds, 'gc', { mock: false, toast: () => undefined });
    sync.start();
    useNotificationsStore.getState().set({ gapS: 60 });
    await vi.advanceTimersByTimeAsync(1000);
    const sets = ds.requests.filter((r) => r.action === 'set_settings');
    expect(sets).toHaveLength(1);
    const entries = sets[0].params?.entries as Record<string, UiSettingsV1>;
    expect(entries['ui.v1'].notifications?.gapS).toBe(60);
    sync.stop();
    vi.useRealTimers();
  });

  it('pushes nothing for a change to the master switch alone', async () => {
    vi.useFakeTimers();
    const ds = new FakeDataSource();
    const sync = new SettingsSync(ds, 'gc', { mock: false, toast: () => undefined });
    sync.start();
    useNotificationsStore.getState().set({ enabled: true });
    await vi.advanceTimersByTimeAsync(1000);
    expect(ds.requests.filter((r) => r.action === 'set_settings')).toEqual([]);

    // The control: the next shared change still goes out, and without the switch.
    useNotificationsStore.getState().set({ sound: false });
    await vi.advanceTimersByTimeAsync(1000);
    const sets = ds.requests.filter((r) => r.action === 'set_settings');
    expect(sets).toHaveLength(1);
    const entries = sets[0].params?.entries as Record<string, UiSettingsV1>;
    expect(entries['ui.v1'].notifications).toMatchObject({ sound: false });
    expect(entries['ui.v1'].notifications).not.toHaveProperty('enabled');
    sync.stop();
    vi.useRealTimers();
  });
});

/**
 * Drawings live under their own server key. The split is not tidiness: the server
 * size-checks EVERY value in an `entries` map before writing ANY of them, so two
 * keys in one call would still let an over-cap drawings value abort the
 * preferences write. The last test here is the one that proves the split works.
 */
describe('drawings.v1 — the second server key (spec §4)', () => {
  const A = { ts: 1_700_000_000, px: 2400.5 };

  it('collects into its own value and stays out of the ui.v1 blob', () => {
    useDrawingsStore.getState().add('gc', { kind: 'hline', a: A });
    expect(collectDrawings().byProduct?.gc).toHaveLength(1);
    expect(collectBlob()).not.toHaveProperty('drawings');
  });

  it('parseDrawings rejects a wrong/absent version or a non-object', () => {
    expect(parseDrawings({ version: 1, byProduct: {} })).not.toBeNull();
    expect(parseDrawings({ version: 2 })).toBeNull();
    expect(parseDrawings({})).toBeNull();
    expect(parseDrawings(null)).toBeNull();
  });

  it('applyDrawings coerces junk out of a server value before it reaches the canvas', () => {
    applyDrawings({
      version: 1,
      byProduct: { gc: [{ id: 'a', kind: 'hline', a: A }, { id: 'b', kind: 'fib', a: A }] },
    } as unknown as DrawingsSettingsV1);
    expect(useDrawingsStore.getState().get('gc').map((d) => d.id)).toEqual(['a']);
  });

  it('hydrate asks for both keys in ONE read and applies each', async () => {
    const ds = new FakeDataSource();
    ds.reply = {
      entries: {
        'ui.v1': { version: 1, ui: { uiScalePct: 110 } },
        'drawings.v1': { version: 1, byProduct: { gc: [{ id: 'a', kind: 'hline', a: A }] } },
      },
    };
    const sync = new SettingsSync(ds, 'gc', { mock: false, toast: () => undefined });
    await sync.hydrate();
    expect(ds.requests).toHaveLength(1); // reads are not size-checked — batching them is safe
    expect(ds.requests[0].params?.keys).toEqual(['ui.v1', 'drawings.v1']);
    expect(useUiStore.getState().uiScalePct).toBe(110);
    expect(useDrawingsStore.getState().get('gc')).toHaveLength(1);
    sync.stop();
  });

  it('KEEPS local drawings when the server value is unreadable', async () => {
    useDrawingsStore.getState().add('gc', { kind: 'hline', a: A });
    const ds = new FakeDataSource();
    ds.reply = { entries: { 'drawings.v1': { version: 9 } } };
    const toast = vi.fn();
    const sync = new SettingsSync(ds, 'gc', { mock: false, toast });
    await sync.hydrate();
    expect(toast).toHaveBeenCalledWith('Saved drawings were incompatible; your local ones were kept');
    expect(useDrawingsStore.getState().get('gc')).toHaveLength(1); // hand-drawn work survives
    sync.stop();
  });

  it('pushes only the key that changed', async () => {
    vi.useFakeTimers();
    const ds = new FakeDataSource();
    const sync = new SettingsSync(ds, 'gc', { mock: false, toast: () => undefined });
    sync.start();
    useDrawingsStore.getState().add('gc', { kind: 'hline', a: A });
    await vi.advanceTimersByTimeAsync(1000);
    const sets = ds.requests.filter((r) => r.action === 'set_settings');
    expect(sets).toHaveLength(1);
    expect(Object.keys(sets[0].params?.entries as object)).toEqual(['drawings.v1']);
    sync.stop();
    vi.useRealTimers();
  });

  it('a REJECTED drawings push does not take the ui.v1 write down with it', async () => {
    vi.useFakeTimers();
    const ds = new FakeDataSource();
    ds.rejectKey = 'drawings.v1'; // the server's value_too_large
    const sync = new SettingsSync(ds, 'gc', { mock: false, toast: () => undefined });
    sync.start();
    useThemeStore.setState({ accent: 'ice' });
    useDrawingsStore.getState().add('gc', { kind: 'hline', a: A });
    await vi.advanceTimersByTimeAsync(1000);

    const sets = ds.requests.filter((r) => r.action === 'set_settings');
    expect(sets).toHaveLength(2);
    // Never both keys in one entries map — that is exactly what the server would
    // reject wholesale.
    for (const s of sets) expect(Object.keys(s.params?.entries as object)).toHaveLength(1);
    const ui = sets.find((s) => 'ui.v1' in (s.params?.entries as object));
    expect((ui?.params?.entries as Record<string, UiSettingsV1>)['ui.v1'].theme?.accent).toBe('ice');

    // ui.v1 is CLEAN (it landed); drawings are still dirty and retry on the next
    // change. If the rejection had been shared, ui.v1 would resend here too.
    useDrawingsStore.getState().add('gc', { kind: 'vline', a: A });
    await vi.advanceTimersByTimeAsync(1000);
    const after = ds.requests.filter((r) => r.action === 'set_settings').slice(2);
    expect(after).toHaveLength(1);
    expect(Object.keys(after[0].params?.entries as object)).toEqual(['drawings.v1']);
    sync.stop();
    vi.useRealTimers();
  });
});

afterEach(() => resetStores());
