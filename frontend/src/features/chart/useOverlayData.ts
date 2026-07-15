/**
 * `useOverlayData` (§5 P4b "Wire live overlay data") — wires the product-keyed
 * DataSource overlay topics (already in the §2.2.1 `/chart` set) into the
 * controller's overlay state. Live events mutate a REF (never React state — the
 * §0 hot-path lesson) and drive: (1) a composed `LevelsData` fed via `setLevels`
 * (key levels / COB / GEX / stack-pull, drawn by the engine's pre-price pass), and
 * (2) two registered D10 draw overlays (large trades + pins) in the engine's
 * single post-price pass. Master toggles + per-session gating go straight to the
 * engine. StrictMode-safe: subscriptions + overlay registrations are created in
 * effects and disposed in cleanup; dedup guards keep replays idempotent.
 */

import { useEffect, useRef } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import type { ProductId } from '../../products/registry';
import type { ProductFacts } from '../../types/hello';
import type { DataSource } from '../../services/datasource/DataSource';
import { useConnectionStore } from '../../store/connection';
import { OVERLAY_DEFAULTS, useOverlaySettingsStore } from '../../store/overlaySettings';
import { getSignalsFor, useSignalStore } from '../../store/signals';
import { finiteNumber, isArray, isObject } from '../../lib/guard';
import { parseLadderBuckets, parsePriorDay } from '../../types/guards';
import type {
  AbsorptionEvent,
  CobSnapshotEvent,
  LargeTradeEvent,
  LargeTradeFtEvent,
  LevelReactionEvent,
  LiquidityKeyLevelEvent,
  LiquidityMarkerEvent,
  OptionsLadderEvent,
  SweepEvent,
  VolumeProfileEvent,
} from '../../types/events';
import type { ChartController } from './ChartController';
import { composeLevels } from './overlays/compose';
import {
  addFtId,
  createOverlayData,
  pushRingUnique,
  putKeyLevel,
  resetOverlayData,
  RING_CAPS,
  type CobBlockLive,
  type DailyLevel,
  type SignalPinLive,
} from './overlays/data';
import { makeLargeTradesOverlay } from './overlays/largeTrades';
import { makePinsOverlay } from './overlays/pins';
import { toSessionEnabledMap } from './overlays/sessions';
import { roundToTick } from './overlays/format';

const DAILY_LEVELS_LIMIT = 6; // PDH/PDL + last-5 weekly extremes

function sideBS(side: string): 'B' | 'S' {
  return /sell/i.test(side) ? 'S' : 'B';
}

/** Run `fn` now if connected, else once the product's connection connects (D-H1). */
function runWhenConnected(ds: DataSource, product: ProductId, fn: () => void): () => void {
  if (ds.connectionState(product).state === 'connected') {
    fn();
    return () => {};
  }
  const unsub = useConnectionStore.subscribe((s) => {
    if (s.byProduct[product]?.state === 'connected') {
      unsub();
      fn();
    }
  });
  return unsub;
}

