import { useCallback, useEffect, useRef, useState } from 'react';
import { useDataSource } from '@/contexts/DataSourceContext';
import { EventType } from '@/services/data-source/DataSource';
import type { KillzoneActivated, KillzoneDeactivated } from '@/types/events';

// ---------------------------------------------------------------------------
// Killzone → session mapping, colors, city timezones
// ---------------------------------------------------------------------------

type KillzoneName = KillzoneActivated['killzone'];

interface SessionMeta {
  session: string;
  color: string;
  city: string;
  shortCity: string;
  timezone: string;
}

const KILLZONE_META: Record<KillzoneName, SessionMeta> = {
  ASIA1: { session: 'Asia', color: '#A78BFA', city: 'Tokyo', shortCity: 'TYO', timezone: 'Asia/Tokyo' },
  ASIA2: { session: 'Asia', color: '#A78BFA', city: 'Tokyo', shortCity: 'TYO', timezone: 'Asia/Tokyo' },
  LON1: { session: 'London', color: '#60A5FA', city: 'London', shortCity: 'LDN', timezone: 'Europe/London' },
  LON2: { session: 'London', color: '#60A5FA', city: 'London', shortCity: 'LDN', timezone: 'Europe/London' },
  LON3: { session: 'London', color: '#60A5FA', city: 'London', shortCity: 'LDN', timezone: 'Europe/London' },
  LON4: { session: 'London', color: '#60A5FA', city: 'London', shortCity: 'LDN', timezone: 'Europe/London' },
  NY1:  { session: 'New York', color: '#34D399', city: 'New York', shortCity: 'NY', timezone: 'America/New_York' },
  NY2:  { session: 'New York', color: '#34D399', city: 'New York', shortCity: 'NY', timezone: 'America/New_York' },
  NY3:  { session: 'New York', color: '#34D399', city: 'New York', shortCity: 'NY', timezone: 'America/New_York' },
  NY4:  { session: 'New York', color: '#FBBF24', city: 'New York', shortCity: 'NY', timezone: 'America/New_York' },
  NY5:  { session: 'New York', color: '#FBBF24', city: 'New York', shortCity: 'NY', timezone: 'America/New_York' },
  NY6:  { session: 'New York', color: '#FBBF24', city: 'New York', shortCity: 'NY', timezone: 'America/New_York' },
};

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

function formatDate(now: Date): string {
  const days = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  const months = [
    'January', 'February', 'March', 'April', 'May', 'June',
    'July', 'August', 'September', 'October', 'November', 'December',
  ];
  const day = days[now.getDay()];
  const dd = String(now.getDate()).padStart(2, '0');
  const month = months[now.getMonth()];
  const year = now.getFullYear();
  return `${day}, ${dd} ${month} ${year}`;
}

function formatTime(now: Date): string {
  return now.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', hour12: false });
}

function parseKillzoneLabel(name: KillzoneName): string {
  const map: Record<KillzoneName, string> = {
    ASIA1: 'Asia 1',
    ASIA2: 'Asia 2',
    LON1: 'London 1',
    LON2: 'London 2',
    LON3: 'London 3',
    LON4: 'London 4',
    NY1: 'New York 1',
    NY2: 'New York 2',
    NY3: 'New York 3',
    NY4: 'New York 4',
    NY5: 'New York 5',
    NY6: 'New York 6',
  };
  return map[name];
}

function getUtcOffsetLabel(now: Date): string {
  const offsetMin = -now.getTimezoneOffset();
  const sign = offsetMin >= 0 ? '+' : '-';
  const absHours = Math.floor(Math.abs(offsetMin) / 60);
  const absMinutes = Math.abs(offsetMin) % 60;
  return absMinutes === 0 ? `UTC${sign}${absHours}` : `UTC${sign}${absHours}:${String(absMinutes).padStart(2, '0')}`;
}

function formatCityClock(now: Date, timezone: string): string {
  return now.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', timeZone: timezone, hour12: false });
}

/**
 * Build a human-readable countdown string from a millisecond delta.
 */
function formatCountdown(ms: number): string {
  if (ms <= 0) return '00:00:00';
  const totalSec = Math.floor(ms / 1000);
  const h = Math.floor(totalSec / 3600);
  const m = Math.floor((totalSec % 3600) / 60);
  const s = totalSec % 60;
  return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
}

// ---------------------------------------------------------------------------
// CME Globex Market Hours (Gold Futures)
// ---------------------------------------------------------------------------

/**
 * Determine if US DST is active for a given UTC date.
 * US DST: second Sunday of March → first Sunday of November.
 *
 * VERIFIED equivalent to backend scheduler.py _is_dst_active():
 *   - Both use 07:00 UTC as DST start (2 AM EST)
 *   - Both use 06:00 UTC as DST end   (2 AM EDT)
 *   - Both use the second Sunday in March and first Sunday in November
 */
