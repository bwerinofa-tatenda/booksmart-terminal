import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { ProductId } from '../../products/registry';
import { useConnectionStore } from '../../store/connection';
import { withNotificationDefaults, type NotificationSettings } from '../../store/notifications';
import { createFakeDataSource, type FakeDataSource } from '../../test/shellHarness';
import { NotifierEngine } from './NotifierEngine';
import type { Alert } from './rules';

const T0 = Date.UTC(2026, 9, 7, 12, 0, 0);
const nowS = () => Math.floor(Date.now() / 1000);

let ds: FakeDataSource;
let settings: NotificationSettings;
let sent: Alert[];
let tags: string[];
let focused: boolean;
let engine: NotifierEngine | null;

/** No gap and no heads-up unless a test asks, so each test reads one rule. */
function start(patch: Record<string, unknown> = {}, products: ProductId[] = ['gc']): void {
  settings = withNotificationDefaults({ enabled: true, gapS: 0, newsLeadMin: 0, ...patch });
  engine = new NotifierEngine({
    ds,
    products,
    settings: () => settings,
    send: (alert, tag) => {
      sent.push(alert);
      tags.push(tag);
    },
    decimals: () => 1,
    focused: () => focused,
  });
  engine.start();
}

const flush = () => vi.advanceTimersByTimeAsync(0);
const titles = () => sent.map((a) => a.title);

beforeEach(() => {
  vi.useFakeTimers({ now: T0 });
  useConnectionStore.getState().reset();
  ds = createFakeDataSource();
  sent = [];
  tags = [];
  focused = false;
  engine = null;
});

afterEach(() => {
  engine?.stop();
  vi.useRealTimers();
});

const trade = (id: string, over: Record<string, unknown> = {}) => ({
  ts: nowS(),
  trade_id: id,
  price: 4012.3,
  volume: 120,
  side: 'BUY',
  threshold: 50,
  ...over,
});

const absorption = (over: Record<string, unknown> = {}) => ({
  timestamp: nowS(),
  price_level: 4012.3,
  side: 'SELL',
  volume: 900,
  price_impact: 0.2,
  ...over,
});

describe('order-flow alerts', () => {
  it('raises one alert for a fresh large trade', () => {
    start();
    ds.emit('gc', 'LARGE_TRADE', trade('T1'));
    expect(titles()).toEqual(['GC · Large buy 120 @ 4012.3']);
  });

  it('drops a trade the server replays from more than two minutes back', () => {
    start();
    ds.emit('gc', 'LARGE_TRADE', trade('OLD', { ts: nowS() - 121 }));
    expect(sent).toEqual([]);
    ds.emit('gc', 'LARGE_TRADE', trade('RECENT', { ts: nowS() - 119 }));
    expect(sent).toHaveLength(1);
  });

  it('raises a trade once however many times it arrives', () => {
    start();
    ds.emit('gc', 'LARGE_TRADE', trade('T1'));
    ds.emit('gc', 'LARGE_TRADE', trade('T1'));
    expect(sent).toHaveLength(1);
  });

  it('holds a second alert of one kind inside the gap, per product and per kind', () => {
    start({ gapS: 15, kinds: { absorption: true } }, ['gc', 'es']);
    ds.emit('gc', 'LARGE_TRADE', trade('T1'));
    ds.emit('gc', 'LARGE_TRADE', trade('T2'));
    expect(sent).toHaveLength(1);
    ds.emit('es', 'LARGE_TRADE', trade('T3'));
    ds.emit('gc', 'ABSORPTION', absorption());
    expect(sent).toHaveLength(3);
    vi.advanceTimersByTime(15_000);
    ds.emit('gc', 'LARGE_TRADE', trade('T4'));
    expect(sent).toHaveLength(4);
  });

  it('raises nothing for a kind that is switched off', () => {
    start();
    ds.emit('gc', 'ABSORPTION', absorption());
    expect(sent).toEqual([]);
    settings = withNotificationDefaults({ ...settings, kinds: { ...settings.kinds, absorption: true } });
    ds.emit('gc', 'ABSORPTION', absorption({ price_level: 4013 }));
    expect(sent).toHaveLength(1);
  });

  it('raises nothing for a product that is switched off', () => {
    start({ products: { gc: true, es: false, nq: true } }, ['gc', 'es']);
    ds.emit('es', 'LARGE_TRADE', trade('T1'));
    expect(sent).toEqual([]);
    ds.emit('gc', 'LARGE_TRADE', trade('T2'));
    expect(sent).toHaveLength(1);
  });

  it('stays quiet while the window has focus only in the background mode', () => {
    start({ focusMode: 'background' });
    focused = true;
    ds.emit('gc', 'LARGE_TRADE', trade('T1'));
    expect(sent).toEqual([]);
    focused = false;
    ds.emit('gc', 'LARGE_TRADE', trade('T2'));
    expect(sent).toHaveLength(1);
    settings = withNotificationDefaults({ ...settings, focusMode: 'always' });
    focused = true;
    ds.emit('gc', 'LARGE_TRADE', trade('T3'));
    expect(sent).toHaveLength(2);
  });

  it('raises nothing after stop()', () => {
    start();
    engine?.stop();
    ds.emit('gc', 'LARGE_TRADE', trade('T1'));
    expect(sent).toEqual([]);
  });
});

