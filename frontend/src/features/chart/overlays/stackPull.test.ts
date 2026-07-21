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

  it('caps to maxMarks (newest-first)', () => {
    const markers = [
      m({ ts: 100, price: 2650 }),
      m({ ts: 200, price: 2651 }),
      m({ ts: 300, price: 2652 }),
    ];
    const out = composeStackPull({ markers, gear: gear({ maxMarks: 2 }), nowSec: 400 });
    expect(out).toHaveLength(2);
    expect(out.map((o) => o.px).sort()).toEqual([2651, 2652]); // the two newest
  });

  it('atKeyLevelOnly filters non-key-level markers', () => {
    const markers = [m({ price: 2650, atKeyLevel: false }), m({ ts: 1100, price: 2651, atKeyLevel: true })];
    const out = composeStackPull({ markers, gear: gear({ atKeyLevelOnly: true }), nowSec: 1200 });
    expect(out).toHaveLength(1);
    expect(out[0].px).toBe(2651);
  });

  it('drops below-minSize events, keeps at-threshold (abs(dv) >= minSize)', () => {
    const markers = [
      m({ ts: 100, price: 2650, volumeDelta: 100 }), // abs 100 < 300 → dropped
      m({ ts: 200, price: 2651, volumeDelta: -300 }), // abs 300 >= 300 → kept
      m({ ts: 300, price: 2652, volumeDelta: 500 }), // above → kept
    ];
    const out = composeStackPull({ markers, gear: gear({ minSize: 300 }), nowSec: 400 });
    expect(out.map((o) => o.px)).toEqual([2652, 2651]); // newest-first, 2650 dropped
  });

  it('treats a legacy gear with no minSize as 0 (un-migrated same-version rehydrate)', () => {
    // pre-P1 persisted gears lack `minSize`; the compose read heals it to 0 (keep all).
    const legacy = { lookbackMin: 30, maxMarks: 50, atKeyLevelOnly: false } as StackPullGear;
    const markers = [m({ ts: 100, price: 2650, volumeDelta: 5 }), m({ ts: 200, price: 2651, volumeDelta: -900 })];
    const out = composeStackPull({ markers, gear: legacy, nowSec: 300 });
    expect(out.map((o) => o.px)).toEqual([2651, 2650]); // nothing dropped — absent minSize === 0
  });

  it('below-minSize events do not consume the maxMarks cap', () => {
    const markers = [
      m({ ts: 100, price: 2650, volumeDelta: 400 }), // kept
      m({ ts: 200, price: 2651, volumeDelta: 400 }), // kept
      m({ ts: 300, price: 2652, volumeDelta: 50 }), // newest — dropped, must not eat a slot
    ];
    const out = composeStackPull({ markers, gear: gear({ minSize: 100, maxMarks: 2 }), nowSec: 400 });
    expect(out).toHaveLength(2);
    expect(out.map((o) => o.px)).toEqual([2651, 2650]); // both above-min survive; the dropped newest freed no cap
  });
});
