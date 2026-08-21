/**
 * Product-keyed connection layer (§2.2). `ConnectionManager` owns at most one
 * `ManagedConnection` per `ProductId`; each wraps a dedicated worker + an
 * `RpcManager`. Sockets are keyed by product and NEVER infer routing from a
 * payload — the owning `ProductId` is dispatch metadata only.
 *
 * Reconnect state machine (documented):
 *   connecting → connected(attempt=0) → disconnected → reconnecting → connected …
 *   close-before-open (token rejected) → unauthorized (no retry)
 *   intentional close/destroy → stopped (no retry)
 * Backoff `min(30000, 1000*2**attempt) + jitter` lives in the worker (backoff.ts).
 */

import { PRODUCTS, type Product, type ProductId } from '../../products/registry';
import type { ContractEventType } from '../../types/events';
import {
  type ConnectionSnapshot,
  type ConnectionState,
  idleSnapshot,
} from '../datasource/DataSource';
import { RpcDisconnectedError, RpcManager } from './rpc';
import { isReplyFrame, restoredDataEpoch, type WorkerCommand, type WorkerMessage } from './protocol';
import { isLatestOnlyTopic } from './latestFrameCache';
import { dedupeTopics } from './topics';

/* -- worker handle (injectable for tests) ---------------------------------- */

export interface WorkerHandle {
  post(cmd: WorkerCommand): void;
  onMessage(cb: (msg: WorkerMessage) => void): void;
  terminate(): void;
}

export type WorkerFactory = (url: string, token: string | undefined) => WorkerHandle;

/** Default factory — the Vite-bundled dedicated worker. */
const realWorkerFactory: WorkerFactory = (url, token) => {
  const w = new Worker(new URL('./worker.ts', import.meta.url), { type: 'module' });
  const handle: WorkerHandle = {
    post: (cmd) => w.postMessage(cmd),
    onMessage: (cb) => {
      w.onmessage = (evt: MessageEvent) => cb(evt.data as WorkerMessage);
    },
    terminate: () => w.terminate(),
  };
  w.postMessage({ cmd: 'connect', url, token });
  return handle;
};

type Listener = (payload: unknown) => void;

export interface ManagedConnectionOptions {
  onSnapshot?: (snapshot: ConnectionSnapshot) => void;
  onUnauthorized?: () => void;
  workerFactory?: WorkerFactory;
  /**
   * S43 staleness observation, fired for EVERY dispatched broadcast frame with that
   * frame's restore epoch (`null` = live). `dispatch` is the only point every frame
   * of every type passes through, so it is the only place the "is this surface live?"
   * question can be answered for the whole app.
   */
  onRestored?: (eventType: ContractEventType, restoredFrom: number | null) => void;
  /**
   * One BKH2 column, still encoded, transferred from the worker rather than
   * copied. The buffer is handed over undecoded on purpose: `decodeBkh2` lives
   * in the heatmap feature and a transport that imported it would be a service
   * depending on a feature. The receiver decodes.
   */
  onHeatFrame?: (frame: ArrayBuffer) => void;
}

/* -- one connection per product -------------------------------------------- */

export class ManagedConnection {
  private readonly url: string;
  private readonly worker: WorkerHandle;
  private readonly rpc: RpcManager;
  private readonly listeners = new Map<ContractEventType, Set<Listener>>();
  private readonly onSnapshot: ((snapshot: ConnectionSnapshot) => void) | undefined;
  private readonly onUnauthorized: (() => void) | undefined;
  private readonly onRestored:
    | ((eventType: ContractEventType, restoredFrom: number | null) => void)
    | undefined;
  private readonly onHeatFrame: ((frame: ArrayBuffer) => void) | undefined;
  private desiredTopics: readonly ContractEventType[] = [];
  private snapshot: ConnectionSnapshot = idleSnapshot();
  private lastHello: Record<string, unknown> | null = null;
  // Fix 5: last frame of each LATEST-ONLY event type (e.g. OPTIONS_LADDER), replayed to a
  // NEW subscriber so a late subscribe mid-cycle isn't dark until the next connect-only replay.
  private readonly latestFrames = new Map<ContractEventType, Record<string, unknown>>();
  private disposed = false;

