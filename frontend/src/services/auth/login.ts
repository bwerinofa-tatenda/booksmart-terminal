/**
 * One-shot session login over a LOGIN-ONLY WebSocket (§2.6 port of v1 `login.ts`).
 *
 * Opens a socket offering ONLY the wire subprotocols (no auth entry — the backend
 * lets login sockets through), sends `{action:'login', reqId, passphrase}`, and
 * resolves with the server-issued HMAC token. The socket closes as soon as the
 * REPLY arrives; the authenticated session is a SEPARATE connection built with the
 * token in its subprotocol array.
 *
 * The passphrase is held only for this call and is NEVER stored.
 */

import { decodeFrame } from '../ws/codec';
import { buildConnectionSubprotocols, buildRequestFrame, isReplyFrame } from '../ws/protocol';

export interface LoginResult {
  token: string;
  /** seconds; `expiresAt = Date.now() + ttl*1000`. */
  ttl: number;
}

export type LoginErrorCode = 'invalid_passphrase' | 'rate_limited' | 'connection' | 'unknown';

export class LoginError extends Error {
  readonly code: LoginErrorCode;
  constructor(message: string, code: LoginErrorCode) {
    super(message);
    this.name = 'LoginError';
    this.code = code;
  }
}

const LOGIN_TIMEOUT_MS = 15_000;

export function login(url: string, passphrase: string): Promise<LoginResult> {
  return new Promise<LoginResult>((resolve, reject) => {
    let settled = false;
    let sock: WebSocket;

    const finish = (fn: () => void) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      try {
        sock.close();
      } catch {
        // already closing/closed
      }
      fn();
    };

    const timer = setTimeout(() => {
      finish(() => reject(new LoginError('login timed out', 'connection')));
    }, LOGIN_TIMEOUT_MS);

    try {
      // Login-only socket: wire subprotocols ONLY, no auth entry.
      sock = new WebSocket(url, buildConnectionSubprotocols());
    } catch (err) {
      clearTimeout(timer);
      settled = true;
      reject(
        new LoginError(
          `failed to open login socket: ${err instanceof Error ? err.message : String(err)}`,
          'connection',
        ),
      );
      return;
    }

    sock.binaryType = 'arraybuffer';

    sock.onopen = () => {
      sock.send(buildRequestFrame('login-1', 'login', { passphrase }));
    };

    sock.onmessage = (evt: MessageEvent) => {
      let frame: Record<string, unknown>;
      try {
        const decoded = decodeFrame(evt.data as string | ArrayBuffer);
        // A BKH2 column cannot be a login reply: this socket subscribes to
        // nothing and closes on the REPLY. Narrowed rather than assumed,
        // because `decodeFrame` now has two return shapes (D15).
        if (decoded instanceof Uint8Array) return;
        frame = decoded;
      } catch {
        return; // ignore undecodable frames; wait for the REPLY or timeout
      }
      if (!isReplyFrame(frame)) return;

      if (frame.ok && frame.data && typeof frame.data === 'object') {
        const data = frame.data as { token?: unknown; ttl?: unknown };
        if (typeof data.token === 'string' && typeof data.ttl === 'number') {
          const result: LoginResult = { token: data.token, ttl: data.ttl };
          finish(() => resolve(result));
          return;
        }
        finish(() => reject(new LoginError('malformed login reply', 'unknown')));
        return;
      }

      const error = typeof frame.error === 'string' ? frame.error : 'unknown';
      const code =
        error === 'invalid_passphrase' || error === 'rate_limited' ? error : 'unknown';
      finish(() => reject(new LoginError(error, code)));
    };

    sock.onclose = () => {
      finish(() => reject(new LoginError('login connection closed', 'connection')));
    };

    sock.onerror = () => {
      finish(() => reject(new LoginError('login connection error', 'connection')));
    };
  });
}
