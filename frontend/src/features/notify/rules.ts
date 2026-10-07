/**
 * What a notification says and which streams it needs. Pure: no clock, no store,
 * no data source, so every sentence a trader reads on a toast is testable alone.
 */

import { finiteNumber, isArray, isObject, str } from '../../lib/guard';
import { fmtDeltaFull, fmtPrice } from '../../products/format';
import type { ProductId } from '../../products/registry';
import {
  NOTIFY_FRAMES,
  type NewsImpact,
  type NotificationSettings,
  type NotifyFrame,
} from '../../store/notifications';
import type { ContractEventType } from '../../types/events';
import { nyHm, sessionNameAt } from '../intel/intelTime';
import type { OutlookRunLean } from '../intel/outlook/outlookRun';
import { PERMISSION_HEADS, frameLabel, sessionTitle } from '../intel/wording';
import type { TapeEvent, TapeKind } from '../orderflow/tapeEvent';

export interface Alert {
  title: string;
  body: string;
  /** the page a click opens; `null` for news, which belongs to no page. */
  route: string | null;
}

export const TAPE_NOTIFY_KINDS = ['largeTrade', 'absorption', 'sweep', 'reaction', 'stackPull'] as const;
export type TapeNotifyKind = (typeof TAPE_NOTIFY_KINDS)[number];

/** The stream each order-flow kind is read from. */
export const TAPE_WIRE: Readonly<Record<TapeNotifyKind, TapeKind>> = {
  largeTrade: 'LARGE_TRADE',
  absorption: 'ABSORPTION',
  sweep: 'SWEEP',
  reaction: 'LEVEL_REACTION',
  stackPull: 'LIQUIDITY_MARKER',
};

/** Whether a product's stored bias answers are worth reading at all. */
export function wantsBias(settings: NotificationSettings, product: ProductId): boolean {
  return (
    settings.kinds.bias && settings.products[product] && NOTIFY_FRAMES.some((f) => settings.biasFrames[f])
  );
}

function wantsNews(settings: NotificationSettings): boolean {
  return settings.kinds.newsRelease || settings.kinds.newsHeadline || settings.newsLeadMin > 0;
}

/**
 * The topics the notifier adds to one product's connection. News rides every
 * connection whatever the product switch says, because it is no product's event.
 */
export function notifyTopics(settings: NotificationSettings, product: ProductId): readonly ContractEventType[] {
  if (!settings.enabled) return [];
  const topics: ContractEventType[] = [];
  if (settings.products[product]) {
    for (const kind of TAPE_NOTIFY_KINDS) if (settings.kinds[kind]) topics.push(TAPE_WIRE[kind]);
    if (wantsBias(settings, product)) topics.push('OUTLOOK');
  }
  if (wantsNews(settings)) topics.push('NEWS_STATE');
  return topics;
}

function sideWord(side: string | null): 'buy' | 'sell' | null {
  if (side === null) return null;
  if (/buy/i.test(side)) return 'buy';
  if (/sell/i.test(side)) return 'sell';
  return null;
}

function count(v: number): string {
  return Math.round(v).toLocaleString('en-US');
}

/** ` @ 4012.3`, at the product's decimals once HELLO has supplied them. */
function at(px: number | null, decimals: number | undefined): string {
  if (px === null) return '';
  return ` @ ${decimals === undefined ? String(px) : fmtPrice(px, decimals)}`;
}

function capitalised(word: string): string {
  return word.charAt(0).toUpperCase() + word.slice(1).toLowerCase();
}

function parts(...items: (string | null)[]): string {
  return items.filter((p): p is string => p !== null).join(' · ');
}

/** One order-flow event as an alert, or `null` when it is not worth an interruption. */
export function tapeAlert(
  kind: TapeNotifyKind,
  product: ProductId,
  ev: TapeEvent,
  raw: Record<string, unknown>,
  settings: NotificationSettings,
  decimals: number | undefined,
): Alert | null {
  const head = `${product.toUpperCase()} · `;
  const route = `/${product}/chart`;
  const price = at(ev.px, decimals);
  const side = sideWord(ev.side);

  if (kind === 'largeTrade') {
    if ((ev.size ?? 0) < settings.largeTradeMin[product]) return null;
    const size = ev.size === null ? '' : ` ${count(ev.size)}`;
    const threshold = finiteNumber(raw.threshold);
    return {
      title: `${head}Large ${side ?? 'trade'}${size}${price}`,
      body: threshold === null ? '' : `Flagged at ${count(threshold)} or more`,
      route,
    };
  }

  if (kind === 'absorption' || kind === 'sweep') {
    const name = kind === 'absorption' ? 'Absorption' : 'Sweep';
    const impact = finiteNumber(raw.price_impact);
    return {
      title: `${head}${name}${side === null ? '' : `, ${side} side`}${price}`,
      body: parts(
        ev.size === null ? null : `${count(ev.size)} contracts`,
        impact === null ? null : `impact ${impact.toFixed(2)}`,
      ),
      route,
    };
  }

  if (kind === 'reaction') {
    if (ev.terminal === null) return null;
    const level = str(raw.kind);
    const tier = str(raw.tier);
    return {
      title: `${head}Level ${ev.terminal === 'HELD' ? 'held' : 'broken'}${price}`,
      body: [level === null ? null : capitalised(level), tier === null ? null : `tier ${tier}`]
        .filter((p): p is string => p !== null)
        .join(', '),
      route,
    };
  }

  // Stacking and pulling fire constantly away from price; only a key level is news.
  if (raw.at_key_level !== true) return null;
  if (ev.badgeLabel !== 'STACKING' && ev.badgeLabel !== 'PULLING') return null;
  const delta = finiteNumber(raw.volume_delta);
  return {
    title: `${head}${capitalised(ev.badgeLabel)} at a key level${price}`,
    body: delta === null ? '' : `${fmtDeltaFull(delta)} contracts`,
    route,
  };
}

