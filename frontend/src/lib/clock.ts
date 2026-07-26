/**
 * Shared UTC clock formatting for the "AS OF" freshness annotation on a
 * market-closed page (FlowPage, TapePage). One copy so the two strips can never
 * drift into two different stamps for the same idea.
 */

const UTC_DAYS = ['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT'];

/** "FRI 20:46 UTC" from epoch SECONDS. The day prefix is what makes a weekend-stale
 *  stamp unmistakable — a bare 20:46 reads as this afternoon. */
export function fmtClockUtc(tsSec: number): string {
  const d = new Date(tsSec * 1000);
  const hh = String(d.getUTCHours()).padStart(2, '0');
  const mm = String(d.getUTCMinutes()).padStart(2, '0');
  return `${UTC_DAYS[d.getUTCDay()]} ${hh}:${mm} UTC`;
}