  constructor(url: string, token: string | undefined, options: ManagedConnectionOptions = {}) {
    this.url = url;
    this.onSnapshot = options.onSnapshot;
    this.onUnauthorized = options.onUnauthorized;
    this.onRestored = options.onRestored;
    this.onHeatFrame = options.onHeatFrame;
    this.rpc = new RpcManager((reqId, action, params) => {
      this.worker.post({ cmd: 'request', reqId, action, params });
    });
    const factory = options.workerFactory ?? realWorkerFactory;
    this.setState('connecting');
    this.worker = factory(url, token);
    this.worker.onMessage((msg) => this.onWorkerMessage(msg));
  }

  private setState(state: ConnectionState, lastError?: string): void {
    this.snapshot = {
      state,
      since: Date.now(),
      topics: this.desiredTopics,
      lastError: lastError ?? (state === 'connected' ? null : this.snapshot.lastError),
    };
    this.onSnapshot?.(this.snapshot);
  }

  private onWorkerMessage(msg: WorkerMessage): void {
    if (this.disposed) return;
    switch (msg.type) {
      case 'status':
        if (msg.status === 'connected') {
          this.setState('connected');
          // Re-issue the topic set on every (re)connect — the server replays
          // latest-state + ring buffers; the client re-asserts its filter.
          if (this.desiredTopics.length > 0) this.sendSubscribe(this.desiredTopics);
        } else if (msg.status === 'disconnected') {
          // Reject in-flight RPCs; they will be re-driven after reconnect.
          this.rpc.rejectAllDisconnected();
          this.setState('disconnected');
        } else {
          this.setState(msg.status);
        }
        break;
      case 'event':
        this.dispatch(msg.event);
        break;
      case 'heat':
        // Here and not in `dispatch`, which is reached from `case 'event'`
        // alone: a branch placed there would be unreachable and the columns
        // would vanish with every other part working (G4).
        this.onHeatFrame?.(msg.frame);
        break;
      case 'error':
        // Worker hint (WS error / decode fail / dropped send) — LOG it (cold-open
        // review 2026-07-20: a decode failure must be visible before the request
        // timeout expires, not only as a silent lastError) AND record it.
        console.error('[ws] worker error', { url: this.url, message: msg.message });
        this.setState(this.snapshot.state, msg.message);
        break;
      case 'unauthorized':
        this.rpc.rejectAllDisconnected();
        this.setState('unauthorized');
        this.onUnauthorized?.();
        break;
    }
  }

  private dispatch(frame: Record<string, unknown>): void {
    if (isReplyFrame(frame)) {
      this.rpc.settle(frame.reqId, frame.ok, frame.data, frame.error);
      return;
    }
    const eventType = frame.eventType;
    if (typeof eventType !== 'string') return;
    // S43: report EVERY frame, live ones included — a live frame is what CLEARS a
    // previously-restored type, so reporting only the restored ones would leave the
    // stale badge latched on for the rest of the session. The epoch reported is the
    // frame's OWN data time where it has one, NOT the state file's save time — see
    // `restoredDataEpoch`; the two differ by days on the fossil rings.
    this.onRestored?.(eventType as ContractEventType, restoredDataEpoch(frame));
    if (eventType === 'HELLO') this.lastHello = frame;
    if (isLatestOnlyTopic(eventType as ContractEventType)) {
      this.latestFrames.set(eventType as ContractEventType, frame);
    }
    const cbs = this.listeners.get(eventType as ContractEventType);
    if (cbs) for (const cb of cbs) cb(frame);
  }

  /** Fire-and-forget subscribe (used on reconnect re-issue). */
  private sendSubscribe(topics: readonly ContractEventType[]): void {
    void this.rpc.request('subscribe', { topics: [...topics] }).catch(() => {
      // Re-issue failures are non-fatal — the next reconnect re-asserts.
    });
  }

  subscribe(eventType: ContractEventType, cb: (payload: unknown) => void): () => void {
    let set = this.listeners.get(eventType);
    if (!set) {
      set = new Set();
      this.listeners.set(eventType, set);
    }
    set.add(cb);
    // Fix 5: replay the cached latest frame to THIS new subscriber only (never re-delivered
    // to existing subs), so a late subscribe to a latest-only topic isn't dark for a cycle.
    const cached = this.latestFrames.get(eventType);
    if (cached !== undefined) cb(cached);
    return () => {
      set.delete(cb);
    };
  }

  request<T = unknown>(action: string, params?: Record<string, unknown>): Promise<T> {
    if (this.snapshot.state !== 'connected') {
      return Promise.reject(new RpcDisconnectedError(action, ''));
    }
    return this.rpc.request<T>(action, params);
  }

