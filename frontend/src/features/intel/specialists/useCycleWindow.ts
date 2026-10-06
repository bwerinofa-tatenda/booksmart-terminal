/**
 * `useCycleWindow` (K29) — one window load of the two specialist domains, and the
 * three grains the grid derives from it.
 *
 * The result sits in `specialistCache` under `{product}|WINDOW`, so a return to the
 * page draws the cycles it already has on its first frame while the read runs behind
 * them. A hard read runs at each connect and a soft one at each `SPECIALIST_CYCLE`
 * event; only a hard read with nothing to keep shows the loading state.
 */

import { useEffect } from 'react';
import { useDataSource } from '../../../app/dataSourceContext';
import { onEachConnect } from '../../../services/datasource/connectionGate';
import type { ProductId } from '../../../products/registry';
import type { ContractHistoryDomain } from '../../../types/history';
import type { MarketCalendar } from '../../../types/hello';
import { windowStart } from '../intelTime';
import { useSpecialistCache, type SpecialistCyclesResult } from './specialistCache';
import { buildCycles, normalizeFinding, normalizeFusion } from './specialistCycle';
import { pageRange } from './pageRange';

const IDLE: SpecialistCyclesResult = { cycles: [], status: 'idle', truncated: false };
/** Seconds past now that the window's upper edge sits, so a close still settling lands in it. */
const BEFORE_SLACK_S = 300;

export function useCycleWindow(
  product: ProductId,
  cal: MarketCalendar | null,
  nowMs: () => number = Date.now,
): SpecialistCyclesResult {
  const ds = useDataSource();
  const key = `${product}|WINDOW`;
  const cached = useSpecialistCache((s) => s.entries[key]);

  useEffect(() => {
    if (cal === null) return;
    let aborted = false;
    const isAborted = () => aborted;
    let inFlight = false;
    let rerun = false;

    const setResult = (value: SpecialistCyclesResult) => {
      useSpecialistCache.getState().put(key, value);
    };
    const isWarm = () => useSpecialistCache.getState().entries[key]?.status === 'done';

    const run = async (soft = false): Promise<void> => {
      if (inFlight) {
        rerun = true;
        return;
      }
      inFlight = true;
      const blank = !soft && !isWarm();
      if (blank) setResult({ cycles: [], status: 'loading', truncated: false });
      try {
        const nowS = Math.floor(nowMs() / 1000);
        const sinceS = windowStart(cal, nowS);
        const beforeS = nowS + BEFORE_SLACK_S;
        const domains: ContractHistoryDomain[] = ['specialist_findings', 'fusion_panels'];
        const read = [];
        for (const domain of domains) {
          read.push(await pageRange(ds, product, domain, sinceS, beforeS, isAborted));
          if (aborted) return;
        }
        const [findings, fusion] = read;
        setResult({
          cycles: buildCycles(
            findings.rows.map(normalizeFinding),
            fusion.rows.map(normalizeFusion),
            [],
          ),
          status: 'done',
          truncated: findings.truncated || fusion.truncated,
        });
      } catch (err) {
        const e = err as { name?: unknown; message?: unknown; reqId?: unknown; code?: unknown };
        console.error('[specialists] query failed', {
          product,
          soft,
          name: e?.name,
          message: e?.message,
          reqId: e?.reqId,
          code: e?.code,
        });
        if (!aborted && blank) setResult({ cycles: [], status: 'error', truncated: false });
      } finally {
        inFlight = false;
        if (rerun && !aborted) {
          rerun = false;
          void run(true);
        }
      }
    };

    const stopGate = onEachConnect(ds, product, () => void run());
    const unsub = ds.subscribe(product, 'SPECIALIST_CYCLE', () => void run(true));
    return () => {
      aborted = true;
      stopGate();
      unsub();
    };
  }, [ds, product, cal, key, nowMs]);

  return cached ?? IDLE;
}
