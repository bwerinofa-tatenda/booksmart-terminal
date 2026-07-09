import type { DataSource, EventType } from './DataSource';
import type { ConnectionStatus } from '@/store';
import {
  isReplyFrame,
  type WorkerCommand,
  type WorkerMessage,
} from './wsWorkerProtocol';

type StatusChangeCallback = (status: ConnectionStatus) => void;
type UnauthorizedCallback = () => void;
type Callback = (e: unknown) => void;

export interface WebSocketDataSourceOptions {
  /** Session token threaded into the per-connection auth subprotocol. */
  token?: string;
  onStatusChange?: StatusChangeCallback;
  /**
   * Invoked when the socket closes before it ever opens (rejected upgrade =
   * auth/connection failure). The reconnect loop has already stopped; the
   * caller routes to login.
   */
  onUnauthorized?: UnauthorizedCallback;
}

interface PendingRequest {
  resolve: (value: unknown) => void;
  reject: (reason: Error) => void;
  timer: ReturnType<typeof setTimeout>;
}

// How long a request waits for its REPLY before rejecting. Long enough to
// cover a slow SQLite history read on a contended DB, short enough that a
// hung server doesn't leak pending promises indefinitely.
const REQUEST_TIMEOUT_MS = 15_000;

// ---------------------------------------------------------------------------
// Phase 5: all WebSocket traffic flows through a dedicated Web Worker so
// JSON parsing and MessagePack decoding happen off the main thread. The
// main-thread class below is a thin shim: it owns the Worker instance,
// forwards commands to it, and fans incoming decoded events out to
// subscribers. The worker itself handles subprotocol negotiation, binary
// decoding, reconnect/backoff, and publish routing.
// ---------------------------------------------------------------------------

export class WebSocketDataSource implements DataSource {
  private listeners = new Map<EventType, Set<Callback>>();
  private pending = new Map<string, PendingRequest>();
  private reqSeq = 0;
  private worker: Worker;
  private url: string;
  private onStatusChange: StatusChangeCallback | null;
  private onUnauthorized: UnauthorizedCallback | null;
  private lastStatus: ConnectionStatus = 'disconnected';

  constructor(url?: string, options?: WebSocketDataSourceOptions) {
    this.url = url ?? import.meta.env.VITE_WS_URL ?? 'ws://localhost:8765';
    this.onStatusChange = options?.onStatusChange ?? null;
    this.onUnauthorized = options?.onUnauthorized ?? null;

    // Vite's `new Worker(new URL(...), { type: 'module' })` syntax is the
    // supported way to bundle a dedicated worker from a relative path;
    // the bundler rewrites the URL to a final asset at build time.
    this.worker = new Worker(
      new URL('./ws.worker.ts', import.meta.url),
      { type: 'module' },
    );

    this.worker.onmessage = (evt: MessageEvent<WorkerMessage>) => {
      this.onWorkerMessage(evt.data);
    };
    this.worker.onerror = (err) => {
      console.error('[WebSocketDataSource] Worker error:', err);
    };

    // The session token is threaded into the worker's fresh per-connection
    // subprotocol array; the shared WIRE_SUBPROTOCOLS is never mutated.
    this.sendCommand({ cmd: 'connect', url: this.url, token: options?.token });
  }

  private sendCommand(cmd: WorkerCommand): void {
    this.worker.postMessage(cmd);
  }

  private onWorkerMessage(msg: WorkerMessage): void {
    switch (msg.type) {
      case 'status':
        this.lastStatus = msg.status;
        this.onStatusChange?.(msg.status);
        break;
      case 'event': {
        if (isReplyFrame(msg.event)) {
          this.resolveReply(msg.event.reqId, msg.event.ok, msg.event.data, msg.event.error);
          return;
        }
        const eventType = msg.event.eventType as EventType | undefined;
        if (!eventType) return;
        const callbacks = this.listeners.get(eventType);
        if (callbacks) {
          for (const cb of callbacks) {
            cb(msg.event);
          }
        }
        break;
      }
      case 'error':
        console.error('[WebSocketDataSource] Worker error:', msg.message);
        break;
      case 'unauthorized':
        this.lastStatus = 'disconnected';
        this.onStatusChange?.('disconnected');
        this.onUnauthorized?.();
        break;
    }
  }

  public getConnectionState(): ConnectionStatus {
    return this.lastStatus;
  }

  subscribe<T>(eventType: EventType, callback: (e: T) => void): () => void {
    if (!this.listeners.has(eventType)) {
      this.listeners.set(eventType, new Set());
    }
    const cbs = this.listeners.get(eventType)!;
    const cb = callback as Callback;
    cbs.add(cb);

    return () => {
      cbs.delete(cb);
    };
  }

  publish(eventType: EventType, event: unknown): void {
    const message = JSON.stringify({ eventType, ...(event as object) });
    this.sendCommand({ cmd: 'publish', message });
  }

  request<T = unknown>(
    action: string,
    params?: Record<string, unknown>,
  ): Promise<T> {
    const reqId = `r${++this.reqSeq}-${Date.now()}`;
    return new Promise<T>((resolve, reject) => {
      const timer = setTimeout(() => {
        this.pending.delete(reqId);
        reject(new Error(`request timed out: ${action} (reqId=${reqId})`));
      }, REQUEST_TIMEOUT_MS);
      this.pending.set(reqId, {
        resolve: resolve as (value: unknown) => void,
        reject,
        timer,
      });
      this.sendCommand({ cmd: 'request', reqId, action, params });
    });
  }

  private resolveReply(
    reqId: string,
    ok: boolean,
    data: unknown,
    error?: string,
  ): void {
    const entry = this.pending.get(reqId);
    if (!entry) return;
    clearTimeout(entry.timer);
    this.pending.delete(reqId);
    if (ok) {
      entry.resolve(data);
    } else {
      entry.reject(new Error(error ?? `request failed (reqId=${reqId})`));
    }
  }

  disconnect(): void {
    this.sendCommand({ cmd: 'disconnect' });
  }

  reconnect(): void {
    this.sendCommand({ cmd: 'reconnect' });
  }

  /**
   * Tear down the worker entirely. Used on logout so a stale token-bound
   * worker doesn't keep retrying; the next login constructs a fresh instance.
   */
  destroy(): void {
    this.sendCommand({ cmd: 'disconnect' });
    this.worker.terminate();
    for (const entry of this.pending.values()) {
      clearTimeout(entry.timer);
    }
    this.pending.clear();
  }
}
