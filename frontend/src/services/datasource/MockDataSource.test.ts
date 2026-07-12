import { describe, expect, it, vi } from 'vitest';
import { MockDataSource } from './MockDataSource';

function ds() {
  return new MockDataSource({ latencyMs: () => 0 });
}

describe('MockDataSource request inventory', () => {
  it('throws on an action outside the inventory', async () => {
    await expect(ds().request('gc', 'delete_everything')).rejects.toThrow(/no handler/);
  });

  it('login returns a mock token + ttl', async () => {
    await expect(ds().request('gc', 'login', { passphrase: 'x' })).resolves.toEqual({
      token: 'mock-session-token',
      ttl: 3600,
    });
  });

  it('get_hello returns {product, server}', async () => {
    const hello = await ds().request<{ product: { tick_size: number }; server: unknown }>('gc', 'get_hello');
    expect(hello.product.tick_size).toBe(0.1);
    expect(hello.server).toBeDefined();
  });

  it('get_history returns {instrument, rows} for a valid domain and throws on a bad one', async () => {
    const reply = await ds().request<{ instrument: string; rows: unknown[] }>('gc', 'get_history', {
      domain: 'delta',
      limit: 3,
    });
    expect(new Set(Object.keys(reply))).toEqual(new Set(['instrument', 'rows']));
    expect(reply.rows.length).toBe(3);
    await expect(ds().request('gc', 'get_history', { domain: 'nope' })).rejects.toThrow(/unknown history domain/);
  });

  it('get_bars returns legacy {instrument, bars} with consistent volumes', async () => {
    const reply = await ds().request<{ instrument: string; bars: { volume: number; bidVolume: number; askVolume: number }[] }>(
      'gc',
      'get_bars',
      { end: 1_780_000_000, limit: 10 },
    );
    expect(reply.bars).toHaveLength(10);
    for (const b of reply.bars) expect(b.bidVolume + b.askVolume).toBe(b.volume);
  });

  it('get_settings / set_settings round-trip via localStorage', async () => {
    const source = ds();
    await source.request('gc', 'set_settings', { entries: { 'ui.v1': { version: 1, x: 42 } } });
    const got = await source.request<{ entries: Record<string, unknown> }>('gc', 'get_settings', {
      keys: ['ui.v1'],
    });
    expect(got.entries['ui.v1']).toEqual({ version: 1, x: 42 });
  });
});

describe('MockDataSource seam', () => {
  it('emits to product-keyed subscribers only', () => {
    const source = ds();
    const gcCb = vi.fn();
    const nqCb = vi.fn();
    source.subscribe('gc', 'TRADE', gcCb);
    source.subscribe('nq', 'TRADE', nqCb);
    source.emit('gc', 'TRADE', { eventType: 'TRADE', price: 1 });
    expect(gcCb).toHaveBeenCalledTimes(1);
    expect(nqCb).not.toHaveBeenCalled();
  });

  it('marks a product connected once subscribed and reports idle otherwise', () => {
    const source = ds();
    expect(source.connectionState('es').state).toBe('idle');
    source.subscribe('gc', 'DELTA', () => undefined);
    expect(source.connectionState('gc').state).toBe('connected');
  });

  it('replaceTopics resolves with the requested topics', async () => {
    await expect(ds().replaceTopics('gc', ['PRICE_TICK', 'DELTA'])).resolves.toEqual(['PRICE_TICK', 'DELTA']);
  });
});
