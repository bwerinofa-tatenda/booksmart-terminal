/**
 * IntelPage (§5 P9): a sticky SummaryStrip (INTEL; the LATEST BRIEF chip and the
 * killzone) over BriefsReader (#m-briefs, span 12). No detail routes: the section IS
 * the detail. Remounted per product via `key`. A 1s clock advances the brief-age labels.
 */

import { useEffect, useState } from 'react';
import { Chip } from '../../components/Chip';
import { SummaryStrip } from '../../components/SummaryStrip';
import { marketStripProps, useMarketState } from '../../shell/useMarketState';
import { KillzoneChip } from '../../shell/KillzoneChip';
import { useProduct } from '../../products/productContext';
import type { ProductId } from '../../products/registry';
import { BriefsReader } from './BriefsReader';
import { IntelTabs } from './specialists/IntelTabs';
import { ageLabel } from './format';
import { useBriefs } from './useBriefs';
import './intel.css';
import './specialists/specialists.css';

function IntelDashboard({ product }: { product: ProductId }) {
  const briefs = useBriefs(product);

  const [nowMs, setNowMs] = useState(() => Date.now());
  useEffect(() => {
    const id = setInterval(() => setNowMs(Date.now()), 1000);
    return () => clearInterval(id);
  }, []);

  const latestBrief = briefs.list[0] ?? null;
  const latestBriefChip = latestBrief
    ? `${ageLabel(latestBrief.createdAt, nowMs)} · ${latestBrief.briefType}`
    : '—';

  const market = useMarketState();

  return (
    <section className="page">
      <div className="dash">
        <SummaryStrip title="INTEL" {...marketStripProps(market)}>
          <IntelTabs product={product} active="intel" />
          <Chip k="LATEST BRIEF" goto="m-briefs">
            {latestBriefChip}
          </Chip>
          <KillzoneChip key={product} />
        </SummaryStrip>
        <div className="grid">
          <BriefsReader briefs={briefs} nowMs={nowMs} />
        </div>
      </div>
    </section>
  );
}

export function IntelPage() {
  const { active } = useProduct();
  return <IntelDashboard key={active} product={active} />;
}
