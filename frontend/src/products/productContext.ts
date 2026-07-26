import { createContext, useContext } from 'react';
import type { SectionId } from '../app/sections';
import type { ProductFacts } from '../types/hello';
import type { ProductId } from './registry';
import type { SessionCloses } from './tradingDay';

/**
 * Active product + per-product HELLO facts + daily closes (§4.1). Provided by
 * `ProductProvider`. Facts are `null` until HELLO arrives (the UI renders "—",
 * never a guessed format); `closes` feeds the switcher/peek session Δ%.
 */
export interface ProductContextValue {
  /** The routed active product (defaults to `gc` off-route, e.g. dev routes). */
  active: ProductId;
  /** The routed section, or `undefined` on the settings route. */
  section: SectionId | undefined;
  facts: Partial<Record<ProductId, ProductFacts | null>>;
  closes: Partial<Record<ProductId, SessionCloses>>;
}

export const ProductContext = createContext<ProductContextValue | null>(null);

export function useProduct(): ProductContextValue {
  const v = useContext(ProductContext);
  if (!v) throw new Error('useProduct must be used within a ProductProvider');
  return v;
}

/** HELLO facts for one product (`null` until HELLO arrives). */
export function useProductFacts(product: ProductId): ProductFacts | null {
  return useProduct().facts[product] ?? null;
}
