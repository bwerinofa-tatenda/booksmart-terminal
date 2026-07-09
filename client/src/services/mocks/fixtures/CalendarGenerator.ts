import type { DataSource } from '../../data-source/DataSource';
import { EventType } from '../../data-source/DataSource';
import type { EconomicCalendarEvent } from '@/types/events';

/**
 * Realistic US-centric economic calendar events scheduled at common release
 * times (ET → UTC offsets applied).  The generator emits the full day's
 * calendar on start, then re-emits individual events as they "release"
 * (actual value populated) close to their scheduled time.
 */

// Times are in UTC (ET + 4 during EDT, ET + 5 during EST).
// We use EDT offsets here (most of the trading year).
// 8:30 ET = 12:30 UTC, 9:30 ET = 13:30 UTC, 10:00 ET = 14:00 UTC, etc.
const CALENDAR_TEMPLATES: Omit<EconomicCalendarEvent, 'event_date' | 'actual'>[] = [
  {
    event_time: '12:30',
    country: 'US',
    event_name: 'Initial Jobless Claims',
    impact: 2,
    forecast: '215K',
    previous: '220K',
  },
  {
    event_time: '12:30',
    country: 'US',
    event_name: 'Core CPI m/m',
    impact: 3,
    forecast: '0.3%',
    previous: '0.4%',
  },
  {
    event_time: '13:30',
    country: 'US',
    event_name: 'S&P Global Manufacturing PMI',
    impact: 2,
    forecast: '51.2',
    previous: '50.9',
  },
  {
    event_time: '14:00',
    country: 'US',
    event_name: 'ISM Manufacturing PMI',
    impact: 3,
    forecast: '49.5',
    previous: '48.7',
  },
  {
    event_time: '14:00',
    country: 'US',
    event_name: 'JOLTS Job Openings',
    impact: 2,
    forecast: '8.75M',
    previous: '8.83M',
  },
  {
    event_time: '14:30',
    country: 'US',
    event_name: 'EIA Crude Oil Inventories',
    impact: 2,
    forecast: '-1.2M',
    previous: '0.5M',
  },
  {
    event_time: '18:00',
    country: 'US',
    event_name: 'FOMC Meeting Minutes',
    impact: 3,
    forecast: null,
    previous: null,
  },
  {
    event_time: '12:30',
    country: 'US',
    event_name: 'Non-Farm Payrolls',
    impact: 3,
    forecast: '180K',
    previous: '175K',
  },
  {
    event_time: '14:00',
    country: 'US',
    event_name: 'Consumer Confidence',
    impact: 2,
    forecast: '104.0',
    previous: '102.6',
  },
  {
    event_time: '15:00',
    country: 'US',
    event_name: 'Fed Chair Speech',
    impact: 3,
    forecast: null,
    previous: null,
  },
];

// Slight random nudge to "actual" values
function nudgeValue(forecast: string | null): string | null {
  if (!forecast) return null;
  const numeric = parseFloat(forecast.replace(/[^0-9.-]/g, ''));
  if (Number.isNaN(numeric)) return forecast;
  const suffix = forecast.replace(/[0-9.-]/g, '');
  const nudge = numeric * (1 + (Math.random() - 0.5) * 0.06); // ±3%
  return nudge.toFixed(1) + suffix;
}

function todayDateStr(): string {
  const d = new Date();
  const yyyy = d.getUTCFullYear();
  const mm = String(d.getUTCMonth() + 1).padStart(2, '0');
  const dd = String(d.getUTCDate()).padStart(2, '0');
  return `${yyyy}-${mm}-${dd}`;
}

/** Parse "HH:mm" into minutes-since-midnight UTC */
function timeToMinutes(hhmm: string): number {
  const [h, m] = hhmm.split(':').map(Number);
  return h * 60 + m;
}

export class CalendarGenerator {
  private ds: DataSource;
  private releaseTimeouts: ReturnType<typeof setTimeout>[] = [];
  private running = false;

  constructor(ds: DataSource) {
    this.ds = ds;
  }

  start(): void {
    if (this.running) return;
    this.running = true;

    const today = todayDateStr();

    // Pick 3–5 random events for "today"
    const shuffled = [...CALENDAR_TEMPLATES].sort(() => Math.random() - 0.5);
    const count = 3 + Math.floor(Math.random() * 3); // 3–5
    const selected = shuffled.slice(0, count);

    // Emit all as upcoming (actual = null)
    for (const tpl of selected) {
      const event: EconomicCalendarEvent = {
        event_date: today,
        ...tpl,
        actual: null,
      };
      this.ds.publish(EventType.ECONOMIC_CALENDAR, event);
    }

    // Schedule "release" — re-emit with actual value populated.
    // If the event time has already passed, release in 10–60 s;
    // otherwise release at the scheduled time (capped for demo).
    const nowMinutes = new Date().getUTCHours() * 60 + new Date().getUTCMinutes();

    for (const tpl of selected) {
      const eventMinutes = timeToMinutes(tpl.event_time);
      let delayMs: number;

      if (eventMinutes <= nowMinutes) {
        // Already passed — release soon so the demo gets data
        delayMs = 10_000 + Math.random() * 50_000; // 10–60 s
      } else {
        const diffMs = (eventMinutes - nowMinutes) * 60_000;
        // Cap at 5 minutes for demo convenience
        delayMs = Math.min(diffMs, 5 * 60_000);
      }

      const handle = setTimeout(() => {
        if (!this.running) return;
        const released: EconomicCalendarEvent = {
          event_date: today,
          ...tpl,
          actual: nudgeValue(tpl.forecast),
        };
        this.ds.publish(EventType.ECONOMIC_CALENDAR, released);
      }, delayMs);

      this.releaseTimeouts.push(handle);
    }
  }

  stop(): void {
    this.running = false;
    for (const h of this.releaseTimeouts) clearTimeout(h);
    this.releaseTimeouts = [];
  }
}
