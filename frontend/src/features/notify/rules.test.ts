import { describe, expect, it } from 'vitest';
import { withNotificationDefaults, type NotificationSettings } from '../../store/notifications';
import { normalizeTapeEvent, type TapeKind } from '../orderflow/tapeEvent';
import {
  biasAlert,
  headlineAlert,
  impactPasses,
  leadAlert,
  notifyTopics,
  parseNewsState,
  releaseAlert,
  tapeAlert,
  type NewsEvent,
  type TapeNotifyKind,
} from './rules';

const ALL_KINDS = {
  bias: true,
  newsRelease: true,
  newsHeadline: true,
  largeTrade: true,
  absorption: true,
  sweep: true,
  reaction: true,
  stackPull: true,
};

function on(patch: Record<string, unknown> = {}): NotificationSettings {
  return withNotificationDefaults({ enabled: true, ...patch });
}

const WIRE: Record<TapeNotifyKind, TapeKind> = {
  largeTrade: 'LARGE_TRADE',
  absorption: 'ABSORPTION',
  sweep: 'SWEEP',
  reaction: 'LEVEL_REACTION',
  stackPull: 'LIQUIDITY_MARKER',
};

function tape(
  kind: TapeNotifyKind,
  raw: Record<string, unknown>,
  settings: NotificationSettings = on({ kinds: ALL_KINDS }),
  // `null` is a product with no decimals yet. Not `undefined`: that takes the default.
  decimals: number | null = 1,
) {
  const ev = normalizeTapeEvent(WIRE[kind], raw);
  if (ev === null) throw new Error(`the ${kind} fixture did not normalize`);
  return tapeAlert(kind, 'gc', ev, raw, settings, decimals ?? undefined);
}

const TRADE = { ts: 100, trade_id: 'T1', price: 4012.3, volume: 120, side: 'BUY', threshold: 50 };

// 2026-10-07 08:30 in New York, which is 12:30 UTC while daylight time holds.
const NY_0830 = Date.UTC(2026, 9, 7, 12, 30) / 1000;

const CPI: NewsEvent = {
  key: 'cpi',
  ts: NY_0830,
  name: 'CPI m/m',
  country: 'USD',
  actual: '0.4%',
  forecast: '0.3%',
  previous: '0.2%',
  impact: 3,
};

describe('the topics a notification setting asks for', () => {
  it('asks for nothing while notifications are off', () => {
    expect(notifyTopics(withNotificationDefaults({ kinds: ALL_KINDS }), 'gc')).toEqual([]);
  });

  it('asks for the default kinds and no other', () => {
    const topics = notifyTopics(on(), 'gc');
    expect([...topics].sort()).toEqual(['LARGE_TRADE', 'NEWS_STATE', 'OUTLOOK']);
  });

  it('maps each order-flow kind to its own stream', () => {
    const none = Object.fromEntries(Object.keys(ALL_KINDS).map((k) => [k, false]));
    const only = (kind: string) =>
      notifyTopics(on({ kinds: { ...none, [kind]: true }, newsLeadMin: 0 }), 'gc');
    expect(only('largeTrade')).toEqual(['LARGE_TRADE']);
    expect(only('absorption')).toEqual(['ABSORPTION']);
    expect(only('sweep')).toEqual(['SWEEP']);
    expect(only('reaction')).toEqual(['LEVEL_REACTION']);
    expect(only('stackPull')).toEqual(['LIQUIDITY_MARKER']);
    expect(only('bias')).toEqual(['OUTLOOK']);
    expect(only('newsHeadline')).toEqual(['NEWS_STATE']);
  });

  it('keeps the news stream for a heads-up alone, and drops it with every news setting off', () => {
    const noNews = { ...ALL_KINDS, newsRelease: false, newsHeadline: false };
    expect(notifyTopics(on({ kinds: noNews, newsLeadMin: 5 }), 'gc')).toContain('NEWS_STATE');
    expect(notifyTopics(on({ kinds: noNews, newsLeadMin: 0 }), 'gc')).not.toContain('NEWS_STATE');
  });

  it('asks for no bias stream while every frame is switched off', () => {
    const frames = (on30m: boolean) => ({ '30m': on30m, '4h': false, session: false, day: false });
    const only = (biasFrames: Record<string, boolean>) =>
      notifyTopics(on({ kinds: { ...ALL_KINDS, largeTrade: false }, newsLeadMin: 0, biasFrames }), 'gc');
    expect(only(frames(false))).not.toContain('OUTLOOK');
    // The control: one frame on is enough to ask for it.
    expect(only(frames(true))).toContain('OUTLOOK');
  });

  it('leaves a switched-off product with the news stream only', () => {
    const settings = on({ kinds: ALL_KINDS, products: { gc: true, es: false, nq: true } });
    expect(notifyTopics(settings, 'es')).toEqual(['NEWS_STATE']);
    // The control: the same settings still ask for the product streams elsewhere.
    expect(notifyTopics(settings, 'gc')).toContain('LARGE_TRADE');
  });
});

