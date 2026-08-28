/**
 * Panel Now (#m-panel-now, span12) — the CURRENT cycle (or the time-travel
 * selection) as cards: ONE FLOW super-card (SVI + CUM-DELTA sub-cells collapsed to
 * one fused vote badge from `flow_vote`) then the four dimension cards
 * (BOOK-LIQUIDITY / VOLUME-PROFILE / LARGE-PRINTS / OPTIONS/GAMMA). Read-only; no
 * per-card routes. A `degraded` finding dims its card and shows the failure_class.
 */

import { Badge } from '../../../components/Badge';
import { EmptyState } from '../../../components/EmptyState';
import { ModuleCard } from '../../../components/ModuleCard';
import { fmtPrice } from '../../../products/format';
import {
  biasGlyph,
  biasVariant,
  DIMENSION_CARDS,
  isNotBuilt,
  type FlowVote,
  type SpecialistCycle,
  type SpecialistFinding,
} from './specialistCycle';

function FindingBody({ finding, decimals }: { finding: SpecialistFinding; decimals: number }) {
  return (
    <>
      <div className="spc-card-state num">{finding.state ?? '—'}</div>
      {finding.oneLine !== null && finding.oneLine !== '' && (
        <p className="spc-oneline" title={finding.oneLine}>
          {finding.oneLine}
        </p>
      )}
      <div className="spc-card-foot">
        {finding.primaryLevel !== null && (
          <span className="spc-level num">
            {fmtPrice(finding.primaryLevel, decimals)}
            {finding.primaryLevelRole !== null ? ` ${finding.primaryLevelRole}` : ''}
          </span>
        )}
        {/* The one-line above already says a rule is missing, so the badge states
            it once and quietly rather than restating it in snake_case and red. */}
        {isNotBuilt(finding) ? (
          <Badge variant="neut" className="spc-degraded-badge">
            NOT BUILT
          </Badge>
        ) : (
          finding.degraded && (
            <Badge variant="bear" className="spc-degraded-badge">
              DEGRADED{finding.failureClass !== null ? ` · ${finding.failureClass}` : ''}
            </Badge>
          )
        )}
      </div>
    </>
  );
}

function DimensionCard({
  label,
  finding,
  decimals,
}: {
  label: string;
  finding: SpecialistFinding | undefined;
  decimals: number;
}) {
  const bias = finding?.bias ?? null;
  // Not-built is exempt from the fade: it never clears, so fading it would leave the
  // one-line permanently at 55% on the one card where the sentence IS the content.
  const faded = finding?.degraded === true && !isNotBuilt(finding);
  return (
    <div className={`spc-card${faded ? ' spc-is-degraded' : ''}`}>
      <div className="spc-card-head">
        <span className="spc-card-key">{label}</span>
        <Badge variant={biasVariant(bias)} className="num">
          {biasGlyph(bias)} {bias ?? '—'}
        </Badge>
      </div>
      {finding !== undefined ? (
        <FindingBody finding={finding} decimals={decimals} />
      ) : (
        <div className="spc-card-empty low">no reading</div>
      )}
    </div>
  );
}

function fusedVoteLabel(fv: FlowVote | null): string {
  if (fv === null) return '—';
  const dir = fv.direction ?? 'NEUTRAL';
  return fv.agreement !== null ? `${dir} · ${fv.agreement}` : dir;
}

function FlowSuperCard({
  cycle,
  decimals,
}: {
  cycle: SpecialistCycle;
  decimals: number;
}) {
  const svi = cycle.findings.get('svi');
  const cumDelta = cycle.findings.get('cumulative_delta');
  const fv = cycle.fusion?.flowVote ?? null;
  // The fused vote badge reflects flow_vote.direction (0-vote ⇒ neutral glyph).
  const voteBias = fv !== null && fv.vote !== null && fv.vote > 0 ? 'LONG' : fv !== null && fv.vote !== null && fv.vote < 0 ? 'SHORT' : fv?.direction ?? null;
  return (
    <div className="spc-flowcard">
      <div className="spc-card-head" title={fv?.quality ?? undefined}>
        <span className="spc-card-key">FLOW</span>
        <Badge variant={biasVariant(voteBias)} className="num">
          {biasGlyph(voteBias)} {fusedVoteLabel(fv)}
        </Badge>
      </div>
      <div className="spc-flow-legs">
        <div className={`spc-subcell${svi?.degraded ? ' spc-is-degraded' : ''}`}>
          <div className="spc-card-head">
            <span className="spc-card-key">SVI</span>
            <Badge variant={biasVariant(svi?.bias ?? null)} className="num">
              {biasGlyph(svi?.bias ?? null)} {svi?.bias ?? '—'}
            </Badge>
          </div>
          {svi !== undefined ? (
            <FindingBody finding={svi} decimals={decimals} />
          ) : (
            <div className="spc-card-empty low">no reading</div>
          )}
        </div>
        <div className={`spc-subcell${cumDelta?.degraded ? ' spc-is-degraded' : ''}`}>
          <div className="spc-card-head">
            <span className="spc-card-key">CUM-DELTA</span>
            <Badge variant={biasVariant(cumDelta?.bias ?? null)} className="num">
              {biasGlyph(cumDelta?.bias ?? null)} {cumDelta?.bias ?? '—'}
            </Badge>
          </div>
          {cumDelta !== undefined ? (
            <FindingBody finding={cumDelta} decimals={decimals} />
          ) : (
            <div className="spc-card-empty low">no reading</div>
          )}
        </div>
      </div>
    </div>
  );
}

export function PanelNow({
  cycle,
  decimals,
  isLive,
}: {
  cycle: SpecialistCycle | null;
  decimals: number;
  isLive: boolean;
}) {
  return (
    <ModuleCard
      title={isLive ? 'PANEL NOW' : 'PANEL · TIME-TRAVEL'}
      moduleId="panel-now"
      span={12}
    >
      {cycle === null ? (
        <EmptyState
          title="no specialist cycles yet"
          description="the specialist runtime writes one panel per hourly cycle while the market is open (the production bias path — no flag gates it)"
        />
      ) : (
        <div className="spc-panel-grid">
          <FlowSuperCard cycle={cycle} decimals={decimals} />
          {DIMENSION_CARDS.map((d) => (
            <DimensionCard key={d.key} label={d.label} finding={cycle.findings.get(d.key)} decimals={decimals} />
          ))}
        </div>
      )}
    </ModuleCard>
  );
}
