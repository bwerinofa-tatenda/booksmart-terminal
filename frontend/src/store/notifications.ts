/**
 * Notification settings, persisted (`bs.notifications.v1`) and mirrored into the
 * server `ui.v1` blob by `settingsSync`, all but the master switch.
 *
 * Off by default: a notification is an interruption the trader asks for, on the
 * device they ask on (D643). Every field is coerced on the way in, because the same
 * value arrives from localStorage and from the server blob, and junk in either must
 * not reach the notifier.
 */

import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { isObject } from '../lib/guard';
import { PRODUCTS, type ProductId } from '../products/registry';

const NOTIFY_KINDS = [
  'bias',
  'newsRelease',
  'newsHeadline',
  'largeTrade',
  'absorption',
  'sweep',
  'reaction',
  'stackPull',
] as const;
export type NotifyKind = (typeof NOTIFY_KINDS)[number];

export const NOTIFY_FRAMES = ['30m', '4h', 'session', 'day'] as const;
export type NotifyFrame = (typeof NOTIFY_FRAMES)[number];

const NEWS_IMPACTS = ['high', 'medium'] as const;
export type NewsImpact = (typeof NEWS_IMPACTS)[number];

const NEWS_LEADS = [0, 1, 5, 15] as const;
export type NewsLeadMin = (typeof NEWS_LEADS)[number];

const GAPS = [0, 15, 60, 300] as const;
export type GapS = (typeof GAPS)[number];

const FOCUS_MODES = ['always', 'background'] as const;
export type FocusMode = (typeof FOCUS_MODES)[number];

export interface NotificationSettings {
  enabled: boolean;
  products: Record<ProductId, boolean>;
  kinds: Record<NotifyKind, boolean>;
  biasFrames: Record<NotifyFrame, boolean>;
  newsImpact: NewsImpact;
  /** minutes of warning before a scheduled release; `0` = no heads-up. */
  newsLeadMin: NewsLeadMin;
  /** per-product minimum contracts for a large-trade alert; `0` = no minimum. */
  largeTradeMin: Record<ProductId, number>;
  /** seconds between two alerts of one kind for one product; `0` = no gap. */
  gapS: GapS;
  sound: boolean;
  focusMode: FocusMode;
}

/** What travels in the server blob: every choice but the master switch. */
export type SharedNotificationSettings = Omit<NotificationSettings, 'enabled'>;

export function sharedNotifications(s: NotificationSettings): SharedNotificationSettings {
  return {
    products: s.products,
    kinds: s.kinds,
    biasFrames: s.biasFrames,
    newsImpact: s.newsImpact,
    newsLeadMin: s.newsLeadMin,
    largeTradeMin: s.largeTradeMin,
    gapS: s.gapS,
    sound: s.sound,
    focusMode: s.focusMode,
  };
}

/** Whether two values differ in what travels. By reference: `set` keeps an untouched field's own. */
export function sharedNotificationsDiffer(a: NotificationSettings, b: NotificationSettings): boolean {
  const x = sharedNotifications(a);
  const y = sharedNotifications(b);
  return (Object.keys(x) as (keyof SharedNotificationSettings)[]).some((k) => x[k] !== y[k]);
}

function perProduct<T>(value: T): Record<ProductId, T> {
  const out = {} as Record<ProductId, T>;
  for (const p of PRODUCTS) out[p.id] = value;
  return out;
}

export const NOTIFICATION_DEFAULTS: NotificationSettings = {
  enabled: false,
  products: perProduct(true),
  kinds: {
    bias: true,
    newsRelease: true,
    newsHeadline: false,
    largeTrade: true,
    absorption: false,
    sweep: false,
    reaction: false,
    stackPull: false,
  },
  biasFrames: { '30m': true, '4h': true, session: true, day: true },
  newsImpact: 'high',
  newsLeadMin: 5,
  largeTradeMin: perProduct(0),
  gapS: 15,
  sound: true,
  focusMode: 'always',
};

/** One switch per known key: a boolean is kept, anything else takes the default. */
function switches<K extends string>(
  keys: readonly K[],
  raw: unknown,
  fallback: Record<K, boolean>,
): Record<K, boolean> {
  const src = isObject(raw) ? raw : {};
  const out = {} as Record<K, boolean>;
  for (const k of keys) {
    const v = src[k];
    out[k] = typeof v === 'boolean' ? v : fallback[k];
  }
  return out;
}

function oneOf<T>(allowed: readonly T[], raw: unknown, fallback: T): T {
  return allowed.includes(raw as T) ? (raw as T) : fallback;
}

/** A stored or server-supplied value as valid settings; always a fresh copy. */
export function withNotificationDefaults(partial?: unknown): NotificationSettings {
  const d = NOTIFICATION_DEFAULTS;
  const src = isObject(partial) ? partial : {};
  const ids = PRODUCTS.map((p) => p.id);
  const rawMin = isObject(src.largeTradeMin) ? src.largeTradeMin : {};
  const largeTradeMin = {} as Record<ProductId, number>;
  for (const id of ids) {
    const v = rawMin[id];
    largeTradeMin[id] = typeof v === 'number' && Number.isFinite(v) && v >= 0 ? v : d.largeTradeMin[id];
  }
  return {
    enabled: typeof src.enabled === 'boolean' ? src.enabled : d.enabled,
    products: switches(ids, src.products, d.products),
    kinds: switches(NOTIFY_KINDS, src.kinds, d.kinds),
    biasFrames: switches(NOTIFY_FRAMES, src.biasFrames, d.biasFrames),
    newsImpact: oneOf(NEWS_IMPACTS, src.newsImpact, d.newsImpact),
    newsLeadMin: oneOf(NEWS_LEADS, src.newsLeadMin, d.newsLeadMin),
    largeTradeMin,
    gapS: oneOf(GAPS, src.gapS, d.gapS),
    sound: typeof src.sound === 'boolean' ? src.sound : d.sound,
    focusMode: oneOf(FOCUS_MODES, src.focusMode, d.focusMode),
  };
}

export interface NotificationsState {
  settings: NotificationSettings;
  set: (patch: Partial<NotificationSettings>) => void;
}

export const useNotificationsStore = create<NotificationsState>()(
  persist(
    (set) => ({
      settings: withNotificationDefaults(undefined),
      set: (patch) => set((s) => ({ settings: { ...s.settings, ...patch } })),
    }),
    {
      name: 'bs.notifications.v1',
      version: 1,
      // Coerced on every hydrate, not only across a version change.
      merge: (persisted, current) => ({
        ...current,
        settings: withNotificationDefaults(isObject(persisted) ? persisted.settings : undefined),
      }),
    },
  ),
);
