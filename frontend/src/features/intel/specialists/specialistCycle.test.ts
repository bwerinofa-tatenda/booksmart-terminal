import { describe, expect, it } from 'vitest';
import { finiteNumber } from '../../../lib/guard';
import { normalizeHistoryRows } from '../../../lib/historyRow';
import { getMockHistory } from '../../../services/mock/history';
import {
  buildCycles,
  normalizeFinding,
  normalizeFusion,
  parseFlowVote,
} from './specialistCycle';

function finding(over: Record<string, unknown>): Record<string, unknown> {
  return {
    generated_at: 1_780_000_000,
    cycle_id: 'CYC-1',
    panel_id: 'PAN-1',
    specialist_key: 'svi',
    bias: 'LONG',
    state: 'TRENDING_LONG',
    trajectory: 'STRENGTHENING',
    confidence: 0.7,
    one_line: 'flow leads long',
    primary_level: 2650,
    primary_level_role: 'support',
    degraded: false,
    failure_class: null,
    retry_count: 0,
    latency_ms: 1200,
    provider: 'anthropic',
    model: 'claude-opus-4',
    ...over,
  };
}

describe('parseFlowVote (§4.8 runtime guard)', () => {
  it('parses a wire JSON STRING', () => {
    const fv = parseFlowVote('{"direction":"LONG","vote":1,"agreement":"COHERENT","quality":"durable"}');
    expect(fv).toEqual({ direction: 'LONG', vote: 1, agreement: 'COHERENT', quality: 'durable' });
  });
  it('accepts an already-parsed object', () => {
    expect(parseFlowVote({ direction: 'SHORT', vote: -1, agreement: 'WARMING', quality: 'x' })?.direction).toBe('SHORT');
  });
  it('malformed JSON → null (never throws)', () => {
    expect(parseFlowVote('{not json')).toBeNull();
  });
  it('null / undefined / wrong-type → null', () => {
    expect(parseFlowVote(null)).toBeNull();
    expect(parseFlowVote(undefined)).toBeNull();
    expect(parseFlowVote(42)).toBeNull();
  });
  it('missing keys coerce to null fields, never throw', () => {
    expect(parseFlowVote('{}')).toEqual({ direction: null, vote: null, agreement: null, quality: null });
  });
});

describe('buildCycles (group by cycle_id, fallback panel_id)', () => {
  it('folds the findings and the fusion row of one cycle together', () => {
    const findings = [
      finding({ specialist_key: 'svi' }),
      finding({ specialist_key: 'liquidity', bias: 'SHORT' }),
    ].map((r) => normalizeFinding(r));
    const fusion = [
      normalizeFusion({
        generated_at: 1_780_000_000, cycle_id: 'CYC-1', panel_id: 'PAN-1',
        dominant_side: 'LONG', dimensions_aligned: 3, long_alignment_score: 3, short_alignment_score: 1,
        shared_level_weight: 1.5, flow_vote: '{"direction":"LONG","vote":1,"agreement":"COHERENT","quality":"x"}',
        cycle_mode: 'FULL', cycle_complete: true,
      }),
    ];
    const cycles = buildCycles(findings, fusion);
    expect(cycles).toHaveLength(1);
    expect(cycles[0].findings.size).toBe(2);
    expect(cycles[0].fusion?.dominantSide).toBe('LONG');
  });

  it('falls back to panel_id grouping when cycle_id is null', () => {
    const findings = [normalizeFinding(finding({ cycle_id: null, panel_id: 'PAN-9' }))];
    const fusion = [normalizeFusion({ generated_at: 1, cycle_id: null, panel_id: 'PAN-9', dominant_side: 'SHORT', flow_vote: null })];
    const cycles = buildCycles(findings, fusion);
    expect(cycles).toHaveLength(1);
    expect(cycles[0].key).toBe('PAN-9');
    expect(cycles[0].fusion?.dominantSide).toBe('SHORT');
  });

  it('returns cycles ASCENDING by generatedAt (newest last)', () => {
    const findings = [
      normalizeFinding(finding({ cycle_id: 'CYC-A', panel_id: 'PAN-A', generated_at: 100 })),
      normalizeFinding(finding({ cycle_id: 'CYC-B', panel_id: 'PAN-B', generated_at: 200 })),
    ];
    const cycles = buildCycles(findings, []);
    expect(cycles.map((c) => c.key)).toEqual(['CYC-A', 'CYC-B']);
  });
});

