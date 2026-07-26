/**
 * /options/uoa detail (§5 P8) — LIVE / RANGE UOA feed.
 *  - LIVE  = the live source-local-deduped feed (useOptionsLive).
 *  - RANGE = ranged `uoa` via useRangeHistory, parsed into the same UoaRow shape and
 *    rendered through the shared UoaFeed (severity/dte/moneyness chips). RangePicker
 *    maxDays 365 (uoa retention). Keyed on `underlying` SERVER-SIDE (D-H3): the client
 *    sends no instrument — `HistoryApi._resolve_key` → `_active_root()` supplies this
 *    product process's underlying (history_api.py:775-799); this layer injects nothing.
 *
 * The `uoa` wire cursor is `timestamp` (the serializer names `row.ts` → "timestamp") —
 * passed explicitly so RANGE paging advances past page 1. Dedup is source-local (D-H9:
 * live `event_id` ≠ history-derived id until P8-0 — FLAGGED).
 *
 * The LIVE pane carries the SAME `useUoaSeed` hydrate the dashboard module got in B15b.
 * It was live-only here, so with the market shut this route — the one the module's
 * "full feed →" footer now points at — rendered "no UOA prints yet" over a database
 * holding thousands of rows. Uncapped, unlike the module: reading them all is the whole
 * reason to be on this page.
 */

import { useMemo, useState } from 'react';
import { Link, Navigate, useParams } from 'react-router';
import { Badge } from '../../../components/Badge';
import { EmptyState } from '../../../components/EmptyState';
import { RangePicker, type TimeContext } from '../../../components/RangePicker';
import { isRoutableProduct, type ProductId } from '../../../products/registry';
import { useRangeHistory } from '../../flow/useRangeHistory';
import { UoaFeed } from '../UoaFeed';
import { mergeUoaRows, parseUoaRow, type UoaRow } from '../optionsLogic';
import { useOptionsLive } from '../useOptionsLive';
import { useUoaSeed } from '../useOptionsHistory';
import '../options.css';

function UoaRange({ range }: { range: ReturnType<typeof useRangeHistory> }) {
  const rows = useMemo<UoaRow[]>(() => {
    const out: UoaRow[] = [];
    for (const raw of range.rows) {
      const row = parseUoaRow(raw);
      if (row) out.push(row);
    }
    // newest-first for the feed
    return out.reverse();
  }, [range.rows]);

  if (range.status === 'error') {
    return <EmptyState title="range query failed" description="the server dropped or rejected the request — retry the range" />;
  }
  return (
    <div className="mod">
      <header>
        <span className="t">UOA · RANGE</span>
        {range.truncated && (
          <Badge variant="neut" className="warn">
            TRUNCATED TO 5 PAGES
          </Badge>
        )}
      </header>
      <div className="body">
        <UoaFeed rows={rows} emptyTitle="no UOA prints in range" />
      </div>
    </div>
  );
}

function UoaDetailInner({ product }: { product: ProductId }) {
  const [ctx, setCtx] = useState<TimeContext>({ mode: 'LIVE' });
  const isLive = ctx.mode === 'LIVE';
  const live = useOptionsLive(product, isLive);
  const seed = useUoaSeed(product, isLive);
  const liveRows = mergeUoaRows(live.uoa, seed.rows);
  // `uoa` wire cursor = `timestamp` (serializer maps `row.ts` → "timestamp"); pass it
  // explicitly (NOT the DB `ts` column) so RANGE paging advances past page 1.
  const range = useRangeHistory(product, 'uoa', ctx, undefined, 'timestamp');

  return (
    <section className="page">
      <div className="dash">
        <div className="strip">
          <span className="title">OPTIONS · UOA</span>
          <Link className="chip" to={`/${product}/options`}>
            ← OPTIONS
          </Link>
          <span style={{ flex: 1 }} />
          <RangePicker value={ctx} onChange={setCtx} maxDays={365} />
        </div>
        <div className="op-detail-body">
          {isLive ? (
            <div className="mod">
              <header>
                <span className="t">UOA · LIVE</span>
              </header>
              <div className="body">
                <UoaFeed rows={liveRows} emptyTitle="no UOA prints yet" />
              </div>
            </div>
          ) : (
            <UoaRange range={range} />
          )}
        </div>
      </div>
    </section>
  );
}

export function UoaDetail() {
  const { product } = useParams();
  if (!isRoutableProduct(product)) return <Navigate to="/gc/chart" replace />;
  return <UoaDetailInner key={product} product={product} />;
}
