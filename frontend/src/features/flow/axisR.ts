/**
 * Axis-R verdicts (D15) — computed client-side per timeframe from the DELTA
 * payload. This is the ONE file that owns the floor constants (plan §1 D15).
 *
 * Rules (D15):
 *  - skip if `window_fill_pct < 0.5`               → "—"
 *  - low-signal if `|delta| < floor[tf]` OR `|returns_points| < 2.0`
 *    (or `returns_points` is null — the axis can't be evaluated) → muted "·"
 *  - else `sign(delta) === sign(returns_points)`   → "✓ REWARDED"
 *          else "✗ UNREW (BUY|SELL)" (side = delta's sign)
 */

import type { DeltaTimeframeKey, DeltaTimeframeRow } from '../../types/events';

/** Per-timeframe |delta| floor below which the verdict is low-signal (D15). */
export const AXIS_R_FLOORS: Record<DeltaTimeframeKey, number> = {
  '5m': 150,
  '10m': 200,
  '15m': 250,
  '30m': 300,
  '1h': 400,
  '4h': 800,
  '8h': 800,
};

/** Minimum |returns_points| for a signal to be evaluable (D15). */
const RETURNS_FLOOR = 2.0;

export type AxisRVerdict =
  | { kind: 'skip' } // window unfilled → "—"
  | { kind: 'low' } // low-signal → "·"
  | { kind: 'rewarded' } // ✓ REWARDED
  | { kind: 'unrewarded'; side: 'BUY' | 'SELL' }; // ✗ UNREW (side)

export function axisRVerdict(tf: DeltaTimeframeKey, row: DeltaTimeframeRow): AxisRVerdict {
  if (row.window_fill_pct < 0.5) return { kind: 'skip' };
  const rp = row.returns_points;
  // returns_points is nullable (persisted subset drops it) — an absent axis is
  // low-signal, never coerced to 0.
  if (rp === null || Math.abs(row.delta) < AXIS_R_FLOORS[tf] || Math.abs(rp) < RETURNS_FLOOR) {
    return { kind: 'low' };
  }
  const rewarded = Math.sign(row.delta) === Math.sign(rp);
  if (rewarded) return { kind: 'rewarded' };
  return { kind: 'unrewarded', side: row.delta >= 0 ? 'BUY' : 'SELL' };
}

/** Long verdict label + color class for the delta table AXIS R cell. */
export function axisRLong(v: AxisRVerdict): { text: string; cls: string } {
  switch (v.kind) {
    case 'skip':
      return { text: '—', cls: 'low' };
    case 'low':
      return { text: '·', cls: 'low' };
    case 'rewarded':
      return { text: '✓ REWARDED', cls: 'up vd' };
    case 'unrewarded':
      return { text: `✗ UNREW (${v.side})`, cls: 'dn vd' };
  }
}

/** Short verdict for the strip Δ chip: ✓R / ✗U / · / —. */
export function axisRShort(v: AxisRVerdict): { text: string; cls: string } {
  switch (v.kind) {
    case 'skip':
      return { text: '—', cls: '' };
    case 'low':
      return { text: '·', cls: '' };
    case 'rewarded':
      return { text: '✓R', cls: 'up' };
    case 'unrewarded':
      return { text: '✗U', cls: 'dn' };
  }
}
