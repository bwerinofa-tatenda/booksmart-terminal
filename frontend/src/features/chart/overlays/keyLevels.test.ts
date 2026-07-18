import { describe, expect, it } from 'vitest';
import type { KeyLevelsGear } from '../../../store/overlaySettings';
import type { LevelLine } from '../engine/types';
import { composeKeyLevels, type KeyLevelsInput } from './keyLevels';
import { roundToTick } from './format';
import type { KeyLevelLive, VpLive } from './data';

const VP: VpLive = {
  poc: 2650,
  vah: 2655,
  val: 2645,
  sessionHigh: 2660,
  sessionLow: 2640,
  priorDay: { poc: 2648, vah: 2652, val: 2644 },
};

function input(over: Partial<KeyLevelsInput> = {}): KeyLevelsInput {
  const gear: KeyLevelsGear = { density: 'all', showLiquidity: true, showStructural: true, ...over.gear };
  return {
    vp: VP,
    keyLevels: [],
    dailyRows: [],
    naked: new Map(),
    cobBlocks: [],
    anchorPrice: 2650,
    tickSize: 0.1,
    epsilonTicks: 3,
    dayBoundary: null,
    ...over,
    gear,
  };
}

const descOf = (lines: LevelLine[], startsWith: string) => lines.find((l) => l.d.startsWith(startsWith));

describe('composeKeyLevels — structural (VOLUME_PROFILE)', () => {
  it('emits POC/VAH/VAL/session/prior-day with pinned descs + sup/res by anchor', () => {
    const { lines } = composeKeyLevels(input());
    expect(descOf(lines, 'VAH · VALUE EDGE')?.px).toBe(2655);
    expect(descOf(lines, 'VAH · VALUE EDGE')?.cls).toBe('res'); // 2655 > 2650
    expect(descOf(lines, 'VAL')?.cls).toBe('sup'); // 2645 < 2650
    expect(descOf(lines, 'PD POC')?.px).toBe(2648);
    expect(descOf(lines, 'SESSION HIGH')?.px).toBe(2660);
  });

  it('showStructural=false drops structural lines', () => {
    const { lines } = composeKeyLevels(input({ gear: { density: 'all', showStructural: false, showLiquidity: true } }));
    expect(lines).toHaveLength(0);
  });
});

describe('composeKeyLevels — liquidity zones', () => {
  const zones: KeyLevelLive[] = [{ price: 2651, role: 'support', persistencePct: 0.8 }];
  it('desc "{pct}%" only (color encodes side) + role class', () => {
    const { lines } = composeKeyLevels(input({ vp: null, keyLevels: zones }));
    expect(lines).toHaveLength(1);
    expect(lines[0].d).toBe('80%');
    expect(lines[0].cls).toBe('sup');
  });
  it('contested role → warn (con) class', () => {
    const { lines } = composeKeyLevels(
      input({ vp: null, keyLevels: [{ price: 2651, role: 'contested', persistencePct: 0.5 }] }),
    );
    expect(lines[0].cls).toBe('con');
  });
  it('0%-persistence zones never render at any density', () => {
    const dead: KeyLevelLive[] = [{ price: 2651, role: 'support', persistencePct: 0 }];
    for (const density of ['all', 'clustered', 'minimal'] as const) {
      const { lines } = composeKeyLevels(
        input({ vp: null, keyLevels: dead, gear: { density, showLiquidity: true, showStructural: false } }),
      );
      expect(lines).toHaveLength(0);
    }
  });
  it('clustered/minimal drop liquidity zones under 50% persistence; ALL keeps them', () => {
    const mixed: KeyLevelLive[] = [
      { price: 2651, role: 'support', persistencePct: 0.49 },
      { price: 2649, role: 'support', persistencePct: 0.8 },
    ];
    const at = (density: KeyLevelsGear['density']) =>
      composeKeyLevels(
        input({ vp: null, keyLevels: mixed, gear: { density, showLiquidity: true, showStructural: false } }),
      ).lines;
    expect(at('all')).toHaveLength(2); // 0.49 kept at ALL (only 0% is dropped)
    expect(at('clustered').map((l) => l.px)).toEqual([2649]); // sub-50% floored out
    expect(at('minimal').map((l) => l.px)).toEqual([2649]);
  });
});

