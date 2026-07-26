import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router';
import { useDataSource } from '../app/dataSourceContext';
import { finiteNumber } from '../lib/guard';
import { fmtPct, fmtPrice } from '../products/format';
import { useProduct } from '../products/productContext';
import { tileQuote } from '../products/quote';
import { NO_CLOSES, type SessionCloses } from '../products/tradingDay';
import { isProductEnabled, PRODUCTS, type ProductId } from '../products/registry';
import { useRestoredTypes } from '../store/staleness';
import type { ProductFacts } from '../types/hello';

/**
 * Product switcher (§1 D6): a tile per product with the live last + session Δ%.
 * GC is enabled; ES/NQ are OFFLINE tiles per the registry (dimmed, not routable) —
 * under mock NQ is enabled (P2 override). Clicking a tile keeps the section. The
 * flicker on tick is the value update itself (mockup has no animation).
 *
 * With no live tick — the market shut, or a product whose replay ring carries none —
 * price and Δ% come from the daily-bar closes instead of dashing out (`tileQuote`).
 */
export function ProductSwitcher() {
  const { active, section, facts, closes } = useProduct();
  const navigate = useNavigate();

  return (
    <div className="products" role="group" aria-label="Product">
      {PRODUCTS.map((p) => (
        <ProductTile
          key={p.id}
          product={p.id}
          label={p.label}
          enabled={isProductEnabled(p.id)}
          active={p.id === active}
          facts={facts[p.id] ?? null}
          closes={closes[p.id] ?? NO_CLOSES}
          onSelect={() => navigate(`/${p.id}/${section ?? 'chart'}`)}
        />
      ))}
    </div>
  );
}

interface ProductTileProps {
  product: ProductId;
  label: string;
  enabled: boolean;
  active: boolean;
  facts: ProductFacts | null;
  closes: SessionCloses;
  onSelect: () => void;
}

function ProductTile({ product, label, enabled, active, facts, closes, onSelect }: ProductTileProps) {
  const ds = useDataSource();
  const [last, setLast] = useState<number | null>(null);
  const restored = useRestoredTypes(product);

  useEffect(() => {
    if (!enabled) return;
    return ds.subscribe(product, 'PRICE_TICK', (ev) => {
      const price = finiteNumber((ev as { price?: unknown }).price);
      if (price !== null) setLast(price);
    });
  }, [ds, product, enabled]);

  const decimals = facts?.price_decimals ?? 2;
  const { price, pct } = tileQuote(last, restored?.PRICE_TICK, closes);

  return (
    <button
      type="button"
      className="prod"
      data-prod={product}
      aria-pressed={active}
      disabled={!enabled}
      onClick={enabled ? onSelect : undefined}
    >
      <span className="sym">{label}</span>
      {enabled ? (
        <span className="px num">
          {fmtPrice(price, decimals)}{' '}
          <i className={pct == null ? '' : pct < 0 ? 'dn' : 'up'} style={{ fontStyle: 'normal' }}>
            {pct == null ? '—' : fmtPct(pct)}
          </i>
        </span>
      ) : (
        <span className="off">OFFLINE</span>
      )}
    </button>
  );
}
