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
import { currentSessionAnchor } from '../../products/tradingDay';
import type { ProductFacts } from '../../types/hello';
import { onEachConnect, runWhenConnected } from '../../services/datasource/connectionGate';
import { useOverlayFloorsStore } from '../../store/overlayFloors';
import { useVpFallbackStore } from '../../store/vpFallback';
import { OVERLAY_DEFAULTS, useOverlaySettingsStore, type VpLookback } from '../../store/overlaySettings';
import { getSignalsFor, useSignalStore, type SignalCard } from '../../store/signals';
import { finiteNumber, isArray, isObject, str } from '../../lib/guard';
import { parseLadderBuckets, parsePriorDay } from '../../types/guards';
import type {
  AbsorptionEvent,
  CobSnapshotEvent,
  LargeTradeEvent,
  LevelReactionEvent,
  LiquidityKeyLevelEvent,
  LiquidityMarkerEvent,
  NewsStateEvent,
  OptionsLadderEvent,
  SweepEvent,
  TradeEvent,
  VolumeProfileEvent,
} from '../../types/events';
import type { LevelLine, MinuteBar } from './engine/types';
import type { ChartController } from './ChartController';
import { composeLevels } from './overlays/compose';
import { computeClientVp, deriveBinWidth, parseVpBins } from './overlays/vpProfile';
import {
  createOverlayData,
  pushRingUnique,
  putKeyLevel,
  resetOverlayData,
  RING_CAPS,
  sameReaction,
  drawsReactionPin,
  absorptionTs,
  type CobBlockLive,
  type DailyLevel,
  type OverlayLiveData,
  type ReactionPinLive,
  type SignalPinLive,
  type BiasPinLive,
  type NewsPinLive,
  type VpBin,
  type VpLive,
} from './overlays/data';
import { makeLargeTradesOverlay } from './overlays/largeTrades';
import { partitionMarks, tapeMark } from './overlays/tradeMarks';
import { toEpochSeconds } from './aggregate';
import { makePinsOverlay } from './overlays/pins';
import { makeRollMarkerOverlay } from './overlays/rollMarker';
import { makeVolumeBarsOverlay } from './overlays/volumeBars';
import { toSessionEnabledMap } from './overlays/sessions';
import { roundToTick } from './overlays/format';
import {
  applyOverlayHistory,
  fetchOverlayPages,
  OVERLAY_DOMAINS,
  type HydrateSession,
} from './overlays/hydrate';
import { buildHistorySegments } from './overlays/historyLevels';

declare global {
  interface Window {
    /** DEV-only overlay ring/map sizes — the cold-open headless gate asserts the
     *  hydrate dressed the overlays with zero live events. Tree-shaken from prod. */
    __overlayProbe?: () => {
      largeTrades: number;
      /** D383 - the raw-tape ring, which is a second producer of drawable prints and so
       *  needs its own seam. Stays 0 unless the MIN PRINT SIZE gear is set. */
      trades: number;
      /** Newest tape ts, or null on an empty ring. Separate from the count because the
       *  live TRADE frame carries `exchange_timestamp` as an ISO STRING and it is NOT in
       *  the worker's EPOCH_FIELDS, so the count alone cannot tell a coerced row from one
       *  that silently landed at 0. */
      tradesNewestTs: number | null;
      absorption: number;
      /** D456 - newest absorption ANCHOR, or null on an empty ring. Same reason as
       *  `tradesNewestTs`: the anchor is `last_trade_time`, an ISO string outside
       *  EPOCH_FIELDS, so the count alone cannot tell a parsed row from one that fell
       *  back to the detector stamp. */
      absorptionNewestTs: number | null;
      sweeps: number;
      markers: number;
      reactions: number;
      /** MH3b - the newest reaction pin, or null on an empty ring. Same reason as
       *  `tradesNewestTs` and `absorptionNewestTs`: the pin now carries the tier, the
       *  role and the state, and a count cannot tell a pin built from the wire from one
       *  that landed on a blank. Both producers write this ring. */
      reactionsNewest: ReactionPinLive | null;
      /** L3 - the emission marks, whole rather than counted. Every field is optional on
       *  the wire, so a count cannot tell a mark built from a card from one that landed
       *  on blanks throughout. Small by construction: a handful a session. */
      bias: BiasPinLive[];
      /** The naked-level shading map, which the LEVEL_REACTION handler writes BEFORE it
       *  pushes a pin. It needs its own seam because the two move independently: a
       *  transition can update the shading and draw no pin. */
      naked: number;
      keyLevels: number;
      vp: boolean;
      /** V3: the per-bin distribution behind `vp`, which has TWO producers (hydrate and
       *  the live frame) writing the same field, so both need an observable seam. */
      vpBins: VpBin[];
      /** The grid step, which a snapshot supplies even when its profile is refused for
       *  belonging to another session — the two need separate seams for that reason. */
      vpBinWidth: number | null;
      cobBlocks: number;
      /** The news snapshot, counted rather than whole: `applyNewsState` replaces the list
       *  wholesale on every poll, so the count is what shows a snapshot landed. */
      news: number;
    };
  }
}

const DAILY_LEVELS_LIMIT = 6; // PDH/PDL + last-5 weekly extremes

