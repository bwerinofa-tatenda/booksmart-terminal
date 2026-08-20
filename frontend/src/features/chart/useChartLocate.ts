/**
 * `useChartLocate` (§5 P6 Locate) — reads the `?t=<epochSeconds>` param the tape
 * writes and drives the chart to it: `controller.scrollToTs(t)` centers the bar and
 * `controller.flashAt(t)` fires the one-shot marker. When `t` predates the loaded
 * buffer it pages history backward — at most FIVE `get_bars` before-pages — then
 * toasts "outside loaded range" if still unreachable. Uses the EXISTING engine
 * methods only; no new chart state, so the P4 golden/perf behavior is untouched
 * when no `t` is present.
 */

import { useEffect } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import { useToast } from '../../components/toastContext';
import type { ProductId } from '../../products/registry';
import { normalizeMinuteBarRows, toWireBarEpoch } from './aggregate';
import type { ChartController } from './ChartController';

const MAX_LOCATE_PAGES = 5;
const LOCATE_PAGE_LIMIT = 1500;

/** `get_bars` rows, restamped from the wire's closing edge onto the chart's opening edge. */
function barsFromReply(reply: unknown): ReturnType<typeof normalizeMinuteBarRows> {
  if (typeof reply !== 'object' || reply === null) return [];
  const r = reply as { bars?: unknown; rows?: unknown };
  return normalizeMinuteBarRows(r.bars ?? r.rows);
}

export function useChartLocate(
  controller: ChartController | null,
  product: ProductId,
  tEpoch: number | null,
): void {
  const ds = useDataSource();
  const toast = useToast();

  useEffect(() => {
    if (!controller || tEpoch === null) return;
    let cancelled = false;
    const gen = controller.currentGeneration();

    const tryScroll = (): boolean => {
      if (controller.scrollToTs(tEpoch)) {
        controller.flashAt(tEpoch);
        return true;
      }
      return false;
    };

    const locate = async (): Promise<void> => {
      if (tryScroll()) return;
      for (let page = 0; page < MAX_LOCATE_PAGES; page++) {
        const cursor = controller.oldestRawEpoch();
        if (cursor === null) break;
        let reply: unknown;
        try {
          // `before` is on the server's STORED (closing-edge) stamp, not the chart's axis.
          reply = await ds.request(product, 'get_bars', { before: toWireBarEpoch(cursor), limit: LOCATE_PAGE_LIMIT });
        } catch {
          break;
        }
        if (cancelled || controller.currentGeneration() !== gen) return;
        const bars = barsFromReply(reply);
        if (bars.length === 0) break; // start of history
        controller.prependMinuteHistory(bars);
        if (tryScroll()) return;
      }
      if (!cancelled) toast('outside loaded range');
    };

    // The chart hydrates its ~24h window asynchronously; if the buffer is still
    // empty, wait for the first visible-range emission (initial load) then locate.
    if (controller.oldestRawEpoch() !== null) {
      void locate();
      return () => {
        cancelled = true;
      };
    }
    const unsub = controller.onVisibleRangeChange(() => {
      unsub();
      if (!cancelled) void locate();
    });
    return () => {
      cancelled = true;
      unsub();
    };
  }, [controller, ds, product, tEpoch, toast]);
}
