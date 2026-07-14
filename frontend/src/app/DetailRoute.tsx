import { Navigate, useParams } from 'react-router';
import { isRoutableProduct } from '../products/registry';
import { DeltaDetail } from '../features/flow/detail/DeltaDetail';
import { SviDetail } from '../features/flow/detail/SviDetail';

/** `/{product}/{section}/{detail}` (D3, route table §2.1.1) — the six detail routes.
 *  P5 owns the two flow detail routes; other section/detail combos redirect to
 *  /gc/chart until their feature phase registers them here. */
export function DetailRoute() {
  const { product, section, detail } = useParams();
  if (!isRoutableProduct(product)) return <Navigate to="/gc/chart" replace />;
  if (section === 'flow' && detail === 'delta') return <DeltaDetail />;
  if (section === 'flow' && detail === 'svi') return <SviDetail />;
  return <Navigate to="/gc/chart" replace />;
}
