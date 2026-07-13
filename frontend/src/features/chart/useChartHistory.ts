/**
 * `useChartHistory` (§4.9) — initial load + scroll-back paging + timeframe wiring.
 *
 * Initial load: the chart opens AT the live edge with a ~24h historical window
 * already behind it (never empty, never fully zoomed out). Hydrates are pull-only,
 * gated on connected status (D-H1).
 *
 * Scroll-back (§5 P4a pin): when the left edge nears the buffer start
 * (`view.off ≤ 200` aggregated bars), fire ONE `get_bars {before:
 * oldestRawBarEpoch, limit:1500}` (single in-flight); prepend preserves the
 * visible range; an empty page = start of history (disarm); a 168h ceiling also
 * disarms. Re-armed on TF/product switch. A product-change generation token
 * discards late old-generation replies.
 */

import { useEffect, useRef } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import type { ProductId } from '../../products/registry';
import { useConnectionStore } from '../../store/connection';
import type { DataSource } from '../../services/datasource/DataSource';
import type { ChartTf, VisibleRange } from './engine/types';
import { normalizeBarRows } from './aggregate';
import type { ChartController } from './ChartController';

const HISTORY_INITIAL_HOURS = 24;
const HISTORY_INITIAL_BARS = HISTORY_INITIAL_HOURS * 60; // 1-min bars
const SCROLLBACK_TRIGGER_OFF = 200;
const SCROLLBACK_LIMIT = 1500;
const HISTORY_MAX_LOOKBACK_HOURS = 168;
const HISTORY_MAX_LOOKBACK_S = HISTORY_MAX_LOOKBACK_HOURS * 3600;
const DAILY_LIMIT = 120;
/** Backoff after a failed scroll-back page before the detector may retry (§4.9). */
const PAGE_ERROR_BACKOFF_MS = 4000;

interface DetectorState {
  gen: number;
  inFlight: boolean;
  armed: boolean;
  ceiling: boolean;
  /** epoch-ms until which scroll-back is suppressed after a page error (backoff). */
  cooldownUntil: number;
}

