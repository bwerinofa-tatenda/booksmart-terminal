import { useEffect, useRef } from 'react';
import { useNavigate } from 'react-router';
import { useDataSource } from '../../app/dataSourceContext';
import { isObject } from '../../lib/guard';
import { useProduct } from '../../products/productContext';
import { PRODUCTS, isProductEnabled } from '../../products/registry';
import { useNotificationsStore } from '../../store/notifications';
import { OPEN_EVENT, canDeliver, deliver } from './channel';
import { NotifierEngine } from './NotifierEngine';
import { wantsBias } from './rules';

/** A product page and nothing else: the route arrives from outside the page. */
const PAGE_ROUTE = /^\/[a-z]{2}\/[a-z]+$/;

/**
 * Runs the notifier for as long as the shell is mounted and notifications are on,
 * and opens the page a clicked notification names. Mounted once, in the shell, so
 * it watches every enabled product on every route.
 */
export function useNotifier(): void {
  const ds = useDataSource();
  const navigate = useNavigate();

  const { facts } = useProduct();
  const factsRef = useRef(facts);
  useEffect(() => {
    factsRef.current = facts;
  }, [facts]);

  const enabled = useNotificationsStore((s) => s.settings.enabled);
  // A device that holds the switch on and can show nothing has it switched off, so
  // the notifier and its extra topics never run where no alert is delivered.
  const active = enabled && canDeliver();
  useEffect(() => {
    if (enabled && !active) useNotificationsStore.getState().set({ enabled: false });
  }, [enabled, active]);

  // A bias change is judged against a held answer, and the engine reads that answer
  // when it starts. Switching bias on for a product later needs a fresh start.
  const biasPlan = useNotificationsStore((s) =>
    PRODUCTS.map((p) => (wantsBias(s.settings, p.id) ? '1' : '0')).join(''),
  );
  // Held for the page load: a restart inside a release's lead must not repeat its heads-up.
  const warned = useRef(new Set<string>());

  useEffect(() => {
    if (!active) return;
    const engine = new NotifierEngine({
      ds,
      products: PRODUCTS.filter((p) => isProductEnabled(p.id)).map((p) => p.id),
      settings: () => useNotificationsStore.getState().settings,
      send: (alert, tag) => {
        deliver(alert, { silent: !useNotificationsStore.getState().settings.sound, tag });
      },
      decimals: (product) => factsRef.current[product]?.price_decimals,
      focused: () => document.hasFocus(),
      warned: warned.current,
    });
    engine.start();
    return () => engine.stop();
  }, [ds, active, biasPlan]);

  useEffect(() => {
    const onOpen = (event: Event) => {
      const detail: unknown = (event as CustomEvent<unknown>).detail;
      const route = isObject(detail) ? detail.route : null;
      if (typeof route === 'string' && PAGE_ROUTE.test(route)) void navigate(route);
    };
    window.addEventListener(OPEN_EVENT, onOpen);
    return () => window.removeEventListener(OPEN_EVENT, onOpen);
  }, [navigate]);
}
