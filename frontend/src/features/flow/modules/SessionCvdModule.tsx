/**
 * SessionCvdModule (#m-cvd, span 12) — "SESSION CVD". Sparkline + header badge from
 * `full_session_cvd` (§4.3 extension field — NEVER the legacy `session_cvd`).
 * KILLZONE stat = `killzone_cvd` + the current session name; PRIOR SESSION = the
 * previous killzone's closing window CVD, read from `session_cvd` history on mount
 * (see `useFlowLive` — there is no wire field for it).
 * The sparkline is LIVE-only (§4.9 history exclusion).
 */

import { Badge } from '../../../components/Badge';
import { ModuleCard } from '../../../components/ModuleCard';
import { Sparkline } from '../../../components/micro/Sparkline';
import { fmtDeltaCompact } from '../../../products/format';

function signClass(v: number | null): string {
  return v == null ? '' : v < 0 ? 'dn' : 'up';
}

export function SessionCvdModule({
  fullCvd,
  killzoneCvd,
  killzone,
  cvdSeries,
  priorSessionCvd,
}: {
  fullCvd: number | null;
  killzoneCvd: number | null;
  killzone: string | null;
  cvdSeries: readonly number[];
  priorSessionCvd: number | null;
}) {
  const badgeVariant = fullCvd == null ? 'neut' : fullCvd < 0 ? 'bear' : 'bull';
  return (
    <ModuleCard
      title="SESSION CVD"
      moduleId="cvd"
      span={12}
      badge={
        <Badge variant={badgeVariant} className="num">
          {fmtDeltaCompact(fullCvd)}
        </Badge>
      }
    >
      <Sparkline data={cvdSeries} height={46} color="auto" />
      <div className="kv" style={{ marginTop: 8 }}>
        <div>
          <span>KILLZONE · {killzone ?? '—'}</span>
          <b className={`num ${signClass(killzoneCvd)}`}>{fmtDeltaCompact(killzoneCvd)}</b>
        </div>
        <div>
          <span>PRIOR SESSION</span>
          <b className={`num ${signClass(priorSessionCvd)}`}>{fmtDeltaCompact(priorSessionCvd)}</b>
        </div>
      </div>
    </ModuleCard>
  );
}
