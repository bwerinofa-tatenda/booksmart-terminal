/**
 * Settings sync (D17). localStorage persistence is the per-store `persist`
 * middleware; THIS layer is the SERVER sync on top.
 *
 * Order (§5 P2): persist-middleware localStorage hydrate → first render → on
 * login `get_settings` → server value REPLACES local (server wins at hydrate) →
 * thereafter every store change debounced 1s into `set_settings` (last-writer
 * wins). Mock mode: localStorage only, NO settings RPC.
 *
 * TWO server keys, and the split is load-bearing (drawing-tools spec §4).
 * `ui.v1` is the preferences blob; `drawings.v1` is the chart drawings, which are
 * the only setting that grows without bound with use. They are READ together (one
 * `get_settings` — a read cannot be rejected for size) but WRITTEN in two
 * independent `set_settings` calls, because the server size-checks EVERY value in
 * an `entries` map before writing ANY of them (`history_api.py:1512-1515`). One
 * over-cap drawings value in a shared call would abort the preferences write too —
 * storage isolation without failure isolation, which is the coupling the separate
 * key exists to break. Each key also tracks its own dirty flag, so a theme change
 * does not re-upload every drawing.
 *
 * Malformed / unknown-version blob → keep defaults + toast; request failure →
 * keep local + toast (GPT review).
 */

import { PRODUCTS, type ProductId } from '../products/registry';
import { useChartSettingsStore, withChartDefaults, type ProductChartSettings } from '../store/chartSettings';
import { COLLAPSE_REV, useCollapseStore } from '../store/collapse';
import { coerceDrawings, useDrawingsStore, type Drawing } from '../store/drawings';
import {
  EVENT_FILTERS_VERSION,
  migrateProductEventFilter,
  useEventFiltersStore,
  type ProductEventFilter,
} from '../store/eventFilters';
import {
  sharedNotifications,
  sharedNotificationsDiffer,
  useNotificationsStore,
  withNotificationDefaults,
} from '../store/notifications';
import {
  useOverlaySettingsStore,
  withOverlayDefaults,
  type ProductOverlaySettings,
} from '../store/overlaySettings';
import { usePeekStore } from '../store/peek';
import {
  useThemeStore,
  type Accent,
  type ChText,
  type Scheme,
  type ThemePref,
  type UpDown,
} from '../store/theme';
import { useUiStore } from '../store/ui';
import { isObject } from '../lib/guard';
import {
  DRAWINGS_SETTINGS_VERSION,
  UI_SETTINGS_VERSION,
  type DrawingsSettingsV1,
  type UiScalePct,
  type UiSettingsV1,
} from '../types/settings';
import type { DataSource } from './datasource/DataSource';

const PRODUCT_IDS: readonly ProductId[] = PRODUCTS.map((p) => p.id);

const BLOB_KEY = 'ui.v1';
const DRAWINGS_KEY = 'drawings.v1';
const DEBOUNCE_MS = 1000;

const THEME_PREFS: readonly ThemePref[] = ['system', 'dark', 'light'];
const SCHEMES: readonly Scheme[] = ['house', 'custom'];
const ACCENTS: readonly Accent[] = ['gold', 'ice', 'violet', 'slate', 'green'];
const UPDOWNS: readonly UpDown[] = ['classic', 'cb', 'bluered'];
const CHTEXTS: readonly ChText[] = ['xs', 's', 'm', 'l', 'xl'];
const UI_SCALES: readonly UiScalePct[] = [90, 100, 110];
const PEEK_POSITIONS = ['top', 'bottom'] as const;

/** Assemble the `ui.v1` blob from the constituent per-store slices. */
export function collectBlob(): UiSettingsV1 {
  const t = useThemeStore.getState();
  const p = usePeekStore.getState();
  return {
    version: UI_SETTINGS_VERSION,
    theme: {
      theme: t.theme,
      scheme: t.scheme,
      accent: t.accent,
      updown: t.updown,
      chtext: t.chtext,
      tint: t.tint,
    },
    ui: { uiScalePct: useUiStore.getState().uiScalePct },
    chartSettings: { ...useChartSettingsStore.getState().byProduct },
    overlaySettings: { ...useOverlaySettingsStore.getState().byProduct },
    eventFilters: { ...useEventFiltersStore.getState().byProduct },
    eventFiltersRev: EVENT_FILTERS_VERSION,
    peek: { show: p.show, position: p.position },
    collapse: useCollapseStore.getState().collapsed,
    collapseRev: COLLAPSE_REV,
    notifications: sharedNotifications(useNotificationsStore.getState().settings),
  };
}

