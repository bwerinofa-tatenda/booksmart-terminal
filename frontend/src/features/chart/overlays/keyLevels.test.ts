import { describe, expect, it } from 'vitest';
import type { KeyLevelsGear } from '../../../store/overlaySettings';
import type { LevelLine } from '../engine/types';
import { composeKeyLevels, type KeyLevelsInput } from './keyLevels';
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
    showStructural: true,
    vpLookback: 'SESSION',
    // labels all on, so every arm written before DE-42 sees what it saw then.
    labelStructural: true,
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
    restingFloor: 20,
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
    const { lines } = composeKeyLevels(input({ gear: { showStructural: false } }));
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
  it('labelStructural=false suppresses every structural chip', () => {
    const { lines } = composeKeyLevels(input({ gear: { labelStructural: false } }));
    expect(descOf(lines, 'POC')?.chip).toBe(false);
    expect(descOf(lines, 'HOD')?.chip).toBe(false);
  });

  it('labels ON leave chip absent rather than true, so nothing else has to change', () => {
    const { lines } = composeKeyLevels(input({ gear: { labelStructural: true } }));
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
    // POC and VAH two ticks apart both sit inside the 3-tick epsilon of one block, which
    // is the ordinary shape of a dense book around a tight value area. Dropping the
    // distance comparison leaves a scan that annotates whichever level came last, and
    // VAH is pushed after POC, so no other arm sees it.
    const { lines } = composeKeyLevels(
      input({
        vp: { ...VP, poc: 2650.0, vah: 2650.2 },
        cobBlocks: [{ price: 2650.05, size: 640 }],
      }),
    );
    expect(descOf(lines, 'POC')?.d).toBe('POC +RESTING');
    expect(descOf(lines, 'VAH')?.d).toBe('VAH');
  });
  it('a block under the signal floor does not annotate the level (D619)', () => {
    const { lines } = composeKeyLevels(input({ cobBlocks: [{ price: 2650, size: 19 }], restingFloor: 20 }));
    expect(descOf(lines, 'POC')?.d).toBe('POC');
  });
  it('a block exactly at the signal floor annotates the level (D619)', () => {
    const { lines } = composeKeyLevels(input({ cobBlocks: [{ price: 2650, size: 20 }], restingFloor: 20 }));
    expect(descOf(lines, 'POC')?.d).toBe('POC +RESTING');
  });
  it('an unknown signal floor annotates nothing (D619)', () => {
    const { lines } = composeKeyLevels(input({ cobBlocks: [{ price: 2650, size: 640 }], restingFloor: null }));
    expect(descOf(lines, 'POC')?.d).toBe('POC');
  });
  it('appends · NAKED when a naked reaction sits within 1 tick', () => {
    const naked = new Map([[2645, { ts: 1, naked: true }]]);
    const { lines } = composeKeyLevels(input({ naked }));
    expect(descOf(lines, 'VAL')?.d).toContain('· NAKED');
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

describe('composeKeyLevels \u2014 line-extent anchors (2026-07-19)', () => {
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
    const { lines } = composeKeyLevels(input({ keyLevels: zone }));
    expect(lines.some((l) => l.px === 2651)).toBe(false);
    expect(lines.some((l) => l.d.includes('86%'))).toBe(false);
    expect(descOf(lines, 'POC')?.chip).toBeUndefined();
  });
});