/** Fixed-window lookbacks (seconds), ending at the newest loaded bar (round-4 FIX 5).
 *  VISIBLE uses the visible bar span. */
const VP_LOOKBACK_SECONDS: Record<Exclude<VpLookback, 'SESSION' | 'VISIBLE'>, number> = {
  '30M': 30 * 60,
  '1H': 3600,
  '4H': 4 * 3600,
  '8H': 8 * 3600,
  '24H': 24 * 3600,
  '72H': 72 * 3600,
};

/**
 * Resolve the volume profile for composition (round-3 FIX 4, root-cause fix round-4
 * FIX 5). SESSION returns the backend `data.vp` byte-identical to today. A non-SESSION
 * lookback recomputes the profile CLIENT-SIDE from the loaded minute bars over the window.
 *
 * FIX 5 root cause: the fixed windows used to end at wall-clock `Date.now()`, so with the
 * market closed (every loaded bar older than the window span) the window was ALWAYS empty
 * and a gear change silently fell back to SESSION — the profile never updated. The fixed
 * windows now anchor to the NEWEST LOADED BAR, so a gear change ALWAYS re-derives from the
 * loaded bars; when the market is open the newest bar ≈ now, byte-identical to before.
 *
 * `fellBack` is D265, and it replaces the APPROX / PARTIAL / SESSION marker string this
 * used to return. Operator ruling 4 of 2026-08-18 withdrew the first two outright: the
 * operator does not want a client-computed profile narrated, and it is the same prices
 * measured the same way either side of that boundary. The third differs in kind, because
 * it says the window on screen is not the window that was asked for, so it survives with a
 * surface of its own at the lookback control (`store/vpFallback.ts`).
 *
 * ONE rule decides it, rather than a different answer per branch: a non-SESSION lookback
 * that ends up handing back `data.vp` has substituted, whatever made it substitute. That
 * widens what round-3 #5a marked. Two of these branches returned a null marker before, an
 * unresolvable VISIBLE span and a missing bin width, and both are the same silent fallback
 * #5a was raised about, surviving in the cases that fix did not name.
 */
export function resolveVp(
  controller: ChartController,
  data: OverlayLiveData,
  lookback: VpLookback,
): { vp: VpLive | null; fellBack: boolean; windowStart: number | null } {
  // Asking for SESSION and getting SESSION is not a fallback, so this one is false rather
  // than `data.vp !== null`.
  if (lookback === 'SESSION') return { vp: data.vp, fellBack: false, windowStart: null };
  const substituted = () => ({ vp: data.vp, fellBack: data.vp !== null, windowStart: null });
  const raw = controller.getRawBars();
  let windowBars: MinuteBar[];
  let windowStart: number;
  if (lookback === 'VISIBLE') {
    const range = controller.getVisibleRange();
    if (range.fromTs === null || range.toTs === null) return substituted();
    const from = range.fromTs;
    const to = range.toTs;
    windowBars = raw.filter((b) => b.time >= from && b.time <= to);
    windowStart = from;
  } else {
    // Anchor the window to the newest loaded bar (NOT wall-clock now) so a gear change
    // re-derives from the loaded bars even with the market closed (round-4 FIX 5).
    const newest = raw.length ? raw[raw.length - 1].time : null;
    if (newest === null) return substituted();
    const since = newest - VP_LOOKBACK_SECONDS[lookback];
    windowBars = raw.filter((b) => b.time >= since);
    windowStart = since;
  }
  // The requested lookback window holds no loaded bars, so there is nothing to compute the
  // profile from and the session one is shown in its place.
  if (windowBars.length === 0) return substituted();
  const vp = computeClientVp(windowBars, data.vpBinWidth);
  if (vp === null) return substituted();
  // windowStart = the measured span's left edge (line-extent anchor); every
  // substitution above returns null → compose anchors at session open.
  return { vp, fellBack: false, windowStart };
}

function sideBS(side: string): 'B' | 'S' {
  return /sell/i.test(side) ? 'S' : 'B';
}

/**
 * The signal card's own three-way side resolution (`SignalBoard.tsx` `sideOf`), as the
 * two sides a pin can draw plus null for the third.
 *
 * Null rather than a default because neither chart mark has a neutral rendering: the
 * capsule and the triangle both ARE the direction, so an unknown side has to not draw
 * (F6, and G2 for the signal pin, which resolved two ways in this same loop).
 */
function pinSide(signalType: string): 'B' | 'S' | null {
  if (signalType === 'LONG') return 'B';
  if (signalType === 'SHORT') return 'S';
  return null;
}

/**
 * Split a product's stored cards into the two chart surfaces they drive.
 *
 * Exported and pure so the routing is testable at the rule rather than through the
 * hook, the same seam `resolveVp` above uses. `syncSignals` is a closure over an
 * effect and reaches neither a test nor the DEV probe.
 */
