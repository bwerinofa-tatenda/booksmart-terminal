/**
 * `FusionLine` (K32, M6, W9) — the one FUSION line under the specialists' cards: five
 * stored fields of the panel in force, then the engine the run named.
 */

import { Chip } from '../../../components/Chip';
import { fusionLine } from '../intelView';
import { NO_FUSED_PANEL } from '../wording';
import type { FusionPanel } from './specialistCycle';
import { VoteChip } from './SpecialistCard';

/** The dominant side's chip; no side is the plain `NONE` chip of the mockup's `:928`. */
function dominantOf(dominant: string) {
  if (dominant === 'L') return <VoteChip vote="L" />;
  if (dominant === 'S') return <VoteChip vote="S" />;
  return <Chip>NONE</Chip>;
}

export function FusionLine({
  fusion,
  model,
}: {
  fusion: FusionPanel | null;
  model: string | null;
}) {
  const line = fusion === null ? null : fusionLine(fusion);
  return (
    <section className="itl-panel itl-solo" aria-label="Fusion">
      <div className="itl-hd">
        <h2>Fusion</h2>
        {line === null ? (
          <span className="itl-fus">{NO_FUSED_PANEL}</span>
        ) : (
          <span className="itl-fus">
            long {line.long} · short {line.short} · dominant {dominantOf(line.dominant)} · dimensions{' '}
            {line.dimensions} · flow {line.flow}
          </span>
        )}
        {model !== null && <Chip>{model}</Chip>}
      </div>
    </section>
  );
}
