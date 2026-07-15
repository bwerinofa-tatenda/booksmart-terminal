import { afterEach, describe, expect, it } from 'vitest';
import { fireEvent, screen } from '@testing-library/react';
import { useUiStore } from '../store/ui';
import { createFakeDataSource, renderShell } from '../test/shellHarness';
import { SettingsPage } from './SettingsPage';

describe('SettingsPage (D18)', () => {
  afterEach(() => useUiStore.setState({ uiScalePct: 100 }));

  it('renders the five setting cards + the app version', () => {
    const ds = createFakeDataSource();
    renderShell(<SettingsPage />, { ds, product: { active: 'gc' } });
    for (const t of ['APPEARANCE', 'PEEK (ES / NQ)', 'SESSION', 'DIAGNOSTICS']) {
      expect(screen.getByText(t)).toBeInTheDocument();
    }
    expect(screen.getByText(/CHART DEFAULTS/)).toBeInTheDocument();
    expect(screen.getByText('APP VERSION')).toBeInTheDocument();
    expect(screen.getByText('test')).toBeInTheDocument(); // __APP_VERSION__ define
  });

  it('the UI text-scale control writes the ui store', () => {
    const ds = createFakeDataSource();
    renderShell(<SettingsPage />, { ds, product: { active: 'gc' } });
    fireEvent.click(screen.getByRole('button', { name: '90%' }));
    expect(useUiStore.getState().uiScalePct).toBe(90);
  });

  it('requests get_hello for the diagnostics panel', () => {
    const ds = createFakeDataSource();
    renderShell(<SettingsPage />, { ds, product: { active: 'gc' } });
    expect(ds.requests.some((r) => r.action === 'get_hello' && r.product === 'gc')).toBe(true);
  });
});
