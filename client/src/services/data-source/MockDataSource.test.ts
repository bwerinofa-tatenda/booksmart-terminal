import { describe, expect, it, vi } from 'vitest';
import { EventType } from './DataSource';
import { MockDataSource } from './MockDataSource';

describe('MockDataSource', () => {
  it('publishes object payloads with eventType attached', () => {
    const ds = new MockDataSource();
    const handler = vi.fn();
    const event = {
      t: 1744780800.125,
      mid: 4825.1,
      levels: [{ p: 4825, bs: 10, as: 12 }],
    };

    ds.subscribe(EventType.DEPTH_SNAPSHOT, handler);
    ds.publish(EventType.DEPTH_SNAPSHOT, event);

    expect(handler).toHaveBeenCalledTimes(1);
    expect(handler).toHaveBeenCalledWith({
      eventType: EventType.DEPTH_SNAPSHOT,
      ...event,
    });
  });

  it('uses the publish eventType as the authoritative callback eventType', () => {
    const ds = new MockDataSource();
    const handler = vi.fn();

    ds.subscribe(EventType.TRADE, handler);
    ds.publish(EventType.TRADE, {
      eventType: EventType.DELTA,
      price: 4825.5,
    });

    expect(handler).toHaveBeenCalledWith({
      eventType: EventType.TRADE,
      price: 4825.5,
    });
  });

  it('only notifies listeners subscribed to the published event type', () => {
    const ds = new MockDataSource();
    const tradeHandler = vi.fn();
    const deltaHandler = vi.fn();

    ds.subscribe(EventType.TRADE, tradeHandler);
    ds.subscribe(EventType.DELTA, deltaHandler);
    ds.publish(EventType.TRADE, { price: 4825.5 });

    expect(tradeHandler).toHaveBeenCalledTimes(1);
    expect(deltaHandler).not.toHaveBeenCalled();
  });

  it('stops notifying a listener after unsubscribe', () => {
    const ds = new MockDataSource();
    const handler = vi.fn();

    const unsubscribe = ds.subscribe(EventType.TRADE, handler);
    unsubscribe();
    ds.publish(EventType.TRADE, { price: 4825.5 });

    expect(handler).not.toHaveBeenCalled();
  });

  it('request resolves canned data from a registered handler', async () => {
    const ds = new MockDataSource();
    const briefs = [{ briefId: 7, content: 'hi' }];
    ds.setRequestHandler('list_briefs', () => briefs);

    await expect(ds.request('list_briefs')).resolves.toEqual(briefs);
  });

  it('request passes params through to the handler', async () => {
    const ds = new MockDataSource();
    const handler = vi.fn((params?: Record<string, unknown>) => params?.limit);
    ds.setRequestHandler('list_signals', handler);

    await expect(ds.request('list_signals', { limit: 50 })).resolves.toBe(50);
    expect(handler).toHaveBeenCalledWith({ limit: 50 });
  });

  it('request rejects when no handler is registered for the action', async () => {
    const ds = new MockDataSource();
    await expect(ds.request('unknown_action')).rejects.toThrow(/unknown_action/);
  });
});