const cpi = (over: Record<string, unknown> = {}) => ({
  key: 'cpi',
  name: 'CPI m/m',
  country: 'USD',
  ts: nowS() - 10,
  actual: null,
  forecast: '0.3%',
  previous: '0.2%',
  impact: 3,
  ...over,
});

const news = (events: unknown[], headlines: unknown[] = []) => ({ eventType: 'NEWS_STATE', events, headlines });

describe('news alerts', () => {
  it('reads the first snapshot as a baseline: a print already in it raises nothing', () => {
    start();
    ds.emit('gc', 'NEWS_STATE', news([cpi({ ts: nowS() - 3600, actual: '0.4%' })]));
    expect(sent).toEqual([]);
  });

  it('keeps a print ten minutes old silent when the first snapshot already carries it', () => {
    start();
    ds.emit('gc', 'NEWS_STATE', news([cpi({ ts: nowS() - 600, actual: '0.4%' })]));
    expect(sent).toEqual([]);
  });

  it('raises a print and a headline that a later snapshot is the first to carry', () => {
    start({ kinds: { newsHeadline: true } });
    ds.emit('gc', 'NEWS_STATE', news([]));
    ds.emit(
      'gc',
      'NEWS_STATE',
      news([cpi({ ts: nowS() - 600, actual: '0.4%' })], [{ key: 'h', title: 'Fed holds', ts: nowS() - 60 }]),
    );
    expect(titles()).toEqual(['USD CPI m/m: 0.4%', 'News']);
  });

  it('raises a release when a known event gains its print, once across products', () => {
    start({}, ['gc', 'es']);
    ds.emit('gc', 'NEWS_STATE', news([cpi()]));
    ds.emit('gc', 'NEWS_STATE', news([cpi({ actual: '0.4%' })]));
    expect(titles()).toEqual(['USD CPI m/m: 0.4%']);
    ds.emit('es', 'NEWS_STATE', news([cpi({ actual: '0.4%' })]));
    ds.emit('gc', 'NEWS_STATE', news([cpi({ actual: '0.5%' })]));
    expect(sent).toHaveLength(1);
  });

  it('raises a release with every product switched off, because news has no product', () => {
    start({ products: { gc: false, es: false, nq: false } });
    ds.emit('gc', 'NEWS_STATE', news([cpi()]));
    ds.emit('gc', 'NEWS_STATE', news([cpi({ actual: '0.4%' })]));
    expect(sent).toHaveLength(1);
  });

  it('keeps a medium event silent on high only and raises it on high and medium', () => {
    start();
    ds.emit('gc', 'NEWS_STATE', news([cpi({ impact: 2 }), cpi({ key: 'ppi', name: 'PPI m/m', impact: 2 })]));
    ds.emit('gc', 'NEWS_STATE', news([cpi({ impact: 2, actual: '0.4%' }), cpi({ key: 'ppi', name: 'PPI m/m', impact: 2 })]));
    expect(sent).toEqual([]);
    settings = withNotificationDefaults({ ...settings, newsImpact: 'medium' });
    ds.emit('gc', 'NEWS_STATE', news([cpi({ impact: 2, actual: '0.4%' }), cpi({ key: 'ppi', name: 'PPI m/m', impact: 2, actual: '0.1%' })]));
    expect(titles()).toEqual(['USD PPI m/m: 0.1%']);
  });

  it('raises a release whose first snapshot arrives after the print', async () => {
    // Notifications switched on with no snapshot held: the first frame the page sees
    // is the one the print itself caused, and it must not be spent as the baseline.
    start();
    const ts = nowS() + 60;
    await vi.advanceTimersByTimeAsync(120_000);
    ds.emit('gc', 'NEWS_STATE', news([cpi({ ts, actual: '0.4%' })]));
    expect(titles()).toEqual(['USD CPI m/m: 0.4%']);
  });

  it('raises nothing for a print found more than thirty minutes late', async () => {
    start();
    const ts = nowS() + 60;
    ds.emit('gc', 'NEWS_STATE', news([cpi({ ts })]));
    await vi.advanceTimersByTimeAsync(60_000 + 31 * 60_000);
    ds.emit('gc', 'NEWS_STATE', news([cpi({ ts, actual: '0.4%' })]));
    expect(sent).toEqual([]);
  });

  it('does not hold a second release inside the gap', () => {
    start({ gapS: 300 });
    ds.emit('gc', 'NEWS_STATE', news([cpi(), cpi({ key: 'ppi', name: 'PPI m/m' })]));
    ds.emit('gc', 'NEWS_STATE', news([cpi({ actual: '0.4%' }), cpi({ key: 'ppi', name: 'PPI m/m', actual: '0.1%' })]));
    expect(sent).toHaveLength(2);
  });

  it('raises a heads-up once, when the event comes inside the lead', async () => {
    start({ newsLeadMin: 5 });
    ds.emit('gc', 'NEWS_STATE', news([cpi({ ts: nowS() + 600 })]));
    await vi.advanceTimersByTimeAsync(285_000);
    expect(sent).toEqual([]);
    await vi.advanceTimersByTimeAsync(15_000);
    expect(titles()).toEqual(['USD CPI m/m in 5 min']);
    await vi.advanceTimersByTimeAsync(600_000);
    expect(sent).toHaveLength(1);
  });

  it('raises a heads-up at once for an event already inside the lead', () => {
    start({ newsLeadMin: 5 });
    ds.emit('gc', 'NEWS_STATE', news([cpi({ ts: nowS() + 120 })]));
    expect(titles()).toEqual(['USD CPI m/m in 2 min']);
  });

  it('raises no heads-up with the lead off', async () => {
    start();
    ds.emit('gc', 'NEWS_STATE', news([cpi({ ts: nowS() + 120 })]));
    await vi.advanceTimersByTimeAsync(120_000);
    expect(sent).toEqual([]);
  });

  it('raises a new headline only when headlines are on', () => {
    const h = (key: string, ageS = 0) => ({ key, title: `Headline ${key}`, ts: nowS() - ageS });
    start({ kinds: { newsHeadline: true } });
    ds.emit('gc', 'NEWS_STATE', news([], [h('a', 60)]));
    expect(sent).toEqual([]);
    ds.emit('gc', 'NEWS_STATE', news([], [h('a', 60), h('b')]));
    expect(sent).toEqual([{ title: 'News', body: 'Headline b', route: null }]);
    settings = withNotificationDefaults({ ...settings, kinds: { ...settings.kinds, newsHeadline: false } });
    ds.emit('gc', 'NEWS_STATE', news([], [h('a', 60), h('b'), h('c')]));
    expect(sent).toHaveLength(1);
  });
});

