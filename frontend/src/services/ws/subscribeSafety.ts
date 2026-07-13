/**
 * Tolerance policy for `DataSource.replaceTopics(...)` rejections (§5 P3 carry-in).
 *
 * The naive `.catch(() => undefined)` at the bootstrap/route-driver silently
 * swallowed EVERY subscribe failure. Two rejections are genuinely expected and
 * must be tolerated; anything else is a real problem and is surfaced (console
 * warning — not an error, so the headless "zero console errors" gate is unaffected):
 *
 *  - `RpcServerError` for `subscribe` — the server rejected a topic NAME (§4.2:
 *    unknown topic → `ok:false`, and with no valid subscribe on file it falls back
 *    to all-topics). This happens transiently when the client asks for a topic the
 *    server does not yet know (e.g. `KILLZONE_UPDATE` before P3-0 ships on a given
 *    server). Data still flows via the all-topics fallback.
 *  - `RpcDisconnectedError` — the socket was not connected; the ConnectionManager
 *    re-issues the desired topic set automatically on the next (re)connect.
 */

import { RpcDisconnectedError, RpcServerError } from './rpc';

/** Swallow the two expected replaceTopics rejections; surface anything else. */
export function tolerateTopicError(err: unknown): void {
  if (err instanceof RpcServerError && err.action === 'subscribe') return;
  if (err instanceof RpcDisconnectedError) return;
  console.warn('[topics] unexpected subscribe failure', err);
}
