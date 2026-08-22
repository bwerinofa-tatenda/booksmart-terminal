import { beforeEach, describe, expect, it } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { ChartToolbar } from './ChartToolbar';
import { CHART_DEFAULTS, useChartSettingsStore } from '../../store/chartSettings';

beforeEach(() => {
  useChartSettingsStore.setState({
    byProduct: { gc: { ...CHART_DEFAULTS }, es: { ...CHART_DEFAULTS }, nq: { ...CHART_DEFAULTS } },
  });
});

describe('ChartToolbar — scroll wheel mode (moved from the overlays popover)', () => {
  it('renders the wheel seg and writes the per-product wheel slice', () => {
    render(<ChartToolbar controller={null} product="gc" decimals={2} />);
    expect(screen.getByRole('group', { name: 'Scroll wheel mode' })).toBeInTheDocument();
    fireEvent.click(screen.getByTitle('Scroll wheel pans time'));
    expect(useChartSettingsStore.getState().get('gc').wheel).toBe('pan');
    expect(useChartSettingsStore.getState().get('nq').wheel).toBe('zoom'); // per-product
  });
});
