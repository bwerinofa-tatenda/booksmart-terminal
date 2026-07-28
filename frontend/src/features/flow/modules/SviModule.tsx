/**
 * SviModule (#m-svi, span 5) — "SVI · FLOW REGIME". Header badge from the LOCKED
 * render map; body = the shared gauges + kv + BUCKET VOL. Expands to /flow/svi.
 */

import { ModuleCard } from '../../../components/ModuleCard';
import type { ProductId } from '../../../products/registry';
import { SviBadge, SviBody } from '../SviBody';
import type { SviView } from '../useFlowLive';

export function SviModule({ product, svi }: { product: ProductId; svi: SviView | null }) {
  return (
    <ModuleCard
      title="SVI · FLOW REGIME"
      moduleId="svi"
      span={10}
      detailTo={`/${product}/flow/svi`}
      badge={<SviBadge regime={svi?.regime ?? null} />}
    >
      <SviBody svi={svi} />
    </ModuleCard>
  );
}
