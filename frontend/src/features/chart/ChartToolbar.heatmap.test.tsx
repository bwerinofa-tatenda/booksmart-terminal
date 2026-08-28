/**
 * The heatmap toggle in the chart toolbar.
 *
 * A new file rather than an arm in `ChartToolbar.test.tsx`, which the
 * marker-hover sprint owns.
 *
 * The plan named `ChartControlBar.tsx` for this control and that file cannot
 * host it: it takes a controller and a ref, reads no store, and writes no
 * setting, while the `markerInfo` precedent the plan cites for the shape lives
 * here. So the toggle goes where every other per-product chart setting is
 * written. Placement inside the row is pinned below, because it is a decision
 * and not an accident of where the JSX was pasted.
 */
import { beforeEach, describe, expect, it } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { ChartToolbar } from './ChartToolbar';
import { CHART_DEFAULTS, useChartSettingsStore } from '../../store/chartSettings';

beforeEach(() => {
  useChartSettingsStore.setState({
    byProduct: { gc: { ...CHART_DEFAULTS }, es: { ...CHART_DEFAULTS }, nq: { ...CHART_DEFAULTS } },
  });
});

describe('ChartToolbar - the liquidity heatmap toggle', () => {
  it('renders unpressed, since the slice defaults OFF', () => {
    // Not a style point: ON subscribes the live column, so the server walks the
    // book twenty times a second for whoever loads the page.
    render(<ChartToolbar controller={null} product="gc" decimals={2} />);
    expect(screen.getByTitle('Liquidity heatmap behind the candles')).toHaveAttribute(
      'aria-pressed',
      'false',
    );
  });

  it('writes the per-product slice and reflects it back', () => {
    render(<ChartToolbar controller={null} product="gc" decimals={2} />);

    fireEvent.click(screen.getByTitle('Liquidity heatmap behind the candles'));
    expect(useChartSettingsStore.getState().get('gc').heatmap).toBe(true);
    expect(useChartSettingsStore.getState().get('nq').heatmap).toBe(false); // per-product
    expect(screen.getByTitle('Liquidity heatmap behind the candles')).toHaveAttribute(
      'aria-pressed',
      'true',
    );

    fireEvent.click(screen.getByTitle('Liquidity heatmap behind the candles'));
    expect(useChartSettingsStore.getState().get('gc').heatmap).toBe(false);
  });

  it('sits with the chart type, not with the pointer controls', () => {
    // It answers what is DRAWN, which is the chart-type question, where cursor,
    // marker info and the wheel all answer how the pointer behaves.
    render(<ChartToolbar controller={null} product="gc" decimals={2} />);
    const row = screen.getByTitle('Liquidity heatmap behind the candles').closest('#chartbar');
    const kids = [...(row?.children ?? [])];
    const at = (el: Element | null | undefined) =>
      kids.findIndex((k) => k === el || k.contains(el as Node));

    const type = at(screen.getByRole('group', { name: 'Chart type' }));
    const heat = at(screen.getByTitle('Liquidity heatmap behind the candles'));
    const cursor = at(screen.getByRole('group', { name: 'Cursor' }));

    expect(type).toBeGreaterThanOrEqual(0);
    expect(heat).toBeGreaterThan(type);
    expect(cursor).toBeGreaterThan(heat);
  });
});
