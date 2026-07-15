/**
 * parseBrief (§5 P9) — tolerant 5-section split → section cards; no canonical header
 * match → raw markdown (sections empty); NEVER throws (any input yields a result).
 */

import { describe, expect, it } from 'vitest';
import { parseBrief } from './parseBrief';

const FIVE = `# Brief

## PRIMARY HYPOTHESIS
Confidence: HIGH · Probability: 0.62

Constructive above the VAH.

## ALTERNATIVE HYPOTHESES
Fails below POC → short.

## KEY EVIDENCE
- delta rising

## KEY LEVELS & TRIGGERS
- Resistance 2665

## ACTION WINDOW
Through the NY session.`;

describe('parseBrief happy path (five ALL-CAPS sections)', () => {
  it('extracts all five canonical sections in order + confidence/probability', () => {
    const p = parseBrief(FIVE);
    expect(p.sections.map((s) => s.title)).toEqual([
      'PRIMARY HYPOTHESIS',
      'ALTERNATIVE HYPOTHESES',
      'KEY EVIDENCE',
      'KEY LEVELS & TRIGGERS',
      'ACTION WINDOW',
    ]);
    expect(p.confidence).toBe('HIGH');
    expect(p.probability).toBe('0.62');
    expect(p.narrative).toBe(FIVE);
  });

  it('tolerates ###, numbered, and bold heading variants', () => {
    const md = `### PRIMARY HYPOTHESIS\nbody a\n\n2. KEY EVIDENCE\nbody b\n\n**ACTION WINDOW**\nbody c`;
    const titles = parseBrief(md).sections.map((s) => s.title);
    expect(titles).toContain('PRIMARY HYPOTHESIS');
    expect(titles).toContain('KEY EVIDENCE');
    expect(titles).toContain('ACTION WINDOW');
  });

  it('suppresses blank sections (heading with no body)', () => {
    const md = `## PRIMARY HYPOTHESIS\n\n## KEY EVIDENCE\nreal body`;
    const titles = parseBrief(md).sections.map((s) => s.title);
    expect(titles).toEqual(['KEY EVIDENCE']); // the empty PRIMARY HYPOTHESIS is dropped
  });
});

describe('parseBrief keeps numbered-list section bodies (Fix 2)', () => {
  it('a KEY LEVELS & TRIGGERS body that is a numbered list is NOT discarded', () => {
    const md = [
      '## KEY LEVELS & TRIGGERS',
      '1. Resistance at the session high; short on rejection.',
      '2. Support at the developing VAL; long on a reclaim.',
      '3. Trigger only on a confirmed break with delta.',
    ].join('\n');
    const section = parseBrief(md).sections.find((s) => s.title === 'KEY LEVELS & TRIGGERS');
    expect(section).toBeDefined();
    expect(section?.body).toContain('Resistance at the session high');
    expect(section?.body).toContain('Support at the developing VAL');
    expect(section?.body).toContain('confirmed break with delta');
  });

  it('bare numbered items stay as body and spawn no spurious sections', () => {
    const md = '## KEY EVIDENCE\n1. delta rising\n2. VAH reclaimed';
    const p = parseBrief(md);
    expect(p.sections.map((s) => s.title)).toEqual(['KEY EVIDENCE']);
    expect(p.sections[0].body).toContain('1. delta rising');
    expect(p.sections[0].body).toContain('2. VAH reclaimed');
  });

  it('still treats a numbered line whose text IS a canonical header as a heading', () => {
    const md = '### PRIMARY HYPOTHESIS\nbody a\n\n2. KEY EVIDENCE\n1. numbered evidence item';
    const p = parseBrief(md);
    expect(p.sections.map((s) => s.title)).toEqual(['PRIMARY HYPOTHESIS', 'KEY EVIDENCE']);
    expect(p.sections[1].body).toContain('1. numbered evidence item');
  });
});

describe('parseBrief raw-markdown fallback', () => {
  it('a header-less weekly recap yields no sections (raw render) but keeps narrative', () => {
    const md = '# Weekly Recap\n\nGold up 1.4%, crowded long. No dominant hypothesis.';
    const p = parseBrief(md);
    expect(p.sections).toEqual([]);
    expect(p.narrative).toBe(md);
  });

  it('unknown headers are discarded (only canonical schema titles surface)', () => {
    const md = '## RANDOM SECTION\nignored body\n\n## KEY EVIDENCE\nkept';
    expect(parseBrief(md).sections.map((s) => s.title)).toEqual(['KEY EVIDENCE']);
  });
});

describe('parseBrief NEVER throws', () => {
  it.each([
    ['null', null],
    ['undefined', undefined],
    ['number', 42],
    ['empty string', ''],
    ['whitespace', '   \n  '],
    ['object', { not: 'a string' }],
  ])('%s → a valid narrative-only result', (_label, input) => {
    const p = parseBrief(input);
    expect(p.sections).toEqual([]);
    expect(p.confidence).toBeNull();
    expect(p.probability).toBeNull();
    expect(typeof p.narrative).toBe('string');
  });
});
