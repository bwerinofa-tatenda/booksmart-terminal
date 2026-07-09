/**
 * Mock-market activity profile for GC (CME Gold Futures).
 *
 * All mock generators consult `getSessionActivity()` to scale their
 * emission cadence and magnitudes so the synthetic data flow tracks
 * how a real trading day unfolds on Globex:
 *
 *   Asian drift  →  London pickup  →  London/NY overlap peak
 *                →  COMEX settle spike  →  NY close  →  daily break
 *
 * Weekend closure: Friday 17:00 ET → Sunday 18:00 ET.
 *
 * Times are evaluated in America/New_York, so the EDT ↔ EST DST
 * transition is handled automatically via `Intl.DateTimeFormat`.
 *
 * Demo mode short-circuit: when `isDemoMode()` is on, this helper
 * returns a fixed high-activity profile so every chart feature cycles
 * regardless of wall-clock time. See `./demoMode.ts`.
 */

import { DEMO_MULTIPLIER, isDemoMode } from './demoMode';

export interface SessionActivity {
  /**
   * Multiplier relative to "normal" session activity.
   *
   *   2.5  — London/NY overlap peak (~08:20–12:00 ET)
   *   2.3  — COMEX settle window (13:25–13:45 ET)
   *   1.8  — Pre-NY open (08:00–08:20 ET)
   *   1.4  — London open / NY midday
   *   1.2  — London session
   *   1.1  — Asian open
   *   1.0  — NY afternoon (baseline)
   *   0.7  — Pre-London
   *   0.5  — Asian session
   *   0.15 — Daily break (17:00–18:00 ET)
   *   0.1  — Weekend
   */
  multiplier: number;
  /** Human-readable label for the current window. */
  label: string;
  /** True when activity is ≥ ~0.3x normal (i.e. meaningful trading). */
  isOpen: boolean;
}

interface SessionWindow {
  /** Inclusive start, minute-of-day in ET (0..1440). */
  startMin: number;
  /** Exclusive end, minute-of-day in ET. */
  endMin: number;
  multiplier: number;
  label: string;
}

// Weekday schedule (Mon–Fri before 17:00 ET, Sun ≥ 18:00 ET).
// The windows tile the full 0..24h ET day; weekend closure is layered on top.
const GC_WINDOWS: readonly SessionWindow[] = [
  { startMin: 0,            endMin: 2 * 60,       multiplier: 0.5,  label: 'Asian Session' },
  { startMin: 2 * 60,       endMin: 3 * 60,       multiplier: 0.7,  label: 'Pre-London' },
  { startMin: 3 * 60,       endMin: 6 * 60,       multiplier: 1.4,  label: 'London Open' },
  { startMin: 6 * 60,       endMin: 8 * 60,       multiplier: 1.2,  label: 'London Session' },
  { startMin: 8 * 60,       endMin: 8 * 60 + 20,  multiplier: 1.8,  label: 'Pre-NY Open' },
  { startMin: 8 * 60 + 20,  endMin: 12 * 60,      multiplier: 2.5,  label: 'London/NY Overlap' },
  { startMin: 12 * 60,      endMin: 13 * 60 + 25, multiplier: 1.4,  label: 'NY Midday' },
  { startMin: 13 * 60 + 25, endMin: 13 * 60 + 45, multiplier: 2.3,  label: 'COMEX Settle' },
  { startMin: 13 * 60 + 45, endMin: 17 * 60,      multiplier: 1.0,  label: 'NY Afternoon' },
  { startMin: 17 * 60,      endMin: 18 * 60,      multiplier: 0.15, label: 'Daily Break' },
  { startMin: 18 * 60,      endMin: 20 * 60,      multiplier: 1.1,  label: 'Asian Open' },
  { startMin: 20 * 60,      endMin: 24 * 60,      multiplier: 0.5,  label: 'Asian Session' },
];

const WEEKEND_ACTIVITY: SessionActivity = {
  multiplier: 0.1,
  label: 'Weekend (Market Closed)',
  isOpen: false,
};

const WEEKDAY_INDEX: Record<string, number> = {
  Sun: 0, Mon: 1, Tue: 2, Wed: 3, Thu: 4, Fri: 5, Sat: 6,
};

/** Extract ET weekday + minute-of-day via `Intl.DateTimeFormat`. */
function getEtParts(now: Date): { weekday: number; minuteOfDay: number } {
  const fmt = new Intl.DateTimeFormat('en-US', {
    timeZone: 'America/New_York',
    weekday: 'short',
    hour: '2-digit',
    minute: '2-digit',
    hour12: false,
  });
  const parts = fmt.formatToParts(now);
  const weekdayStr =
    parts.find((p) => p.type === 'weekday')?.value ?? 'Mon';
  let hour = Number(parts.find((p) => p.type === 'hour')?.value ?? '0');
  const minute = Number(parts.find((p) => p.type === 'minute')?.value ?? '0');
  // Some locales emit "24" for midnight with `hour12: false`; normalize.
  if (hour === 24) hour = 0;
  const weekday = WEEKDAY_INDEX[weekdayStr] ?? 1;
  return { weekday, minuteOfDay: hour * 60 + minute };
}

/**
 * Resolve the current (or supplied) GC session activity.
 *
 * @param now - Optional clock override. Useful for deterministic tests.
 */
export function getSessionActivity(now: Date = new Date()): SessionActivity {
  // Demo mode bypasses the session schedule entirely — every feature
  // should surface within a short demo window regardless of clock.
  if (isDemoMode()) {
    return {
      multiplier: DEMO_MULTIPLIER,
      label: 'Demo Mode',
      isOpen: true,
    };
  }

  const { weekday, minuteOfDay } = getEtParts(now);

  // Weekend closure: Friday 17:00 ET → Sunday 18:00 ET.
  if (weekday === 6) return WEEKEND_ACTIVITY;                  // Saturday (all day)
  if (weekday === 0 && minuteOfDay < 18 * 60) return WEEKEND_ACTIVITY; // Sun before reopen
  if (weekday === 5 && minuteOfDay >= 17 * 60) return WEEKEND_ACTIVITY; // Fri after close

  for (const w of GC_WINDOWS) {
    if (minuteOfDay >= w.startMin && minuteOfDay < w.endMin) {
      return {
        multiplier: w.multiplier,
        label: w.label,
        isOpen: w.multiplier >= 0.3,
      };
    }
  }
  // Defensive fallback — windows tile the full day, so this is unreachable.
  return { multiplier: 1.0, label: 'Normal', isOpen: true };
}

/**
 * Scale a base cadence (ms) by current session activity.
 *
 * Higher activity → shorter cadence. The multiplier is clamped to
 * [0.1, 3.0] so "closed" doesn't starve the mock entirely and a
 * pathological 10x peak doesn't flood it.
 */
export function scaleCadence(baseMs: number, now: Date = new Date()): number {
  const { multiplier } = getSessionActivity(now);
  const m = Math.max(0.1, Math.min(3.0, multiplier));
  return baseMs / m;
}

/**
 * Pick a random cadence in [minMs, maxMs] and scale it by session activity.
 * Convenient for `scheduleNext`-style randomized cooldowns.
 */
export function sampleScaledCadence(
  minMs: number,
  maxMs: number,
  now: Date = new Date(),
): number {
  const raw = minMs + Math.random() * (maxMs - minMs);
  return scaleCadence(raw, now);
}
