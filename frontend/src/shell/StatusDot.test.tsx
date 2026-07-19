import { describe, expect, it } from 'vitest';
import { act } from '@testing-library/react';
import { createFakeDataSource, renderShell } from '../test/shellHarness';
import { StatusDot } from './StatusDot';

const nowS = () => Math.floor(Date.now() / 1000);

describe('StatusDot (§5 P3)', () => {
  it('is the base stat-dot (green) titled Market open on a fresh killzone frame', () => {
    const ds = createFakeDataSource();
    const { container } = renderShell(<StatusDot />, { ds, product: { active: 'gc' } });
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'LONDON' }));

    const dot = container.querySelector('.stat-dot') as HTMLElement;
    expect(dot.className).toBe('stat-dot'); // no ' down'
    expect(dot).toHaveAttribute('title', 'Market open');
  });

  it('is the down (red) dot titled Market closed with no fresh frame', () => {
    const ds = createFakeDataSource();
    const { container } = renderShell(<StatusDot />, { ds, product: { active: 'gc' } });

    const dot = container.querySelector('.stat-dot') as HTMLElement;
    expect(dot.className).toBe('stat-dot down');
    expect(dot).toHaveAttribute('title', 'Market closed');
  });
});
