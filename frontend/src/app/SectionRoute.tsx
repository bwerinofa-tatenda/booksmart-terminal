import { Navigate, useParams } from 'react-router';
import { EmptyState } from '../components/EmptyState';
import { SummaryStrip } from '../components/SummaryStrip';
import { KillzoneChip } from '../shell/KillzoneChip';
import { marketStripProps, useMarketState } from '../shell/useMarketState';
import { ChartPage } from '../features/chart/ChartPage';
import { FlowPage } from '../features/flow/FlowPage';
import { TapePage } from '../features/orderflow/TapePage';
import { StructurePage } from '../features/structure/StructurePage';
import { OptionsPage } from '../features/options/OptionsPage';
import { IntelPage } from '../features/intel/IntelPage';
import { isRoutableProduct } from '../products/registry';
import { isSectionId, SECTIONS } from './sections';

/** `/{product}/{section}` (D3): validates params — unknown product/section (or a
 *  disabled product, D4 "not routable") redirects to /gc/chart. The section body
 *  stays the P0 placeholder until its feature phase; P3 adds the sticky summary
 *  strip carrying the killzone chip (D14) — the LAST chip before `.live`. */
export function SectionRoute() {
  const { product, section } = useParams();
  if (!isRoutableProduct(product) || !isSectionId(section)) {
    return <Navigate to="/gc/chart" replace />;
  }
  const def = SECTIONS.find((s) => s.id === section);
  if (!def) return <Navigate to="/gc/chart" replace />;
  // Built feature sections; the rest stay placeholders until their phase.
  if (section === 'chart') return <ChartPage />;
  if (section === 'flow') return <FlowPage />;
  if (section === 'orderflow') return <TapePage />;
  if (section === 'structure') return <StructurePage />;
  if (section === 'options') return <OptionsPage />;
  if (section === 'intel') return <IntelPage />;
  return <PlaceholderSection def={def} product={product} />;
}

/** Placeholder body for not-yet-built sections — a separate component so the
 *  market-state hook sits above SectionRoute's early returns (rules of hooks). */
function PlaceholderSection({ def, product }: { def: (typeof SECTIONS)[number]; product: string }) {
  const market = useMarketState();
  const Icon = def.icon;
  return (
    <section className="page">
      <div className="dash">
        <SummaryStrip title={def.title} {...marketStripProps(market)}>
          {/* key by product so the chip remounts fresh on switch (no stale name) */}
          <KillzoneChip key={product} />
        </SummaryStrip>
        <EmptyState
          icon={<Icon size={15} strokeWidth={1.6} />}
          title={def.title}
          description={def.description}
          chips={def.chips}
          note={`SPECCED IN THE SPRINT PLAN — BUILDS IN ${def.phase}`}
        />
      </div>
    </section>
  );
}
