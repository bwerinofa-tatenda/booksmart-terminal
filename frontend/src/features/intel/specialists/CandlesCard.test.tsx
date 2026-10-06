import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import type { SpecialistFinding } from './specialistCycle';
import { finding } from '../testFixtures';
import { NO_CELLS, NO_READING } from '../wording';
import { CandlesCard } from './CandlesCard';

/** The five candle cells the run stored, in the order it stored them. */
const CELLS = {
  timeframes: [
    { tf: '15m', state: 'SELLERS_LEAN', flow: 'FLOW_FLAT', lean: 'NONE' },
    { tf: '30m', state: 'SELLERS_IN_CONTROL', flow: 'FLOW_WITH', lean: 'DOWN' },
    { tf: '1h', state: 'BUYERS_IN_CONTROL', flow: 'FLOW_AGAINST', lean: 'UP' },
    { tf: '4h', state: 'BALANCED', flow: null, lean: null },
    { tf: 'daily', state: null, flow: 'FLOW_FLAT', lean: 'NONE' },
  ],
};

const BASE = { bias: 'SHORT', state: 'SELLERS_IN_CONTROL' };

/** The `candles` row that stored `cells`. */
function withCells(cells: unknown): SpecialistFinding {
  return finding('candles', { ...BASE, cells });
}

/** The card, found as the region named by its key. */
function draw(over: { finding?: SpecialistFinding | null; hl?: boolean } = {}): HTMLElement {
  const props = { finding: withCells(CELLS), hl: false, ...over };
  render(<CandlesCard finding={props.finding} hl={props.hl} />);
  return screen.getByRole('region', { name: 'candles' });
}

/** One timeframe's cell, found by its own name. */
function cell(name: string): HTMLElement {
  return screen.getByRole('listitem', { name });
}

describe('CandlesCard', () => {
  it('draws the key, the state, the vote and the vote line', () => {
    const card = draw();
    expect(card).toHaveTextContent('candles');
    expect(card).toHaveTextContent('SELLERS_IN_CONTROL');
    expect(card).toHaveTextContent('▼ SHORT');
    expect(card).toHaveTextContent('votes the 30m lean: ▼ down');
  });

  describe('a cell shows the candle state, then the flow and the lean', () => {
    it('flat flow, no lean', () => {
      draw();
      const fifteen = cell('15m');
      expect(fifteen).toHaveTextContent('SELLERS_LEAN');
      expect(fifteen).toHaveTextContent('· flat · ○ none');
    });

    it('flow with the move', () => {
      draw();
      const thirty = cell('30m');
      expect(thirty).toHaveTextContent('SELLERS_IN_CONTROL');
      expect(thirty).toHaveTextContent('◆ with · ▼ down');
    });

    it('flow against the move', () => {
      draw();
      const one = cell('1h');
      expect(one).toHaveTextContent('BUYERS_IN_CONTROL');
      expect(one).toHaveTextContent('◇ against · ▲ up');
    });
  });

  it('the cells are named in the stored order, daily as 1d, with their tags', () => {
    draw();
    expect(screen.getAllByRole('listitem').map((li) => li.getAttribute('aria-label'))).toEqual([
      '15m',
      '30m',
      '1h',
      '4h',
      '1d',
    ]);
    expect(cell('15m')).toHaveTextContent('H12');
    expect(cell('30m')).toHaveTextContent('STATE');
    expect(cell('4h')).toHaveTextContent('STATE');
    expect(cell('1h')).not.toHaveTextContent('STATE');
    expect(cell('1d')).not.toHaveTextContent('STATE');
    expect(cell('1h')).not.toHaveTextContent('H12');
    expect(cell('1d')).not.toHaveTextContent('H12');
  });

  it('a missing word draws a dash', () => {
    draw();
    expect(cell('4h')).toHaveTextContent('BALANCED');
    expect(cell('4h')).toHaveTextContent('— · —');
    expect(cell('1d')).toHaveTextContent('—');
    expect(cell('1d')).toHaveTextContent('· flat · ○ none');
  });

  it('the H12 sentence follows the 15m cell', () => {
    expect(draw()).toHaveTextContent(
      'H12 reads the 15m candle: SELLERS_LEAN refuses nothing. Both sides pass.',
    );
  });

  it('a run that stored no cells says so', () => {
    const card = draw({ finding: finding('candles', { ...BASE, cells: null }) });
    expect(card).toHaveTextContent(NO_CELLS);
    expect(card).toHaveTextContent('SELLERS_IN_CONTROL');
    expect(card).not.toHaveTextContent('votes the 30m lean');
    expect(card).not.toHaveTextContent('H12 reads');
    expect(screen.queryAllByRole('listitem')).toHaveLength(0);
  });

  it('a card with no stored finding draws no reading', () => {
    const card = draw({ finding: null });
    expect(card).toHaveTextContent('candles');
    expect(card).toHaveTextContent(NO_READING);
    expect(card).not.toHaveTextContent('candle state, then flow');
  });

  it('the fine line explains a cell', () => {
    expect(draw()).toHaveTextContent(
      'candle state, then flow: ◆ with · ◇ against · · flat, then lean: ▲ up · ▼ down · ○ none',
    );
  });
});
