/**
 * Request/reply correlation for one connection: reqId→promise map, 15s timeout,
 * typed errors, and drop-late/duplicate-reply handling (§5 P2).
 *
 * The manager does not touch the socket — it calls an injected `send` to emit the
 * frame and is fed replies via `settle`.
 */

const REQUEST_TIMEOUT_MS = 15_000;

export class RpcTimeoutError extends Error {
  readonly action: string;
  readonly reqId: string;
  constructor(action: string, reqId: string) {
    super(`RPC timed out: ${action} (reqId=${reqId})`);
    this.name = 'RpcTimeoutError';
    this.action = action;
    this.reqId = reqId;
  }
}

export class RpcDisconnectedError extends Error {
  readonly action: string;
  readonly reqId: string;
  constructor(action: string, reqId: string) {
    super(`RPC failed — disconnected: ${action} (reqId=${reqId})`);
    this.name = 'RpcDisconnectedError';
    this.action = action;
    this.reqId = reqId;
  }
}

export class RpcServerError extends Error {
  readonly action: string;
  readonly reqId: string;
  readonly code: string;
  readonly data: unknown;
  constructor(action: string, reqId: string, code: string, data: unknown) {
    super(`RPC server error: ${action} — ${code} (reqId=${reqId})`);
    this.name = 'RpcServerError';
    this.action = action;
    this.reqId = reqId;
    this.code = code;
    this.data = data;
  }
}

type SendFrame = (reqId: string, action: string, params?: Record<string, unknown>) => void;

interface Pending {
  action: string;
  resolve: (value: unknown) => void;
  reject: (reason: Error) => void;
  timer: ReturnType<typeof setTimeout>;
}

export class RpcManager {
  private pending = new Map<string, Pending>();
  private seq = 0;
  private readonly send: SendFrame;
  private readonly timeoutMs: number;

  constructor(send: SendFrame, timeoutMs: number = REQUEST_TIMEOUT_MS) {
    this.send = send;
    this.timeoutMs = timeoutMs;
  }

  request<T = unknown>(action: string, params?: Record<string, unknown>): Promise<T> {
    const reqId = `r${++this.seq}-${Date.now()}`;
    return new Promise<T>((resolve, reject) => {
      const timer = setTimeout(() => {
        this.pending.delete(reqId);
        reject(new RpcTimeoutError(action, reqId));
      }, this.timeoutMs);
      this.pending.set(reqId, {
        action,
        resolve: resolve as (value: unknown) => void,
        reject,
        timer,
      });
      try {
        this.send(reqId, action, params);
      } catch (err) {
        clearTimeout(timer);
        this.pending.delete(reqId);
        reject(err instanceof Error ? err : new Error(String(err)));
      }
    });
  }

  /** Resolve/reject the matching pending request. Unknown reqId = late/duplicate → dropped. */
  settle(reqId: string, ok: boolean, data?: unknown, error?: string): void {
    const p = this.pending.get(reqId);
    if (!p) return;
    clearTimeout(p.timer);
    this.pending.delete(reqId);
    if (ok) p.resolve(data);
    else p.reject(new RpcServerError(p.action, reqId, error ?? 'unknown', data));
  }

  /** Reject every pending request (socket close/destroy). */
  rejectAllDisconnected(): void {
    for (const [reqId, p] of this.pending) {
      clearTimeout(p.timer);
      p.reject(new RpcDisconnectedError(p.action, reqId));
    }
    this.pending.clear();
  }

  get pendingCount(): number {
    return this.pending.size;
  }
}
