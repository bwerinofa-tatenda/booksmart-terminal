import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, render, screen } from '@testing-library/react';
import { DataSourceContext } from '../app/dataSourceContext';
import { ProductContext, type ProductContextValue } from '../products/productContext';
import type { ProductId } from '../products/registry';
import { createFakeDataSource, type FakeDataSource } from '../test/shellHarness';
import { useMarketState } from './useMarketState';

const nowS = () => Math.floor(Date.now() / 1000);

function Probe() {
  const { open, name, ts, stale } = useMarketState();
  return (
    <div>
      <span data-testid="open">{String(open)}</span>
      <span data-testid="name">{name ?? 'null'}</span>
      <span data-testid="ts">{ts === null ? 'null' : String(ts)}</span>
      <span data-testid="stale">{String(stale)}</span>
    </div>
  );
}

function Harness({ ds, active }: { ds: FakeDataSource; active: ProductId }) {
  const value: ProductContextValue = { active, section: 'chart', facts: {}, priorClose: {} };
  return (
    <DataSourceContext.Provider value={ds}>
      <ProductContext.Provider value={value}>
        <Probe />
      </ProductContext.Provider>
    </DataSourceContext.Provider>
  );
}

describe('useMarketState', () => {
  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2026-07-19T13:00:00Z'));
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  it('a fresh killzone frame opens the market', () => {
    const ds = createFakeDataSource();
    render(<Harness ds={ds} active="gc" />);
    expect(screen.getByTestId('open').textContent).toBe('false'); // absent → closed
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'LONDON' }));
    expect(screen.getByTestId('open').textContent).toBe('true');
    expect(screen.getByTestId('name').textContent).toBe('LONDON');
  });

  it('a frame older than 90s closes the market (stale)', () => {
    const ds = createFakeDataSource();
    render(<Harness ds={ds} active="gc" />);
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'NEW_YORK' }));
    expect(screen.getByTestId('open').textContent).toBe('true');
    act(() => {
      vi.advanceTimersByTime(120_000);
    });
    expect(screen.getByTestId('open').textContent).toBe('false');
    expect(screen.getByTestId('stale').textContent).toBe('true');
    expect(screen.getByTestId('name').textContent).toBe('NEW_YORK'); // retained for the "last" label
  });

  it('no frame at all is closed (absent, not stale)', () => {
    const ds = createFakeDataSource();
    render(<Harness ds={ds} active="gc" />);
    expect(screen.getByTestId('open').textContent).toBe('false');
    expect(screen.getByTestId('stale').textContent).toBe('false');
    expect(screen.getByTestId('ts').textContent).toBe('null');
  });

  it('a fresh frame after staleness reopens', () => {
    const ds = createFakeDataSource();
    render(<Harness ds={ds} active="gc" />);
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'NEW_YORK' }));
    act(() => {
      vi.advanceTimersByTime(120_000);
    });
    expect(screen.getByTestId('open').textContent).toBe('false');
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'SYDNEY' }));
    expect(screen.getByTestId('open').textContent).toBe('true');
    expect(screen.getByTestId('name').textContent).toBe('SYDNEY');
  });

  it('a product switch resets name/ts to closed (unkeyed consumer)', () => {
    const ds = createFakeDataSource();
    const { rerender } = render(<Harness ds={ds} active="gc" />);
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'LONDON' }));
    expect(screen.getByTestId('open').textContent).toBe('true');

    rerender(<Harness ds={ds} active="nq" />);
    expect(screen.getByTestId('open').textContent).toBe('false');
    expect(screen.getByTestId('name').textContent).toBe('null');
    expect(screen.getByTestId('ts').textContent).toBe('null');

    // The new product's own frame opens it (no re-serve of gc's frame).
    act(() => ds.emit('nq', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'ASIA' }));
    expect(screen.getByTestId('open').textContent).toBe('true');
    expect(screen.getByTestId('name').textContent).toBe('ASIA');
  });
});
