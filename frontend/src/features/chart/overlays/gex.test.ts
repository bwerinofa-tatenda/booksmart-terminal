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
    pc_ratio: 1,
    ladder: [],
    hedging: { score: 0, direction: 'NEUTRAL', regime: 'NEUTRAL', regime_intensity: 0, components: {} },
    ...over,
  };
}

const GEAR: GexGear = { dte: 'all', showZeroGamma: true };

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
    const { gex, zg } = composeGex(bucket({}), { dte: 'all', showZeroGamma: false });
    expect(gex).toHaveLength(2);
    expect(zg).toBeNull();
  });
  it('null bucket → empty', () => {
    expect(composeGex(null, GEAR)).toEqual({ gex: [], zg: null });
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
