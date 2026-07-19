import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, within } from '@testing-library/react';
import { MOCK_PRODUCT_FACTS } from '../../services/mock/fixtures/events';
import { createFakeDataSource, renderShell } from '../../test/shellHarness';
import { StructurePage } from './StructurePage';

/** Live VOLUME_PROFILE wire frame (parseVp shape). */
function vpEvent(o: Record<string, unknown>) {
  return { eventType: 'VOLUME_PROFILE', value_area_pct: 0.7, hvns: [], prior_day: null, ...o };
}

describe('StructurePage summary strip — closed-market snapshot seed (round-3 FIX 4b)', () => {
  const product = { active: 'gc' as const, facts: { gc: MOCK_PRODUCT_FACTS.gc } };

  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2026-07-19T13:00:00Z'));
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  const flush = () =>
    act(async () => {
      for (let i = 0; i < 5; i++) await Promise.resolve();
    });

  const snapshotReply = {
    rows: [
      {
        ts: '2026-07-18',
        poc: 2650,
        vah: 2655,
        val: 2645,
        session_high: 2660,
        session_low: 2640,
        price_buckets: [{ price: 2650, volume: 100 }],
      },
    ],
  };

  it('POC and VA strip chips fall back to the snapshot when no live profile', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('volume_profile', snapshotReply);
    const { container } = renderShell(<StructurePage />, { ds, product });
    await flush();

    const strip = within(container.querySelector('.strip') as HTMLElement);
    expect(strip.getByText('2650.0')).toBeInTheDocument(); // POC from the snapshot seed
    expect(strip.getByText('2645.0–2655.0')).toBeInTheDocument(); // VA (val–vah) from the seed
  });

  it('a live profile overrides the strip seed', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('volume_profile', snapshotReply);
    const { container } = renderShell(<StructurePage />, { ds, product });
    await flush();
    act(() => ds.emit('gc', 'VOLUME_PROFILE', vpEvent({ poc: 2700, vah: 2705, val: 2695, session_high: 2710, session_low: 2690 })));

    const strip = within(container.querySelector('.strip') as HTMLElement);
    expect(strip.getByText('2700.0')).toBeInTheDocument(); // live POC
    expect(strip.getByText('2695.0–2705.0')).toBeInTheDocument(); // live VA
    expect(strip.queryByText('2650.0')).toBeNull(); // seed no longer shown
    expect(strip.queryByText('2645.0–2655.0')).toBeNull();
  });
});