describe('composeKeyLevels — COB merge (D9) + naked (e)', () => {
  it('a block within ε ticks merges into the nearest level (+RESTING · BLK) and is not standalone', () => {
    const { lines, mergedCobPrices } = composeKeyLevels(input({ cobBlocks: [{ price: 2650.05, size: 640 }] }));
    expect(descOf(lines, 'POC')?.d).toContain('+RESTING · BLK');
    // the merged block's rounded price is recorded (cob.ts skips it standalone).
    expect(mergedCobPrices.size).toBe(1);
    expect(mergedCobPrices.has(roundToTick(2650.05, 0.1))).toBe(true);
  });
  it('appends · NAKED when a naked reaction sits within 1 tick', () => {
    const naked = new Map([[2645, { ts: 1, naked: true }]]);
    const { lines } = composeKeyLevels(input({ naked }));
    expect(descOf(lines, 'VAL')?.d).toContain('· NAKED');
  });
  it('liq floor+cap run before COB merge/naked annotation (annotations only target displayed lines)', () => {
    // a sub-floor liquidity zone is dropped BEFORE the merge/naked steps, so a COB
    // block + naked reaction sitting on it find no draft to annotate.
    const { lines, mergedCobPrices } = composeKeyLevels(
      input({
        vp: null,
        keyLevels: [{ price: 2651, role: 'support', persistencePct: 0.49 }],
        cobBlocks: [{ price: 2651, size: 640 }],
        naked: new Map([[2651, { ts: 1, naked: true }]]),
        gear: { density: 'clustered', showLiquidity: true, showStructural: false },
      }),
    );
    expect(lines).toHaveLength(0);
    expect(mergedCobPrices.size).toBe(0);
  });
});

describe('composeKeyLevels — liquidity density cap (nearest anchor)', () => {
  const isLiq = (l: LevelLine) => /^\d+%$/.test(l.d);
  // 7 liquidity zones, all ≥50%, at increasing distance from the anchor (2650).
  const zones: KeyLevelLive[] = [
    { price: 2650.5, role: 'support', persistencePct: 0.9 },
    { price: 2649.5, role: 'support', persistencePct: 0.9 },
    { price: 2651.5, role: 'resistance', persistencePct: 0.8 },
    { price: 2648.5, role: 'support', persistencePct: 0.8 },
    { price: 2652.5, role: 'resistance', persistencePct: 0.7 },
    { price: 2647.5, role: 'support', persistencePct: 0.7 },
    { price: 2655.5, role: 'resistance', persistencePct: 0.6 }, // farthest
  ];
  it('clustered/minimal cap the LIQUIDITY lines nearest the anchor; structural lines are never capped', () => {
    const structuralCount = 8; // POC/VAH/VAL/session hi-lo + PD poc/vah/val
    const clustered = composeKeyLevels(
      input({ keyLevels: zones, gear: { density: 'clustered', showLiquidity: true, showStructural: true } }),
    ).lines;
    expect(clustered.filter(isLiq)).toHaveLength(6); // 7 zones ≥50% → nearest 6
    expect(clustered.filter((l) => !isLiq(l))).toHaveLength(structuralCount); // structural intact
    expect(descOf(clustered, 'SESSION HIGH')).toBeDefined();
    expect(clustered.some((l) => l.px === 2655.5)).toBe(false); // farthest liq dropped

    const minimal = composeKeyLevels(
      input({ keyLevels: zones, gear: { density: 'minimal', showLiquidity: true, showStructural: true } }),
    ).lines;
    expect(minimal.filter(isLiq)).toHaveLength(3); // nearest 3
    expect(minimal.filter((l) => !isLiq(l))).toHaveLength(structuralCount); // structural intact
  });
});

describe('composeKeyLevels — PDH/PDL/weekly (daily rows)', () => {
  it('PDH/PDL from the prior row; WEEKLY from last-5 extremes', () => {
    const dailyRows = [
      { high: 2670, low: 2610 },
      { high: 2665, low: 2620 },
      { high: 2680, low: 2600 }, // weekly extremes live here
      { high: 2662, low: 2630 },
      { high: 2658, low: 2635 }, // prior (newest) row → PDH/PDL
    ];
    const { lines } = composeKeyLevels(input({ vp: null, dailyRows }));
    expect(descOf(lines, 'PDH')?.px).toBe(2658);
    expect(descOf(lines, 'PDL')?.px).toBe(2635);
    expect(descOf(lines, 'WEEKLY HIGH')?.px).toBe(2680);
    expect(descOf(lines, 'WEEKLY LOW')?.px).toBe(2600);
  });

  it('excludes the current-session row (time ≥ boundary) from PDH/PDL', () => {
    const boundary = 1_704_067_200;
    const dailyRows = [
      { high: 2665, low: 2620, time: boundary - 2 * 86_400 },
      { high: 2658, low: 2635, time: boundary - 86_400 }, // prior COMPLETED day → PDH/PDL
      { high: 2700, low: 2600, time: boundary + 3600 }, // TODAY (developing) → must be dropped
    ];
    const { lines } = composeKeyLevels(input({ vp: null, dailyRows, dayBoundary: boundary }));
    expect(descOf(lines, 'PDH')?.px).toBe(2658); // not 2700 (today)
    expect(descOf(lines, 'PDL')?.px).toBe(2635); // not 2600 (today)
  });
});
