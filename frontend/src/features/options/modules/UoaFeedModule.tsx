/**
 * UoaFeedModule (#m-uoa, span 7) — "UNUSUAL OPTIONS ACTIVITY". Live UOA feed (source-
 * local deduped) + severity/dte/moneyness filter chips (UoaFeed). `UOA_STATUS.degraded`
 * → a warn banner atop the module listing `supported_signals`. Expands to /options/uoa
 * (ranged UOA + RangePicker).
 *
 * The dashboard body is CAPPED and scrolls; the detail route is where the whole feed
 * lives (the footer states the count it dropped and links there). The header carries the
 * bias split over the last 100 prints (UoaBiasSplit) — a read of the feed as a whole,
 * which the 25 visible rows cannot give.
 */

import { ModuleCard } from '../../../components/ModuleCard';
import type { ProductId } from '../../../products/registry';
import { UoaBiasSplit } from '../UoaBiasSplit';
import { UoaFeed } from '../UoaFeed';
import type { UoaStatusView } from '../useOptionsLive';
import type { UoaRow } from '../optionsLogic';

/** Rows the dashboard module renders. The hydrate alone seeds 250 (`useUoaSeed`), which
 *  unbounded made this one module taller than the whole rest of the page. */
const MODULE_ROWS = 25;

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
    <ModuleCard
      title="UNUSUAL OPTIONS ACTIVITY"
      moduleId="uoa"
      span={7}
      detailTo={`/${product}/options/uoa`}
      badge={<UoaBiasSplit rows={rows} />}
    >
      {degraded && (
        <div className="op-degraded warn">
          UOA FEED DEGRADED{status?.message ? ` · ${status.message}` : ''}
          {status && status.supportedSignals.length > 0 && (
            <span className="op-degraded-sig"> · supported: {status.supportedSignals.join(', ')}</span>
          )}
        </div>
      )}
      <UoaFeed
        rows={rows}
        emptyTitle="no UOA prints yet"
        limit={MODULE_ROWS}
        moreTo={`/${product}/options/uoa`}
      />
    </ModuleCard>
  );
}
