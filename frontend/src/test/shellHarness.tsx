import { type ReactElement } from 'react';
import { render, type RenderResult } from '@testing-library/react';
import { MemoryRouter } from 'react-router';
import { ToastProvider } from '../components/Toast';
import { DataSourceContext } from '../app/dataSourceContext';
import { ProductContext, type ProductContextValue } from '../products/productContext';
import type { ProductId } from '../products/registry';
import type { ContractEventType } from '../types/events';
import { type ConnectionSnapshot, type DataSource, type Unsubscribe } from '../services/datasource/DataSource';

/** A reply computed from the request params (see `setReply`). */
export type ReplyFn = (params: Record<string, unknown> | undefined) => unknown;

/** A DataSource test double with `emit` + request-reply stubs (shell RTL tests). */
export interface FakeDataSource extends DataSource {
  emit(product: ProductId, event: ContractEventType, payload: Record<string, unknown>): void;
  /** A fixed reply, or a function of the request params when one call is not enough — a
   *  hook that pages the same action at several cursors needs a different row per cursor. */
  setReply(action: string, value: unknown | ReplyFn): void;
  /** Per-`get_history`-domain reply; takes precedence over the action-keyed reply. */
  setHistoryReply(domain: string, value: unknown | ReplyFn): void;
  /** Prime a cached frame replayed SYNCHRONOUSLY to each new subscriber (worker cache parity). */
  prime(product: ProductId, event: ContractEventType, payload: Record<string, unknown>): void;
  requests: { product: ProductId; action: string; params?: Record<string, unknown> }[];
}

class FakeDataSourceImpl implements FakeDataSource {
  private cbs = new Map<string, Set<(p: unknown) => void>>();
  private replies = new Map<string, unknown>();
  private historyReplies = new Map<string, unknown>();
  private primed = new Map<string, unknown>();
  requests: FakeDataSource['requests'] = [];

  subscribe<T = unknown>(product: ProductId, event: ContractEventType, cb: (p: T) => void): Unsubscribe {
    const key = `${product}:${event}`;
    let set = this.cbs.get(key);
    if (!set) {
      set = new Set();
      this.cbs.set(key, set);
    }
    const fn = cb as (p: unknown) => void;
    set.add(fn);
    const cached = this.primed.get(key);
    if (cached !== undefined) fn(cached); // cached-frame replay is synchronous on subscribe
    return () => set.delete(fn);
  }
  emit(product: ProductId, event: ContractEventType, payload: Record<string, unknown>): void {
    this.cbs.get(`${product}:${event}`)?.forEach((cb) => cb(payload));
  }
  prime(product: ProductId, event: ContractEventType, payload: Record<string, unknown>): void {
    this.primed.set(`${product}:${event}`, payload);
  }
  setReply(action: string, value: unknown | ReplyFn): void {
    this.replies.set(action, value);
  }
  setHistoryReply(domain: string, value: unknown | ReplyFn): void {
    this.historyReplies.set(domain, value);
  }
  request<T = unknown>(product: ProductId, action: string, params?: Record<string, unknown>): Promise<T> {
    this.requests.push({ product, action, params });
    const domain = params?.domain;
    const stub =
      action === 'get_history' && typeof domain === 'string' && this.historyReplies.has(domain)
        ? this.historyReplies.get(domain)
        : (this.replies.get(action) ?? {});
    return Promise.resolve((typeof stub === 'function' ? (stub as ReplyFn)(params) : stub) as T);
  }
  replaceTopics(_p: ProductId, topics: readonly ContractEventType[]): Promise<readonly ContractEventType[]> {
    return Promise.resolve(topics);
  }
  connectionState(): ConnectionSnapshot {
    return { state: 'connected', since: 0, topics: [], lastError: null };
  }
  destroy(): void {}
}

export function createFakeDataSource(): FakeDataSource {
  return new FakeDataSourceImpl();
}

export interface RenderShellOptions {
  ds: DataSource;
  product?: Partial<ProductContextValue>;
}

/** Render a shell component inside the router + toast + data-source + product context. */
export function renderShell(ui: ReactElement, opts: RenderShellOptions): RenderResult {
  const value: ProductContextValue = {
    active: 'gc',
    section: 'chart',
    facts: {},
    closes: {},
    ...opts.product,
  };
  return render(
    <MemoryRouter>
      <ToastProvider>
        <DataSourceContext.Provider value={opts.ds}>
          <ProductContext.Provider value={value}>{ui}</ProductContext.Provider>
        </DataSourceContext.Provider>
      </ToastProvider>
    </MemoryRouter>,
  );
}
