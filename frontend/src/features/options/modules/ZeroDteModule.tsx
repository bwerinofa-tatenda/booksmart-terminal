/**
 * ZeroDteModule (#m-0dte, span 5) — "0DTE FOCUS". Body = the 0dte bucket ladder + its
 * hedging gauges (ComponentGauges) + a `pc_ratio` kv. When the top-level `gex_basis ∈
 * {volume, volume_fallback}` a warn chip "GEX weighted by VOLUME (low OI coverage)"
 * renders (dealers' surface is volume-derived, discount it). An ABSENT 0dte bucket →
 * EmptyState "no 0DTE chain today" (absent-key rule §4.3).
 */

import { ModuleCard } from '../../../components/ModuleCard';
import { EmptyState } from '../../../components/EmptyState';
import { LadderBars } from '../../../components/micro/LadderBars';
import { ComponentGauges } from '../ComponentGauges';
import type { LadderSnapshot } from '../useOptionsLive';

const VOLUME_BASIS = new Set(['volume', 'volume_fallback']);
const EMDASH = '—';

export function ZeroDteModule({ ladder, decimals }: { ladder: LadderSnapshot; decimals: number }) {
  const bucket = ladder.buckets?.['0dte'];
  const volumeWeighted = ladder.gexBasis !== null && VOLUME_BASIS.has(ladder.gexBasis);

  return (
    <ModuleCard title="0DTE FOCUS" moduleId="0dte" span={5}>
      {volumeWeighted && (
        <div className="op-warnchip warn">GEX weighted by VOLUME (low OI coverage)</div>
      )}
      {bucket ? (
        <>
          <LadderBars
            rows={bucket.ladder.map((r) => ({ strike: r.strike, value: r.gex }))}
            callWall={bucket.call_wall?.strike}
            putWall={bucket.put_wall?.strike}
            zeroGamma={bucket.zero_gamma ?? undefined}
            decimals={decimals}
            height={160}
          />
          <div className="op-kv" style={{ marginTop: 8 }}>
            <div>
              <span>P/C</span>
              <b className="num">{bucket.pc_ratio.toFixed(2)}</b>
            </div>
          </div>
          <div style={{ marginTop: 8 }}>
            <ComponentGauges hedging={bucket.hedging} />
          </div>
        </>
      ) : (
        <EmptyState title="no 0DTE chain today" description={`the engine omitted the 0dte bucket${ladder.ts === null ? '' : ' this cycle'}`} note={EMDASH} />
      )}
    </ModuleCard>
  );
}