// ── mock parity: the generated_at ISO cursor + multi-page paging walk ─────────

describe('mock specialist domains — ISO generated_at cursor (real-backend parity)', () => {
  for (const domain of ['specialist_findings', 'fusion_panels'] as const) {
    it(`${domain} generated_at is an ISO string that reads as null uncoerced`, () => {
      const { rows } = getMockHistory(domain, 'gc', { limit: 6 });
      expect(rows.length).toBeGreaterThan(0);
      expect(typeof rows[0].generated_at).toBe('string');
      expect(Number.isNaN(Date.parse(rows[0].generated_at as string))).toBe(false);
      expect(finiteNumber(rows[0].generated_at)).toBeNull();
      // the correct cursor coerces to a number:
      expect(typeof normalizeHistoryRows(rows, 'generated_at')[0].generated_at).toBe('number');
    });
  }

  it('specialist_findings pages older across disjoint pages on the generated_at cursor', () => {
    const toEpoch = (v: unknown) => (typeof v === 'number' ? v : Math.round(Date.parse(v as string) / 1000));
    let before: number | undefined = undefined;
    const seen = new Set<number>();
    for (let page = 0; page < 3; page++) {
      const { rows } = getMockHistory('specialist_findings', 'gc', { before, limit: 6 });
      expect(rows.length).toBeGreaterThan(0);
      const cursors = rows.map((r) => toEpoch(r.generated_at));
      // ascending
      expect([...cursors].sort((a, b) => a - b)).toEqual(cursors);
      if (before !== undefined) for (const c of cursors) expect(c).toBeLessThan(before);
      for (const c of cursors) seen.add(c);
      before = cursors[0];
    }
    // walked strictly older
    expect(seen.size).toBeGreaterThan(1);
  });

  it('an empty page is terminal (before ≤ earliest cursor)', () => {
    const { rows } = getMockHistory('specialist_findings', 'gc', { before: 1, limit: 6 });
    expect(rows).toEqual([]);
  });

  it('a full cycle carries the six specialist keys incl. the flow fold', () => {
    const { rows } = getMockHistory('specialist_findings', 'gc', { limit: 6 });
    const keys = new Set(rows.map((r) => r.specialist_key));
    expect(keys.has('svi')).toBe(true);
    expect(keys.has('cumulative_delta')).toBe(true);
  });
});

// ── mock enum vocab: parity with the REAL backend writers (review finding 2) ──────
// The mock must emit the values the UI has to render in production, so the gates
// exercise them — NOT invented enum strings the backend never writes.

