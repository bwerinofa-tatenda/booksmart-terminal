import { beforeEach, describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { usePeekStore } from '../store/peek';
import { restoredAsOf, useStalenessStore } from '../store/staleness';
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
  beforeEach(() => {
    usePeekStore.setState({ show: true, position: 'bottom' });
    useStalenessStore.getState().reset();
  });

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

  it('keeps the restored-state pill OUT of the top bar even when a frame is restored', async () => {
    // Inverted 2026-07-27: this test used to assert the S43 pill was mounted here.
    // It was removed because it displaced the hedging strip (the bar's only
    // shrinkable segment) and because `store/staleness` clears a type only on a live
    // frame of that SAME type — VOLUME_PROFILE publishes once a day, so any restart
    // left it standing over a live screen.
    //
    // Driving the store is the point: the pill's absence must survive the exact
    // condition that used to render it, otherwise this passes for the trivial reason
    // that nothing was ever restored.
    renderAt('/gc/chart');
    expect(await screen.findByText(/BOOKSMART/)).toBeInTheDocument();

    useStalenessStore.getState().observe('gc', 'DELTA', Date.UTC(2026, 6, 17, 15, 2) / 1000);
    expect(restoredAsOf(useStalenessStore.getState().byProduct, 'gc')).not.toBeNull();

    expect(document.querySelector('.topbar .stale-asof')).toBeNull();
    expect(screen.queryByText(/NOT LIVE · AS OF/)).toBeNull();
    // The strip the pill used to squeeze is still there.
    expect(document.querySelector('.topbar .tb-seg.hedging')).not.toBeNull();
  });
});
