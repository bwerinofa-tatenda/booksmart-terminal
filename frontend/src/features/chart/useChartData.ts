/**
 * `useChartData` (§2.5) — wires the live WS hot path + HELLO facts into the
 * controller. TRADE / PRICE_TICK go STRAIGHT to `applyTrade`/`applyPriceTick`
 * (never React state — the hard perf gate). HELLO facts drive price decimals +
 * session shading. StrictMode-safe: subscriptions are created in the effect and
 * torn down in cleanup; a product switch unsubscribes the old feed.
 *
 * The tick joins decimals here rather than getting a path of its own: both are HELLO
 * facts, both are per-product, and both are display geometry rather than data.
 */

import { useEffect } from 'react';
import { useDataSource } from '../../app/dataSourceContext';
import type { ProductId } from '../../products/registry';
import type { ProductFacts } from '../../types/hello';
import type { PriceTickEvent, TradeEvent } from '../../types/events';
import type { ChartController } from './ChartController';

export function useChartData(
  controller: ChartController | null,
  product: ProductId,
  facts: ProductFacts | null,
): void {
  const ds = useDataSource();

  // HELLO facts → price decimals + sessions (the chart renders "—"-free once set).
  useEffect(() => {
    if (!controller || !facts) return;
    controller.setDecimals(facts.price_decimals);
    controller.setTickSize(facts.tick_size);
    controller.setSessions(facts.sessions);
  }, [controller, facts]);

  // Live hot path: BBO price + trades straight into the controller.
  useEffect(() => {
    if (!controller) return;
    const unsubs = [
      ds.subscribe<PriceTickEvent>(product, 'PRICE_TICK', (ev) => {
        controller.applyPriceTick({ price: ev.price, timestamp: ev.timestamp });
      }),
      ds.subscribe<TradeEvent>(product, 'TRADE', (ev) => {
        controller.applyTrade({
          trade_id: ev.trade_id,
          price: ev.price,
          volume: ev.volume,
          side: ev.side,
          exchange_timestamp: ev.exchange_timestamp,
        });
      }),
    ];
    return () => {
      for (const u of unsubs) u();
    };
  }, [ds, controller, product]);
}
