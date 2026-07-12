/**
 * Session policy over the persisted `auth` store (D16). The token lives in memory
 * + `sessionStorage` (`booksmart.auth.v1`, via the store's persist middleware);
 * the passphrase is NEVER stored. Expired/malformed storage is deleted before
 * connect (`currentValidToken` clears it), and the subprotocol array is built
 * FRESH per connect by `protocol.buildConnectionSubprotocols` (never a shared
 * mutable array — v1 bug).
 */

import { useAuthStore } from '../../store/auth';

/** Persist a freshly issued session. `ttl` is seconds. */
export function saveSession(token: string, ttl: number): void {
  const expiresAt = Date.now() + ttl * 1000;
  useAuthStore.getState().setSession(token, expiresAt);
}

export function clearSession(): void {
  useAuthStore.getState().clear();
}

/**
 * The current token IFF present and unexpired. Expired/malformed state is deleted
 * as a side effect (so a stale token never reaches a connect). Returns `null`
 * otherwise.
 */
export function currentValidToken(): string | null {
  const { token, expiresAt } = useAuthStore.getState();
  if (typeof token !== 'string' || token.length === 0) return null;
  if (typeof expiresAt !== 'number' || !Number.isFinite(expiresAt) || expiresAt <= Date.now()) {
    clearSession();
    return null;
  }
  return token;
}

export function isSessionValid(): boolean {
  return currentValidToken() !== null;
}
