import { describe, expect, it } from 'vitest';
import { applyTapeFilter, defaultTapeFilter } from './tapeFilter';
import { TAPE_KINDS, type TapeEvent } from './tapeEvent';

function ev(o: Partial<TapeEvent>): TapeEvent {
  return {
    id: Math.random().toString(), kind: 'ABSORPTION', ts: 0, px: null, size: null, side: null,
    badgeLabel: '', badgeVariant: 'neut', fields: '', bold: false, ftOrig: null, terminal: null,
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

  it('defaultTapeFilter selects all six types', () => {
    expect(defaultTapeFilter().kinds.size).toBe(TAPE_KINDS.length);
  });
});
