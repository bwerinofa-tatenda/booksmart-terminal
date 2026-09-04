import { describe, expect, it } from 'vitest';
import type { KeyLevelsGear } from '../../../store/overlaySettings';
import type { LevelLine } from '../engine/types';
import { composeKeyLevels, liqAlpha, type KeyLevelsInput } from './keyLevels';
import { roundToTick } from './format';
import { sessionOpenForTradeDate } from '../../../products/tradingDay';
import type { KeyLevelLive, NakedEntry, VpLive } from './data';

const VP: VpLive = {
  poc: 2650,
  vah: 2655,
  val: 2645,
  sessionHigh: 2660,
  sessionLow: 2640,
  priorDay: { poc: 2648, vah: 2652, val: 2644 },
  bins: [],
};

function input(
  over: Partial<Omit<KeyLevelsInput, 'gear'>> & { gear?: Partial<KeyLevelsGear> } = {},
): KeyLevelsInput {
  const gear: KeyLevelsGear = {
    density: 'all',
    showLiquidity: true,
    showStructural: true,
    vpLookback: 'SESSION',
    // labels all on, so every arm written before DE-42 sees what it saw then. The
    // liquidity default is OFF in the shipped gear; the toggle arms pass it explicitly.
    labelStructural: true,
    labelLiquidity: true,
    labelResting: true,
    labelNaked: true,
    ...over.gear,
  };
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
    expect(descOf(lines, 'VAH')?.px).toBe(2655);
    expect(descOf(lines, 'VAH')?.cls).toBe('res'); // 2655 > 2650
    expect(descOf(lines, 'VAL')?.cls).toBe('sup'); // 2645 < 2650
    expect(descOf(lines, 'PD POC')?.px).toBe(2648);
    expect(descOf(lines, 'HOD')?.px).toBe(2660);
  });

  it('showStructural=false drops structural lines', () => {
    const { lines } = composeKeyLevels(input({ gear: { density: 'all', showStructural: false, showLiquidity: true } }));
    expect(lines).toHaveLength(0);
  });

  it('names the trio bare, whatever the profile behind it turned out to be', () => {
    // Ruling 4 of 2026-08-18 withdraws FIX 4's suffix. There is no `vpMarker` to pass any
    // more: `APPROX`, `PARTIAL` and `SESSION` are all gone from the label, so this composer
    // has no branch left that can lengthen these three descriptors. That matters beyond the
    // string, because the tag drawn inside the band is sized from it and a suffixed name is
    // the one that does not fit the 105 px column.
    const { lines } = composeKeyLevels(input());
    expect(descOf(lines, 'POC')?.d).toBe('POC');
    expect(descOf(lines, 'VAH')?.d).toBe('VAH');
    expect(descOf(lines, 'VAL')?.d).toBe('VAL');
    expect(descOf(lines, 'HOD')?.d).toBe('HOD');
  });
});

