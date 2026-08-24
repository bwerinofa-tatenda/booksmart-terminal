/**
 * DeltaModule (#m-delta, span 7) — "CUMULATIVE DELTA". Header badge from the 30m
 * row's `delta_state`; body = the shared 7-TF table. Expands to /flow/delta.
 *
 * The badge used to compare the 30m delta against a hardcoded ±300, product-blind
 * and citing a D15 that resolves to the `.gitignore` widening rather than to any
 * decision about delta. The real threshold is the two-thirds quantile of |30m net
 * delta| on each product's own front month (gold 200, ES 480, NQ 290), which only
 * the process holding the template can know. This is now a pure render map: D386.
 */

import { Badge } from '../../../components/Badge';
import { ModuleCard } from '../../../components/ModuleCard';
import type { ProductId } from '../../../products/registry';
import type { DeltaTimeframeRow, DeltaTimeframes } from '../../../types/events';
import { DeltaTable } from '../DeltaTable';

function headerBadge(row: DeltaTimeframeRow | undefined): {
  variant: 'bull' | 'bear' | 'neut';
  text: string;
} {
  // The two neutral cases are NOT the same and must not be merged: no row is
  // no data, while a null state on a present row is a window the backend
  // looked at and could not read.
  if (!row) return { variant: 'neut', text: '—' };
  switch (row.delta_state) {
    case 'BUYERS_PAYING':
      return { variant: 'bull', text: 'BUYERS PAYING' };
    case 'SELLERS_PAYING':
      return { variant: 'bear', text: 'SELLERS PAYING' };
    case 'BALANCED':
      return { variant: 'neut', text: 'BALANCED' };
    default:
      return { variant: 'neut', text: 'WARMING UP' };
  }
}

export function DeltaModule({
  product,
  delta,
}: {
  product: ProductId;
  delta: DeltaTimeframes | null;
}) {
  const badge = headerBadge(delta?.['30m']);
  return (
    <ModuleCard
      title="CUMULATIVE DELTA"
      moduleId="delta"
      span={14}
      detailTo={`/${product}/flow/delta`}
      badge={<Badge variant={badge.variant}>{badge.text}</Badge>}
    >
      <DeltaTable delta={delta} />
    </ModuleCard>
  );
}
