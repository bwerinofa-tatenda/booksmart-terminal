import { beforeEach, describe, expect, it } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { OverlayPopover } from './OverlayPopover';
import { useOverlaySettingsStore, withOverlayDefaults } from '../../store/overlaySettings';
import { useOverlayFloorsStore } from '../../store/overlayFloors';
import { useVpFallbackStore } from '../../store/vpFallback';

beforeEach(() => {
  useOverlaySettingsStore.setState({
    byProduct: { gc: withOverlayDefaults({}), es: withOverlayDefaults({}), nq: withOverlayDefaults({}) },
  });
  useOverlayFloorsStore.getState().reset();
  useVpFallbackStore.getState().reset();
});

describe('OverlayPopover', () => {
  it('renders the nine master rows (mockup #ovPop labels, then volume, then news)', () => {
    render(<OverlayPopover product="gc" />);
    for (const label of [
      'Key Levels',
      'Resting orders',
      'Large trades',
      'Liquidity stack/pull markers',
      'GEX walls + zero-gamma',
      'Session shading',
      'Event + signal pins',
      // Appended rather than slotted in: the seven above are the mockup's own
      // order, verbatim, and volume has no place in it.
      'Volume bars',
      'News',
    ]) {
      expect(screen.getByLabelText(label)).toBeInTheDocument();
    }
    // Moved out 2026-08-22: CHART TEXT to the settings popover, SCROLL WHEEL to the
    // chart toolbar. Absence here is the pin on that move — by role as well as by
    // heading text, so a heading-less re-add of either control is still caught.
    expect(screen.queryByText('CHART TEXT')).toBeNull();
    expect(screen.queryByText('SCROLL WHEEL')).toBeNull();
    expect(screen.queryByRole('group', { name: 'Chart text size' })).toBeNull();
    expect(screen.queryByRole('group', { name: 'Scroll wheel mode' })).toBeNull();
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
    // gear detail: the key-levels controls + a back button; master rows are gone.
    expect(screen.getByText('VOLUME PROFILE LOOKBACK')).toBeInTheDocument();
    expect(screen.queryByLabelText('Large trades')).not.toBeInTheDocument();
    // back → master list.
    fireEvent.click(screen.getByRole('button', { name: /KEY LEVELS/ }));
    expect(screen.getByText('CHART OVERLAYS')).toBeInTheDocument();
    expect(screen.getByLabelText('Large trades')).toBeInTheDocument();
  });

  it('a gear field writes to the gear slice', () => {
    render(<OverlayPopover product="gc" />);
    fireEvent.click(screen.getByRole('button', { name: 'RESTING ORDERS settings' }));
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

  it('the volume colour mode persists to its gear slice', () => {
    render(<OverlayPopover product="gc" />);
    fireEvent.click(screen.getByRole('button', { name: 'VOLUME BARS settings' }));
    expect(useOverlaySettingsStore.getState().get('gc').volumeGear.colorMode).toBe('delta');
    fireEvent.click(screen.getByRole('button', { name: 'RETURN' }));
    expect(useOverlaySettingsStore.getState().get('gc').volumeGear.colorMode).toBe('return');
  });

  it('the VP lookback select persists to the keyLevels gear slice (FIX 4)', () => {
    render(<OverlayPopover product="gc" />);
    fireEvent.click(screen.getByRole('button', { name: 'KEY LEVELS settings' }));
    expect(useOverlaySettingsStore.getState().get('gc').keyLevelsGear.vpLookback).toBe('SESSION'); // default
    fireEvent.change(screen.getByLabelText('Volume profile lookback'), { target: { value: '24H' } });
    expect(useOverlaySettingsStore.getState().get('gc').keyLevelsGear.vpLookback).toBe('24H');
  });

  // V4, as ruling 8 of 2026-08-18 leaves it. TWO controls under the lookback select now:
  // the band toggle (VD10) and R8's name-tag toggle. C3's two greyscale controls are gone,
  // `vpDeltaGrey` because the operator removed it and `vpGrey` because ruling 2 makes grey
  // the volume profile's only appearance, which leaves that switch nothing to switch to.
  it('the two VP/DP controls render under the lookback select', () => {
    render(<OverlayPopover product="gc" />);
    fireEvent.click(screen.getByRole('button', { name: 'KEY LEVELS settings' }));
    const band = screen.getByLabelText('Show volume + delta profile') as HTMLInputElement;
    const tags = screen.getByLabelText('Name POC, VAH and VAL in the band') as HTMLInputElement;
    expect(band.checked).toBe(true);
    expect(tags.checked).toBe(true);
    expect(screen.queryByLabelText('Greyscale volume profile')).toBeNull();
    expect(screen.queryByLabelText('Greyscale delta profile')).toBeNull();
  });

  it('the tag toggle writes its own field and leaves the band alone', () => {
    render(<OverlayPopover product="gc" />);
    fireEvent.click(screen.getByRole('button', { name: 'KEY LEVELS settings' }));
    fireEvent.click(screen.getByLabelText('Name POC, VAH and VAL in the band'));

    const gear = useOverlaySettingsStore.getState().get('gc').keyLevelsGear;
    expect(gear.vpTags).toBe(false);
    expect(gear.vpProfileBand).toBe(true);
    expect(useOverlaySettingsStore.getState().get('nq').keyLevelsGear.vpTags).toBe(true); // per-product
  });

  it('shows the two VP/DP controls at their defaults when the gear predates them', () => {
    // This is the state EVERY existing user is in, not an edge case: the persist version
    // was not bumped when these fields were added, so `migrate` never runs and the
    // rehydrated gear reaches the popover with them absent. That makes the `??` fallbacks
    // here the real runtime defaults, so they are what has to be pinned.
    const gear = { ...withOverlayDefaults({}).keyLevelsGear } as Record<string, unknown>;
    delete gear.vpProfileBand;
    delete gear.vpTags;
    useOverlaySettingsStore.setState({
      byProduct: {
        ...useOverlaySettingsStore.getState().byProduct,
        gc: { ...withOverlayDefaults({}), keyLevelsGear: gear as never },
      },
    });

    render(<OverlayPopover product="gc" />);
    fireEvent.click(screen.getByRole('button', { name: 'KEY LEVELS settings' }));
    expect(screen.getByLabelText('Show volume + delta profile')).toBeChecked();
    expect(screen.getByLabelText('Name POC, VAH and VAL in the band')).toBeChecked();
  });

  it('the band toggle writes its own field and nothing else', () => {
    render(<OverlayPopover product="gc" />);
    fireEvent.click(screen.getByRole('button', { name: 'KEY LEVELS settings' }));
    fireEvent.click(screen.getByLabelText('Show volume + delta profile'));

    const gear = useOverlaySettingsStore.getState().get('gc').keyLevelsGear;
    expect(gear.vpProfileBand).toBe(false);
    expect(gear.vpTags).toBe(true);
    expect(gear.vpLookback).toBe('SESSION');
  });

  // D265. The lookback the trader set is the one place the substitution means anything, so
  // it is where the substitution is reported. It replaces the ` · SESSION` label suffix,
  // which said it on the three prices instead, where it read as a property of the levels.
  it('says nothing under the lookback until a window actually falls back', () => {
    render(<OverlayPopover product="gc" />);
    fireEvent.click(screen.getByRole('button', { name: 'KEY LEVELS settings' }));
    expect(screen.queryByTestId('vp-lookback-fallback')).toBeNull();
  });

  it('reports the substituted session profile under the lookback select', () => {
    useVpFallbackStore.getState().observe('gc', true);
    render(<OverlayPopover product="gc" />);
    fireEvent.click(screen.getByRole('button', { name: 'KEY LEVELS settings' }));
    expect(screen.getByTestId('vp-lookback-fallback')).toHaveTextContent(/session profile/i);
  });

  it('reports it per product, so an empty window on ES does not mark GC', () => {
    useVpFallbackStore.getState().observe('es', true);
    render(<OverlayPopover product="gc" />);
    fireEvent.click(screen.getByRole('button', { name: 'KEY LEVELS settings' }));
    expect(screen.queryByTestId('vp-lookback-fallback')).toBeNull();
  });

  // The pins gear is a group of CHART toggles, so a row here that draws nothing is
  // mislabelled by its location rather than merely inert. Asserting the SET is what
  // outlives the fix: L3 step 10 turns four into five (plan section 8.2 item 8).
  it('the pins gear carries only toggles that draw on the chart', () => {
    render(<OverlayPopover product="gc" />);
    fireEvent.click(screen.getByRole('button', { name: 'EVENT + SIGNAL PINS settings' }));
    // SIZE MODE is a Seg of buttons, so every checkbox here is a pin toggle.
    expect(screen.getAllByRole('checkbox')).toHaveLength(5);
    // Bias is back, and only now: L3 step 10 gives it a reader in overlays/pins.ts,
    // which is the whole basis on which deleting it was ratified. News is not here:
    // it draws at a time rather than at a price and has its own master row.
    for (const label of ['Absorption', 'Sweeps', 'Reactions', 'Signals', 'Bias']) {
      expect(screen.getByLabelText(label)).toBeInTheDocument();
    }
    expect(screen.queryByLabelText('News')).toBeNull();
  });

  it('the News row starts on, has no gear, and writes its own field', () => {
    render(<OverlayPopover product="gc" />);
    const news = screen.getByLabelText('News') as HTMLInputElement;
    expect(news.checked).toBe(true);
    // Nine rows and eight gears: one switch is the whole of the news setting.
    expect(screen.getAllByRole('button', { name: / settings$/ })).toHaveLength(8);

    fireEvent.click(news);
    expect(useOverlaySettingsStore.getState().get('gc').news).toBe(false);
    expect(useOverlaySettingsStore.getState().get('gc').pins).toBe(false); // the neighbouring master is untouched
    expect(useOverlaySettingsStore.getState().get('nq').news).toBe(true); // per-product
  });

  it('the pins gear offers no signal toggle and no bias toggle', () => {
    render(<OverlayPopover product="gc" />);
    fireEvent.click(screen.getByRole('button', { name: /PINS settings$/ }));
    expect(screen.queryByLabelText('Signals')).toBeNull();
    expect(screen.queryByLabelText('Bias')).toBeNull();
    // The control: the gear did open, on the toggles that stay.
    for (const label of ['Absorption', 'Sweeps', 'Reactions']) {
      expect(screen.getByLabelText(label)).toBeInTheDocument();
    }
  });

  it('no overlay row or gear button names signals', () => {
    render(<OverlayPopover product="gc" />);
    expect(screen.queryAllByLabelText(/signal/i)).toEqual([]);
    expect(screen.getByLabelText('Event pins')).toBeInTheDocument();
  });
});

/**
 * #144 — the backend already floors the quantity these two fields filter, so a value
 * below the floor was a silent no-op. The gear had to say so; a plausible small number
 * that changes nothing reads as a broken filter.
 *
 * D383 SPLIT THAT IN TWO AND ONLY THE COB HALF SURVIVES. MIN PRINT SIZE is now the
 * chart's DRAWING floor: a value below `threshold_contracts` drives the `trades` history
 * domain and draws raw tape between the two numbers, so nothing about it is inert any
 * more and the field carries no floor line at all. Keeping one would state that the
 * control does nothing at exactly the values D383 built for it.
 *
 * MIN BLOCK SIZE has no such domain behind it. `cob.py`'s `block_min_size` is still a
 * hard floor, so every assertion below is the #144 arm it replaced, moved to the gear
 * where it is still true.
 */
describe('OverlayPopover — the backend floor under a numeric filter (#144, D383)', () => {
  function openLargeTrades(product: 'gc' | 'es' | 'nq') {
    render(<OverlayPopover product={product} />);
    fireEvent.click(screen.getByRole('button', { name: 'LARGE TRADES settings' }));
  }

  function openCob(product: 'gc' | 'es' | 'nq') {
    render(<OverlayPopover product={product} />);
    fireEvent.click(screen.getByRole('button', { name: 'RESTING ORDERS settings' }));
  }

  it('says nothing about a feed floor under MIN PRINT SIZE — below the gate is where it now works', () => {
    // ES alerts at threshold_contracts=25. Under D383 a 5 here is not inert: it fetches
    // the tape between 5 and 25 and draws it.
    useOverlayFloorsStore.getState().observe('es', 'largeTrades', 25);
    useOverlaySettingsStore.getState().setGear('es', 'largeTradesGear', { minPrintSize: 5 });
    openLargeTrades('es');
    expect(screen.queryByText(/No effect/)).not.toBeInTheDocument();
    expect(screen.queryByText(/Feed floor/)).not.toBeInTheDocument();
  });

  it('says nothing about it above the gate either — the field has no floor now, not a quieter one', () => {
    useOverlayFloorsStore.getState().observe('es', 'largeTrades', 25);
    useOverlaySettingsStore.getState().setGear('es', 'largeTradesGear', { minPrintSize: 150 });
    openLargeTrades('es');
    expect(screen.queryByText(/Feed floor/)).not.toBeInTheDocument();
  });

  it('warns that a min block size below the observed floor filters nothing', () => {
    // ES blocks only reach the frame at block_min_size=2000, so 500 excludes nothing.
    useOverlayFloorsStore.getState().observe('es', 'cobBlock', 2000);
    useOverlaySettingsStore.getState().setGear('es', 'cobGear', { minBlockSize: 500 });
    openCob('es');
    expect(screen.getByText('No effect below the 2000 feed floor')).toBeInTheDocument();
  });

  it('states the floor without warning once the value can actually exclude something', () => {
    useOverlayFloorsStore.getState().observe('es', 'cobBlock', 2000);
    useOverlaySettingsStore.getState().setGear('es', 'cobGear', { minBlockSize: 2500 });
    openCob('es');
    expect(screen.queryByText(/No effect/)).not.toBeInTheDocument();
    expect(screen.getByText('Feed floor: 2000')).toBeInTheDocument();
  });

  it('does not warn at the floor itself — >= the floor is a real (if total) selection', () => {
    useOverlayFloorsStore.getState().observe('es', 'cobBlock', 2000);
    useOverlaySettingsStore.getState().setGear('es', 'cobGear', { minBlockSize: 2000 });
    openCob('es');
    expect(screen.queryByText(/No effect/)).not.toBeInTheDocument();
  });

  it('does not warn at 0 — 0 is the OFF sentinel, not a dead filter', () => {
    useOverlayFloorsStore.getState().observe('es', 'cobBlock', 2000);
    openCob('es'); // minBlockSize stays at its 0 default
    expect(screen.queryByText(/No effect/)).not.toBeInTheDocument();
    expect(screen.getByText('Feed floor: 2000')).toBeInTheDocument();
  });

  it('says nothing about a floor it has not observed (never a frontend constant)', () => {
    // The floors are live backend config that #145 may move. A hardcoded table would
    // print a stale number here instead of staying silent.
    useOverlaySettingsStore.getState().setGear('gc', 'cobGear', { minBlockSize: 5 });
    openCob('gc');
    expect(screen.queryByText(/No effect/)).not.toBeInTheDocument();
    expect(screen.queryByText(/Feed floor/)).not.toBeInTheDocument();
  });

  it('reads the floor per product — ES 2000 does not leak onto GC', () => {
    useOverlayFloorsStore.getState().observe('es', 'cobBlock', 2000);
    useOverlayFloorsStore.getState().observe('gc', 'cobBlock', 20);
    useOverlaySettingsStore.getState().setGear('gc', 'cobGear', { minBlockSize: 50 });
    openCob('gc');
    // 50 is inert on ES (floor 2000) but a live filter on GC (floor 20).
    expect(screen.queryByText(/No effect/)).not.toBeInTheDocument();
    expect(screen.getByText('Feed floor: 20')).toBeInTheDocument();
  });
});
