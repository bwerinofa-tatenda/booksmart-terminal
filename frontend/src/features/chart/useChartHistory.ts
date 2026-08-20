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
import { onEachConnect, runWhenConnected as whenConnected } from '../../services/datasource/connectionGate';
import type { ChartTf, VisibleRange } from './engine/types';
import { normalizeMinuteBarRows, toWireBarEpoch } from './aggregate';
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

/** `get_bars` rows, restamped from the wire's closing edge onto the chart's opening edge. */
function barsFromReply(reply: unknown): ReturnType<typeof normalizeMinuteBarRows> {
  if (typeof reply !== 'object' || reply === null) return [];
  const r = reply as { bars?: unknown; rows?: unknown };
  return normalizeMinuteBarRows(r.bars ?? r.rows);
}

export function useChartHistory(
  controller: ChartController | null,
  product: ProductId,
  tf: ChartTf,
  contract: string | null,
): void {
  const ds = useDataSource();
  const stateRef = useRef<DetectorState>({ gen: 0, inFlight: false, armed: false, ceiling: false, cooldownUntil: 0 });
  const tfRef = useRef<ChartTf>(tf);

  // --- reset + initial load + scroll-back detector (per product, per contract) ---
  useEffect(() => {
    if (!controller) return;
    // D12. Nothing is requested until HELLO has named the contract. A load
    // issued before then is answered by the server's volume resolver, which for
    // the whole first day after a roll still names the OUTGOING contract, so
    // the chart would paint the wrong tape and correct itself a moment later.
    if (contract === null) return;
    // A contract change resets exactly as a product change does: every buffered
    // bar belongs to the contract that just stopped being front month, and
    // keeping any of it splices two instruments into one series.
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
        .request(product, 'get_bars', { limit: HISTORY_INITIAL_BARS, instrument: contract })
        .then((reply) => {
          if (controller.currentGeneration() !== gen) return; // product changed
          const bars = barsFromReply(reply);
          // Open the P3 draw gate on load COMPLETION — even an EMPTY reply (no history
          // exists) must seed via replaceMinuteHistory([]), or the pane stays blank
          // forever while live ticks silently accrue. A reconnect re-hydrate preserves
          // the viewport (empty = no-op; the gate was already opened by the initial load).
          if (isReconnect) controller.rehydrateMinuteHistory(bars);
          else controller.replaceMinuteHistory(bars);
          // Re-arm from the ACTIVE domain: this minute reply must never flip a 1D
          // chart's daily-cursor arming (arms from daily when 1D is active instead).
          armFromActiveDomain();
        })
        .catch(() => {
          if (controller.currentGeneration() !== gen) return; // stale failure — leave the shared controller untouched
          // A FAILED initial load still opens the draw gate (degraded-but-visible: the
          // live-accrued bars paint) instead of a permanently blank pane; a reconnect
          // failure needs no seed (the initial load already opened the gate).
          if (!isReconnect) controller.replaceMinuteHistory([]);
          armFromActiveDomain();
        });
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
        .request(product, 'get_bars', {
          before: toWireBarEpoch(cursor), // server pages on the STORED (closing-edge) stamp
          limit: SCROLLBACK_LIMIT,
          instrument: contract,
        })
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
  }, [ds, controller, product, contract]);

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

    // A 1D entry sets the 'loading' pill (below), cleared ONLY by its own daily reply
    // (guarded on `tfRef.current === '1D'`). Flipping to another TF before that reply lands
    // would otherwise strand the pill on the new chart. Clear it on entry to a non-1D TF
    // that has no scroll-back page in flight (whose own reply owns the state).
    if (tf !== '1D' && !st.inFlight) controller.setHistoryState('idle');

    if (tf === '1D') {
      const gen = controller.currentGeneration();
      // Show the loading state (NOT a mega-bar) until the dailies land — the buffer is
      // empty while `dailyNormalized` is empty (assembleDailyBuffer). Skip if a prior
      // switch already cached the dailies (cursor non-null → immediate render).
      if (controller.oldestDailyEpoch() === null) controller.setHistoryState('loading');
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
            if (tfRef.current === '1D') {
              st.armed = controller.oldestDailyEpoch() !== null;
              // Clear the loading state: 'start' when the fallback+table are both empty
              // (honest no-data), 'idle' once real dailies render.
              controller.setHistoryState(rows.length === 0 ? 'start' : 'idle');
            }
          })
          .catch(() => {
            if (controller.currentGeneration() === gen && tfRef.current === '1D') {
              controller.setHistoryState('error');
            }
          });
      });
      return cleanup;
    }
    return;
    // `contract` is a dependency even though no request below names one: the
    // reset above clears the daily buffer along with the minute buffer, so
    // without re-running this a 1D chart is blank from the roll onward rather
    // than merely stale. The daily request itself stays contract-free, because
    // `daily_bars` dedups per date by higher volume and so spans a roll on its
    // own.
  }, [ds, controller, product, tf, contract]);
}
