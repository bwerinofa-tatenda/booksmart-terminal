/**
 * Config-driven product registry (§2.4). ES/NQ light up by flipping `enabled`.
 * @public — deliberately forward-looking export (knip): the product switcher (P3)
 * and ConnectionManager (P2) consume it; P0 only routes off it.
 */
export const PRODUCTS = [
  { id: 'gc', label: 'GC · GOLD', wsPath: '/ws/gc', enabled: true, peer: null },
  { id: 'es', label: 'ES · S&P', wsPath: '/ws/es', enabled: false, peer: 'nq' },
  { id: 'nq', label: 'NQ · NASDAQ', wsPath: '/ws/nq', enabled: false, peer: 'es' },
] as const;

/** @public — forward-looking with PRODUCTS (see above). */
export type Product = (typeof PRODUCTS)[number];
export type ProductId = Product['id'];

export function isProductId(v: string | undefined): v is ProductId {
  return PRODUCTS.some((p) => p.id === v);
}

/** Disabled products render dimmed/OFFLINE and are not routable (D4). */
export function isRoutableProduct(v: string | undefined): v is ProductId {
  return PRODUCTS.some((p) => p.id === v && p.enabled);
}
