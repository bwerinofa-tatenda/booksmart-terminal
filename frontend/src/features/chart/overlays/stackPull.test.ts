import { describe, expect, it } from 'vitest';
import type { StackPullGear } from '../../../store/overlaySettings';
import { composeStackPull } from './stackPull';
import type { MarkerLive } from './data';

const gear = (over: Partial<StackPullGear> = {}): StackPullGear => ({
  lookbackMin: 30,
  maxMarks: 50,
  atKeyLevelOnly: false,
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
  it('one mark per tick-rounded price — newest wins', () => {
    const markers = [
      m({ ts: 100, price: 2650.0, side: 'stack', volumeDelta: 640 }),
      m({ ts: 200, price: 2650.02, side: 'pull', volumeDelta: -280 }), // same tick, newer
    ];
    const out = composeStackPull({ markers, gear: gear(), tickSize: 0.1, nowSec: 300 });
    expect(out).toHaveLength(1);
    expect(out[0].side).toBe('pull');
    expect(out[0].lab).toBe('−280');
    expect(out[0].px).toBe(2650.02);
    expect(out[0].t).toBe(200); // event ts carried — the engine anchors the mark's bar
  });

  it('drops marks older than the lookback window', () => {
    const markers = [m({ ts: 100 }), m({ ts: 5000, price: 2660 })];
    // lookback 30min = 1800s; nowSec 3600 → cutoff 1800 → the ts:100 mark is stale.
    const out = composeStackPull({ markers, gear: gear(), tickSize: 0.1, nowSec: 3600 });
    expect(out).toHaveLength(1);
    expect(out[0].px).toBe(2660);
  });

  it('caps to maxMarks (newest-first)', () => {
    const markers = [
      m({ ts: 100, price: 2650 }),
      m({ ts: 200, price: 2651 }),
      m({ ts: 300, price: 2652 }),
    ];
    const out = composeStackPull({ markers, gear: gear({ maxMarks: 2 }), tickSize: 0.1, nowSec: 400 });
    expect(out).toHaveLength(2);
    expect(out.map((o) => o.px).sort()).toEqual([2651, 2652]); // the two newest
  });

  it('atKeyLevelOnly filters non-key-level markers', () => {
    const markers = [m({ price: 2650, atKeyLevel: false }), m({ ts: 1100, price: 2651, atKeyLevel: true })];
    const out = composeStackPull({ markers, gear: gear({ atKeyLevelOnly: true }), tickSize: 0.1, nowSec: 1200 });
    expect(out).toHaveLength(1);
    expect(out[0].px).toBe(2651);
  });
});
