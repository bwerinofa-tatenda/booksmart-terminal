/**
 * `placementPath` (§5W2 P15) — the tolerant parser + guarded display derivations + excursion
 * geometry for the `placement_path` telemetry (signals/path_metrics.py §1.11). Asserts the
 * REAL producer dict parses, partial/malformed input degrades per-field (never throws), and
 * every zero-denominator / inverted-zone / negative-excursion guard (flag 3) holds.
 */

import { describe, expect, it } from 'vitest';
import {
  buildExcursionBar,
  entryZoneMid,
  farthestTargetPrice,
  parsePlacementPath,
  type PlacementView,
  rMultiple,
  t1Capture,
} from './placementPath';

/** A REAL-shape ACTIVE placement_path (path_metrics.py initial dict + mutated extrema). */
const REAL_ACTIVE = {
  version: 1,
  state: 'ACTIVE',
  emitted_at: '2026-07-16T13:00:00',
  emission_price: 2650,
  entry_zone_low: 2649.9,
  entry_zone_high: 2650.1,
  activation_at: '2026-07-16T13:01:00',
  activation_price: 2650,
  last_sample_at: '2026-07-16T13:20:00',
  last_sample_price: 2665,
  sample_count: 1140,
  min_price: 2647,
  min_at: '2026-07-16T13:05:00',
  max_price: 2665,
  max_at: '2026-07-16T13:19:00',
  mfe_points: 15,
  mfe_ticks: 150,
  mae_points: 3,
  mae_ticks: 30,
  planned_risk_points: 10,
  planned_risk_ticks: 100,
  t1_reward_points: 10,
  t1_reward_ticks: 100,
  target_crosses: [
    { index: 0, planned_price: 2660, first_cross_at: '2026-07-16T13:10:00', first_cross_price: 2660 },
    { index: 1, planned_price: 2670, first_cross_at: null, first_cross_price: null },
    { index: 2, planned_price: 2680, first_cross_at: null, first_cross_price: null },
  ],
  terminal_at: null,
  terminal_price: null,
  terminal_reason: null,
};

describe('parsePlacementPath — real shape / tolerance', () => {
  it('parses the full ACTIVE dict verbatim', () => {
    const v = parsePlacementPath(REAL_ACTIVE);
    expect(v).not.toBeNull();
    expect(v?.state).toBe('ACTIVE');
    expect(v?.activationPrice).toBe(2650);
    expect(v?.activationAt).toBe('2026-07-16T13:01:00');
    expect(v?.minPrice).toBe(2647);
    expect(v?.maxPrice).toBe(2665);
    expect(v?.mfePoints).toBe(15);
    expect(v?.maePoints).toBe(3);
    expect(v?.plannedRiskPoints).toBe(10);
    expect(v?.t1RewardPoints).toBe(10);
    expect(v?.targets).toHaveLength(3);
    expect(v?.targets[0]).toMatchObject({ index: 0, plannedPrice: 2660, crossed: true });
    expect(v?.targets[1].crossed).toBe(false);
  });

  it('absent / non-object / state-less → null (→ NO section)', () => {
    expect(parsePlacementPath(null)).toBeNull();
    expect(parsePlacementPath(undefined)).toBeNull();
    expect(parsePlacementPath(42)).toBeNull();
    expect(parsePlacementPath([])).toBeNull();
    expect(parsePlacementPath({ mfe_points: 3 })).toBeNull(); // no `state`
  });

  it('a PARTIAL dict (state only) parses; missing numerics → null (→ "—")', () => {
    const v = parsePlacementPath({ state: 'PENDING_ENTRY' });
    expect(v).not.toBeNull();
    expect(v?.state).toBe('PENDING_ENTRY');
    expect(v?.activationPrice).toBeNull();
    expect(v?.mfePoints).toBeNull();
    expect(v?.targets).toEqual([]);
  });

  it('unknown state is kept verbatim (renders a neutral badge)', () => {
    expect(parsePlacementPath({ state: 'WEIRD_STATE' })?.state).toBe('WEIRD_STATE');
  });

  it('malformed target_crosses entries are skipped; a target is crossed only with an ISO first_cross_at', () => {
    const v = parsePlacementPath({
      state: 'ACTIVE',
      target_crosses: [
        42,
        { index: 0, planned_price: 2660, first_cross_at: '', first_cross_price: null }, // empty ⇒ not crossed
        { index: 1, planned_price: 'nan', first_cross_at: '2026-07-16T13:10:00' },
      ],
    });
    expect(v?.targets).toHaveLength(2);
    expect(v?.targets[0]).toMatchObject({ plannedPrice: 2660, crossed: false });
    expect(v?.targets[1]).toMatchObject({ plannedPrice: null, crossed: true });
  });
});

