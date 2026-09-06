/**
 * The heatmap settings popover (D500).
 *
 * Every arm asserts through the STORE, which is the seam the chart reads: the
 * popover's own markup is formatting and the engine never sees it. The one
 * exception is the threshold control, where which control is on screen IS the
 * behaviour under test.
 *
 * "Show heatmap" writes `chartSettings`, not the heatmap slice, and that split is
 * pinned here because it is the one field in this panel whose home is elsewhere.
 */
import { beforeEach, describe, expect, it } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { CHART_DEFAULTS, useChartSettingsStore } from '../../store/chartSettings';
import { HEATMAP_DEFAULTS, useHeatmapSettingsStore } from '../../store/heatmapSettings';
import { HeatmapPopover } from './HeatmapPopover';

beforeEach(() => {
  useChartSettingsStore.setState({
    byProduct: { gc: { ...CHART_DEFAULTS }, es: { ...CHART_DEFAULTS }, nq: { ...CHART_DEFAULTS } },
  });
  useHeatmapSettingsStore.setState({
    byProduct: {
      gc: { ...HEATMAP_DEFAULTS },
      es: { ...HEATMAP_DEFAULTS },
      nq: { ...HEATMAP_DEFAULTS },
    },
  });
});

const heat = () => useHeatmapSettingsStore.getState().get('gc');

