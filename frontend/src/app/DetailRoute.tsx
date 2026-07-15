import { Navigate, useParams } from 'react-router';
import { isRoutableProduct } from '../products/registry';
import { DeltaDetail } from '../features/flow/detail/DeltaDetail';
import { SviDetail } from '../features/flow/detail/SviDetail';
import { ProfileDetail } from '../features/structure/detail/ProfileDetail';
import { ReactionsDetail } from '../features/structure/detail/ReactionsDetail';
import { UoaDetail } from '../features/options/detail/UoaDetail';
import { HedgingDetail } from '../features/options/detail/HedgingDetail';
import { SpecialistsPage } from '../features/intel/specialists/SpecialistsPage';

/** `/{product}/{section}/{detail}` (D3, route table §2.1.1) — the detail routes.
 *  P5 owns the two flow detail routes; P7 the two structure routes; P8 the two
 *  options routes; P12 the intel specialists tab; other section/detail combos
 *  redirect to /gc/chart until their feature phase registers them here. */
export function DetailRoute() {
  const { product, section, detail } = useParams();
  if (!isRoutableProduct(product)) return <Navigate to="/gc/chart" replace />;
  if (section === 'flow' && detail === 'delta') return <DeltaDetail />;
  if (section === 'flow' && detail === 'svi') return <SviDetail />;
  if (section === 'structure' && detail === 'profile') return <ProfileDetail />;
  if (section === 'structure' && detail === 'reactions') return <ReactionsDetail />;
  if (section === 'options' && detail === 'uoa') return <UoaDetail />;
  if (section === 'options' && detail === 'hedging') return <HedgingDetail />;
  if (section === 'intel' && detail === 'specialists') return <SpecialistsPage />;
  return <Navigate to="/gc/chart" replace />;
}
