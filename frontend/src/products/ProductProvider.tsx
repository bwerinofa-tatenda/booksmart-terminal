import { useEffect, useMemo, useState, type ReactNode } from 'react';
import { useLocation, useParams } from 'react-router';
import { isSectionId, type SectionId } from '../app/sections';
import { useDataSource } from '../app/dataSourceContext';
import { useConnectionStore } from '../store/connection';
import { CHART_DEFAULTS, useChartSettingsStore } from '../store/chartSettings';
import { setActiveProductForTint } from '../theme/theme';
import { parseProductFacts } from '../types/guards';
import {
  PEEK_TOPICS,
  WATCHLIST_TOPICS,
  activeProductTopics,
  liveHeatRequested,
  withExtraTopics,
} from '../services/ws/topics';
import { tolerateTopicError } from '../services/ws/subscribeSafety';
import { notifyTopics } from '../features/notify/rules';
import { useNotificationsStore } from '../store/notifications';
import { isProductEnabled, peerOf, routeProduct, PRODUCTS, type ProductId } from './registry';
import { ProductContext, type ProductContextValue } from './productContext';
import { sessionCloses, tradingDayStartEpoch } from './tradingDay';

const DAY_ROLL_POLL_MS = 60_000;

/**
 * Product hub (§4.1): resolves the active product from the route, drives the
 * per-product topic `subscribe` REPLACE (§2.2.1 — active route topics, watchlist
 * PRICE_TICK for other enabled products, peek topics for the peer), seeds HELLO
 * facts + prior daily closes, and keeps the product tint accent in sync.
 *
 * StrictMode-idempotent: every subscription/timer is created and torn down inside
 * an effect. Connections are opened ONLY for products in the active connection set
 * (never ES/NQ under GC-only live).
 */
export function ProductProvider({ children }: { children: ReactNode }) {
  const ds = useDataSource();
  const params = useParams();
  const search = useLocation().search;

  const active: ProductId = routeProduct(params.product);
  const section: SectionId | undefined = isSectionId(params.section) ? params.section : undefined;
  const peer = peerOf(active);
  // The live heatmap column belongs to the ACTIVE product alone: asking for it
  // is what makes that product's server walk the book twenty times a second,
  // and a watchlist connection renders one price. Two doors, and neither may
  // close the other: the chart setting is the trader's, `?heat=1` is the dev
  // route's, which has no chart settings to read.
  const heatSetting = useChartSettingsStore((s) => (s.byProduct[active] ?? CHART_DEFAULTS).heatmap);
  const heat = liveHeatRequested(search) || heatSetting;

  const enabled = useMemo(
    () => PRODUCTS.filter((p) => isProductEnabled(p.id)).map((p) => p.id),
    [],
  );
  const connectionSet = useMemo(() => {
    const set = new Set<ProductId>([active, ...enabled]);
    if (peer) set.add(peer);
    return [...set];
  }, [active, peer, enabled]);

  const [facts, setFacts] = useState<ProductContextValue['facts']>({});
  const [closes, setCloses] = useState<ProductContextValue['closes']>({});

  // Product tint follows the active product (D25).
  useEffect(() => {
    setActiveProductForTint(active);
  }, [active]);

  // What the notifier adds per connection, as one string: most settings change no
  // topic, and a string compares equal where a fresh array would re-send the set.
  const notifyKey = useNotificationsStore((s) =>
    connectionSet.map((p) => notifyTopics(s.settings, p).join(',')).join('|'),
  );

  // Route → topic subscribe REPLACE (§2.2.1). Active gets its section topics;
  // other enabled products get watchlist PRICE_TICK; the peer gets peek topics.
  useEffect(() => {
    const settings = useNotificationsStore.getState().settings;
    for (const product of connectionSet) {
      const extra = notifyTopics(settings, product);
      let topics;
      if (product === active) topics = activeProductTopics(section, { heat, extra });
      else if (peer && product === peer) topics = withExtraTopics(PEEK_TOPICS, extra);
      else topics = withExtraTopics(WATCHLIST_TOPICS, extra);
      void ds.replaceTopics(product, topics).catch(tolerateTopicError);
    }
  }, [ds, connectionSet, active, section, peer, heat, notifyKey]);

  // Seed HELLO facts (get_hello + push) and prior daily closes per connected
  // product; re-seed prior closes on a trading-day roll.
  useEffect(() => {
    const cleanups: (() => void)[] = [];
    const seededFacts = new Set<ProductId>();
    const seededPrior = new Set<ProductId>();
    let boundary = tradingDayStartEpoch();

    const applyFacts = (product: ProductId, raw: unknown) => {
      const f = parseProductFacts(raw);
      if (f) setFacts((prev) => ({ ...prev, [product]: f }));
    };
    const seedFacts = (product: ProductId) => {
      if (seededFacts.has(product)) return;
      seededFacts.add(product);
      void ds
        .request<{ product?: unknown }>(product, 'get_hello')
        .then((r) => applyFacts(product, r?.product))
        .catch(() => seededFacts.delete(product));
    };
    const seedPrior = (product: ProductId) => {
      if (seededPrior.has(product)) return;
      seededPrior.add(product);
      void ds
        .request<{ rows?: unknown }>(product, 'get_history', { domain: 'daily_bars', limit: 3 })
        .then((r) => setCloses((prev) => ({ ...prev, [product]: sessionCloses(r?.rows) })))
        .catch(() => seededPrior.delete(product));
    };
    const seed = (product: ProductId) => {
      seedFacts(product);
      seedPrior(product);
    };

    for (const product of connectionSet) {
      cleanups.push(
        ds.subscribe(product, 'HELLO', (ev) =>
          applyFacts(product, (ev as { product?: unknown }).product),
        ),
      );
      if (ds.connectionState(product).state === 'connected') seed(product);
    }
    cleanups.push(
      useConnectionStore.subscribe((state) => {
        for (const product of connectionSet) {
          if (state.byProduct[product]?.state === 'connected') seed(product);
        }
      }),
    );

    const dayTimer = setInterval(() => {
      const b = tradingDayStartEpoch();
      if (b === boundary) return;
      boundary = b;
      seededPrior.clear();
      for (const product of connectionSet) {
        if (ds.connectionState(product).state === 'connected') seedPrior(product);
      }
    }, DAY_ROLL_POLL_MS);
    cleanups.push(() => clearInterval(dayTimer));

    return () => {
      for (const c of cleanups) c();
    };
  }, [ds, connectionSet]);

  const value = useMemo<ProductContextValue>(
    () => ({ active, section, facts, closes }),
    [active, section, facts, closes],
  );

  return <ProductContext.Provider value={value}>{children}</ProductContext.Provider>;
}
