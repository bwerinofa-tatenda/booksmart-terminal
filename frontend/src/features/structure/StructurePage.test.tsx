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

  // Operator 2026-07-26: the Level Reactions list is gone from the dashboard.
  // Operator 2026-07-27: Session Ranges is a card of its own again (reversing 9cc2f32,
  // which nested it in the profile card).
  it('renders THREE grid modules — key levels, volume profile, session ranges — and no reactions list', async () => {
    const ds = createFakeDataSource();
    const { container } = renderShell(<StructurePage />, { ds, product });
    await flush();

    expect(container.querySelector('#m-levels')).not.toBeNull();
    expect(container.querySelector('#m-profile')).not.toBeNull();
    // A GRID child, not a descendant of the profile card — the distinction the
    // regression turned on, so assert the parent rather than mere presence.
    expect(container.querySelector('.grid > #m-ranges')).not.toBeNull();
    expect(container.querySelector('#m-profile #m-ranges')).toBeNull();
    expect(container.querySelector('#m-profile')?.textContent).not.toContain('SESSION RANGES');
    expect(container.querySelector('#m-reactions')).toBeNull();
    expect(container.querySelectorAll('.grid > .mod')).toHaveLength(3);
    // …and nothing links to the reactions detail route from here any more.
    expect(container.querySelector('a[href="/gc/structure/reactions"]')).toBeNull();
  });

  // `goto` is a click-handler closure over `getElementById`, not an attribute, so a
  // chip pointing at an id that no longer exists fails SILENTLY — which is what 9cc2f32
  // would have left behind either way. Drive the click and assert which element the
  // scroll actually lands on.
  it('clicking the RANGE chip scrolls to the session-ranges card', async () => {
    const ds = createFakeDataSource();
    const { container } = renderShell(<StructurePage />, { ds, product });
    await flush();

    const ranges = container.querySelector('#m-ranges') as HTMLElement;
    const profile = container.querySelector('#m-profile') as HTMLElement;
    const onRanges = vi.spyOn(ranges, 'scrollIntoView');
    const onProfile = vi.spyOn(profile, 'scrollIntoView');

    const chip = Array.from(container.querySelectorAll('.strip .chip')).find((c) =>
      c.textContent?.includes('RANGE'),
    ) as HTMLElement;
    expect(chip).toBeDefined();
    act(() => chip.click());

    expect(onRanges).toHaveBeenCalled();
    expect(onProfile).not.toHaveBeenCalled(); // where 9cc2f32 pointed it
  });

  it('the RANGE chip falls back to the newest CLOSED session when nothing is live', async () => {
    // Sunday 13:00Z with no killzone frame: once the market reads CLOSED, NEW_YORK is
    // demoted out of LIVE — so the chip has nothing to follow and would render "—"
    // beside a table full of ranges unless it falls back.
    const dayStart = Math.floor(Date.UTC(2026, 6, 18, 21, 0, 0) / 1000);
    const ds = createFakeDataSource();
    ds.setReply('get_bars', {
      bars: [
        { time: dayStart, high: 2660, low: 2640, close: 2650, open: 2650 }, // SYDNEY
        { time: dayStart + 4 * 3600, high: 2680, low: 2655, close: 2670, open: 2660 }, // ASIA
      ],
    });
    const { container } = renderShell(<StructurePage />, { ds, product });
    await flush();
    act(() => {
      vi.advanceTimersByTime(41_000); // past the no-frame cap → MARKET CLOSED; the 1s clock recomputes
    });

    const strip = within(container.querySelector('.strip') as HTMLElement);
    expect(strip.getByText('25.0')).toBeInTheDocument(); // ASIA 2680 − 2655, the newest closed
  });
});
