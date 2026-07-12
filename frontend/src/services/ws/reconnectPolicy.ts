/**
 * Pure close-classification for the WS worker's reconnect state machine (§5 P2).
 *
 * Extracted from `worker.ts` so the decision is unit-testable in isolation — the
 * worker module itself binds `self`/`WebSocket` and can't be imported under jsdom.
 *
 * State machine (§5 P2):
 *   successful authenticated open → connected (attempts reset)
 *   post-open loss               → reconnect (exponential backoff)
 *   initial upgrade rejected      → unauthorized (no retry storm → login)
 *   intentional close/destroy     → stopped (no retry)
 *
 * `sessionEverOpened` is SESSION-scoped, not per-socket: it stays true across the
 * internal reconnect loop once any socket in the session has opened. That is what
 * distinguishes "the very first connect was auth-rejected" (→ unauthorized) from
 * "a healthy socket dropped and a reconnect attempt hasn't reopened yet" (→ keep
 * backing off). Resetting it per-socket was the P2-review BLOCKING bug: a backend
 * restart >1s logged the operator out and froze backoff at attempt 0.
 */
export type CloseDisposition = 'stopped' | 'unauthorized' | 'reconnect';

export function classifyClose(intentionalClose: boolean, sessionEverOpened: boolean): CloseDisposition {
  if (intentionalClose) return 'stopped';
  if (!sessionEverOpened) return 'unauthorized';
  return 'reconnect';
}
