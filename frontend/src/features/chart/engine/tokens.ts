/**
 * Token reading + small render helpers — ported from the mockup `<script>`
 * (`tok`, `mix`). Tokens are read via `getComputedStyle` PER DRAW (D25) so a
 * theme/accent attribute flip is reflected without rebuilding the engine.
 */

import type { ChartTokens } from './types';

/** Read a CSS custom property off `:root` (mockup `tok`). */
function tok(name: string): string {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

/**
 * `#rrggbb` + alpha → `rgba(...)` (mockup `mix`). Tolerates a non-hex token by
 * returning a transparent grey (the mockup falls back to `#888888`).
 */
export function mix(hex: string, alpha: number): string {
  if (!hex.startsWith('#') || hex.length < 7) {
    return `rgba(136,136,136,${alpha})`;
  }
  const n = parseInt(hex.slice(1, 7), 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${alpha})`;
}

/** Read the chart's colour tokens once for a draw (mockup `draw()` `C`). */
export function readTokens(): ChartTokens {
  return {
    bg: tok('--bg0'),
    line: tok('--line-soft'),
    ink: tok('--ink'),
    mid: tok('--ink-mid'),
    low: tok('--ink-low'),
    bull: tok('--bull'),
    bear: tok('--bear'),
    acc: tok('--accent'),
    bg3: tok('--bg3'),
    warn: tok('--warn'),
  };
}