function isUsDst(now: Date): boolean {
  const year = now.getUTCFullYear();
  // Second Sunday of March
  const mar1 = new Date(Date.UTC(year, 2, 1));
  const marSun2 = 8 + ((7 - mar1.getUTCDay()) % 7); // second Sunday
  const dstStart = Date.UTC(year, 2, marSun2, 7); // 2am EST = 07:00 UTC
  // First Sunday of November
  const nov1 = new Date(Date.UTC(year, 10, 1));
  const novSun1 = 1 + ((7 - nov1.getUTCDay()) % 7);
  const dstEnd = Date.UTC(year, 10, novSun1, 6); // 2am EDT = 06:00 UTC
  const ts = now.getTime();
  return ts >= dstStart && ts < dstEnd;
}

/**
 * Check if CME Globex is currently open for gold futures.
 * Schedule (DST):  Sun 22:00 UTC → Fri 21:00 UTC, daily break 21:00–22:00 UTC
 * Schedule (Std):  Sun 23:00 UTC → Fri 22:00 UTC, daily break 22:00–23:00 UTC
 * Returns { open, opensAt } where opensAt is the next open time if closed.
 */
function getCmeMarketStatus(now: Date): { open: boolean; opensAt: Date | null } {
  const dst = isUsDst(now);
  const openHour = dst ? 22 : 23;   // daily re-open hour UTC
  const closeHour = dst ? 21 : 22;  // daily close hour UTC

  const dayUtc = now.getUTCDay();    // 0=Sun … 6=Sat
  const hourUtc = now.getUTCHours();
  const minUtc = now.getUTCMinutes();
  const timeDecimal = hourUtc + minUtc / 60;

  // Saturday: always closed → opens Sunday at openHour
  if (dayUtc === 6) {
    const opensAt = new Date(now);
    opensAt.setUTCDate(opensAt.getUTCDate() + 1);
    opensAt.setUTCHours(openHour, 0, 0, 0);
    return { open: false, opensAt };
  }

  // Sunday before openHour: closed → opens today at openHour
  if (dayUtc === 0 && timeDecimal < openHour) {
    const opensAt = new Date(now);
    opensAt.setUTCHours(openHour, 0, 0, 0);
    return { open: false, opensAt };
  }

  // Friday after closeHour: closed for weekend → opens Sunday at openHour
  if (dayUtc === 5 && timeDecimal >= closeHour) {
    const opensAt = new Date(now);
    opensAt.setUTCDate(opensAt.getUTCDate() + 2);
    opensAt.setUTCHours(openHour, 0, 0, 0);
    return { open: false, opensAt };
  }

  // Mon–Fri daily maintenance break: closeHour:00 → openHour:00
  if (timeDecimal >= closeHour && timeDecimal < openHour) {
    const opensAt = new Date(now);
    opensAt.setUTCHours(openHour, 0, 0, 0);
    return { open: false, opensAt };
  }

  return { open: true, opensAt: null };
}

// ---------------------------------------------------------------------------
// Static killzone schedule (UTC HH:mm) for countdown calculation
// ---------------------------------------------------------------------------

interface ScheduleEntry {
  name: KillzoneName;
  start: string;
  end: string;
}

// All times are UTC **standard** (no DST) — matches backend scheduler.py KILLZONES dict exactly.
// During DST, getNextKillzoneCountdown applies a -1h offset to NY/London sessions
// (same logic as backend _parse_time with dst_offset=-1).
const KILLZONE_SCHEDULE: ScheduleEntry[] = [
  { name: 'ASIA1', start: '00:00', end: '00:40' },
  { name: 'ASIA2', start: '01:30', end: '02:50' },
  { name: 'LON1', start: '06:00', end: '07:00' },
  { name: 'LON2', start: '07:00', end: '08:00' },
  { name: 'LON3', start: '08:00', end: '09:00' },
  { name: 'LON4', start: '09:00', end: '10:00' },
  { name: 'NY1',  start: '12:00', end: '13:00' },
  { name: 'NY2',  start: '13:00', end: '14:00' },
  { name: 'NY3',  start: '14:00', end: '15:00' },
  { name: 'NY4',  start: '15:00', end: '16:00' },
  { name: 'NY5',  start: '16:00', end: '17:00' },
  { name: 'NY6',  start: '17:00', end: '18:00' },
];

function getNextKillzoneCountdown(now: Date): { label: string; ms: number } | null {
  // Apply DST offset: during US DST, NY/London sessions shift 1h earlier in UTC
  // This mirrors backend _parse_time(start_str, dst_offset=-1)
  const dstOffsetHours = isUsDst(now) ? -1 : 0;

  const nowUtcMs =
    now.getUTCHours() * 3_600_000 +
    now.getUTCMinutes() * 60_000 +
    now.getUTCSeconds() * 1000 +
    now.getUTCMilliseconds();

  for (const entry of KILLZONE_SCHEDULE) {
    const [sh, sm] = entry.start.split(':').map(Number);
    // Apply DST shift, wrapping around midnight (same as Python (h + offset) % 24)
    const adjustedHour = ((sh + dstOffsetHours) + 24) % 24;
    const startMs = (adjustedHour * 3600 + sm * 60) * 1000;

    if (startMs > nowUtcMs) {
      return {
        label: parseKillzoneLabel(entry.name),
        ms: startMs - nowUtcMs,
      };
    }
  }

  // Wrap to first killzone tomorrow
  const first = KILLZONE_SCHEDULE[0];
  const [fh, fm] = first.start.split(':').map(Number);
  const adjustedFirstHour = ((fh + dstOffsetHours) + 24) % 24;
  const firstStartMs = (adjustedFirstHour * 3600 + fm * 60) * 1000;
  const msUntil = 86_400_000 - nowUtcMs + firstStartMs;
  return { label: parseKillzoneLabel(first.name), ms: msUntil };
}

