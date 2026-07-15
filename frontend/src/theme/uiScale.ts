/**
 * UI text scale (D11 r2). The app-wide 90/100/110 setting scales ALL UI-chrome
 * text by driving the ROOT (`html`) font-size, which every chrome `font-size`
 * declaration now expresses in `rem` (px→rem conversion done in the P0/shell CSS).
 *
 * `html{font-size:16px}` is the rem anchor: at 100% every `rem` resolves to the
 * exact original pixel size, so the design is appearance-identical at 100%. The
 * scale is applied as a `data-ui-scale` attribute on `<html>`; `zoom`, CSS
 * transforms and container scaling are FORBIDDEN (they break geometry + future
 * chart pointer coordinates). Chart-canvas text is a SEPARATE path (`data-chtext`)
 * and is untouched by this.
 */

import { useUiStore } from '../store/ui';
import type { UiScalePct } from '../types/settings';

/** The rem anchor: `html{font-size}` at 100%. 1rem === 16px, so `Npx → N/16 rem`. */
export const UI_REM_BASE_PX = 16;

/** Root font-size (px) for each scale step. 100% is the exact rem anchor. */
export const UI_SCALE_ROOT_PX: Record<UiScalePct, number> = {
  90: 14.4,
  100: 16,
  110: 17.6,
};

/** px → rem string against the 16px anchor (build-time helper for the CSS + tests). */
export function pxToRem(px: number): string {
  return `${px / UI_REM_BASE_PX}rem`;
}

/** Apply the scale to `<html>` via `data-ui-scale` (CSS sets the matching root font-size). */
export function applyUiScale(pct: UiScalePct): void {
  document.documentElement.dataset.uiScale = String(pct);
}

/** Apply the persisted scale synchronously (before first paint — no flash). */
export function applyStoredUiScale(): void {
  applyUiScale(useUiStore.getState().uiScalePct);
}

/**
 * Boot the UI-scale runtime. StrictMode-idempotent: applies the current scale and
 * returns a cleanup that unhooks the store subscription.
 */
export function initUiScale(): () => void {
  applyUiScale(useUiStore.getState().uiScalePct);
  return useUiStore.subscribe((s) => {
    applyUiScale(s.uiScalePct);
  });
}