/** Run `fn` now if connected, else once the product's connection reports connected. */
function whenConnected(ds: DataSource, product: ProductId, fn: () => void): () => void {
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

/**
 * Run `fn` now if connected AND again on every subsequent reconnect (rising edge
 * of the product's connection). Unlike `whenConnected` this stays subscribed, so a
 * WS outage → reconnect re-hydrates history-dependent state (plan §2.2) instead of
 * leaving a permanent hole in the buffer. The re-hydrate is dedup-merged downstream.
 *
 * `fn(isReconnect)`: the FIRST connection after mount is the initial hydration
 * (`false`) — even when the mount begins disconnected and connects later; every
 * subsequent rising edge is a reconnect (`true`), which must preserve the viewport.
 */
function onEachConnect(
  ds: DataSource,
  product: ProductId,
  fn: (isReconnect: boolean) => void,
): () => void {
  let connected = ds.connectionState(product).state === 'connected';
  let everConnected = connected;
  if (connected) fn(false);
  return useConnectionStore.subscribe((s) => {
    const now = s.byProduct[product]?.state === 'connected';
    if (now && !connected) {
      fn(everConnected); // first-ever connect → initial (false); later → reconnect
      everConnected = true;
    }
    connected = now;
  });
}

function barsFromReply(reply: unknown): ReturnType<typeof normalizeBarRows> {
  if (typeof reply !== 'object' || reply === null) return [];
  const r = reply as { bars?: unknown; rows?: unknown };
  return normalizeBarRows(r.bars ?? r.rows);
}

export function useChartHistory(
  controller: ChartController | null,
  product: ProductId,
  tf: ChartTf,
): void {
  const ds = useDataSource();
  const stateRef = useRef<DetectorState>({ gen: 0, inFlight: false, armed: false, ceiling: false, cooldownUntil: 0 });
  const tfRef = useRef<ChartTf>(tf);

  // --- reset + initial load + scroll-back detector (per product) ---
  useEffect(() => {
    if (!controller) return;
    const gen = controller.resetForProduct();
    const st: DetectorState = { gen, inFlight: false, armed: false, ceiling: false, cooldownUntil: 0 };
    stateRef.current = st;

    // Arm from the ACTIVE timeframe's paging domain: 1D pages the daily cursor,
    // every other TF pages the shared 1-min buffer. Async replies for the INACTIVE
    // domain must not touch arming (guarded by the caller checking `tfRef.current`).
    const armFromActiveDomain = () => {
      st.armed =
        tfRef.current === '1D'
          ? controller.oldestDailyEpoch() !== null
          : controller.oldestRawEpoch() !== null;
    };

    // Initial minute load (~24h), gated on connected (D-H1) AND re-issued on each
    // reconnect (§2.2) so a WS outage self-heals instead of leaving a permanent
    // hole. Initial hydration seeds the live view; a RECONNECT re-hydrate preserves
    // the user's scrolled viewport and lets the server bar win same-minute collisions.
    const cleanupInitial = onEachConnect(ds, product, (isReconnect) => {
      void ds
        .request(product, 'get_bars', { limit: HISTORY_INITIAL_BARS })
        .then((reply) => {
          if (controller.currentGeneration() !== gen) return; // product changed
          const bars = barsFromReply(reply);
          if (bars.length > 0) {
            if (isReconnect) controller.rehydrateMinuteHistory(bars);
            else controller.replaceMinuteHistory(bars);
          }
          // Re-arm from the ACTIVE domain: this minute reply must never flip a 1D
          // chart's daily-cursor arming (arms from daily when 1D is active instead).
          armFromActiveDomain();
        })
        .catch(armFromActiveDomain);
    });

    const pageOlder = () => {
      const activeTf = tfRef.current;
      if (activeTf === '1D') {
        const cursor = controller.oldestDailyEpoch();
        if (cursor === null) {
          // No daily cursor yet — a missing cursor is NOT proof of start-of-history,
          // so disarm + back off (don't cycle loading↔idle on repeated emits). A
          // later successful daily hydration re-arms from `oldestDailyEpoch` (#9).
          st.inFlight = false;
          st.armed = false;
          st.cooldownUntil = Date.now() + PAGE_ERROR_BACKOFF_MS;
          controller.setHistoryState('idle'); // don't leave the "loading" pill stuck
          return;
        }
        void ds
          .request(product, 'get_history', { domain: 'daily_bars', before: cursor, limit: DAILY_LIMIT })
          .then((reply) => {
            if (controller.currentGeneration() !== gen) return; // stale reply — discard with zero side effects
            st.inFlight = false;
            controller.setHistoryState('idle');
            const rows = Array.isArray((reply as { rows?: unknown }).rows)
              ? (reply as { rows: unknown[] }).rows
              : [];
            if (rows.length === 0) {
              st.armed = false;
              controller.setHistoryState('start');
              return;
            }
            controller.prependDailyHistory(rows);
            // A non-empty page that advanced the cursor by ZERO older rows (all
            // duplicate/current) is the effective start of history — disarm so we
            // don't request the same overlapping page forever (mirrors minute paging).
            const after = controller.oldestDailyEpoch();
            if (after === null || after >= cursor) {
              st.armed = false;
              controller.setHistoryState('start');
            }
          })
          .catch(() => {
            if (controller.currentGeneration() !== gen) return; // stale failure must not touch the shared controller
            st.inFlight = false;
            st.cooldownUntil = Date.now() + PAGE_ERROR_BACKOFF_MS; // back off; don't hammer a failing endpoint
            controller.setHistoryState('error');
          });
        return;
      }

      const cursor = controller.oldestRawEpoch();
      if (cursor === null) {
        st.inFlight = false;
        controller.setHistoryState('idle'); // don't leave the "loading" pill stuck
        return;
      }
      // 168h ceiling — evaluate BEFORE issuing another page (raw span is
      // viewport-independent). Guards the case where the buffer is already at/over
      // the cap when a trigger fires (e.g. after a reconnect re-hydrate).
      const spanNewest0 = controller.newestRawEpoch();
      if (spanNewest0 !== null && spanNewest0 - cursor >= HISTORY_MAX_LOOKBACK_S) {
        st.inFlight = false;
        st.ceiling = true;
        controller.setHistoryState('idle');
        return;
      }
      void ds
        .request(product, 'get_bars', { before: cursor, limit: SCROLLBACK_LIMIT })
        .then((reply) => {
          if (controller.currentGeneration() !== gen) return; // stale reply — discard with zero side effects
          st.inFlight = false;
          controller.setHistoryState('idle');
          const bars = barsFromReply(reply);
          if (bars.length === 0) {
            st.armed = false;
            controller.setHistoryState('start');
            return;
          }
          controller.prependMinuteHistory(bars);
          // A non-empty page that added ZERO new OLDER bars (all deduped) is the
          // effective start of history — disarm so we don't loop the same page.
          const after = controller.oldestRawEpoch();
          if (after === null || after >= cursor) {
            st.armed = false;
            controller.setHistoryState('start');
            return;
          }
          // 168h ceiling — also disarm right after the page that crossed the cap.
          // Anchor to the viewport-independent raw span (newest−oldest raw epoch),
          // NOT the visible range, which scroll-back preserves (~24h → never hit).
          const newest = controller.newestRawEpoch();
          if (newest !== null && newest - after >= HISTORY_MAX_LOOKBACK_S) {
            st.armed = false;
            st.ceiling = true;
          }
        })
        .catch(() => {
          if (controller.currentGeneration() !== gen) return; // stale failure must not touch the shared controller
          st.inFlight = false;
          st.cooldownUntil = Date.now() + PAGE_ERROR_BACKOFF_MS; // back off; don't hammer a failing endpoint
          controller.setHistoryState('error');
        });
    };

    // Single paging gate for BOTH triggers. `olderIntent` = an explicit user wheel
    // past the left edge, which bypasses ONLY the `atLive` requirement (so a fully
    // on-screen 1H/4H seed can page); ordinary range events keep it. All other gates
    // — armed, no in-flight, no ceiling, cooldown, off ≤ trigger, non-null cursor
    // (checked in `pageOlder`) — apply to both, so neither path auto-pages.
    const tryPage = (range: VisibleRange, olderIntent: boolean) => {
      if (!st.armed || st.inFlight) return;
      // The 168h ceiling caps the shared 1-min buffer; it does NOT gate 1D daily
      // paging (a separate cursor/lookback dimension), and it is NOT reset on TF
      // flips (so minute lookback can't drift past the cap across switches).
      if (tfRef.current !== '1D' && st.ceiling) return;
      if (Date.now() < st.cooldownUntil) return; // post-error backoff
      // Only page on a genuine leftward scroll near the buffer start — NOT while the
      // newest bar is visible (mount / live edge), where `off` is small merely
      // because the seed is < SCROLLBACK_TRIGGER_OFF aggregated bars (1H/4H seeds).
      // An explicit older-history gesture is exempt from the at-live check only.
      if (!olderIntent && range.atLive) return;
      if (range.off > SCROLLBACK_TRIGGER_OFF) return;
      st.inFlight = true;
      controller.setHistoryState('loading');
      pageOlder();
    };

    const unsubRange = controller.onVisibleRangeChange((range) => tryPage(range, false));
    const unsubOlder = controller.onOlderHistoryIntent(() => tryPage(controller.getVisibleRange(), true));

    return () => {
      cleanupInitial();
      unsubRange();
      unsubOlder();
    };
  }, [ds, controller, product]);

  // --- timeframe: re-aggregate + ensure daily is loaded + re-arm ---
  useEffect(() => {
    if (!controller) return;
    tfRef.current = tf;
    controller.setTimeframe(tf);
    const st = stateRef.current;
    // NOTE: do NOT reset `st.ceiling` here — the 168h cap applies to the shared
    // 1-min buffer, so re-arming it on every TF flip would let lookback drift past
    // the cap. It is re-armed only on product switch (a fresh detector state).
    // Arm from the ENTERED timeframe's domain: 1D from the daily cursor (null until
    // the daily load below lands, which re-arms), every other TF from the raw buffer.
    st.armed =
      tf === '1D' ? controller.oldestDailyEpoch() !== null : controller.oldestRawEpoch() !== null;

    if (tf === '1D') {
      const gen = controller.currentGeneration();
      const cleanup = whenConnected(ds, product, () => {
        void ds
          .request(product, 'get_history', { domain: 'daily_bars', limit: DAILY_LIMIT })
          .then((reply) => {
            if (controller.currentGeneration() !== gen) return;
            const rows = Array.isArray((reply as { rows?: unknown }).rows)
              ? (reply as { rows: unknown[] }).rows
              : [];
            controller.replaceDailyHistory(rows);
            // A successful daily load re-arms 1D paging from the daily cursor — but
            // only while 1D is still the active TF (guard a stale post-switch reply).
            if (tfRef.current === '1D') st.armed = controller.oldestDailyEpoch() !== null;
          })
          .catch(() => {});
      });
      return cleanup;
    }
    return;
  }, [ds, controller, product, tf]);
}
