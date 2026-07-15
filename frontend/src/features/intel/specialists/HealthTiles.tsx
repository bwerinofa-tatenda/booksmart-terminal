/**
 * Health tiles (#m-spec-health, span12) — per-specialist aggregates over the last 24
 * CYCLES (NOT a 24h span — catch-up / manual briefs make >1 cycle/hour), computed
 * CLIENT-side from the fetched findings: degrade %, avg
 * `latency_ms`, max `retry_count`, and the latest provider/model tag. Tile idiom
 * from the P6 stat tiles.
 */

import { EmptyState } from '../../../components/EmptyState';
import { ModuleCard } from '../../../components/ModuleCard';
import { aggregateHealth, type SpecialistCycle } from './specialistCycle';

const HEALTH_WINDOW_CYCLES = 24;
const EMDASH = '—';

function pctText(v: number | null): string {
  return v === null ? EMDASH : `${Math.round(v)}%`;
}

function latText(v: number | null): string {
  return v === null ? EMDASH : `${(v / 1000).toFixed(1)}s`;
}

export function HealthTiles({ cycles }: { cycles: readonly SpecialistCycle[] }) {
  const window = cycles.slice(-HEALTH_WINDOW_CYCLES);
  const findings = window.flatMap((c) => [...c.findings.values()]);
  const rows = aggregateHealth(findings);

  return (
    <ModuleCard title="SPECIALIST HEALTH" moduleId="spec-health" span={12}>
      {rows.length === 0 ? (
        <EmptyState title="no findings in range" description="health aggregates fill as cycles run" />
      ) : (
        <div className="spc-health-grid">
          {rows.map((r) => {
            const hot = r.degradePct !== null && r.degradePct >= 25;
            return (
              <div key={r.specialistKey} className="spc-htile">
                <div className="spc-htile-head">
                  <span className="spc-htile-key">{r.specialistKey.replace(/_/g, ' ')}</span>
                  <span className="spc-htile-n low num">{r.total}×</span>
                </div>
                <div className="spc-htile-metrics num">
                  <div>
                    <span className="low">DEGRADE</span>
                    <b className={hot ? 'dn' : undefined}>{pctText(r.degradePct)}</b>
                  </div>
                  <div>
                    <span className="low">AVG LAT</span>
                    <b>{latText(r.avgLatencyMs)}</b>
                  </div>
                  <div>
                    <span className="low">MAX RETRY</span>
                    <b>{r.maxRetryCount ?? EMDASH}</b>
                  </div>
                </div>
                <div className="spc-htile-tags">
                  {r.provider !== null && <span className="spc-htile-tag num">{r.provider}</span>}
                  {r.model !== null && <span className="spc-htile-tag num">{r.model}</span>}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </ModuleCard>
  );
}
