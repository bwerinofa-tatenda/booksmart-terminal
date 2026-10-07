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

  it('top-level paging args win over nested params.{before,since,limit} (FIX 7)', async () => {
    // A nested pager inside `params` must NOT shadow the real top-level paging: the mock
    // reads the three paging args from the top level only.
    const reply = await ds().request<{ rows: unknown[] }>('gc', 'get_history', {
      domain: 'delta',
      limit: 3,
      params: { limit: 999, before: 9_999_999_999 },
    });
    expect(reply.rows.length).toBe(3);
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

  type Bars = { instrument: string; bars: { time: number }[] };
  const getBars = (before: number, limit = 1000) =>
    ds().request<Bars>('gc', 'get_bars', { before, limit });

  it('get_bars {before} pages older deterministically and terminates', async () => {
    // Page 1: strictly before a cursor comfortably after the series head.
    const page1 = await getBars(2_000_000_000);
    expect(page1.bars.length).toBeGreaterThan(0);
    // Ascending, all strictly before the cursor.
    for (const b of page1.bars) expect(b.time).toBeLessThan(2_000_000_000);
    const times = page1.bars.map((b) => b.time);
    expect([...times].sort((a, b) => a - b)).toEqual(times);

    // Deterministic: an identical request returns identical bars.
    const page1b = await getBars(2_000_000_000);
    expect(page1b).toEqual(page1);

    // Page older with before = oldest returned bar; must not re-include it.
    const oldest = times[0];
    const page2 = await getBars(oldest);
    for (const b of page2.bars) expect(b.time).toBeLessThan(oldest);

    // Keep paging older to the start of history — eventually an empty page.
    let cursor = page2.bars.length ? page2.bars[0].time : oldest;
    let terminated = page2.bars.length === 0;
    for (let i = 0; i < 20 && !terminated; i++) {
      const page = await getBars(cursor, 5000);
      if (page.bars.length === 0) {
        terminated = true;
      } else {
        cursor = page.bars[0].time;
      }
    }
    expect(terminated).toBe(true);
  });

  it('serves the initial page and before-pages from ONE contiguous timeline (no gap)', async () => {
    const source = ds(); // one session → one stable anchor for every request below
    const p0 = await source.request<Bars>('gc', 'get_bars', { limit: 100 });
    expect(p0.bars).toHaveLength(100);
    // the newest initial bar sits ≈ now (within a day), not weeks in the past
    const nowS = Math.floor(Date.now() / 1000);
    const newest0 = p0.bars[p0.bars.length - 1].time;
    expect(nowS - newest0).toBeGreaterThanOrEqual(0);
    expect(nowS - newest0).toBeLessThan(86_400);

    // a page strictly before the initial oldest starts exactly one minute earlier
    const oldest0 = p0.bars[0].time;
    const p1 = await source.request<Bars>('gc', 'get_bars', { before: oldest0, limit: 100 });
    expect(p1.bars[p1.bars.length - 1].time).toBe(oldest0 - 60); // contiguous — no overlap, no gap
    for (const b of p1.bars) expect(b.time).toBeLessThan(oldest0);

    // further pages stay strictly ascending with continuous boundaries
    let cursor = p1.bars[0].time;
    for (let i = 0; i < 3; i++) {
      const page = await source.request<Bars>('gc', 'get_bars', { before: cursor, limit: 100 });
      if (page.bars.length === 0) break;
      expect(page.bars[page.bars.length - 1].time).toBe(cursor - 60); // continuous boundary
      const times = page.bars.map((b) => b.time);
      expect([...times].sort((a, b) => a - b)).toEqual(times); // ascending
      cursor = page.bars[0].time;
    }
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

  it('replays the cached latest latest-only frame to a late subscriber, product-keyed (Flow last-info)', () => {
    const source = ds();
    const frame = { eventType: 'COB_SNAPSHOT', ts: 1, bins: [] };
    source.emit('gc', 'COB_SNAPSHOT', frame);
    const gcCb = vi.fn();
    source.subscribe('gc', 'COB_SNAPSHOT', gcCb);
    expect(gcCb).toHaveBeenCalledTimes(1);
    expect(gcCb).toHaveBeenCalledWith(frame);
    // Product-keyed: nq has no cached frame → nothing replayed.
    const nqCb = vi.fn();
    source.subscribe('nq', 'COB_SNAPSHOT', nqCb);
    expect(nqCb).not.toHaveBeenCalled();
  });

  it('does NOT cache/replay a non-latest-only stream (TRADE) to a late subscriber', () => {
    const source = ds();
    source.emit('gc', 'TRADE', { eventType: 'TRADE', price: 1 });
    const cb = vi.fn();
    source.subscribe('gc', 'TRADE', cb);
    expect(cb).not.toHaveBeenCalled();
  });
});

describe('intel actions', () => {
  it('the cadence reads hour before any save', async () => {
    await expect(ds().request('gc', 'get_specialist_cadence')).resolves.toEqual({ cadence: 'hour' });
  });

  it('a saved cadence is read back for its product only', async () => {
    const source = ds();
    await expect(source.request('gc', 'set_specialist_cadence', { cadence: 'half' })).resolves.toEqual({
      cadence: 'half',
    });
    await expect(source.request('gc', 'get_specialist_cadence')).resolves.toEqual({ cadence: 'half' });
    await expect(source.request('es', 'get_specialist_cadence')).resolves.toEqual({ cadence: 'hour' });
  });

  it('generate_outlook is accepted and announces a run on demand', async () => {
    const source = ds();
    const frames: Record<string, unknown>[] = [];
    source.subscribe<Record<string, unknown>>('gc', 'OUTLOOK', (payload) => frames.push(payload));
    await expect(source.request('gc', 'generate_outlook', { frame: '4h' })).resolves.toEqual({
      accepted: true,
      running_frame: null,
    });
    expect(frames).toHaveLength(1);
    expect(frames[0]).toMatchObject({ eventType: 'OUTLOOK', frame: '4h', trigger: 'on_demand' });
  });

  it.each(['session', 'day'])('generate_outlook announces a run on the %s frame', async (frame) => {
    const source = ds();
    const frames: Record<string, unknown>[] = [];
    source.subscribe<Record<string, unknown>>('gc', 'OUTLOOK', (payload) => frames.push(payload));
    await source.request('gc', 'generate_outlook', { frame });
    expect(frames[0]).toMatchObject({ frame, trigger: 'on_demand' });
  });

  it('get_outlook_run finds no stored run', async () => {
    await expect(ds().request('gc', 'get_outlook_run', { id: 1 })).resolves.toEqual({ run: null });
  });
});
