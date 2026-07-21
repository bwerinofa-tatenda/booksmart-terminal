import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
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

  it('is the neutral idle dot (ink-low, not the amber connecting warn) before any killzone frame is seen', () => {
    const ds = createFakeDataSource();
    const { container } = renderShell(<StatusDot />, { ds, product: { active: 'gc' } });

    // No frame yet → null (neutral), NOT closed — so a product switch never flashes red.
    // The idle idiom (dim ink-low) is used, NOT `connecting` (which reads as a WS problem).
    const dot = container.querySelector('.stat-dot') as HTMLElement;
    expect(dot.className).toBe('stat-dot idle');
    expect(dot).toHaveAttribute('title', 'Awaiting market data');
  });
});

describe('StatusDot — closed only when a seen frame goes stale', () => {
  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2026-07-19T13:00:00Z'));
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  it('is the down (red) dot titled Market closed once a seen frame ages past 90s', () => {
    const ds = createFakeDataSource();
    const { container } = renderShell(<StatusDot />, { ds, product: { active: 'gc' } });
    act(() => ds.emit('gc', 'KILLZONE_UPDATE', { eventType: 'KILLZONE_UPDATE', ts: nowS(), name: 'LONDON' }));
    expect((container.querySelector('.stat-dot') as HTMLElement).className).toBe('stat-dot'); // fresh → open

    act(() => {
      vi.advanceTimersByTime(120_000);
    });
    const dot = container.querySelector('.stat-dot') as HTMLElement;
    expect(dot.className).toBe('stat-dot down'); // seen frame gone stale → closed
    expect(dot).toHaveAttribute('title', 'Market closed');
  });
});
