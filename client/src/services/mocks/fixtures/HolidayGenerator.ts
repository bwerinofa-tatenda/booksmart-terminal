import type { DataSource } from '../../data-source/DataSource';
import { EventType } from '../../data-source/DataSource';
import type { MarketHolidayEvent } from '@/types/events';

/**
 * Mock market holiday generator.
 *
 * Emits a handful of MARKET_HOLIDAY events on start so that the HolidayLines
 * overlay has data to render in mock mode — matching the per-event contract
 * used by the live WebSocket server.
 */

/** Pad a number to 2 digits. */
function pad(n: number): string {
  return n < 10 ? `0${n}` : `${n}`;
}

/** YYYY-MM-DD for a Date. */
function fmtDate(d: Date): string {
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

/**
 * Generate a few holidays near the current date so they're visible on the chart.
 */
function generateHolidays(): MarketHolidayEvent[] {
  const now = new Date();
  const holidays: MarketHolidayEvent[] = [];

  // One holiday a few days in the future
  const future = new Date(now);
  future.setDate(future.getDate() + 5);
  // Skip weekends for realism
  if (future.getDay() === 0) future.setDate(future.getDate() + 1);
  if (future.getDay() === 6) future.setDate(future.getDate() + 2);
  holidays.push({
    date: fmtDate(future),
    name: 'Good Friday',
    type: 'CLOSED',
    reason: 'CME Closed: Good Friday',
    exchange: 'CME',
  });

  // One early close in the near future
  const earlyClose = new Date(now);
  earlyClose.setDate(earlyClose.getDate() + 12);
  if (earlyClose.getDay() === 0) earlyClose.setDate(earlyClose.getDate() + 1);
  if (earlyClose.getDay() === 6) earlyClose.setDate(earlyClose.getDate() + 2);
  holidays.push({
    date: fmtDate(earlyClose),
    name: 'Day After Thanksgiving',
    type: 'EARLY_CLOSE',
    reason: 'CME Early Close: Day After Thanksgiving',
    exchange: 'CME',
  });

  // One past holiday (should render with 50% opacity in HolidayLines)
  const past = new Date(now);
  past.setDate(past.getDate() - 3);
  if (past.getDay() === 0) past.setDate(past.getDate() - 2);
  if (past.getDay() === 6) past.setDate(past.getDate() - 1);
  holidays.push({
    date: fmtDate(past),
    name: 'Memorial Day',
    type: 'CLOSED',
    reason: 'CME Closed: Memorial Day',
    exchange: 'CME',
  });

  return holidays;
}

export class HolidayGenerator {
  private ds: DataSource;

  constructor(ds: DataSource) {
    this.ds = ds;
  }

  start(): void {
    // Emit all holidays immediately (mirroring the live server's on-connect behavior)
    const holidays = generateHolidays();
    for (const h of holidays) {
      this.ds.publish(EventType.MARKET_HOLIDAY, h);
    }
  }

  stop(): void {
    // No timers to clear — holidays are published once on start
  }
}
