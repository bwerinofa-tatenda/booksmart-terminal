/**
 * One-shot session login over the WebSocket.
 *
 * Opens a LOGIN-ONLY socket offering ONLY the wire subprotocols (no auth
 * entry — the backend's `process_request` lets login sockets through), sends a
 * `{action:'login', reqId, passphrase}` frame, and resolves with the
 * server-issued session token. The socket is closed as soon as the REPLY
 * arrives — the authenticated session is a separate connection built with the
 * token in its subprotocol array.
 *
 * The passphrase is held only for the duration of this call and is NEVER
 * stored anywhere.
 */

import {
  buildConnectionSubprotocols,
  buildRequestFrame,
  decodeFrame,
  isReplyFrame,
} from "./wsWorkerProtocol";

export interface LoginResult {
  token: string;
  ttl: number;
}

export type LoginErrorCode =
  | "invalid_passphrase"
  | "rate_limited"
  | "connection"
  | "unknown";

export class LoginError extends Error {
  readonly code: LoginErrorCode;
  constructor(message: string, code: LoginErrorCode) {
    super(message);
    this.name = "LoginError";
    this.code = code;
  }
}

// Login is interactive; give the server a generous but bounded window.
const LOGIN_TIMEOUT_MS = 15_000;

export function login(
  url: string,
  passphrase: string,
): Promise<LoginResult> {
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
        // ignore — already closing/closed
      }
      fn();
    };

    const timer = setTimeout(() => {
      finish(() =>
        reject(new LoginError("login timed out", "connection")),
      );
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
          "connection",
        ),
      );
      return;
    }

    sock.binaryType = "arraybuffer";

    sock.onopen = () => {
      sock.send(buildRequestFrame("login-1", "login", { passphrase }));
    };

    sock.onmessage = (evt: MessageEvent) => {
      let frame: Record<string, unknown>;
      try {
        frame = decodeFrame(evt.data as string | ArrayBuffer);
      } catch {
        return; // ignore undecodable frames; wait for the REPLY or timeout
      }
      if (!isReplyFrame(frame)) return;

      if (frame.ok && frame.data && typeof frame.data === "object") {
        const data = frame.data as { token?: unknown; ttl?: unknown };
        if (typeof data.token === "string" && typeof data.ttl === "number") {
          const result: LoginResult = { token: data.token, ttl: data.ttl };
          finish(() => resolve(result));
          return;
        }
        finish(() =>
          reject(new LoginError("malformed login reply", "unknown")),
        );
        return;
      }

      const error = typeof frame.error === "string" ? frame.error : "unknown";
      const code =
        error === "invalid_passphrase" || error === "rate_limited"
          ? error
          : "unknown";
      finish(() => reject(new LoginError(error, code)));
    };

    sock.onclose = () => {
      finish(() =>
        reject(new LoginError("login connection closed", "connection")),
      );
    };

    sock.onerror = () => {
      // The real state transition arrives via onclose; just surface a hint.
      finish(() =>
        reject(new LoginError("login connection error", "connection")),
      );
    };
  });
}
