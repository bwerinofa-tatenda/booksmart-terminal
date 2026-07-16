/**
 * `useSpecialistCycles` (§5W2 P12) — the state-of-the-specialists data plane.
 *
 * Hydrates the three P12-0 domains (`specialist_findings` / `fusion_panels` /
 * `staging_market_briefs`) and folds them into per-cycle objects (`buildCycles`).
 * The wire cursor for ALL three is `generated_at` (serialized ISO — coerced back to
 * epoch seconds via the shared `lib/historyRow`, the D-H2 "never assume timestamp"
 * lesson).
 *
 * Two modes mirror the P6 tape idiom:
 *  - LIVE (default): a connection-GATED (D-H1) on-open hydrate of the newest cycles
 *    (`{domain, limit}`, no before/since — the P7–P9 seam that returns the newest
 *    rows on both the mock and the real backend); a live `MARKET_BRIEF` frame
 *    triggers a soft re-hydrate (a brief is written at the end of the same hourly
 *    cycle ⇒ a new panel exists — plan §5W2 P12-0). No new WS topic: `MARKET_BRIEF`
 *    is already on the intel plumbing.
 *  - RANGE: pages older via `before`/`since` (the `generated_at` cursor, multi-page
 *    walk — the P5/P6 pager) over the picker window; no live re-hydrate.
 *
 * NOTE (deviation, logged for review): the directive named `useRangeHistory` as the
 * seam, but that hook is RANGE-only, ungated, and drives before/since from the wall
 * clock — which returns zero rows against the mock's fixed history anchor. The
 * house on-open hydrate is `{domain, limit}` + `onEachConnect` (what the directive
 * ALSO requires: "connectionGate like every P7–P9 hook"), so this composes that seam
 * for LIVE and the `useRangeHistory` pager mechanics for RANGE. `cursorField` is
 * `generated_at` throughout.
 */

import { useEffect, useState } from 'react';
import { useDataSource } from '../../../app/dataSourceContext';
import { isObject } from '../../../lib/guard';
import { historyRowKey, nextHistoryCursor, normalizeHistoryRows } from '../../../lib/historyRow';
import { onEachConnect } from '../../../services/datasource/connectionGate';
import type { ProductId } from '../../../products/registry';
import type { ContractHistoryDomain } from '../../../types/history';
import type { DataSource } from '../../../services/datasource/DataSource';
import type { TimeContext } from '../../../components/RangePicker';
import {
  buildCycles,
  normalizeBrief,
  normalizeFinding,
  normalizeFusion,
  normalizeMech,
  type SpecialistCycle,
} from './specialistCycle';

const CURSOR = 'generated_at';
const MAX_PAGES = 5;
const PAGE_LIMIT = 1000;
// One panel = 6 findings. FINDINGS_LIMIT / 6 ≈ PANEL_LIMIT so the newest findings
// cycles and the newest fusion/brief cycles cover the SAME window (no half-populated
// boundary columns). ~50 cycles = comfortably more than the timeline's default 24.
const FINDINGS_LIMIT = 300;
const PANEL_LIMIT = 50;

type Status = 'idle' | 'loading' | 'done' | 'error';

export interface SpecialistCyclesResult {
  cycles: readonly SpecialistCycle[];
  status: Status;
  truncated: boolean;
}

const IDLE: SpecialistCyclesResult = { cycles: [], status: 'idle', truncated: false };

interface DomainRows {
  rows: Record<string, unknown>[];
  truncated: boolean;
}

/** One connection-gated LIVE read: the newest `limit` rows (no before/since). */
async function fetchLive(
  ds: DataSource,
  product: ProductId,
  domain: ContractHistoryDomain,
  limit: number,
): Promise<DomainRows> {
  const reply = await ds.request(product, 'get_history', { domain, limit });
  const raw = isObject(reply) && Array.isArray(reply.rows) ? (reply.rows as Record<string, unknown>[]) : [];
  return { rows: normalizeHistoryRows(raw, CURSOR), truncated: false };
}

