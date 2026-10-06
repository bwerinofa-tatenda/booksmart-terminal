/**
 * Test support for the intel page's hook and component tests. No component of
 * its own: four functions that drive the data source's connection.
 */

import type { ReactNode } from 'react';
import { DataSourceContext } from '../../app/dataSourceContext';
import { useConnectionStore } from '../../store/connection';
import type { ProductId } from '../../products/registry';
import type { DataSource } from '../../services/datasource/DataSource';

const CONNECTING = { state: 'connecting', since: 0, topics: [], lastError: null } as const;
const CONNECTED = { state: 'connected', since: 0, topics: [], lastError: null } as const;

/** The `wrapper` a hook test gives `renderHook`. */
export function wrapper(ds: DataSource) {
  return ({ children }: { children: ReactNode }) => (
    <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
  );
}

/**
 * The gate reads `connectionState` once, so a test that starts disconnected has to
 * say so before the hook renders.
 */
export function startDisconnected(ds: DataSource): void {
  ds.connectionState = () => ({ ...CONNECTING });
}

export function connect(product: ProductId): void {
  useConnectionStore.getState().setSnapshot(product, { ...CONNECTED });
}

export function dropAndReconnect(product: ProductId): void {
  const store = useConnectionStore.getState();
  store.setSnapshot(product, { ...CONNECTING });
  store.setSnapshot(product, { ...CONNECTED });
}
