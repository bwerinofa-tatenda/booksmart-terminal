/**
 * LevelReactionsModule (#m-reactions, span 7) — the live state-machine list: the
 * latest LEVEL_REACTION per `level_price` as "{price} · {kind} {tier}" + a state
 * Badge (TRACKING neut; APPROACH/TEST/REVERSAL_WATCH/BREAK_TEST warn) or terminal
 * outcome Badge (S1 HELD bull, S2 BROKEN bear, S3 TRAP warn, S4 BALANCE neut, S5
 * WATCH neut, S6 PHANTOM muted) + a NAKED tag. Detail = ranged S1–S6 × tier matrix.
 */

import { Badge } from '../../../components/Badge';
import { EmptyState } from '../../../components/EmptyState';
import { ModuleCard } from '../../../components/ModuleCard';
import { fmtPrice } from '../../../products/format';
import type { ProductId } from '../../../products/registry';
import { reactionBadge } from '../levelReactions';
import type { ReactionView } from '../useStructureLive';

function ReactionRow({ r, decimals }: { r: ReactionView; decimals: number }) {
  const badge = reactionBadge(r.state);
  return (
    <div className="lr-row num">
      <b>{fmtPrice(r.levelPrice, decimals)}</b>
      <span className="lr-meta">
        {r.kind} {r.tier}
      </span>
      <span style={{ flex: 1 }} />
      {r.naked && <span className="lr-tag">NAKED</span>}
      <Badge variant={badge.variant} className={badge.cls}>
        {badge.label}
      </Badge>
    </div>
  );
}

export function LevelReactionsModule({
  product,
  reactions,
  decimals,
}: {
  product: ProductId;
  reactions: readonly ReactionView[];
  decimals: number;
}) {
  return (
    <ModuleCard
      title="LEVEL REACTIONS"
      moduleId="reactions"
      span={7}
      detailTo={`/${product}/structure/reactions`}
      badge={<Badge variant="neut" className="num">{reactions.length}</Badge>}
    >
      {reactions.length === 0 ? (
        <EmptyState title="no reactions yet" description="waiting for the first level reaction" />
      ) : (
        <div>
          {reactions.map((r) => (
            <ReactionRow key={r.levelPrice} r={r} decimals={decimals} />
          ))}
        </div>
      )}
    </ModuleCard>
  );
}
