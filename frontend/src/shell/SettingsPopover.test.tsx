import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { createRef } from 'react';
import { fireEvent, screen } from '@testing-library/react';
import { createFakeDataSource, renderShell } from '../test/shellHarness';
import { SettingsPopover } from './SettingsPopover';
import { useThemeStore } from '../store/theme';

function reset(): void {
  useThemeStore.setState({
    theme: 'system',
    scheme: 'house',
    accent: 'gold',
    updown: 'classic',
    chtext: 'm',
    tint: false,
  });
}

describe('SettingsPopover — green accent swatch (round-4 FIX 4)', () => {
  beforeEach(reset);
  afterEach(reset);

  it('renders a Green swatch that selects the green accent (tint off)', () => {
    const ds = createFakeDataSource();
    const anchorRef = createRef<HTMLElement>();
    renderShell(<SettingsPopover open onClose={() => undefined} anchorRef={anchorRef} />, {
      ds,
      product: { active: 'gc' },
    });

    const green = screen.getByTitle('Green');
    expect(green).toBeInTheDocument();

    fireEvent.click(green);
    expect(useThemeStore.getState().accent).toBe('green');
    expect(useThemeStore.getState().tint).toBe(false);
  });

  it('CUSTOM selects the scheme WITHOUT disturbing the theme (operator 2026-07-28)', () => {
    // The two controls are orthogonal axes. If CUSTOM were wired as a third theme
    // it would have to overwrite `theme`, and the operator's DARK/LIGHT choice —
    // or `system`, which is the default here — would silently change with it.
    const ds = createFakeDataSource();
    const anchorRef = createRef<HTMLElement>();
    renderShell(<SettingsPopover open onClose={() => undefined} anchorRef={anchorRef} />, {
      ds,
      product: { active: 'gc' },
    });

    // getByText, not getByRole: the Popover portal starts `visibility: hidden` and
    // only becomes visible once its layout effect has measured the anchor, which
    // never happens under jsdom — role queries skip the a11y-hidden subtree. The
    // green-swatch test above uses getByTitle for the same reason.
    fireEvent.click(screen.getByText('CUSTOM'));
    expect(useThemeStore.getState().scheme).toBe('custom');
    expect(useThemeStore.getState().theme).toBe('system');

    fireEvent.click(screen.getByText('HOUSE'));
    expect(useThemeStore.getState().scheme).toBe('house');
  });
});
