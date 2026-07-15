import { useEffect, useState } from 'react';
import { Chip } from '../components/Chip';
import { useDataSource } from '../app/dataSourceContext';
import { str } from '../lib/guard';
import { useProduct } from '../products/productContext';

/**
 * Killzone chip (D14, P3-0 reconciliation): k="KZ", value = the current session
 * name from `KILLZONE_UPDATE`. ALWAYS shown — the old `active=false` hide-rule was
 * dropped (sessions are continuous 24h; no such field exists). Renders "—" only
 * until the first event. Section summary strips append it LAST, before `.live`.
 */
export function KillzoneChip() {
  const ds = useDataSource();
  const { active } = useProduct();
  // Reset-on-product-switch is handled by a `key` remount at the call site, so the
  // effect only subscribes (no synchronous setState in the effect body).
  const [name, setName] = useState<string | null>(null);

  useEffect(() => {
    return ds.subscribe(active, 'KILLZONE_UPDATE', (ev) => {
      const n = str((ev as { name?: unknown }).name);
      if (n) setName(n);
    });
  }, [ds, active]);

  return <Chip k="KZ">{name ?? '—'}</Chip>;
}