export function deriveSignalPins(cards: readonly SignalCard[]): {
  signals: SignalPinLive[];
  bias: BiasPinLive[];
} {
  const signals: SignalPinLive[] = [];
  const bias: BiasPinLive[] = [];
  for (const s of cards) {
    if (s.timestamp === null) continue;
    const side = pinSide(s.signalType);
    if (side === null) continue;
    // Routed on the emission flag, never on a missing price: a pre-lifecycle AI
    // signal also lacks one and must stay a signal.
    if (s.episodeEmission) {
      bias.push({
        ts: s.timestamp,
        code: s.signalId,
        side,
        conviction: s.conviction,
        threshold: s.convictionThreshold,
        levelPrice: s.levelPrice,
        reasoning: s.biasReasoning,
      });
      continue;
    }
    if (s.entryPrice === null) continue;
    signals.push({
      ts: s.timestamp,
      price: s.entryPrice,
      dir: side,
      invalidated: s.status === 'INVALIDATED',
    });
  }
  return { signals, bias };
}

/** Non-blank string or null — a blank `actual` is a print nobody recorded, not a print of "". */
function filled(v: unknown): string | null {
  const s = str(v);
  return s !== null && s.length > 0 ? s : null;
}

/**
 * Fold a NEWS_STATE snapshot into the overlay data, REPLACING the news list.
 *
 * The one overlay domain on this hook that is not a ring, because the wire is not an
 * event stream: the server sends the whole window whenever its fingerprint moves. A
 * merge would keep drawing an event that has left the window, and it would double a
 * release, since a print arrives under the natural key the event was scheduled with.
 *
 * Exported for the reason `deriveSignalPins` above is: the rule is then testable at
 * itself rather than through the hook.
 */
export function applyNewsState(data: OverlayLiveData, ev: { events?: unknown; headlines?: unknown }): void {
  const out: NewsPinLive[] = [];
  if (isArray(ev.events)) {
    for (const raw of ev.events) {
      if (!isObject(raw)) continue;
      const key = filled(raw.key);
      const ts = finiteNumber(raw.ts);
      if (key === null || ts === null) continue;
      out.push({
        ts,
        key,
        kind: 'econ',
        name: filled(raw.name) ?? key,
        country: filled(raw.country),
        actual: filled(raw.actual),
        forecast: filled(raw.forecast),
        previous: filled(raw.previous),
        // Only a Medium row is marked, so a row with no level stays a High tablet.
        ...(raw.impact === 2 ? { medium: true as const } : {}),
      });
    }
  }
  if (isArray(ev.headlines)) {
    for (const raw of ev.headlines) {
      if (!isObject(raw)) continue;
      const key = filled(raw.key);
      const ts = finiteNumber(raw.ts);
      if (key === null || ts === null) continue;
      out.push({
        ts,
        key,
        kind: 'headline',
        name: filled(raw.title) ?? key,
        country: null,
        actual: null,
        forecast: null,
        previous: null,
      });
    }
  }
  data.news = out;
}

