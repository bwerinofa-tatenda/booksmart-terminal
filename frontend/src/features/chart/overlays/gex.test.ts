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
  it('put_wall ≥ call_wall → walls CLAMPED out of the draw/y-range + logged', () => {
    const warn = vi.spyOn(console, 'warn').mockImplementation(() => undefined);
    const { gex, zg } = composeGex(
      bucket({ call_wall: { strike: 2630, gex: 10 }, put_wall: { strike: 2670, gex: -10 } }),
      GEAR,
    );
    expect(gex).toEqual([]); // both walls excluded — price pane stays readable
    expect(zg).not.toBeNull(); // zero-γ is independent
    expect(warn).toHaveBeenCalledOnce();
    warn.mockRestore();
  });
});
