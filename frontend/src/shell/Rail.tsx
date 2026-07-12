import { NavLink, useParams } from 'react-router';
import { SECTIONS } from '../app/sections';
import { isProductId } from '../products/registry';

/** Left rail (D7): 6 sections, icon + label; active item uses the exact D7 color-mix. */
export function Rail() {
  const params = useParams();
  const product = isProductId(params.product) ? params.product : 'gc';

  return (
    <nav className="rail" aria-label="Sections">
      {SECTIONS.map((s) => {
        const Icon = s.icon;
        return (
          <NavLink
            key={s.id}
            to={`/${product}/${s.id}`}
            className={({ isActive }) => `rail-btn${isActive ? ' active' : ''}`}
          >
            {/* 15px per the mockup's shared svg.ic (appearance authority; §3.5 "rail 18px" overruled — run report) */}
            <Icon size={15} strokeWidth={1.6} aria-hidden="true" />
            <span>{s.railLabel}</span>
          </NavLink>
        );
      })}
      <div className="gap" />
    </nav>
  );
}
