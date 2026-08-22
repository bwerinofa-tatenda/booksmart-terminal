/**
 * Config-driven product registry (§2.4). ES/NQ light up by flipping `enabled`.
 * @public — deliberately forward-looking export (knip): the product switcher (P3)
 * and ConnectionManager (P2) consume it; P0 only routes off it.
 */
export const PRODUCTS = [
  { id: 'gc', label: 'GC · GOLD', wsPath: '/ws/gc', enabled: true, peer: null },
  // ES/NQ enabled 2026-07-20 (operator order): backend product processes are up;
  // caddy routes /ws/es|nq to their containers.
  { id: 'es', label: 'ES · S&P', wsPath: '/ws/es', enabled: true, peer: 'nq' },
  { id: 'nq', label: 'NQ · NASDAQ', wsPath: '/ws/nq', enabled: true, peer: 'es' },
] as const;

/** @public — forward-looking with PRODUCTS (see above). */
export type Product = (typeof PRODUCTS)[number];
export type ProductId = Product['id'];

export function isProductId(v: string | undefined): v is ProductId {
  return PRODUCTS.some((p) => p.id === v);
}

/**
 * Effective enablement. All three products are registry-enabled (2026-07-20); the
 * mock override (§5 P2) is kept for any future registry-disabled product — under
 * `VITE_USE_MOCK=true` it additionally enables NQ.
 */
export function isProductEnabled(id: ProductId): boolean {
  const p = PRODUCTS.find((x) => x.id === id);
  if (!p) return false;
  if (p.enabled) return true;
  return import.meta.env.VITE_USE_MOCK === 'true' && id === 'nq';
}

/** Peer of a product (ES↔NQ), or `null` (GC has no pair → no peek). */
export function peerOf(id: ProductId): ProductId | null {
  return PRODUCTS.find((p) => p.id === id)?.peer ?? null;
}

/** Disabled products render dimmed/OFFLINE and are not routable (D4). */
export function isRoutableProduct(v: string | undefined): v is ProductId {
  return isProductId(v) && isProductEnabled(v);
}

/** The product a route resolves to when it names none, or names one that is off. */
export const DEFAULT_PRODUCT: ProductId = 'gc';

/**
 * The product a route names, as one answer rather than two.
 *
 * The connection bootstrap and the product hub both need this, and they used to
 * derive it separately: the hub inline from `params.product`, the bootstrap not
 * at all, because it opens the default connection and had no reason to care.
 * That gap is what let the boot topic set carry the active product's `?heat=1`
 * opt-in onto the default product's connection.
 */
export function routeProduct(v: string | undefined): ProductId {
  return isRoutableProduct(v) ? v : DEFAULT_PRODUCT;
}
