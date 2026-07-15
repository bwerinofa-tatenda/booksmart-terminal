import { createContext, useContext } from 'react';
import type { DataSource } from '../services/datasource/DataSource';

/** Active DataSource (mock or live). Provided by `DataSourceProvider`. */
export const DataSourceContext = createContext<DataSource | null>(null);

export function useDataSource(): DataSource {
  const ds = useContext(DataSourceContext);
  if (!ds) throw new Error('useDataSource must be used within a DataSourceProvider');
  return ds;
}
