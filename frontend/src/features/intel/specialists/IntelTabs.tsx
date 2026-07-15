/**
 * In-section tab strip INTEL | SPECIALISTS (§5W2 P12) — rendered at the strip level
 * on both the plain Intel dashboard and the Specialists detail so the operator moves
 * between them. Plain routes: `/{product}/intel` and `/{product}/intel/specialists`.
 */

import { Link } from 'react-router';
import type { ProductId } from '../../../products/registry';

export function IntelTabs({ product, active }: { product: ProductId; active: 'intel' | 'specialists' }) {
  return (
    <nav className="spc-tabs" aria-label="Intel tabs">
      <Link
        className={`spc-tab${active === 'intel' ? ' on' : ''}`}
        to={`/${product}/intel`}
        aria-current={active === 'intel' ? 'page' : undefined}
      >
        INTEL
      </Link>
      <Link
        className={`spc-tab${active === 'specialists' ? ' on' : ''}`}
        to={`/${product}/intel/specialists`}
        aria-current={active === 'specialists' ? 'page' : undefined}
      >
        SPECIALISTS
      </Link>
    </nav>
  );
}