export interface NewsEvent {
  key: string;
  /** scheduled time, epoch seconds. */
  ts: number;
  name: string;
  country: string | null;
  actual: string | null;
  forecast: string | null;
  previous: string | null;
  /** 3 High, 2 Medium; `null` when the row carries no level. */
  impact: number | null;
}

export interface NewsHeadline {
  key: string;
  ts: number;
  title: string;
}

/** Non-blank text or null: a blank `actual` is a print nobody recorded yet. */
function filled(v: unknown): string | null {
  const s = str(v);
  return s !== null && s.length > 0 ? s : null;
}

/** A NEWS_STATE frame as the notifier reads it; a row with no key or time is dropped. */
export function parseNewsState(raw: unknown): { events: NewsEvent[]; headlines: NewsHeadline[] } {
  const events: NewsEvent[] = [];
  const headlines: NewsHeadline[] = [];
  if (!isObject(raw)) return { events, headlines };
  if (isArray(raw.events)) {
    for (const row of raw.events) {
      if (!isObject(row)) continue;
      const key = filled(row.key);
      const ts = finiteNumber(row.ts);
      if (key === null || ts === null) continue;
      events.push({
        key,
        ts,
        name: filled(row.name) ?? key,
        country: filled(row.country),
        actual: filled(row.actual),
        forecast: filled(row.forecast),
        previous: filled(row.previous),
        impact: finiteNumber(row.impact),
      });
    }
  }
  if (isArray(raw.headlines)) {
    for (const row of raw.headlines) {
      if (!isObject(row)) continue;
      const key = filled(row.key);
      const ts = finiteNumber(row.ts);
      const title = filled(row.title);
      if (key === null || ts === null || title === null) continue;
      headlines.push({ key, ts, title });
    }
  }
  return { events, headlines };
}

function eventName(e: NewsEvent): string {
  return e.country === null ? e.name : `${e.country} ${e.name}`;
}

function expected(e: NewsEvent): (string | null)[] {
  return [
    e.forecast === null ? null : `Forecast ${e.forecast}`,
    e.previous === null ? null : `Previous ${e.previous}`,
  ];
}

export function releaseAlert(e: NewsEvent): Alert {
  return { title: `${eventName(e)}: ${e.actual ?? ''}`, body: parts(...expected(e)), route: null };
}

export function leadAlert(e: NewsEvent, minutes: number): Alert {
  return {
    title: `${eventName(e)} in ${minutes} min`,
    body: parts(`${nyHm(e.ts)} NY`, ...expected(e)),
    route: null,
  };
}

export function headlineAlert(h: NewsHeadline): Alert {
  return { title: 'News', body: h.title, route: null };
}

/** A row with no level reads as High, the way the chart draws it. */
export function impactPasses(impact: number | null, level: NewsImpact): boolean {
  if (impact === null) return true;
  return impact >= (level === 'high' ? 3 : 2);
}

export type BiasPermission = NonNullable<OutlookRunLean['permission']>;

/** `sessionAtS` is an instant inside the session a session answer is about; other frames ignore it. */
export function biasAlert(
  product: ProductId,
  frame: NotifyFrame,
  permission: BiasPermission,
  from: BiasPermission,
  asOfS: number,
  confidence: OutlookRunLean['confidence'],
  sessionAtS: number,
): Alert {
  const head = frame === 'session' ? sessionTitle(sessionNameAt(sessionAtS)) : frameLabel(frame);
  return {
    title: `${product.toUpperCase()} ${head} bias · ${PERMISSION_HEADS[permission]}`,
    body: parts(
      `Turned from ${PERMISSION_HEADS[from]}`,
      `${nyHm(asOfS)} NY`,
      confidence === null ? null : `${confidence} confidence`,
    ),
    route: `/${product}/intel`,
  };
}