/** Parse a server blob; `null` if not a version-1 object (→ defaults + toast). */
export function parseUiSettings(blob: unknown): UiSettingsV1 | null {
  if (!isObject(blob) || blob.version !== UI_SETTINGS_VERSION) return null;
  return blob as unknown as UiSettingsV1;
}

/** Apply a parsed blob to the stores (server wins). Invalid fields are skipped. */
export function applyBlob(blob: UiSettingsV1): void {
  const theme = useThemeStore.getState();
  if (isObject(blob.theme)) {
    const b = blob.theme;
    if (isIn(b.theme, THEME_PREFS)) theme.setTheme(b.theme);
    if (isIn(b.scheme, SCHEMES)) theme.setScheme(b.scheme);
    if (isIn(b.accent, ACCENTS)) theme.setAccent(b.accent);
    if (isIn(b.updown, UPDOWNS)) theme.setUpdown(b.updown);
    if (isIn(b.chtext, CHTEXTS)) theme.setChtext(b.chtext);
    if (typeof b.tint === 'boolean') theme.setTint(b.tint);
  }
  if (isObject(blob.ui) && isIn(blob.ui.uiScalePct, UI_SCALES)) {
    useUiStore.getState().setUiScale(blob.ui.uiScalePct);
  }
  if (isObject(blob.chartSettings)) {
    const cur = useChartSettingsStore.getState().byProduct;
    const next = { ...cur };
    for (const id of PRODUCT_IDS) {
      const v = blob.chartSettings[id];
      if (isObject(v)) next[id] = withChartDefaults(v as Partial<ProductChartSettings>);
    }
    useChartSettingsStore.setState({ byProduct: next });
  }
  if (isObject(blob.overlaySettings)) {
    const cur = useOverlaySettingsStore.getState().byProduct;
    const next = { ...cur };
    for (const id of PRODUCT_IDS) {
      const v = blob.overlaySettings[id];
      if (isObject(v)) next[id] = withOverlayDefaults(v as Partial<ProductOverlaySettings>);
    }
    useOverlaySettingsStore.setState({ byProduct: next });
  }
  // Read at the version the blob was WRITTEN at, exactly as the persisted store
  // does. An absent `eventFiltersRev` means the blob predates the field, which is
  // v1. Coercing it at the current version instead would silently drop every kind
  // added since, and the debounced push would then persist that loss at the
  // current version, spending the migration without it having fired.
  if (isObject(blob.eventFilters)) {
    const rev = typeof blob.eventFiltersRev === 'number' ? blob.eventFiltersRev : 1;
    const cur = useEventFiltersStore.getState().byProduct;
    const next = { ...cur };
    for (const id of PRODUCT_IDS) {
      const v = blob.eventFilters[id];
      if (isObject(v)) next[id] = migrateProductEventFilter(v as Partial<ProductEventFilter>, rev);
    }
    useEventFiltersStore.setState({ byProduct: next });
  }
  if (isObject(blob.peek)) {
    const peek = usePeekStore.getState();
    if (typeof blob.peek.show === 'boolean') peek.setShow(blob.peek.show);
    if (isIn(blob.peek.position, PEEK_POSITIONS)) peek.setPosition(blob.peek.position);
  }
  // Pre-rev blobs carry the pre-reset collapse map (the blank-GEX-panel state) —
  // ignored; the next debounced push re-writes the blob under the current rev.
  if (isObject(blob.collapse) && blob.collapseRev === COLLAPSE_REV) {
    useCollapseStore.setState({ collapsed: { ...blob.collapse } });
  }
  // The master switch is this device's own: whatever the blob carries, it stays.
  if (isObject(blob.notifications)) {
    const { enabled } = useNotificationsStore.getState().settings;
    useNotificationsStore.setState({
      settings: { ...withNotificationDefaults(blob.notifications), enabled },
    });
  }
}

/** Assemble the `drawings.v1` value — the second server key, never folded into `ui.v1`. */
export function collectDrawings(): DrawingsSettingsV1 {
  return {
    version: DRAWINGS_SETTINGS_VERSION,
    byProduct: { ...useDrawingsStore.getState().byProduct },
  };
}

/** Parse the drawings value; `null` if not a version-1 object (→ keep local + toast). */
export function parseDrawings(blob: unknown): DrawingsSettingsV1 | null {
  if (!isObject(blob) || blob.version !== DRAWINGS_SETTINGS_VERSION) return null;
  return blob as unknown as DrawingsSettingsV1;
}

/** Apply drawings to the store (server wins). Junk is dropped per entry by the coercion. */
export function applyDrawings(blob: DrawingsSettingsV1): void {
  if (!isObject(blob.byProduct)) return;
  const cur = useDrawingsStore.getState().byProduct;
  const next = { ...cur };
  for (const id of PRODUCT_IDS) next[id] = coerceDrawings(blob.byProduct[id] as Drawing[]);
  useDrawingsStore.setState({ byProduct: next });
}

