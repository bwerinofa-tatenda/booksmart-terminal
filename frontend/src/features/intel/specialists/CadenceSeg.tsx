/**
 * `CadenceSeg` (K24, M1) — the specialist run cadence switch, in the strip after the
 * `INTEL` title. It is the one component of the page that reads the data source,
 * through `useCadence`.
 */

import { Seg, type SegOption } from '../../../components/Seg';
import { useToast } from '../../../components/toastContext';
import type { ProductId } from '../../../products/registry';
import { CADENCE_NOT_CHANGED } from '../wording';
import { useCadence, type Cadence } from './useCadence';

export function CadenceSeg({ product }: { product: ProductId }) {
  const { cadence, saving, save } = useCadence(product);
  const showToast = useToast();
  const off = cadence === null || saving;
  const options: readonly SegOption<Cadence>[] = [
    { value: 'hour', label: 'ON THE HOUR', disabled: off },
    { value: 'half', label: 'EVERY 30m CLOSE', disabled: off },
  ];
  return (
    <Seg
      ariaLabel="Specialist run cadence"
      options={options}
      value={cadence}
      onChange={(next) => {
        // `Seg` fires for the pressed option too, and nothing is saved for it.
        if (next === cadence) return;
        void save(next).then((saved) => {
          if (!saved) showToast(CADENCE_NOT_CHANGED);
        });
      }}
    />
  );
}
