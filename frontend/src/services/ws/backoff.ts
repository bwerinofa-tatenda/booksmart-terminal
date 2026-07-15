/**
 * Pure exponential-backoff + jitter math (§2.6 — extracted from the v1 reconnect
 * logic that lived inline in `WebSocketDataSource.ts`; there was no standalone
 * legacy `backoff.ts`).
 *
 * `min(30000, 1000 * 2**attempt) + uniform[0, 1000)` ms.
 */

export const BACKOFF_BASE_MS = 1000;
export const BACKOFF_MAX_MS = 30_000;
export const BACKOFF_JITTER_MS = 1_000;

export function computeBackoffMs(attempt: number, rand: () => number = Math.random): number {
  const exponential = Math.min(BACKOFF_MAX_MS, BACKOFF_BASE_MS * Math.pow(2, attempt));
  const jitter = rand() * BACKOFF_JITTER_MS;
  return exponential + jitter;
}