describe('composeKeyLevels — the value-area trio keeps its identity (G13)', () => {
  it('marks POC, VAH and VAL, and leaves every other structural line alone', () => {
    const { lines } = composeKeyLevels(input());
    expect(descOf(lines, 'POC')?.va).toBe('poc');
    expect(descOf(lines, 'VAH')?.va).toBe('vah');
    expect(descOf(lines, 'VAL')?.va).toBe('val');
    // The prior-day trio measures a different session and section 7.3 dashes this one's.
    expect(descOf(lines, 'PD POC')?.va).toBeUndefined();
    expect(descOf(lines, 'PD VAH')?.va).toBeUndefined();
    expect(descOf(lines, 'HOD')?.va).toBeUndefined();
  });

  it('a value that never reached the payload does not mark the line before it', () => {
    // `pushValid` drops a non-finite price, so a post-assignment onto the last draft
    // would land on POC's line and dash a level that is not VAH.
    const { lines } = composeKeyLevels(input({ vp: { ...VP, vah: Number.NaN } }));
    expect(descOf(lines, 'VAH')).toBeUndefined();
    expect(descOf(lines, 'POC')?.va).toBe('poc');
    expect(descOf(lines, 'VAL')?.va).toBe('val');
  });

  it('a withheld band drops the three value-area lines and keeps HOD/LOD', () => {
    // Below `min_occupied_bins` the tracker publishes the band as null while the extremes
    // stay honest, so the trader keeps the frame and loses only the value area.
    const { lines } = composeKeyLevels(input({ vp: { ...VP, poc: null, vah: null, val: null } }));
    expect(descOf(lines, 'POC')).toBeUndefined();
    expect(descOf(lines, 'VAH')).toBeUndefined();
    expect(descOf(lines, 'VAL')).toBeUndefined();
    expect(descOf(lines, 'HOD')?.px).toBe(2660);
    expect(descOf(lines, 'LOD')?.px).toBe(2640);
  });

  it('no composed line carries both `va` and `heat`', () => {
    // V8 gave the heat branch of `levelsOverlay.ts` the same band-crossing end-x as the
    // plain branch, and no test can reach that line: `va` is set only on the structural
    // drafts and `heat` only on the liquidity ones, and `pushValid` never dedups, so the
    // two are always different drafts and `:220` maps drafts one-to-one onto lines. That
    // is the property the untestable line rests on, so it is pinned here rather than left
    // as a comment in another file. The zone sits ON the POC price, which is the closest
    // the two groups ever come to sharing a line.
    const zone: KeyLevelLive[] = [{ price: 2650, role: 'support', persistencePct: 0.8, avgVolume: 100 }];
    const samples = new Map([[roundToTick(2650, 0.1), [{ ts: 10, vol: 400 }, { ts: 20, vol: 100 }]]]);
    const { lines } = composeKeyLevels(input({ keyLevels: zone, samples }));
    expect(lines.some((l) => l.va)).toBe(true); // premise: both kinds reached the payload
    expect(lines.some((l) => l.heat)).toBe(true);
    expect(lines.every((l) => !(l.va && l.heat))).toBe(true);
  });

  it('the `va` field survives the label suffixes, which is what it replaces', () => {
    // The identity used to live in the label string alone, and the COB merge and the naked
    // pass both append to it. The field is what a renderer reads instead, and it is the
    // only route left now that the provenance suffix is gone: `POC +RESTING` still has to
    // be recognised as the POC by the band tag and by the gutter exclusion.
    const { lines } = composeKeyLevels(input({ cobBlocks: [{ price: 2650, size: 400 }] }));
    const poc = descOf(lines, 'POC');
    expect(poc?.d).toBe('POC +RESTING');
    expect(poc?.va).toBe('poc');
  });
});

/**
 * `chip === false` suppresses the gutter chip and nothing else: the line keeps drawing.
 * ABSENT means push, so only suppression is ever written and every existing construction
 * site is untouched. Decided at compose time because that is where the gear already is;
 * `DrawContext` carries none, and plumbing it in would touch `ChartEngine.ts`.
 */
