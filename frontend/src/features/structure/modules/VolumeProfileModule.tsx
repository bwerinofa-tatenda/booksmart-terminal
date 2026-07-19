/**
 * VolumeProfileModule (#m-profile, span 5) — histogram bins from the PERSISTED
 * snapshot (`get_history volume_profile` `price_buckets`; the LIVE 30s VOLUME_PROFILE
 * event has NO bins), POC/VAH/VAL markers + session hi/lo + `value_area_pct` +
 * `prior_day` + `hvns` kv from the LIVE event. Header badge "VA {pct}%". No snapshot →
 * EmptyState in the histogram area while the live kv still renders. Detail = day browser.
 */

import { Badge } from '../../../components/Badge';
import { EmptyState } from '../../../components/EmptyState';
import { ModuleCard } from '../../../components/ModuleCard';
import { Histogram } from '../../../components/micro/Histogram';
import { fmtCompact, fmtDeltaFull, fmtPrice } from '../../../products/format';
import type { ProductId } from '../../../products/registry';
import type { VpView } from '../useStructureLive';
import type { VolumeProfileSnapshot } from '../useStructureHistory';

/** value_area_pct is a 0–1 fraction on the wire (mock 0.7 → "70%"); FLAGGED. */
function vaBadge(pct: number | null): string {
  return pct === null ? 'VA —' : `VA ${Math.round(pct * 100)}%`;
}

function snapshotDate(date: number | null): string | null {
  if (date === null) return null;
  return new Date(date * 1000).toISOString().slice(0, 10);
}

export function VolumeProfileModule({
  product,
  vp,
  snapshot,
  decimals,
}: {
  product: ProductId;
  vp: VpView | null;
  snapshot: VolumeProfileSnapshot;
  decimals: number;
}) {
  const dateLabel = snapshotDate(snapshot.date);
  return (
    <ModuleCard
      title="VOLUME PROFILE"
      moduleId="profile"
      span={5}
      detailTo={`/${product}/structure/profile`}
      badge={<Badge variant="neut" className="num">{vaBadge(vp?.valueAreaPct ?? null)}</Badge>}
    >
      {snapshot.bins.length > 0 ? (
        <>
          <Histogram
            bins={snapshot.bins}
            poc={vp?.poc ?? snapshot.poc ?? undefined}
            vah={vp?.vah ?? snapshot.vah ?? undefined}
            val={vp?.val ?? snapshot.val ?? undefined}
            height={180}
            decimals={decimals}
          />
          {dateLabel && <div className="vp-asof">SNAPSHOT · {dateLabel}</div>}
        </>
      ) : (
        <EmptyState
          title="no persisted profile yet"
          description={snapshot.status === 'loading' ? 'loading snapshot…' : 'live value area still renders below'}
        />
      )}

      <div className="st-kv" style={{ marginTop: 8 }}>
        <div><span>POC</span><b className="num">{fmtPrice(vp?.poc ?? snapshot.poc, decimals)}</b></div>
        <div><span>SESSION HI</span><b className="num">{fmtPrice(vp?.sessionHigh ?? snapshot.sessionHigh, decimals)}</b></div>
        <div><span>VAH</span><b className="num">{fmtPrice(vp?.vah ?? snapshot.vah, decimals)}</b></div>
        <div><span>SESSION LO</span><b className="num">{fmtPrice(vp?.sessionLow ?? snapshot.sessionLow, decimals)}</b></div>
        <div><span>VAL</span><b className="num">{fmtPrice(vp?.val ?? snapshot.val, decimals)}</b></div>
        <div><span>PD POC</span><b className="num">{fmtPrice(vp?.priorDay?.poc ?? null, decimals)}</b></div>
        <div><span>PD VAH</span><b className="num">{fmtPrice(vp?.priorDay?.vah ?? null, decimals)}</b></div>
        <div><span>PD VAL</span><b className="num">{fmtPrice(vp?.priorDay?.val ?? null, decimals)}</b></div>
      </div>

      {vp && vp.hvns.length > 0 && (
        <div className="vp-hvns">
          <div className="vp-asof">HVNs</div>
          {vp.hvns.map((h, i) => (
            <div className="hvn num" key={`${h.price}-${i}`}>
              <span>{fmtPrice(h.price, decimals)}</span>
              <span>{fmtCompact(h.volume)}</span>
              <span>{fmtDeltaFull(h.delta)}</span>
            </div>
          ))}
        </div>
      )}
    </ModuleCard>
  );
}
