import { afterEach, describe, expect, it, vi } from 'vitest';
import type { GexGear } from '../../../store/overlaySettings';
import type { LadderBucket } from '../../../types/events';
import { __resetGexWarn, composeGex } from './gex';

function bucket(over: Partial<LadderBucket>): LadderBucket {
  return {
    net_gex: 0,
    gross_gex: 0,
    call_wall: { strike: 2670, gex: 50_000 },
    put_wall: { strike: 2630, gex: -40_000 },
    zero_gamma: 2652,
    zero_gamma_status: 'ok',
    pc_ratio: 1,
    ladder: [],
    hedging: { score: 0, direction: 'NEUTRAL', regime: 'NEUTRAL', regime_intensity: 0, components: {} },
    unavailable_reason: null,
    ...over,
  };
}

const GEAR: GexGear = { dte: 'all', showZeroGamma: true, labelWalls: true, labelZeroGamma: true };

afterEach(() => __resetGexWarn());

describe('composeGex — normal orientation (call > put)', () => {
  it('emits both walls (accent) + zero-γ with compact descs', () => {
    const { gex, zg } = composeGex(bucket({}), GEAR);
    expect(gex.map((l) => l.px)).toEqual([2670, 2630]);
    expect(gex[0].d).toBe('CALL WALL · +50k');
    expect(gex[1].d).toBe('PUT WALL · −40k');
    expect(gex.every((l) => l.cls === 'gex')).toBe(true);
    expect(zg).toEqual({ px: 2652, cls: 'zg', d: 'ZERO-Γ' });
  });
  it('showZeroGamma=false hides zero-γ but keeps walls', () => {
    const { gex, zg } = composeGex(bucket({}), { ...GEAR, showZeroGamma: false });
    expect(gex).toHaveLength(2);
    expect(zg).toBeNull();
  });
  it('null bucket → empty', () => {
    expect(composeGex(null, GEAR)).toEqual({ gex: [], zg: null });
  });
});

describe('composeGex — per-category label toggles (DE-42)', () => {
  it('labelWalls=false suppresses the wall chips and leaves zero-gamma alone', () => {
    const { gex, zg } = composeGex(bucket({}), { ...GEAR, labelWalls: false });
    expect(gex.map((l) => l.chip)).toEqual([false, false]);
    expect(zg?.chip).toBeUndefined();
  });
  it('labelZeroGamma=false suppresses the zero-gamma chip but still DRAWS the line', () => {
    // Distinct from showZeroGamma, which removes the level entirely. Suppressing the
    // label must not become a second way of hiding the line.
    const { gex, zg } = composeGex(bucket({}), { ...GEAR, labelZeroGamma: false });
    expect(zg?.px).toBe(2652);
    expect(zg?.chip).toBe(false);
    expect(gex.every((l) => l.chip === undefined)).toBe(true);
  });
  it('labels on leave chip absent rather than true', () => {
    const { gex, zg } = composeGex(bucket({}), { ...GEAR, labelWalls: true, labelZeroGamma: true });
    expect(gex.every((l) => l.chip === undefined)).toBe(true);
    expect(zg?.chip).toBeUndefined();
  });
});

describe('composeGex — inverted-wall guard (carry-in)', () => {
  it('put_wall ≥ call_wall → both walls excluded from the draw + logged', () => {
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => undefined);
    const { gex, zg } = composeGex(
      bucket({ call_wall: { strike: 2630, gex: 10 }, put_wall: { strike: 2670, gex: -10 } }),
      GEAR,
    );
    expect(gex).toEqual([]); // both walls excluded (malformed bucket)
    expect(zg).not.toBeNull(); // zero-γ is independent
    expect(warn).toHaveBeenCalledOnce();
    warn.mockRestore();
  });
});

describe('composeGex \u2014 session-anchored line extent (2026-07-19)', () => {
  it('walls + zero-\u03b3 carry fromTime = the session open', () => {
    const { gex, zg } = composeGex(bucket({}), GEAR, 1_752_000_000);
    expect(gex.map((l) => l.fromTime)).toEqual([1_752_000_000, 1_752_000_000]);
    expect(zg?.fromTime).toBe(1_752_000_000);
  });
  it('no session open -> no fromTime (full-width lines, back-compat)', () => {
    const { gex, zg } = composeGex(bucket({}), GEAR);
    expect(gex.every((l) => l.fromTime === undefined)).toBe(true);
    expect(zg?.fromTime).toBeUndefined();
  });
});

describe('composeGex — top-5 |GEX| field strikes (operator 2026-07-19)', () => {
  it('emits the 5 largest-|gex| non-wall strikes, dimmer + session-anchored, after the walls', () => {
    const ladder = [
      { strike: 2670, gex: 50_000 }, // call wall — excluded
      { strike: 2630, gex: -40_000 }, // put wall — excluded
      { strike: 2660, gex: 30_000 },
      { strike: 2640, gex: -25_000 },
      { strike: 2680, gex: 20_000 },
      { strike: 2650, gex: -15_000 },
      { strike: 2690, gex: 10_000 },
      { strike: 2700, gex: 5_000 }, // 6th — dropped
      { strike: 2710, gex: 0 }, // zero — dropped
    ];
    const { gex } = composeGex(bucket({ ladder }), GEAR, 1_752_000_000);
    expect(gex).toHaveLength(7); // 2 walls + 5 field strikes
    expect(gex[0].d.startsWith('CALL WALL')).toBe(true); // walls stay first
    const tops = gex.filter((l) => l.d.startsWith('GEX'));
    expect(tops.map((l) => l.px)).toEqual([2660, 2640, 2680, 2650, 2690]);
    expect(tops[0].d).toBe('GEX · +30k');
    expect(tops.every((l) => l.alpha === 0.5)).toBe(true); // dimmer than the 0.8 walls
    expect(tops.every((l) => l.fromTime === 1_752_000_000)).toBe(true);
  });

  it('inverted walls still render the field strikes (ladder is independent)', () => {
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => undefined);
    const inverted = bucket({
      call_wall: { strike: 2600, gex: 1 },
      put_wall: { strike: 2650, gex: -1 },
      ladder: [{ strike: 2660, gex: 30_000 }],
    });
    const { gex } = composeGex(inverted, GEAR);
    expect(gex).toHaveLength(1);
    expect(gex[0].d.startsWith('GEX')).toBe(true);
    warn.mockRestore();
  });
});
