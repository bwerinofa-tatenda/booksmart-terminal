import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { createRef } from 'react';
import { Route, Routes } from 'react-router';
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

  it('every swatch paints through BOTH variants of its OWN accent pair', () => {
    // A swatch is a picker: its whole job is to show the colour selecting it will
    // apply. Two ways the literal hexes it used to carry got that wrong —
    //   * variant: `#B9892F` is `--gold-d`, so under LIGHT every swatch showed the
    //     dark variant while the app painted `--gold-l`; and
    //   * scheme:  tokens.css re-points `--green-d/-l` to the operator's MetaTrader
    //     green under [data-scheme="custom"], and [data-accent="green"] resolves
    //     the accent THROUGH that pair, so the Green swatch stayed house green
    //     while every other surface changed.
    // Both are pinned here: each background must name its own stem's -l AND -d, and
    // no other accent's stem (which a copy-paste would).
    const STEMS = ['gold', 'ice', 'violet', 'slate', 'green'] as const;
    const ds = createFakeDataSource();
    const anchorRef = createRef<HTMLElement>();
    renderShell(<SettingsPopover open onClose={() => undefined} anchorRef={anchorRef} />, {
      ds,
      product: { active: 'gc' },
    });

    for (const stem of STEMS) {
      const label = stem[0].toUpperCase() + stem.slice(1);
      const bg = screen.getByTitle(label).style.background;
      expect(bg).toContain(`--${stem}-l`);
      expect(bg).toContain(`--${stem}-d`);
      for (const other of STEMS.filter((s) => s !== stem)) {
        expect(bg).not.toContain(`--${other}-`);
      }
    }
  });

  it('no swatch names a colour literal — #35A26C especially is NOT the green', () => {
    // #35A26C is the house green the Green swatch used to hard-code. It is still a
    // real token value (`--green-d` under the HOUSE scheme), which is exactly why
    // asserting it is absent is the load-bearing check: the swatch must reach the
    // colour by reference, so that CUSTOM's #31B95F reaches it too.
    const ds = createFakeDataSource();
    const anchorRef = createRef<HTMLElement>();
    renderShell(<SettingsPopover open onClose={() => undefined} anchorRef={anchorRef} />, {
      ds,
      product: { active: 'gc' },
    });

    for (const label of ['Gold', 'Ice', 'Violet', 'Slate', 'Green']) {
      expect(screen.getByTitle(label).style.background).not.toMatch(/#[0-9a-f]{3,8}/i);
    }
    expect(screen.getByTitle('Green').style.background).not.toContain('35A26C');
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

describe('SettingsPopover — chart text size (moved from the overlays popover)', () => {
  beforeEach(reset);
  afterEach(reset);

  it('renders the CHART TEXT seg and writes the app-wide chtext slice', () => {
    const ds = createFakeDataSource();
    const anchorRef = createRef<HTMLElement>();
    renderShell(<SettingsPopover open onClose={() => undefined} anchorRef={anchorRef} />, {
      ds,
      product: { active: 'gc' },
    });

    expect(screen.getByText('CHART TEXT')).toBeInTheDocument();
    // getByText, not getByRole — see the CUSTOM test above for why (portal a11y-hidden).
    // Read path: the seg must render the store's value ('m' from reset), not a constant.
    expect(screen.getByText('M')).toHaveAttribute('aria-pressed', 'true');
    fireEvent.click(screen.getByText('XL'));
    expect(useThemeStore.getState().chtext).toBe('xl');
    expect(screen.getByText('XL')).toHaveAttribute('aria-pressed', 'true');
  });
});

describe('SettingsPopover — ALL SETTINGS entry to the full settings page', () => {
  beforeEach(reset);
  afterEach(reset);

  it('routes to the active product settings page and closes the popover', () => {
    // Through the seam: real Routes, so the assertion is the route the click
    // lands on, not a captured callback. The product is ES to prove the row
    // follows the routed product rather than hard-coding /gc.
    let closed = 0;
    const ds = createFakeDataSource();
    const anchorRef = createRef<HTMLElement>();
    renderShell(
      <>
        <Routes>
          <Route path="/:product/settings" element={<div>SETTINGS PAGE MARKER</div>} />
          <Route path="*" element={<div>OTHER PAGE MARKER</div>} />
        </Routes>
        <SettingsPopover open onClose={() => { closed += 1; }} anchorRef={anchorRef} />
      </>,
      { ds, product: { active: 'es' } },
    );

    expect(screen.getByText('ALL SETTINGS')).toBeInTheDocument();
    fireEvent.click(screen.getByText('ALL SETTINGS'));
    expect(screen.getByText('SETTINGS PAGE MARKER')).toBeInTheDocument();
    expect(screen.queryByText('OTHER PAGE MARKER')).not.toBeInTheDocument();
    expect(closed).toBe(1);
  });
});
