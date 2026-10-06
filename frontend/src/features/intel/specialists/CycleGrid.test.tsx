import { describe, expect, it, vi } from 'vitest';
import type { Mock } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { gridModel } from '../intelView';
import type { Grain } from '../intelTime';
import { C0900, C1000, C1100, cyclesOf, NOW_S, NY_CAL } from '../testFixtures';
import { CycleGrid } from './CycleGrid';

type Model = ReturnType<typeof gridModel>;

interface Over {
  model?: Model;
  grain?: Grain;
  selectedCloseS?: number | null;
  onGrain?: Mock;
  onSelect?: Mock;
}

/** The grid at the fixed clock, the 30m grain, the three hourly cycles in force. */
function model(over: Partial<Parameters<typeof gridModel>[0]> = {}): Model {
  return gridModel({
    cal: NY_CAL,
    nowS: NOW_S,
    grain: '30m',
    cycles: cyclesOf(C0900, C1000, C1100),
    runs: [],
    truncated: false,
    ...over,
  });
}

/** The grid, its region, and the two callbacks a test asserts on. */
function draw(over: Over = {}) {
  const props: Required<Over> = {
    model: model(),
    grain: '30m',
    selectedCloseS: null,
    onGrain: vi.fn(),
    onSelect: vi.fn(),
    ...over,
  };
  render(
    <CycleGrid
      model={props.model}
      grain={props.grain}
      onGrain={props.onGrain}
      selectedCloseS={props.selectedCloseS}
      onSelect={props.onSelect}
    />,
  );
  return {
    card: screen.getByRole('region', { name: 'Cycles' }),
    frame: within(screen.getByRole('region', { name: 'Cycles' })).getByRole('group', {
      name: 'Cycle frame',
    }),
    onGrain: props.onGrain,
    onSelect: props.onSelect,
  };
}

/** One column's button, by the accessible name the model gave it. */
function column(hm: string): HTMLElement {
  return screen.getByRole('button', { name: `Open the ${hm} New York close` });
}

describe('CycleGrid', () => {
  it('draws the head, the frame switch and the span line', () => {
    const { card, frame } = draw();
    expect(screen.getByRole('heading', { name: 'Cycles' })).toBeInTheDocument();
    expect(within(frame).getByRole('button', { name: '4H' })).toBeInTheDocument();
    expect(within(frame).getByRole('button', { name: '1H' })).toBeInTheDocument();
    expect(within(frame).getByRole('button', { name: '30m' })).toHaveAttribute(
      'aria-pressed',
      'true',
    );
    expect(card).toHaveTextContent('24 columns · from THU 1 OCT 23:30 NY');
  });

  it('a click on a frame asks for that grain', () => {
    const { frame, onGrain } = draw();
    fireEvent.click(within(frame).getByRole('button', { name: '1H' }));
    expect(onGrain).toHaveBeenCalledWith('1h');
    fireEvent.click(within(frame).getByRole('button', { name: '4H' }));
    expect(onGrain).toHaveBeenCalledWith('4h');
  });

  it('the day header and the corner label are drawn', () => {
    draw();
    expect(screen.getByText('FRI 2 OCT')).toBeInTheDocument();
    expect(screen.getByText('close · NY')).toBeInTheDocument();
  });

  it('the day row starts in the label column', () => {
    const { card } = draw();
    const grid = card.querySelector('.itl-tl');
    expect(grid, 'the grid element .itl-tl is missing').not.toBeNull();
    const first = grid?.firstElementChild;
    expect(first?.className, 'the first child of the grid is not a label cell').toBe('itl-lab');
    expect(first?.textContent, 'the day row label cell must be empty').toBe('');
    expect(
      first?.nextElementSibling?.classList.contains('itl-day'),
      'the day groups must come right after the label cell',
    ).toBe(true);
  });

  it('the nine row labels are drawn', () => {
    draw();
    for (const label of [
      'svi',
      'cumulative_delta',
      'liquidity',
      'large_trades',
      'options',
      'candles',
      'fusion',
      'bias 4H',
      'bias 30m',
    ]) {
      expect(screen.getByText(label)).toBeInTheDocument();
    }
  });

  it('a column button opens its close', () => {
    const { onSelect } = draw();
    fireEvent.click(column('10:00'));
    expect(onSelect).toHaveBeenCalledWith(1_790_949_600);
  });

  it('the NOW column returns to live', () => {
    const { onSelect } = draw();
    expect(column('11:00')).toHaveTextContent('NOW');
    fireEvent.click(column('11:00'));
    expect(onSelect).toHaveBeenCalledWith(null);
  });

  it('the selected column is the pressed one', () => {
    const { card } = draw({ selectedCloseS: 1_790_949_600 });
    expect(within(card).getByRole('button', { name: 'Open the 10:00 New York close' })).toHaveAttribute(
      'aria-pressed',
      'true',
    );
    expect(within(card).getByRole('button', { name: 'Open the 11:00 New York close' })).toHaveAttribute(
      'aria-pressed',
      'false',
    );
    cleanup();
    const live = draw();
    expect(within(live.card).getByRole('button', { name: 'Open the 11:00 New York close' })).toHaveAttribute(
      'aria-pressed',
      'true',
    );
    expect(within(live.card).getByRole('button', { name: 'Open the 10:00 New York close' })).toHaveAttribute(
      'aria-pressed',
      'false',
    );
  });

  it('a cell is a button that carries its vote', () => {
    draw();
    const svi = screen.getByRole('button', {
      name: 'svi, run at 10:00 New York, long, in force for 2 columns',
    });
    expect(svi).toHaveTextContent('L');
    const options = screen.getByRole('button', { name: 'options, run at 11:00 New York, defer' });
    expect(options).toHaveTextContent('D');
  });

  it('a click on a cell opens the first close of its span', () => {
    const { onSelect } = draw();
    fireEvent.click(
      screen.getByRole('button', { name: 'svi, run at 10:00 New York, long, in force for 2 columns' }),
    );
    expect(onSelect).toHaveBeenCalledWith(1_790_949_600);
    fireEvent.click(screen.getByRole('button', { name: 'options, run at 11:00 New York, defer' }));
    expect(onSelect).toHaveBeenCalledWith(null);
  });

  it('a blank stretch is not a button', () => {
    const { card } = draw();
    expect(within(card).getAllByRole('button')).toHaveLength(48);
  });

  it('the legend names the five marks', () => {
    const { card } = draw();
    expect(card).toHaveTextContent('long');
    expect(card).toHaveTextContent('short');
    expect(card).toHaveTextContent('neutral, or stand aside');
    expect(card).toHaveTextContent('defer');
    expect(card).toHaveTextContent('one run, still in force');
  });

  it('the rule line names the grain', () => {
    const { card } = draw();
    expect(card).toHaveTextContent(
      'One column per 30m candle close on the New York clock; the last column is now. ' +
        'Each cell is the read in force at that close. ' +
        'A read that held across several closes is drawn as one wide cell.',
    );
  });

  it('deferred in view lists each class', () => {
    const { card } = draw();
    expect(card).toHaveTextContent('Deferred in view');
    expect(card).toHaveTextContent('options_stale × 2 (options)');
  });

  it('nothing deferred says none in view', () => {
    const { card } = draw({ model: model({ cycles: cyclesOf(C0900) }) });
    expect(card).toHaveTextContent('none in view');
  });
});
