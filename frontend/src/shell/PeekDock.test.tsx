import { beforeEach, describe, expect, it } from 'vitest';
import { act, screen } from '@testing-library/react';
import { MOCK_PRODUCT_FACTS } from '../services/mock/fixtures/events';
import { usePeekStore } from '../store/peek';
import { createFakeDataSource, renderShell } from '../test/shellHarness';
import { PeekDock } from './PeekDock';

describe('PeekDock (D5)', () => {
  beforeEach(() => usePeekStore.setState({ show: true, position: 'bottom' }));

  it('renders nothing for a product without a peer (GC)', () => {
    const ds = createFakeDataSource();
    const { container } = renderShell(<PeekDock />, { ds, product: { active: 'gc' } });
    expect(container.querySelector('.peek')).toBeNull();
  });

  it('shows the sibling peek for NQ (peer ES) with last, CVD, and SVI', () => {
    const ds = createFakeDataSource();
    renderShell(<PeekDock />, {
      ds,
      product: { active: 'nq', facts: { es: MOCK_PRODUCT_FACTS.es }, closes: { es: { last: 5900, prev: null, prior: 5900 } } },
    });

    expect(screen.getByText('PEEK · ES')).toBeInTheDocument();

    act(() => ds.emit('es', 'PRICE_TICK', { eventType: 'PRICE_TICK', price: 5920, timestamp: 1 }));
    act(() => ds.emit('es', 'DELTA', { eventType: 'DELTA', timestamp: 1, full_session_cvd: 5800 }));
    act(() => ds.emit('es', 'SVI', { eventType: 'SVI', timestamp: 1, flow_regime: 'TRENDING_LONG' }));

    // ES 2-decimal last + Δ% (= (5920−5900)/5900×100 = +0.34%)
    expect(screen.getByText('+0.34%')).toBeInTheDocument();
    expect(screen.getByText('+5.8k')).toBeInTheDocument(); // compact session CVD
    expect(screen.getByText('TREND')).toBeInTheDocument(); // short SVI regime
  });

  it('hides when peek is turned off in settings', () => {
    usePeekStore.setState({ show: false, position: 'bottom' });
    const ds = createFakeDataSource();
    const { container } = renderShell(<PeekDock />, { ds, product: { active: 'nq' } });
    expect(container.querySelector('.peek')).toBeNull();
  });
});
