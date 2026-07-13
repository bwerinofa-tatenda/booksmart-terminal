import { describe, expect, it } from 'vitest';
import { act, screen } from '@testing-library/react';
import { MOCK_PRODUCT_FACTS } from '../services/mock/fixtures/events';
import { createFakeDataSource, renderShell } from '../test/shellHarness';
import { ProductSwitcher } from './ProductSwitcher';

describe('ProductSwitcher (§1 D6)', () => {
  it('renders a tile per product; the active tile is pressed; ES is OFFLINE', () => {
    const ds = createFakeDataSource();
    renderShell(<ProductSwitcher />, {
      ds,
      product: { active: 'gc', facts: { gc: MOCK_PRODUCT_FACTS.gc }, priorClose: { gc: 2600 } },
    });

    const gc = screen.getByRole('button', { name: /GC · GOLD/ });
    expect(gc).toHaveAttribute('aria-pressed', 'true');

    // ES is disabled under the registry (mock enables NQ, not ES) → OFFLINE tile.
    const es = screen.getByRole('button', { name: /ES · S&P/ });
    expect(es).toBeDisabled();
    expect(screen.getByText('OFFLINE')).toBeInTheDocument();

    // NQ is enabled under mock (routable, not OFFLINE).
    expect(screen.getByRole('button', { name: /NQ · NASDAQ/ })).not.toBeDisabled();
  });

  it('shows the live last + session Δ% on a PRICE_TICK', () => {
    const ds = createFakeDataSource();
    renderShell(<ProductSwitcher />, {
      ds,
      product: { active: 'gc', facts: { gc: MOCK_PRODUCT_FACTS.gc }, priorClose: { gc: 2600 } },
    });
    act(() => ds.emit('gc', 'PRICE_TICK', { eventType: 'PRICE_TICK', price: 2650, timestamp: 1 }));

    const gc = screen.getByRole('button', { name: /GC · GOLD/ });
    expect(gc.textContent).toContain('2650.0'); // GC 1-decimal price
    // Δ% = (2650 − 2600)/2600 × 100 = +1.92%
    expect(screen.getByText('+1.92%')).toBeInTheDocument();
  });
});