describe('HeatmapPopover - the toggles reach the store', () => {
  it('writes "Show heatmap" to the chart slice, not to the heatmap one', () => {
    // The two stores are one click apart in this panel. The chart slice is what
    // subscribes the live column, so a write to the wrong one turns nothing on.
    render(<HeatmapPopover product="gc" />);

    fireEvent.click(screen.getByLabelText('Show heatmap'));

    expect(useChartSettingsStore.getState().get('gc').heatmap).toBe(true);
    expect(heat()).toEqual(HEATMAP_DEFAULTS);
  });

  it('writes the palette', () => {
    render(<HeatmapPopover product="gc" />);

    fireEvent.click(screen.getByRole('button', { name: 'VIRIDIS' }));

    expect(heat().palette).toBe('viridis');
  });

  it('marks the stored palette as the pressed one', () => {
    // Without this the panel opens showing THERMAL whatever is drawn, and the
    // trader cannot tell which of the four is in force.
    useHeatmapSettingsStore.getState().set('gc', { palette: 'grey' });
    render(<HeatmapPopover product="gc" />);

    expect(screen.getByRole('button', { name: 'GREY' })).toHaveAttribute('aria-pressed', 'true');
    expect(screen.getByRole('button', { name: 'THERMAL' })).toHaveAttribute('aria-pressed', 'false');
  });

  it('shows a seven-stop gradient swatch for the thermal palette', () => {
    // The swatch is generated from the ramp, never hand-typed, so counting
    // the stops is what pins the two together.
    render(<HeatmapPopover product="gc" />);

    const swatch = screen.getByTestId('palette-swatch-thermal');
    expect(swatch.style.background).toContain('linear-gradient');
    expect(swatch.style.background.match(/rgb\(/g)).toHaveLength(7);
  });

  it('gives every swatch a painted area, not just a background', () => {
    // Council A7, both legs. The spans are empty flex items inside `.seg
    // button`, which is `display:flex;align-items:center`, so with no size of
    // their own they collapse to 0 by 0 and the gradient paints nothing. The
    // arm above passes on an element the user cannot see, which is why the
    // size is asserted here rather than folded into it.
    render(<HeatmapPopover product="gc" />);

    for (const palette of ['thermal', 'inferno', 'viridis', 'grey']) {
      const el = screen.getByTestId(`palette-swatch-${palette}`);
      expect(parseFloat(el.style.width)).toBeGreaterThan(0);
      expect(parseFloat(el.style.height)).toBeGreaterThan(0);
    }
  });

  it('writes the three remaining checkboxes to their own fields', () => {
    render(<HeatmapPopover product="gc" />);

    fireEvent.click(screen.getByLabelText('Hover info'));
    fireEvent.click(screen.getByLabelText('Light mode'));
    fireEvent.click(screen.getByLabelText('Hide candles'));

    expect(heat().hoverInfo).toBe(true);
    expect(heat().lightMode).toBe(true);
    expect(heat().hideCandles).toBe(true);
  });

  it('writes gc alone, leaving the other products at their defaults', () => {
    render(<HeatmapPopover product="gc" />);

    fireEvent.click(screen.getByLabelText('Light mode'));

    expect(useHeatmapSettingsStore.getState().get('nq')).toEqual(HEATMAP_DEFAULTS);
  });

  it('reflects a stored checkbox back, rather than starting from the default', () => {
    useHeatmapSettingsStore.getState().set('gc', { hideCandles: true });
    render(<HeatmapPopover product="gc" />);

    expect(screen.getByLabelText('Hide candles')).toBeChecked();
  });

  it('reads the product it was given, not a fixed one', () => {
    // The write side and the read side are separate wires and only one of them is
    // pinned by the arm above. Reading a fixed product shows the trader gc's palette
    // and gc's boxes while nq is on screen, with every write still landing correctly,
    // so the panel disagrees with the chart and nothing in it looks wrong.
    useHeatmapSettingsStore.getState().set('nq', { palette: 'grey', hideCandles: true });
    render(<HeatmapPopover product="nq" />);

    expect(screen.getByRole('button', { name: 'GREY' })).toHaveAttribute('aria-pressed', 'true');
    expect(screen.getByLabelText('Hide candles')).toBeChecked();
  });
});

describe('HeatmapPopover - the volume filter', () => {
  it('writes the filter toggle', () => {
    render(<HeatmapPopover product="gc" />);

    fireEvent.click(screen.getByLabelText('Volume filter'));

    expect(heat().volumeFilter).toBe(true);
  });

  it('shows the percent slider while the unit is percent', () => {
    useHeatmapSettingsStore.getState().set('gc', { volumeFilter: true });
    render(<HeatmapPopover product="gc" />);

    fireEvent.change(screen.getByLabelText('Threshold %'), { target: { value: '65' } });

    expect(heat().filterPercent).toBe(65);
    expect(screen.queryByLabelText('Threshold (contracts)')).toBeNull();
  });

  it('swaps to the contracts field when the unit changes', () => {
    // ONE control, whose identity follows the unit. Two controls on screen at once
    // is the defect this pins: the trader edits the one the shader is not reading.
    useHeatmapSettingsStore.getState().set('gc', { volumeFilter: true });
    render(<HeatmapPopover product="gc" />);

    fireEvent.click(screen.getByLabelText('Use contracts'));

    expect(heat().filterUnit).toBe('contracts');
    expect(screen.queryByLabelText('Threshold %')).toBeNull();

    fireEvent.change(screen.getByLabelText('Threshold (contracts)'), { target: { value: '900' } });
    expect(heat().filterContracts).toBe(900);
  });

  it('disables the unit and the threshold while the filter is off', () => {
    // Off is the default, so this is what the panel looks like when it first opens.
    render(<HeatmapPopover product="gc" />);

    expect(screen.getByLabelText('Use contracts')).toBeDisabled();
    expect(screen.getByLabelText('Threshold %')).toBeDisabled();
  });

  it('enables them once the filter is on', () => {
    // The positive control for the arm above: a panel that disabled them
    // unconditionally would pass that one and lock the filter out entirely.
    useHeatmapSettingsStore.getState().set('gc', { volumeFilter: true });
    render(<HeatmapPopover product="gc" />);

    expect(screen.getByLabelText('Use contracts')).toBeEnabled();
    expect(screen.getByLabelText('Threshold %')).toBeEnabled();
  });
});

describe('HeatmapPopover - the curve controls', () => {
  // Council A2, both legs: these two asserted a type and a range, and the
  // arranged value already satisfied both, so deleting either onChange left
  // them green. Codex replayed it with each handler stubbed to a no-op and got
  // 2 passed, 0 failed. Assert the value the slider wrote instead, which is the
  // only thing that distinguishes a live handler from a dead one. The `as
  // never` casts went with them: both fields are on ProductHeatmapSettings, so
  // the cast bought nothing and would have hidden a typo'd field name.
  it('renders the contrast slider at the stored value and writes the new one back', () => {
    useHeatmapSettingsStore.getState().set('gc', { gamma: 0.5 });
    render(<HeatmapPopover product="gc" />);

    const slider = screen.getByLabelText('Contrast');
    expect(Number((slider as HTMLInputElement).value)).toBeCloseTo(0.5);

    fireEvent.change(slider, { target: { value: '1.5' } });
    expect(heat().gamma).toBeCloseTo(1.5);
  });

  it('renders the exposure slider at the stored value and writes the new one back', () => {
    useHeatmapSettingsStore.getState().set('gc', { exposure: 2 });
    render(<HeatmapPopover product="gc" />);

    const slider = screen.getByLabelText('Exposure');
    expect(Number((slider as HTMLInputElement).value)).toBeCloseTo(2);

    fireEvent.change(slider, { target: { value: '0.5' } });
    expect(heat().exposure).toBeCloseTo(0.5);
  });
});
