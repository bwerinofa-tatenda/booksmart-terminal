/**
 * Regime-transitions ribbon domain (§5W2 P14). Asserts the CLIENT-side direction derivation
 * mirrors `signals/regime_transitions.py:_price_direction` (incl. BALANCED + the vol axis),
 * the kind→glyph map (covering every `price_kind` output + VOL_SHIFT), the grade→color class,
 * the conjunction triplet parse (REAL keys + malformed/null guards), the graceful-null tooltip
 * story, and the dedup identity.
 */

import { describe, expect, it } from 'vitest';
import {
  parseConjunction,
  parseRegimeTransition,
  regimeDirection,
  regimeGlyph,
  regimeGradeClass,
  regimeRowKey,
  regimeStory,
  type RegimeTransitionRow,
} from './regimeTransition';

describe('regimeDirection — mirrors _price_direction', () => {
  it('_UP → UP, _DOWN → DOWN (DRIFT + TRENDING)', () => {
    expect(regimeDirection('PRICE', 'ONSET', 'DRIFT_UP')).toBe('UP');
    expect(regimeDirection('PRICE', 'ONSET', 'TRENDING_UP')).toBe('UP');
    expect(regimeDirection('PRICE', 'REVERSAL', 'DRIFT_DOWN')).toBe('DOWN');
    expect(regimeDirection('PRICE', 'REVERSAL', 'TRENDING_DOWN')).toBe('DOWN');
  });
  it('BALANCED new label → null (FADE/FLAP_RESOLVE terminals)', () => {
    expect(regimeDirection('PRICE', 'FADE', 'BALANCED')).toBeNull();
    expect(regimeDirection('PRICE', 'FLAP_RESOLVE', 'BALANCED')).toBeNull();
  });
  it('VOL_SHIFT / vol-axis rows have NO price direction', () => {
    expect(regimeDirection('VOL', 'VOL_SHIFT', 'ELEVATED')).toBeNull();
    expect(regimeDirection('VOL', 'VOL_SHIFT', 'EXPANDED')).toBeNull();
    // even a (nonsensical) _UP vol label yields null via the axis guard
    expect(regimeDirection('VOL', 'VOL_SHIFT', 'DRIFT_UP')).toBeNull();
  });
});

describe('regimeGlyph — one per kind (covers every price_kind output)', () => {
  it('ONSET is ▲/▼ per derived direction', () => {
    expect(regimeGlyph('ONSET', 'UP')).toBe('▲');
    expect(regimeGlyph('ONSET', 'DOWN')).toBe('▼');
  });
  it('the remaining kinds', () => {
    expect(regimeGlyph('REVERSAL', null)).toBe('⇄');
    expect(regimeGlyph('ESCALATION', 'UP')).toBe('↟');
    expect(regimeGlyph('FADE', 'UP')).toBe('↓');
    expect(regimeGlyph('FLAP_RESOLVE', null)).toBe('·');
    expect(regimeGlyph('VOL_SHIFT', null)).toBe('◆');
  });
});

describe('regimeGradeClass — color by grade', () => {
  it('ALIGNED→accent, WATCH→amber, MUTE→dim, non-conjunction→neutral', () => {
    expect(regimeGradeClass('ALIGNED')).toBe('rt-aligned');
    expect(regimeGradeClass('WATCH')).toBe('rt-watch');
    expect(regimeGradeClass('MUTE')).toBe('rt-mute');
    expect(regimeGradeClass(null)).toBe('rt-neut');
  });
});

describe('parseConjunction — REAL keys + guards', () => {
  it('parses the C1_VOL/C3_FLOW/C4_BRIEF/grade record', () => {
    const view = parseConjunction(
      JSON.stringify({ C1_VOL: true, C3_FLOW: false, C4_BRIEF: true, grade: 'WATCH' }),
    );
    expect(view).toEqual({ c1Vol: true, c3Flow: false, c4Brief: true, grade: 'WATCH' });
  });
  it('null / non-string / malformed → null (never throws)', () => {
    expect(parseConjunction(null)).toBeNull();
    expect(parseConjunction(undefined)).toBeNull();
    expect(parseConjunction('not json {')).toBeNull();
    expect(parseConjunction('42')).toBeNull(); // valid JSON but not an object
  });
});

