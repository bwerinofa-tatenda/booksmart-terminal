import { beforeEach, describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { usePeekStore } from '../store/peek';
import { AppRoutes } from './router';

/**
 * End-to-end shell wiring against the real MockDataSource (VITE_USE_MOCK=true in
 * the vitest env): the App composes TopBar + Rail + section outlet + PeekDock, and
 * ProductProvider drives the active product from the route.
 */
function renderAt(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <AppRoutes />
    </MemoryRouter>,
  );
}

describe('shell integration', () => {
  beforeEach(() => usePeekStore.setState({ show: true, position: 'bottom' }));

  it('composes the shell at /gc/chart (brand, rail, product switcher, chart page)', async () => {
    renderAt('/gc/chart');
    // brand (top bar) — appears in the shell, not the login screen (mock bypass)
    expect(await screen.findByText(/BOOKSMART/)).toBeInTheDocument();
    // rail with the six sections
    const nav = screen.getByRole('navigation', { name: 'Sections' });
    for (const label of ['CHART', 'FLOW', 'EVENTS', 'STRUCT', 'OPTIONS', 'INTEL']) {
      expect(nav).toHaveTextContent(label);
    }
    // product switcher tiles + the chart page (toolbar) — the chart has no strip
    expect(screen.getByRole('button', { name: /GC · GOLD/ })).toBeInTheDocument();
    expect(document.querySelector('#chartbar')).not.toBeNull();
    // GC has no peer → no peek dock
    expect(document.querySelector('.peek')).toBeNull();
  });

  it('shows the killzone chip in a dashboard section strip (/gc/flow)', async () => {
    renderAt('/gc/flow');
    expect(await screen.findByText(/BOOKSMART/)).toBeInTheDocument();
    expect(screen.getByText('KZ')).toBeInTheDocument();
  });

  it('shows the ES peek dock at /nq/chart (NQ peer = ES)', async () => {
    renderAt('/nq/chart');
    expect(await screen.findByText('PEEK · ES')).toBeInTheDocument();
  });
});
