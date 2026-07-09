import type { DataSource, EventType } from './DataSource';

type Callback = (e: unknown) => void;
type EventPayload = Record<string, unknown>;

function buildEventPayload(eventType: EventType, event: unknown): EventPayload {
  const payload = event && typeof event === 'object'
    ? (event as EventPayload)
    : {};
  return { ...payload, eventType };
}

export class MockDataSource implements DataSource {
  private listeners = new Map<EventType, Set<Callback>>();
  private handlers = new Map<
    string,
    (params?: Record<string, unknown>) => unknown
  >();

  /**
   * Register a canned reply for a request action. Labs built against the mock
   * use `useDataSource().request(action, params)` exactly as they would
   * against the real `WebSocketDataSource`; the registered handler supplies
   * the data the resolved promise yields.
   */
  setRequestHandler(
    action: string,
    handler: (params?: Record<string, unknown>) => unknown,
  ): void {
    this.handlers.set(action, handler);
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
    const cbs = this.listeners.get(eventType);
    if (cbs) {
      const payload = buildEventPayload(eventType, event);
      for (const cb of cbs) {
        cb(payload);
      }
    }
  }

  async request<T = unknown>(
    action: string,
    params?: Record<string, unknown>,
  ): Promise<T> {
    const handler = this.handlers.get(action);
    if (!handler) {
      throw new Error(`MockDataSource: no request handler for "${action}"`);
    }
    return handler(params) as T;
  }
}
