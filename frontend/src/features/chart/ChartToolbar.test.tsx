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
    // Read path too, not only the write: the seg must render the store's value.
    expect(screen.getByTitle('Scroll wheel zooms')).toHaveAttribute('aria-pressed', 'true');
    fireEvent.click(screen.getByTitle('Scroll wheel pans time'));
    expect(useChartSettingsStore.getState().get('gc').wheel).toBe('pan');
    expect(useChartSettingsStore.getState().get('nq').wheel).toBe('zoom'); // per-product
    expect(screen.getByTitle('Scroll wheel pans time')).toHaveAttribute('aria-pressed', 'true');
  });
});

describe('ChartToolbar — marker info toggle (MH5)', () => {
  it('renders pressed, since the slice defaults ON', () => {
    render(<ChartToolbar controller={null} product="gc" decimals={2} />);
    expect(screen.getByTitle('Marker info on hover')).toHaveAttribute('aria-pressed', 'true');
  });

  it('writes the per-product slice and reflects it back', () => {
    render(<ChartToolbar controller={null} product="gc" decimals={2} />);

    fireEvent.click(screen.getByTitle('Marker info on hover'));
    expect(useChartSettingsStore.getState().get('gc').markerInfo).toBe(false);
    expect(useChartSettingsStore.getState().get('nq').markerInfo).toBe(true); // per-product
    expect(screen.getByTitle('Marker info on hover')).toHaveAttribute('aria-pressed', 'false');

    fireEvent.click(screen.getByTitle('Marker info on hover'));
    expect(useChartSettingsStore.getState().get('gc').markerInfo).toBe(true);
  });

  it('sits with the cursor control, not with the drawing tools', () => {
    // Pins the FILLED placement decision. It is a pointer-behaviour control, so it
    // groups after the cursor Seg and before ChartDrawTools. Asserted on DOM order
    // because that IS the reading order of the row.
    render(<ChartToolbar controller={null} product="gc" decimals={2} />);
    const row = screen.getByTitle('Marker info on hover').closest('#chartbar');
    const kids = [...(row?.children ?? [])];
    const at = (el: Element | null | undefined) => kids.findIndex((k) => k === el || k.contains(el as Node));

    const cursor = at(screen.getByRole('group', { name: 'Cursor' }));
    const marker = at(screen.getByTitle('Marker info on hover'));
    const draw = at(screen.getByRole('group', { name: 'Drawing tool' }));

    expect(cursor).toBeGreaterThanOrEqual(0);
    expect(marker).toBeGreaterThan(cursor);
    expect(draw).toBeGreaterThan(marker);
  });
});

describe('ChartToolbar — chart shift toggle (D629)', () => {
  const TITLE = 'Shift end of chart from right border';

  it('renders unpressed, since the slice defaults OFF', () => {
    render(<ChartToolbar controller={null} product="gc" decimals={2} />);
    expect(screen.getByTitle(TITLE)).toHaveAttribute('aria-pressed', 'false');
  });

  it('writes the per-product slice and reflects it back', () => {
    render(<ChartToolbar controller={null} product="gc" decimals={2} />);

    fireEvent.click(screen.getByTitle(TITLE));
    expect(useChartSettingsStore.getState().get('gc').shift).toBe(true);
    expect(useChartSettingsStore.getState().get('nq').shift).toBe(false); // per-product
    expect(screen.getByTitle(TITLE)).toHaveAttribute('aria-pressed', 'true');

    fireEvent.click(screen.getByTitle(TITLE));
    expect(useChartSettingsStore.getState().get('gc').shift).toBe(false);
    expect(screen.getByTitle(TITLE)).toHaveAttribute('aria-pressed', 'false');
  });

  it('sits straight after the scroll wheel control', () => {
    render(<ChartToolbar controller={null} product="gc" decimals={2} />);
    const row = screen.getByTitle(TITLE).closest('#chartbar');
    const kids = [...(row?.children ?? [])];
    const wheel = kids.indexOf(screen.getByRole('group', { name: 'Scroll wheel mode' }));
    const shift = kids.indexOf(screen.getByRole('group', { name: 'Chart shift' }));

    expect(wheel).toBeGreaterThanOrEqual(0);
    expect(shift).toBe(wheel + 1);
  });
});
