import { afterEach, describe, expect, it } from 'vitest';
import { act, screen } from '@testing-library/react';
import { MOCK_PRODUCT_FACTS } from '../services/mock/fixtures/events';
import { tradingDayStartEpoch } from '../products/tradingDay';
import { createFakeDataSource, renderShell } from '../test/shellHarness';
import { useStalenessStore } from '../store/staleness';
import { ProductSwitcher } from './ProductSwitcher';

describe('ProductSwitcher (§1 D6)', () => {
  it('renders a tile per product; the active tile is pressed; all three routable', () => {
    const ds = createFakeDataSource();
    renderShell(<ProductSwitcher />, {
      ds,
      product: { active: 'gc', facts: { gc: MOCK_PRODUCT_FACTS.gc }, closes: { gc: { last: 2600, prev: null, prior: 2600 } } },
    });

    const gc = screen.getByRole('button', { name: /GC · GOLD/ });
    expect(gc).toHaveAttribute('aria-pressed', 'true');

    // ES/NQ registry-enabled (2026-07-20) → routable tiles, no OFFLINE badge.
    expect(screen.getByRole('button', { name: /ES · S&P/ })).not.toBeDisabled();
    expect(screen.getByRole('button', { name: /NQ · NASDAQ/ })).not.toBeDisabled();
    expect(screen.queryByText('OFFLINE')).not.toBeInTheDocument();
  });

  it('shows the live last + session Δ% on a PRICE_TICK', () => {
    const ds = createFakeDataSource();
    renderShell(<ProductSwitcher />, {
      ds,
      product: { active: 'gc', facts: { gc: MOCK_PRODUCT_FACTS.gc }, closes: { gc: { last: 2600, prev: null, prior: 2600 } } },
    });
    act(() => ds.emit('gc', 'PRICE_TICK', { eventType: 'PRICE_TICK', price: 2650, timestamp: 1 }));

    const gc = screen.getByRole('button', { name: /GC · GOLD/ });
    expect(gc.textContent).toContain('2650.0'); // GC 1-decimal price
    // Δ% = (2650 − 2600)/2600 × 100 = +1.92%
    expect(screen.getByText('+1.92%')).toBeInTheDocument();
  });

  it('renders prior close with dashed pct when no tick', () => {
    const ds = createFakeDataSource();
    renderShell(<ProductSwitcher />, {
      ds,
      product: { active: 'gc', facts: { gc: MOCK_PRODUCT_FACTS.gc }, closes: { gc: { last: 2600, prev: null, prior: 2600 } } },
    });

    const gc = screen.getByRole('button', { name: /GC · GOLD/ });
    // Seeded from prior daily close with no live tick.
    expect(gc.textContent).toContain('2600.0');
    // pct dashes (never fabricate 0%) because there is no live last.
    expect(gc.textContent).toContain('—');
  });

  it('live tick overrides prior close and computes pct', () => {
    const ds = createFakeDataSource();
    renderShell(<ProductSwitcher />, {
      ds,
      product: { active: 'gc', facts: { gc: MOCK_PRODUCT_FACTS.gc }, closes: { gc: { last: 2600, prev: null, prior: 2600 } } },
    });
    act(() => ds.emit('gc', 'PRICE_TICK', { eventType: 'PRICE_TICK', price: 2650, timestamp: 1 }));

    const gc = screen.getByRole('button', { name: /GC · GOLD/ });
    expect(gc.textContent).toContain('2650.0'); // live last wins over 2600 prior
    expect(gc.textContent).not.toContain('2600.0');
    expect(screen.getByText('+1.92%')).toBeInTheDocument();
  });

  it('no prior and no tick renders both dashes', () => {
    const ds = createFakeDataSource();
    renderShell(<ProductSwitcher />, {
      ds,
      product: { active: 'gc', facts: { gc: MOCK_PRODUCT_FACTS.gc }, closes: {} },
    });

    const gc = screen.getByRole('button', { name: /GC · GOLD/ });
    // Both the price and pct render em-dashes.
    const dashes = (gc.textContent?.match(/—/g) ?? []).length;
    expect(dashes).toBe(2);
  });
});

// Operator item 8: over a weekend ES and NQ read "—" because neither carries a
// PRICE_TICK in its replay ring, while GC read a week-old fossil tick as the price.
describe('ProductSwitcher — Δ% with no live tick (U8)', () => {
  afterEach(() => useStalenessStore.getState().reset());

  // Friday over Thursday, the closes measured 2026-07-26 for ESU6.
  const ES_CLOSES = { last: 7445.25, prev: 7455.75, prior: 7445.25 };

  it('falls back to the last two daily closes instead of dashing', () => {
    const ds = createFakeDataSource();
    renderShell(<ProductSwitcher />, {
      ds,
      product: { active: 'gc', facts: { es: MOCK_PRODUCT_FACTS.es }, closes: { es: ES_CLOSES } },
    });

    const es = screen.getByRole('button', { name: /ES · S&P/ });
    expect(es.textContent).toContain('7445.25');
    // (7445.25 − 7455.75)/7455.75 × 100 = −0.14%. NOT 0% — pairing `last` with `prior`
    // over a weekend compares Friday's close with itself.
    expect(es.textContent).toContain('0.14%');
    expect(es.textContent).not.toContain('0.00%');
  });

  it('ignores a restored tick whose data predates the current trading day', () => {
    const ds = createFakeDataSource();
    renderShell(<ProductSwitcher />, {
      ds,
      product: {
        active: 'gc',
        facts: { gc: MOCK_PRODUCT_FACTS.gc },
        closes: { gc: { last: 4055.2, prev: 4052, prior: 4055.2 } },
      },
    });
    // GC's ring still serves 2026-07-19 — a week under the boundary.
    act(() => ds.emit('gc', 'PRICE_TICK', { eventType: 'PRICE_TICK', price: 3998.25, timestamp: 1 }));
    act(() =>
      useStalenessStore
        .getState()
        .observe('gc', 'PRICE_TICK', tradingDayStartEpoch() - 7 * 86_400),
    );

    const gc = screen.getByRole('button', { name: /GC · GOLD/ });
    expect(gc.textContent).not.toContain('3998.2'); // the fossil is not a price
    expect(gc.textContent).toContain('4055.2');
    expect(gc.textContent).toContain('+0.08%'); // Friday over Thursday, not fossil-vs-Friday
  });

  it('a live tick still wins — the guard only drops RESTORED frames', () => {
    const ds = createFakeDataSource();
    renderShell(<ProductSwitcher />, {
      ds,
      product: {
        active: 'gc',
        facts: { gc: MOCK_PRODUCT_FACTS.gc },
        closes: { gc: { last: 4055.2, prev: 4052, prior: 4055.2 } },
      },
    });
    act(() => ds.emit('gc', 'PRICE_TICK', { eventType: 'PRICE_TICK', price: 4070, timestamp: 1 }));

    const gc = screen.getByRole('button', { name: /GC · GOLD/ });
    expect(gc.textContent).toContain('4070.0');
    expect(screen.getByText('+0.36%')).toBeInTheDocument(); // vs prior 4055.2
  });
});
