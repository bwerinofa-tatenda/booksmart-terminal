/**
 * Offline `DataSource` (D24) — product-keyed, seeded, deterministic. Serves the
 * full "Mock action inventory" (§5 P2); `request` THROWS on any other action (v1
 * behavior). Live events are driven by `MockOrchestrator`; this class owns the
 * seam + request handlers + per-product connection snapshots.
 *
 * Mock product enablement (§5 P2): under `VITE_USE_MOCK` the orchestrator serves
 * GC + NQ (full) and ES (peek) regardless of the registry `enabled` flag.
 */

import type { ProductId } from '../../products/registry';
import type { ContractEventType } from '../../types/events';
import { isLatestOnlyTopic } from '../ws/latestFrameCache';
import { isContractHistoryDomain } from '../../types/history';
import { getMockBarsBefore, getMockBarsLatest } from '../mock/bars';
import { buildEvent, buildHello, MOCK_PRODUCT_FACTS } from '../mock/fixtures/events';
import { getMockHistory } from '../mock/history';
import { pick, randFloat, randInt, roundToTick, seededStream, type Rng } from '../mock/prng';
import {
  type ConnectionSnapshot,
  type DataSource,
  idleSnapshot,
  type Unsubscribe,
} from './DataSource';

type Listener = (payload: unknown) => void;

/** Actions the mock answers (§5 P2). Anything else → throw. */
const MOCK_ACTIONS = new Set([
  'login',
  'subscribe',
  'get_hello',
  'get_history',
  'get_bars',
  'get_large_trades',
  'get_settings',
  'set_settings',
  'list_briefs',
  'get_brief',
  'generate_brief',
  'get_specialist_cadence',
  'set_specialist_cadence',
  'generate_outlook',
  'get_outlook_run',
]);

const MOCK_SETTINGS_KEY = 'booksmart.mock.settings';

export interface MockDataSourceOptions {
  /** RPC latency ms per call — default seeded `30 + floor(rand()*51)`. */
  latencyMs?: () => number;
  onSnapshot?: (product: ProductId, snapshot: ConnectionSnapshot) => void;
}

export class MockDataSource implements DataSource {
  private readonly listeners = new Map<ProductId, Map<ContractEventType, Set<Listener>>>();
  private readonly snapshots = new Map<ProductId, ConnectionSnapshot>();
  // Server parity: the last frame of each LATEST-ONLY type per product (keyed
  // `${product}:${eventType}`), replayed to a NEW subscriber so a late `subscribe`
  // (a `/flow` cold open under `?live=0`) hydrates from the pre-close snapshot —
  // mirroring ManagedConnection.latestFrames on the live path.
  private readonly latestFrames = new Map<string, Record<string, unknown>>();
  private readonly onSnapshot: ((product: ProductId, s: ConnectionSnapshot) => void) | undefined;
  private readonly latencyMs: () => number;
  private readonly latencyRng: Rng = seededStream('mock', 'latency');
  private readonly cadences = new Map<ProductId, 'hour' | 'half'>();
  private disposed = false;

  constructor(options: MockDataSourceOptions = {}) {
    this.onSnapshot = options.onSnapshot;
    this.latencyMs = options.latencyMs ?? (() => 30 + Math.floor(this.latencyRng() * 51));
  }

  /* -- live emission (called by the orchestrator) ------------------------- */

  emit(product: ProductId, eventType: ContractEventType, payload: Record<string, unknown>): void {
    if (isLatestOnlyTopic(eventType)) this.latestFrames.set(`${product}:${eventType}`, payload);
    const cbs = this.listeners.get(product)?.get(eventType);
    if (cbs) for (const cb of cbs) cb(payload);
  }

  private markConnected(product: ProductId): void {
    const snap: ConnectionSnapshot = {
      state: 'connected',
      since: Date.now(),
      topics: this.snapshots.get(product)?.topics ?? [],
      lastError: null,
    };
    this.snapshots.set(product, snap);
    this.onSnapshot?.(product, snap);
  }

  /* -- DataSource seam ---------------------------------------------------- */

  subscribe<T = unknown>(
    product: ProductId,
    eventType: ContractEventType,
    cb: (payload: T) => void,
  ): Unsubscribe {
    let byEvent = this.listeners.get(product);
    if (!byEvent) {
      byEvent = new Map();
      this.listeners.set(product, byEvent);
    }
    let set = byEvent.get(eventType);
    if (!set) {
      set = new Set();
      byEvent.set(eventType, set);
    }
    const listener = cb as Listener;
    set.add(listener);
    this.markConnected(product);
    // Replay the cached latest frame to THIS new subscriber only (never re-delivered to
    // existing subs), so a late subscribe to a latest-only topic isn't dark until the
    // next emit — the offline mirror of ManagedConnection's late-subscriber replay.
    const cached = this.latestFrames.get(`${product}:${eventType}`);
    if (cached !== undefined) (cb as Listener)(cached);
    return () => {
      set.delete(listener);
    };
  }