describe('an order-flow alert', () => {
  it('words a large trade with its side, size, price and the flag it crossed', () => {
    expect(tape('largeTrade', TRADE)).toEqual({
      title: 'GC · Large buy 120 @ 4012.3',
      body: 'Flagged at 50 or more',
      route: '/gc/chart',
    });
    expect(tape('largeTrade', { ...TRADE, side: 'SELL' })?.title).toBe('GC · Large sell 120 @ 4012.3');
  });

  it('drops a large trade under the minimum size and keeps one at it', () => {
    const min = (n: number) => on({ kinds: ALL_KINDS, largeTradeMin: { gc: n, es: 0, nq: 0 } });
    expect(tape('largeTrade', TRADE, min(121))).toBeNull();
    expect(tape('largeTrade', TRADE, min(120))).not.toBeNull();
  });

  it('words an absorption and a sweep with the side that was hit', () => {
    const raw = { timestamp: 100, price_level: 4012.3, side: 'SELL', volume: 1200, price_impact: 0.25 };
    expect(tape('absorption', raw)).toEqual({
      title: 'GC · Absorption, sell side @ 4012.3',
      body: '1,200 contracts · impact 0.25',
      route: '/gc/chart',
    });
    expect(tape('sweep', { ...raw, side: 'BUY' })?.title).toBe('GC · Sweep, buy side @ 4012.3');
  });

  it('raises a level reaction only when the level held or broke', () => {
    const raw = { ts: 100, level_price: 4010, state: 'S1_CONFIRMED', prev_state: 'TESTING', kind: 'support', tier: 'A' };
    expect(tape('reaction', raw)).toEqual({
      title: 'GC · Level held @ 4010.0',
      body: 'Support, tier A',
      route: '/gc/chart',
    });
    expect(tape('reaction', { ...raw, state: 'S2_CONFIRMED' })?.title).toBe('GC · Level broken @ 4010.0');
    expect(tape('reaction', { ...raw, state: 'TESTING' })).toBeNull();
  });

  it('raises stacking and pulling only at a key level', () => {
    const raw = { timestamp: 100, price_level: 4010, event_type: 'STACKING', volume_delta: 500, at_key_level: true };
    expect(tape('stackPull', raw)).toEqual({
      title: 'GC · Stacking at a key level @ 4010.0',
      body: '+500 contracts',
      route: '/gc/chart',
    });
    expect(tape('stackPull', { ...raw, event_type: 'PULLING', volume_delta: -500 })?.title).toBe(
      'GC · Pulling at a key level @ 4010.0',
    );
    expect(tape('stackPull', { ...raw, at_key_level: false })).toBeNull();
  });

  it('prints the price as it arrived while the product has no decimals yet', () => {
    const settings = on({ kinds: ALL_KINDS });
    expect(tape('largeTrade', { ...TRADE, price: 4010 }, settings, null)?.title).toBe(
      'GC · Large buy 120 @ 4010',
    );
  });
});

