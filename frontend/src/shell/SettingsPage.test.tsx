import { afterEach, describe, expect, it } from 'vitest';
import { fireEvent, screen } from '@testing-library/react';
import { useUiStore } from '../store/ui';
import { createFakeDataSource, renderShell } from '../test/shellHarness';
import { SettingsPage } from './SettingsPage';

describe('SettingsPage (D18)', () => {
  afterEach(() => useUiStore.setState({ uiScalePct: 100 }));

  it('renders the remaining setting cards', () => {
    const ds = createFakeDataSource();
    renderShell(<SettingsPage />, { ds, product: { active: 'gc' } });
    for (const t of ['APPEARANCE', 'PEEK (ES / NQ)', 'SESSION']) {
      expect(screen.getByText(t)).toBeInTheDocument();
    }
    expect(screen.getByText(/CHART DEFAULTS/)).toBeInTheDocument();
  });

  it('the UI text-scale control writes the ui store', () => {
    const ds = createFakeDataSource();
    renderShell(<SettingsPage />, { ds, product: { active: 'gc' } });
    fireEvent.click(screen.getByRole('button', { name: '90%' }));
    expect(useUiStore.getState().uiScalePct).toBe(90);
  });

  it('the Green swatch reaches the accent pair by reference, not by literal', () => {
    // The page carries its OWN copy of the swatch list, so it can regress back to a
    // literal independently of the popover. Same reason as there: tokens.css
    // re-points --green-d/-l under [data-scheme="custom"], and only a reference
    // follows it. #35A26C is the house green it used to hard-code.
    const ds = createFakeDataSource();
    renderShell(<SettingsPage />, { ds, product: { active: 'gc' } });
    const bg = screen.getByTitle('Green').style.background;
    expect(bg).toContain('--green-l');
    expect(bg).toContain('--green-d');
    expect(bg).not.toMatch(/#[0-9a-f]{3,8}/i);
  });
});

describe('SettingsPage — the diagnostics card is removed (operator 2026-10-09)', () => {
  it('renders no diagnostics card', () => {
    const ds = createFakeDataSource();
    renderShell(<SettingsPage />, { ds, product: { active: 'gc' } });
    expect(screen.queryByText('DIAGNOSTICS')).not.toBeInTheDocument();
  });

  it('issues no get_hello request', () => {
    const ds = createFakeDataSource();
    renderShell(<SettingsPage />, { ds, product: { active: 'gc' } });
    expect(ds.requests.some((r) => r.action === 'get_hello')).toBe(false);
  });
});