  async request<T = unknown>(
    product: ProductId,
    action: string,
    params?: Record<string, unknown>,
  ): Promise<T> {
    if (!MOCK_ACTIONS.has(action)) {
      throw new Error(`MockDataSource: no handler for action "${action}"`);
    }
    await delay(this.latencyMs());
    if (this.disposed) throw new Error('MockDataSource disposed');
    return this.handle(product, action, params ?? {}) as T;
  }

  replaceTopics(
    product: ProductId,
    topics: readonly ContractEventType[],
  ): Promise<readonly ContractEventType[]> {
    const snap: ConnectionSnapshot = {
      state: 'connected',
      since: Date.now(),
      topics,
      lastError: null,
    };
    this.snapshots.set(product, snap);
    this.onSnapshot?.(product, snap);
    return Promise.resolve(topics);
  }

  connectionState(product: ProductId): ConnectionSnapshot {
    return this.snapshots.get(product) ?? idleSnapshot();
  }

  destroy(): void {
    this.disposed = true;
    this.listeners.clear();
    this.snapshots.clear();
    this.latestFrames.clear();
  }

  /* -- request handlers --------------------------------------------------- */

  private handle(product: ProductId, action: string, params: Record<string, unknown>): unknown {
    switch (action) {
      case 'login':
        return { token: 'mock-session-token', ttl: 3600 };
      case 'subscribe': {
        this.markConnected(product);
        return { topics: params.topics ?? [] };
      }
      case 'get_hello': {
        const hello = buildHello(product);
        return { product: hello.product, server: hello.server };
      }
      case 'get_history': {
        const domain = params.domain;
        if (!isContractHistoryDomain(domain)) {
          throw new Error(`MockDataSource: unknown history domain "${String(domain)}"`);
        }
        return getMockHistory(domain, product, {
          before: numOrUndef(params.before),
          since: numOrNull(params.since),
          limit: numOrUndef(params.limit),
        });
      }
      case 'get_bars':
        return this.getBars(product, params);
      case 'get_large_trades':
        return this.getLargeTrades(product, params);
      case 'get_settings':
        return this.getSettings(params);
      case 'set_settings':
        return this.setSettings(params);
      case 'list_briefs':
        return this.listBriefs(numOrDefault(params.limit, 30));
      case 'get_brief':
        // Real backend reads `{id}` (int); reply mirrors normalize_brief_history.
        return this.getBrief(String(params.id ?? '0'));
      case 'generate_brief':
        return { briefId: `B-${randInt(seededStream(product, 'genbrief'), 1000, 9999)}`, status: 'queued' };
      case 'get_specialist_cadence':
        return { cadence: this.cadences.get(product) ?? 'hour' };
      case 'set_specialist_cadence': {
        const cadence = params.cadence;
        if (cadence !== 'hour' && cadence !== 'half') throw new Error('bad_cadence');
        this.cadences.set(product, cadence);
        return { cadence };
      }
      case 'generate_outlook':
        this.emit(product, 'OUTLOOK', {
          ...buildEvent('OUTLOOK', product, seededStream(product, 'outlook')),
          frame: params.frame === '4h' ? '4h' : '30m',
          trigger: 'on_demand',
        });
        return { accepted: true, running_frame: null };
      case 'get_outlook_run':
        return { run: null };
      default:
        throw new Error(`MockDataSource: no handler for action "${action}"`);
    }
  }

  /**
   * `get_bars` (§4.4). Both forms are served from ONE canonical per-product 1-min
   * series so they are contiguous (no gap between the initial page and a `before`
   * scroll-back): `before` present → the count-based scroll-back page (§5 P4a-0,
   * D-H2); absent → the newest `limit` bars of that same series (ending ≈ now).
   */
  private getBars(product: ProductId, params: Record<string, unknown>): unknown {
    const limit = numOrDefault(params.limit, 1500);
    const before = numOrUndef(params.before);
    return before !== undefined
      ? getMockBarsBefore(product, before, limit)
      : getMockBarsLatest(product, limit);
  }

  private getLargeTrades(product: ProductId, params: Record<string, unknown>): unknown {
    const f = MOCK_PRODUCT_FACTS[product];
    const limit = Math.max(1, Math.min(numOrDefault(params.limit, 50), 500));
    const threshold = numOrDefault(params.threshold, 20);
    const rng = seededStream(product, 'largetrades');
    const now = Math.floor(Date.now() / 1000);
    const rows = Array.from({ length: limit }, (_, i) => ({
      ts: now - i * 45,
      instrument: f.contract,
      price: roundToTick(base(product) + randFloat(rng, -20, 20), f.tick_size),
      volume: randInt(rng, threshold, threshold * 4),
      side: pick(rng, ['BUY', 'SELL'] as const),
      threshold,
      trade_id: `LT${randInt(rng, 100000, 999999)}`,
    }));
    return { instrument: f.contract, rows };
  }

