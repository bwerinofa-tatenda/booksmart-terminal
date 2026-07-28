/**
 * DeltaModule (#m-delta, span 7) — "CUMULATIVE DELTA". Header badge from the 30m
 * row (D15 floor ±300 → BUYERS/SELLERS PAYING, WARMING UP when the window is
 * under-filled); body = the shared 7-TF table. Expands to /flow/delta.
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
  if (!row) return { variant: 'neut', text: '—' };
  if (row.window_fill_pct < 0.5) return { variant: 'neut', text: 'WARMING UP' };
  if (row.delta >= 300) return { variant: 'bull', text: 'BUYERS PAYING' };
  if (row.delta <= -300) return { variant: 'bear', text: 'SELLERS PAYING' };
  return { variant: 'neut', text: 'BALANCED' };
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
