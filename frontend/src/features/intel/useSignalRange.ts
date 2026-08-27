/**
 * useSignalRange — the RANGE data plane for the Intel SignalBoard.
 *
 * LIVE issues no requests at all: the board reads the shared `useSignalStore` as before. RANGE
 * walks `list_signal_sessions` -> `list_signals` -> `get_signal` into LOCAL state, because that
 * store also feeds the chart's P4b pin overlay and must not carry history.
 *
 * Sessions are selected on their `latest` timestamp, NEVER by parsing a date out of the session
 * key: the key is `DDMMYY`+killzone on the real backend but `GC0001NY` in the mock, so a key
 * parser drops the current session silently. Coarse by session, then exact by card timestamp.
 */

import { useEffect, useState } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import { isArray, isObject, str } from '../../lib/guard';
import { onEachConnect } from '../../services/datasource/connectionGate';
import type { TimeContext } from '../../components/RangePicker';
import type { ProductId } from '../../products/registry';
import type { SignalCard } from '../../store/signals';
import { parseSignalCard, toEpoch } from './signalCard';
import { belongsToProduct } from './useSignalFeed';

/** Bounds the `get_signal` fan-out: `list_signals` returns no entry/stop/targets, so a card
 *  costs one round trip. Older cards past the cap are dropped and reported as truncated. */
export const RANGE_CARD_CAP = 120;

/** The sessions query is unbounded server-side (it groups every row, then slices), so a high
 *  limit costs nothing extra and covers the 3M preset at four killzones a day. */
const SESSION_LIMIT = 400;
const PER_SESSION_LIMIT = 200;
const SESSION_FANOUT = 8;
const CARD_FANOUT = 20;

/** `latest` is a session's NEWEST signal, so `latest < start` excludes it outright. On the upper
 *  side a session can straddle `end`, so allow one killzone span (8h max, hello.py SESSIONS). */
const SESSION_SPAN_S = 8 * 3600;

export interface SignalRangeResult {
  cards: readonly SignalCard[];
  status: 'idle' | 'loading' | 'done' | 'error';
  /** More cards fell in range than `RANGE_CARD_CAP`; the newest were kept. */
  truncated: boolean;
  sessionsInRange: number;
  /** `latest` of the oldest session the server knows about, for the honest depth note. */
  oldestAvailableMs: number | null;
}

export const EMPTY_RANGE: SignalRangeResult = {
  cards: [],
  status: 'idle',
  truncated: false,
  sessionsInRange: 0,
  oldestAvailableMs: null,
};

interface SessionEntry {
  session: string;
  latestS: number;
}

interface SummaryRef {
  code: string;
  ts: number;
}

/** Run `fn` over `items` a chunk at a time, so a 120-card fan-out is not 120 concurrent frames. */
async function inChunks<T, R>(items: readonly T[], size: number, fn: (item: T) => Promise<R>): Promise<R[]> {
  const out: R[] = [];
  for (let i = 0; i < items.length; i += size) {
    out.push(...(await Promise.all(items.slice(i, i + size).map(fn))));
  }
  return out;
}

function parseSessions(reply: unknown): SessionEntry[] {
  if (!isArray(reply)) return [];
  const out: SessionEntry[] = [];
  for (const raw of reply) {
    if (!isObject(raw)) continue;
    const session = str(raw.session);
    const latestS = toEpoch(raw.latest);
    if (session === null || latestS === null) continue;
    out.push({ session, latestS });
  }
  return out;
}

/** `normalize_signal_summary` rows -> the code + epoch pair the fan-out needs. `signal_code` is
 *  what `get_signal` takes; `timestamp` arrives ISO, so it goes through `toEpoch`. */
function parseSummaries(reply: unknown): SummaryRef[] {
  if (!isArray(reply)) return [];
  const out: SummaryRef[] = [];
  for (const raw of reply) {
    if (!isObject(raw)) continue;
    const codeRaw = raw.signal_code ?? raw.signal_id;
    const ts = toEpoch(raw.timestamp);
    if (codeRaw === undefined || codeRaw === null || ts === null) continue;
    out.push({ code: String(codeRaw), ts });
  }
  return out;
}

export function useSignalRange(
  product: ProductId,
  instrument: string | null,
  ctx: TimeContext,
): SignalRangeResult {
  const ds = useDataSource();
  const [result, setResult] = useState<SignalRangeResult>(EMPTY_RANGE);

  // Depend on the epoch bounds rather than on `ctx`: RangePicker hands back a fresh object each
  // change, which would re-run the whole load on every unrelated re-render.
  const startMs = ctx.mode === 'RANGE' ? ctx.start.getTime() : null;
  const endMs = ctx.mode === 'RANGE' ? ctx.end.getTime() : null;

  useEffect(() => {
    if (startMs === null || endMs === null) {
      setResult(EMPTY_RANGE);
      return;
    }
    const startS = Math.floor(startMs / 1000);
    const endS = Math.floor(endMs / 1000);
    let aborted = false;

    const run = async () => {
      setResult({ ...EMPTY_RANGE, status: 'loading' });
      try {
        const reply = await ds.request(product, 'list_signal_sessions', { limit: SESSION_LIMIT });
        if (aborted) return;
        const sessions = parseSessions(reply);
        const oldestAvailableMs =
          sessions.length > 0 ? Math.min(...sessions.map((s) => s.latestS)) * 1000 : null;
        const inRange = sessions.filter(
          (s) => s.latestS >= startS && s.latestS <= endS + SESSION_SPAN_S,
        );

        const pages = await inChunks(inRange, SESSION_FANOUT, (s) =>
          ds
            .request(product, 'list_signals', { session: s.session, limit: PER_SESSION_LIMIT })
            .then(parseSummaries)
            .catch(() => [] as SummaryRef[]),
        );
        if (aborted) return;
        const refs = pages
          .flat()
          .filter((r) => r.ts >= startS && r.ts <= endS)
          .sort((a, b) => b.ts - a.ts);
        // A full page means the per-session limit bound the result, not the range: say so rather
        // than presenting a silently short list as complete.
        const truncated = refs.length > RANGE_CARD_CAP || pages.some((p) => p.length >= PER_SESSION_LIMIT);

        const fulls = await inChunks(refs.slice(0, RANGE_CARD_CAP), CARD_FANOUT, (r) =>
          ds.request(product, 'get_signal', { code: r.code }).catch(() => null),
        );
        if (aborted) return;
        const cards: SignalCard[] = [];
        for (const f of fulls) {
          const card = parseSignalCard(f);
          if (card && belongsToProduct(card.instrument, instrument)) cards.push(card);
        }
        cards.sort((a, b) => (b.timestamp ?? 0) - (a.timestamp ?? 0));
        setResult({
          cards,
          status: 'done',
          truncated,
          sessionsInRange: inRange.length,
          oldestAvailableMs,
        });
      } catch {
        if (!aborted) setResult({ ...EMPTY_RANGE, status: 'error' });
      }
    };

    const stopGate = onEachConnect(ds, product, () => void run());
    return () => {
      aborted = true;
      stopGate();
    };
  }, [ds, product, instrument, startMs, endMs]);

  return result;
}
