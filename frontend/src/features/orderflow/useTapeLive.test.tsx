import { describe, expect, it } from 'vitest';
import type { ReactNode } from 'react';
import { act, renderHook } from '@testing-library/react';
import { DataSourceContext } from '../../app/dataSourceContext';
import type { ConnectionSnapshot, DataSource, Unsubscribe } from '../../services/datasource/DataSource';
import type { ContractEventType } from '../../types/events';
import { useTapeLive } from './useTapeLive';

/** DS that captures each event's subscribe callback so a test can push live events
 *  in a chosen (possibly out-of-order) sequence. */
class EmitDS implements DataSource {
  handlers = new Map<string, (raw: unknown) => void>();
  subscribe<T = unknown>(_p: unknown, eventType: ContractEventType, cb: (payload: T) => void): Unsubscribe {
    this.handlers.set(eventType, cb as (raw: unknown) => void);
    return () => this.handlers.delete(eventType);
  }
  request<T = unknown>(): Promise<T> {
    return Promise.resolve({} as T);
  }
  replaceTopics(_p: unknown, topics: readonly ContractEventType[]): Promise<readonly ContractEventType[]> {
    return Promise.resolve(topics);
  }
  connectionState(): ConnectionSnapshot {
    return { state: 'connected', since: 0, topics: [], lastError: null };
  }
  destroy(): void {}
  emit(event: ContractEventType, raw: Record<string, unknown>): void {
    act(() => this.handlers.get(event)?.(raw));
  }
}

const lt = (ts: number, id: string): Record<string, unknown> => ({
  ts, trade_id: id, price: 2650, volume: 50, side: 'BUY', threshold: 30,
});

describe('useTapeLive — newest-first ordering', () => {
  it('inserts a late-arriving OLDER event at its ordered position, not at the top', () => {
    const ds = new EmitDS();
    const wrapper = ({ children }: { children: ReactNode }) => (
      <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
    );
    const { result } = renderHook(() => useTapeLive('gc', 1), { wrapper });

    // Live is a 7-way merge of independently-timed analytics; a lower-ts event can
    // arrive after a higher-ts one. The list must stay newest-first regardless.
    ds.emit('LARGE_TRADE', lt(100, 'A'));
    ds.emit('LARGE_TRADE', lt(90, 'B')); // OLDER, arrives late → must NOT jump to the top
    ds.emit('LARGE_TRADE', lt(110, 'C')); // newest → top

    expect(result.current.map((e) => e.ts)).toEqual([110, 100, 90]);
  });

  it('keeps a same-ts newer arrival above the existing equal-ts event', () => {
    const ds = new EmitDS();
    const wrapper = ({ children }: { children: ReactNode }) => (
      <DataSourceContext.Provider value={ds}>{children}</DataSourceContext.Provider>
    );
    const { result } = renderHook(() => useTapeLive('gc', 1), { wrapper });

    ds.emit('LARGE_TRADE', lt(100, 'A'));
    ds.emit('LARGE_TRADE', lt(100, 'B')); // equal ts, arrives second

    expect(result.current.map((e) => e.id)).toEqual(['B', 'A']);
  });
});
