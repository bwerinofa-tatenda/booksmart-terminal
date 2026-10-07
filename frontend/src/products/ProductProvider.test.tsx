import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { act, render } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router';
import { DataSourceContext } from '../app/dataSourceContext';
import { PEEK_TOPICS, WATCHLIST_TOPICS, activeProductTopics } from '../services/ws/topics';
import { useNotificationsStore, withNotificationDefaults } from '../store/notifications';
import { createFakeDataSource, type FakeDataSource } from '../test/shellHarness';
import type { ContractEventType } from '../types/events';
import { ProductProvider } from './ProductProvider';
import type { ProductId } from './registry';

interface TopicCall {
  product: ProductId;
  topics: readonly ContractEventType[];
}

let ds: FakeDataSource;
let calls: TopicCall[];

/** The topic set a product's connection holds now: its newest replace. */
function held(product: ProductId): readonly ContractEventType[] {
  const mine = calls.filter((c) => c.product === product);
  expect(mine.length, `no topic set was ever sent for ${product}`).toBeGreaterThan(0);
  return mine[mine.length - 1].topics;
}

/** `/es/flow`: ES is the active product, NQ its peek, and GC a watchlist connection. */
async function mount(patch: Record<string, unknown> = {}) {
  useNotificationsStore.setState({ settings: withNotificationDefaults(patch) });
  render(
    <MemoryRouter initialEntries={['/es/flow']}>
      <DataSourceContext.Provider value={ds}>
        <Routes>
          <Route
            path="/:product/:section"
            element={
              <ProductProvider>
                <span />
              </ProductProvider>
            }
          />
        </Routes>
      </DataSourceContext.Provider>
    </MemoryRouter>,
  );
  await act(async () => {});
}

beforeEach(() => {
  ds = createFakeDataSource();
  calls = [];
  ds.replaceTopics = (product, topics) => {
    calls.push({ product, topics });
    return Promise.resolve(topics);
  };
});

afterEach(() => {
  useNotificationsStore.setState({ settings: withNotificationDefaults(undefined) });
});

describe('the topics each connection asks for', () => {
  it('asks for exactly the route sets while notifications are off', async () => {
    await mount();
    expect(held('es')).toEqual(activeProductTopics('flow'));
    expect(held('nq')).toEqual(PEEK_TOPICS);
    expect(held('gc')).toEqual(WATCHLIST_TOPICS);
  });

  it('adds what the notifier needs to every connection, the watchlist and the peek included', async () => {
    await mount({ enabled: true });
    for (const product of ['es', 'nq', 'gc'] as const) {
      for (const topic of ['LARGE_TRADE', 'NEWS_STATE', 'OUTLOOK']) expect(held(product)).toContain(topic);
    }
    for (const topic of activeProductTopics('flow')) expect(held('es')).toContain(topic);
    for (const topic of PEEK_TOPICS) expect(held('nq')).toContain(topic);
    expect(held('gc')).toContain('PRICE_TICK');
    // Nothing a switched-off kind would need rides along.
    expect(held('gc')).not.toContain('SWEEP');
  });

  it('adds only the news stream for a product that is switched off', async () => {
    await mount({ enabled: true, products: { gc: false, es: true, nq: true } });
    expect(held('gc')).toEqual([...WATCHLIST_TOPICS, 'NEWS_STATE']);
  });

  it('follows the setting while the page is open', async () => {
    await mount();
    act(() => useNotificationsStore.getState().set({ enabled: true }));
    expect(held('gc')).toContain('LARGE_TRADE');
    act(() => {
      const kinds = { ...useNotificationsStore.getState().settings.kinds, sweep: true };
      useNotificationsStore.getState().set({ kinds });
    });
    expect(held('gc')).toContain('SWEEP');
    act(() => useNotificationsStore.getState().set({ enabled: false }));
    expect(held('gc')).toEqual(WATCHLIST_TOPICS);
  });

  it('sends no new topic set for a setting that changes no topic', async () => {
    await mount({ enabled: true });
    const before = calls.length;
    act(() => useNotificationsStore.getState().set({ sound: false, gapS: 60, newsImpact: 'medium' }));
    expect(calls.length).toBe(before);
    // The control: a setting that does change a topic is sent.
    act(() => useNotificationsStore.getState().set({ enabled: false }));
    expect(calls.length).toBeGreaterThan(before);
  });
});