describe('mock enum vocab — real writer parity', () => {
  it('fusion_panels emit real dominant_side / cycle_mode / flow-quality vocab (no fakes)', () => {
    const { rows } = getMockHistory('fusion_panels', 'gc', { limit: 200 });
    const sides = new Set(rows.map((r) => r.dominant_side));
    const modes = new Set(rows.map((r) => r.cycle_mode));
    const quals = new Set(rows.map((r) => JSON.parse(String(r.flow_vote)).quality));
    // fusion.py:164-169 · orchestrator.py:1922,2026 · fusion.py:280-290
    for (const s of sides) expect(['LONG', 'SHORT', 'TIE', 'NONE']).toContain(s);
    for (const m of modes) expect(['live_bias', 'shadow_compare']).toContain(m);
    for (const q of quals) expect(['NONE', 'EXHAUSTION(svi_absorbing)']).toContain(q);
    // the pre-fix fake vocabularies are gone
    expect(sides.has('NEUTRAL')).toBe(false);
    expect([...modes]).not.toContain('FULL');
    expect([...quals]).not.toContain('durable');
  });

  it('specialist_findings degraded rows carry a real failure_class (the _defer_finding set)', () => {
    const { rows } = getMockHistory('specialist_findings', 'gc', { limit: 600 });
    // runtime.py _defer_finding call sites: timeout|error|empty|loop|parse|no_call|warmup
    const REAL = ['timeout', 'error', 'empty', 'loop', 'parse', 'no_call', 'warmup'];
    const classes = rows.map((r) => r.failure_class).filter((v) => v !== null && v !== undefined);
    expect(classes.length).toBeGreaterThan(0);
    for (const c of classes) expect(REAL).toContain(c);
    expect(classes).not.toContain('parse_error'); // pre-fix fake
    expect(classes).not.toContain('empty_output'); // pre-fix fake
  });
});

