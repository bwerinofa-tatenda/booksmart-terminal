/**
 * SpecialistsPage (§5W2 P12) — the state-of-the-specialists dashboard, the
 * `/{product}/intel/specialists` detail (DetailRoute pattern). Strip: INTEL |
 * SPECIALISTS tabs + a RANGE picker (LIVE = newest cycles + live re-hydrate; RANGE =
 * a historical window paged via `before`). Body (all span12, top→bottom): Panel Now,
 * Fusion strip, Cycle timeline, Health tiles. Clicking a timeline column time-travels
 * Panel Now + the Fusion strip to that cycle; the live-dot / ESC returns to newest.
 * Remounted per product via `key`.
 */

import { useState } from 'react';
import { Navigate, useParams } from 'react-router';
import { EmptyState } from '../../../components/EmptyState';
import { RangePicker, type TimeContext } from '../../../components/RangePicker';
import { isRoutableProduct, type ProductId } from '../../../products/registry';
import { useProductFacts } from '../../../products/productContext';
import { CycleTimeline } from './CycleTimeline';
import { FusionStrip } from './FusionStrip';
import { HealthTiles } from './HealthTiles';
import { IntelTabs } from './IntelTabs';
import { PanelNow } from './PanelNow';
import { useSpecialistCycles } from './useSpecialistCycles';
import './specialists.css';

function SpecialistsDashboard({ product }: { product: ProductId }) {
  const facts = useProductFacts(product);
  const decimals = facts?.price_decimals ?? 2;

  const [ctx, setCtx] = useState<TimeContext>({ mode: 'LIVE' });
  const [selectedKey, setSelectedKey] = useState<string | null>(null);

  const { cycles, status, truncated } = useSpecialistCycles(product, ctx);
  const isRange = ctx.mode === 'RANGE';

  const newest = cycles.length > 0 ? cycles[cycles.length - 1] : null;
  // A stale selection (cycle no longer in the window after a RANGE change) reads as
  // null → the view snaps back to the newest cycle, no dangling highlight.
  const selectedCycle = selectedKey !== null ? cycles.find((c) => c.key === selectedKey) ?? null : null;
  const isLive = selectedCycle === null;
  const shown = selectedCycle ?? newest;

  return (
    <section className="page">
      <div className="dash">
        <div className="strip">
          <span className="title">INTEL · SPECIALISTS</span>
          <IntelTabs product={product} active="specialists" />
          <span style={{ flex: 1 }} />
          {/* No retention map exists for the staging_* tables (P12-0 deviation) → the
              picker is unbounded; the honest bound lands when a coverage row does. */}
          <RangePicker value={ctx} onChange={setCtx} maxDays={null} />
        </div>
        <div className="grid">
          {status === 'error' ? (
            // Distinct from the empty state: a request error (e.g. a RANGE deep-link
            // during a WS cold start rejecting instantly) must NOT read as "not enabled".
            <EmptyState
              title="specialist query failed"
              description="the server dropped or rejected the request — retry the range or reconnect"
            />
          ) : status === 'idle' || status === 'loading' ? (
            <EmptyState title="loading specialist cycles…" description="hydrating the newest panels" />
          ) : (
            <>
              {isRange && truncated && (
                <div className="spc-trunc low num">
                  partial range — showing the newest pages (older cycles truncated)
                </div>
              )}
              <PanelNow cycle={shown} decimals={decimals} isLive={isLive} />
              <FusionStrip cycle={shown} />
              <CycleTimeline
                cycles={cycles}
                selectedKey={selectedCycle?.key ?? null}
                onSelect={setSelectedKey}
                isLive={isLive}
                onReturnLive={() => setSelectedKey(null)}
              />
              <HealthTiles cycles={cycles} />
            </>
          )}
        </div>
      </div>
    </section>
  );
}

export function SpecialistsPage() {
  const { product } = useParams();
  if (!isRoutableProduct(product)) return <Navigate to="/gc/chart" replace />;
  return <SpecialistsDashboard key={product} product={product} />;
}
