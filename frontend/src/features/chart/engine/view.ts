/**
 * Index-based viewport math — a VERBATIM port of the mockup `<script>` view
 * logic (`viewLive`, the `draw()` clamp, the wheel zoom/pan handlers), extracted
 * as pure functions. `view = {off, cnt}` indexes the aggregated buffer; nothing
 * here reads pixels or React state.
 */

import type { ViewState } from './types';

/** Minimum visible bars when zooming (mockup wheel `Math.max(30, …)`). */
export const MIN_VISIBLE = 30;
/** Zoom factor per wheel step (D12); shared with the toolbar zoom buttons (P4). */
export const ZOOM_FACTOR = 1.18;
/** Pan fraction of the visible window per wheel step (D12); shared with the control-bar pan buttons (U1). */
export const PAN_FRACTION = 0.08;

/**
 * Initial/return view (mockup `viewLive`, plan pin `cnt = max(30, round(n·0.6))`):
 * the chart opens AT the live edge with ~60% of the buffer visible.
 */
export function viewLive(n: number): ViewState {
  if (n <= 0) return { off: 0, cnt: 0 };
  const cnt = Math.max(MIN_VISIBLE, Math.round(n * 0.6));
  const c = Math.min(cnt, n);
  return { off: Math.max(0, n - c), cnt: c };
}

/**
 * Clamp a view to the buffer (mockup `draw()` head): `cnt ≤ n`, `off ∈ [0, n−cnt]`.
 * `cnt === 0` means "fit all" → the full buffer.
 */
export function clampView(view: ViewState, n: number): ViewState {
  if (n <= 0) return { off: 0, cnt: 0 };
  const cnt = view.cnt > 0 ? Math.min(view.cnt, n) : n;
  const off = Math.max(0, Math.min(view.off, n - cnt));
  return { off, cnt };
}

/** True when the newest bar is visible (drives the return-to-live chip). */
export function isAtLive(view: ViewState, n: number): boolean {
  if (n <= 0) return true;
  const { off, cnt } = clampView(view, n);
  return off + cnt >= n;
}

/**
 * Cursor-anchored zoom (mockup wheel `zoom` branch, D12): `fx` = cursor fraction
 * across the plot width, zoom factor 1.18/step, min 30 bars.
 */
export function zoomView(view: ViewState, n: number, fx: number, zoomOut: boolean): ViewState {
  const cur = clampView(view, n);
  const f = Math.min(1, Math.max(0, fx));
  const anchor = cur.off + f * cur.cnt;
  const nc = Math.round(Math.min(n, Math.max(MIN_VISIBLE, cur.cnt * (zoomOut ? ZOOM_FACTOR : 1 / ZOOM_FACTOR))));
  const off = Math.round(anchor - f * nc);
  return clampView({ off, cnt: nc }, n);
}

/** Pan the time scale (mockup wheel `pan` branch, D12): 8% of the window per step. */
export function panView(view: ViewState, n: number, direction: number): ViewState {
  const cur = clampView(view, n);
  const off = cur.off + Math.sign(direction) * Math.max(1, Math.round(cur.cnt * PAN_FRACTION));
  return clampView({ off, cnt: cur.cnt }, n);
}

/**
 * Shift the view to preserve the visible time range after `added` bars are
 * prepended at the FRONT of the buffer (scroll-back). Trivial under the
 * index-based viewport: the same newest bars stay visible when `off += added`.
 */
export function shiftForPrepend(view: ViewState, added: number): ViewState {
  return { off: view.off + added, cnt: view.cnt };
}

/**
 * Follow the live edge after `n` grew (a new bar formed) while the view WAS at
 * live: keep the newest bar visible (`off = n − cnt`). If the view was scrolled
 * back, it is left untouched.
 */
export function followLive(view: ViewState, prevN: number, n: number): ViewState {
  const wasLive = isAtLive(view, prevN);
  if (!wasLive) return clampView(view, n);
  const cnt = view.cnt > 0 ? Math.min(view.cnt, n) : n;
  return { off: Math.max(0, n - cnt), cnt };
}