describe('cells', () => {
  const DELTA_CELLS = {
    timeframes: [
      { tf: '5m', delta: 200, points: 6, verdict: 'REWARDED', below_floor: false },
      { tf: '10m', delta: -40, points: -0.3, verdict: 'FLAT', below_floor: true },
    ],
    session_delta: 1250,
    session_points: 14.5,
  };

  it('a cumulative_delta row carries its delta cells', () => {
    const f = normalizeFinding(finding({ specialist_key: 'cumulative_delta', cells: DELTA_CELLS }));
    expect(f.deltaCells).toEqual({
      timeframes: [
        { tf: '5m', delta: 200, points: 6, verdict: 'REWARDED', belowFloor: false },
        { tf: '10m', delta: -40, points: -0.3, verdict: 'FLAT', belowFloor: true },
      ],
      sessionDelta: 1250,
      sessionPoints: 14.5,
    });
    expect(f.candleCells).toBeNull();
  });

  it('session points that are missing or not a number read as null', () => {
    const missing = normalizeFinding(
      finding({ specialist_key: 'cumulative_delta', cells: { timeframes: [], session_delta: 5 } }),
    );
    const notANumber = normalizeFinding(
      finding({
        specialist_key: 'cumulative_delta',
        cells: { timeframes: [], session_delta: 5, session_points: 'x' },
      }),
    );
    expect(missing.deltaCells?.sessionPoints).toBeNull();
    expect(missing.deltaCells?.sessionDelta).toBe(5);
    expect(notANumber.deltaCells?.sessionPoints).toBeNull();
    expect(notANumber.deltaCells?.sessionDelta).toBe(5);
  });

  it('a candles row carries its candle cells', () => {
    const f = normalizeFinding(
      finding({
        specialist_key: 'candles',
        cells: {
          timeframes: [
            { tf: '15m', state: 'BUYERS_IN_CONTROL', flow: 'FLOW_WITH', lean: 'UP' },
            { tf: '30m', state: 'SELLERS_IN_CONTROL', flow: 'FLOW_AGAINST', lean: 'DOWN' },
          ],
        },
      }),
    );
    expect(f.candleCells).toEqual({
      timeframes: [
        { tf: '15m', state: 'BUYERS_IN_CONTROL', flow: 'FLOW_WITH', lean: 'UP' },
        { tf: '30m', state: 'SELLERS_IN_CONTROL', flow: 'FLOW_AGAINST', lean: 'DOWN' },
      ],
    });
    expect(f.deltaCells).toBeNull();
  });

  it('a row with no cells has neither', () => {
    expect(normalizeFinding(finding({ specialist_key: 'cumulative_delta', cells: null })).deltaCells).toBeNull();
    expect(normalizeFinding(finding({ specialist_key: 'cumulative_delta' })).deltaCells).toBeNull();
  });

  it('cells on another specialist are ignored', () => {
    const f = normalizeFinding(finding({ cells: DELTA_CELLS }));
    expect(f.deltaCells).toBeNull();
    expect(f.candleCells).toBeNull();
  });

  it.each([
    { label: 'a string', cells: 'x' },
    { label: 'a list', cells: [] },
    { label: 'a timeframes that is not a list', cells: { timeframes: 'x' } },
    { label: 'an object with no timeframes', cells: {} },
  ])('a malformed cells value never throws ($label)', ({ cells }) => {
    expect(normalizeFinding(finding({ specialist_key: 'cumulative_delta', cells })).deltaCells).toBeNull();
  });

  it('a verdict outside the four words reads as null, and an entry without a name is dropped', () => {
    const f = normalizeFinding(
      finding({
        specialist_key: 'cumulative_delta',
        cells: {
          timeframes: [
            { tf: '5m', delta: 1, points: 1, verdict: 'ODD', below_floor: false },
            { delta: 2 },
          ],
        },
      }),
    );
    expect(f.deltaCells?.timeframes).toEqual([
      { tf: '5m', delta: 1, points: 1, verdict: null, belowFloor: false },
    ]);
  });

  const PRINT_CELLS = {
    windows: [
      {
        name: '30m',
        buy_count: 2,
        sell_count: 1,
        buy_volume: 130,
        sell_volume: 55,
        net_volume: 75,
        buy_avg_price: 4010.25,
        sell_avg_price: 4012.5,
        largest: { side: 'BUY', volume: 80, price: 4010.5, age_seconds: 240, floor_multiple: 1.6 },
      },
      {
        name: 'session',
        buy_count: 0,
        sell_count: 0,
        buy_volume: 0,
        sell_volume: 0,
        net_volume: 0,
        buy_avg_price: null,
        sell_avg_price: null,
        largest: null,
      },
    ],
    deciding: '30m',
    floor: 50,
    last_price: 4013.1,
  };

  it('a large_trades row carries its print windows and the one that decided', () => {
    const f = normalizeFinding(finding({ specialist_key: 'large_trades', cells: PRINT_CELLS }));
    expect(f.printCells).toEqual({
      windows: [
        {
          name: '30m',
          buyCount: 2,
          sellCount: 1,
          buyVolume: 130,
          sellVolume: 55,
          netVolume: 75,
          buyAvgPrice: 4010.25,
          sellAvgPrice: 4012.5,
          largest: { side: 'BUY', volume: 80, price: 4010.5 },
        },
        {
          name: 'session',
          buyCount: 0,
          sellCount: 0,
          buyVolume: 0,
          sellVolume: 0,
          netVolume: 0,
          buyAvgPrice: null,
          sellAvgPrice: null,
          largest: null,
        },
      ],
      deciding: '30m',
    });
    expect(f.deltaCells).toBeNull();
  });

  it('print windows on another specialist are ignored', () => {
    expect(normalizeFinding(finding({ cells: PRINT_CELLS })).printCells).toBeNull();
  });

  it.each([
    { label: 'no cells', cells: null },
    { label: 'a windows that is not a list', cells: { windows: 'x' } },
    { label: 'an object with no windows', cells: {} },
  ])('a large_trades row has no print windows on $label', ({ cells }) => {
    expect(normalizeFinding(finding({ specialist_key: 'large_trades', cells })).printCells).toBeNull();
  });

  it('a window without a name is dropped, and a largest print of an unknown side reads as none', () => {
    const f = normalizeFinding(
      finding({
        specialist_key: 'large_trades',
        cells: {
          windows: [{ buy_count: 1 }, { name: '1h', largest: { side: 'ODD', volume: 60, price: 1 } }],
        },
      }),
    );
    expect(f.printCells?.windows.map((w) => [w.name, w.largest])).toEqual([['1h', null]]);
    expect(f.printCells?.deciding).toBeNull();
  });
});
