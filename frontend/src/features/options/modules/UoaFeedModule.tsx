/**
 * UoaFeedModule (#m-uoa, span 7) — "UNUSUAL OPTIONS ACTIVITY". Live UOA feed (source-
 * local deduped) + severity/dte/moneyness filter chips (UoaFeed). `UOA_STATUS.degraded`
 * → a warn banner atop the module listing `supported_signals`. Expands to /options/uoa
 * (ranged UOA + RangePicker).
 */

import { ModuleCard } from '../../../components/ModuleCard';
import type { ProductId } from '../../../products/registry';
import { UoaFeed } from '../UoaFeed';
import type { UoaStatusView } from '../useOptionsLive';
import type { UoaRow } from '../optionsLogic';

export function UoaFeedModule({
  product,
  rows,
  status,
}: {
  product: ProductId;
  rows: readonly UoaRow[];
  status: UoaStatusView | null;
}) {
  const degraded = status?.degraded === true;
  return (
    <ModuleCard title="UNUSUAL OPTIONS ACTIVITY" moduleId="uoa" span={7} detailTo={`/${product}/options/uoa`}>
      {degraded && (
        <div className="op-degraded warn">
          UOA FEED DEGRADED{status?.message ? ` · ${status.message}` : ''}
          {status && status.supportedSignals.length > 0 && (
            <span className="op-degraded-sig"> · supported: {status.supportedSignals.join(', ')}</span>
          )}
        </div>
      )}
      <UoaFeed rows={rows} emptyTitle="no UOA prints yet" />
    </ModuleCard>
  );
}
