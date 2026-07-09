/**
 * Pure time helpers for chart overlays.
 *
 * Split into its own module so the functions can be unit-tested without
 * pulling in the full `PriceChart` component graph (React, LWC, Zustand
 * store, overlays) — which is why Phase 1 of the frontend-perf sprint
 * pre-extracted them. See `docs/frontend-perf-sprint-plan.md`.
 */

/**
 * Shift a UTC unix-seconds timestamp so that LWC (which always renders as UTC)
 * displays the browser's local time instead.  This is the official LWC approach
 * documented at https://tradingview.github.io/lightweight-charts/docs/time-zones.
 *
 * Accepts **float seconds with sub-second precision** — `Date.getMilliseconds()`
 * preserves the fractional component end-to-end after Phase 1's depth-streamer
 * fix. Integer inputs also continue to work unchanged.
 */
export function timeToLocal(utcSeconds: number): number {
  const d = new Date(utcSeconds * 1000);
  return (
    Date.UTC(
      d.getFullYear(),
      d.getMonth(),
      d.getDate(),
      d.getHours(),
      d.getMinutes(),
      d.getSeconds(),
      d.getMilliseconds(),
    ) / 1000
  );
}

/**
 * Pure helper — given a raw unix-seconds timestamp and the last emitted
 * (local-shifted) time, returns the adjusted time that overlays should use.
 *
 * Behaviour: shifts to local time via {@link timeToLocal}, then clamps to
 * the last emitted value if the new value is not strictly greater (LWC
 * rejects non-monotonic series times). Safe for float sub-second inputs —
 * does not coerce to int at any step.
 */
export function adjustTimeMonotonic(
  rawSeconds: number,
  lastLocalSeconds: number,
): number {
  const local = timeToLocal(rawSeconds);
  if (local <= lastLocalSeconds) {
    return lastLocalSeconds;
  }
  return local;
}