export function useOverlayData(
  controller: ChartController | null,
  product: ProductId,
  facts: ProductFacts | null,
): void {
  const ds = useDataSource();
  const settings = useOverlaySettingsStore((s) => s.byProduct[product] ?? OVERLAY_DEFAULTS);

  const dataRef = useRef(createOverlayData());
  const settingsRef = useRef(settings);
  const factsRef = useRef(facts);

  // --- register the two D10 draw overlays (per controller; StrictMode-safe) ---
  useEffect(() => {
    if (!controller) return;
    const ltOverlay = makeLargeTradesOverlay(() => ({
      marks: dataRef.current.largeTrades,
      ftIds: dataRef.current.ftIds,
      gear: settingsRef.current.largeTradesGear,
    }));
    const pinsOverlay = makePinsOverlay(() => ({
      absorption: dataRef.current.absorption,
      sweeps: dataRef.current.sweeps,
      reactions: dataRef.current.reactions,
      signals: dataRef.current.signals,
      gear: settingsRef.current.pinsGear,
    }));
    const un1 = controller.registerOverlay(ltOverlay);
    const un2 = controller.registerOverlay(pinsOverlay);
    return () => {
      un1();
      un2();
    };
  }, [controller]);

  // --- subscribe live overlay events + fetch daily levels (per product) ---
  useEffect(() => {
    if (!controller) return;
    const data = createOverlayData();
    dataRef.current = data;

    const tickOf = () => factsRef.current?.tick_size ?? 0;

    const recompose = () => {
      controller.setLevels(
        composeLevels({
          data,
          settings: settingsRef.current,
          tickSize: tickOf(),
          lastPrice: controller.lastPrice(),
          nowSec: Date.now() / 1000,
        }),
      );
    };
    const redraw = () => controller.invalidate();

    // ── signal pins from the SHARED signal store (P9 populates it; SIGNAL_CREATED
    // carries no price → the store's entry_price supplies it). Ref-mutation + redraw
    // only (never React state — the §0 hot-path lesson); empty store ⇒ no-op.
    // The store fires on EVERY product's signal event, but this chart only cares about
    // THIS product's pins: re-derive, and skip the assign + redraw when the derived pin
    // set is identical to the last applied one (a sibling product's SIGNAL_UPDATED, or a
    // target-only change that leaves ts/price/dir untouched, must not force a redraw —
    // chartPerf's 0-re-render/1-draw contract). Pins render only ts/price/dir (pins.ts),
    // so that triple is the full visual identity key.
    let lastSignalsKey: string | null = null;
    const syncSignals = () => {
      const pins: SignalPinLive[] = [];
      for (const s of getSignalsFor(product)) {
        if (s.entryPrice === null || s.timestamp === null || s.status === 'INVALIDATED') continue;
        pins.push({ ts: s.timestamp, price: s.entryPrice, dir: s.signalType === 'SHORT' ? 'S' : 'B' });
      }
      const key = pins.map((p) => `${p.ts}:${p.price}:${p.dir}`).join('|');
      if (key === lastSignalsKey) return; // no change to this product's pin set → no redraw
      lastSignalsKey = key;
      data.signals = pins;
      redraw();
    };
    syncSignals();
    const unsubSignals = useSignalStore.subscribe(syncSignals);

    const unsubs: (() => void)[] = [
      ds.subscribe<LiquidityKeyLevelEvent>(product, 'LIQUIDITY_KEY_LEVEL', (ev) => {
        const px = finiteNumber(ev.price_zone);
        if (px === null) return;
        putKeyLevel(data.keyLevels, roundToTick(px, tickOf()), {
          price: px,
          role: typeof ev.role === 'string' ? ev.role : 'contested',
          persistencePct: finiteNumber(ev.persistence_pct) ?? 0,
        });
        recompose();
      }),
      ds.subscribe<VolumeProfileEvent>(product, 'VOLUME_PROFILE', (ev) => {
        const poc = finiteNumber(ev.poc);
        const vah = finiteNumber(ev.vah);
        const val = finiteNumber(ev.val);
        const sh = finiteNumber(ev.session_high);
        const sl = finiteNumber(ev.session_low);
        if (poc === null || vah === null || val === null || sh === null || sl === null) return;
        const prior = parsePriorDay(ev.prior_day);
        data.vp = {
          poc,
          vah,
          val,
          sessionHigh: sh,
          sessionLow: sl,
          priorDay: prior ? { poc: prior.poc, vah: prior.vah, val: prior.val } : null,
        };
        recompose();
      }),
      ds.subscribe<CobSnapshotEvent>(product, 'COB_SNAPSHOT', (ev) => {
        data.cobBlocks = parseCobBlocks(ev.blocks);
        recompose();
      }),
      ds.subscribe<LiquidityMarkerEvent>(product, 'LIQUIDITY_MARKER', (ev) => {
        const side = markerSide(ev.event_type);
        const px = finiteNumber(ev.price_level);
        if (side === null || px === null) return;
        const inserted = pushRingUnique(
          data.markers,
          {
            ts: finiteNumber(ev.timestamp) ?? 0,
            price: px,
            side,
            volumeDelta: finiteNumber(ev.volume_delta) ?? 0,
            atKeyLevel: ev.at_key_level === true,
          },
          RING_CAPS.marker,
          (a, b) => a.ts === b.ts && a.price === b.price && a.side === b.side,
        );
        if (inserted) recompose();
      }),
      ds.subscribe<OptionsLadderEvent>(product, 'OPTIONS_LADDER', (ev) => {
        data.buckets = parseLadderBuckets(ev.buckets);
        recompose();
      }),
      ds.subscribe<LevelReactionEvent>(product, 'LEVEL_REACTION', (ev) => {
        const px = finiteNumber(ev.level_price);
        if (px === null) return;
        const ts = finiteNumber(ev.ts) ?? 0;
        data.naked.set(roundToTick(px, tickOf()), { ts, naked: ev.naked === true });
        // naked map is keyed (idempotent); dedup only the reactions ring on replay.
        pushRingUnique(data.reactions, { ts, price: px }, RING_CAPS.ring, (a, b) => a.ts === b.ts && a.price === b.price);
        recompose();
      }),
      ds.subscribe<LargeTradeEvent>(product, 'LARGE_TRADE', (ev) => {
        const px = finiteNumber(ev.price);
        const vol = finiteNumber(ev.volume);
        if (px === null || vol === null) return;
        const inserted = pushRingUnique(
          data.largeTrades,
          {
            ts: finiteNumber(ev.ts) ?? 0,
            tradeId: ev.trade_id,
            price: px,
            volume: vol,
            side: sideBS(ev.side),
            threshold: finiteNumber(ev.threshold) ?? Infinity,
          },
          RING_CAPS.ring,
          (a, b) => a.tradeId === b.tradeId,
        );
        if (inserted) redraw();
      }),
      ds.subscribe<LargeTradeFtEvent>(product, 'LARGE_TRADE_FT', (ev) => {
        if (ev.originating_trade_id !== undefined && ev.originating_trade_id !== null) {
          addFtId(data.ftIds, ev.originating_trade_id);
          redraw();
        }
      }),
      ds.subscribe<AbsorptionEvent>(product, 'ABSORPTION', (ev) => {
        const px = finiteNumber(ev.price_level);
        const vol = finiteNumber(ev.volume);
        if (px === null || vol === null) return;
        const inserted = pushRingUnique(
          data.absorption,
          { ts: finiteNumber(ev.timestamp) ?? 0, price: px, side: sideBS(ev.side), volume: vol },
          RING_CAPS.ring,
          (a, b) => a.ts === b.ts && a.price === b.price && a.side === b.side,
        );
        if (inserted) redraw();
      }),
      ds.subscribe<SweepEvent>(product, 'SWEEP', (ev) => {
        const px = finiteNumber(ev.price_level);
        const vol = finiteNumber(ev.volume);
        if (px === null || vol === null) return;
        const inserted = pushRingUnique(
          data.sweeps,
          { ts: finiteNumber(ev.timestamp) ?? 0, price: px, side: sideBS(ev.side), volume: vol },
          RING_CAPS.ring,
          (a, b) => a.ts === b.ts && a.price === b.price && a.side === b.side,
        );
        if (inserted) redraw();
      }),
    ];

    // Daily levels (PDH/PDL/weekly) — TF-independent, connection-gated (D-H1).
    const cleanupDaily = runWhenConnected(ds, product, () => {
      void ds
        .request(product, 'get_history', { domain: 'daily_bars', limit: DAILY_LEVELS_LIMIT })
        .then((reply) => {
          if (dataRef.current !== data) return; // product changed — discard
          data.dailyRows = parseDailyLevels(reply);
          recompose();
        })
        .catch(() => {});
    });

    return () => {
      for (const u of unsubs) u();
      unsubSignals();
      cleanupDaily();
      resetOverlayData(data);
      controller.setLevels(null);
    };
  }, [ds, controller, product]);

  // --- settings + facts → engine flags/session gate + recompose ---
  useEffect(() => {
    settingsRef.current = settings;
    factsRef.current = facts;
    if (!controller) return;
    controller.setOverlayFlags({
      kl: settings.kl,
      cob: settings.cob,
      lt: settings.lt,
      gex: settings.gex,
      sess: settings.sess,
      pins: settings.pins,
      lqm: settings.lqm,
    });
    controller.setSessionEnabled(toSessionEnabledMap(settings.sessionsGear));
    controller.setLevels(
      composeLevels({
        data: dataRef.current,
        settings,
        tickSize: facts?.tick_size ?? 0,
        lastPrice: controller.lastPrice(),
        nowSec: Date.now() / 1000,
      }),
    );
    controller.invalidate();
  }, [controller, settings, facts]);
}

