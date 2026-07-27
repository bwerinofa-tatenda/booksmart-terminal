/**
 * `useFlowLive` (§5 P5) — one subscription hub for the Flow dashboard. Subscribes
 * the active product's flow events (DELTA, SVI, REGIME_UPDATE, COB_SNAPSHOT,
 * LIQUIDITY_MARKER, KILLZONE_UPDATE) and exposes the latest parsed snapshot for
 * the strip chips + every module. Nested fields cross the seam via the phase
 * guards (§4.8): a guard failure renders the "—"/`·` null-state, never a coerced 0.
 *
 * The caller REMOUNTS this via `key={product}` (like KillzoneChip), so a product
 * switch starts from a clean slate — no manual reset here.
 */

import { useEffect, useRef, useState } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import { finiteNumber, isArray, isObject, str } from '../../lib/guard';
import { normalizeHistoryRows } from '../../lib/historyRow';
import { runWhenConnected } from '../../services/datasource/connectionGate';
import type { ProductId } from '../../products/registry';
import { sessionWindowEpoch, tradingDayStartEpoch } from '../../products/tradingDay';
import type { SessionSpec } from '../../types/hello';
import {
  parseCobBalance,
  parseCobBins,
  parseCobRegime,
  parseDeltaTimeframes,
  parseRegimeAnchors,
  parseRegimeTimeframes,
} from '../../types/guards';
import type {
  CobBalance,
  CobRegime,
  DeltaTimeframes,
  RegimeDetectorAnchor,
  RegimeTimeframes,
} from '../../types/events';

const CVD_SAMPLE_MS = 10_000; // ≤ 1 sample / 10s (pin)
const CVD_CAP = 360; // ring cap (pin)
const MARKERS_CAP = 4; // 4 newest markers (pin)
/** Stable empty default so the sessions dep does not re-run the effect every render. */
const NO_SESSIONS: readonly SessionSpec[] = [];

export interface SviView {
  regime: string | null;
  pressShort: number | null;
  pressLong: number | null;
  pressEma: number | null;
  runLength: number | null;
  flipRate: number | null;
  persistLag1: number | null;
  divergence: boolean;
  bucketVolume: number | null;
  windowFillPct: number | null;
}

export interface CobView {
  balance: CobBalance | null;
  regime: CobRegime | null;
  bidTotal: number;
  askTotal: number;
}

export interface MarkerView {
  id: string;
  eventType: string;
  side: string;
  price: number | null;
  sizeBucket: string;
  volumeDelta: number | null;
  atKeyLevel: boolean;
  ts: number | null;
}

export interface FlowLive {
  delta: DeltaTimeframes | null;
  svi: SviView | null;
  regime: RegimeTimeframes | null;
  /** Rides on the SAME REGIME_UPDATE frame as `regime` (#109): per monitored pair, the
   *  detector's confirmed label and when it began. `[]` on a backend that predates it. */
  regimeAnchors: readonly RegimeDetectorAnchor[];
  cob: CobView | null;
  markers: readonly MarkerView[];
  killzone: string | null;
  fullCvd: number | null;
  killzoneCvd: number | null;
  cvdSeries: readonly number[];
  priorSessionCvd: number | null;
  /** Newest frame ts (epoch seconds) across the dashboard panels — feeds the "AS OF
   *  HH:MM" freshness annotation so a market-closed page shows its last-info timestamp,
   *  never a blanked panel. `null` until the first frame. */
  asOf: number | null;
}

function parseSvi(ev: Record<string, unknown>): SviView {
  return {
    regime: str(ev.flow_regime),
    pressShort: finiteNumber(ev.signed_pressure_short),
    pressLong: finiteNumber(ev.signed_pressure_long),
    pressEma: finiteNumber(ev.signed_pressure_ema),
    runLength: finiteNumber(ev.run_length),
    flipRate: finiteNumber(ev.sign_flip_rate),
    persistLag1: finiteNumber(ev.persistence_lag1),
    divergence: ev.pressure_price_divergence === true,
    bucketVolume: finiteNumber(ev.bucket_volume),
    windowFillPct: finiteNumber(ev.window_fill_pct),
  };
}

function parseMarker(ev: Record<string, unknown>): MarkerView | null {
  const eventType = str(ev.event_type);
  if (eventType === null) return null;
  const ts = finiteNumber(ev.timestamp);
  const price = finiteNumber(ev.price_level);
  return {
    id: `${ts ?? '?'}+${price ?? '?'}+${eventType}`,
    eventType,
    side: str(ev.side) ?? '',
    price,
    sizeBucket: str(ev.size_bucket) ?? '',
    volumeDelta: finiteNumber(ev.volume_delta),
    atKeyLevel: ev.at_key_level === true,
    ts,
  };
}