function isIn<T extends string | number>(v: unknown, allowed: readonly T[]): v is T {
  return allowed.includes(v as T);
}

export interface SettingsSyncOptions {
  mock: boolean;
  toast: (message: string) => void;
}

export class SettingsSync {
  private readonly ds: DataSource;
  private readonly product: ProductId;
  private readonly mock: boolean;
  private readonly toast: (message: string) => void;
  private unsubs: (() => void)[] = [];
  private debounceTimer: ReturnType<typeof setTimeout> | undefined;
  /** Per-KEY dirty flags: a theme change must not re-upload every drawing. */
  private pendingUi = false;
  private pendingDrawings = false;
  private started = false;

  constructor(ds: DataSource, product: ProductId, options: SettingsSyncOptions) {
    this.ds = ds;
    this.product = product;
    this.mock = options.mock;
    this.toast = options.toast;
  }

  /**
   * On login: fetch both server values and let them REPLACE local (server wins).
   * ONE `get_settings` — reads are not size-checked, so batching them is safe here
   * in a way that batching the WRITES is not.
   */
  async hydrate(): Promise<void> {
    if (this.mock) return; // localStorage only — persist middleware already hydrated
    try {
      const reply = await this.ds.request<{ entries?: Record<string, unknown> }>(
        this.product,
        'get_settings',
        { keys: [BLOB_KEY, DRAWINGS_KEY] },
      );
      const raw = reply?.entries?.[BLOB_KEY];
      if (raw !== undefined) {
        const parsed = parseUiSettings(raw);
        if (parsed) applyBlob(parsed);
        else this.toast('Settings were incompatible; defaults loaded');
      }
      const rawDrawings = reply?.entries?.[DRAWINGS_KEY];
      if (rawDrawings !== undefined) {
        const parsed = parseDrawings(rawDrawings);
        if (parsed) applyDrawings(parsed);
        // Local drawings are hand-drawn work — an unreadable server value keeps
        // them rather than clearing the canvas.
        else this.toast('Saved drawings were incompatible; your local ones were kept');
      }
    } catch {
      this.toast('Settings unavailable; defaults loaded');
    }
    if (this.pendingUi || this.pendingDrawings) this.push();
  }

  /** After hydrate: mirror local store changes to the server, debounced 1s. */
  start(): void {
    if (this.started) return;
    this.started = true;
    if (this.mock) return; // no server sync in mock
    const onChange = () => this.schedulePush('ui');
    this.unsubs.push(useThemeStore.subscribe(onChange));
    this.unsubs.push(useUiStore.subscribe(onChange));
    this.unsubs.push(useChartSettingsStore.subscribe(onChange));
    this.unsubs.push(useOverlaySettingsStore.subscribe(onChange));
    this.unsubs.push(useEventFiltersStore.subscribe(onChange));
    this.unsubs.push(usePeekStore.subscribe(onChange));
    this.unsubs.push(useCollapseStore.subscribe(onChange));
    this.unsubs.push(
      useNotificationsStore.subscribe((s, prev) => {
        if (sharedNotificationsDiffer(s.settings, prev.settings)) onChange();
      }),
    );
    this.unsubs.push(useDrawingsStore.subscribe(() => this.schedulePush('drawings')));
  }

  private schedulePush(key: 'ui' | 'drawings'): void {
    if (key === 'ui') this.pendingUi = true;
    else this.pendingDrawings = true;
    clearTimeout(this.debounceTimer);
    this.debounceTimer = setTimeout(() => this.push(), DEBOUNCE_MS);
  }

  /**
   * TWO independent calls, never one `entries` map with both keys. `set_settings`
   * size-checks every value before writing any of them, so a shared call lets an
   * over-cap drawings value abort the preferences write as collateral.
   */
  private push(): void {
    if (this.mock) return;
    if (this.pendingUi) {
      this.pushKey(BLOB_KEY, collectBlob(), () => {
        this.pendingUi = false;
      });
    }
    if (this.pendingDrawings) {
      this.pushKey(DRAWINGS_KEY, collectDrawings(), () => {
        this.pendingDrawings = false;
      });
    }
  }

  private pushKey(key: string, value: unknown, onSent: () => void): void {
    void this.ds
      .request(this.product, 'set_settings', { entries: { [key]: value } })
      .then(onSent)
      .catch(() => {
        // Keep the newest unsent value; retry on the next change / hydrate.
      });
  }

  stop(): void {
    clearTimeout(this.debounceTimer);
    for (const u of this.unsubs) u();
    this.unsubs = [];
    this.started = false;
  }
}