/* -- nested-field parsers (§4.8 — absent/wrong → skipped, never coerced) ---- */

function parseCobBlocks(v: unknown): CobBlockLive[] {
  if (!isArray(v)) return [];
  const out: CobBlockLive[] = [];
  for (const raw of v) {
    if (!isObject(raw)) continue;
    const price = finiteNumber(raw.price);
    const size = finiteNumber(raw.size);
    if (price === null || size === null) continue;
    out.push({ price, size });
  }
  return out;
}

function parseDailyLevels(reply: unknown): DailyLevel[] {
  if (!isObject(reply) || !isArray(reply.rows)) return [];
  const out: DailyLevel[] = [];
  for (const raw of reply.rows) {
    if (!isObject(raw)) continue;
    const high = finiteNumber(raw.high);
    const low = finiteNumber(raw.low);
    if (high === null || low === null) continue;
    const t = finiteNumber(raw.time) ?? finiteNumber(raw.ts) ?? finiteNumber(raw.timestamp);
    out.push(t === null ? { high, low } : { high, low, time: t });
  }
  return out;
}

/** STACKING → up/bull mark, PULLING → down/bear mark; any other event_type → skip. */
function markerSide(eventType: string): 'stack' | 'pull' | null {
  if (eventType === 'STACKING') return 'stack';
  if (eventType === 'PULLING') return 'pull';
  return null;
}