describe('a news alert', () => {
  it('reads the snapshot, drops a row with no key or time, and reads a blank print as none', () => {
    const parsed = parseNewsState({
      events: [
        { key: 'cpi', ts: 10, name: 'CPI m/m', country: 'USD', actual: '', forecast: '0.3%', previous: null, impact: 2 },
        { key: 'no-time', name: 'x' },
        { ts: 11, name: 'no key' },
      ],
      headlines: [{ key: 'h1', ts: 12, title: 'Fed holds' }, { key: 'h2' }],
    });
    expect(parsed.events).toEqual([
      { key: 'cpi', ts: 10, name: 'CPI m/m', country: 'USD', actual: null, forecast: '0.3%', previous: null, impact: 2 },
    ]);
    expect(parsed.headlines).toEqual([{ key: 'h1', ts: 12, title: 'Fed holds' }]);
    expect(parseNewsState(null)).toEqual({ events: [], headlines: [] });
  });

  it('leads a release with the print and follows with what was expected', () => {
    expect(releaseAlert(CPI)).toEqual({
      title: 'USD CPI m/m: 0.4%',
      body: 'Forecast 0.3% · Previous 0.2%',
      route: null,
    });
    expect(releaseAlert({ ...CPI, country: null, forecast: null })).toEqual({
      title: 'CPI m/m: 0.4%',
      body: 'Previous 0.2%',
      route: null,
    });
  });

  it('words a heads-up with the minutes left and the New York time', () => {
    expect(leadAlert({ ...CPI, actual: null }, 5)).toEqual({
      title: 'USD CPI m/m in 5 min',
      body: '08:30 NY · Forecast 0.3% · Previous 0.2%',
      route: null,
    });
  });

  it('carries a headline as the body', () => {
    expect(headlineAlert({ key: 'h1', ts: 12, title: 'Fed holds' })).toEqual({
      title: 'News',
      body: 'Fed holds',
      route: null,
    });
  });

  it('passes a high event always and a medium one only when asked', () => {
    expect(impactPasses(3, 'high')).toBe(true);
    expect(impactPasses(null, 'high')).toBe(true);
    expect(impactPasses(2, 'high')).toBe(false);
    expect(impactPasses(2, 'medium')).toBe(true);
    expect(impactPasses(1, 'medium')).toBe(false);
  });
});

describe('a bias alert', () => {
  // 2026-10-07 09:30 in New York.
  const asOf = NY_0830 + 3600;

  // The London session opens at 07:00 UTC and the New York session at 13:00 UTC.
  const inLondon = Date.UTC(2026, 9, 7, 7, 0) / 1000;

  it('leads with the frame and the new verdict, and says what it turned from', () => {
    expect(biasAlert('gc', '30m', 'LONG', 'SHORT', asOf, 'HIGH', inLondon)).toEqual({
      title: 'GC 30m bias · Longs only',
      body: 'Turned from Shorts only · 09:30 NY · HIGH confidence',
      route: '/gc/intel',
    });
  });

  it('spells the four-hour frame and a stand-aside the way the page does', () => {
    expect(biasAlert('es', '4h', 'NONE', 'LONG', asOf, null, inLondon)).toEqual({
      title: 'ES 4H bias · Stand aside',
      body: 'Turned from Longs only · 09:30 NY',
      route: '/es/intel',
    });
  });

  it('names the session of a session change, from the instant it is handed', () => {
    expect(biasAlert('gc', 'session', 'SHORT', 'LONG', asOf, 'HIGH', inLondon)).toEqual({
      title: 'GC London session bias · Shorts only',
      body: 'Turned from Longs only · 09:30 NY · HIGH confidence',
      route: '/gc/intel',
    });
    expect(biasAlert('gc', 'session', 'SHORT', 'LONG', asOf, 'HIGH', inLondon + 6 * 3600).title).toBe(
      'GC New York session bias · Shorts only',
    );
  });

  it('reads a day change as the day', () => {
    expect(biasAlert('nq', 'day', 'LONG', 'NONE', asOf, null, inLondon).title).toBe('NQ Day bias · Longs only');
  });
});