/** Page one domain older over [sinceS, beforeS] via the `generated_at` cursor. */
async function pageRange(
  ds: DataSource,
  product: ProductId,
  domain: ContractHistoryDomain,
  sinceS: number,
  beforeS: number,
  isAborted: () => boolean,
): Promise<DomainRows> {
  let before = beforeS;
  let all: Record<string, unknown>[] = [];
  const seen = new Set<string>();
  let truncated = false;
  for (let page = 0; page < MAX_PAGES; page++) {
    const reply = await ds.request(product, 'get_history', {
      domain,
      before,
      since: sinceS,
      limit: PAGE_LIMIT,
    });
    if (isAborted()) return { rows: [], truncated: false };
    const rawRows = isObject(reply) && Array.isArray(reply.rows) ? (reply.rows as Record<string, unknown>[]) : [];
    if (rawRows.length === 0) break; // empty page = end of history
    const rows = normalizeHistoryRows(rawRows, CURSOR); // ISO generated_at → epoch
    const fresh: Record<string, unknown>[] = [];
    for (let i = 0; i < rows.length; i++) {
      const key = historyRowKey(rawRows[i]);
      if (seen.has(key)) continue; // re-fetched boundary row → drop
      seen.add(key);
      fresh.push(rows[i]);
    }
    if (fresh.length === 0) break; // page re-read only the boundary → end of history
    all = [...fresh, ...all];
    if (page === MAX_PAGES - 1) {
      truncated = true;
      break;
    }
    const next = nextHistoryCursor(rawRows[0], CURSOR);
    if (next === null) break;
    before = next;
  }
  return { rows: all, truncated };
}

export function useSpecialistCycles(product: ProductId, ctx: TimeContext): SpecialistCyclesResult {
  const ds = useDataSource();
  const [result, setResult] = useState<SpecialistCyclesResult>(IDLE);

  const isRange = ctx.mode === 'RANGE';
  const sinceS = isRange ? Math.floor(ctx.start.getTime() / 1000) : 0;
  const beforeS = isRange ? Math.floor(ctx.end.getTime() / 1000) : 0;

  useEffect(() => {
    let aborted = false;
    const isAborted = () => aborted;

    const run = async (soft = false) => {
      if (!soft) setResult({ cycles: [], status: 'loading', truncated: false });
      try {
        const [findings, fusion, briefs, mechs] = isRange
          ? await Promise.all([
              pageRange(ds, product, 'specialist_findings', sinceS, beforeS, isAborted),
              pageRange(ds, product, 'fusion_panels', sinceS, beforeS, isAborted),
              pageRange(ds, product, 'staging_market_briefs', sinceS, beforeS, isAborted),
              pageRange(ds, product, 'mech_directives', sinceS, beforeS, isAborted),
            ])
          : await Promise.all([
              fetchLive(ds, product, 'specialist_findings', FINDINGS_LIMIT),
              fetchLive(ds, product, 'fusion_panels', PANEL_LIMIT),
              fetchLive(ds, product, 'staging_market_briefs', PANEL_LIMIT),
              fetchLive(ds, product, 'mech_directives', PANEL_LIMIT),
            ]);
        if (aborted) return;
        const cycles = buildCycles(
          findings.rows.map(normalizeFinding),
          fusion.rows.map(normalizeFusion),
          briefs.rows.map(normalizeBrief),
          mechs.rows.map(normalizeMech),
        );
        setResult({
          cycles,
          status: 'done',
          truncated: findings.truncated || fusion.truncated || briefs.truncated || mechs.truncated,
        });
      } catch {
        if (!aborted) setResult({ cycles: [], status: 'error', truncated: false });
      }
    };

    if (isRange) {
      void run();
      return () => {
        aborted = true;
      };
    }

    // LIVE: gate the on-open hydrate on connected (D-H1) + re-hydrate on reconnect;
    // a live MARKET_BRIEF soft-refetches the newest cycle (no loading flash).
    const stopGate = onEachConnect(ds, product, () => void run());
    const unsub = ds.subscribe(product, 'MARKET_BRIEF', () => void run(true));
    return () => {
      aborted = true;
      stopGate();
      unsub();
    };
  }, [ds, product, isRange, sinceS, beforeS]);

  return result;
}
