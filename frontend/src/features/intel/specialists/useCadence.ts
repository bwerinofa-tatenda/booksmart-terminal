/**
 * `useCadence` (K24) — the stored specialist cadence of one product, `"hour"` or
 * `"half"`.
 *
 * It is read at each connect and at each `SPECIALIST_CYCLE` event, which is how a
 * change made on another screen arrives without a broadcast of its own. The switch
 * never shows a cadence the backend hasn't confirmed: a read or a save that carries
 * neither word leaves the value as it was.
 */

import { useCallback, useEffect, useState } from 'react';
import { useDataSource } from '../../../app/dataSourceContext';
import { isObject, str } from '../../../lib/guard';
import { onEachConnect } from '../../../services/datasource/connectionGate';
import type { ProductId } from '../../../products/registry';

export type Cadence = 'hour' | 'half';

export interface CadenceState {
  cadence: Cadence | null;
  saving: boolean;
  save: (next: Cadence) => Promise<boolean>;
}

/** The word the backend carries, or null when it carries neither. */
function cadenceOf(reply: unknown): Cadence | null {
  if (!isObject(reply)) return null;
  const word = str(reply.cadence);
  return word === 'hour' || word === 'half' ? word : null;
}

export function useCadence(product: ProductId): CadenceState {
  const ds = useDataSource();
  const [cadence, setCadence] = useState<Cadence | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    let aborted = false;
    const read = async () => {
      try {
        const reply = await ds.request(product, 'get_specialist_cadence', {});
        if (aborted) return;
        const next = cadenceOf(reply);
        if (next !== null) setCadence(next);
      } catch {
        // A read that fails leaves the switch as it was; the next event reads again.
      }
    };
    const stopGate = onEachConnect(ds, product, () => void read());
    const unsub = ds.subscribe(product, 'SPECIALIST_CYCLE', () => void read());
    return () => {
      aborted = true;
      stopGate();
      unsub();
    };
  }, [ds, product]);

  const save = useCallback(
    async (next: Cadence): Promise<boolean> => {
      setSaving(true);
      try {
        const reply = await ds.request(product, 'set_specialist_cadence', { cadence: next });
        const saved = cadenceOf(reply);
        if (saved === null) return false;
        setCadence(saved);
        return true;
      } catch {
        return false;
      } finally {
        setSaving(false);
      }
    },
    [ds, product],
  );

  return { cadence, saving, save };
}