export function useOverlayData(
  controller: ChartController | null,
  product: ProductId,
  facts: ProductFacts | null,
): void {
  const ds = useDataSource();
  const settings = useOverlaySettingsStore((s) => s.byProduct[product] ?? OVERLAY_DEFAULTS);
  // Phase 5's per-contract re-init. Read off `facts` rather than taken as a fourth
  // argument, because this hook already has them; `useChartHistory` needs the explicit
  // parameter only because it does not.
  const contract = facts?.contract ?? null;

  const dataRef = useRef(createOverlayData());
  const settingsRef = useRef(settings);
  const factsRef = useRef(facts);
  // D383 — the draw-time floor lookup is product-keyed, and the effect that builds the
  // draw state keys on the controller alone, so the product reaches it through a ref.
  // Written in the settings effect below, alongside `settingsRef`, NOT during render:
  // `react-hooks/refs` rejects a render-time write, and the effect runs before paint so the
  // rAF draw that follows a product change already reads the new value.
  const productRef = useRef(product);
  // D383 — set by the subscription effect so the settings effect can re-hydrate on a gear
  // change. Null while no subscription is mounted, and replaced (never appended to) on a
  // product switch, so a stale closure cannot refetch into a torn-down ring.
  const rehydrateRef = useRef<(() => void) | null>(null);
  // Per-session HISTORY segments -- event-driven + memoized (NEVER per draw frame):
  // rebuilt when the memo key (mode/bars-span/generation/bin-width/sample-count)
  // changes; recompose passes the cached lines through composeLevels.
  const histRef = useRef<{ key: string; lines: LevelLine[] }>({ key: '', lines: [] });

  const rebuildHistory = (controller: ChartController) => {
    const mode = settingsRef.current.keyLevelsGear.history ?? 'structural_liq';
    const data = dataRef.current;
    if (mode === 'off') {
      if (histRef.current.key !== 'off') histRef.current = { key: 'off', lines: [] };
      return;
    }
    const bars = controller.getRawBars();
    let sampleCount = 0;
    data.keyLevelsSamples.forEach((r) => {
      sampleCount += r.length;
    });
    const key = [
      mode,
      controller.currentGeneration(),
      bars.length,
      bars[0]?.time ?? 0,
      bars[bars.length - 1]?.time ?? 0,
      data.vpBinWidth ?? 0,
      sampleCount,
    ].join(':');
    if (key === histRef.current.key) return;
    histRef.current = {
      key,
      lines: buildHistorySegments({
        bars,
        binWidth: data.vpBinWidth,
        mode,
        samples: data.keyLevelsSamples,
        keyLevels: data.keyLevels,
        firstSeen: data.keyLevelsFirstSeen,
        nowMs: Date.now(),
      }),
    };
  };

  // --- D13's roll epoch onto the controller (per HELLO) ---
  // Its own effect rather than a line in the registration block below, because
  // that one keys on the controller alone and a roll arrives as a fresh HELLO
  // (D11) with the controller unchanged, which is the one moment this has to
  // move. Kept in this hook rather than `useChartData` with the other HELLO
  // facts: those are chart geometry, this is overlay data, and the marker that
  // reads it is registered here.
  useEffect(() => {
    controller?.setRollEpoch(facts?.roll_epoch ?? null);
  }, [controller, facts]);

  // --- register the D10 draw overlays (per controller; StrictMode-safe) ---
  // Registration order IS z-order (ChartEngine draws the array front to back). Large
  // trades draw UNDER the pins, uniformly: the D77 split that lifted follow-through
  // prints above them went with the star it existed to protect (2026-09-04), and with
  // no star an FT print is pixel-identical to any other, so the split sorted bubbles
  // by a property nothing renders.
  useEffect(() => {
    if (!controller) return;
    const ltState = () => ({
      // D383 — the alert ring plus the tape below the observed alert gate. The floor is
      // read from the store per call rather than captured, because this effect keys on the
      // controller alone and the floor is published later, by the first frame that carries
      // one. `productRef` for the same reason: a product switch does not rebuild this.
      marks: partitionMarks(
        dataRef.current.largeTrades,
        dataRef.current.trades,
        useOverlayFloorsStore.getState().byProduct[productRef.current]?.largeTrades,
      ),
      gear: settingsRef.current.largeTradesGear,
    });
    const pinsOverlay = makePinsOverlay(() => ({
      absorption: dataRef.current.absorption,
      sweeps: dataRef.current.sweeps,
      reactions: dataRef.current.reactions,
      signals: dataRef.current.signals,
      bias: dataRef.current.bias,
      news: dataRef.current.news,
      gear: settingsRef.current.pinsGear,
    }));
    // The volume band goes under everything: it is a backdrop along the bottom of
    // the pane, and any mark that lands in those pixels has to stay readable over
    // it. It needs no data plumbing of its own -- the volume is already on the
    // bars the draw context hands it, so the gear is its only input.
    const un0 = controller.registerOverlay(
      makeVolumeBarsOverlay(() => settingsRef.current.volumeGear),
    );
    // D13's roll marker goes next so it draws under the prints and the pins: it
    // is background context explaining a discontinuity, not a mark competing
    // with them for the same pixel.
    const un1 = controller.registerOverlay(
      makeRollMarkerOverlay(() => controller.getRollEpoch()),
    );
    const un2 = controller.registerOverlay(makeLargeTradesOverlay(ltState));
    const un3 = controller.registerOverlay(pinsOverlay);
    return () => {
      un0();
      un1();
      un2();
      un3();
    };
  }, [controller]);

  // --- subscribe live overlay events + fetch daily levels (per product) ---
  useEffect(() => {
    if (!controller) return;
    const data = createOverlayData();
    dataRef.current = data;

    const tickOf = () => factsRef.current?.tick_size ?? 0;

    const recompose = () => {
      const { vp, fellBack, windowStart } = resolveVp(controller, data, settingsRef.current.keyLevelsGear.vpLookback);
      useVpFallbackStore.getState().observe(product, fellBack);
      rebuildHistory(controller);
      controller.setLevels(
        composeLevels({
          data,
          settings: settingsRef.current,
          tickSize: tickOf(),
          lastPrice: controller.lastPrice(),
          nowSec: Date.now() / 1000,
          vp,
          vpWindowStart: windowStart,
          historyLines: histRef.current.lines,
        }),
      );
    };
    const redraw = () => controller.invalidate();

    /**
     * #144 — publish the backend's own large-trade floor for the LARGE TRADES gear, so
     * a MIN PRINT SIZE below it can be flagged as excluding nothing. Every mark carries
     * the `threshold_contracts` it cleared, and the ring is ascending by ts, so the
     * newest mark carrying one names the CURRENT config. Read off the DATA, never from a
     * frontend table: the thresholds are live config and a copy would go stale silently
     * (#145 is a live proposal to move ES's).
     */
    const observeLargeTradeFloor = () => {
      const newest = data.largeTrades[data.largeTrades.length - 1];
      // A mark with no threshold on the wire parses to Infinity, which the store rejects
      // (so the floor stays unknown rather than being invented) — the finite check lives
      // there, once, instead of being duplicated at every observation site.
      if (newest) useOverlayFloorsStore.getState().observe(product, 'largeTrades', newest.threshold);
    };

    // ── signal pins from the SHARED signal store (P9 populates it; SIGNAL_CREATED
    // carries no price → the store's entry_price supplies it). Ref-mutation + redraw
    // only (never React state — the §0 hot-path lesson); empty store ⇒ no-op.
    // The store fires on EVERY product's signal event, but this chart only cares about
    // THIS product's pins: re-derive, and skip the assign + redraw when the derived pin
    // set is identical to the last applied one (a sibling product's SIGNAL_UPDATED, or a
    // target-only change that leaves ts/price/dir/invalidated untouched, must not force a
    // redraw — chartPerf's 0-re-render/1-draw contract). Pins render ts/price/dir and the
    // invalidated alpha (pins.ts), so those four are the full visual identity key — the
    // ACTIVE→INVALIDATED flip changes the pixels and MUST get through this gate (D75).
    let lastSignalsKey: string | null = null;
    let lastBiasKey: string | null = null;
    const syncSignals = () => {
      const { signals: pins, bias } = deriveSignalPins(getSignalsFor(product));
      const key = pins.map((p) => `${p.ts}:${p.price}:${p.dir}:${p.invalidated ? 1 : 0}`).join('|');
      // Every field on `BiasPinLive`, where the pin key above names four. The invariant
      // is the whole interface and not today's drawn surface, because the capsule, the
      // tether and the marker card each read a different subset of it.
      const bKey = bias
        .map((b) =>
          [
            b.code,
            b.ts,
            b.side,
            b.conviction,
            b.threshold,
            b.levelPrice,
            b.reasoning,
          ].join(':'),
        )
        .join('|');
      if (key === lastSignalsKey && bKey === lastBiasKey) return; // no change → no redraw
      lastSignalsKey = key;
      lastBiasKey = bKey;
      data.signals = pins;
      data.bias = bias;
      redraw();
    };
    syncSignals();
    const unsubSignals = useSignalStore.subscribe(syncSignals);

    const unsubs: (() => void)[] = [
      ds.subscribe<LiquidityKeyLevelEvent>(product, 'LIQUIDITY_KEY_LEVEL', (ev) => {
        const px = finiteNumber(ev.price_zone);
        if (px === null) return;
        // first-seen ts: the frame stamp when present, else receipt time — literally
        // "first appeared on the chart". Hydrated older rows still win via min-wins.
        const evTs =
          finiteNumber((ev as { timestamp?: unknown }).timestamp) ??
          finiteNumber((ev as { ts?: unknown }).ts) ??
          Math.floor(Date.now() / 1000);
        putKeyLevel(
          data.keyLevels,
          roundToTick(px, tickOf()),
          {
            price: px,
            role: typeof ev.role === 'string' ? ev.role : 'contested',
            persistencePct: finiteNumber(ev.persistence_pct) ?? 0,
            avgVolume: finiteNumber(ev.avg_volume),
          },
          data.keyLevelsFirstSeen,
          evTs,
          data.keyLevelsSamples,
        );
        recompose();
      }),
      ds.subscribe<VolumeProfileEvent>(product, 'VOLUME_PROFILE', (ev) => {
        const poc = finiteNumber(ev.poc);
        const vah = finiteNumber(ev.vah);
        const val = finiteNumber(ev.val);
        const sh = finiteNumber(ev.session_high);
        const sl = finiteNumber(ev.session_low);
        if (sh === null || sl === null) {
          // The extremes frame the profile, so a frame without them is unusable. Returning
          // here would leave the PREVIOUS session's profile drawn across a reopen, which is
          // the wrong-session symptom the hydrate gate closes, reached down the live path.
          data.vp = null;
          recompose();
          return;
        }
        // The BAND alone is withheld below `min_occupied_bins` (`tracker.py:359-363`); the
        // bins ship ungated because a sum per bin is honest at any bin count (`:304-306`).
        // Carrying the nulls through keeps the bars drawn while the floor is still unmet.
        const prior = parsePriorDay(ev.prior_day);
        data.vp = {
          poc,
          vah,
          val,
          sessionHigh: sh,
          sessionLow: sl,
          priorDay: prior ? { poc: prior.poc, vah: prior.vah, val: prior.val } : null,
          bins: parseVpBins(ev.price_buckets),
        };
        // The grid step, from the SAME payload the bins came from. `hydrate.ts:285` is
        // the other writer and ran first, if there was a stored snapshot to run on; on
        // the first session of a contract there is none, and without this the band has
        // its bins and no row height, which composes to null and draws nothing all day.
        // Null keeps whatever is already established, exactly as the hydrate path does.
        const binWidth = deriveBinWidth(ev.price_buckets);
        if (binWidth !== null) data.vpBinWidth = binWidth;
        recompose();
      }),
      ds.subscribe<CobSnapshotEvent>(product, 'COB_SNAPSHOT', (ev) => {
        data.cobBlocks = parseCobBlocks(ev.blocks);
        data.cobSignalFloor = finiteNumber(ev.signal_block_min_size);
        // #144 — publish the backend's own block floor for the COB gear, the same move as
        // observeLargeTradeFloor above. The difference is where the floor lives: this gate
        // is per-SNAPSHOT (`cob.py:108` filters every block on the frame by one config
        // value), so it rides the frame rather than each element. A pre-#144 backend sends
        // no floor → NaN, which the store rejects, so the floor stays unknown instead of
        // being invented.
        useOverlayFloorsStore
          .getState()
          .observe(product, 'cobBlock', finiteNumber(ev.block_min_size) ?? NaN);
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
      ds.subscribe<NewsStateEvent>(product, 'NEWS_STATE', (ev) => {
        // `redraw` and not `recompose`: news is drawn in the axis band and composes
        // no level, so nothing about `setLevels` changes when the window moves.
        applyNewsState(data, ev);
        redraw();
      }),
      ds.subscribe<OptionsLadderEvent>(product, 'OPTIONS_LADDER', (ev) => {
        data.buckets = parseLadderBuckets(ev.buckets);
        recompose();
      }),
      ds.subscribe<LevelReactionEvent>(product, 'LEVEL_REACTION', (ev) => {
        const px = finiteNumber(ev.level_price);
        if (px === null) return;
        const ts = finiteNumber(ev.ts) ?? 0;
        // Unconditional: every transition carries the level's current naked flag, and the
        // shading is the level's own state rather than a record of what just happened.
        data.naked.set(roundToTick(px, tickOf()), { ts, naked: ev.naked === true });
        if (drawsReactionPin(ev.state, ev.outcome)) {
          // naked map is keyed (idempotent); dedup only the reactions ring on replay. The
          // dedup is rounded-price + bounded-ts-tolerance (NOT exact ts) so a live/replay
          // pin collapses onto its hydrated twin whose ts is created_at, not event.timestamp
          // (see sameReaction / REACTION_TS_TOLERANCE_S).
          // `kind` is the level's role; renamed on the pin because `MarkHit.kind`
          // already means which mark this is.
          pushRingUnique(
            data.reactions,
            { ts, price: px, tier: ev.tier, role: ev.kind, state: ev.state },
            RING_CAPS.ring,
            (a, b) => sameReaction(a, b, tickOf()),
          );
        }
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
          RING_CAPS.largeTrade,
          (a, b) => a.tradeId === b.tradeId,
        );
        observeLargeTradeFloor();
        if (inserted) redraw();
      }),
      // D383 — the raw tape, live, at the trader's own drawing floor. Three differences
      // from LARGE_TRADE above, and each one is a defect if it is skipped:
      //  - `exchange_timestamp` is an ISO STRING and is deliberately NOT in the worker's
      //    EPOCH_FIELDS (`services/ws/protocol.ts:86`), so it needs the same
      //    `toEpochSeconds` the structure feed uses. `finiteNumber` would yield null and
      //    land every print at ts 0, off the left edge, with the ring count looking right.
      //  - the gear filters HERE. The hydrate is floored server-side by `min_volume`;
      //    nothing floors this stream, and unfiltered it is every tick of the tape, which
      //    evicts the whole 250-row window in seconds.
      //  - no `observeLargeTradeFloor`. A tape row carries no threshold, so it has no
      //    claim on what the backend's gate is.
      ds.subscribe<TradeEvent>(product, 'TRADE', (ev) => {
        const gearFloor = settingsRef.current.largeTradesGear.minPrintSize;
        if (gearFloor <= 0) return; // OFF sentinel: the tape ring stays empty
        const px = finiteNumber(ev.price);
        const vol = finiteNumber(ev.volume);
        const ts = toEpochSeconds(ev.exchange_timestamp);
        if (px === null || vol === null || ts === null) return;
        if (vol < gearFloor) return;
        const inserted = pushRingUnique(
          data.trades,
          tapeMark({ ts, tradeId: ev.trade_id, price: px, volume: vol, side: sideBS(ev.side) }),
          RING_CAPS.ring,
          (a, b) => a.tradeId === b.tradeId,
        );
        if (inserted) redraw();
      }),
      ds.subscribe<AbsorptionEvent>(product, 'ABSORPTION', (ev) => {
        const px = finiteNumber(ev.price_level);
        const vol = finiteNumber(ev.volume);
        if (px === null || vol === null) return;
        const inserted = pushRingUnique(
          data.absorption,
          { ts: absorptionTs(ev) ?? 0, price: px, side: sideBS(ev.side), volume: vol },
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

    // ── Overlay historical hydrate (backfill plan Phase B, D-H2/D-H5/D-H9) ──────
    // On each connect (once bars have loaded post-connect) AND after each older-bars
    // page, fan out get_history over the loaded bar span and BULK-merge each domain
    // into the SAME rings the live path dedups on. Windowed: `since` = oldest loaded
    // bar epoch so overlay coverage matches the bar window; an older scroll-back page
    // extends coverage over the NEW span only (never refetches a loaded span). One
    // shared in-flight guard + oldest-fetched cursor (all domains share one window).
    // Stale replies (product change / generation bump) are discarded.
    let hydratedOldest: number | null = null;
    let hydrateInFlight = false;
    let hydratePending = false;
    let hydratePendingForward = false;

    const runOverlayHydrate = (forward: boolean) => {
      if (hydrateInFlight) {
        hydratePending = true;
        // Carry the forward intent across the coalesced rerun: a reconnect
        // forward-hydrate landing mid-flight must still forward-refetch when the
        // in-flight scroll-back extension settles, not be dropped as "covered".
        hydratePendingForward = hydratePendingForward || forward;
        return;
      }
      const oldest = controller.oldestRawEpoch();
      const newest = controller.newestRawEpoch();
      if (oldest === null || newest === null) return; // no bars yet — a later load re-fires
      // The session the chart is showing. The volume-profile snapshot is keyed on both
      // fields, and the trade date does two jobs: it bounds the request AND decides whether
      // the row that comes back belongs to this session. Computed once, from the newest bar
      // rather than from the wall clock, so the two cannot disagree and so a closed weekend
      // still resolves to the last session that traded.
      const session: HydrateSession = {
        tradeDate: currentSessionAnchor(newest * 1000).tradeDateEpoch,
        contract: factsRef.current?.contract ?? null,
      };

      let since: number;
      let before: number;
      let latestOnly: boolean;
      if (forward || hydratedOldest === null) {
        since = oldest;
        before = Math.floor(Date.now() / 1000) + 1; // window end / now (D-H2)
        latestOnly = false; // forward covers the volume-profile latest snapshot too
      } else if (oldest < hydratedOldest) {
        since = oldest;
        before = hydratedOldest; // extend over the NEW older span only
        latestOnly = true; // VP is latest-only — skip it on older spans
      } else {
        return; // window already covered
      }

      hydrateInFlight = true;
      const gen = controller.currentGeneration();
      const spanOldest = oldest;
      // D383 — the gear-floored domain is SKIPPED at the OFF sentinel rather than asked for
      // with `min_volume` 0. The server rejects an unfloored trades request, so sending it
      // would put one rejection into every hydrate on a default profile, and `anyResolved`
      // reads a rejection as a reason to leave the span uncovered.
      const gearFloor = settingsRef.current.largeTradesGear.minPrintSize;
      const domains = OVERLAY_DOMAINS.filter(
        (d) => !(latestOnly && d.latestOnly) && !(d.gearFloored && gearFloor <= 0),
      );

      void Promise.all(
        domains.map((spec) => {
          // The latest-only domain (volume_profile) is DATE-keyed: `before` coerces to a
          // DATE server-side and the filter is strict, so a `before` anywhere inside the
          // trade date hides that date's own snapshot. Omitting `before` does not lift the
          // bound, it substitutes now (`history_api.get_history`), so name the day AFTER
          // the trade date. No lower bound: when this session has no snapshot yet, the
          // older row still reaches the hydrate for its bin width.
          const params: Record<string, unknown> = spec.latestOnly
            ? { domain: spec.domain, limit: spec.limit, before: session.tradeDate + 86400 }
            : { domain: spec.domain, since, before, limit: spec.limit };
          // The drawing floor rides in the NESTED `params` envelope, which is where
          // `get_history` reads per-domain filters (`_trades_min_volume`); the top level
          // carries paging only.
          if (spec.gearFloored) params.params = { min_volume: gearFloor };
          const send = (p: Record<string, unknown>) => ds.request(product, 'get_history', p);
          const fetched: Promise<unknown> =
            spec.maxRows === undefined
              ? send(params)
              : fetchOverlayPages((olderThan) => send({ ...params, before: olderThan }), spec, before);
          return fetched
            .then((reply) => ({ spec, reply: reply as unknown, ok: true }))
            .catch(() => ({ spec, reply: null as unknown, ok: false }));
        }),
      )
        .then((results) => {
          if (dataRef.current !== data || controller.currentGeneration() !== gen) return; // stale — discard
          let any = false;
          let anyResolved = false;
          for (const { spec, reply, ok } of results) {
            if (ok) anyResolved = true; // server-empty counts as resolved; a client-side reject does not
            if (applyOverlayHistory(data, spec.domain, reply, tickOf(), session))
              any = true;
          }
          // Only mark the span covered if at least one request actually RESOLVED. If EVERY
          // per-domain request rejected (WS hole / transport error) the cursor must stay put
          // so a later history-load / reconnect re-attempts the span instead of stranding it
          // empty until the next reconnect.
          if (anyResolved) {
            hydratedOldest = hydratedOldest === null ? spanOldest : Math.min(hydratedOldest, spanOldest);
          }
          if (any) {
            observeLargeTradeFloor();
            recompose();
            redraw();
          }
        })
        .finally(() => {
          hydrateInFlight = false;
          if (dataRef.current === data && hydratePending) {
            hydratePending = false;
            const pendingForward = hydratePendingForward;
            hydratePendingForward = false;
            runOverlayHydrate(pendingForward);
          }
        });
    };

    // D383 — the drawing floor is the one setting that changes what the hydrate ASKS for,
    // so it needs a channel back into this effect. Keying the effect itself on the gear is
    // the alternative and is wrong: it would tear down every subscription and clear every
    // ring on a number the trader is still typing.
    rehydrateRef.current = () => runOverlayHydrate(true);

    // VISIBLE VP lookback tracks the viewport, but recompose otherwise runs only on overlay
    // events / settings changes — pan/zoom would leave the VISIBLE profile lagging the
    // viewport (round-3 review #5b). Recompute on visible-range change (rAF-coalesced so a
    // continuous drag collapses to one recompose/frame) while VISIBLE is the active lookback.
    let visVpRaf = 0;
    const stopVisibleVp = controller.onVisibleRangeChange(() => {
      if (settingsRef.current.keyLevelsGear.vpLookback !== 'VISIBLE') return;
      if (visVpRaf) return;
      visVpRaf = requestAnimationFrame(() => {
        visVpRaf = 0;
        if (dataRef.current === data) recompose();
      });
    });

    // Bars loaded (initial post-connect / reconnect re-hydrate / scroll-back prepend)
    // → extend overlay coverage over the loaded span.
    const stopHistoryChange = controller.onHistoryChange(() => runOverlayHydrate(false));
    // Reconnect → re-fetch the current window (D-H1 pull-only; self-heals a WS hole).
    const stopHydrateReconnect = onEachConnect(ds, product, (isReconnect) => {
      if (isReconnect) runOverlayHydrate(true);
    });

    // DEV-only probe for the cold-open headless gate (mirrors __goldenProbe).
    if (import.meta.env.DEV) {
      window.__overlayProbe = () => ({
        largeTrades: dataRef.current.largeTrades.length,
        trades: dataRef.current.trades.length,
        tradesNewestTs: dataRef.current.trades.at(-1)?.ts ?? null,
        absorption: dataRef.current.absorption.length,
        absorptionNewestTs: dataRef.current.absorption.at(-1)?.ts ?? null,
        sweeps: dataRef.current.sweeps.length,
        markers: dataRef.current.markers.length,
        reactions: dataRef.current.reactions.length,
        reactionsNewest: dataRef.current.reactions.at(-1) ?? null,
        bias: dataRef.current.bias,
        naked: dataRef.current.naked.size,
        keyLevels: dataRef.current.keyLevels.size,
        vp: dataRef.current.vp !== null,
        vpBins: dataRef.current.vp?.bins ?? [],
        vpBinWidth: dataRef.current.vpBinWidth,
        cobBlocks: dataRef.current.cobBlocks.length,
        news: dataRef.current.news.length,
      });
    }

    return () => {
      for (const u of unsubs) u();
      unsubSignals();
      cleanupDaily();
      stopVisibleVp();
      if (visVpRaf) cancelAnimationFrame(visVpRaf);
      stopHistoryChange();
      stopHydrateReconnect();
      rehydrateRef.current = null;
      if (import.meta.env.DEV) delete window.__overlayProbe;
      resetOverlayData(data);
      controller.setLevels(null);
    };
    // `contract` keys this alongside `product` because the cleanup above is the only
    // thing that clears the rings, and a roll has to clear them for the same reason a
    // product switch does: every event in them belongs to the tape that just stopped
    // being front month. The hydrate that follows cannot repair it on its own, since
    // it EXTENDS coverage and `hydratedOldest` is a closure variable the roll does not
    // reset, so a re-run of the whole effect is the mechanism rather than an option.
  }, [ds, controller, product, contract]);

  // --- settings + facts → engine flags/session gate + recompose ---
  useEffect(() => {
    settingsRef.current = settings;
    factsRef.current = facts;
    productRef.current = product;
    if (!controller) return;
    controller.setOverlayFlags({
      kl: settings.kl,
      cob: settings.cob,
      lt: settings.lt,
      gex: settings.gex,
      sess: settings.sess,
      pins: settings.pins,
      lqm: settings.lqm,
      vol: settings.vol,
      news: settings.news,
    });
    controller.setSessionEnabled(toSessionEnabledMap(settings.sessionsGear));
    const { vp, fellBack, windowStart } = resolveVp(controller, dataRef.current, settings.keyLevelsGear.vpLookback);
    useVpFallbackStore.getState().observe(product, fellBack);
    rebuildHistory(controller);
    controller.setLevels(
      composeLevels({
        data: dataRef.current,
        settings,
        tickSize: facts?.tick_size ?? 0,
        lastPrice: controller.lastPrice(),
        nowSec: Date.now() / 1000,
        vp,
        vpWindowStart: windowStart,
        historyLines: histRef.current.lines,
      }),
    );
    controller.invalidate();
    // `product` joins the deps because D265's `observe` keys on it. It does not re-run this
    // effect in practice, since the hook above tears the whole subscription down and rebuilds
    // it on a product change, but leaving it out would make the fallback for the OLD product
    // the one written if that ever stopped being true.
  }, [controller, settings, facts, product]);

  // --- D383: the drawing floor moved → refetch the tape ---
  // Two things about the placement, and both are load-bearing.
  //
  // It runs AFTER the effect above, because that one is what refreshes `settingsRef`, and
  // the hydrate reads the floor off that ref. Declared any earlier, the refetch it fires
  // carries the PREVIOUS gear, which at the default of 0 means the request is skipped
  // outright and raising the gear does nothing until the next bar load.
  //
  // It is guarded on the previous value rather than left to fire on every run, because the
  // hydrate is otherwise driven by a bar load or a reconnect and in the Asian session
  // either can be minutes away. That is the session this exists for, so a raised gear that
  // draws nothing until the next bar reads as a dead control.
  const minPrintSize = settings.largeTradesGear.minPrintSize;
  const lastPrintFloorRef = useRef(minPrintSize);
  useEffect(() => {
    if (lastPrintFloorRef.current === minPrintSize) return;
    lastPrintFloorRef.current = minPrintSize;
    rehydrateRef.current?.();
  }, [minPrintSize]);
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
