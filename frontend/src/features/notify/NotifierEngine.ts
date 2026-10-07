/**
 * Turns the live streams into alerts, for every product at once and on every route.
 *
 * One engine is one run: `start()` once, `stop()` once. Settings are read through a
 * getter at each event, so a switch applies to the next event without a restart.
 * Three paths, each with its own rule for what is new: order flow (stale, seen, gap),
 * news (a baseline snapshot, then prints and headlines), bias (the last answer that
 * stands, per product and frame).
 */

import { isObject } from '../../lib/guard';
import type { ProductId } from '../../products/registry';
import { onEachConnect } from '../../services/datasource/connectionGate';
import type { DataSource } from '../../services/datasource/DataSource';
import type { NotificationSettings, NotifyFrame } from '../../store/notifications';
import { normalizeLeanRun, type OutlookRunLean } from '../intel/outlook/outlookRun';
import { pageRange } from '../intel/specialists/pageRange';
import { normalizeTapeEvent } from '../orderflow/tapeEvent';
import {
  TAPE_NOTIFY_KINDS,
  TAPE_WIRE,
  biasAlert,
  headlineAlert,
  impactPasses,
  leadAlert,
  parseNewsState,
  releaseAlert,
  tapeAlert,
  wantsBias,
  type Alert,
  type BiasPermission,
  type NewsEvent,
  type TapeNotifyKind,
} from './rules';

/** Older than this, an order-flow event is the server's connect replay, not news. */
const STALE_S = 120;
/** Past this, a release or a headline is history however late it was seen. */
const RECENT_S = 30 * 60;
const LEAD_TICK_MS = 15_000;
/** Long enough to hold the last answer across a holiday weekend. */
const BIAS_WINDOW_S = 5 * 86_400;
/** Seconds past now that the read's upper edge sits, so a run still settling lands in it. */
const BEFORE_SLACK_S = 300;
const SEEN_CAP = 2_000;

export interface NotifierOptions {
  ds: DataSource;
  products: readonly ProductId[];
  settings: () => NotificationSettings;
  /** `tag` is the event's own identity: the same in every page that raises it. */
  send: (alert: Alert, tag: string) => void;
  /** the product's price decimals, `undefined` until HELLO has supplied them. */
  decimals: (product: ProductId) => number | undefined;
  focused: () => boolean;
  /** Releases already given a heads-up. Pass one set to outlive a restart of the engine. */
  warned?: Set<string>;
}

/** The last answer that stands for one product and frame. */
interface Verdict {
  id: number;
  generatedAt: number;
  asOf: number;
  /** an instant inside the session a session answer is about. */
  sessionAt: number;
  permission: BiasPermission;
  confidence: OutlookRunLean['confidence'];
}

function nowS(): number {
  return Math.floor(Date.now() / 1000);
}

function isNewer(a: Verdict, b: Verdict): boolean {
  return a.generatedAt > b.generatedAt || (a.generatedAt === b.generatedAt && a.id > b.id);
}

/** Add to a set that forgets its oldest entry past the cap. */
function remember(set: Set<string>, key: string): void {
  set.add(key);
  if (set.size > SEEN_CAP) set.delete(set.values().next().value as string);
}

export class NotifierEngine {
  private readonly o: NotifierOptions;
  private stops: (() => void)[] = [];
  private stopped = false;
  private startedS = 0;

  private readonly seen = new Set<string>();
  private readonly lastSent = new Map<string, number>();

  private baselined = false;
  private readonly printed = new Map<string, boolean>();
  private readonly headlines = new Set<string>();
  private readonly warned: Set<string>;
  private upcoming: readonly NewsEvent[] = [];

  private readonly bias = new Map<string, Verdict>();
  private readonly reads = new Map<ProductId, { inFlight: boolean; rerun: boolean }>();

  constructor(options: NotifierOptions) {
    this.o = options;
    this.warned = options.warned ?? new Set<string>();
  }

  start(): void {
    const { ds, products } = this.o;
    this.startedS = nowS();
    for (const product of products) {
      for (const kind of TAPE_NOTIFY_KINDS) {
        this.stops.push(ds.subscribe(product, TAPE_WIRE[kind], (raw) => this.onTape(kind, product, raw)));
      }
      this.stops.push(ds.subscribe(product, 'NEWS_STATE', (raw) => this.onNews(raw)));
      this.stops.push(ds.subscribe(product, 'OUTLOOK', () => void this.readBias(product)));
      this.stops.push(onEachConnect(ds, product, () => void this.readBias(product)));
    }
    const timer = setInterval(() => this.checkLeads(), LEAD_TICK_MS);
    this.stops.push(() => clearInterval(timer));
  }

  stop(): void {
    this.stopped = true;
    for (const stop of this.stops) stop();
    this.stops = [];
  }

  private quiet(s: NotificationSettings): boolean {
    return s.focusMode === 'background' && this.o.focused();
  }

  private raise(alert: Alert, tag: string, s: NotificationSettings): void {
    if (!this.quiet(s)) this.o.send(alert, tag);
  }

