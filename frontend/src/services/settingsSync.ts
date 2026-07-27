/**
 * Settings sync (D17). localStorage persistence is the per-store `persist`
 * middleware; THIS layer is the SERVER blob (`ui.v1`) sync on top.
 *
 * Order (§5 P2): persist-middleware localStorage hydrate → first render → on
 * login `get_settings` → server value REPLACES local (server wins at hydrate) →
 * thereafter every store change debounced 1s into one `set_settings
 * {entries:{"ui.v1": blob}}` (last-writer wins). Mock mode: localStorage only,
 * NO settings RPC.
 *
 * Malformed / unknown-version blob → keep defaults + toast; request failure →
 * keep local + toast (GPT review).
 */

import { PRODUCTS, type ProductId } from '../products/registry';
import { useChartSettingsStore, withChartDefaults, type ProductChartSettings } from '../store/chartSettings';
import { COLLAPSE_REV, useCollapseStore } from '../store/collapse';
import {
  useEventFiltersStore,
  withEventFilterDefaults,
  type ProductEventFilter,
} from '../store/eventFilters';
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
  type ThemePref,
  type UpDown,
} from '../store/theme';
import { useUiStore } from '../store/ui';
import { isObject } from '../lib/guard';
import { UI_SETTINGS_VERSION, type UiScalePct, type UiSettingsV1 } from '../types/settings';
import type { DataSource } from './datasource/DataSource';

const PRODUCT_IDS: readonly ProductId[] = PRODUCTS.map((p) => p.id);

const BLOB_KEY = 'ui.v1';
const DEBOUNCE_MS = 1000;

const THEME_PREFS: readonly ThemePref[] = ['system', 'dark', 'light'];
const ACCENTS: readonly Accent[] = ['gold', 'ice', 'violet', 'slate', 'green'];
const UPDOWNS: readonly UpDown[] = ['classic', 'cb'];
const CHTEXTS: readonly ChText[] = ['xs', 's', 'm', 'l', 'xl'];
const UI_SCALES: readonly UiScalePct[] = [90, 100, 110];
const PEEK_POSITIONS = ['top', 'bottom'] as const;

/** Assemble the `ui.v1` blob from the constituent per-store slices. */
export function collectBlob(): UiSettingsV1 {
  const t = useThemeStore.getState();
  const p = usePeekStore.getState();
  return {
    version: UI_SETTINGS_VERSION,
    theme: { theme: t.theme, accent: t.accent, updown: t.updown, chtext: t.chtext, tint: t.tint },
    ui: { uiScalePct: useUiStore.getState().uiScalePct },
    chartSettings: { ...useChartSettingsStore.getState().byProduct },
    overlaySettings: { ...useOverlaySettingsStore.getState().byProduct },
    eventFilters: { ...useEventFiltersStore.getState().byProduct },
    peek: { show: p.show, position: p.position },
    collapse: useCollapseStore.getState().collapsed,
    collapseRev: COLLAPSE_REV,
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
  if (isObject(blob.eventFilters)) {
    const cur = useEventFiltersStore.getState().byProduct;
    const next = { ...cur };
    for (const id of PRODUCT_IDS) {
      const v = blob.eventFilters[id];
      if (isObject(v)) next[id] = withEventFilterDefaults(v as Partial<ProductEventFilter>);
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
  private pendingDirty = false;
  private started = false;

  constructor(ds: DataSource, product: ProductId, options: SettingsSyncOptions) {
    this.ds = ds;
    this.product = product;
    this.mock = options.mock;
    this.toast = options.toast;
  }

  /** On login: fetch the server blob and let it REPLACE local (server wins). */
  async hydrate(): Promise<void> {
    if (this.mock) return; // localStorage only — persist middleware already hydrated
    try {
      const reply = await this.ds.request<{ entries?: Record<string, unknown> }>(
        this.product,
        'get_settings',
        { keys: [BLOB_KEY] },
      );
      const raw = reply?.entries?.[BLOB_KEY];
      if (raw !== undefined) {
        const parsed = parseUiSettings(raw);
        if (parsed) applyBlob(parsed);
        else this.toast('Settings were incompatible; defaults loaded');
      }
    } catch {
      this.toast('Settings unavailable; defaults loaded');
    }
    if (this.pendingDirty) this.push();
  }

  /** After hydrate: mirror local store changes to the server, debounced 1s. */
  start(): void {
    if (this.started) return;
    this.started = true;
    if (this.mock) return; // no server sync in mock
    const onChange = () => this.schedulePush();
    this.unsubs.push(useThemeStore.subscribe(onChange));
    this.unsubs.push(useUiStore.subscribe(onChange));
    this.unsubs.push(useChartSettingsStore.subscribe(onChange));
    this.unsubs.push(useOverlaySettingsStore.subscribe(onChange));
    this.unsubs.push(useEventFiltersStore.subscribe(onChange));
    this.unsubs.push(usePeekStore.subscribe(onChange));
    this.unsubs.push(useCollapseStore.subscribe(onChange));
  }

  private schedulePush(): void {
    this.pendingDirty = true;
    clearTimeout(this.debounceTimer);
    this.debounceTimer = setTimeout(() => this.push(), DEBOUNCE_MS);
  }

  private push(): void {
    if (this.mock) return;
    void this.ds
      .request(this.product, 'set_settings', { entries: { [BLOB_KEY]: collectBlob() } })
      .then(() => {
        this.pendingDirty = false;
      })
      .catch(() => {
        // Keep the newest unsent blob; retry on the next change / hydrate.
      });
  }

  stop(): void {
    clearTimeout(this.debounceTimer);
    for (const u of this.unsubs) u();
    this.unsubs = [];
    this.started = false;
  }
}