const EMPTY_FLOW_LIVE: FlowLive = {
  delta: null,
  svi: null,
  regime: null,
  regimeAnchors: [],
  cob: null,
  markers: [],
  killzone: null,
  fullCvd: null,
  killzoneCvd: null,
  cvdSeries: [],
  priorSessionCvd: null,
  asOf: null,
};

/**
 * `enabled` gates the subscription (default `true`). Detail pages pass
 * `mode === 'LIVE'` so RANGE mode subscribes nothing; toggling flips the
 * subscription (`enabled` is in the effect deps → clean unsub/re-sub). While
 * disabled the hook returns the stable empty snapshot.
 *
 * `sessions` are the HELLO session specs, needed ONLY to locate the current
 * killzone's start for the PRIOR SESSION CVD lookup. The detail pages omit them —
 * they render no prior-session stat — and get `null`, which is the honest answer
 * rather than a value nothing displays.
 */
export function useFlowLive(
  product: ProductId,
  enabled: boolean = true,
  sessions: readonly SessionSpec[] = NO_SESSIONS,
): FlowLive {
  const ds = useDataSource();

  const [priorSessionCvd, setPriorSessionCvd] = useState<number | null>(null);
  const [delta, setDelta] = useState<DeltaTimeframes | null>(null);
  const [svi, setSvi] = useState<SviView | null>(null);
  const [regime, setRegime] = useState<RegimeTimeframes | null>(null);
  const [regimeAnchors, setRegimeAnchors] = useState<readonly RegimeDetectorAnchor[]>([]);
  const [cob, setCob] = useState<CobView | null>(null);
  const [markers, setMarkers] = useState<readonly MarkerView[]>([]);
  const [killzone, setKillzone] = useState<string | null>(null);
  const [fullCvd, setFullCvd] = useState<number | null>(null);
  const [killzoneCvd, setKillzoneCvd] = useState<number | null>(null);
  const [cvdSeries, setCvdSeries] = useState<readonly number[]>([]);
  const [asOf, setAsOf] = useState<number | null>(null);
  const lastSampleRef = useRef(0);
  // FIX 7: true once ANY SVI frame (live OR the connect-replay cache) has arrived — gates
  // the closed-market history seed so it never fires or overwrites when a frame exists.
  const sviSeenRef = useRef(false);

  useEffect(() => {
    if (!enabled) return;
    sviSeenRef.current = false;
    // Advance the freshness stamp to the newest frame ts (epoch seconds) — the "AS OF"
    // annotation; a null/older ts never regresses it.
    const bumpAsOf = (ts: number | null) => {
      if (ts !== null) setAsOf((prev) => (prev === null || ts > prev ? ts : prev));
    };
    const unsubs = [
      ds.subscribe(product, 'DELTA', (ev) => {
        if (!isObject(ev)) return;
        bumpAsOf(finiteNumber(ev.timestamp));
        setDelta(parseDeltaTimeframes(ev.timeframes));
        const full = finiteNumber(ev.full_session_cvd);
        setFullCvd(full);
        setKillzoneCvd(finiteNumber(ev.killzone_cvd));
        if (full !== null) {
          const now = Date.now();
          if (now - lastSampleRef.current >= CVD_SAMPLE_MS) {
            lastSampleRef.current = now;
            setCvdSeries((prev) => [...prev.slice(-(CVD_CAP - 1)), full]);
          }
        }
      }),
      ds.subscribe(product, 'SVI', (ev) => {
        if (!isObject(ev)) return;
        sviSeenRef.current = true; // live or cached replay — the seed must stand down
        bumpAsOf(finiteNumber(ev.timestamp));
        setSvi(parseSvi(ev));
      }),
      ds.subscribe(product, 'REGIME_UPDATE', (ev) => {
        if (!isObject(ev)) return;
        bumpAsOf(finiteNumber(ev.ts));
        setRegime(parseRegimeTimeframes(ev.timeframes));
        // Set from the SAME frame as the ladder, so the anchor's `confirmed_label` gate is
        // always compared against the ladder reading it was emitted with — never a stale one.
        setRegimeAnchors(parseRegimeAnchors(ev.anchors));
      }),
      ds.subscribe(product, 'COB_SNAPSHOT', (ev) => {
        if (!isObject(ev)) return;
        bumpAsOf(finiteNumber(ev.ts));
        const bins = parseCobBins(ev.bins) ?? [];
        let bidTotal = 0;
        let askTotal = 0;
        for (const b of bins) {
          bidTotal += b.bid;
          askTotal += b.ask;
        }
        setCob({
          balance: parseCobBalance(ev.balance),
          regime: parseCobRegime(ev.regime),
          bidTotal,
          askTotal,
        });
      }),
      ds.subscribe(product, 'LIQUIDITY_MARKER', (ev) => {
        if (!isObject(ev)) return;
        const m = parseMarker(ev);
        if (m) setMarkers((prev) => [m, ...prev].slice(0, MARKERS_CAP));
      }),
      ds.subscribe(product, 'KILLZONE_UPDATE', (ev) => {
        if (!isObject(ev)) return;
        bumpAsOf(finiteNumber(ev.ts));
        const n = str(ev.name);
        if (n !== null) setKillzone(n);
      }),
    ];

    // FIX 7 (closed-market backend restart): a FIX-1 deploy empties the in-memory replay
    // ring, so with the market closed there is neither a live nor a cached SVI frame and
    // the panel would blank. Seed the newest PERSISTED svi row through the SAME parse path
    // (+ the AS-OF stamp). Connection-gated (D-H1 pull-only). Guards against a double-fire:
    // the cached replay lands SYNCHRONOUSLY during subscribe above, so `sviSeenRef` is
    // already true when a frame exists → no fetch; and the reply is discarded if a frame
    // arrives before it lands → no overwrite. (COB/DELTA/REGIME: see the run report.)
    const stopSeed = runWhenConnected(ds, product, () => {
      if (sviSeenRef.current) return; // a live/cached frame is present → no history fetch
      void ds
        .request(product, 'get_history', { domain: 'svi', limit: 1 })
        .then((reply) => {
          if (!enabled || sviSeenRef.current) return; // a frame beat us — no double-fire
          if (!isObject(reply) || !isArray(reply.rows) || reply.rows.length === 0) return;
          const rows = normalizeHistoryRows(reply.rows as Record<string, unknown>[], 'timestamp');
          const newest = rows[rows.length - 1]; // ascending → newest last
          if (!isObject(newest)) return;
          setSvi(parseSvi(newest));
          bumpAsOf(finiteNumber(newest.timestamp)); // AS-OF stamp from the seeded row
        })
        .catch(() => {});
    });

    return () => {
      for (const u of unsubs) u();
      stopSeed();
    };
  }, [ds, product, enabled]);

  /**
   * PRIOR SESSION CVD — read from persisted history, not captured live.
   *
   * There is no wire field for it: `full_session_cvd` is the running TRADING-DAY
   * total (`core/types.py:312`) and `killzone_cvd` is the session in progress, so
   * the previous session's final figure exists only in the `session_cvd` table,
   * whose `window_cvd` column IS the killzone-window CVD the backend resets at
   * every boundary. Asking for the newest row STRICTLY BEFORE the current session's
   * start therefore returns that session's closing value — and it does so on mount,
   * so the stat is populated on the first frame instead of waiting for a rollover
   * to happen while the page is open, which was the old capture's fatal condition.
   *
   * Re-runs on a killzone change, which is exactly the rollover: the row that was
   * "live" a second ago becomes the prior one. Connection-gated (D-H1 pull-only).
   */
  useEffect(() => {
    if (!enabled || killzone === null) return;
    const spec = sessions.find((s) => s.name === killzone);
    if (spec === undefined) return;
    const win = sessionWindowEpoch(spec, tradingDayStartEpoch());
    if (win === null) return;
    let aborted = false;
    const stop = runWhenConnected(ds, product, () => {
      void ds
        // `before` is STRICTLY before, so the boundary second itself is excluded —
        // which is the safe direction: the backend's reset lands ~1s after the
        // boundary, and including it would return the NEW session's opening 0.
        .request(product, 'get_history', { domain: 'session_cvd', before: win.startS, limit: 1 })
        .then((reply) => {
          if (aborted || !isObject(reply) || !isArray(reply.rows) || reply.rows.length === 0) return;
          const newest = reply.rows[reply.rows.length - 1]; // ascending → newest last
          if (!isObject(newest)) return;
          setPriorSessionCvd(finiteNumber(newest.window_cvd));
        })
        .catch(() => {});
    });
    return () => {
      aborted = true;
      stop();
    };
  }, [ds, product, enabled, killzone, sessions]);

  if (!enabled) return EMPTY_FLOW_LIVE;

  return {
    delta,
    svi,
    regime,
    regimeAnchors,
    cob,
    markers,
    killzone,
    fullCvd,
    killzoneCvd,
    cvdSeries,
    priorSessionCvd,
    asOf,
  };
}
