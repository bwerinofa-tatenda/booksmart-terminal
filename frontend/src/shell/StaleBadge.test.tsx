import { beforeEach, describe, expect, it } from 'vitest';
import { act } from '@testing-library/react';
import { createFakeDataSource, renderShell } from '../test/shellHarness';
import { useStalenessStore } from '../store/staleness';
import { StaleBadge } from './StaleBadge';

// 2026-07-17 17:02 CAT (the badge formats in the top bar's clock zone, Africa/Harare).
const FRI_CLOSE = Math.floor(Date.UTC(2026, 6, 17, 15, 2, 0) / 1000);

function render() {
  return renderShell(<StaleBadge />, { ds: createFakeDataSource(), product: { active: 'gc' } });
}

describe('StaleBadge (S43)', () => {
  beforeEach(() => useStalenessStore.getState().reset());

  it('renders NOTHING while the active product is live', () => {
    // Must not be permanent chrome — its presence is the whole signal.
    const { container } = render();
    expect(container.querySelector('.stale-asof')).toBeNull();
  });

  it('shows an explicit NOT LIVE · AS OF badge once a restored frame is observed', () => {
    const { container } = render();
    act(() => useStalenessStore.getState().observe('gc', 'DELTA', FRI_CLOSE));

    const badge = container.querySelector('.stale-asof') as HTMLElement;
    expect(badge).not.toBeNull();
    // Asserted piecewise, not as one literal: ICU punctuates `en-GB` weekday+time
    // differently across Node/OS builds, but the LOAD-BEARING parts must not drift —
    // the explicit words, and 17:02 CAT for a 15:02Z wire epoch in SECONDS (a
    // millisecond reading of the same field lands in 1970).
    expect(badge.textContent).toContain('NOT LIVE');
    expect(badge.textContent).toContain('AS OF');
    expect(badge.textContent).toContain('Fri');
    expect(badge.textContent).toContain('17:02');
    // The headline is the DATE only (operator, 2026-07-26). Feed names and counts
    // were both removed from it: the pill is read as "the last time we got data",
    // and the longer headline was wide enough to push the hedging strip off the bar.
    expect(badge.textContent).not.toContain('DELTA');
    expect(badge.textContent).not.toContain('FEEDS');
    // The naming did not disappear — it moved to where it costs no layout.
    expect(badge.getAttribute('title')).toContain('DELTA');
    // Red (bear) — this is an alarm, not a neutral annotation.
    expect(badge.querySelector('.badge')).toHaveClass('bear');
    expect(badge).toHaveAttribute('role', 'status');
    expect(badge.getAttribute('title')).toContain("server's saved replay state");
    // The tooltip must NOT claim to know when live data last flowed — it knows only
    // when the held FRAME was produced. The earlier wording ("no live data since")
    // asserted the stronger fact and was false by up to five days.
    expect(badge.getAttribute('title')).not.toContain('no live data');
  });

  it('carries the DATE, not just the weekday — these restores run to days old', () => {
    const { container } = render();
    act(() => useStalenessStore.getState().observe('gc', 'PRICE_TICK', FRI_CLOSE));

    const badge = container.querySelector('.stale-asof') as HTMLElement;
    // "Fri 17:02" on a following Saturday reads as last night; the day+month is what
    // makes a five-day-old fossil legible as one.
    expect(badge.textContent).toContain('17');
    expect(badge.textContent).toContain('Jul');
  });

  it('dates by the OLDEST feed, listing every one in the tooltip', () => {
    const { container } = render();
    // The mixed case S43 exists for: DELTA stopped at Friday's close, PRICE_TICK has
    // been fossilised since the relaunch. Dating the screen by DELTA would understate
    // the worst thing on it by five days.
    // Offset by 5 days AND an hour, so the assertion below distinguishes the two by
    // TIME as well as date — 5×86400 alone lands on the same 17:02 and would pass
    // whichever feed the badge picked.
    const FOSSIL = FRI_CLOSE - 5 * 86_400 - 3_600;
    act(() => {
      useStalenessStore.getState().observe('gc', 'DELTA', FRI_CLOSE);
      useStalenessStore.getState().observe('gc', 'PRICE_TICK', FOSSIL);
    });

    const badge = container.querySelector('.stale-asof') as HTMLElement;
    expect(badge.textContent).not.toContain('FEEDS');
    expect(badge.textContent).toContain('12'); // 12 Jul — the OLDER of the two
    expect(badge.textContent).toContain('16:02');
    expect(badge.textContent).not.toContain('17:02'); // NOT dated by the fresher feed
    const title = badge.getAttribute('title') ?? '';
    expect(title).toContain('DELTA');
    expect(title).toContain('PRICE_TICK');
    // Oldest first — the tooltip leads with the worst offender.
    expect(title.indexOf('PRICE_TICK')).toBeLessThan(title.indexOf('DELTA'));
  });

  it('clears only the feed that went live, keeping the badge for the rest', () => {
    const { container } = render();
    act(() => {
      useStalenessStore.getState().observe('gc', 'DELTA', FRI_CLOSE);
      useStalenessStore.getState().observe('gc', 'PRICE_TICK', FRI_CLOSE - 5 * 86_400);
    });
    act(() => useStalenessStore.getState().observe('gc', 'DELTA', null));

    const badge = container.querySelector('.stale-asof') as HTMLElement;
    expect(badge).not.toBeNull();
    // Re-dates to the surviving feed; the headline never names it, the tooltip does.
    expect(badge.textContent).not.toContain('PRICE_TICK');
    expect(badge.getAttribute('title')).toContain('PRICE_TICK');
    expect(badge.getAttribute('title')).not.toContain('DELTA');
  });

  it('disappears again once a live frame replaces the restored one', () => {
    const { container } = render();
    act(() => useStalenessStore.getState().observe('gc', 'DELTA', FRI_CLOSE));
    expect(container.querySelector('.stale-asof')).not.toBeNull();

    act(() => useStalenessStore.getState().observe('gc', 'DELTA', null));
    expect(container.querySelector('.stale-asof')).toBeNull();
  });

  it('ignores another product’s staleness', () => {
    const { container } = render(); // active = gc
    act(() => useStalenessStore.getState().observe('es', 'DELTA', FRI_CLOSE));
    expect(container.querySelector('.stale-asof')).toBeNull();
  });
});