  replaceTopics(topics: readonly ContractEventType[]): Promise<readonly ContractEventType[]> {
    this.desiredTopics = dedupeTopics(topics);
    this.snapshot = { ...this.snapshot, topics: this.desiredTopics };
    this.onSnapshot?.(this.snapshot);
    if (this.snapshot.state !== 'connected') {
      // Applied on the next (re)connect; resolve optimistically with the target.
      return Promise.resolve(this.desiredTopics);
    }
    return this.rpc
      .request<{ topics?: ContractEventType[] }>('subscribe', { topics: [...this.desiredTopics] })
      .then((reply) => reply?.topics ?? this.desiredTopics);
  }

  getSnapshot(): ConnectionSnapshot {
    return this.snapshot;
  }

  getLastHello(): Record<string, unknown> | null {
    return this.lastHello;
  }

  destroy(): void {
    if (this.disposed) return;
    this.disposed = true;
    this.worker.post({ cmd: 'disconnect' });
    this.worker.terminate();
    this.rpc.rejectAllDisconnected();
    this.listeners.clear();
    this.setState('stopped');
  }
}

/* -- URL resolution (§2.4) ------------------------------------------------- */

export function resolveWsUrl(product: Product): string {
  const override = import.meta.env.VITE_WS_URL;
  if (override) return override;
  if (import.meta.env.DEV) return 'ws://localhost:8765';
  return `wss://${window.location.host}${product.wsPath}`;
}

/* -- manager --------------------------------------------------------------- */

export interface ConnectionManagerOptions {
  token?: string;
  onUnauthorized?: () => void;
  workerFactory?: WorkerFactory;
  onSnapshot?: (product: ProductId, snapshot: ConnectionSnapshot) => void;
  /** S43: per-frame restore epoch (`null` = live), keyed by the owning product. */
  onRestored?: (
    product: ProductId,
    eventType: ContractEventType,
    restoredFrom: number | null,
  ) => void;
  /** One encoded BKH2 column, keyed by the owning product. */
  onHeatFrame?: (product: ProductId, frame: ArrayBuffer) => void;
  /** Resolve a product → WS URL (default `resolveWsUrl`); injectable for tests. */
  urlFor?: (product: Product) => string;
}

export class ConnectionManager {
  private readonly connections = new Map<ProductId, ManagedConnection>();
  private readonly options: ConnectionManagerOptions;
  private disposed = false;

  constructor(options: ConnectionManagerOptions = {}) {
    this.options = options;
  }

  private product(id: ProductId): Product {
    const p = PRODUCTS.find((x) => x.id === id);
    if (!p) throw new Error(`unknown product: ${id}`);
    return p;
  }

  private ensure(id: ProductId): ManagedConnection {
    if (this.disposed) throw new Error('ConnectionManager disposed');
    let conn = this.connections.get(id);
    if (!conn) {
      const product = this.product(id);
      const urlFor = this.options.urlFor ?? resolveWsUrl;
      conn = new ManagedConnection(urlFor(product), this.options.token, {
        onSnapshot: (snap) => this.options.onSnapshot?.(id, snap),
        onRestored: (et, from) => this.options.onRestored?.(id, et, from),
        onHeatFrame: (frame) => this.options.onHeatFrame?.(id, frame),
        onUnauthorized: this.options.onUnauthorized,
        workerFactory: this.options.workerFactory,
      });
      this.connections.set(id, conn);
    }
    return conn;
  }

  subscribe(id: ProductId, eventType: ContractEventType, cb: (payload: unknown) => void): () => void {
    return this.ensure(id).subscribe(eventType, cb);
  }

  request<T = unknown>(id: ProductId, action: string, params?: Record<string, unknown>): Promise<T> {
    return this.ensure(id).request<T>(action, params);
  }

  replaceTopics(
    id: ProductId,
    topics: readonly ContractEventType[],
  ): Promise<readonly ContractEventType[]> {
    return this.ensure(id).replaceTopics(topics);
  }

  connectionState(id: ProductId): ConnectionSnapshot {
    return this.connections.get(id)?.getSnapshot() ?? idleSnapshot();
  }

  getLastHello(id: ProductId): Record<string, unknown> | null {
    return this.connections.get(id)?.getLastHello() ?? null;
  }

  close(id: ProductId): void {
    const conn = this.connections.get(id);
    if (conn) {
      conn.destroy();
      this.connections.delete(id);
    }
  }

  destroy(): void {
    if (this.disposed) return;
    this.disposed = true;
    for (const conn of this.connections.values()) conn.destroy();
    this.connections.clear();
  }
}