describe('composeKeyLevels — per-category label toggles (DE-42)', () => {
  const zone: KeyLevelLive[] = [{ price: 2651, role: 'support', persistencePct: 0.8 }];

  it('suppresses the liquidity chip while the structural chip in the same run survives', () => {
    // Both halves in one arm: a `chip` that suppressed everything would otherwise read
    // as a pass on the half this feature is about.
    const { lines } = composeKeyLevels(input({ keyLevels: zone, gear: { labelLiquidity: false } }));
    expect(lines.find((l) => l.d === '80%')?.chip).toBe(false);
    expect(descOf(lines, 'POC')?.chip).toBeUndefined();
  });

  it('suppresses the structural chip while the liquidity chip in the same run survives', () => {
    const { lines } = composeKeyLevels(
      input({ keyLevels: zone, gear: { labelStructural: false, labelLiquidity: true } }),
    );
    expect(descOf(lines, 'POC')?.chip).toBe(false);
    expect(lines.find((l) => l.d === '80%')?.chip).toBeUndefined();
  });

  it('labels ON leave chip absent rather than true, so nothing else has to change', () => {
    const { lines } = composeKeyLevels(input({ keyLevels: zone, gear: { labelLiquidity: true } }));
    expect(lines.every((l) => l.chip === undefined)).toBe(true);
  });

  it('labelResting=false drops the +RESTING suffix', () => {
    // Since D463 the suffix is all the merge produces, so the toggle is free: the block
    // draws its own bar in the resting column either way (`compose.test.ts`).
    const merged = composeKeyLevels(
      input({ cobBlocks: [{ price: 2650, size: 400 }], gear: { labelResting: false } }),
    );
    expect(descOf(merged.lines, 'POC')?.d).toBe('POC');
  });

  it('labelNaked=false drops the naked suffix', () => {
    const naked = new Map([[2650, { naked: true } as NakedEntry]]);
    const off = composeKeyLevels(input({ naked, gear: { labelNaked: false } }));
    expect(descOf(off.lines, 'POC')?.d).toBe('POC');
    const on = composeKeyLevels(input({ naked }));
    expect(descOf(on.lines, 'POC')?.d).toBe('POC · NAKED');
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
  it('appends resting size "· {avg_volume}" when the zone carries avg_volume', () => {
    const withVol: KeyLevelLive[] = [{ price: 2651, role: 'support', persistencePct: 0.86, avgVolume: 234 }];
    const { lines } = composeKeyLevels(input({ vp: null, keyLevels: withVol }));
    expect(lines[0].d).toBe('86% · 234');
  });
  it('null/absent avg_volume → %-only label (never "· —")', () => {
    const nullVol: KeyLevelLive[] = [{ price: 2651, role: 'support', persistencePct: 0.8, avgVolume: null }];
    expect(composeKeyLevels(input({ vp: null, keyLevels: nullVol })).lines[0].d).toBe('80%');
    // absent field (undefined) also stays %-only.
    const noVol: KeyLevelLive[] = [{ price: 2651, role: 'support', persistencePct: 0.8 }];
    expect(composeKeyLevels(input({ vp: null, keyLevels: noVol })).lines[0].d).toBe('80%');
  });
  it('contested role → warn (con) class', () => {
    const { lines } = composeKeyLevels(
      input({ vp: null, keyLevels: [{ price: 2651, role: 'contested', persistencePct: 0.5 }] }),
    );
    expect(lines[0].cls).toBe('con');
  });
  it('renders a far 0%-persistence zone at every density (operator overrule: far resting levels show)', () => {
    // anchor 2650; a 0% zone far below at 2600 — no cull, no floor, isolated (never
    // thinned). It renders with the unchanged `0%` label at all densities.
    const dead: KeyLevelLive[] = [{ price: 2600, role: 'support', persistencePct: 0 }];
    for (const density of ['all', 'clustered', 'minimal'] as const) {
      const { lines } = composeKeyLevels(
        input({ vp: null, keyLevels: dead, gear: { density, showLiquidity: true, showStructural: false } }),
      );
      expect(lines).toHaveLength(1);
      expect(lines[0].px).toBe(2600);
      expect(lines[0].d).toBe('0%'); // label format from 105c9ae unchanged
    }
  });
  it('density `all` shows every zone (no thinning — incl. tightly packed + 0%)', () => {
    const packed: KeyLevelLive[] = [
      { price: 2650.0, role: 'support', persistencePct: 0.9 },
      { price: 2650.1, role: 'support', persistencePct: 0 },
      { price: 2650.2, role: 'resistance', persistencePct: 0.4 },
    ];
    const { lines } = composeKeyLevels(
      input({ vp: null, keyLevels: packed, gear: { density: 'all', showLiquidity: true, showStructural: false } }),
    );
    expect(lines.map((l) => l.px)).toEqual([2650.0, 2650.1, 2650.2]);
  });
});

describe('composeKeyLevels — COB merge (D9) + naked (e)', () => {
  it('a block within ε ticks annotates the nearest level (+RESTING)', () => {
    const { lines } = composeKeyLevels(input({ cobBlocks: [{ price: 2650.05, size: 640 }] }));
    expect(descOf(lines, 'POC')?.d).toContain('+RESTING');
  });
  it('two blocks inside ε of one level annotate it ONCE', () => {
    // The dedup guard is what stops the descriptor growing a suffix per block. Two large
    // resting blocks a tick or two apart is the ordinary shape of a book cluster, not a
    // corner case: ε here is 3 ticks, so all three of these merge into POC. Without the
    // guard the descriptor reaches 30 characters, which is the length the shortening at
    // `de3488b` exists to remove, so this level of the record regresses in silence.
    const { lines } = composeKeyLevels(
      input({
        cobBlocks: [
          { price: 2650.05, size: 640 },
          { price: 2650.15, size: 400 },
          { price: 2649.9, size: 320 },
        ],
      }),
    );
    expect(descOf(lines, 'POC')?.d).toBe('POC +RESTING');
  });
  it('the NEAREST level in range takes the suffix, not the last one found', () => {
    // Two zones a tick apart both sit inside the 3-tick epsilon of one block, which is
    // the ordinary shape of a dense book. Dropping the distance comparison leaves a
    // scan that annotates whichever level came last, and no other arm sees it.
    const { lines } = composeKeyLevels(
      input({
        vp: null,
        keyLevels: [
          { price: 2650.0, role: 'support', persistencePct: 0.9 },
          { price: 2650.2, role: 'support', persistencePct: 0.4 },
        ],
        cobBlocks: [{ price: 2650.05, size: 640 }],
        gear: { density: 'all', showLiquidity: true, showStructural: false },
      }),
    );
    expect(lines.find((l) => l.px === 2650.0)?.d).toBe('90% +RESTING');
    expect(lines.find((l) => l.px === 2650.2)?.d).toBe('40%');
  });
  it('appends · NAKED when a naked reaction sits within 1 tick', () => {
    const naked = new Map([[2645, { ts: 1, naked: true }]]);
    const { lines } = composeKeyLevels(input({ naked }));
    expect(descOf(lines, 'VAL')?.d).toContain('· NAKED');
  });
  it('thinned liquidity zones drop before COB merge/naked annotation (annotations only target displayed lines)', () => {
    // 2651 is thinned out (within the clustered GAP of the nearer 2650), so a COB
    // block + naked reaction sitting ON 2651 find no draft to annotate.
    const { lines } = composeKeyLevels(
      input({
        vp: null,
        keyLevels: [
          { price: 2650, role: 'support', persistencePct: 0.9 },
          { price: 2651, role: 'support', persistencePct: 0.9 },
        ],
        cobBlocks: [{ price: 2651, size: 640 }],
        naked: new Map([[2651, { ts: 1, naked: true }]]),
        gear: { density: 'clustered', showLiquidity: true, showStructural: false },
      }),
    );
    expect(lines.map((l) => l.px)).toEqual([2650]); // 2651 thinned out
    expect(lines[0].d).toBe('90%'); // no +RESTING, no · NAKED
  });
});

describe('composeKeyLevels — liquidity min-gap thinning (crowding only)', () => {
  const isLiq = (l: LevelLine) => /^\d+%$/.test(l.d);
  // anchor 2650, tick 0.1 → clustered GAP = max(4·0.1, 0.1%·2650) = 2.65;
  //                          minimal   GAP = max(8·0.1, 0.25%·2650) = 6.625.
  it('$2-spaced cluster thins to ≥GAP spacing, keeping the zone nearest the anchor', () => {
    const zones: KeyLevelLive[] = [
      { price: 2650, role: 'support', persistencePct: 0.9 },
      { price: 2652, role: 'resistance', persistencePct: 0.9 },
      { price: 2654, role: 'resistance', persistencePct: 0.9 },
      { price: 2656, role: 'resistance', persistencePct: 0.9 },
    ];
    const px = composeKeyLevels(
      input({ vp: null, keyLevels: zones, gear: { density: 'clustered', showLiquidity: true, showStructural: false } }),
    ).lines
      .filter(isLiq)
      .map((l) => l.px)
      .sort((a, b) => a - b);
    expect(px).toEqual([2650, 2654]); // 2650 nearest kept; 2652 & 2656 crowded out
    for (let i = 1; i < px.length; i++) expect(px[i] - px[i - 1]).toBeGreaterThanOrEqual(2.65);
  });
  it('a gap conflict keeps the NEARER zone even when the farther one has higher persistence', () => {
    const zones: KeyLevelLive[] = [
      { price: 2651, role: 'resistance', persistencePct: 0.95 }, // farther, stronger
      { price: 2650, role: 'support', persistencePct: 0.1 }, // nearer, weaker
    ];
    const lines = composeKeyLevels(
      input({ vp: null, keyLevels: zones, gear: { density: 'clustered', showLiquidity: true, showStructural: false } }),
    ).lines.filter(isLiq);
    expect(lines).toHaveLength(1);
    expect(lines[0].px).toBe(2650); // nearer wins the within-GAP conflict
  });
  it('minimal uses a wider gap than clustered (a $4 pair clustered keeps, minimal thins)', () => {
    const zones: KeyLevelLive[] = [
      { price: 2650, role: 'support', persistencePct: 0.9 },
      { price: 2654, role: 'resistance', persistencePct: 0.9 },
    ];
    const at = (density: KeyLevelsGear['density']) =>
      composeKeyLevels(
        input({ vp: null, keyLevels: zones, gear: { density, showLiquidity: true, showStructural: false } }),
      ).lines.filter(isLiq);
    expect(at('clustered').map((l) => l.px).sort((a, b) => a - b)).toEqual([2650, 2654]); // 4 ≥ 2.65
    expect(at('minimal').map((l) => l.px)).toEqual([2650]); // 4 < 6.625 → 2654 thinned
  });
  it('null anchor → orders by price + thins by the median-based gap (no div-by-zero)', () => {
    // no anchor, tick 0.1 → clustered GAP = max(0.4, 0.1%·median{2650,2652}=2651) = 2.651.
    const zones: KeyLevelLive[] = [
      { price: 2652, role: 'resistance', persistencePct: 0.5 },
      { price: 2650, role: 'support', persistencePct: 0.5 },
    ];
    const lines = composeKeyLevels(
      input({
        vp: null,
        anchorPrice: null,
        keyLevels: zones,
        gear: { density: 'clustered', showLiquidity: true, showStructural: false },
      }),
    ).lines.filter(isLiq);
    expect(lines).toHaveLength(1); // 2 apart < 2.651 → thinned
    expect(lines[0].px).toBe(2650); // ascending-price order keeps the lower one first
  });
  it('structural lines are never thinned by the liq min-gap', () => {
    const structuralCount = 8; // POC/VAH/VAL/session hi-lo + PD poc/vah/val
    const zones: KeyLevelLive[] = [
      { price: 2650.1, role: 'support', persistencePct: 0.9 },
      { price: 2650.2, role: 'support', persistencePct: 0.9 },
      { price: 2650.3, role: 'support', persistencePct: 0.9 },
    ];
    const { lines } = composeKeyLevels(
      input({ keyLevels: zones, gear: { density: 'clustered', showLiquidity: true, showStructural: true } }),
    );
    expect(lines.filter((l) => !isLiq(l))).toHaveLength(structuralCount);
    expect(descOf(lines, 'HOD')).toBeDefined();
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
    expect(descOf(lines, 'WKH')?.px).toBe(2680);
    expect(descOf(lines, 'WKL')?.px).toBe(2600);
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

describe('composeKeyLevels \u2014 line-extent anchors + liquidity brightness (2026-07-19)', () => {
  it('value-area/extremes anchor at sessionOpenEpoch (SESSION) or vpWindowStart (lookback)', () => {
    const a = composeKeyLevels(input({ sessionOpenEpoch: 5000 }));
    expect(descOf(a.lines, 'POC')?.fromTime).toBe(5000);
    expect(descOf(a.lines, 'HOD')?.fromTime).toBe(5000);
    const b = composeKeyLevels(input({ sessionOpenEpoch: 5000, vpWindowStart: 7000 }));
    expect(descOf(b.lines, 'POC')?.fromTime).toBe(7000); // measured window wins
    expect(descOf(b.lines, 'LOD')?.fromTime).toBe(7000);
    const c = composeKeyLevels(input()); // no anchors at all -> full-width lines
    expect(descOf(c.lines, 'POC')?.fromTime).toBeUndefined();
  });

  it('PDH/PDL + PD trio anchor at the prior trade-date 18:00 ET open; weekly at the window start', () => {
    const day = 24 * 3600;
    const d1 = Math.floor(Date.UTC(2026, 6, 13) / 1000); // Mon trade date
    const rows = [0, 1, 2, 3, 4].map((i) => ({ high: 2700 + i, low: 2600 - i, time: d1 + i * day }));
    const d5 = rows[4].time;
    const { lines } = composeKeyLevels(input({ dailyRows: rows }));
    expect(descOf(lines, 'PDH')?.fromTime).toBe(sessionOpenForTradeDate(d5));
    expect(descOf(lines, 'PDL')?.fromTime).toBe(sessionOpenForTradeDate(d5));
    expect(descOf(lines, 'PD POC')?.fromTime).toBe(sessionOpenForTradeDate(d5));
    expect(descOf(lines, 'WKH')?.fromTime).toBe(sessionOpenForTradeDate(d1));
    expect(descOf(lines, 'WKL')?.fromTime).toBe(sessionOpenForTradeDate(d1));
  });

  it('liquidity: firstSeen anchors the line; brightness scales with resting size', () => {
    const zones: KeyLevelLive[] = [
      { price: 2646, role: 'support', persistencePct: 0.9, avgVolume: 400 },
      { price: 2657, role: 'resistance', persistencePct: 0.8, avgVolume: 100 },
      { price: 2662, role: 'contested', persistencePct: 0.7 },
    ];
    const firstSeen = new Map([
      [roundToTick(2646, 0.1), 111],
      [roundToTick(2657, 0.1), 222],
    ]);
    const { lines } = composeKeyLevels(
      input({
        keyLevels: zones,
        firstSeen,
        gear: { density: 'all', showStructural: false, showLiquidity: true, vpLookback: 'SESSION' },
      }),
    );
    const bright = lines.find((l) => l.d.includes('400'));
    const dim = lines.find((l) => l.d.includes('100'));
    const noVol = lines.find((l) => l.d === '70%');
    expect(bright?.fromTime).toBe(111);
    expect(dim?.fromTime).toBe(222);
    expect(noVol?.fromTime).toBeUndefined(); // never seen with a ts -> full width
    expect(bright?.alpha).toBeCloseTo(1, 5); // the max-size zone is brightest
    expect(dim?.alpha).toBeCloseTo(0.25 + 0.75 * Math.sqrt(100 / 400), 5);
    expect(noVol?.alpha).toBeUndefined(); // unknown size -> the 0.55 class default
  });
});

describe('composeKeyLevels \u2014 liquidity heatline (2026-07-19)', () => {
  it('emits step samples for zones with >=2 samples, normalized vs the max SAMPLE', () => {
    const zones: KeyLevelLive[] = [{ price: 2646, role: 'support', persistencePct: 0.9, avgVolume: 100 }];
    const key = roundToTick(2646, 0.1);
    const samples = new Map([[key, [{ ts: 10, vol: 400 }, { ts: 20, vol: 100 }]]]);
    const { lines } = composeKeyLevels(
      input({
        keyLevels: zones,
        samples,
        gear: { density: 'all', showStructural: false, showLiquidity: true, vpLookback: 'SESSION' },
      }),
    );
    const l = lines.find((x) => x.d.includes('100'));
    expect(l?.heat).toHaveLength(2);
    // the max reference is the LARGEST sample (400), not the current size (100).
    expect(l?.heat?.[0].a).toBeCloseTo(liqAlpha(400, 400), 5); // 1.0 at its peak
    expect(l?.heat?.[1].a).toBeCloseTo(liqAlpha(100, 400), 5); // dimmer now
    expect(l?.alpha).toBeCloseTo(liqAlpha(100, 400), 5); // uniform tail = current size
  });

  it('a single sample emits NO heat (uniform line)', () => {
    const zones: KeyLevelLive[] = [{ price: 2646, role: 'support', persistencePct: 0.9, avgVolume: 100 }];
    const samples = new Map([[roundToTick(2646, 0.1), [{ ts: 10, vol: 100 }]]]);
    const { lines } = composeKeyLevels(
      input({
        keyLevels: zones,
        samples,
        gear: { density: 'all', showStructural: false, showLiquidity: true, vpLookback: 'SESSION' },
      }),
    );
    expect(lines.find((x) => x.d.includes('100'))?.heat).toBeUndefined();
  });
});

/**
 * The operator's sentence of 2026-09-04 is the DE-42 re-look the 2026-08-28 ruling
 * gated the line half on: the zone lines follow the chips that went with D462.
 * `LIQUIDITY_KEY_LEVEL` still arrives from the server, so what is pinned is that
 * composition ignores it, not that the wire stopped carrying it.
 */
describe('composeKeyLevels — liquidity zones are not composed (DE-42)', () => {
  const zone: KeyLevelLive[] = [{ price: 2651, role: 'support', persistencePct: 0.86, avgVolume: 234 }];

  it('composes no line at all from a LIQUIDITY_KEY_LEVEL input', () => {
    const { lines } = composeKeyLevels(input({ vp: null, keyLevels: zone }));
    expect(lines).toEqual([]);
  });

  it('leaves the structural run untouched: no zone line, no zone chip, POC still chipped', () => {
    // The heatline samples and the first-seen anchor are passed too, so a branch that
    // survived on either of those inputs rather than on the zone itself still shows here.
    const key = roundToTick(2651, 0.1);
    const samples = new Map([[key, [{ ts: 10, vol: 400 }, { ts: 20, vol: 100 }]]]);
    const firstSeen = new Map([[key, 111]]);
    const { lines } = composeKeyLevels(input({ keyLevels: zone, samples, firstSeen }));
    expect(lines.some((l) => l.px === 2651)).toBe(false);
    expect(lines.some((l) => l.d.includes('86%'))).toBe(false);
    expect(descOf(lines, 'POC')?.chip).toBeUndefined();
  });
});

describe('composeKeyLevels — liquidity stroke width (2026-07-20)', () => {
  it('zones at >= half the max resting size get w 2; smaller zones stay default', () => {
    const zones: KeyLevelLive[] = [
      { price: 2646, role: 'support', persistencePct: 0.9, avgVolume: 400 },
      { price: 2657, role: 'resistance', persistencePct: 0.8, avgVolume: 100 },
    ];
    const { lines } = composeKeyLevels(
      input({
        keyLevels: zones,
        gear: { density: 'all', showStructural: false, showLiquidity: true, vpLookback: 'SESSION' },
      }),
    );
    expect(lines.find((l) => l.d.includes('400'))?.w).toBe(2);
    expect(lines.find((l) => l.d.includes('· 100'))?.w).toBeUndefined(); // 100/400 < 0.5
  });
});