describe('regimeStory — graceful nulls', () => {
  const base: RegimeTransitionRow = {
    createdAt: 1_780_000_000,
    axis: 'PRICE',
    window: '15m',
    previousLabel: 'BALANCED',
    newLabel: 'TRENDING_UP',
    kind: 'ONSET',
    magnitude: 3.5,
    volRegime: 'ELEVATED',
    windowFillPct: 0.9,
    confirmedMinutes: 3,
    grade: 'ALIGNED',
    advisorySent: true,
    conjunction: null,
    direction: 'UP',
  };
  it('full story with the +.1f magnitude', () => {
    expect(regimeStory(base)).toBe('BALANCED → TRENDING_UP (15m) · +3.5 pts · vol ELEVATED · held 3m');
  });
  it('null magnitude / vol_regime / confirmed_minutes render "—"', () => {
    const s = regimeStory({ ...base, magnitude: null, volRegime: null, confirmedMinutes: null });
    expect(s).toBe('BALANCED → TRENDING_UP (15m) · — · vol — · held —');
  });
});

describe('parseRegimeTransition', () => {
  it('parses a full row and derives direction from new_label', () => {
    const row = parseRegimeTransition({
      created_at: 1_780_000_000,
      axis: 'PRICE',
      window: '30m',
      previous_label: 'TRENDING_UP',
      new_label: 'TRENDING_DOWN',
      kind: 'REVERSAL',
      magnitude: -4.2,
      vol_regime: 'EXPANDED',
      window_fill_pct: 0.8,
      confirmed_minutes: 3,
      grade: 'WATCH',
      conjunction_json: JSON.stringify({ C1_VOL: true, C3_FLOW: true, C4_BRIEF: false, grade: 'WATCH' }),
      advisory_sent: true,
    });
    expect(row.direction).toBe('DOWN');
    expect(row.kind).toBe('REVERSAL');
    expect(row.magnitude).toBe(-4.2);
    expect(row.conjunction).toEqual({ c1Vol: true, c3Flow: true, c4Brief: false, grade: 'WATCH' });
    expect(row.advisorySent).toBe(true);
  });
  it('a VOL_SHIFT row has null direction + null conjunction', () => {
    const row = parseRegimeTransition({
      created_at: 1_780_000_100,
      axis: 'VOL',
      window: '30m',
      previous_label: 'QUIET',
      new_label: 'ELEVATED',
      kind: 'VOL_SHIFT',
      magnitude: 12.0,
      vol_regime: null,
      window_fill_pct: 0.7,
      confirmed_minutes: 3,
      grade: null,
      conjunction_json: null,
      advisory_sent: false,
    });
    expect(row.direction).toBeNull();
    expect(row.conjunction).toBeNull();
    expect(row.grade).toBeNull();
    expect(row.volRegime).toBeNull();
  });
});

describe('regimeRowKey — stable transition identity', () => {
  it('is stable across a live frame (advisory_sent false) and its hydrated row (true)', () => {
    const common = {
      created_at: 1_780_000_000, axis: 'PRICE', window: '15m',
      previous_label: 'BALANCED', new_label: 'DRIFT_UP', kind: 'ONSET',
      magnitude: 2.0, vol_regime: 'ELEVATED', window_fill_pct: 0.9,
      confirmed_minutes: 3, grade: 'WATCH', conjunction_json: null,
    };
    const live = parseRegimeTransition({ ...common, advisory_sent: false });
    const hydrated = parseRegimeTransition({ ...common, advisory_sent: true });
    expect(regimeRowKey(live)).toBe(regimeRowKey(hydrated));
  });
});
