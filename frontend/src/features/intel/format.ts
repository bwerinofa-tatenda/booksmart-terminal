/** House display TZ — operator-local CAT, matching the chart axis, the shell clocks and the
 *  signal-card stamps (no DST). */
const DAY_FMT = new Intl.DateTimeFormat('en-GB', { timeZone: 'Africa/Harare', day: '2-digit', month: 'short' });

/** `DD MMM` in the house TZ. Month sliced to 3 — en-GB abbreviates September as "Sept". */
export function dayLabel(when: Date | number): string {
  const parts = DAY_FMT.formatToParts(when instanceof Date ? when : new Date(when));
  const get = (t: Intl.DateTimeFormatPartTypes) => parts.find((p) => p.type === t)?.value ?? '';
  return `${get('day')} ${get('month').slice(0, 3)}`;
}

/** Compact relative age from an epoch-seconds timestamp (§5 P9 strip + list). */
export function ageLabel(epochS: number | null, nowMs: number): string {
  if (epochS === null) return '—';
  const secs = Math.max(0, Math.floor(nowMs / 1000 - epochS));
  if (secs < 60) return `${secs}s`;
  const mins = Math.floor(secs / 60);
  if (mins < 60) return `${mins}m`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h`;
  return `${Math.floor(hrs / 24)}d`;
}
