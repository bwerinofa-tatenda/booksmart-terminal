/**
 * Server-persisted UI settings blob (D17). ONE server entry keyed `"ui.v1"`
 * (§4.6) aggregates the per-store persisted slices. KEYS are the plan's blob
 * shape (§5 P2 settingsSync): `{theme, ui, chartSettings, overlaySettings, peek,
 * collapse}`; field-level typing borrows GPT's review.
 *
 * NOTE (plan governs): localStorage persistence is per-store `persist` middleware
 * (`booksmart.theme`, `booksmart.ui`, `booksmart.collapse`, …), NOT a single
 * localStorage blob — so there is no `booksmart.theme → booksmart.ui.v1`
 * localStorage migration (the theme store keeps its own key). This blob is a
 * SERVER concept assembled/applied by `services/settingsSync.ts`.
 *
 * Slices built in later phases (`chartSettings` P4, `overlaySettings` P4b,
 * `peek` P3) are optional here; each phase extends `settingsSync` to sync them.
 */

import type { ProductChartSettings } from '../store/chartSettings';
import type { Drawing } from '../store/drawings';
import type { ProductEventFilter } from '../store/eventFilters';
import type { SharedNotificationSettings } from '../store/notifications';
import type { ProductOverlaySettings } from '../store/overlaySettings';
import type { Accent, ChText, Scheme, ThemePref, UpDown } from '../store/theme';

interface ThemeSettings {
  theme: ThemePref;
  accent: Accent;
  updown: UpDown;
  chtext: ChText;
  /** product tint (D25) — optional for back-compat with pre-P3 blobs. */
  tint?: boolean;
  /** colour scheme (2026-07-28) — optional: a blob written before the axis
   *  existed simply lacks it, and the applier then leaves the store's `house`. */
  scheme?: Scheme;
}

export type UiScalePct = 90 | 100 | 110;

interface UiScaleSettings {
  uiScalePct: UiScalePct;
}

export interface PeekSettings {
  show: boolean;
  position: 'top' | 'bottom';
}

type CollapseSettings = Record<string, boolean>;

/** Current settings schema version. Any other value → defaults + toast. */
export const UI_SETTINGS_VERSION = 1;

export interface UiSettingsV1 {
  version: typeof UI_SETTINGS_VERSION;
  theme?: ThemeSettings;
  ui?: UiScaleSettings;
  /** per-product chart defaults (D12), keyed by product id. */
  chartSettings?: Partial<Record<string, ProductChartSettings>>;
  /** per-product overlay settings (D9–D12), keyed by product id. */
  overlaySettings?: Partial<Record<string, ProductOverlaySettings>>;
  /** per-product EVENTS tape filters (B10/B11), keyed by product id. Optional —
   *  blobs written before the slice existed simply lack it. */
  eventFilters?: Partial<Record<string, ProductEventFilter>>;
  /** the EVENT_FILTERS_VERSION `eventFilters` was written at. Absent means the blob
   *  predates this field, which is v1 — and the difference matters, because the
   *  allowlist in `withEventFilterDefaults` cannot tell a kind added after the blob
   *  was written from one the operator turned off. Same role as `collapseRev`. */
  eventFiltersRev?: number;
  peek?: PeekSettings;
  collapse?: CollapseSettings;
  /** collapse schema rev (store/collapse.ts COLLAPSE_REV) — `collapse` is applied
   *  only when this matches; absent (pre-reset blob) → collapse ignored. */
  collapseRev?: number;
  /** desktop notification choices, without the master switch, which stays on the
   *  device. Optional: an older blob lacks it, and the applier then leaves the
   *  local value standing. */
  notifications?: SharedNotificationSettings;
}

/** Current drawings schema version. Any other value → keep local + toast. */
export const DRAWINGS_SETTINGS_VERSION = 1;

/**
 * Chart drawings — a SECOND server entry keyed `"drawings.v1"`, deliberately not
 * part of `UiSettingsV1` (spec §4). Drawings are the only setting that grows with
 * use, so they get their own 64 KiB budget instead of sharing the preferences one.
 */
export interface DrawingsSettingsV1 {
  version: typeof DRAWINGS_SETTINGS_VERSION;
  /** per-product drawing lists, keyed by product id. */
  byProduct?: Partial<Record<string, readonly Drawing[]>>;
}
