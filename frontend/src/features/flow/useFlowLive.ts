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

export interface SviView {
  regime: string | null;
  pressShort: number | null;
  // No `pressLong`. The PRESSURE · SLOW gauge that was its only reader is gone,
  // so parsing it here would be dead weight. `signed_pressure_long` itself is
  // NOT retired: it stays on the wire and in the contract, still gates
  // ABSORBING in the classifier, and SviDetail reads it straight off the
  // history row rather than through this view.
  pressEma: number | null;
  /** Buy share of the last three closed buckets, 0..1. `null` before the first
   *  bucket closes and on a backend that predates the field. */
  compositionBuyPct: number | null;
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
  /** Newest frame ts (epoch seconds) across the dashboard panels — feeds the "AS OF
   *  HH:MM" freshness annotation so a market-closed page shows its last-info timestamp,
   *  never a blanked panel. `null` until the first frame. */
  asOf: number | null;
}

function parseSvi(ev: Record<string, unknown>): SviView {
  return {
    regime: str(ev.flow_regime),
    pressShort: finiteNumber(ev.signed_pressure_short),
    pressEma: finiteNumber(ev.signed_pressure_ema),
    compositionBuyPct: finiteNumber(ev.composition_buy_pct),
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

/**
 * Merge history-seeded markers into whatever the live subscription has already put on
 * screen (T17). Keyed on `parseMarker`'s `id` (ts + price + event type), so a persisted
 * row re-delivered live collides with itself and is dropped; `prev` wins the collision
 * because it is the live parse of the same event. Sorted newest-first because the two
 * sources arrive in opposite orders, and a marker with no usable ts sorts last rather
 * than jumping the queue on a coerced 0.
 */
function mergeMarkers(
  prev: readonly MarkerView[],
  seeded: readonly MarkerView[],
): readonly MarkerView[] {
  const byId = new Map<string, MarkerView>();
  for (const m of seeded) byId.set(m.id, m);
  for (const m of prev) byId.set(m.id, m);
  return [...byId.values()]
    .sort((a, b) => (b.ts ?? -Infinity) - (a.ts ?? -Infinity))
    .slice(0, MARKERS_CAP);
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
  asOf: null,
};

/**
 * `enabled` gates the subscription (default `true`). Detail pages pass
 * `mode === 'LIVE'` so RANGE mode subscribes nothing; toggling flips the
 * subscription (`enabled` is in the effect deps → clean unsub/re-sub). While
 * disabled the hook returns the stable empty snapshot.
 */
export function useFlowLive(product: ProductId, enabled: boolean = true): FlowLive {
  const ds = useDataSource();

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
        // Same merge as the hydrate below, rather than a bare prepend. The server replays
        // its LIQUIDITY_MARKER ring to every new client, so a reconnect re-delivers frames
        // this hook already holds; a prepend showed the duplicate twice and handed
        // `CobModule` two rows with the same `key={m.id}`. Sorting by ts is the second
        // half of it: a re-delivered older marker used to jump to the front on arrival
        // order alone.
        if (m) setMarkers((prev) => mergeMarkers(prev, [m]));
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

    // T17: hydrate the COB card's stacking/pulling rows. The producer is healthy but
    // arrival is BURSTY (max observed gap 11.9h on ES), so a load inside a gap showed an
    // empty list even though the rows exist, because `markers` was filled only from the live
    // subscription. `liquidity_markers` already normalizes to the live field names, so
    // the same `parseMarker` reads both.
    //
    // Deliberately NOT gated on "a live marker has arrived", unlike the SVI seed above:
    // the card shows the four NEWEST markers, and one live marker is not four, so the
    // fetch still earns its keep. `mergeMarkers` makes the two orders safe to combine.
    const stopMarkerSeed = runWhenConnected(ds, product, () => {
      void ds
        .request(product, 'get_history', { domain: 'liquidity_markers', limit: MARKERS_CAP })
        .then((reply) => {
          if (!enabled) return;
          if (!isObject(reply) || !isArray(reply.rows) || reply.rows.length === 0) return;
          const rows = normalizeHistoryRows(reply.rows as Record<string, unknown>[], 'timestamp');
          const seeded: MarkerView[] = [];
          for (const r of rows) {
            if (!isObject(r)) continue;
            const m = parseMarker(r);
            if (m) seeded.push(m);
          }
          if (seeded.length === 0) return;
          setMarkers((prev) => mergeMarkers(prev, seeded));
        })
        .catch(() => {});
    });

    return () => {
      for (const u of unsubs) u();
      stopSeed();
      stopMarkerSeed();
    };
  }, [ds, product, enabled]);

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
    asOf,
  };
}
