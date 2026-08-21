/**
 * Live `DataSource` — a thin product-keyed adapter over `ConnectionManager`
 * (§2.2/§2.6). Snapshots are mirrored into the `connection` store for React
 * consumers (StatusDot / diagnostics, P3).
 */

import type { ProductId } from '../../products/registry';
import { useConnectionStore } from '../../store/connection';
import { useStalenessStore } from '../../store/staleness';
import type { ContractEventType } from '../../types/events';
import { ConnectionManager, type WorkerFactory } from '../ws/ConnectionManager';
import { type ConnectionSnapshot, type DataSource, type Unsubscribe } from './DataSource';

export interface WebSocketDataSourceOptions {
  token?: string;
  /** Rejected upgrade / logout upgrade-rejection → route to login (AuthGate). */
  onUnauthorized?: () => void;
  /** Injectable worker factory (tests). */
  workerFactory?: WorkerFactory;
  /**
   * One encoded BKH2 column, keyed by the product it arrived for.
   *
   * Forwarded and not consumed. Decoding it means `decodeBkh2`, which lives in
   * the heatmap feature, and nothing under `services/` imports a feature: the
   * receiver decodes, which is the same rule `ManagedConnection` states for the
   * hand-off one layer down. The app wires this to `heatMailboxes`.
   */
  onHeatFrame?: (product: ProductId, frame: ArrayBuffer) => void;
}

export class WebSocketDataSource implements DataSource {
  private readonly manager: ConnectionManager;

  constructor(options: WebSocketDataSourceOptions = {}) {
    this.manager = new ConnectionManager({
      token: options.token,
      onUnauthorized: options.onUnauthorized,
      workerFactory: options.workerFactory,
      onSnapshot: (product, snapshot) => {
        useConnectionStore.getState().setSnapshot(product, snapshot);
      },
      // S43: mirror each frame's restore marker so the shell can badge a surface
      // that is being served from the server's saved state rather than live.
      onRestored: (product, eventType, from) => {
        useStalenessStore.getState().observe(product, eventType, from);
      },
      onHeatFrame: options.onHeatFrame,
    });
  }

  subscribe<T = unknown>(
    product: ProductId,
    eventType: ContractEventType,
    cb: (payload: T) => void,
  ): Unsubscribe {
    return this.manager.subscribe(product, eventType, cb as (p: unknown) => void);
  }

  request<T = unknown>(
    product: ProductId,
    action: string,
    params?: Record<string, unknown>,
  ): Promise<T> {
    return this.manager.request<T>(product, action, params);
  }

  replaceTopics(
    product: ProductId,
    topics: readonly ContractEventType[],
  ): Promise<readonly ContractEventType[]> {
    return this.manager.replaceTopics(product, topics);
  }

  connectionState(product: ProductId): ConnectionSnapshot {
    return this.manager.connectionState(product);
  }

  /** Latest unwrapped HELLO frame for a product (ProductContext, P3). */
  getLastHello(product: ProductId): Record<string, unknown> | null {
    return this.manager.getLastHello(product);
  }

  destroy(): void {
    this.manager.destroy();
    useConnectionStore.getState().reset();
    useStalenessStore.getState().reset();
  }
}
