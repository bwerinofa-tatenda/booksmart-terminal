import { beforeEach, describe, expect, it } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { OverlayPopover } from './OverlayPopover';
import { useOverlaySettingsStore, withOverlayDefaults } from '../../store/overlaySettings';

beforeEach(() => {
  useOverlaySettingsStore.setState({
    byProduct: { gc: withOverlayDefaults({}), es: withOverlayDefaults({}), nq: withOverlayDefaults({}) },
  });
});

describe('OverlayPopover', () => {
  it('renders the seven master rows (mockup #ovPop labels)', () => {
    render(<OverlayPopover product="gc" />);
    for (const label of [
      'Key levels + descriptions',
      'High resting orders (COB)',
      'Large trades',
      'Liquidity stack/pull markers',
      'GEX walls + zero-gamma',
      'Session shading',
      'Event + signal pins',
    ]) {
      expect(screen.getByLabelText(label)).toBeInTheDocument();
    }
    expect(screen.getByText('CHART TEXT')).toBeInTheDocument();
    expect(screen.getByText('SCROLL WHEEL')).toBeInTheDocument();
  });

  it('a master checkbox writes the per-product slice', () => {
    render(<OverlayPopover product="gc" />);
    expect(useOverlaySettingsStore.getState().get('gc').pins).toBe(false);
    fireEvent.click(screen.getByLabelText('Event + signal pins'));
    expect(useOverlaySettingsStore.getState().get('gc').pins).toBe(true);
    expect(useOverlaySettingsStore.getState().get('nq').pins).toBe(false); // per-product
  });

  it('a gear opens its detail via back-navigation (one popover)', () => {
    render(<OverlayPopover product="gc" />);
    fireEvent.click(screen.getByRole('button', { name: 'KEY LEVELS settings' }));
    // gear detail: label-density controls + a back button; master rows are gone.
    expect(screen.getByText('LABEL DENSITY')).toBeInTheDocument();
    expect(screen.queryByLabelText('Large trades')).not.toBeInTheDocument();
    // back → master list.
    fireEvent.click(screen.getByRole('button', { name: /KEY LEVELS/ }));
    expect(screen.getByText('CHART OVERLAYS')).toBeInTheDocument();
    expect(screen.getByLabelText('Large trades')).toBeInTheDocument();
  });

  it('a gear field writes to the gear slice', () => {
    render(<OverlayPopover product="gc" />);
    fireEvent.click(screen.getByRole('button', { name: 'HIGH RESTING ORDERS settings' }));
    const input = screen.getByLabelText('Min block size', { selector: 'input' });
    fireEvent.change(input, { target: { value: '500' } });
    expect(useOverlaySettingsStore.getState().get('gc').cobGear.minBlockSize).toBe(500);
  });

  it('renders 0 for a legacy stack/pull gear that lacks minSize (controlled, not undefined)', () => {
    // pre-P1 same-version rehydrate leaves stackPullGear without minSize; the popover
    // read heals it to 0 so the number input stays CONTROLLED (no uncontrolled '' input).
    const legacy = withOverlayDefaults({});
    delete (legacy.stackPullGear as { minSize?: number }).minSize;
    useOverlaySettingsStore.setState({
      byProduct: { gc: legacy, es: withOverlayDefaults({}), nq: withOverlayDefaults({}) },
    });
    render(<OverlayPopover product="gc" />);
    fireEvent.click(screen.getByRole('button', { name: 'STACK / PULL settings' }));
    const input = screen.getByLabelText('Min size', { selector: 'input' }) as HTMLInputElement;
    expect(input.value).toBe('0');
  });

  it('the VP lookback select persists to the keyLevels gear slice (FIX 4)', () => {
    render(<OverlayPopover product="gc" />);
    fireEvent.click(screen.getByRole('button', { name: 'KEY LEVELS settings' }));
    expect(useOverlaySettingsStore.getState().get('gc').keyLevelsGear.vpLookback).toBe('SESSION'); // default
    fireEvent.change(screen.getByLabelText('Volume profile lookback'), { target: { value: '24H' } });
    expect(useOverlaySettingsStore.getState().get('gc').keyLevelsGear.vpLookback).toBe('24H');
  });
});
