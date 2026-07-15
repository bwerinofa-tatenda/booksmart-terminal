/**
 * HedgingDetailModule (#m-hedging, span 5) — "HEDGING · COMPOSITE". The score history
 * sparkline is SEEDED via `get_history hedging {limit 300, symbol-keyed}` then live-
 * appends the ALL bucket's `hedging.score` per OPTIONS_LADDER event. The component
 * gauges + regime + intensity render dynamically from the ALL bucket's hedging
 * (ComponentGauges). Expands to /options/hedging (ranged score history).
 */

import { useEffect, useRef, useState } from 'react';
import { ModuleCard } from '../../../components/ModuleCard';
import { Sparkline } from '../../../components/micro/Sparkline';
import type { ProductId } from '../../../products/registry';
import type { LadderHedging } from '../../../types/events';
import { ComponentGauges } from '../ComponentGauges';
import { useHedgingScoreSeed } from '../useOptionsHistory';

const MAX_LIVE = 600;

export function HedgingDetailModule({
  product,
  allHedging,
  ladderTs,
}: {
  product: ProductId;
  allHedging: LadderHedging | null | undefined;
  ladderTs: number | null;
}) {
  const seed = useHedgingScoreSeed(product);
  const [live, setLive] = useState<readonly { ts: number; score: number }[]>([]);
  const lastTs = useRef<number | null>(null);

  // Live-append the ALL bucket score once per distinct OPTIONS_LADDER `ts`.
  useEffect(() => {
    if (ladderTs === null || allHedging == null) return;
    if (lastTs.current === ladderTs) return;
    lastTs.current = ladderTs;
    setLive((prev) => [...prev, { ts: ladderTs, score: allHedging.score }].slice(-MAX_LIVE));
  }, [ladderTs, allHedging]);

  // Dedup by ts: drop live cycles the refreshed 5-min seed now re-covers (ts ≤ seed newest),
  // so a seed refresh doesn't double-count cycles already live-appended.
  const liveScores = live
    .filter((p) => seed.newestTs === null || p.ts > seed.newestTs)
    .map((p) => p.score);
  const data = [...seed.scores, ...liveScores];

  return (
    <ModuleCard title="HEDGING · COMPOSITE" moduleId="hedging" span={5} detailTo={`/${product}/options/hedging`}>
      <div className="op-spark-lab">SCORE HISTORY</div>
      <Sparkline data={data} height={64} color="auto" />
      <div style={{ marginTop: 10 }}>
        <ComponentGauges hedging={allHedging} />
      </div>
    </ModuleCard>
  );
}
