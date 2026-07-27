import { fireEvent, render, screen } from '@testing-library/react';
import { beforeEach, describe, expect, it } from 'vitest';
import { useChartToolsStore } from '../../store/chartTools';
import { useDrawingsStore, type Drawing } from '../../store/drawings';
import { ChartDrawTools } from './ChartDrawTools';

const hline = (id: string, px: number): Drawing => ({
  id,
  kind: 'hline',
  a: { ts: 1_700_000_000, px },
});

beforeEach(() => {
  useDrawingsStore.setState({ byProduct: { gc: [], es: [], nq: [] } });
  useChartToolsStore.setState({ tool: null });
});

describe('ChartDrawTools', () => {
  it('renders the three tools, none armed', () => {
    render(<ChartDrawTools product="gc" />);
    for (const t of ['Horizontal line', 'Vertical line', 'Trend line']) {
      expect(screen.getByTitle(t)).toHaveAttribute('aria-pressed', 'false');
    }
  });

  it('arms a tool, and clicking it again disarms it', () => {
    render(<ChartDrawTools product="gc" />);

    fireEvent.click(screen.getByTitle('Trend line'));
    expect(useChartToolsStore.getState().tool).toBe('trend');
    expect(screen.getByTitle('Trend line')).toHaveAttribute('aria-pressed', 'true');

    fireEvent.click(screen.getByTitle('Trend line'));
    expect(useChartToolsStore.getState().tool).toBeNull();
  });

  it('arming a second tool replaces the first', () => {
    render(<ChartDrawTools product="gc" />);
    fireEvent.click(screen.getByTitle('Horizontal line'));
    fireEvent.click(screen.getByTitle('Vertical line'));
    expect(useChartToolsStore.getState().tool).toBe('vline');
    expect(screen.getByTitle('Horizontal line')).toHaveAttribute('aria-pressed', 'false');
  });

  it('CLEAR is disabled with nothing to clear', () => {
    render(<ChartDrawTools product="gc" />);
    expect(screen.getByRole('button', { name: 'CLEAR' })).toBeDisabled();
  });

  it('CLEAR names its own blast radius and wipes only this product', () => {
    useDrawingsStore.setState({
      byProduct: { gc: [hline('a', 1), hline('b', 2)], es: [hline('c', 3)], nq: [] },
    });
    render(<ChartDrawTools product="gc" />);

    const btn = screen.getByRole('button', { name: 'CLEAR 2' });
    expect(btn).toBeEnabled();
    fireEvent.click(btn);

    expect(useDrawingsStore.getState().byProduct.gc).toEqual([]);
    expect(useDrawingsStore.getState().byProduct.es).toHaveLength(1); // untouched
    expect(screen.getByRole('button', { name: 'CLEAR' })).toBeDisabled();
  });
});