const run = (id: number, over: Record<string, unknown> = {}) => ({
  id,
  frame: '30m',
  status: 'answered',
  trigger: 'scheduled',
  generated_at: nowS() - 600 + id,
  as_of: nowS() - 600,
  close_at: nowS() - 600,
  permission: 'LONG',
  confidence: 'HIGH',
  model: 'm',
  ...over,
});

const outlook = { eventType: 'OUTLOOK', id: 0, frame: '30m', trigger: 'scheduled', status: 'answered' };

function stored(...rows: unknown[]): void {
  ds.setHistoryReply('outlook_runs', { rows });
}

async function nextRun(...rows: unknown[]): Promise<void> {
  stored(...rows);
  ds.emit('gc', 'OUTLOOK', outlook);
  await flush();
}

describe('bias alerts', () => {
  it('reads the stored answer silently, then raises the first one that differs', async () => {
    stored(run(1));
    start();
    await flush();
    expect(sent).toEqual([]);
    await nextRun(run(1), run(2, { permission: 'SHORT' }));
    expect(sent).toHaveLength(1);
    expect(sent[0].title).toBe('GC 30m bias · Shorts only');
    expect(sent[0].body).toContain('Turned from Longs only');
    expect(sent[0].route).toBe('/gc/intel');
  });

  it('raises nothing for a new run that says the same, or for one that did not answer', async () => {
    stored(run(1));
    start();
    await flush();
    await nextRun(run(1), run(2));
    await nextRun(run(1), run(2), run(3, { status: 'failed', permission: null, confidence: null }));
    expect(sent).toEqual([]);
    // The failed run changed nothing, so the next answer is compared with the last one that stands.
    await nextRun(run(1), run(2), run(3, { status: 'failed' }), run(4, { permission: 'NONE' }));
    expect(titles()).toEqual(['GC 30m bias · Stand aside']);
    expect(sent[0].body).toContain('Turned from Longs only');
  });

  it('raises nothing for the first answer a frame ever has', async () => {
    stored();
    start();
    await flush();
    await nextRun(run(1));
    expect(sent).toEqual([]);
    await nextRun(run(1), run(2, { permission: 'SHORT' }));
    expect(sent).toHaveLength(1);
  });

  it('raises a change it finds on a reconnect', async () => {
    stored(run(1));
    start();
    await flush();
    stored(run(1), run(2, { permission: 'SHORT' }));
    const snap = { since: 0, topics: [], lastError: null };
    useConnectionStore.getState().setSnapshot('gc', { ...snap, state: 'disconnected' });
    useConnectionStore.getState().setSnapshot('gc', { ...snap, state: 'connected' });
    await flush();
    expect(titles()).toEqual(['GC 30m bias · Shorts only']);
  });

  it('keeps each frame apart and raises nothing for a frame that is switched off', async () => {
    const h4 = (id: number, permission: string) => run(id, { frame: '4h', permission });
    stored(run(1), h4(11, 'LONG'));
    start({ biasFrames: { '30m': false, '4h': true } });
    await flush();
    await nextRun(run(1), h4(11, 'LONG'), run(2, { permission: 'SHORT' }), h4(12, 'SHORT'));
    expect(titles()).toEqual(['GC 4H bias · Shorts only']);
  });

  it('holds the answer of each product apart', async () => {
    const rows: Record<string, unknown[]> = { gc: [run(1)], es: [run(2, { permission: 'SHORT' })] };
    ds.setHistoryReply('outlook_runs', () => ({ rows: rows[ds.requests.at(-1)?.product ?? 'gc'] }));
    start({}, ['gc', 'es']);
    await flush();
    expect(sent).toEqual([]);

    rows.es = [...rows.es, run(3, { permission: 'NONE' })];
    ds.emit('es', 'OUTLOOK', outlook);
    await flush();
    rows.gc = [...rows.gc, run(4, { permission: 'SHORT' })];
    ds.emit('gc', 'OUTLOOK', outlook);
    await flush();
    expect(titles()).toEqual(['ES 30m bias · Stand aside', 'GC 30m bias · Shorts only']);
    expect(sent[1].body).toContain('Turned from Longs only');
  });

  it('reads again for a run that arrives while a read is in flight', async () => {
    // Paged as the server pages: a request gets only the rows older than the cursor it sends.
    let rows = [run(1)];
    ds.setHistoryReply('outlook_runs', (params: Record<string, unknown> | undefined) => ({
      rows: rows.filter((r) => r.generated_at < Number(params?.before)),
    }));
    start();
    rows = [run(1), run(2, { permission: 'SHORT' })];
    ds.emit('gc', 'OUTLOOK', outlook);
    await flush();
    expect(titles()).toEqual(['GC 30m bias · Shorts only']);
  });

  // The session opens of 2026-10-07 on UTC: Asia at 00:00, London at 07:00.
  const ASIA_OPEN_S = Date.UTC(2026, 9, 7, 0, 0, 0) / 1000;
  const LONDON_OPEN_S = Date.UTC(2026, 9, 7, 7, 0, 0) / 1000;
  const atOpen = (openS: number) => ({ frame: 'session', close_at: openS, as_of: openS - 10 });
  const dayRun = (id: number, permission: string) =>
    run(id, { frame: 'day', trigger: 'on_demand', close_at: null, permission });

  it('raises a session change under the name of the session it opened', async () => {
    stored(run(1, atOpen(ASIA_OPEN_S)));
    start();
    await flush();
    await nextRun(run(1, atOpen(ASIA_OPEN_S)), run(2, { ...atOpen(LONDON_OPEN_S), permission: 'SHORT' }));
    expect(titles()).toEqual(['GC London session bias · Shorts only']);
    expect(sent[0].route).toBe('/gc/intel');
  });

  it('names a session run made on demand by the time it read, not by the open it carries', async () => {
    stored(run(1, atOpen(ASIA_OPEN_S)));
    start();
    await flush();
    const onDemand = { frame: 'session', trigger: 'on_demand', close_at: ASIA_OPEN_S, as_of: nowS() - 600 };
    await nextRun(run(1, atOpen(ASIA_OPEN_S)), run(2, { ...onDemand, permission: 'SHORT' }));
    expect(titles()).toEqual(['GC London session bias · Shorts only']);
  });

  it('raises a change on the day frame', async () => {
    stored(dayRun(1, 'LONG'));
    start();
    await flush();
    await nextRun(dayRun(1, 'LONG'), dayRun(2, 'SHORT'));
    expect(titles()).toEqual(['GC Day bias · Shorts only']);
  });

  it.each(['session', 'day'])('raises nothing on the %s frame while its switch is off', async (frame) => {
    const row = (id: number, permission: string) =>
      frame === 'day' ? dayRun(id, permission) : run(id, { ...atOpen(LONDON_OPEN_S), permission });
    stored(row(1, 'LONG'));
    start({ biasFrames: { [frame]: false } });
    await flush();
    await nextRun(row(1, 'LONG'), row(2, 'SHORT'));
    expect(sent).toEqual([]);
  });

  it('reads no stored answers for a product whose bias alerts are off', async () => {
    const reads = () => ds.requests.filter((r) => r.action === 'get_history').map((r) => r.product);
    start({ products: { gc: true, es: false, nq: true } }, ['gc', 'es']);
    await flush();
    expect(new Set(reads())).toEqual(new Set(['gc']));
  });

  it('reads no stored answers while every frame is switched off', async () => {
    stored(run(1));
    start({ biasFrames: { '30m': false, '4h': false, session: false, day: false } });
    await flush();
    expect(ds.requests.filter((r) => r.action === 'get_history')).toEqual([]);
  });
});

