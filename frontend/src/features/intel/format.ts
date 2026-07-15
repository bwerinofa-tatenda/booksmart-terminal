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