// ---------------------------------------------------------------------------
// Component
// ---------------------------------------------------------------------------

export default function DateTimeKillzone() {
  const dataSource = useDataSource();
  const [now, setNow] = useState(() => new Date());
  const [activeKz, setActiveKz] = useState<KillzoneActivated | null>(null);
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null);

  // Tick every second
  useEffect(() => {
    intervalRef.current = setInterval(() => setNow(new Date()), 1000);
    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
    };
  }, []);

  // Subscribe to killzone events
  const handleActivated = useCallback((e: KillzoneActivated) => {
    setActiveKz(e);
  }, []);

  const handleDeactivated = useCallback((_e: KillzoneDeactivated) => {
    setActiveKz(null);
  }, []);

  useEffect(() => {
    const unsubA = dataSource.subscribe<KillzoneActivated>(EventType.KILLZONE_ACTIVATED, handleActivated);
    const unsubD = dataSource.subscribe<KillzoneDeactivated>(EventType.KILLZONE_DEACTIVATED, handleDeactivated);
    return () => { unsubA(); unsubD(); };
  }, [dataSource, handleActivated, handleDeactivated]);

  // Derived values
  const dateStr = formatDate(now);
  const timeStr = formatTime(now);
  const utcOffset = getUtcOffsetLabel(now);

  const meta = activeKz ? KILLZONE_META[activeKz.killzone] : null;

  // Tooltip content for active killzone
  const tooltipText = activeKz && meta
    ? `${activeKz.killzone} — ${activeKz.start}–${activeKz.end} UTC`
    : undefined;

  // Countdown to next killzone when inactive
  const countdown = !activeKz ? getNextKillzoneCountdown(now) : null;

  // CME Globex market status
  const marketStatus = getCmeMarketStatus(now);
  const marketOpensCountdown = marketStatus.opensAt
    ? formatCountdown(marketStatus.opensAt.getTime() - now.getTime())
    : null;

  return (
    <div className="panel-header" style={{ flexDirection: 'column', alignItems: 'flex-start', gap: 2 }}>
      {/* Row 1: Date + Time */}
      <div style={{ display: 'flex', alignItems: 'baseline', gap: 16 }}>
        <span style={{ color: 'var(--text-primary)', fontSize: 13 }}>
          {dateStr}
        </span>
        <span
          className="font-mono"
          style={{ color: 'var(--text-secondary)', fontSize: 13 }}
        >
          {timeStr} {utcOffset}
        </span>
      </div>

      {/* Row 2: Killzone / Market status */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, minHeight: 20 }}>
        {!marketStatus.open ? (
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: 6 }}>
            <span
              style={{
                display: 'inline-block',
                width: 8,
                height: 8,
                borderRadius: '50%',
                backgroundColor: 'var(--critical)',
                flexShrink: 0,
              }}
            />
            <span style={{ color: 'var(--critical)', fontSize: 13, fontWeight: 600 }}>
              Market Closed
            </span>
            {marketOpensCountdown && (
              <span
                className="font-mono"
                style={{ color: 'var(--bearish)', fontSize: 13 }}
              >
                Opens in {marketOpensCountdown}
              </span>
            )}
          </span>
        ) : activeKz && meta ? (
          <>
            {/* Pulsing dot + session label — with tooltip */}
            <span
              title={tooltipText}
              style={{ display: 'inline-flex', alignItems: 'center', gap: 6, cursor: 'default' }}
            >
              <span
                className="animate-killzone-pulse"
                style={{
                  display: 'inline-block',
                  width: 8,
                  height: 8,
                  borderRadius: '50%',
                  backgroundColor: meta.color,
                  flexShrink: 0,
                }}
              />
              <span style={{ color: meta.color, fontSize: 13, fontWeight: 500 }}>
                {parseKillzoneLabel(activeKz.killzone)} Session Active
              </span>
            </span>

            {/* City clock */}
            <span
              className="font-mono"
              style={{ color: meta.color, fontSize: 13 }}
            >
              {meta.shortCity}: {formatCityClock(now, meta.timezone)}
            </span>
          </>
        ) : countdown ? (
          <span style={{ color: 'var(--text-tertiary)', fontSize: 13 }}>
            Next: {countdown.label} in{' '}
            <span className="font-mono">{formatCountdown(countdown.ms)}</span>
          </span>
        ) : (
          <span style={{ color: 'var(--text-tertiary)', fontSize: 13 }}>
            No Active Session
          </span>
        )}
      </div>
    </div>
  );
}
