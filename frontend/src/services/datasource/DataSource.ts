/**
 * Product-keyed DataSource seam (§2.2). `WebSocketDataSource` and
 * `MockDataSource` both implement it; the whole app runs offline against the
 * mock. Every method takes the `product` explicitly — `PRICE_TICK` carries no
 * instrument key, so routing can never be inferred from a payload (§2.2).
 */

import type { ProductId } from '../../products/registry';
import type { ContractEventType } from '../../types/events';

export type Unsubscribe = () => void;

export type ConnectionState =
  | 'idle' // no connection opened for this product
  | 'connecting'
  | 'connected'
  | 'disconnected'
  | 'reconnecting'
  | 'unauthorized' // rejected upgrade — routed to login, no retry
  | 'stopped'; // intentional close/destroy

export interface ConnectionSnapshot {
  state: ConnectionState;
  /** epoch ms of the last transition. */
  since: number;
  /** the last acknowledged / desired topic set for this connection. */
  topics: readonly ContractEventType[];
  lastError: string | null;
}

export function idleSnapshot(): ConnectionSnapshot {
  return { state: 'idle', since: Date.now(), topics: [], lastError: null };
}

export interface DataSource {
  subscribe<T = unknown>(
    product: ProductId,
    eventType: ContractEventType,
    cb: (payload: T) => void,
  ): Unsubscribe;

  request<T = unknown>(
    product: ProductId,
    action: string,
    params?: Record<string, unknown>,
  ): Promise<T>;

  /** Replace the connection's topic set (§2.2.1); resolves with the acked topics. */
  replaceTopics(
    product: ProductId,
    topics: readonly ContractEventType[],
  ): Promise<readonly ContractEventType[]>;

  connectionState(product: ProductId): ConnectionSnapshot;

  /** Tear down all connections/timers (logout / provider unmount). Idempotent. */
  destroy(): void;
}