  private getSettings(params: Record<string, unknown>): unknown {
    const stored = readMockSettings();
    const keys = Array.isArray(params.keys) ? (params.keys as string[]) : null;
    if (!keys) return { entries: stored };
    const entries: Record<string, unknown> = {};
    for (const k of keys) if (k in stored) entries[k] = stored[k];
    return { entries };
  }

  private setSettings(params: Record<string, unknown>): unknown {
    const entries = isRecord(params.entries) ? params.entries : {};
    const stored = readMockSettings();
    writeMockSettings({ ...stored, ...entries });
    return { ok: true };
  }

  private listBriefs(limit: number): unknown {
    const rng = seededStream('mock', 'briefs');
    const now = Math.floor(Date.now() / 1000);
    return Array.from({ length: limit }, (_, i) => ({
      id: randInt(rng, 1, 999999),
      created_at: now - i * 3600,
      // Real backend vocabulary (briefs/repository.py): market / daily / weekly.
      brief_type: pick(rng, ['market', 'daily', 'weekly'] as const),
      killzone: pick(rng, ['NY1', 'LONDON', 'ASIA'] as const),
    }));
  }

  /**
   * `get_brief` (reply mirrors `normalize_brief_history`: `{briefId, content,
   * session, timestamp, isWeekly}`). Content is realistic brief markdown: the five
   * canonical ALL-CAPS sections (parseBrief happy path) for most ids, and a
   * header-less weekly recap (parseBrief raw-markdown fallback) when `id % 3 === 0`.
   */
  private getBrief(briefId: string): unknown {
    const n = Number(briefId);
    const isWeekly = Number.isFinite(n) && n % 3 === 0;
    return {
      briefId,
      content: isWeekly ? WEEKLY_BRIEF_MD : FIVE_SECTION_BRIEF_MD,
      session: 'NEW_YORK',
      timestamp: new Date().toISOString().slice(0, 19), // ISO (no tz suffix), like the real serializer
      isWeekly,
    };
  }
}

/** Realistic brief markdown — five canonical ALL-CAPS sections (parseBrief happy path). */
const FIVE_SECTION_BRIEF_MD = `# Market Brief — Gold (GC)

## PRIMARY HYPOTHESIS
Confidence: HIGH · Probability: 0.62

Gold is grinding higher inside the London range, holding above the developing
value-area high. Dealers are short gamma into 2665, which keeps intraday moves extended.

## ALTERNATIVE HYPOTHESES
A failed auction back below 2648 (yesterday's POC) flips the bias short toward the 2632 shelf.

## KEY EVIDENCE
- Cumulative delta positive and rising through the last three 15m bars.
- Absorption stack at 2661 held twice; a sweep through 2664 printed 380 lots.
- Call wall at 2670, put wall at 2645.

## KEY LEVELS & TRIGGERS
- Resistance: 2665 / 2670 (call wall)
- Support: 2648 (POC) / 2632
- Trigger long on a reclaim of 2665 with delta confirmation.

## ACTION WINDOW
Valid through the NY AM session; re-evaluate at the 13:30 data release.`;

/** Header-less weekly recap — no canonical headers (parseBrief raw-markdown fallback). */
const WEEKLY_BRIEF_MD = `# Weekly Recap — Gold (GC)

Gold closed the week up 1.4%, printing a fresh swing high before fading into
Friday's close. Positioning remains net long but crowded. Next week's focus is the
CPI print and the dealer gamma roll-off — treat early-week strength as mean-reverting
until the value area re-forms.`;

/* -- helpers --------------------------------------------------------------- */

function base(product: ProductId): number {
  return { gc: 2650, es: 5900, nq: 21000 }[product];
}

function delay(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function isRecord(v: unknown): v is Record<string, unknown> {
  return typeof v === 'object' && v !== null && !Array.isArray(v);
}

function numOrUndef(v: unknown): number | undefined {
  return typeof v === 'number' ? v : undefined;
}
function numOrNull(v: unknown): number | null {
  return typeof v === 'number' ? v : null;
}
function numOrDefault(v: unknown, d: number): number {
  return typeof v === 'number' ? v : d;
}

function readMockSettings(): Record<string, unknown> {
  try {
    const raw = localStorage.getItem(MOCK_SETTINGS_KEY);
    if (!raw) return {};
    const parsed: unknown = JSON.parse(raw);
    return isRecord(parsed) ? parsed : {};
  } catch {
    return {};
  }
}

function writeMockSettings(entries: Record<string, unknown>): void {
  try {
    localStorage.setItem(MOCK_SETTINGS_KEY, JSON.stringify(entries));
  } catch {
    // storage unavailable — mock settings are best-effort
  }
}
