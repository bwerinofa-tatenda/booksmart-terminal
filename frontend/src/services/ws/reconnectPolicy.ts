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

/**
 * Second stage for a never-opened close (§5 P2 fix). `classifyClose` returning
 * `'unauthorized'` is AMBIGUOUS client-side: a real 401-at-upgrade and a
 * connection-refused / DNS-fail / proxy-502 both surface identically (code 1006,
 * no onopen). We disambiguate with a token-LESS probe upgrade — the server
 * deliberately accepts token-less upgrades as login-only (server.py) — so:
 *
 *   probe OPENS  ⇒ server reachable ⇒ the token-bearing upgrade was genuinely
 *                  rejected ⇒ `'unauthorized'` (route to login, clear session).
 *   probe FAILS  ⇒ server unreachable ⇒ `'reconnect'` (KEEP the session, keep
 *                  backing off; auto-recovers when the backend returns).
 *
 * Pure so the decision is unit-testable; the worker owns the probe socket I/O.
 */
export function classifyProbeResult(probeOpened: boolean): 'unauthorized' | 'reconnect' {
  return probeOpened ? 'unauthorized' : 'reconnect';
}