describe('guarded display derivations (mirror the frozen plan formulas)', () => {
  it('rMultiple = mfe / planned_risk; null when risk is 0 / absent or mfe absent', () => {
    expect(rMultiple(15, 10)).toBe(1.5);
    expect(rMultiple(15, 0)).toBeNull(); // zero-denominator guard
    expect(rMultiple(15, null)).toBeNull(); // planned risk absent → omit R
    expect(rMultiple(null, 10)).toBeNull();
  });

  it('t1Capture = t1_reward / max(mfe, ε); null when mfe ≤ 0 / absent or t1 absent', () => {
    expect(t1Capture(10, 20)).toBeCloseTo(0.5); // 50%
    expect(t1Capture(10, 5)).toBeCloseTo(2.0); // 200% (MFE fell short of T1)
    expect(t1Capture(10, 0)).toBeNull(); // mfe 0 → undefined, NOT an absurd ε magnitude
    expect(t1Capture(10, -3)).toBeNull(); // negative excursion guard
    expect(t1Capture(null, 20)).toBeNull();
    expect(t1Capture(10, null)).toBeNull();
  });

  it('entryZoneMid + farthestTargetPrice', () => {
    expect(entryZoneMid({ entryZoneLow: 2649, entryZoneHigh: 2651 } as PlacementView)).toBe(2650);
    expect(entryZoneMid({ entryZoneLow: null, entryZoneHigh: 2651 } as PlacementView)).toBeNull();
    const ts = [{ plannedPrice: 2660 }, { plannedPrice: 2680 }, { plannedPrice: null }];
    expect(farthestTargetPrice(ts, true)).toBe(2680); // LONG → max
    expect(farthestTargetPrice(ts, false)).toBe(2660); // SHORT → min
    expect(farthestTargetPrice([], true)).toBeNull();
  });
});

describe('buildExcursionBar — geometry + clamping', () => {
  const view = parsePlacementPath(REAL_ACTIVE) as PlacementView;

  function mustBar(v: PlacementView, opts: Parameters<typeof buildExcursionBar>[1]) {
    const bar = buildExcursionBar(v, opts);
    if (bar === null) throw new Error('expected a drawable bar');
    return bar;
  }

  it('LONG: stop-left/target-right, MFE toward target, MAE toward stop', () => {
    const bar = mustBar(view, { isLong: true, stop: 2640, entry: 2650, target: 2680 });
    const at = (k: string) => bar.ticks.find((t) => t.kind === k);
    expect(at('stop')?.pct).toBe(0);
    expect(at('entry')?.pct).toBeCloseTo(25); // (2650-2640)/40
    expect(at('mfe')?.pct).toBeCloseTo(62.5); // max 2665
    expect(at('mae')?.pct).toBeCloseTo(17.5); // min 2647
    const targets = bar.ticks.filter((t) => t.kind === 'target');
    expect(targets.map((t) => t.pct)).toEqual([50, 75, 100]);
    expect(targets[0].crossed).toBe(true); // T1 crossed
    expect(targets[1].crossed).toBe(false);
  });

  it('SHORT: unified axis keeps favorable (min) toward the target edge', () => {
    const short = parsePlacementPath({
      ...REAL_ACTIVE,
      min_price: 2635,
      max_price: 2653,
      target_crosses: [{ index: 0, planned_price: 2640, first_cross_at: '2026-07-16T13:10:00' }],
    }) as PlacementView;
    const bar = mustBar(short, { isLong: false, stop: 2660, entry: 2650, target: 2620 });
    const at = (k: string) => bar.ticks.find((t) => t.kind === k);
    expect(at('stop')?.pct).toBe(0);
    expect(at('entry')?.pct).toBeCloseTo(25);
    expect(at('mfe')?.pct).toBeCloseTo(62.5); // min 2635 (favorable down)
    expect(at('mae')?.pct).toBeCloseTo(17.5); // max 2653 (adverse up)
  });

  it('clamps ticks beyond the [stop, target] domain to the nearest edge', () => {
    const beyond = parsePlacementPath({ ...REAL_ACTIVE, max_price: 2690, min_price: 2630 }) as PlacementView;
    const bar = mustBar(beyond, { isLong: true, stop: 2640, entry: 2650, target: 2680 });
    expect(bar.ticks.find((t) => t.kind === 'mfe')?.pct).toBe(100); // 2690 → clamp right
    expect(bar.ticks.find((t) => t.kind === 'mae')?.pct).toBe(0); // 2630 → clamp left
  });

  it('undrawable geometry → null (no stop / no target / degenerate span)', () => {
    expect(buildExcursionBar(view, { isLong: true, stop: null, entry: 2650, target: 2680 })).toBeNull();
    expect(buildExcursionBar(view, { isLong: true, stop: 2640, entry: 2650, target: null })).toBeNull();
    expect(buildExcursionBar(view, { isLong: true, stop: 2650, entry: 2650, target: 2650 })).toBeNull();
  });

  it('PENDING (no activation/extrema) → bar has stop/entry/targets but no MFE/MAE ticks', () => {
    const pending = parsePlacementPath({
      state: 'PENDING_ENTRY',
      target_crosses: [{ index: 0, planned_price: 2660, first_cross_at: null }],
    }) as PlacementView;
    const bar = mustBar(pending, { isLong: true, stop: 2640, entry: 2650, target: 2660 });
    expect(bar.ticks.some((t) => t.kind === 'mfe')).toBe(false);
    expect(bar.ticks.some((t) => t.kind === 'mae')).toBe(false);
    expect(bar.ticks.some((t) => t.kind === 'stop')).toBe(true);
    expect(bar.ticks.filter((t) => t.kind === 'target')).toHaveLength(1);
  });
});
