import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import type { SpecialistFinding } from './specialistCycle';
import { finding } from '../testFixtures';
import { NO_CELLS, NO_READING } from '../wording';
import { DeltaCard } from './DeltaCard';

/** The five timeframe cells and the session totals the run stored. */
const CELLS = {
  timeframes: [
    { tf: '5m', delta: 1250, points: 6, verdict: 'REWARDED', below_floor: false },
    { tf: '10m', delta: -40, points: -0.3, verdict: 'UNREWARDED', below_floor: true },
    { tf: '15m', delta: 0, points: 0, verdict: 'FLAT', below_floor: false },
    { tf: '30m', delta: 300, points: -2, verdict: 'DIVERGENT', below_floor: false },
    { tf: '1h', delta: null, points: null, verdict: null, below_floor: false },
  ],
  session_delta: 2100,
  session_points: 14.5,
};

const BASE = { bias: 'LONG', state: 'REWARDED', one_line: 'delta paid' };

/** The `cumulative_delta` row that stored `cells`. */
function withCells(cells: unknown): SpecialistFinding {
  return finding('cumulative_delta', { ...BASE, cells });
}

/** The card, found as the region named by its key. */
function draw(over: { finding?: SpecialistFinding | null; hl?: boolean } = {}): HTMLElement {
  const props = { finding: withCells(CELLS), hl: false, ...over };
  render(<DeltaCard finding={props.finding} hl={props.hl} />);
  return screen.getByRole('region', { name: 'cumulative_delta' });
}

/** One timeframe's cell, found by its own name. */
function cell(name: string): HTMLElement {
  return screen.getByRole('listitem', { name });
}

/** How many times a mark stands in a cell's own text. */
function marks(text: string | null, mark: string): number {
  return (text ?? '').split(mark).length - 1;
}

describe('DeltaCard', () => {
  it('draws the key, the state, the vote, the counted line and the sentence', () => {
    const card = draw();
    expect(card).toHaveTextContent('cumulative_delta');
    expect(card).toHaveTextContent('REWARDED');
    expect(card).toHaveTextContent('▲ LONG');
    expect(card).toHaveTextContent('counted 2 of 5 timeframes');
    expect(card).toHaveTextContent('delta paid');
  });

  it('a cell shows the delta, the price change and the reward check', () => {
    draw();
    const five = cell('5m');
    expect(five).toHaveTextContent('+1,250');
    expect(five).toHaveTextContent('+6.0 pts');
    expect(five).toHaveTextContent('✓ REWARDED');
  });

  describe('a negative delta, a flat cell and a divergent one', () => {
    it('under its floor', () => {
      draw();
      const ten = cell('10m');
      expect(ten).toHaveTextContent('−40');
      expect(ten).toHaveTextContent('−0.3 pts');
      expect(ten).toHaveTextContent('~ UNREWARDED');
    });

    it('flat', () => {
      draw();
      const fifteen = cell('15m');
      expect(fifteen).toHaveTextContent('+0');
      expect(fifteen).toHaveTextContent('+0.0 pts');
      expect(fifteen).toHaveTextContent('·');
      expect(fifteen).not.toHaveTextContent('FLAT');
    });

    it('divergent', () => {
      draw();
      const thirty = cell('30m');
      expect(thirty).toHaveTextContent('+300');
      expect(thirty).toHaveTextContent('−2.0 pts');
      expect(thirty).toHaveTextContent('✗ DIVERGENT');
    });
  });

  it('a cell with no stored values draws dashes and no unit', () => {
    draw();
    const one = cell('1h');
    expect(marks(one.textContent, '—')).toBe(3);
    expect(one).not.toHaveTextContent('pts');
  });

  it('a cell that the card does not count is dim', () => {
    draw();
    expect(cell('10m')).toHaveClass('itl-low');
    expect(cell('15m')).toHaveClass('itl-low');
    expect(cell('1h')).toHaveClass('itl-low');
    expect(cell('5m')).not.toHaveClass('itl-low');
    expect(cell('30m')).not.toHaveClass('itl-low');
  });

  it('the session cell shows the session delta, the session points, and is not scored', () => {
    draw();
    const session = cell('session');
    expect(session).toHaveTextContent('+2,100');
    expect(session).toHaveTextContent('+14.5 pts');
    expect(session).toHaveTextContent('not scored');
  });

  describe('a session cell with no stored points draws a dash and no unit', () => {
    it('a null value', () => {
      draw({ finding: withCells({ ...CELLS, session_points: null }) });
      expect(cell('session')).toHaveTextContent('+2,100');
      expect(cell('session')).toHaveTextContent('—');
      expect(cell('session')).toHaveTextContent('not scored');
      expect(cell('session')).not.toHaveTextContent('pts');
    });

    it('no key at all', () => {
      draw({ finding: withCells({ timeframes: CELLS.timeframes, session_delta: 2100 }) });
      expect(cell('session')).toHaveTextContent('+2,100');
      expect(cell('session')).toHaveTextContent('—');
      expect(cell('session')).toHaveTextContent('not scored');
      expect(cell('session')).not.toHaveTextContent('pts');
    });
  });

  it('a run that stored no cells says so', () => {
    const card = draw({ finding: finding('cumulative_delta', { ...BASE, cells: null }) });
    expect(card).toHaveTextContent(NO_CELLS);
    expect(card).toHaveTextContent('REWARDED');
    expect(card).toHaveTextContent('delta paid');
    expect(card).not.toHaveTextContent('counted');
    expect(screen.queryAllByRole('listitem')).toHaveLength(0);
  });

  it('a card with no stored finding draws no reading', () => {
    const card = draw({ finding: null });
    expect(card).toHaveTextContent('cumulative_delta');
    expect(card).toHaveTextContent(NO_READING);
    expect(card).not.toHaveTextContent('counted');
    expect(card).not.toHaveTextContent('per timeframe');
  });

  it('the fine line explains a cell', () => {
    expect(draw()).toHaveTextContent(
      "per timeframe: the delta, the price change over the same window, then the reward check: ✓ rewarded · ~ unrewarded · ✗ divergent. A dim cell is under its delta floor: it keeps its word and the card doesn't count it.",
    );
  });
});
