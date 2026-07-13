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
import { isContractHistoryDomain } from '../../types/history';
import { getMockBarsBefore } from '../mock/bars';
import { buildHello, MOCK_PRODUCT_FACTS } from '../mock/fixtures/events';
import { getMockHistory } from '../mock/history';
import { pick, randFloat, randInt, roundTo, roundToTick, seededStream, type Rng } from '../mock/prng';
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
  'list_signal_sessions',
  'list_signals',
  'get_signal',
  'generate_brief',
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
  private readonly onSnapshot: ((product: ProductId, s: ConnectionSnapshot) => void) | undefined;
  private readonly latencyMs: () => number;
  private readonly latencyRng: Rng = seededStream('mock', 'latency');
  private disposed = false;

  constructor(options: MockDataSourceOptions = {}) {
    this.onSnapshot = options.onSnapshot;
    this.latencyMs = options.latencyMs ?? (() => 30 + Math.floor(this.latencyRng() * 51));
  }

  /* -- live emission (called by the orchestrator) ------------------------- */

  emit(product: ProductId, eventType: ContractEventType, payload: Record<string, unknown>): void {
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
        return this.getBrief(strOrDefault(params.briefId, 'B-0000'));
      case 'list_signal_sessions':
        return this.listSignalSessions(numOrDefault(params.limit, 30));
      case 'list_signals':
        return this.listSignals(product, strOrDefault(params.session, ''), numOrDefault(params.limit, 100));
      case 'get_signal':
        return this.getSignal(product, strOrDefault(params.signal_id, 'SIG-0000'));
      case 'generate_brief':
        return { briefId: `B-${randInt(seededStream(product, 'genbrief'), 1000, 9999)}`, status: 'queued' };
      default:
        throw new Error(`MockDataSource: no handler for action "${action}"`);
    }
  }

  /**
   * `get_bars` (§4.4). The count-based `before` scroll-back form (§5 P4a-0,
   * D-H2) when `before` is present; otherwise the legacy `end`/`limit` window
   * (byte-identical to before this slice).
   */
  private getBars(product: ProductId, params: Record<string, unknown>): unknown {
    const before = numOrUndef(params.before);
    if (before !== undefined) {
      return getMockBarsBefore(product, before, numOrDefault(params.limit, 1500));
    }
    const f = MOCK_PRODUCT_FACTS[product];
    const limit = Math.max(1, Math.min(numOrDefault(params.limit, 1500), 5000));
    const end = numOrDefault(params.end, Math.floor(Date.now() / 1000));
    const rng = seededStream(product, 'bars', end);
    const bars: Record<string, unknown>[] = [];
    let price = roundToTick(f.tick_size > 0 ? base(product) : 0, f.tick_size);
    for (let i = limit - 1; i >= 0; i--) {
      const time = (Math.floor(end / 60) - i) * 60;
      const open = price;
      const close = roundToTick(open + randFloat(rng, -5, 5) * f.tick_size, f.tick_size);
      const high = roundToTick(Math.max(open, close) + randFloat(rng, 0, 4) * f.tick_size, f.tick_size);
      const low = roundToTick(Math.min(open, close) - randFloat(rng, 0, 4) * f.tick_size, f.tick_size);
      const volume = randInt(rng, 50, 1500);
      const bidVolume = randInt(rng, 10, volume);
      bars.push({ time, open, high, low, close, volume, bidVolume, askVolume: volume - bidVolume });
      price = close;
    }
    return { instrument: f.contract, bars };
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
      brief_type: pick(rng, ['killzone', 'session', 'weekly'] as const),
      killzone: pick(rng, ['NY1', 'LONDON', 'ASIA'] as const),
    }));
  }

  private getBrief(briefId: string): unknown {
    return {
      id: briefId,
      content: '# Brief\n\nGold consolidating below the value-area high.',
      created_at: Math.floor(Date.now() / 1000),
    };
  }

  private listSignalSessions(limit: number): unknown {
    const rng = seededStream('mock', 'signalsessions');
    return Array.from({ length: limit }, (_, i) => ({
      session: `S-${1000 + i}`,
      created_at: Math.floor(Date.now() / 1000) - i * 86400,
      count: randInt(rng, 1, 12),
    }));
  }

  private listSignals(product: ProductId, session: string, limit: number): unknown {
    const rng = seededStream(product, 'signals', session);
    return Array.from({ length: limit }, () => ({
      signal_id: `SIG-${randInt(rng, 1000, 9999)}`,
      instrument: MOCK_PRODUCT_FACTS[product].contract,
      signal_type: pick(rng, ['LONG', 'SHORT'] as const),
      confidence: roundTo(randFloat(rng, 0, 1), 2),
    }));
  }

  private getSignal(product: ProductId, signalId: string): unknown {
    const rng = seededStream(product, 'signal', signalId);
    return {
      signal_id: signalId,
      instrument: MOCK_PRODUCT_FACTS[product].contract,
      signal_type: pick(rng, ['LONG', 'SHORT'] as const),
      entry_price: roundToTick(base(product) + randFloat(rng, -10, 10), MOCK_PRODUCT_FACTS[product].tick_size),
      confidence: roundTo(randFloat(rng, 0, 1), 2),
    };
  }
}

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
function strOrDefault(v: unknown, d: string): string {
  return typeof v === 'string' ? v : d;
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
