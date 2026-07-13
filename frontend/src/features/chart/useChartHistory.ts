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
import type { ChartTf } from './engine/types';
import { normalizeBarRows } from './aggregate';
import type { ChartController } from './ChartController';

const HISTORY_INITIAL_HOURS = 24;
const HISTORY_INITIAL_BARS = HISTORY_INITIAL_HOURS * 60; // 1-min bars
const SCROLLBACK_TRIGGER_OFF = 200;
const SCROLLBACK_LIMIT = 1500;
const HISTORY_MAX_LOOKBACK_HOURS = 168;
const HISTORY_MAX_LOOKBACK_S = HISTORY_MAX_LOOKBACK_HOURS * 3600;
const DAILY_LIMIT = 120;

interface DetectorState {
  gen: number;
  inFlight: boolean;
  armed: boolean;
  ceiling: boolean;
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
  const stateRef = useRef<DetectorState>({ gen: 0, inFlight: false, armed: false, ceiling: false });
  const tfRef = useRef<ChartTf>(tf);

  // --- reset + initial load + scroll-back detector (per product) ---
  useEffect(() => {
    if (!controller) return;
    const gen = controller.resetForProduct();
    const st: DetectorState = { gen, inFlight: false, armed: false, ceiling: false };
    stateRef.current = st;

    // Initial minute load (~24h), gated on connected (D-H1).
    const cleanupInitial = whenConnected(ds, product, () => {
      void ds
        .request(product, 'get_bars', { limit: HISTORY_INITIAL_BARS })
        .then((reply) => {
          if (controller.currentGeneration() !== gen) return; // product changed
          const bars = barsFromReply(reply);
          if (bars.length > 0) controller.replaceMinuteHistory(bars);
          st.armed = bars.length > 0;
        })
        .catch(() => {
          st.armed = controller.oldestRawEpoch() !== null;
        });
    });

    const pageOlder = () => {
      const activeTf = tfRef.current;
      if (activeTf === '1D') {
        const cursor = controller.oldestDailyEpoch();
        if (cursor === null) {
          st.inFlight = false;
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
          })
          .catch(() => {
            st.inFlight = false;
            controller.setHistoryState('error');
          });
        return;
      }

      const cursor = controller.oldestRawEpoch();
      if (cursor === null) {
        st.inFlight = false;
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
          // 168h ceiling — stop paging past the lookback cap. Anchor to the
          // viewport-independent raw span (newest−oldest raw epoch), NOT the
          // visible range, which scroll-back preserves (~24h → never reached).
          const oldest = controller.oldestRawEpoch();
          const newest = controller.newestRawEpoch();
          if (oldest !== null && newest !== null && newest - oldest >= HISTORY_MAX_LOOKBACK_S) {
            st.armed = false;
            st.ceiling = true;
          }
        })
        .catch(() => {
          st.inFlight = false;
          controller.setHistoryState('error');
        });
    };

    const unsubRange = controller.onVisibleRangeChange((range) => {
      if (!st.armed || st.inFlight || st.ceiling) return;
      if (range.off > SCROLLBACK_TRIGGER_OFF) return;
      st.inFlight = true;
      controller.setHistoryState('loading');
      pageOlder();
    });

    return () => {
      cleanupInitial();
      unsubRange();
    };
  }, [ds, controller, product]);

  // --- timeframe: re-aggregate + ensure daily is loaded + re-arm ---
  useEffect(() => {
    if (!controller) return;
    tfRef.current = tf;
    controller.setTimeframe(tf);
    const st = stateRef.current;
    st.ceiling = false;
    st.armed = controller.oldestRawEpoch() !== null;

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
          })
          .catch(() => {});
      });
      return cleanup;
    }
    return;
  }, [ds, controller, product, tf]);
}
