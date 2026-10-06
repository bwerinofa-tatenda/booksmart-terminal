import { describe, expect, it } from 'vitest';
import { finiteNumber } from '../../../lib/guard';
import { normalizeHistoryRows } from '../../../lib/historyRow';
import { getMockHistory } from '../../../services/mock/history';
import {
  aggregateHealth,
  biasVariant,
  buildCycles,
  normalizeBrief,
  normalizeFinding,
  normalizeFusion,
  normalizeMech,
  parseDirectiveBias,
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

describe('parseDirectiveBias (mirrors bias_tracker; tolerant fallbacks)', () => {
  it('extracts the bias from a <brief_directive> block', () => {
    expect(parseDirectiveBias('pre\n<brief_directive>\nregime: TREND\nbias: SHORT\nconviction: HIGH\n</brief_directive>')).toBe('SHORT');
  });
  it('is case-insensitive on the bias value', () => {
    expect(parseDirectiveBias('<brief_directive>\nbias: long\n</brief_directive>')).toBe('LONG');
  });
  it('no block → null (unknown DIRECTIVE cell)', () => {
    expect(parseDirectiveBias('## PRIMARY HYPOTHESIS\nlong while it holds')).toBeNull();
  });
  it('a bias value outside the enum → null', () => {
    expect(parseDirectiveBias('<brief_directive>\nbias: WOBBLE\n</brief_directive>')).toBeNull();
  });
  it('non-string / empty → null', () => {
    expect(parseDirectiveBias(null)).toBeNull();
    expect(parseDirectiveBias('')).toBeNull();
    expect(parseDirectiveBias(123)).toBeNull();
  });
});

describe('buildCycles (group by cycle_id, fallback panel_id)', () => {
  it('folds findings + fusion + brief of one cycle together', () => {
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
    const briefs = [
      normalizeBrief({
        generated_at: 1_780_000_000, cycle_id: 'CYC-1', panel_id: 'PAN-1', session: 'NEW_YORK',
        dimensions_aligned: 3, code_dimensions_aligned: 3, directive_ok: true, directive_repaired: false,
        content: '<brief_directive>\nbias: LONG\n</brief_directive>',
      }),
    ];
    const cycles = buildCycles(findings, fusion, briefs);
    expect(cycles).toHaveLength(1);
    expect(cycles[0].findings.size).toBe(2);
    expect(cycles[0].fusion?.dominantSide).toBe('LONG');
    expect(cycles[0].brief?.directiveBias).toBe('LONG');
  });

  it('falls back to panel_id grouping when cycle_id is null', () => {
    const findings = [normalizeFinding(finding({ cycle_id: null, panel_id: 'PAN-9' }))];
    const fusion = [normalizeFusion({ generated_at: 1, cycle_id: null, panel_id: 'PAN-9', dominant_side: 'SHORT', flow_vote: null })];
    const cycles = buildCycles(findings, fusion, []);
    expect(cycles).toHaveLength(1);
    expect(cycles[0].key).toBe('PAN-9');
    expect(cycles[0].fusion?.dominantSide).toBe('SHORT');
  });

  it('returns cycles ASCENDING by generatedAt (newest last)', () => {
    const findings = [
      normalizeFinding(finding({ cycle_id: 'CYC-A', panel_id: 'PAN-A', generated_at: 100 })),
      normalizeFinding(finding({ cycle_id: 'CYC-B', panel_id: 'PAN-B', generated_at: 200 })),
    ];
    const cycles = buildCycles(findings, [], []);
    expect(cycles.map((c) => c.key)).toEqual(['CYC-A', 'CYC-B']);
  });
});

describe('normalizeMech + buildCycles mech attach (P12-1)', () => {
  it('normalizeMech coerces the wire row (bias / brain diff / match flag)', () => {
    const mech = normalizeMech({
      generated_at: 1_780_000_000, cycle_id: 'CYC-1', panel_id: 'PAN-1',
      brief_mode: 'mech_shadow', bias: 'LONG', brain_bias: 'SHORT', match_bias: false,
    });
    expect(mech.key).toBe('CYC-1');
    expect(mech.bias).toBe('LONG');
    expect(mech.brainBias).toBe('SHORT');
    expect(mech.matchBias).toBe(false);
    expect(mech.briefMode).toBe('mech_shadow');
  });

  it('a null brain reference → brainBias null, matchBias null (mech mode)', () => {
    const mech = normalizeMech({
      generated_at: 1, cycle_id: 'CYC-1', panel_id: 'PAN-1',
      brief_mode: 'mech', bias: 'SHORT', brain_bias: null, match_bias: null,
    });
    expect(mech.brainBias).toBeNull();
    expect(mech.matchBias).toBeNull();
  });

  it('buildCycles folds the mech row into its cycle by the shared key', () => {
    const findings = [normalizeFinding(finding({}))];
    const mech = normalizeMech({
      generated_at: 1_780_000_000, cycle_id: 'CYC-1', panel_id: 'PAN-1',
      brief_mode: 'shadow', bias: 'LONG', brain_bias: 'LONG', match_bias: true,
    });
    const cycles = buildCycles(findings, [], [], [mech]);
    expect(cycles).toHaveLength(1);
    expect(cycles[0].mech?.bias).toBe('LONG');
    expect(cycles[0].mech?.matchBias).toBe(true);
  });

  it('cycles with no mech row carry mech null (the default 3-arg buildCycles)', () => {
    const cycles = buildCycles([normalizeFinding(finding({}))], [], []);
    expect(cycles[0].mech).toBeNull();
  });
});

describe('aggregateHealth (client-side per-specialist)', () => {
  it('computes degrade %, avg latency, max retry, latest provider/model', () => {
    const findings = [
      normalizeFinding(finding({ specialist_key: 'svi', degraded: false, latency_ms: 1000, retry_count: 0, generated_at: 100 })),
      normalizeFinding(finding({ specialist_key: 'svi', degraded: true, failure_class: 'timeout', latency_ms: 3000, retry_count: 2, generated_at: 200, model: 'claude-sonnet-4' })),
    ];
    const [svi] = aggregateHealth(findings);
    expect(svi.specialistKey).toBe('svi');
    expect(svi.total).toBe(2);
    expect(svi.degradePct).toBe(50);
    expect(svi.avgLatencyMs).toBe(2000);
    expect(svi.maxRetryCount).toBe(2);
    expect(svi.model).toBe('claude-sonnet-4'); // latest (highest generatedAt)
  });
});

// ── mock parity: the generated_at ISO cursor + multi-page paging walk ─────────

describe('mock specialist domains — ISO generated_at cursor (real-backend parity)', () => {
  for (const domain of ['specialist_findings', 'fusion_panels', 'staging_market_briefs', 'mech_directives'] as const) {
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

describe('biasVariant — non-directional dominant sides degrade to neutral', () => {
  it('TIE / NONE → neut (no bull/bear colour leak); LONG/SHORT keep their variant', () => {
    expect(biasVariant('TIE')).toBe('neut');
    expect(biasVariant('NONE')).toBe('neut');
    expect(biasVariant('LONG')).toBe('bull');
    expect(biasVariant('SHORT')).toBe('bear');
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
});
