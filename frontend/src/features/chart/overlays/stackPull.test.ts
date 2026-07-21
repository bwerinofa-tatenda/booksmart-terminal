import { describe, expect, it } from 'vitest';
import type { StackPullGear } from '../../../store/overlaySettings';
import { composeStackPull } from './stackPull';
import type { MarkerLive } from './data';

const gear = (over: Partial<StackPullGear> = {}): StackPullGear => ({
  lookbackMin: 30,
  maxMarks: 50,
  atKeyLevelOnly: false,
  minSize: 0,
  ...over,
});

const m = (over: Partial<MarkerLive>): MarkerLive => ({
  ts: 1000,
  price: 2650,
  side: 'stack',
  volumeDelta: 640,
  atKeyLevel: false,
  ...over,
});

describe('composeStackPull', () => {
  it('emits EVERY in-lookback event with its raw signed size (clustering is draw-side)', () => {
    const markers = [
      m({ ts: 100, price: 2650.0, side: 'stack', volumeDelta: 640 }),
      m({ ts: 200, price: 2650.02, side: 'pull', volumeDelta: -280 }), // same tick price — BOTH kept
    ];
    const out = composeStackPull({ markers, gear: gear(), nowSec: 300 });
    expect(out).toHaveLength(2);
    expect(out[0]).toEqual({ px: 2650.02, side: 'pull', dv: -280, t: 200 }); // newest first
    expect(out[1]).toEqual({ px: 2650.0, side: 'stack', dv: 640, t: 100 });
  });

  it('drops marks older than the lookback window', () => {
    const markers = [m({ ts: 100 }), m({ ts: 5000, price: 2660 })];
    // lookback 30min = 1800s; nowSec 3600 → cutoff 1800 → the ts:100 mark is stale.
    const out = composeStackPull({ markers, gear: gear(), nowSec: 3600 });
    expect(out).toHaveLength(1);
    expect(out[0].px).toBe(2660);
  });

  it('does NOT cap by maxMarks — the cap is applied to CLUSTERS in the draw pass', () => {
    const markers = [
      m({ ts: 100, price: 2650 }),
      m({ ts: 200, price: 2651 }),
      m({ ts: 300, price: 2652 }),
    ];
    const out = composeStackPull({ markers, gear: gear({ maxMarks: 2 }), nowSec: 400 });
    expect(out).toHaveLength(3); // all emitted despite maxMarks: 2
    expect(out.map((o) => o.px)).toEqual([2652, 2651, 2650]); // newest-first
  });

  it('atKeyLevelOnly filters non-key-level markers', () => {
    const markers = [m({ price: 2650, atKeyLevel: false }), m({ ts: 1100, price: 2651, atKeyLevel: true })];
    const out = composeStackPull({ markers, gear: gear({ atKeyLevelOnly: true }), nowSec: 1200 });
    expect(out).toHaveLength(1);
    expect(out[0].px).toBe(2651);
  });

  it('does NOT size-filter — minSize gates the cluster NET in the draw pass, not raw events', () => {
    // operator 2026-07-21 "(net) min size": compose emits every event regardless of
    // its individual size; the draw pass drops clusters whose NET is below minSize
    // (so big offsetting pairs netting ~0 vanish, but a tiny lone event that clusters
    // with same-side neighbours into a large net survives).
    const markers = [
      m({ ts: 100, price: 2650, volumeDelta: 5 }), // tiny — still emitted
      m({ ts: 200, price: 2651, volumeDelta: -900 }),
    ];
    const out = composeStackPull({ markers, gear: gear({ minSize: 300 }), nowSec: 300 });
    expect(out.map((o) => o.px)).toEqual([2651, 2650]); // nothing dropped by compose
  });
});
