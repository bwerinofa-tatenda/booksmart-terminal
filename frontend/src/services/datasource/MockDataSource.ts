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
import { buildMockDecision } from '../mock/emissionDecision';
import { buildMockPlacement, type MockPlacementState } from '../mock/placement';
import { buildHello, MOCK_PRODUCT_FACTS } from '../mock/fixtures/events';
import { getMockHistory } from '../mock/history';
import { pick, randFloat, randInt, roundTo, roundToTick, seededStream, type Rng } from '../mock/prng';
import { MOCK_SIGNAL_COUNT, mockSessionKey, mockSignalCode } from '../mock/signalIds';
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
  // Server parity: the last frame of each LATEST-ONLY type per product (keyed
  // `${product}:${eventType}`), replayed to a NEW subscriber so a late `subscribe`
  // (a `/flow` cold open under `?live=0`) hydrates from the pre-close snapshot —
  // mirroring ManagedConnection.latestFrames on the live path.
  private readonly latestFrames = new Map<string, Record<string, unknown>>();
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
        // Forward the nested per-domain filters (real backend: `msg.params`, e.g.
        // signal_attempts' `outcome`) into the flat mock bag `getMockHistory` reads. Spread
        // the filters FIRST so the top-level paging args (before/since/limit) always WIN — a
        // nested `params.{before,since,limit}` must never shadow the pager (FIX 7).
        const domainFilters =
          typeof params.params === 'object' && params.params !== null
            ? (params.params as Record<string, unknown>)
            : {};
        return getMockHistory(domain, product, {
          ...domainFilters,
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
      case 'list_signal_sessions':
        return this.listSignalSessions(product, numOrDefault(params.limit, 30));
      case 'list_signals':
        return this.listSignals(product, strOrDefault(params.session, ''), numOrDefault(params.limit, 100));
      case 'get_signal':
        // Real backend reads `{code}` (signal_code); reply is normalize_signal_full.
        return this.getSignal(product, strOrDefault(params.code, 'SIG-0000'));
      case 'generate_brief':
        return { briefId: `B-${randInt(seededStream(product, 'genbrief'), 1000, 9999)}`, status: 'queued' };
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

  private listSignalSessions(product: ProductId, limit: number): unknown {
    const rng = seededStream('mock', 'signalsessions');
    const now = Math.floor(Date.now() / 1000);
    const abbrs = ['NY', 'LON', 'ASIA', 'OFF'] as const;
    // {session, count, latest(ISO)} newest-first — matches signals.repository.list_signal_sessions.
    // The NEWEST session is the shared per-product pool key so the board's newest-session
    // load (list_signals → get_signal) yields signals whose ids match the signal_events domain.
    const current = {
      session: mockSessionKey(product),
      count: MOCK_SIGNAL_COUNT,
      latest: new Date(now * 1000).toISOString().slice(0, 19),
    };
    const older = Array.from({ length: Math.min(Math.max(limit - 1, 0), 6) }, (_, i) => {
      const d = new Date((now - (i + 1) * 86_400) * 1000);
      const ddmmyy = `${String(d.getUTCDate()).padStart(2, '0')}${String(d.getUTCMonth() + 1).padStart(2, '0')}${String(d.getUTCFullYear()).slice(2)}`;
      return {
        session: `${ddmmyy}${pick(rng, abbrs)}`,
        count: randInt(rng, 2, 10),
        latest: d.toISOString().slice(0, 19),
      };
    });
    return [current, ...older];
  }

  private listSignals(product: ProductId, session: string, limit: number): unknown {
    const rng = seededStream(product, 'signals', session);
    const now = Math.floor(Date.now() / 1000);
    const isCurrent = session === mockSessionKey(product);
    const n = Math.min(limit, isCurrent ? MOCK_SIGNAL_COUNT : randInt(rng, 4, 8));
    // Real backend: normalize_signal_summary → {signal_id, signal_code, signal_type,
    // status, confidence, timestamp}. signal_code feeds get_signal; here id == code.
    // The current session draws from the shared pool so timelines match.
    return Array.from({ length: n }, (_, i) => {
      const code = isCurrent ? mockSignalCode(product, i) : `${session}${i + 1}`;
      return {
        signal_id: code,
        signal_code: code,
        signal_type: pick(rng, ['LONG', 'SHORT'] as const),
        status: pick(rng, ['ACTIVE', 'WAITING', 'HIT', 'INVALIDATED'] as const),
        confidence: roundTo(randFloat(rng, 0, 1), 2),
        timestamp: new Date((now - i * 900) * 1000).toISOString().slice(0, 19),
      };
    });
  }

  /** `get_signal` — the full `normalize_signal_full` shape (exhaustive card fields). */
  private getSignal(product: ProductId, code: string): unknown {
    const f = MOCK_PRODUCT_FACTS[product];
    const rng = seededStream(product, 'signal', code);
    const type = pick(rng, ['LONG', 'SHORT'] as const);
    const dir = type === 'LONG' ? 1 : -1;
    const entry = roundToTick(base(product) + randFloat(rng, -10, 10), f.tick_size);
    const status = pick(rng, ['ACTIVE', 'WAITING', 'HIT', 'INVALIDATED'] as const);
    const targets = Array.from({ length: randInt(rng, 2, 3) }, (_, i) => ({
      label: `T${i + 1}`,
      price: roundToTick(entry + dir * (i + 1) * 10 * f.tick_size, f.tick_size),
      hit: status === 'HIT',
    }));
    const stopLoss = roundToTick(entry - dir * 12 * f.tick_size, f.tick_size);
    const emittedAtS = Math.floor(Date.now() / 1000) - randInt(rng, 60, 7200);

    // P15 deterministic coverage: the first THREE current-session signals carry
    // `placement_path` telemetry in each of the three states (+ a construction decision → the
    // header recipe chip) so the headless gate always sees all three. The rest MOSTLY omit
    // both (a pre-Plan-1/4 signal → NO Decision and NO Placement section → byte-identical vs
    // the P9 fixtures). `forcedState` is null outside the first three (idx 4+ / older sessions).
    const idx = Number((/(\d+)$/.exec(code) ?? [])[1] ?? NaN);
    const forcedState: MockPlacementState | null =
      idx === 1 ? 'PENDING_ENTRY' : idx === 2 ? 'ACTIVE' : idx === 3 ? 'TERMINAL' : null;

    // ~40% of signals carry the Plan-1 emission telemetry (real EmissionDecision.to_json()
    // shape via the shared builder); MOST omit it. When present, `confidence` is the
    // code-owned final TIER label and `declared_confidence` is the PRE-veto declared tier —
    // which sometimes differs (the "declared X" annotation beside the tier, §5W2 P13). Half
    // the decisions (all forced ones) carry Plan-4 construction → the header recipe chip.
    const withDecision = forcedState !== null || rng() < 0.4;
    const withConstruction = forcedState !== null || (withDecision && rng() < 0.5);
    const decision = withDecision
      ? buildMockDecision(rng, {
          emit: true,
          mode: pick(rng, ['shadow', 'enforce'] as const),
          construction: withConstruction,
        })
      : null;
    const out: Record<string, unknown> = {
      signal_id: code,
      instrument: f.contract,
      signal_type: type,
      confidence: decision !== null ? decision.finalTier : roundTo(randFloat(rng, 0.4, 0.95), 2),
      timestamp: new Date(emittedAtS * 1000).toISOString().slice(0, 19), // ISO (no tz), exercises the ISO coercion
      entry_price: entry,
      targets,
      stop_loss: stopLoss,
      status,
      bias_reasoning: `${type} bias: momentum and dealer positioning favor a move toward ${targets[targets.length - 1].price}; invalidated on a close beyond the stop.`,
      // M6: picked as a PAIR, not two independent picks — the producer and its
      // model are one fact, and picking them apart yields impossible tags like
      // `mech / gpt-5.5`. `mech / mech-directive-v1` is what the live signal path
      // stamps once the mechanical producer is on (Phase 4b), so the mock has to
      // carry it or the mechanical tag is never rendered in mock mode.
      ...pick(rng, [
        { ai_provider: 'mech', ai_model: 'mech-directive-v1' },
        { ai_provider: 'anthropic', ai_model: 'claude-opus-4' },
        { ai_provider: 'openai', ai_model: 'gpt-5.5' },
      ] as const),
    };
    if (decision !== null) {
      out.emission_decision = decision.json;
      // pre-veto declared tier — half the time it differs from the code-owned final tier.
      out.declared_confidence = rng() < 0.5 ? decision.finalTier : pick(rng, ['HIGH', 'MEDIUM', 'LOW'] as const);
    }
    // A signal with a decision usually has placement telemetry too; a bare P9 signal rarely.
    const withPlacement = forcedState !== null || (withDecision ? rng() < 0.8 : rng() < 0.15);
    if (withPlacement) {
      out.placement_path = buildMockPlacement(rng, {
        side: type,
        entry,
        stop: stopLoss,
        targets: targets.map((t) => t.price),
        tick: f.tick_size,
        emittedAtEpochS: emittedAtS,
        state: forcedState ?? undefined,
      });
    }
    return out;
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
