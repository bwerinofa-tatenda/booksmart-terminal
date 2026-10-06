/**
 * Test support for the intel page's data layer.
 *
 * A `.ts` file, so the react-refresh lint rule doesn't scan it (N52). Each name is
 * added in the red step that first uses it.
 */

import type { MarketCalendar } from '../../types/hello';

export const NY_CAL: MarketCalendar = {
  tz: 'America/New_York',
  open: '18:00',
  close: '17:00',
  holidays: [],
};

/** Friday 2026-10-02 at 11:17 New York (`15:17:00Z`). */
export const NOW_S = 1_790_954_220;