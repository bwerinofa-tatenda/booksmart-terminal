import { Navigate, useParams } from 'react-router';
import { EmptyState } from '../components/EmptyState';
import { isRoutableProduct } from '../products/registry';
import { isSectionId, SECTIONS } from './sections';

/** `/{product}/{section}` (D3): validates params — unknown product/section (or a
 *  disabled product, D4 "not routable") redirects to /gc/chart. P0 renders
 *  placeholder pages; feature pages replace them per phase. */
export function SectionRoute() {
  const { product, section } = useParams();
  if (!isRoutableProduct(product) || !isSectionId(section)) {
    return <Navigate to="/gc/chart" replace />;
  }
  const def = SECTIONS.find((s) => s.id === section);
  if (!def) return <Navigate to="/gc/chart" replace />;
  const Icon = def.icon;
  return (
    <section className="page">
      <div className="dash">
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