  private onTape(kind: TapeNotifyKind, product: ProductId, raw: unknown): void {
    if (!isObject(raw)) return;
    const s = this.o.settings();
    if (!s.kinds[kind] || !s.products[product]) return;
    const ev = normalizeTapeEvent(TAPE_WIRE[kind], raw);
    if (ev === null || nowS() - ev.ts > STALE_S) return;
    const alert = tapeAlert(kind, product, ev, raw, s, this.o.decimals(product));
    if (alert === null) return;
    const slot = `${product}:${kind}`;
    const id = `${slot}:${ev.id}`;
    if (this.seen.has(id)) return;
    remember(this.seen, id);
    if (this.quiet(s)) return;
    const now = Date.now();
    const last = this.lastSent.get(slot);
    if (last !== undefined && now - last < s.gapS * 1000) return;
    this.lastSent.set(slot, now);
    this.o.send(alert, id);
  }

  /**
   * The snapshot is the whole news window, so "new" is judged against what was held.
   * The first one is a baseline, except for what is timed after the engine started:
   * that happened while it was running and only the frame was late.
   */
  private onNews(raw: unknown): void {
    const { events, headlines } = parseNewsState(raw);
    const s = this.o.settings();
    const now = nowS();
    for (const e of events) {
      const before = this.printed.get(e.key);
      const has = e.actual !== null;
      this.printed.set(e.key, has || before === true);
      if (!has || before === true) continue;
      const live = before === false || this.baselined || e.ts >= this.startedS;
      if (!live || now - e.ts > RECENT_S) continue;
      if (s.kinds.newsRelease && impactPasses(e.impact, s.newsImpact)) {
        this.raise(releaseAlert(e), `release:${e.key}`, s);
      }
    }
    for (const h of headlines) {
      if (this.headlines.has(h.key)) continue;
      remember(this.headlines, h.key);
      const live = this.baselined || h.ts >= this.startedS;
      if (!live || now - h.ts > RECENT_S) continue;
      if (s.kinds.newsHeadline) this.raise(headlineAlert(h), `headline:${h.key}`, s);
    }
    this.baselined = true;
    this.upcoming = events;
    this.checkLeads();
  }

  private checkLeads(): void {
    const s = this.o.settings();
    if (s.newsLeadMin === 0) return;
    const now = nowS();
    for (const e of this.upcoming) {
      const left = e.ts - now;
      if (e.actual !== null || left <= 0 || left > s.newsLeadMin * 60) continue;
      if (this.warned.has(e.key) || !impactPasses(e.impact, s.newsImpact)) continue;
      remember(this.warned, e.key);
      // Its own tag: under the release's, the print would replace it without a sound.
      this.raise(leadAlert(e, Math.max(1, Math.round(left / 60))), `lead:${e.key}`, s);
    }
  }

  private async readBias(product: ProductId): Promise<void> {
    if (this.stopped || !wantsBias(this.o.settings(), product)) return;
    let read = this.reads.get(product);
    if (read === undefined) {
      read = { inFlight: false, rerun: false };
      this.reads.set(product, read);
    }
    if (read.inFlight) {
      read.rerun = true;
      return;
    }
    read.inFlight = true;
    try {
      const now = nowS();
      const page = await pageRange(
        this.o.ds,
        product,
        'outlook_runs',
        now - BIAS_WINDOW_S,
        now + BEFORE_SLACK_S,
        () => this.stopped,
      );
      if (!this.stopped) this.applyBias(product, page.rows);
    } catch (err) {
      const e = err as { name?: unknown; message?: unknown; code?: unknown };
      console.error('[notify] bias read failed', { product, name: e?.name, message: e?.message, code: e?.code });
    } finally {
      read.inFlight = false;
      if (read.rerun && !this.stopped) {
        read.rerun = false;
        void this.readBias(product);
      }
    }
  }

  /**
   * A change needs something to have changed from: the first answer a frame has is
   * held silently, and a run that did not answer leaves the held one standing.
   */
  private applyBias(product: ProductId, rows: readonly Record<string, unknown>[]): void {
    const newest = new Map<NotifyFrame, Verdict>();
    for (const row of rows) {
      const run = normalizeLeanRun(row);
      if (run === null || run.permission === null) continue;
      const verdict: Verdict = {
        id: run.id,
        generatedAt: run.generatedAt,
        asOf: run.asOf,
        // A scheduled session run carries the open it answers; one made on demand is read by its own time.
        sessionAt: run.trigger === 'scheduled' && run.closeAt !== null ? run.closeAt : run.asOf,
        permission: run.permission,
        confidence: run.confidence,
      };
      const held = newest.get(run.frame);
      if (held === undefined || isNewer(verdict, held)) newest.set(run.frame, verdict);
    }
    const s = this.o.settings();
    for (const [frame, verdict] of newest) {
      const key = `${product}:${frame}`;
      const before = this.bias.get(key);
      if (before !== undefined && !isNewer(verdict, before)) continue;
      this.bias.set(key, verdict);
      if (before === undefined || before.permission === verdict.permission) continue;
      if (!wantsBias(s, product) || !s.biasFrames[frame]) continue;
      this.raise(
        biasAlert(
          product,
          frame,
          verdict.permission,
          before.permission,
          verdict.asOf,
          verdict.confidence,
          verdict.sessionAt,
        ),
        `bias:${key}:${verdict.id}`,
        s,
      );
    }
  }
}
