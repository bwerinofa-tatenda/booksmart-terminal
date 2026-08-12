/**
 * Fusion strip (#m-fusion, span12) — the fused-panel read for the current (or
 * time-travel) cycle: `dominant_side` badge · `dimensions_aligned` as 4 pips · a
 * two-sided long/short alignment bar · the flow `agreement` label · a co-located
 * badge when `shared_level_weight > 1` · a directive badge from the cycle's
 * staging brief (✓ ok / ⟳ repaired, and `LLM n / code n` from the brain vs code
 * dimension counts — red when they disagree).
 */

import { Badge } from '../../../components/Badge';
import { ModuleCard } from '../../../components/ModuleCard';
import { biasVariant, type SpecialistCycle } from './specialistCycle';

// One pip per votable dimension: FLOW plus the three keys in `fusion._DIM_OF_KEY`
// (BOOK-LIQUIDITY / OPTIONS-GAMMA / LARGE-PRINTS). `dimensions_aligned` is
// `floor(max(long_tally, short_tally))`, so it cannot exceed this.
const PIP_COUNT = 4;

function Pips({ filled }: { filled: number }) {
  const n = Math.max(0, Math.min(PIP_COUNT, filled));
  return (
    <span className="spc-pips" title={`${n} / ${PIP_COUNT} dimensions aligned`}>
      {Array.from({ length: PIP_COUNT }, (_, i) => (
        <span key={i} className={`spc-pip${i < n ? ' on' : ''}`} />
      ))}
    </span>
  );
}

function AlignmentBar({ long, short }: { long: number | null; short: number | null }) {
  const l = long ?? 0;
  const s = short ?? 0;
  const total = l + s;
  const longPct = total > 0 ? (l / total) * 100 : 50;
  const shortPct = total > 0 ? (s / total) * 100 : 50;
  return (
    <div className="spc-align" title={`long ${l.toFixed(1)} · short ${s.toFixed(1)}`}>
      <span className="spc-align-lbl num dn">{s.toFixed(1)}</span>
      <div className="spc-align-bar">
        <div className="spc-align-short" style={{ width: `${shortPct}%` }} />
        <div className="spc-align-long" style={{ width: `${longPct}%` }} />
      </div>
      <span className="spc-align-lbl num up">{l.toFixed(1)}</span>
    </div>
  );
}

function DirectiveBadge({ cycle }: { cycle: SpecialistCycle }) {
  const brief = cycle.brief;
  if (brief === null) return <span className="spc-directive low num">DIRECTIVE —</span>;
  const llm = brief.dimensionsAligned;
  const code = brief.codeDimensionsAligned;
  const mismatch = llm !== null && code !== null && llm !== code;
  const mark = brief.directiveRepaired === true ? '⟳' : brief.directiveOk === true ? '✓' : '✗';
  const variant = brief.directiveRepaired === true ? 'neut' : brief.directiveOk === true ? 'bull' : 'bear';
  return (
    <span className="spc-directive num">
      <Badge variant={variant} className={brief.directiveRepaired === true ? 'warn' : undefined}>
        {mark} DIRECTIVE
      </Badge>
      <span className={`spc-dircount num${mismatch ? ' spc-mismatch' : ''}`} title="LLM vs code dimension count">
        LLM {llm ?? '—'} / code {code ?? '—'}
      </span>
    </span>
  );
}

export function FusionStrip({ cycle }: { cycle: SpecialistCycle | null }) {
  const fusion = cycle?.fusion ?? null;
  return (
    <ModuleCard title="FUSION" moduleId="fusion" span={12}>
      {cycle === null || fusion === null ? (
        <div className="spc-fusion-empty low">no fused panel for this cycle</div>
      ) : (
        <div className="spc-fusion-row">
          <Badge variant={biasVariant(fusion.dominantSide)} className="num spc-dominant">
            {fusion.dominantSide ?? 'NEUTRAL'}
          </Badge>
          <Pips filled={fusion.dimensionsAligned ?? 0} />
          <AlignmentBar long={fusion.longAlignmentScore} short={fusion.shortAlignmentScore} />
          {fusion.flowVote?.agreement !== null && fusion.flowVote?.agreement !== undefined && (
            <span className="spc-agreement num">{fusion.flowVote.agreement}</span>
          )}
          {/* Observable, not a multiplier: since A4 volume_profile is not a votable
              dimension, so co-location weights nothing. It still says where the
              evidence is standing, which is why it is worth a badge. */}
          {fusion.sharedLevelWeight !== null && fusion.sharedLevelWeight > 1 && (
            <span title="volume profile and book liquidity rest on the same level (context, not a vote)">
              <Badge variant="neut" className="num spc-colocated">
                VP·BOOK CO-LOCATED
              </Badge>
            </span>
          )}
          <span className="sp" style={{ flex: 1 }} />
          <DirectiveBadge cycle={cycle} />
        </div>
      )}
    </ModuleCard>
  );
}
