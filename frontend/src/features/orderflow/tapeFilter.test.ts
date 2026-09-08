import { describe, expect, it } from 'vitest';
import { applyTapeFilter, defaultTapeFilter } from './tapeFilter';
import { TAPE_KINDS, type TapeEvent } from './tapeEvent';

function ev(o: Partial<TapeEvent>): TapeEvent {
  return {
    id: Math.random().toString(), kind: 'ABSORPTION', ts: 0, px: null, size: null, side: null,
    badgeLabel: '', badgeVariant: 'neut', detail: '', bold: false, ftOrig: null, terminal: null,
    ...o,
  };
}

describe('applyTapeFilter', () => {
  const rows: TapeEvent[] = [
    ev({ kind: 'ABSORPTION', side: 'BUY', size: 500 }),
    ev({ kind: 'SWEEP', side: 'SELL', size: 100 }),
    ev({ kind: 'LEVEL_REACTION', side: null, size: null }), // size-less + side-less
    ev({ kind: 'LARGE_TRADE', side: 'BUY', size: 50 }),
  ];

  it('default filter passes everything', () => {
    expect(applyTapeFilter(rows, defaultTapeFilter())).toHaveLength(4);
  });

  it('type multi-chips: only selected kinds pass', () => {
    const f = { ...defaultTapeFilter(), kinds: new Set(['SWEEP' as const]) };
    const out = applyTapeFilter(rows, f);
    expect(out).toHaveLength(1);
    expect(out[0].kind).toBe('SWEEP');
  });

  it('empty kind set matches nothing', () => {
    expect(applyTapeFilter(rows, { ...defaultTapeFilter(), kinds: new Set() })).toHaveLength(0);
  });

  it('side BUY keeps BUYs AND side-less events (reactions always pass)', () => {
    const out = applyTapeFilter(rows, { ...defaultTapeFilter(), side: 'BUY' });
    expect(out.map((r) => r.kind).sort()).toEqual(['ABSORPTION', 'LARGE_TRADE', 'LEVEL_REACTION']);
  });

  it('MIN SIZE applies to size; size-less events always pass', () => {
    const out = applyTapeFilter(rows, { ...defaultTapeFilter(), minSize: 200 });
    // ABSORPTION(500) passes; SWEEP(100)+LARGE_TRADE(50) fail; LEVEL_REACTION(size-less) passes
    expect(out.map((r) => r.kind).sort()).toEqual(['ABSORPTION', 'LEVEL_REACTION']);
  });

  it('defaultTapeFilter selects every type', () => {
    expect(defaultTapeFilter().kinds.size).toBe(TAPE_KINDS.length);
  });
});

/**
 * EPISODE carries LONG/SHORT, which is the episode layer's word for the same
 * direction the BUY/SELL chips select. Left unmapped, `'LONG' !== 'BUY'` drops
 * every episode from a directional view, and a SELL view drops them too, so the
 * kind reads as broken rather than as deselected. It is not the side-LESS case
 * either: an episode has a direction and must not survive the opposite chip.
 */
describe('applyTapeFilter — EPISODE side is LONG/SHORT, not BUY/SELL', () => {
  const episodes: TapeEvent[] = [
    ev({ kind: 'EPISODE', side: 'LONG', size: null }),
    ev({ kind: 'EPISODE', side: 'SHORT', size: null }),
  ];

  it('side BUY keeps the LONG episode and drops the SHORT one', () => {
    const out = applyTapeFilter(episodes, { ...defaultTapeFilter(), side: 'BUY' });
    expect(out.map((r) => r.side)).toEqual(['LONG']);
  });

  it('side SELL keeps the SHORT episode and drops the LONG one', () => {
    const out = applyTapeFilter(episodes, { ...defaultTapeFilter(), side: 'SELL' });
    expect(out.map((r) => r.side)).toEqual(['SHORT']);
  });

  it('side ALL keeps both', () => {
    expect(applyTapeFilter(episodes, defaultTapeFilter())).toHaveLength(2);
  });

  // The alias table is keyed uppercase and sits BEHIND `passesSide`'s pre-existing
  // case fold, so the fold is now load-bearing for the mapping and not only for the
  // literal BUY/SELL compare. Nothing on the wire ships a lower-case side today;
  // what this pins is that the function is case-insensitive whoever feeds it.
  // Found by mutation: dropping `.toUpperCase()` survived the three arms above.
  it('the mapping is case-insensitive', () => {
    const lower = [ev({ kind: 'EPISODE', side: 'long', size: null })];
    expect(applyTapeFilter(lower, { ...defaultTapeFilter(), side: 'BUY' })).toHaveLength(1);
    expect(applyTapeFilter(lower, { ...defaultTapeFilter(), side: 'SELL' })).toHaveLength(0);
  });
});
