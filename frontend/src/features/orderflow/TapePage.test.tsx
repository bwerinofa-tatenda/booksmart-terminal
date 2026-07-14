import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { act, fireEvent, render } from '@testing-library/react';
import { MemoryRouter, Route, Routes, useLocation } from 'react-router';
import { ToastProvider } from '../../components/Toast';
import { DataSourceContext } from '../../app/dataSourceContext';
import { ProductContext, type ProductContextValue } from '../../products/productContext';
import { MOCK_PRODUCT_FACTS } from '../../services/mock/fixtures/events';
import { createFakeDataSource, type FakeDataSource } from '../../test/shellHarness';
import { setVirtualViewport, restoreVirtualViewport } from '../../test/virtualViewport';
import { TapePage } from './TapePage';

// jsdom reports 0 for offsetHeight/offsetWidth; give react-virtual a viewport.
beforeAll(setVirtualViewport);
afterAll(restoreVirtualViewport);

function LocationProbe() {
  const l = useLocation();
  return <div data-testid="loc">{l.pathname + l.search}</div>;
}

function renderTape(ds: FakeDataSource) {
  const value: ProductContextValue = {
    active: 'gc',
    section: 'orderflow',
    facts: { gc: MOCK_PRODUCT_FACTS.gc },
    priorClose: {},
  };
  return render(
    <MemoryRouter initialEntries={['/gc/orderflow']}>
      <ToastProvider>
        <DataSourceContext.Provider value={ds}>
          <ProductContext.Provider value={value}>
            <Routes>
              <Route path="/:product/orderflow" element={<TapePage />} />
              <Route path="/:product/chart" element={<LocationProbe />} />
            </Routes>
          </ProductContext.Provider>
        </DataSourceContext.Provider>
      </ToastProvider>
    </MemoryRouter>,
  );
}

function absorption(ts: number) {
  return {
    eventType: 'ABSORPTION',
    timestamp: ts,
    price_level: 2650.5,
    volume: 900,
    side: 'BUY',
    price_impact: 1.2,
  };
}

describe('TapePage — live tape + filter + locate', () => {
  it('renders a live event row and its fields', () => {
    const ds = createFakeDataSource();
    const { container } = renderTape(ds);
    act(() => ds.emit('gc', 'ABSORPTION', absorption(1000)));
    const row = container.querySelector('.tp-row');
    expect(row).not.toBeNull();
    expect(container.textContent).toContain('ABSORB BUY · 900 @ 2650.5 · impact 1.20');
  });

  it('type chip toggles the row off', () => {
    const ds = createFakeDataSource();
    const { container } = renderTape(ds);
    act(() => ds.emit('gc', 'ABSORPTION', absorption(1000)));
    expect(container.querySelector('.tp-row')).not.toBeNull();

    // click the ABSORB filter chip (inside .tp-types, not the row badge)
    const chip = [...container.querySelectorAll('.tp-types .chip')].find(
      (el) => el.textContent === 'ABSORB',
    ) as HTMLButtonElement;
    act(() => {
      fireEvent.click(chip);
    });
    expect(container.querySelector('.tp-row')).toBeNull();
  });

  it('Locate navigates to /{product}/chart?t=<ts>', () => {
    const ds = createFakeDataSource();
    const { container, getByTestId } = renderTape(ds);
    act(() => ds.emit('gc', 'ABSORPTION', absorption(1000)));
    const locate = container.querySelector('.tp-locate') as HTMLButtonElement;
    act(() => {
      fireEvent.click(locate);
    });
    expect(getByTestId('loc').textContent).toBe('/gc/chart?t=1000');
  });

  it('shows the ORDERFLOW strip title + stat-tile labels', () => {
    const ds = createFakeDataSource();
    const { container } = renderTape(ds);
    expect(container.textContent).toContain('ORDERFLOW');
    expect(container.textContent).toContain('HELD / BROKEN');
    expect(container.textContent).toContain('FT FIRE RATE');
    expect(container.textContent).toContain('EVENTS / SESSION');
  });
});