describe('the tag an alert carries', () => {
  it('is the same for one event in two pages, and differs from one event to the next', async () => {
    stored(run(1));
    start({ newsLeadMin: 5, kinds: { absorption: true, newsHeadline: true } });
    // A second page on the same streams, the way a second tab is.
    const twin: string[] = [];
    const other = new NotifierEngine({
      ds,
      products: ['gc'],
      settings: () => settings,
      send: (_alert, tag) => twin.push(tag),
      decimals: () => 1,
      focused: () => false,
    });
    other.start();
    await flush();

    ds.emit('gc', 'LARGE_TRADE', trade('T1'));
    ds.emit('gc', 'LARGE_TRADE', trade('T2'));
    ds.emit('gc', 'ABSORPTION', absorption());
    await nextRun(run(1), run(2, { permission: 'SHORT' }));
    await nextRun(run(1), run(2, { permission: 'SHORT' }), run(3));
    const ts = nowS() + 120;
    ds.emit('gc', 'NEWS_STATE', news([cpi({ ts })]));
    await vi.advanceTimersByTimeAsync(180_000);
    ds.emit('gc', 'NEWS_STATE', news([cpi({ ts, actual: '0.4%' })], [{ key: 'h', title: 'Fed holds', ts: nowS() }]));
    other.stop();

    expect(titles()).toEqual([
      'GC · Large buy 120 @ 4012.3',
      'GC · Large buy 120 @ 4012.3',
      'GC · Absorption, sell side @ 4012.3',
      'GC 30m bias · Shorts only',
      'GC 30m bias · Longs only',
      'USD CPI m/m in 2 min',
      'USD CPI m/m: 0.4%',
      'News',
    ]);
    expect(tags.every((tag) => typeof tag === 'string' && tag.length > 0)).toBe(true);
    expect(new Set(tags).size).toBe(tags.length);
    expect(twin).toEqual(tags);
  });
});
